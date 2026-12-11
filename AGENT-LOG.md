# Agent log

## 2026-12-11 — cookie choice, opt-out by default

Two repositories were changed: this one and `cameronorr2011-beep/website-store`
(the store at https://store.orrbiologicals.com, cloned beside this one as
`.store/`). Both carry the same gate; the store copy is byte-identical.

### The gate

- `js/consent.js` is rewritten as a small, dependency-free gate. It loads
  synchronously from `<head>` before any other script, reads the first-party
  `ob-cookie-consent` record, and writes nothing until the visitor chooses.
  A missing record, a record older than 365 days, or a record from an unknown
  version means no choice: the bar shows and optional work stays off.
- Two one-click buttons, **Reject** and **Accept**, have identical size and
  styling on the first layer. Both are 44 px high. The bar is fixed to the
  bottom: 119 px high at 390 px, 70 px at 1440 px. It does not move the page.
  It is the first focus stop, names itself as a region ("Cookie choice") and
  is readable by a screen reader. Reject is not hidden behind a second screen.
- Ignoring the bar is Reject. No record is written and optional features
  cannot read or write storage. A test key and a test gated script do nothing.
- The choice record is `localStorage` under `ob-cookie-consent` with a
  timestamp and an `exp` timestamp one year later. Reject clears optional
  `localStorage` and `sessionStorage` records. The shop keys are never cleared.
- While no Accept exists, a guard on `Storage.prototype` allows only
  `ob-cookie-consent`, `orr-cart` and `orr-biologicals-store-v1`. That covers
  the game save, the Algal Digital Lab workspace, the literature cache and any
  future script, including minified bundles. Accept unlocks the rest.
- Accept also runs anything marked `type="text/plain" data-consent="…"` and
  any `[data-consent-src]`, then fires `ob-consent` on `window`. The PhycoLens
  page uses that event to load its map only after Accept.
- The footer has a "Cookie settings" link (`data-cookie-settings`) on the home
  footer, the shared footer and the store. It opens the same bar, shows the
  current choice, and offers Close. The script adds the link to the site footer
  on pages that do not have one; it never adds it to the cart drawer.
- `game/js/save.js` now asks `OBConsent.granted()` and still accepts the old
  `all` record.
- The asset URL is `?v=20261211d` on every page, so a returning browser does
  not keep an older gate.

### Coverage

- `tools/site/apply_consent.py` inserts the script after `<meta charset>` as
  the first executable script on all 69 public pages, including the 404, game,
  Digital Lab, applications, blog, articles and Algaephyte. It removes older
  copies and fails the build if a page has an ungated third-party script.
  `npm run build` runs it last.
- The store has its own `assets/consent.js` copy and a first-in-head script tag
  with an absolute privacy link.

### Checks

- `npm test`: 34 Python tests, simulation engine/persistence and game
  engine/atmosphere pass.
- `npm run build`: exit 0; `apply_consent.py` reports 69 pages and no ungated
  third-party script.
- Browser checks at 390 and 1440 px on the home page, Algaephyte and the store:
  the bar is at the bottom and does not overlap the header, the cart, the
  Algaephyte headline, either hero action or the 3D stage. At 390 px the
  lower Algaephyte hero ledger and status note sit beneath the fixed bar on
  the first screen; at 1440 px the status note does. Both scroll clear. No
  sideways scroll.
- Fresh visit: `document.cookie` is empty, no consent record, no optional
  storage; a test key and a test `type="text/plain"` script do nothing.
- Reject: record `choice: "reject"`, bar gone after reload, optional records
  cleared, cart still works, no cookie.
- Accept: record `choice: "accept"`, bar gone, a test gated script runs,
  optional storage works, no cookie.
- The footer link reopens the bar with "Current choice"; Close keeps the
  choice. Keyboard Tab reaches the buttons and Enter makes a choice.
- A record older than 365 days is ignored and the bar returns.
- Store cart: adding the f/2 bottle before a choice writes only
  `orr-biologicals-store-v1`, the badge shows 1, Reject keeps the cart and no
  optional key. Hiding the drawer and reopening it adds no cookie link.
- PhycoLens: before Accept the iframe has no `src` and makes no request to the
  map origin; after Accept it loads; after Reject it stays unloaded.
- Third-party requests before Accept are Google Fonts CSS/font files only.
  They set no cookies and are not analytics. No analytics, advertising, social
  or session-replay request appears in the site. The preview host injects its
  own Cloudflare Insights beacon; it is not in the site HTML and was not on
  orrbiologicals.com when checked.

### Deployed

- Main: `e8e2157` on GitHub, Hostinger build; a log-only follow-up records
  the live checks.
- Store: `d91369f` on GitHub, Hostinger build.
- Live main checked at 390/1440 on the home page and Algaephyte:
  `js/consent.js?v=20261211d`; no cookie, storage or analytics before Accept;
  Reject writes only the choice record; the footer link reopens. The only
  third-party requests are Google Fonts, which set no cookies.
- Live store: the HTML and `assets/consent.js` (SHA-256 `67e8822c…`) are served
  with the gate. The live browser check was stopped by Hostinger's "Just a
  moment" challenge, so the store's live layout was not re-checked; the same
  files were checked locally at 390/1440.

### Still open

- Google Fonts is still a third-party font request. It sets no cookies.
  Self-hosting the fonts would remove it.
- There is no real analytics service to unblock; the gate is tested with a
  synthetic gated script, not a live tracker.
- Cloudflare can add features at the edge outside this repo. The production
  page was checked and had no analytics beacon.
