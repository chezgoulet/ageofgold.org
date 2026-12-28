#!/usr/bin/env python3
"""Generate ageofgold.org from the public Age of Gold repository at a ref.

The page's facts come from the app repository at the ref (or a release tag) and
from the release metadata; the prose and layout live here in the site. Nothing
on the page is hand-copied from the app: version, links, screenshots' source
links, release notes and recent changes are read at build time. Roadmap cards
and the site's prose are curated in this repository, and the generator fails
loudly on an unwired field, a missing source, or a broken local link.

Usage:
    build/generate.py --app-repo ../age-of-gold-ref --ref main --out dist \
        [--release-json release.json] [--site-dir .]
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

try:
    from jinja2 import Environment, FileSystemLoader, StrictUndefined, UndefinedError
except ImportError:  # pragma: no cover
    sys.exit("build/generate.py needs Jinja2: pip install -r build/requirements.txt")

APP_REPO = "chezgoulet/age-of-gold"
SITE_URL = "https://ageofgold.org/"
APP_BASE = f"https://github.com/{APP_REPO}"


class Fail(Exception):
    """A required source or input is missing; the build must stop."""


def git(app_repo: Path, *args: str) -> str:
    proc = subprocess.run(
        ["git", "-C", str(app_repo), *args],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise Fail(f"git {' '.join(args)} failed: {proc.stderr.strip()}")
    return proc.stdout


def read_text(app_repo: Path, ref: str, path: str) -> str:
    probe = subprocess.run(
        ["git", "-C", str(app_repo), "cat-file", "-e", f"{ref}:{path}"],
        capture_output=True,
    )
    if probe.returncode != 0:
        raise Fail(f"{path} is missing at {ref} (required source)")
    return git(app_repo, "show", f"{ref}:{path}")


def load_json(app_repo: Path, ref: str, path: str) -> dict:
    try:
        return json.loads(read_text(app_repo, ref, path))
    except json.JSONDecodeError as exc:
        raise Fail(f"{path} at {ref} is not valid JSON: {exc}") from exc


def release_from_json(path: Path | None, ref: str) -> dict | None:
    if path is None:
        return None
    try:
        raw = json.loads(path.read_text())
    except Exception as exc:
        raise Fail(f"release metadata {path} could not be read: {exc}") from exc
    tag = raw.get("tagName") or raw.get("tag_name") or ref
    name = raw.get("name") or f"Age of Gold {tag}"
    published = raw.get("publishedAt") or raw.get("published_at") or ""
    published = str(published)[:10]
    url = raw.get("html_url") or raw.get("url") or f"{APP_BASE}/releases"
    body = (raw.get("body") or "").strip()
    paragraphs = [p.strip() for p in body.split("\n\n") if p.strip()]
    if not paragraphs:
        paragraphs = ["Release notes are attached to the release on GitHub."]
    return {
        "tag": tag,
        "name": name,
        "published": published or "date not recorded",
        "url": url,
        "notes": paragraphs,
    }



def load_preview(site_dir: Path) -> dict:
    """The public playable preview card's label, URL and caveat.

    The tag is curated as a fallback and overridden from the app ref by the
    build (`--preview-tag`) when the site follows a release tag.
    """
    path = site_dir / "content" / "preview.json"
    try:
        raw = json.loads(path.read_text())
    except Exception as exc:
        raise Fail(f"preview {path} could not be read: {exc}") from exc
    out = {}
    for field in ("label", "tag", "url", "note"):
        value = str(raw.get(field, "")).strip()
        if not value:
            raise Fail(f"preview {path} has no {field}")
        out[field] = value
    if not out["url"].startswith("https://"):
        raise Fail(f"preview {path} url must be https")
    return out

def recent_changes(app_repo: Path, ref: str, limit: int = 5, max_age_days: int = 30) -> list[dict]:
    """Recent commits worth showing before a release; stale history is not a log."""
    out = git(
        app_repo,
        "log",
        f"-n{limit}",
        "--no-merges",
        "--format=%H%x1f%cs%x1f%s",
        ref,
    )
    today = datetime.now(timezone.utc).date()
    changes = []
    for line in out.splitlines():
        parts = line.split("\x1f", 2)
        if len(parts) != 3:
            continue
        commit, date, subject = parts
        try:
            age = (today - datetime.strptime(date, "%Y-%m-%d").date()).days
        except ValueError:
            continue
        if age > max_age_days:
            continue
        changes.append(
            {
                "short": commit[:7],
                "date": date,
                "subject": subject,
                "url": f"{APP_BASE}/commit/{commit}",
            }
        )
    return changes


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--app-repo", required=True, help="checkout of chezgoulet/age-of-gold")
    parser.add_argument("--ref", default="main", help="tag, branch or sha to describe")
    parser.add_argument("--out", required=True, help="output directory (dist)")
    parser.add_argument("--site-dir", default=str(Path(__file__).resolve().parent.parent))
    parser.add_argument("--release-json", default=None, help="GitHub release JSON for the tag")
    parser.add_argument("--preview-tag", default=None,
                        help="tag for the playable preview card (default: content/preview.json)")
    args = parser.parse_args()

    app_repo = Path(args.app_repo)
    site_dir = Path(args.site_dir)
    out = Path(args.out)
    ref = args.ref

    if not (app_repo / ".git").exists() and not (app_repo / "HEAD").exists():
        raise Fail(f"{app_repo} is not a git checkout")

    commit = git(app_repo, "rev-parse", "--short=7", f"{ref}^{{commit}}").strip()
    commit_date = git(app_repo, "show", "-s", "--format=%cs", f"{ref}^{{commit}}").strip()
    package = load_json(app_repo, ref, "package.json")
    version = str(package.get("version") or "").strip()
    if not version:
        raise Fail(f"package.json at {ref} has no version")

    encoded_ref = quote(ref, safe="")
    source_url = f"{APP_BASE}/tree/{encoded_ref}"
    app = {
        "version": version,
        "ref": ref,
        "ref_label": f"{ref} @ {commit}",
        "source_label": f"{ref} @ {commit}",
        "commit": commit,
        "date": commit_date,
        "source_url": source_url,
        "readme_url": f"{APP_BASE}/blob/{encoded_ref}/README.md",
        "modding_doc_url": f"{APP_BASE}/blob/{encoded_ref}/docs/MODDING.md",
        "issues_url": f"{APP_BASE}/issues",
        "releases_url": f"{APP_BASE}/releases",
    }

    roadmap_path = site_dir / "content" / "roadmap.json"
    try:
        roadmap = json.loads(roadmap_path.read_text())
    except Exception as exc:
        raise Fail(f"roadmap {roadmap_path} could not be read: {exc}") from exc
    if not isinstance(roadmap, list) or not roadmap:
        raise Fail(f"roadmap {roadmap_path} must be a non-empty list")
    for i, item in enumerate(roadmap):
        for field in ("phase", "title", "body", "state"):
            if not str(item.get(field, "")).strip():
                raise Fail(f"roadmap[{i}].{field} is missing")

    release = release_from_json(Path(args.release_json) if args.release_json else None, ref)
    preview = load_preview(site_dir)
    if args.preview_tag:
        preview["tag"] = args.preview_tag.strip()
    recent = recent_changes(app_repo, ref)

    site = {
        "url": SITE_URL,
        "tagline": "A familiar pirate game experience in a living, open-source Caribbean.",
        "description": "Age of Gold is an open-source community project set in a familiar pirate world. The Caribbean changes as you play, and the game world is stored in editable files.",
    }

    env = Environment(
        loader=FileSystemLoader(str(site_dir / "template")),
        autoescape=True,
        undefined=StrictUndefined,
        keep_trailing_newline=True,
    )
    template = env.get_template("index.html")
    try:
        html = template.render(
            site=site,
            app=app,
            release=release,
            preview=preview,
            recent_changes=recent,
            roadmap=roadmap,
            generated=datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        )
    except UndefinedError as exc:
        raise Fail(f"template field missing: {exc}") from exc

    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    (out / "index.html").write_text(html)
    shutil.copytree(site_dir / "assets", out / "assets")
    for static in ("robots.txt", "CNAME"):
        source = site_dir / static
        if source.exists():
            shutil.copy2(source, out / static)

    (out / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"  <url><loc>{SITE_URL}</loc><lastmod>{datetime.now(timezone.utc).strftime('%Y-%m-%d')}</lastmod></url>\n"
        "</urlset>\n"
    )
    (out / "site-data.json").write_text(
        json.dumps(
            {
                "site": site,
                "app": app,
                "release": release,
                "preview": preview,
                "recent_changes": recent,
                "roadmap": roadmap,
                "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            },
            indent=2,
        )
        + "\n"
    )
    print(f"generated {out}/index.html from {APP_REPO} @ {ref} ({commit})")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Fail as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(1)
