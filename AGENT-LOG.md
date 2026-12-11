# Agent log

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
