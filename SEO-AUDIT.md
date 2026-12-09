# Orr Biologicals — SEO audit and click fixes

**Audit date:** 2026-12-09
**Property:** https://orrbiologicals.com/ (Search Console URL-prefix property)
**Shop:** https://store.orrbiologicals.com/
**Scope:** every public HTML page, the shop pages, the guide pages, robots, sitemap, schema, internal links, and the Search Console query data for the last three months.

---

## 1. Bottom line

The site is technically healthy and it already ranks. The problem is that
**the search result is not worth clicking**.

Search Console, last three months, web search:

| Metric | Value |
|---|---|
| Clicks | 55 |
| Impressions | 2,860 |
| Average CTR | 1.9% |
| Average position | 9.5 |
| Queries | 114 |
| Queries with at least one click | 3 |

Average position 9.5 means the pages sit on page one. A CTR of 1.9% at that
position means almost nobody picks the result. Seven queries alone produced
200 impressions and **zero clicks**:

- spirulina harvesting cloth — 66
- spirulina harvesting — 34
- how to harvest spirulina — 27
- spirulina starter culture — 15
- pavlova lutheri — 14
- analysis of algae cells — 13
- spirulina contamination — 13

Those are the right people. They search for exactly what the guides cover.
The titles and descriptions did not say the words they typed, so they scrolled
past. This is a snippet problem, not a ranking problem.

The fixes in this pass rewrite those snippets, add the missing schema, repair
three redirect faults, and correct one broken shop redirect. The guides and the
design are unchanged.

---

## 2. What I checked and how

| Check | Method | Result |
|---|---|---|
| Live crawl of every indexable page | 91 public requests from the repo sitemap and inventory, plus redirect and 404 probes | 93 × HTTP 200, 1 deliberate 404 |
| Metadata | title, description, canonical, robots, Open Graph, Twitter card on all 80 HTML pages | 76 indexable, 0 missing descriptions, 0 duplicate titles |
| Headings | H1 count and H2 order | 1 H1 on every indexable page |
| Alt text | count of missing or empty `alt` on every `<img>` | 0 missing, 0 empty |
| Internal links | repository link inventory and the project test suite | No broken internal link found |
| Sitemap | XML parse, URL count, `lastmod`, canonical match | 73 URLs, valid XML, all 200 |
| robots.txt | live fetch and comparison with the repo | Correct, sitemap declared |
| HTTPS, www, slash, case | live request matrix | All normalise in one 301 |
| 404 handling | live request to a fake URL | Real 404 with a noindex 404 page |
| Compression and caching | live response headers | gzip on HTML and CSS; CSS/JS 1 hour, images 30 days |
| Page weight | local asset sum | Home 0.4 MB, /algae 1.1 MB, guides 0.7 MB |
| Structured data | JSON-LD parse and type inventory | Valid; Product, BreadcrumbList, Article, HowTo, FAQ, Organization present |
| Video | source search for embeds and VideoObject | No embed, no VideoObject, no video sitemap |
| Store | live fetch of store home, robots, sitemap, JSON-LD | One-page store, own robots and sitemap, ItemList of 3 Products |
| Core Web Vitals | PageSpeed Insights API, then local Lighthouse | **Not measured** — see section 10 |

The crawl output is kept in `docs/seo/live-20261209/` (`pages.json`,
`summary.json`, `live.json`) so the evidence can be re-run and compared later.

---

## 3. What is already working

Do not rebuild these.

- Every sitemap URL returns 200. No redirect chains inside the sitemap.
- `robots.txt` is correct, allows crawling, blocks `/internal/`, and declares
  `https://orrbiologicals.com/sitemap.xml`.
- The sitemap is generated from the pages themselves, checks canonicals, and
  refuses duplicates. It holds 73 canonical URLs. The three legal pages are
  excluded on purpose but still indexable and linked in the footer.
- `http://` and `www.` both reach `https://orrbiologicals.com/` in one hop.
  `/algae/` redirects to `/algae`; `/Algae` returns 404, so there is no case
  duplicate.
