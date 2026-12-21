# Agent log

## 2026-12-21 — preorder option per product

Two repositories: this one and `cameronorr2011-beep/website-store` (cloned at
`.store/`).

- Store (`assets/store.js`): each product in `CATALOG` has `preorder: false`
  and `ships: ""`. Setting `preorder: true` and adding a ship date or window
  turns it on. The script then adds a **Preorder** badge and a short ship line
  to the product card, a preorder tag on the cart line, a note under the cart
  subtotal, and tags each preorder line, the subtotal and the subject in the
  order email. Normal cart, checkout and in-stock orders are unchanged.
- Store (`assets/store.css`): badge, ship line, cart tag and cart note styles
  in the existing palette and mono type.
- Store (`index.html`): `store.css` and `store.js` versions bumped to
  `20261221a`.
- Main site (`store.html`): added `.shop-card__preorder` and
  `.shop-card__ship` styles for a preorder card, ready to use when an item is
  marked. No product, price or copy changed.
- No product is marked preorder yet; the store's `CATALOG` and the main
  `/store` cards stay in stock until Cameron picks items and ship dates.

### How to mark a product

1. In `.store/assets/store.js`, find the product in `CATALOG` and change
   `preorder: false` to `preorder: true`. Optionally set `ships` to plain text
   like `"Ships January 12"` or `"Ships in 2–3 weeks"`. Leave `ships: ""` for
   “Ships later”.
2. On `/store` in `store.html`, add the badge and ship line to the same card
   and change its JSON-LD availability to `https://schema.org/PreOrder`.
3. Bump the `?v=` version on `store.css` and `store.js` in the store's
   `index.html`.

## 2026-12-21 — plain-language copy rework and real photos

- Rewrote public copy across the homepage, store, algae, culture kits, company,
  PhycoLens, 404, articles, research topics, applications, blog notes, projects
  and support pages: short sentences, active voice, headings that name the topic.
  Removed slogans and vague phrases such as "built in the open", "evidence-led
  dossiers", "pillar", "honest", "bounded", "the mechanism, the evidence" and
  "Bench" as a brand metaphor. Facts, prices ($15/$20/$35/$24/$10), links and
  strain names are unchanged. T-Iso is written as *Tisochrysis lutea* (T-Iso)
  everywhere; the kit lists the same eight items on `/store` and `/culturekits`.
- Header and footer shells rewritten once in `sections/` and applied to legacy
  pages by `design_system.build()`; the navigation callout now says the live
  cultures, f/2 and kits are for sale in the store.
- Graphics: removed the sitewide ambient canvas and the legacy hero canvases,
  replaced the homepage immersion art, kit shelf drawing and Algaephyte 3D
  canvas with real photos or a labelled generated concept image. New real photos
  live in `assets/real/` with licences in `assets/real/CREDITS.md`; article
  Wikimedia hotlinks are now self-hosted. Added real banners to the cultivation,
  photobioreactor and algae biotechnology topic pages and the bivalves guide.
  Generated images: `assets/images/kit-flatlay.jpg`, `algaephyte-concept.jpg`,
  both labelled as generated on their pages.
- Fixed `js/animations.js` so existing `.rv` elements (Cyanoflow) get the `.in`
  class and become visible. `/algaephyte/` example model copy kept and still
  runs from `js/algaephyte-app.js`. Build and `npm test` pass.
- `video/` and `.tmp/` remain scratch and are not committed.

## 2026-12-13 — one Store link, the three shop links removed

- Removed Algae, Nutrient media and Culture kits from the primary header on
  the 20 `site-head` pages. Store is now the only shop link there, followed by
  Algaephyte, PhycoLens, Articles and About. The shared header (50 pages) and
  the game and algae-growth navs already carried Store only.
- Removed the same three links from the shop bar on `/store` (it keeps the
  Shop label and `Cart in the store ↗`) and from the store subdomain's shop
  bar (it keeps Shop and `All three on one page →`).
- Removed every `/algae`, `/algae#…` and `/culturekits` link from the footer
  link lists on every page, including the store subdomain's footer. The
  footer's Store link now points at `/store` everywhere.
- The store subdomain's header also lost its Algae dropdown and its Culture
  kits link; it keeps Blends, Store, Articles, About and the cart.
- No page or product was deleted. `/algae`, `/algae#media` and `/culturekits`
  still load, and each now carries a strip under the header: “All three groups
  are in the store — Open the store →”. No redirect was added, so the detail
  pages and their anchors keep working.
- `/store` keeps all three groups and the section jumps inside the page: the
  hero buttons go to `#algae`, `#media` and `#kits`, and each card links to its detail
  page. Prices and names are unchanged.

## 2026-12-13 — one store page, Store in every header

Two repositories were changed: this one and `cameronorr2011-beep/website-store`
(the store at https://store.orrbiologicals.com, cloned beside this one as
`.store/`).

### The problem

The shop was split. The homepage header jumped straight into three store
sections (Algae, Nutrient media, Culture kits) on the store subdomain, and no
page called the shop a shop: there was no store page on the main domain and no
Store link in the header. A visitor had to click one of the three sections
before any shop appeared.

### One page