- The fixed bar overlays the bottom strip of whatever is in the viewport on
  the first screen: the Algaephyte ledger/note at 390 px, the status note at
  1440 px, and the home product cards at 390 px. Scrolling clears them.
  Lifting the Algaephyte hero content would need a layout change.

## 2026-12-11 — shop reachable from every page; Algaephyte page repaired

Two repositories were changed: `cameronorr2011-beep/website` (this repo) and
`cameronorr2011-beep/website-store` (the store at
https://store.orrbiologicals.com). The store repo was cloned beside this one as
`.store/` (git-ignored) and has its own log entry.

### 1. The Algaephyte page uses the home header

- `tools/site/build_research.py`: the `/algaephyte/` route now builds a
  commerce shell (`class="site-head"`, `.site-foot`, `styles.css`,
  `assets/cart.css`, `css/algaephyte.css`, `assets/cart.js`) instead of the
  legacy editorial shell. The header and footer are read from `index.html` at
  build time, so the home page is the only copy and the two cannot drift. The
  builder marks the Algaephyte link `aria-current="page"`. `design_system.apply()` leaves pages with
  `class="site-head"` alone, so the page keeps this shell on every build.
  The retired-anchor migration (`migrate_legacy_application_links`) now runs
  in this builder, because `apply()` no longer touches the page.
  The five-step sequence and the `Verify` step are written by the builder, so
  they survive the no-op `apply()`.
- `algaephyte/index.html` is regenerated from that builder.

### 2. Every shop link lands on a real place

- The shop nav on every page that carries it (home, 404, articles, company,
  phycolens, algae, culturekits) now points at the store. One exception: on
  `/algae`, the Algae item is a self-link with `aria-current="page"`, because
  that is the page you are on; on every other page it goes to the store shelf.
  The two product pages keep their own self-links in their body copy:
  - Algae → https://store.orrbiologicals.com/#shelf
  - Nutrient media → https://store.orrbiologicals.com/#media
  - Culture kits → https://store.orrbiologicals.com/#kit
- `index.html`: the hero button "Shop the strains" goes to the store shelf.
- `algae.html`: the nutrient-media section links to the 1 L f/2 product.
- `culturekits.html`: the hero and the closing call to action link to the
  store kit; "Order by email" stays as the fallback.
- The pages `/algae` and `/culturekits` still exist and still carry the
  details; the store is now the place to buy.

### 3. Algaephyte page UI

- `css/algaephyte.css` is rewritten as one page stylesheet. The page used to
  load ten sheets (extras, algaephyte, global, header, orr-home, animations,
  site-redesign, biological-cinema, home-rebrand, kitchen); it now loads
  `styles.css` (header, cart, footer), `assets/cart.css` and this file.
- Fixes:
  - one `h1`; a single type scale: body 17 px, 16 px on phones, notes 14 px,
    labels 11 px (the labels keep 11 px on phones);
  - even section rhythm: `--ap-gap` is the space between sections and each
    section takes half of it;
  - the reading section no longer overflows: `min-width:0` on grid children
    and the comparison table scrolls inside its own wrapper;
  - no sideways scroll at 390 px (the shell clips only the x axis);
  - the 3D stage has a fixed aspect ratio and the canvas fills it; the 2D
    schematic is shown at the right size when WebGL is missing
    (`js/algaephyte-app.js` adds `.is-fallback`);
  - the shared ambient field canvas (`ob-page-field`) is positioned fixed, so
    it no longer pushes the page down;
  - the primary button keeps dark text on its light fill.
- All content and the "research concept" wording are unchanged.

### 4. Nutrient media in the store

See `.store/AGENT-LOG.md`. Summary: a 1 L bottle of 500× f/2 concentrate at
$24, added to the shelf and to the cart catalogue. No existing price changed.

### 5. Shop bar in the store

See `.store/AGENT-LOG.md`. Summary: a strip under the store header with Algae,
Nutrient media, Culture kits and a link back to orrbiologicals.com.

### Checks

- `npm test` — Python suite, simulation and game tests pass.
- `npm run build` — cinema, SEO, simulation and game builds pass.
- Browser checks at 1440, 768 and 390 px: no sideways scroll, body text 16 px
  on the phone, the table scrolls inside its wrapper, the 3D canvas and the 2D
  fallback are sized to the stage, the cart opens on the Algaephyte page.
- Store: adding the f/2 bottle to the cart gives a $24.00 subtotal and one
  item; the shop bar links resolve.

### Deployed

- `main` on GitHub: `6f4edf9` (the shop links, the rebuilt Algaephyte page, the
  stylesheet, the builder and this log), pushed from this workspace. Hostinger
  builds `main` in about four seconds.
- The store repo was pushed too; see `.store/AGENT-LOG.md`. Its push from the
  workspace failed on credentials, so the same files went to `main` through the
  GitHub app. The store is live.
- Live checks after the deploy:
  - https://orrbiologicals.com/algaephyte/ has the home header: Algae,
    Nutrient media, Culture kits, Algaephyte, PhycoLens, Articles, About and
    the cart button;
  - the three shop links point at the store's `#shelf`, `#media` and `#kit`,
    and each one lands on its section there;
  - the f/2 bottle shows at $24 and adds one line at $24.00 to the store cart;
  - the Algaephyte page is 1425 px wide at a 1440 px viewport and 375 px wide
    at a 390 px viewport, so there is no sideways scroll.

### Still open

- The f/2 picture is a drawing, not a photograph of the shipped bottle. A real
  photo can replace `assets/images/f2-concentrate.svg` later.
- The Algaephyte header is the home header on a dark page, so its bar is
  near-black rather than the home page's pure black. The links, order and cart
  are the same.
