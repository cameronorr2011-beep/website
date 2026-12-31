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
| `homepage.html` | Generated mirror of `index.html` served at `/homepage`. |
| `tools/arcade/` | Arcade source: config, feed fetch, builder, CSS/JS, guides, data (`data/games-1.json` ... `games-4.json` hold the snapshot in four reviewable parts). |
| `tools/test_arcade.py` | Tests for the switch, mirror, catalog, metadata and links. |

`index.html` (the old homepage) and every existing page, including the store
links and store.orrbiologicals.com, are not changed.

## Switch back to the normal homepage

1. Delete `.arcade-live`.
2. Commit and push to `main` (Hostinger deploys `public_html`).

That is the whole switch. No rebuild is needed: `.htaccess` stops matching the
arcade rules, `/` serves `index.html` again, `/homepage` answers `301 -> /`,
and `/arcade*` stays hidden. The old anchor redirects (`/faq`, `/about`, ...)
point at `/homepage#...`, and browsers keep the `#fragment` across the 301, so
they still land on the right section of the restored homepage.

To switch the arcade on again, restore `.arcade-live` and push.

Small leftover while the arcade stays off: `robots.txt` still lists
`https://orrbiologicals.com/arcade-sitemap.xml`, which answers 404 once the
flag is gone (delete that line if the arcade will not return), and the old
`sitemap.xml` lists `/` rather than `/homepage` (the mirror is linked from
every arcade page and sets canonical `/homepage`).

## Rebuild the arcade

```sh
npm run arcade:build          # node tools/arcade/build.mjs -> arcade/
npm run arcade:mirror         # python3 tools/site/build_homepage_mirror.py -> homepage.html
npm run build                 # full site build, includes both steps above
npm run arcade:fetch          # refresh data/games-1..4.json from the public feed (network)
```

`arcade/`, `homepage.html` and `ads.txt` are generated, but they are committed
so Hostinger can serve them. Every push and pull request runs the read-only
`validate` job in `.github/workflows/seo-checks.yml` (build, determinism,
Python tests, `npm test`, script syntax). Only when that passes, a separate
`publish` job on pushes to `main` (the only job with `contents: write`) rebuilds
and, if the build changed any generated file, commits that fresh output back to
`main` as a build bot and proves the tree is deterministic. Edit `tools/arcade/`
or `index.html` and push; do not edit `arcade/` or `homepage.html` by hand.

## GameMonetize configuration (what Cameron must paste)

The feed is public: games already load with GameMonetize's own in-game ads, and
no key is needed for that. Cameron added the GameMonetize publisher `ads.txt`
for `orrbiologicals.com` on 2026-12-30; its lines are now kept in
`tools/arcade/config.mjs` -> `gamemonetize.adsTxtLines` and the build writes the
root `ads.txt` from that list. To finish the **publisher share** setup:

1. Sign in at https://gamemonetize.com as a Publisher.
2. Check that `orrbiologicals.com` is listed under Publisher > Websites and
   approved. GameMonetize does not pay on free subdomains; the root domain is
   required.
3. If the dashboard shows a website/site id or verification meta tag, paste it
   into `gamemonetize.publisherSiteId` / `gamemonetize.verificationMeta`.
4. If the dashboard shows more `ads.txt` lines, add them to
   `gamemonetize.adsTxtLines`, run `npm run arcade:build`, commit, push.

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
- `tools/static-server.mjs` mirrors the `.htaccess` switch for local audits.
- `lighthouserc.json` audits `/`, `/homepage`, `/category/action/`, `/algae`,
  `/culturekits`; `tools/a11y-audit.mjs` adds a game page and a guide page.