- `store.html` is the new store at https://orrbiologicals.com/store. It holds
  all three groups in one place, in the site's existing black, white and cream:
  - live algae: `Nannochloropsis oculata` and `Tisochrysis lutea` (T-Iso),
    16 oz with 50 mL of f/2 at $15, or $20 with 1,000 g of marine salt;
  - nutrient media: `f/2 Nutrient Media`, 1 L of 500× concentrate at $24, and
    the spare 50 mL bottle at $10;
  - culture kits: the one-gallon `One-gallon culture kit` at $35, with the
    carboy, starter, f/2, salt, pump, airline, LED and Secchi stick listed.
- Every name and price is copied from the pages that already sold it; no
  product was added and nothing was repriced. The 50 mL bottle is ordered by
  email because the store cart has no 50 mL line; the 1 L bottle, both strains
  and the kit open the store cart at their own product.
- The page is a file (`store.html`, clean URL `/store`), not a directory, so
  `/store` needs no trailing-slash redirect and matches `/algae` and
  `/culturekits`. It carries its own title, description, breadcrumb and an
  ItemList of the five items. The build adds it to the sitemap (63 URLs).
- The page has no cart button of its own: the header cart on the other pages
  reads the main site's `orr-cart`, which is not the store's cart, so on this
  page it would only ever show zero. The shop bar's `Cart in the store ↗` is
  the one path to the cart. The four product buttons say `Choose in the store ↗`
  and open the store at that item, where the quantity and the salt bundle are
  chosen; the 50 mL bottle is ordered by email.

### Navigation

- A `Store` link now comes first in the primary header on every public page.
  The two main shells are covered: the 20 commerce pages with `site-head` (home,
  store, algae, culturekits, phycolens, company, 404, the article pages) and the
  48 generated pages that use `sections/header.html`/`sections/footer.html`.
  The two immersive surfaces keep their own navs and got a Store link too: the
  game's nav and mobile menu, and a `↗ Store` link in the algae-growth footer.
- On the `site-head` pages the three section links now read
  `/store#algae`, `/store#media` and `/store#kits`, so they still jump into the
  shop, and the shop is the same page. On the shared shell, `Store` sits first
  in `.nav-links` and first in the mobile menu, and the shared footer lists it
  under Divisions.
- The homepage hero button now reads `Shop the strains` and goes to
  `/store#algae`; the footer has `Store — algae, media and kits` next to the
  standalone store and the blends. `algae.html` links its 1 L line to
  `/store#media` instead of the subdomain.
- On a phone the `site-head` nav takes two rows and `Store` is in the first
  one; the shared shell hides its links under a `Menu` button and `Store` is the
  first item there.

### The two shops

**Choice: the separate store stays as the cart and checkout behind the one
page.** One page is the shopfront: it lists all three groups, the prices and
what is in each box, and every buy button opens the working cart at the right
product. Rebuilding that cart on the main site would mean a second copy of
`store.js` (its catalogue, line validation, quantities and order-email builder)
in a second repository, with two browser carts and two places to break a live
checkout, to gain nothing a visitor can see; the standalone store already does
that job, and it also holds the two made-to-order blends that are not part of
the three groups.

### The standalone store

- `store/index.html` there: the shop bar's `Shop` label and its right-hand link
  now go to https://orrbiologicals.com/store (`All three on one page →`); the
  section links stay as jumps inside the store.
- Its footer gets `One page — algae, media and kits`, also to `/store`.

### Checks

- `npm ci`, then `npm run build`: exit 0. `Consent gate: 70 public pages`
  (69 + the new store page), `SEO build: 63 canonical indexable sitemap URLs`.
- `npm test`: 34 Python tests, the simulation engine and persistence suites and
  the Cyanoflow engine and atmosphere suites all pass.
- Browser, 1440 × 900 and 390 × 844 on the local build:
  - `/store`: one `h1`, the three group anchors present, no horizontal overflow
    (document 1425 px at 1440, 375 px at 390), `Store` marked current, all eight
    header links plus the cart in one row at 1440 and two rows at 390;
  - home: `Store` first in the header at both widths; clicking `Algae` loads
    `/store#algae` and the section lands at y = 112 px, clear of the sticky
    header;
  - an article page (`/articles/f2-medium`) and a shared-shell page
    (`/applications/phytoplankton-for-bivalves/`) both show `Store`; at 390 the
    `Menu` opens with `Store / live algae, media and kits` first;
  - cards and kit checked at 1440; product names, prices and kit contents read
    as written above.
- Local store clone: the shop bar's `Shop` and `All three on one page →` point
  at `/store`, the footer link is there, the bar wraps to a second line at 390.
- The game page and the algae-growth page were checked for the new Store link
  in their own navs; the build does not rewrite either shell.
- The consent gate still injects exactly one `js/consent.js` tag into
  `store.html`; the new page is covered by the same opt-out bar.

### Known limits

- The cart is on the other domain. A visitor who adds a bottle is handed to
  `store.orrbiologicals.com`, which is where the cart lives; the two carts are
  not merged and cannot share `localStorage` across domains.
- The fixed consent bar still covers the bottom of the first screen, so on a
  phone the store's hero buttons sit under it until the page is scrolled or the
  bar is answered. This is the same bar reported on 2026-12-11.
- The live store could not be viewed in the browser during the consent work
  because Hostinger served its `Just a moment…` challenge; the HTML was checked
  with curl instead.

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
