# FizzArcade at orrbiologicals.com (temporary)

FizzArcade is a static, dark, mobile-first free arcade built from the public
GameMonetize feed. It is served at the root of https://orrbiologicals.com for a
short time while the Orr Biologicals homepage lives at
https://orrbiologicals.com/homepage.

## Files

| Path | What it is |
| --- | --- |
| `.arcade-live` | Flag file. Present = arcade at `/`, old homepage at `/homepage`. |
| `.htaccess` | Apache rules that switch the root, map arcade routes and assets. |
| `arcade/` | Generated arcade output (committed). Never served from `/arcade/`. |
| `arcade/arcade-build.txt` | Generated SHA-256 marker of the arcade tree, served at `/arcade-build.txt` while live. Mirrors and CI compare it with the main site. |
| `homepage.html` | Generated mirror of `index.html` served at `/homepage`. |
| `tools/site/apply_arcade_links.py` | While the flag exists, points old-site root links, breadcrumb Home items and Organization/WebSite JSON-LD at `/homepage` (reverses when the flag is gone). |
| `tools/arcade/` | Arcade source: config, feed fetch, builder, mirror builder, mirror check, CSS/JS, guides, data (`data/games-1.json` ... `games-4.json` hold the snapshot in four reviewable parts). |
| `tools/arcade/build-mirror.mjs` | Stages the path-prefixed GitHub Pages copy in `.mirror-site/` (ignored). Canonical links stay on `https://orrbiologicals.com/`. |
| `tools/arcade/check-mirrors.mjs` | Live check: the main site and every mirror in `config.mirrors` must answer and serve the same build hash and assets. |
| `.github/workflows/mirror-pages.yml` | Rebuilds `.mirror-site/` from `main`, deploys GitHub Pages, then runs the mirror check. |
| `tools/test_arcade.py` | Tests for the switch, mirror, catalog, metadata and links. |

`index.html` (the old homepage) is not changed. While `.arcade-live` exists,
`tools/site/apply_arcade_links.py` points old-site root links, breadcrumb Home
items and Organization/WebSite JSON-LD ids and urls at `/homepage`, and back
to `/` when the flag is gone. Page content, store links and
store.orrbiologicals.com are untouched.

## Switch back to the normal homepage

1. Delete `.arcade-live`.
2. Commit and push to `main` (Hostinger deploys `public_html`).

That is the whole switch. No rebuild is needed: `.htaccess` stops matching the
arcade rules, `/` serves `index.html` again, `/homepage` answers `301 -> /`,
and `/arcade*` stays hidden. The old anchor redirects (`/faq`, `/about`, ...)
point at `/homepage#...`, and browsers keep the `#fragment` across the 301, so
they still land on the right section of the restored homepage.

To switch the arcade on again, restore `.arcade-live` and push.

While the flag exists, `tools/site/build_seo.py` lists `/homepage` in the old
`sitemap.xml` instead of `/` (which now serves the arcade), and checks that
`homepage.html` keeps canonical `/homepage` and stays indexable.
`arcade-sitemap.xml` lists `/` plus every indexable arcade page. With the flag
gone, the old sitemap lists `/` again and drops `/homepage` (which 301s to
`/`). On the next build (the CI run on the push that deletes the flag),
`apply_arcade_links.py` puts old-page root links and JSON-LD back on `/`. Small leftover while the arcade stays off: `robots.txt` still lists
`https://orrbiologicals.com/arcade-sitemap.xml`, which answers 404 once the
flag is gone (delete that line if the arcade will not return).

## Mirrors and the backup page

`tools/arcade/config.mjs` has one `mirrors` list. Each entry has `id`, `name`,
`url` and `host`; only list live, working mirrors.

The build writes two things from that list:

- `/backup/` (`arcade/backup/index.html`): a small `noindex,follow` page that
  lists the main site and every mirror, with the real URLs and a plain title.
  It is not in `arcade-sitemap.xml`. Every arcade page has a small footer link
  `Site blocked?` to it.