- Unknown URLs return a real 404 page with `noindex`.
- The home page, the two shop pages and the top guides weigh between 0.4 MB and
  1.1 MB including CSS, JS and images. HTML and CSS are gzip-compressed.
- Every page has one H1, a canonical, Open Graph and Twitter tags, and useful
  alt text. There are no orphan pages.
- Product schema exists on `/algae` and `/culturekits` with real prices,
  currency and availability. Breadcrumb schema exists on the shop and guide
  pages. Article and HowTo schema exist on the article set.
- The content is static HTML. It renders and reads without JavaScript.
- The guides are real, hand-written, and specific. They are the reason the site
  ranks at all. Nothing was deleted or replaced.

---

## 4. What is wrong

### 4.1 The snippets (highest impact)

The page that owns the three biggest Spirulina-harvest queries said this:

> **Harvesting and Using Fresh Spirulina | Orr Biologicals**
> When and how to harvest fresh Spirulina at home, simple screening and
> pressing methods, storage, and honest notes on freshness versus bottled
> supplements.

The query is "spirulina harvesting cloth". The word *cloth* never appears in
the title, description or the visible text. Google ranked the page anyway, so
the page is relevant. The result simply did not look like the answer.

That pattern repeats on the starter, Zarrouk, contamination and single-cell
pages: good pages, generic titles, no match between the query and the snippet.

### 4.2 A missing species page

`pavlova lutheri` produced 14 impressions and no page answers it. The old URL
`/pavlova-lutheri` redirected to `/blog/`, which itself redirects to
`/articles/`. A crawler saw two hops and landed on a guide index. That is now a
single 301 to `/algae#strains`, where the strain is sold to order. A real
species page would earn the query; see section 9.

`Tisochrysis lutea` has the same problem: no dedicated page, only a strain card
on `/algae` and mentions inside the feeding guides.

### 4.3 Soft redirects and a broken fragment redirect

`/hatcheries` and `/kits` answered **HTTP 200** with a meta-refresh page. A 200
meta refresh is a soft redirect. It passes no signal and it wastes crawl time.
They are now real 301s in `.htaccess`.

`/faq/` redirected to `https://orrbiologicals.com/#faq/` — the trailing slash
became part of the fragment, so the browser could not find the `#faq` target.
`/troubleshooting/` had the same fault. Both are now exact-match redirects.

### 4.4 Price conflict between the site and the store

The site says the one-gallon kit is **$35** (`/culturekits`, Product schema,
`sitemap`, the MCP catalogue and the agent text). The store page shows **$25**
five times, and its Product schema says `"price": "25.00"`.

This is a trust problem and a merchant-listing problem. Google can see two
different prices for the same kit on two hosts you own. I did not change either
price, because I cannot know which one is current. **You must decide and make
both match.**

### 4.5 Zero videos indexed

Search Console reports **0 videos indexed**. The site has no YouTube embed, no
`VideoObject`, and no video sitemap. The channel (`@OrrBiologicals`, about 261
videos) is only linked as `sameAs` on the home page. A YouTube link does not
make a video indexable on your domain. Google needs the video on a page it can
crawl, with `VideoObject` markup and a thumbnail.

### 4.6 Images and caching

- 52 JPEG, 24 SVG, 2 PNG. **No WebP or AVIF.** The largest image is 400 KB
  (`assets/cyano/bioreactor.jpg`). JPEGs are already sized in the HTML, so this
  is an optimisation, not a fault.
- HTML has **no `Cache-Control`** header from the host. CSS and JS get
  `max-age=3600, must-revalidate`; images get 30 days. This is acceptable, not
  ideal.
- There is no HSTS header. Not an SEO fault, but a cheap security win.

### 4.7 Store structure

`store.orrbiologicals.com` is a one-page store. Its sitemap has exactly one URL
and its product anchors (`#nanno`, `#tiso`, `#kit`) are not separate pages, so
they cannot rank on their own. The Product schema is an `ItemList` of three
`Product` objects with prices but no product URL and no offer URL. That is
weaker than a product page with its own URL.

The store also competes with `/algae` for the same products. Pick one canonical
place for product text and link the other.

### 4.8 Small items

