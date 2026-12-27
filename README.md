# ageofgold.org

The public project site for Age of Gold — *a familiar pirate game experience in a living, open-source Caribbean*.

The page is **generated**, not hand-written. Its facts come from the public
[`chezgoulet/age-of-gold`](https://github.com/chezgoulet/age-of-gold) repository
at a ref — the latest public release when one exists, otherwise `main` — and
from that release's GitHub metadata. The prose, design and roadmap cards live
here. Nothing about the app is copied by hand, so the version, links, release
notes and recent changes cannot drift from the source.

## Layout

```
template/index.html        the page, with Jinja2 fields
assets/css/site.css        the chart (ink + parchment, Cormorant + Inter)
assets/js/site.js          the slow hero sea (reduced-motion aware, pauses offscreen)
assets/img/                freshly captured in-engine screenshots, OG card
assets/fonts/              Cormorant Garamond & Inter (SIL OFL; licences alongside)
assets/logo.svg            the realistic struck gold doubloon (hero seal, OG)
assets/icon.svg            the simplified struck-coin mark for UI sizes
assets/favicon.svg         the bold coin mark (header, footer, favicon)
content/roadmap.json       roadmap cards — curated here, never on the app's tag
content/preview.json       the public preview build card (tag, play URL, caveat)
CNAME                      ageofgold.org for GitHub Pages
build/generate.py          reads app repo + release metadata, writes dist/
build/linkcheck.py         checks local links, anchors and CSS assets
build/requirements.txt     Jinja2
.github/workflows/site.yml build and deploy to GitHub Pages
robots.txt                 static, copied into dist/
dist/                      generated; never committed
```

## Building locally

```sh
python3 -m venv .venv && . .venv/bin/activate
pip install -r build/requirements.txt
git clone --depth 1 https://github.com/chezgoulet/age-of-gold /tmp/age-of-gold
python3 build/generate.py --app-repo /tmp/age-of-gold --ref main --out dist
python3 build/linkcheck.py dist
python3 -m http.server 8000 --directory dist
```

With a release present, pass its metadata too:

```sh
gh release view v1.0.0 --repo chezgoulet/age-of-gold \
  --json tagName,publishedAt,name,url,body > /tmp/release.json
python3 build/generate.py --app-repo /tmp/age-of-gold --ref v1.0.0 \
  --release-json /tmp/release.json --out dist
```

The generator reads with `git show <ref>:<path>`, so only committed content
counts. It fails loudly on a missing source, a missing template field, a bad
roadmap entry or an unresolved placeholder; `linkcheck.py` fails on a missing
asset or anchor.

## How it updates

- **Preview build:** `content/preview.json` names the playable preview and its tag; the
  page links it from the hero, nav, log and footer, clearly labelled as a preview,
  not the 1.0 release. The build itself is published from `chezgoulet/age-of-gold`
  by its Pages workflow to `https://play.ageofgold.org/`.
- **New release:** when the app cut a release, the site's `site` workflow
  rebuilds from its tag and pulls its release notes. The app release workflow
  can trigger it immediately with a `repository_dispatch` of type
  `age-of-gold-release` and `client_payload.tag`; the daily schedule is the
  backstop.
- **No release yet:** the build runs from `main`, says *no public release yet*
  and shows the most recent commits as the live ship's log. The first release
  tag automatically moves the page into its release state.
- **Roadmap:** edited in `content/roadmap.json` in this repository — a roadmap
  card is a promise, and belongs where it can be edited after a tag is frozen.
  The page states no dates.
- **Prose, design, screenshots:** edited here. Screenshots were captured on
  2026-12-25 from the current development build (`feat/living-caribbean` preview
  on Sasquatch) and are labelled as development-build captures. Replace them
  when the look moves; do not let the old captures come back.
- **Mark:** a realistic struck gold doubloon with a skull and crossbones:
  reeded edge, raised rim with `AGE OF GOLD` and `1680`, cast-metal relief and
  patina. `logo.svg` is the detailed coin (hero seal, OG); `favicon.svg` and
  `icon.svg` drop the lettering and grain so the mark survives header/favicon
  sizes; `og.png` carries the coin, wordmark and line.

## Deploy

The workflow builds `dist/` and deploys it as a GitHub Pages artifact. The
repository has **Settings → Pages → Build and deployment → Source: GitHub
Actions**. DNS is managed in the House Linode account: apex A/AAAA records to the
four GitHub Pages addresses and `www` CNAME to `chezgoulet.github.io`; the Pages
custom domain is `ageofgold.org`. Until the registry nameserver change finishes
propagating, the project URL `https://chezgoulet.github.io/ageofgold.org/` serves
the same build. The playable preview uses `play` CNAME to `chezgoulet.github.io`
on the `chezgoulet/age-of-gold` Pages site.

## Copy rules

- Lead with **A familiar pirate game experience in a living, open-source
  Caribbean.** Never name the game that inspired it.
- Open source and community first: public source, public roadmap, contributors
  wanted. Do not name the people or the House; this is the project's voice.
- Modding is a first-class citizen. Plain data today; the full surface and
  tools are the 1.1 milestone, stated as such.
- No dates, no financial or community promises, no status claims the repository
  does not support. `No public release yet` stays until there is a release tag.

## Before a public launch

The app's `main` branch does not currently carry a `LICENSE` file. The site
calls the project open source (the repository is public); before promoting it
widely, add the decided MIT licence to `chezgoulet/age-of-gold`, and consider
surfacing the licence here once the generator can read it.