- A GitHub Pages copy of the arcade built by `tools/arcade/build-mirror.mjs`
  from the same `arcade/` tree. It reads the path prefix from the mirror URL
  (here `/website/`), prefixes local links, scripts and the font URL, renames
  `assets/` to `arcade-assets/` (GitHub Pages has no rewrite rules), and leaves
  every canonical, `og:url`, JSON-LD URL and `/homepage` link on
  `https://orrbiologicals.com/`.

`.github/workflows/mirror-pages.yml` runs on pushes to `main` that touch the
arcade, on a daily schedule and on demand. It builds the arcade and
`.mirror-site/`, deploys that folder to GitHub Pages (enabled for this repo
with the workflow build type), then runs `check-mirrors.mjs --wait 480`. The
check waits for the Hostinger deploy and compares:

- main `https://orrbiologicals.com/arcade-build.txt` and
  `/arcade-assets/app.js` with the local build (Cloudflare can challenge HTML
  fetches from scripts, but serves these static files);
- each mirror home page: HTTP 200, canonical `https://orrbiologicals.com/`,
  same title and H1 as the local home page;
- each mirror `arcade-build.txt`, `styles.css`, `app.js`, `player.js` and one
game page: same build marker, same asset bytes after removing the mirror path
prefix, same title and canonical as the main site/local build.

The workflow fails when a listed mirror is down, stale or points its canonical
away from the main site. When `.arcade-live` is absent (arcade switched off),
the workflow skips the deploy and check, and `check-mirrors.mjs` prints SKIP
and exits 0.

Working mirror today: `https://cameronorr2011-beep.github.io/website/`
(GitHub Pages, deployed by `mirror-pages.yml`). Cloudflare Pages, Vercel and a
second hostname on the orrbiologicals.com zone are not deployed here because
this repo has no Cloudflare/Vercel token and the Hostinger API returned
Unauthenticated; add them later the same way: deploy the `.mirror-site/` build
to the new URL (or a root-hosted copy if the URL has no path prefix), add the
entry to `config.mirrors`, rebuild and push. Do not list a mirror until it is
live; the CI check enforces it.

## SEO choices for the arcade

- Game notes are written by FizzArcade in `tools/arcade/lib/copy.mjs` from
  facts we hold (title, shelves, tags, two-player flag, the developer's
  controls, frame size, snapshot date). The raw GameMonetize feed description
  is never published: every embedding site gets the same text.
- Each indexable page has one H1, a unique title, a unique meta description
  (100-160 characters) and a self-referencing canonical. Game and category
  pages add their own `page-foot` paragraph and the home page adds a "How
  FizzArcade works" block.
- Every non-home page has a visible breadcrumb trail with `BreadcrumbList`
  JSON-LD. Game pages carry `VideoGame` (with the rewritten description,
  `playMode` set from two-player and Multiplayer tags, and `numberOfPlayers`
  when the player count is known) and `FAQPage` schema
  that matches the visible questions; category, guides and index pages use
  `CollectionPage`/`ItemList`; guides use `Article`.
- Every page carries a visible footer button back to the Orr Biologicals
  homepage (`/homepage`), and the home page repeats that link in its editorial
  block. The arcade root carries no algae keywords.
- `/search/`, `/favorites/`, `/recently-played/` and `/backup/` stay
  `noindex,follow` and are left out of the sitemap. All 215 game pages, 12
  category pages, the guides and the info pages are in `arcade-sitemap.xml`.
- Mirrors serve the same pages with the same canonical links on
  `https://orrbiologicals.com/`, so search engines keep the main site as the
  canonical copy. The mirrors do not hide their host and add no tracking.
- Game frames load only after Play, use the official
  `https://html5.gamemonetize.co/<id>/` URL, and send the page origin as
  referrer (`strict-origin-when-cross-origin`). No CSP, `X-Frame-Options` or
  no-referrer rule blocks them.

## Rebuild the arcade