- `diy/spirulina/index.html` showed `Start &amp;amp; Keep It` in the title and
  in `og:title`. The double-escaped ampersand is now fixed in the generator and
  in the output.
- `/articles/algae-news/` changes daily and is in the sitemap without `lastmod`.
  That is allowed, but a `lastmod` would help.
- The homepage target ("live microalgae") and the new `/algae` target ("live
  phytoplankton") are close. Watch them in Search Console for cannibalisation;
  do not add a third overlapping page.

---

## 5. Query map: what each page should say and add

This is the content decision table. The "new title" and "new description"
columns are **already live in this branch**. The "page must add" column is the
next editorial step; only the first row got a first section in this pass.

| Query (impressions) | Page | New title | New description | What the page must add to deserve the click |
|---|---|---|---|---|
| spirulina harvesting cloth (66) | `/blog/harvesting-and-using-fresh-spirulina` | Spirulina Harvesting Cloth: How to Harvest at Home | Catch Spirulina on a 20–50 µm cloth or mesh, rinse the paste and keep the culture going. A plain guide to harvesting, draining and storing fresh Spirulina. | A cloth comparison (cheesecloth, nylon mesh bag, purpose-made cloth), how to clean and reuse it, what to do when it blinds, and one photo of the cloth in use. **A first section was added.** |
| spirulina harvesting (34) | same | same | same | A numbered harvest sequence with photos, the "leave a third as inoculum" rule, and the best time of day to harvest. |
| how to harvest spirulina (27) | same | same | same | The same steps as a short list near the top, above the prose, plus a 60–90 second video. |
| spirulina starter culture (15) | `/blog/how-to-start-home-spirulina-culture` | Spirulina Starter Culture: How to Start at Home | Start with a live starter, not powder. What a good starter looks like, how much to inoculate, the warm alkaline medium, and the first signs of growth. | A "what you get / what to check" block for a starter, how to judge a live starter, how much to inoculate, and the first seven days. Link it from `/diy/spirulina/`. |
| zarrouk medium (25, 1 click) | `/blog/zarrouk-medium-and-nutrients` | Zarrouk Medium for Spirulina: What Each Salt Does | Zarrouk medium explained: about 16.8 g/L sodium bicarbonate, 2.5 g/L nitrate, phosphate, iron and trace metals, and why a pale culture is usually hungry. | A printable salt table with the existing g/L figures, the source for the recipe, and a "what to change first" note. Do not invent new concentrations. |
| pavlova lutheri (14) | `/algae#strains` (301 target) | — | — | A species page: cell size, DHA and EPA role, when to feed it, culture notes, and how to order it. Then point `/pavlova-lutheri` at that page. |
| spirulina contamination (13) | `/blog/troubleshooting-contamination-crashes` | Spirulina Contamination: Spot It Early and Recover | Grazers, competitors and sudden crashes: how to read the early signs of Spirulina contamination, use high pH defensively, and restart from a clean starter. | A photo key of common contaminants, a keep-or-discard decision tree, and a clear "when to throw the culture out" rule. |
| analysis of algae cells (13) | `/blog/single-cell-microalgae-microfluidics` | Algae Cell Analysis: Single-Cell Methods Compared | How algae cell analysis works at single-cell scale: droplets versus microwells, imaging and tracking, phenotype validation, recovery, and the limits of each method. | A plain-language opening: what "analysis of algae cells" means, the three method families, and why an image is not an identity test. |
| live phytoplankton | `/algae` | Live Phytoplankton: 16 oz Microalgae, $15 \| Orr Biologicals | Live phytoplankton for hatcheries and reef tanks: Nannochloropsis oculata and T-Iso, 16 oz each with f/2. $15, or $20 with salt. Ships Mon–Wed in the US. | A short "why live, not paste" section, a strain comparison table, and the shipping facts already on the page: Monday to Wednesday, insulated. |
| Tisochrysis lutea | `/algae` (strain card) | — | — | A dedicated species page like the Nannochloropsis guide: taxonomy note (T-Iso was called *Isochrysis* aff. *galbana*), 4–6 µm, DHA, use, culture notes. |
| Nannochloropsis oculata | `/articles/nannochloropsis-oculata` | Nannochloropsis oculata: a Grower's Guide | Why Nannochloropsis oculata is the hardy hatchery and classroom strain: 2–3 µm cells, its place in a feed mix, and how to keep a culture alive. | Keep the title. Add the live-culture link near the top, a size/use table, and an FAQ block. |

Note on naming: the shop card says *Isochrysis* aff. *galbana* (T-Iso), the store
and schema say *Tisochrysis lutea*. Both names are in use for this strain. Pick
one display name and mention the other once, so the page can rank for both.

---

## 6. Changes made in this pass

Nothing here changes the design, the brand, the hand-written guides, a price, a
shipping day or a claim.

### 6.1 Titles and descriptions

| Page | Before | After |
|---|---|---|
| `/blog/harvesting-and-using-fresh-spirulina` | Harvesting and Using Fresh Spirulina \| Orr Biologicals | Spirulina Harvesting Cloth: How to Harvest at Home |
| `/blog/how-to-start-home-spirulina-culture` | How to Start a Home Spirulina Culture (Without Guesswork) \| Orr Biologicals | Spirulina Starter Culture: How to Start at Home |
| `/blog/zarrouk-medium-and-nutrients` | Zarrouk Medium and Nutrients: Feeding a Spirulina Culture \| Orr Biologicals | Zarrouk Medium for Spirulina: What Each Salt Does |
| `/blog/troubleshooting-contamination-crashes` | Troubleshooting Spirulina Contamination and Crashes \| Orr Biologicals | Spirulina Contamination: Spot It Early and Recover |
| `/blog/single-cell-microalgae-microfluidics` | Single-Cell Microalgae Analysis with Microfluidics \| Orr Biologicals | Algae Cell Analysis: Single-Cell Methods Compared |
| `/algae` | 16 oz Live Microalgae, $15 \| Orr Biologicals | Live Phytoplankton: 16 oz Microalgae, $15 \| Orr Biologicals |
| `/diy/spirulina/` | Spirulina at Home: Start &amp;amp; Keep It \| Orr Biologicals | Spirulina at Home: Start &amp; Keep It \| Orr Biologicals |

The Open Graph titles, Open Graph descriptions, Twitter titles, Twitter
descriptions and Article `description` fields were updated with the same text,
so the social card and the search snippet agree.

### 6.2 New content on the harvest page

One new H2, **"Which cloth or mesh catches Spirulina?"**, with two short
paragraphs. It uses only facts already on the page: the 20–50 micron range,
catching filaments while the medium drains, rinsing the paste, and keeping a
separate cloth. No new number, claim or safety rule was added. This is what
makes the new title honest.

### 6.3 Structured data

- **Added `FAQPage`** to the harvest guide, with three questions taken from the
  page text: which cloth to use, how to harvest at home, and how long fresh
  Spirulina keeps.
- **`/algae` Product:** name now says "live phytoplankton culture", and the
  Product object has `url` and `category` ("Live phytoplankton"). Offers,
  prices, currency and availability are unchanged.
- **`/culturekits` Product:** added `url`.
- All existing Article, BreadcrumbList, HowTo, Organization, WebSite and
  FAQPage markup was left in place. Every JSON-LD block parses.

### 6.4 Redirects (`.htaccess`)

| Rule | Before | After |
|---|---|---|
| `/hatcheries` | 200 meta-refresh page | 301 → `/algae` |
| `/kits` | 200 meta-refresh page | 301 → `/culturekits` |
| `/faq/` | 301 → `/#faq/` (broken fragment) | 301 → `/#faq` |
| `/troubleshooting/` | 301 → `/#faults/` (broken fragment) | 301 → `/#faults` |
| `/pavlova-lutheri` | 301 → `/blog/` then `/articles/` | 301 → `/algae#strains` |

The files `hatcheries.html` and `kits.html` remain in place as a fallback for
hosts that do not read `.htaccess`. On Hostinger the 301 wins.

### 6.5 Sitemap

Regenerated from the pages by `tools/site/build_seo.py`. It still holds 73
canonical URLs and is valid XML. `lastmod` is now `2026-12-09` for the five
edited articles. No page was added to or removed from the sitemap.

### 6.6 Generator repairs

- `tools/site/build_research.py`: the single-cell page is generated, so its new
  title, description and modified date were set in the generator, not only in
  the HTML.
- `tools/site/build_applications.py`: fixed the double-escaped ampersand in the
  Spirulina hub title at the source, so a rebuild cannot bring it back.

---

## 7. What I did not change

- No guide was removed, shortened or rewritten.
- No price, shipping day, insulation statement or guarantee was changed.
- No new scientific claim, certification or test result was added.
- No design, font, layout or navigation change.
- The three legal pages were not added to the sitemap (deliberate).
- I did not add `LocalBusiness`. The only address on the site is "Los Angeles,
  CA" with no street address. A LocalBusiness record without a real address is
  a fake signal. `Organization` is the correct type until a public address
  exists.

---

## 8. What you must do yourself

### Search Console

1. **Submit the updated sitemap again** (`https://orrbiologicals.com/sitemap.xml`).
   It will show 73 URLs. It was already correct; this is a refresh.
2. **Request indexing** for the seven changed URLs:
   `/algae`, `/blog/harvesting-and-using-fresh-spirulina`,
   `/blog/how-to-start-home-spirulina-culture`,
   `/blog/zarrouk-medium-and-nutrients`,
   `/blog/troubleshooting-contamination-crashes`,
   `/blog/single-cell-microalgae-microfluidics`, `/diy/spirulina/`.
3. **Open Page indexing → "Not indexed"** and read the reason groups for the 85
   pages. Likely causes are old URLs, query-string variants, the noindex game
   page and the two soft-redirect stubs. Fix the groups, not single URLs.
4. **Check the Videos tab.** It should stay at 0 until you embed videos with
   `VideoObject`. Do not expect a change from this pass.
5. **Add the store** as a separate property, or add a Domain property
   (`orrbiologicals.com`) so the shop and the main site report together.
6. **Open Core Web Vitals** and record the mobile field values. I could not
   measure them (section 10). This is the only part of the technical base I could
   not verify.

### Hostinger

1. **Deploy this branch.** The changes are in git, not on the live host. Nothing
   below is visible to Google until you deploy.
2. After deploy, test the five redirects:
   `curl -I https://orrbiologicals.com/hatcheries`,
   `/kits`, `/faq/`, `/troubleshooting/`, `/pavlova-lutheri`.
   Each must show `301` and one `Location` hop.
3. Confirm `https://orrbiologicals.com/sitemap.xml` shows `lastmod 2026-12-09`
   on the five articles, and `robots.txt` still points to it.
4. Optional: ask Hostinger support to add HSTS and a short `Cache-Control` for
   HTML. Neither is required for ranking.

### Store

1. **Decide the kit price.** $25 on the store or $35 on the site. Make the
   visible price and the Product `offers.price` match on both.
2. Give each product its own URL, or accept that the anchors cannot rank alone.
3. Add `Organization` with `sameAs` to `https://orrbiologicals.com/` and the
   YouTube channel, so the two hosts are clearly one business.
4. Add a return and shipping policy to the Product offers if the store has
   those pages. Do not add them if the policy is not written down.

### YouTube

1. Add `https://orrbiologicals.com/` as the channel's linked website.
2. Pick the three best videos: harvesting, starting a culture, contamination.
   Send me the video IDs. I will embed them on the matching guides with
   `VideoObject`, a thumbnail and a transcript link. That is how the "0 videos
   indexed" number starts to move.
3. Pin the harvest video on the channel and put the guide URL in the
   description. Do not change shipping promises in video descriptions.

---

## 9. The next ten things I would do, in order of value

1. **Deploy and request indexing.** The new snippets cannot earn a click while
   the old ones are live. One day of work, immediate effect on the queries that
   already rank.
2. **Give Tisochrysis lutea its own page.** It is one of two main strains and it
   has no page. Model it on the Nannochloropsis guide: 4–6 µm, DHA, use, culture
   notes, live culture link.
3. **Build the Pavlova lutheri page** and point `/pavlova-lutheri` at it. It is
   the only zero-click query with no page at all, and it is already sold to
   order.
4. **Add a harvest photo set and one embedded video** to the cloth guide, with
   `VideoObject`. This serves the three biggest harvest queries and starts the
   video index.
5. **Reconcile the kit price** and make the store's Product schema match the
   site. A price mismatch is the kind of thing that loses a sale at the last
   click.
6. **Turn the cloth answer into a real section:** a comparison table
   (cheesecloth vs nylon mesh vs purpose cloth), cleaning and reuse, and a
   "when the cloth blinds" note.
7. **Strengthen the starter page** with a what-to-check block for a live
   starter, and link it from `/diy/spirulina/` and `/articles/`.
8. **Add the printable Zarrouk table and its source** to the Zarrouk page. It
   already has the numbers; the table makes them skimmable.
9. **Add a contamination photo key and a keep-or-discard decision tree.** That
   is the missing piece for "spirulina contamination".
10. **Start a monthly CTR review.** Export Search Console queries and pages,
    compare the seven changed pages against the same period, and change one
    title at a time. Keep a log in this file or next to it.

---

## 10. Limits: what I could not check

- **Core Web Vitals were not measured.** The PageSpeed Insights API returned
  `429 Quota exceeded`, and this workspace has no Chrome binary for a local
  Lighthouse run. The page weights and headers above are measured; LCP, CLS and
  INP are not. Read them from Search Console → Core Web Vitals.
- **Field data and ranking causes are not proven.** Search Console gives
  queries, not the page that earned each impression. The query-to-page mapping
  in section 5 is the most likely page by topic; confirm it in the Pages report.
- **Sitemap submission status is not visible from here.** The file is correct
  and live; whether Search Console has processed the new version is your check.
- **Backlinks and competitor data were not available.** The audit does not
  claim a domain-authority cause.
- **Live verification is limited to the crawl.** All sitemap URLs returned 200.
  I did not click every link on every page, and I did not test the store
  checkout.
- **One project test fails and it is not from this work.**
  `test_design_system.DesignSystemTests.test_shared_shell_is_static_and_idempotent`
  fails on `algaephyte/index.html` because that page carries its own nav
  (`aria-current="page"`) instead of the shared header. The file is byte-identical
  to `HEAD`, so the failure predates this branch. The SEO suite
  (`python3 -m unittest tools.test_seo`) passes all 15 tests.

---

## 11. How to re-run the checks

```bash
npm ci
npm run build
python3 -m unittest tools.test_seo
python3 tools/site/seo_audit.py --out docs/seo/live-YYYYMMDD --live
node tools/static-server.mjs   # then open http://127.0.0.1:8080/
```

`seo_audit.py --live` writes `pages.json`, `summary.json` and `live.json` and
prints the counts used in this audit. Compare the new folder with
`docs/seo/live-20261209/` after the next deploy.

---

## 12. Files changed in this pass

| File | Change |
|---|---|
| `blog/harvesting-and-using-fresh-spirulina.html` | Title, description, social tags, cloth section, FAQ schema, modified date |
| `blog/how-to-start-home-spirulina-culture.html` | Title, description, social tags, modified date |
| `blog/zarrouk-medium-and-nutrients.html` | Title, description, social tags, modified date |
| `blog/troubleshooting-contamination-crashes.html` | Title, description, social tags, modified date |
| `blog/single-cell-microalgae-microfluidics.html` | Regenerated with the new title and description |
| `algae.html` | Title, description, social tags, Product name, `url`, `category` |
| `culturekits.html` | Product `url` |
| `diy/spirulina/index.html` | Fixed double-escaped ampersand |
| `.htaccess` | Two 301s, two fragment redirects, one Pavlova redirect target |
| `tools/site/build_research.py` | Single-cell title, description, modified date |
| `tools/site/build_applications.py` | Fixed Spirulina hub title at the source |
| `sitemap.xml` | Regenerated; five `lastmod` dates |
| `articles/index.html`, `blog/data/kb.json` | Regenerated indexes with the new titles |
| `SEO-AUDIT.md` | This report |
| `docs/seo/live-20261209/` | Crawl evidence |
