#!/usr/bin/env python3
"""Verify that every local href, src and anchor in dist/index.html resolves."""
from __future__ import annotations

import argparse
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class Collector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.hrefs: list[str] = []
        self.srcs: list[str] = []
        self.ids: set[str] = set()

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if "id" in data:
            self.ids.add(data["id"])
        if "href" in data:
            self.hrefs.append(data["href"])
        if "src" in data:
            self.srcs.append(data["src"])


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("dist")
    args = parser.parse_args()
    dist = Path(args.dist)
    index = dist / "index.html"
    if not index.exists():
        print(f"error: {index} does not exist", file=sys.stderr)
        return 1
    html = index.read_text()
    for token in ("{{", "{%", "{#"):
        if token in html:
            print(f"error: unresolved template marker {token} in index.html", file=sys.stderr)
            return 1
    c = Collector()
    c.feed(html)
    errors: list[str] = []
    for ref in c.hrefs + c.srcs:
        if not ref or ref.startswith(("http://", "https://", "mailto:", "tel:", "data:")):
            continue
        parts = urlsplit(ref)
        if not parts.path and parts.fragment:
            if unquote(parts.fragment) not in c.ids:
                errors.append(f"missing anchor target #{parts.fragment}")
            continue
        path = unquote(parts.path)
        target = dist / path.lstrip("/") if path.startswith("/") else (dist / path).resolve()
        if not target.exists():
            errors.append(f"missing local file {ref} -> {target}")
        if parts.fragment and target.suffix == ".html":
            target_html = target.read_text()
            if f'id="{unquote(parts.fragment)}"' not in target_html:
                errors.append(f"missing anchor target #{parts.fragment} in {target.name}")
    # local assets referenced from the stylesheet
    for css in (dist / "assets" / "css").glob("*.css"):
        for url in re.findall(r'url\(["\']?([^"\')]+)["\']?\)', css.read_text()):
            if url.startswith(("http://", "https://", "data:")):
                continue
            target = (css.parent / url).resolve()
            if not target.exists():
                errors.append(f"missing CSS asset {url} -> {target}")
    if errors:
        for e in errors:
            print(f"error: {e}", file=sys.stderr)
        return 1
    print(f"linkcheck: {len(c.hrefs)} hrefs, {len(c.srcs)} srcs, {len(c.ids)} ids OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
