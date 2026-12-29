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
assets/img/                fresh in-engine captures (coast, dock, sea, street, town), coin icons, OG card, trailer poster
assets/video/              the 60-second trailer, 720p web copy (21 MB)
assets/fonts/              IM Fell Great Primer SC (title), Cormorant Garamond & Inter; SIL OFL licences alongside
assets/img/coin-seal.png   the Blender-rendered carved doubloon (hero seal)
assets/img/og.png          1200x630 social card built with the rendered coin
assets/img/coin-icon.png   cropped rendered doubloon for the header/footer mark
assets/img/favicon.png     small-scale cropped doubloon favicon
assets/apple-touch-icon.png  180px touch icon on ink
content/roadmap.json       roadmap cards — curated here, never on the app's tag
content/preview.json       the public preview card's label, URL, caveat and fallback tag
build/latest_tag.py        picks the latest v* tag, including draft release candidates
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

- **Preview build:** `play.ageofgold.org` is redeployed from `chezgoulet/age-of-gold`
  `main` on every push by that repository's Pages workflow. The site's preview card
  takes its tag from the app tag the build follows (`--preview-tag`); the tag in
  `content/preview.json` is only the fallback for a bare local `main` build.
- **New release candidate or release:** the site follows the latest app `v*` tag,
  including drafts. To hold the preview on a known-good candidate during a rollback,
  set the repository variable `PREVIEW_TAG` to that tag (`gh variable set PREVIEW_TAG
  --body v1.0.0-rc.9`); the workflow prefers it over the latest tag, and a schedule
  run cannot jump back to the bad one. Delete or update the variable when the next
  good candidate is ready. A manual dispatch/input still takes precedence for a one-off build.
  The app's
  package workflow dispatches `age-of-gold-release` (`client_payload.tag`) as soon
  as the draft packages are uploaded, and the `Notify the public site` workflow
  dispatches it again when a draft is published; the daily schedule is the backstop.
  Published releases add their notes; a draft tag shows the preview card and ship's log.
- **Roadmap:** edited in `content/roadmap.json` in this repository — a roadmap
  card is a promise, and belongs where it can be edited after a tag is frozen.
  The page states no dates.
- **Prose, design, screenshots:** edited here. The page copy was edited by a
  Muse Ember 1.1 copy pass on 2026-12-27 to remove formulaic antitheses and
  tighten the voice. The gallery captures were refreshed on 2026-12-27 from
  the rc.3 build (`v1.0.0-rc.3`) using the HUD-free survey camera, resized to
  1600×900 WebP, and are labelled as development-build captures. Replace them
  when the look moves; do not let the old captures come back.
- **Trailer:** the second-cut 60-second trailer, filmed from rc.9 (`5ba0ca8`), plays in
  the `#trailer` section from `assets/video/age-of-gold-trailer-720p.mp4` with the new
  `trailer-poster.webp`. Recut it from the build at every big release; keep the web copy
  small and the 1080p master out of git.
- **Mark:** a carved skull-and-crossbones gold doubloon, modelled and rendered
  in Blender through the Blender MCP as `assets/img/coin-seal.png` (2048 px
  source; 512 px here). The scene and renders live with the art lane on
  Sasquatch. The old vector coin marks are retired; every icon family member now
  derives from the render. `coin-icon.png` is the 80% crop for the 36px
  header/footer mark, `favicon.png` is a tighter skull crop for browser tabs,
  and `apple-touch-icon.png` puts the mark on ink for touch screens. `og.png` is the 1200x630 social card with the
  rendered coin and wordmark.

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