```sh
npm run arcade:build          # node tools/arcade/build.mjs -> arcade/ (includes backup page and build marker)
npm run arcade:mirror         # python3 tools/site/build_homepage_mirror.py -> homepage.html
npm run arcade:links          # python3 tools/site/apply_arcade_links.py -> old-page links/JSON-LD for /homepage
npm run arcade:mirrors        # build arcade/ and .mirror-site/ for GitHub Pages from config.mirrors
npm run arcade:mirrors:check  # check main and listed mirrors live (add -- --wait 480 to poll)
npm run build                 # full site build, includes the steps above
npm run arcade:fetch          # refresh data/games-1..4.json from the public feed (network)
```

`arcade/`, `homepage.html` and `ads.txt` are generated, but they are committed
so Hostinger can serve them. Every push and pull request runs
`.github/workflows/seo-checks.yml`: install locked dependencies, build, on
pushes to `main` commit any regenerated output (`arcade/`, `sitemap.xml`,
`homepage.html`, `ads.txt`, rebuilt pages, old pages with `/homepage` links
and JSON-LD) back to `main` as a build bot, prove
the tree is deterministic, run the Python test suite, `npm test` and the script
syntax checks. Edit `tools/arcade/`, `tools/site/` or `index.html` and push; do
not edit `arcade/` or `homepage.html` by hand.

## GameMonetize configuration (what Cameron must paste)

The feed is public: games already load with GameMonetize's own in-game ads, and
no key is needed for that. Cameron committed `ads.txt` on 2026-12-30 with the
`#GameMonetize.com` comment and two Google lines; those lines live in
`tools/arcade/config.mjs` -> `gamemonetize.adsTxtLines` and the build writes
the root `ads.txt` from that list. Both `https://orrbiologicals.com/ads.txt`
and `https://www.orrbiologicals.com/ads.txt` (301 to the root host) return the
same file. To finish the **publisher share** setup:

1. Sign in at https://gamemonetize.com as a Publisher.
2. Open **Account > ads.txt** ("Websites and Ads.txt Management") and add
   `orrbiologicals.com` if it is not listed yet. New sites are reviewed; the
   root domain is required because GameMonetize does not pay on free
   subdomains.
3. Copy the ads.txt snippet shown on that page exactly as it appears (every
   line, comment lines included). Paste it into `gamemonetize.adsTxtLines` in
   `tools/arcade/config.mjs`. Do not retype or invent lines; keep lines from
   other networks. Run `npm run arcade:build`, commit, push. CI rebuilds and
   publishes `/ads.txt` in one step.
4. Check the "Ads.txt authorized" column on the same page after deploy; it
   shows "Verified" when the live file matches the snippet.
5. If the dashboard shows a website/site id or verification meta tag, paste it
   into `gamemonetize.publisherSiteId` / `gamemonetize.verificationMeta`.

Optional slots in `tools/arcade/config.mjs`:

- `ads.enabled` + `ads.client` + `ads.slots.*`: AdSense display slots. Nothing
  loads until all three are set; slots sit outside the game frame and are
  labelled "Advertisement".
- `analytics.cloudflareToken`: Cloudflare Web Analytics (cookieless).
- `searchConsoleVerification`: Google Search Console HTML-tag code.

## Publishing rules

- No bots, no paid traffic, no click-rings, no auto-play. Ads must stay visible.
- Games only come from the GameMonetize feed after screening (no adult, gore,
  gambling, crypto, IP lookalike or toddler titles) and live link checks.
- Do not edit generated files in `arcade/` by hand; edit `tools/arcade/` and
  rebuild.

## Checks

- `npm run build` (deterministic), `python3 -m unittest discover -s tools -p 'test_*.py'`,
  `npm test`, `npm run audit:a11y` (axe) and `npm run audit:lh` (Lighthouse).
- `npm run arcade:mirrors:check` checks the live main site and every mirror in
  `config.mirrors`; the `FizzArcade mirror (GitHub Pages)` workflow runs it
  after each deploy and daily.
- `tools/static-server.mjs` mirrors the `.htaccess` switch for local audits.
- `lighthouserc.json` audits `/`, `/homepage`, `/category/action/`, `/algae`,
  `/culturekits`; `tools/a11y-audit.mjs` adds a game page and a guide page.
