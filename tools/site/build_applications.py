"""Curated Applications pillars: open-source biotechnology for the bench.

Deterministic: identical content, identical bytes. No build dates, no randomness.
Each topic is a mini-pillar: a practical main guide plus honest sub-articles.
Every claim is bounded and every source is credited. The shared interface
(header/footer, CSS, skip link) is applied afterwards by build_seo.py.
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITE = 'https://orrbiologicals.com'
ACCENT = '#111A15'


def head(rel, title, desc, og_image, schema_type, crumbs):
    if rel == 'applications/index.html':
        page_url = f'{SITE}/applications/'
    else:
        page_url = f'{SITE}/{rel.rsplit("/index.html", 1)[0]}/'
    og_title = html.escape(title.split(' | ')[0], quote=True)
    breadcrumb = {
        '@type': 'BreadcrumbList',
        'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': name, 'item': f'{SITE}{path}'}
            for i, (name, path) in enumerate(crumbs)
        ],
    }
    graph = [
        {'@type': schema_type, '@id': f'{page_url}#page', 'url': page_url,
         'name': title.split(' | ')[0], 'description': desc,
         'isPartOf': {'@id': f'{SITE}/#site'}},
        breadcrumb,
    ]
    ld = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False)
    return ('<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'<title>{html.escape(title)}</title>\n'
            f'<meta name="description" content="{html.escape(desc)}">\n'
            f'<meta name="theme-color" content="{ACCENT}">\n'
            f'<link rel="canonical" href="{page_url}">\n'
            '<link rel="icon" type="image/svg+xml" href="/assets/favicon.svg">\n'
            '<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">\n'
            '<meta property="og:type" content="article">\n'
            f'<meta property="og:title" content="{og_title}">\n'
            f'<meta property="og:description" content="{html.escape(desc)}">\n'
            f'<meta property="og:url" content="{page_url}">\n'
            f'<meta property="og:image" content="{SITE}{og_image}">\n'
            '<meta property="og:site_name" content="Orr Biologicals">\n'
            '<meta name="twitter:card" content="summary_large_image">\n'
            f'<meta name="twitter:title" content="{og_title}">\n'
            f'<meta name="twitter:description" content="{html.escape(desc)}">\n'
            f'<meta name="twitter:image" content="{SITE}{og_image}">\n'
            f'<script type="application/ld+json">\n{ld}\n</script>\n</head>')


def page(rel, title, desc, og_image, schema_type, cat, crumbs, body, next_links):
    crumb_html = '<a href="/">Orr Biologicals</a>'
    for name, path in crumbs:
        crumb_html += f' / <a href="{path}">{html.escape(name)}</a>'
    nxt = ''.join(f'<a href="{h}">{t}</a>' for h, t in next_links)
    nxt_block = f'<div class="kit-next">{nxt}</div>' if nxt else ''
    out = f'''<!doctype html>
<html lang="en">
{head(rel, title, desc, og_image, schema_type, crumbs)}
<body class="art-body kit-guide">
<a class="skip" href="#main">Skip to content</a>
<header class="nav" id="nav"></header>
<main id="main" class="art-shell kit-page">
<nav class="art-top" aria-label="Breadcrumb">{crumb_html}</nav>
<p class="art-cat">{cat}</p>
{body}
{nxt_block}
</main>
</body></html>
'''
    target = ROOT / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(out, encoding='utf-8')


APP = '/applications/'
def rel(*parts):
    return '/'.join(('applications', *parts, 'index.html'))

# --------------------------------------------- phytoplankton for bivalves --
BV_CRUMBS = [('Applications', APP), ('Phytoplankton for bivalves', '/applications/phytoplankton-for-bivalves/')]

def build_bivalves():
    page(rel='applications/phytoplankton-for-bivalves/index.html',
         title='Phytoplankton for Bivalves: Feeding Shellfish Honestly | Orr Biologicals',
         desc='How bivalve hatcheries feed live microalgae to oyster, clam, scallop and mussel larvae — species choices, ratios, water quality and the limits of home-scale success.',
         og_image='/assets/kitchen/bivalves.jpg', schema_type='Article',
         cat='Applications · Aquaculture',
         crumbs=BV_CRUMBS,
         body='''<h1>Phytoplankton for bivalves.</h1>
<p class="kit-page-dek">Oyster, clam, scallop and mussel larvae will not eat flake, pellet or powder — they filter live microalgae, and hatchery success rises or falls on feeding them the right cells at the right size. This is the aquaculture bench, written down.</p>
<div class="kit-page-art"><img src="/assets/kitchen/bivalves.jpg" width="1376" height="768" loading="lazy" alt="Generated image of a shallow hatchery tray with young bivalves under a work lamp beside two small flasks of green live phytoplankton culture."></div>
<p class="kit-page-meta"><span>Generated image</span><span>Educational guide, not an aquaculture or veterinary certification</span></p>

<div class="prose">
<h2>Why live feed</h2>
<p>Bivalve larvae are non-selective filter feeders: they capture suspended cells between roughly 1 and 10 micrometres, and survival through larval stages tracks ration, cell size and nutritional quality. D-larvae through to pediveligers consume mixed live diets in virtually all commercial hatcheries — dried algae and yeast-based feeds have not displaced live phytoplankton at larval stages. That is an empirical fact of the industry, not a marketing position.</p>

<h2>A workable mixed diet</h2>
<p>Hatcheries rarely rely on one species. A common pairing is one golden/chrysophyte strain (<em>Tisochrysis lutea</em> “T-ISO” or <em>Isochrysis galbana</em>) plus a flagellate or diatom — <em>Pavlova lutheri</em> or small <em>Chaetoceros</em> spp. — because nutritional profiles complement each other and size ranges bracket larval prey capture. Details: <a href="/applications/phytoplankton-for-bivalves/species-selection/">species and stage matching</a>.</p>

<h2>The four skills that matter</h2>
<ol>
<li><a href="/applications/phytoplankton-for-bivalves/species-selection/">Species selection — matching cell size and nutrition to larval stage</a></li>
<li><a href="/applications/phytoplankton-for-bivalves/feeding-protocol/">The feeding protocol — concentration, frequency and siphoning</a></li>
<li><a href="/applications/phytoplankton-for-bivalves/water-quality/">Water quality — salinity, temperature, filtration and why copper kills tanks</a></li>
<li><a href="/applications/phytoplankton-for-bivalves/troubleshooting/">Troubleshooting — crashes, mortality, settlement failure</a></li>
</ol>

<h2>Home-scale, honestly</h2>
<p>Hobbyists can maintain a few algal cultures (T-ISO and Pavlova are forgiving) and grow a small batch of juvenile oysters or clams from purchased seed — often a few dozen animals. Expect 30–60 days from fertilisation to spat for warmwater oysters, high natural mortality, and strict water discipline. Yields are educational more than economic. <strong>Do not release farmed stock into open waters, and do not move broodstock across regions</strong> — biosecurity and hatchery regulations (including disease and genetic rules) apply; your local fisheries authority is the binding source, not this page.</p>
<h2>What this is not</h2>
<p>Not a business plan, not a certification, not legal advice and not a substitute for a working hatchery. Production data below are order-of-magnitude literature values, not Orr Biologicals measurements.</p>
<div class="kit-note-box"><strong>Scope and biosecurity.</strong> Regulations on culturing, moving and releasing bivalves and their gametes vary by jurisdiction and carry real penalties. This page is educational background for supervised or hobby settings only.</div>
<h2>Sources</h2>
<ol>
<li>Helm MM, Bourne N, Lovatelli A. <em>Hatchery culture of bivalves — A practical manual.</em> FAO Fisheries Technical Paper No. 471, Rome, 2004. <a href="https://www.fao.org/4/y5720e/y5720e00.htm">FAO</a>.</li>
<li>Brown MR. “Nutritional value of microalgae for aquaculture.” Chapter in algal-culture literature; use FAO 471 as the operational reference.</li>
<li>FAO Fisheries Technical Papers on hatchery management — see FAO Legal Office and your national fisheries authority for binding rules.</li>
</ol>
</div>''',
         next_links=[('/applications/', 'All applications'),
                     ('/algae-biotechnology/', 'Algae biotechnology overview')])

    page(rel='applications/phytoplankton-for-bivalves/species-selection/index.html',
         title='Species Selection: Match the Cell to the Larva | Orr Biologicals',
         desc='T-ISO, Pavlova, Chaetoceros, Tetraselmis: what each live feed is good for, cell-size ranges, and why hatcheries mix diets instead of betting on one species.',
         og_image='/assets/kitchen/bivalves.jpg', schema_type='Article',
         cat='Applications · Bivalves / Nutrition',
         crumbs=BV_CRUMBS + [('Species selection', '/applications/phytoplankton-for-bivalves/species-selection/')],
         body='''<h1>Species selection.</h1>
<p class="kit-page-dek">Larvae eat what fits and what feeds them. Two criteria rule the choice: cell size and biochemical profile.</p>
<div class="prose">
<h2>The usual suspects</h2>
<div class="kit-table-wrap"><table class="kit-table">
<thead><tr><th>Species (common name)</th><th>Cell size (approx.)</th><th>Notes</th></tr></thead>
<tbody>
<tr><td><em>Tisochrysis lutea</em> (“T-ISO”, golden algae)</td><td>~2–6 µm</td><td>Rich in DHA/EPA; forgiving to culture; widely used for larvae</td></tr>
<tr><td><em>Isochrysis galbana</em> (Tahitian golden)</td><td>~3–8 µm</td><td>Similar profile; classic hatchery backbone</td></tr>
<tr><td><em>Pavlova lutheri</em> ( Pavlova, flagellate)</td><td>~2–4 µm</td><td>Small, flagellated, good for early larvae; complements T-ISO</td></tr>
<tr><td><em>Chaetoceros calcitrans / C. muelleri</em> (diatoms)</td><td>~4–7 µm</td><td>Require silicate; dense nutrition; watch frustule size vs. larvae</td></tr>
<tr><td><em>Tetraselmis suecica</em> (green flagellate)</td><td>~7–12 µm</td><td>Larger, hardy; useful for juveniles and conditioning broodstock</td></tr>
</tbody></table></div>
<p>Sizes are order-of-magnitude and strain-dependent; ask your supplier for the specific strain’s dimensions. Silicate dependence and culture maintenance differ — diatoms are nutritionally excellent but add a mineral discipline.</p>
<h2>Mix, don’t bet</h2>
<p>A two-species mix routinely outperforms either alone because essential fatty acid and sterol profiles complement; DHA-rich T-ISO plus a robust diatom or Pavlova covers early through late larval stages. Keep at least one culture on standby — single-culture crashes at the wrong week are a classic hobbyist heartbreak.</p>
<p>Looking for a strain that is not on a supplier list? <a href="/phycolens">PhycoLens</a> scores any point on the world map out of 10 for likely microalgae and shows the water conditions and satellite imagery behind the score. It gives a likelihood and its evidence, not a guarantee that a species is there.</p>
<h2>What “best” cannot mean</h2>
<p>“Best” changes with water temperature, shellfish species, larval stage and whether you measure survival, growth or spat yield. No single species wins universally; published hatchery manuals converge on <em>tested mixes of two to three strains</em>, not a magic strain.</p>
<h2>Sources</h2>
<ol>
<li>Helm MM, Bourne N, Lovatelli A. <em>Hatchery culture of bivalves — A practical manual.</em> FAO Fisheries Technical Paper No. 471, Rome, 2004. <a href="https://www.fao.org/4/y5720e/y5720e00.htm">FAO</a> — species tables and rationing.</li>
</ol>
</div>''',
         next_links=[('/applications/phytoplankton-for-bivalves/', 'Back to bivalves overview'),
                     ('/applications/phytoplankton-for-bivalves/feeding-protocol/', 'The feeding protocol')])

    page(rel='applications/phytoplankton-for-bivalves/feeding-protocol/index.html',
         title='The Feeding Protocol: Concentration, Frequency, Siphoning | Orr Biologicals',
         desc='How hatcheries practise live feeding: algal density targets, feeding frequency, larval density checks, siphoning and water exchange — as a repeatable routine.',
         og_image='/assets/kitchen/bivalves.jpg', schema_type='Article',
         cat='Applications · Bivalves / Protocol',
         crumbs=BV_CRUMBS + [('Feeding protocol', '/applications/phytoplankton-for-bivalves/feeding-protocol/')],
         body='''<h1>The feeding protocol.</h1>
<p class="kit-page-dek">Feeding is a closed loop: measure the larvae, feed what they clear, keep the tank clean. Guessing cell counts is where most hobby failures begin.</p>
<div class="prose">
<h2>The loop</h2>
<ol>
<li><strong>Count larvae.</strong> Sample a measured volume daily; estimate larvae per mL. Sudden drops signal water problems, not hunger.</li>
<li><strong>Feed to clearance.</strong> A common practice is dosing algae so most of it is cleared within a few hours of feeding; if the tank is still brightly green at the next feed, halve the dose. Target algal densities are strain- and stage-dependent — suppliers publish cell/mL; working range for practical purposes is on the order of 10<sup>6</sup>–10<sup>7</sup> cells/mL at feeding.</li>
<li><strong>Feed twice daily</strong> for fast-growing warmwater larvae; once daily can suffice for coldwater species.</li>
<li><strong>Siphon daily.</strong> Exchange 30–50% of tank volume every 1–2 days, siphoning larval settlement debris — bacterial load, not food, is what usually crashes young larvae.</li>
<li><strong>Log everything.</strong> Date, ration, water temperature, counts, mortality. The notebook is the instrument.</li>
</ol>
<h2>Culture management</h2>
<p>Maintain at least two algal stock cultures in continuous or semi-continuous culture; a third on standby covers crashes. T-ISO in 1–2 L flasks with gentle aeration and cool-white fluorescent light is the classic hobby setup; scale up by weekly doubling, never by sudden 5× jumps.</p>
<h2>What not to do</h2>
<p>Do not dose “clear tank” doses of algae continuously; do not feed rotten or stagnant algal culture; do not skip water exchange because the tank “looks clean”; do not raise larval densities beyond what your algal capacity feeds comfortably.</p>
<div class="kit-note-box"><strong>Scope.</strong> This is an educational routine adapted from published hatchery practice, not veterinary or production certification. Follow local regulations on culturing and releasing bivalves.</div>
<h2>Sources</h2>
<ol>
<li>Helm MM, Bourne N, Lovatelli A. <em>Hatchery culture of bivalves — A practical manual.</em> FAO Fisheries Technical Paper No. 471, Rome, 2004. <a href="https://www.fao.org/4/y5720e/y5720e00.htm">FAO</a> — rationing, siphoning and larval husbandry.</li>
</ol>
</div>''',
         next_links=[('/applications/phytoplankton-for-bivalves/', 'Back to bivalves overview'),
                     ('/applications/phytoplankton-for-bivalves/water-quality/', 'Water quality')])

    page(rel='applications/phytoplankton-for-bivalves/water-quality/index.html',
         title='Water Quality for Bivalve Larvae | Orr Biologicals',
         desc='Salinity, temperature, pH, filtration — and the single most toxic mistake in a shellfish room: copper anywhere near the system.',
         og_image='/assets/kitchen/bivalves.jpg', schema_type='Article',
         cat='Applications · Bivalves / Water',
         crumbs=BV_CRUMBS + [('Water quality', '/applications/phytoplankton-for-bivalves/water-quality/')],
         body='''<h1>Water quality.</h1>
<p class="kit-page-dek">Bivalves breathe with their gills and leak ammonia through them too. The tank is a small, honest chemistry problem that behaves exactly like chemistry.</p>
<div class="prose">
<h2>The non-negotiables</h2>
<div class="kit-table-wrap"><table class="kit-table">
<thead><tr><th>Parameter</th><th>Typical marine working range</th><th>Why it matters</th></tr></thead>
<tbody>
<tr><td>Salinity</td><td>~28–34 psu for marine species</td><td>Osmoregulation failure kills larvae slowly, then completely</td></tr>
<tr><td>Temperature</td><td>Species-specific; warmwater oysters ~20–30 °C</td><td>Larval development clock runs on temperature; wrong band = no settlement</td></tr>
<tr><td>pH</td><td>~7.8–8.3</td><td>Algal growth and shell formation both depend on carbonate balance</td></tr>
<tr><td>Filtration</td><td>1 µm then UV for rearing water</td><td>Removes wild pathogens and competing grazers</td></tr>
<tr><td>Copper</td><td><strong>Zero, ever</strong></td><td>Copper is acutely toxic to shellfish larvae at trace levels; one brass fitting can write off the tank</td></tr>
</tbody></table></div>
<h2>The quiet problem: ammonia</h2>
<p>Larvae excrete ammonia; a crowded tank accumulates it between exchanges. Watch for lethargy, gaping valves and stalled growth. Exchange 30–50% of water every 1–2 days, siphon dung carefully, and never rely on a “cycle” from gravel filters — marine larvae live downstream of water discipline, not biological magic.</p>
<h2>Copper, again</h2>
<p>No copper pipes, no brass valves, no copper-based algaecides, no copper-leaching hoses. If your water comes through household plumbing, test it or treat it as suspect; dedicated RO/DI + synthetic marine salt is the reliable bench path.</p>
<h2>Sources</h2>
<ol>
<li>Helm MM, Bourne N, Lovatelli A. <em>Hatchery culture of bivalves — A practical manual.</em> FAO Fisheries Technical Paper No. 471, Rome, 2004. <a href="https://www.fao.org/4/y5720e/y5720e00.htm">FAO</a> — water treatment, salinity and larval husbandry.</li>
</ol>
</div>''',
         next_links=[('/applications/phytoplankton-for-bivalves/', 'Back to bivalves overview'),
                     ('/applications/phytoplankton-for-bivalves/troubleshooting/', 'Troubleshooting')])

    page(rel='applications/phytoplankton-for-bivalves/troubleshooting/index.html',
         title='Troubleshooting Bivalve Larvae | Orr Biologicals',
         desc='Crashing cultures, larval mortality, failure to settle: the common failure modes of small-scale bivalve rearing — and which ones you cannot fix at a bench.',
         og_image='/assets/kitchen/bivalves.jpg', schema_type='Article',
         cat='Applications · Bivalves / Failure modes',
         crumbs=BV_CRUMBS + [('Troubleshooting', '/applications/phytoplankton-for-bivalves/troubleshooting/')],
         body='''<h1>Troubleshooting.</h1>
<p class="kit-page-dek">Most failures announce themselves early. The bench skill is reading which failure you have before the tank decides for you.</p>
<div class="prose">
<h2>Common failure modes</h2>
<div class="kit-table-wrap"><table class="kit-table">
<thead><tr><th>Symptom</th><th>Likely cause</th><th>Bench response</th></tr></thead>
<tbody>
<tr><td>Algal culture turns brown/crashing</td><td>Contamination, light or nutrient exhaustion</td><td>Restart from reserve stock; never “rescue” into larvae</td></tr>
<tr><td>Larvae clear none of the ration</td><td>Ciliates/rotifers grazing the dose, or larvae stressed</td><td>Siphon immediately; check counts; consider a water change</td></tr>
<tr><td>Sudden overnight mortality</td><td>Temperature spike, oxygen crash, ammonia spike</td><td>Audit heater, aeration and last water change — usually environmental, not disease</td></tr>
<tr><td>Shells malform or stay thin</td><td>pH/alkalinity off, or trace metal issue</td><td>Test pH and salinity; remove any brass/copper; RO water + proper salt mix</td></tr>
<tr><td>Larvae never settle onto spat cultch</td><td>Wrong temperature/salinity window or unconditioned cultch</td><td>Match species’ spawning window; use conditioned shell or spat catchers</td></tr>
<tr><td>Progressive mortality over days</td><td>Bacterial vibrio load</td><td>Stop feeding, exchange 50%+ water, consult local hatchery/Extension — home fixes are limited</td></tr>
</tbody></table></div>
<h2>The honest limit</h2>
<p>Beyond basic husbandry, larval culture involves bacterial disease, genetic broodstock quality and regulatory disease controls that no home bench can properly resolve. Use your national fisheries institute or local extension service for persistent failure; ask for pathogen screening, not folklore.</p>
<h2>Biosecurity</h2>
<p>Never move larvae, cultch or broodstock between estuaries or states without approval; pathogens such as <em>Perkinsus</em> and <em>Bonamia</em> have devastated fisheries across borders. Hobby practice belongs in contained systems with purchased seed of known provenance.</p>
<h2>Sources</h2>
<ol>
<li>Helm MM, Bourne N, Lovatelli A. <em>Hatchery culture of bivalves — A practical manual.</em> FAO Fisheries Technical Paper No. 471, Rome, 2004. <a href="https://www.fao.org/4/y5720e/y5720e00.htm">FAO</a> — disease, mortality and husbandry baselines.</li>
<li>Your national fisheries / aquaculture extension service — binding rules and local pathogen advice.</li>
</ol>
</div>''',
         next_links=[('/applications/phytoplankton-for-bivalves/', 'Back to bivalves overview')])

# ------------------------------------------------------------ applications hub --
def build_applications_hub():
    page(rel='applications/index.html',
         title='Applications: Biotechnology for Real-World Problems | Orr Biologicals',
         desc='Evidence-led application dossiers: aquaculture live feeds for bivalve hatcheries, and honest maps of bioprocessing, biological materials and environmental biotechnology — mechanism, evidence, limits, sources.',
         og_image='/assets/kitchen/bivalves.jpg', schema_type='CollectionPage',
         cat='Applications · Evidence-led dossiers',
         crumbs=[('Applications', APP)],
         body='''<h1>The mechanism, the evidence, <em>the limits.</em></h1>
<p class="kit-page-dek">Applications is where biology meets a job to be done. Every dossier here states the biological mechanism, what research has actually demonstrated, what has not, and what it would take — with primary literature, clearly attributed. Where a domain is only ready to be mapped, the dossier says so instead of performing depth it does not have.</p>
<div class="prose">
<p class="kit-div-note"><span class="mono">This division</span> Applications explains real problems and the evidence around them — the literature index lives under <a href="/articles/">Articles</a>; our own engineering lives under <a href="/inventions/">Inventions</a>.</p>

<div class="kit-dossier">
  <a class="kit-dossier-row" href="/applications/phytoplankton-for-bivalves/">
    <div><p class="kit-tag">01 · Aquaculture biotechnology <span class="kit-status live">Live dossier</span></p>
    <h3>Phytoplankton for bivalve hatcheries</h3>
    <p><strong>The problem:</strong> bivalve larvae only eat live microalgae, and hatcheries live or die on feed quality and stability. <strong>The mechanism:</strong> species, cell size and fatty-acid profile matched to larval stage. <strong>The evidence:</strong> established hatchery practice (FAO Fisheries Technical Paper 471). <strong>The limits:</strong> strain-dependent; not validated by Orr Biologicals; educational starting point, not a licensed hatchery protocol.</p>
    </div><span class="kit-dossier-go" aria-hidden="true">↗</span>
  </a>
  <div class="kit-dossier-row static">
    <div><p class="kit-tag">02 · Advanced microbiology &amp; bioprocessing <span class="kit-status map">Evidence map</span></p>
    <h3>Microbial cultivation systems &amp; process monitoring</h3>
    <p><strong>The mechanism:</strong> selection pressure, carbon and nitrogen management, gas exchange and mixing, monitored honestly. <strong>The evidence:</strong> lab-scale photobioreactor practice (Schagerl 2022; Benner 2022) and our <a href="/microalgae-cultivation/">cultivation pillar</a> and <a href="/photobioreactors/">reactor engineering explainer</a>. <strong>The limits:</strong> scale-up alters illumination and transport; no Orr Biologicals process is validated; see <a href="/research/">research approach</a>.</p>
    </div><span class="kit-dossier-go dim" aria-hidden="true">○</span>
  </div>
  <div class="kit-dossier-row static">
    <div><p class="kit-tag">03 · Spider silk &amp; biological materials <span class="kit-status dev">Dossier in development</span></p>
    <h3>Recombinant silk proteins &amp; biological fiber engineering</h3>
    <p><strong>The mechanism:</strong> spidroins combine crystalline strength with amorphous elasticity; recombinant expression (e.g. in <em>E. coli</em>) and protein assembly are the active engineering levers. <strong>The evidence:</strong> literature map only — start with Lewis, “Spider silk: the unraveling of a mystery,” <em>Accounts of Chemical Research</em>, 2006, and Kluge et al., “Spider silks and their applications,” <em>Trends in Biotechnology</em>, 2008. <strong>The limits:</strong> this page maps the field; it does not present Orr Biologicals results, protocols or products. A sourced dossier is written before it is published.</p>
    </div><span class="kit-dossier-go dim" aria-hidden="true">○</span>
  </div>
  <div class="kit-dossier-row static">
    <div><p class="kit-tag">04 · Environmental biotechnology <span class="kit-status dev">Dossier in development</span></p>
    <h3>Microalgae and nutrient recovery</h3>
    <p><strong>The mechanism:</strong> microalgae fix nitrogen and phosphorus from wastewater streams while producing harvestable biomass — the same organism treated as a nutrient sink and as a product. <strong>The evidence:</strong> literature map only — see Christenson &amp; Sims, “Production and harvesting of microalgae for wastewater treatment,” <em>Biotechnology Advances</em>, 2011. <strong>The limits:</strong> coupling ecology to engineered systems is hard; nothing here is a treatment system, and no removal percentage is claimed.</p>
    </div><span class="kit-dossier-go dim" aria-hidden="true">○</span>
  </div>
</div>

<div class="kit-note-box"><strong>A note on dossier maturity.</strong> A dossier ships when it can carry its claims: mechanism, evidence, limits and sources, or it stays labelled as a map. Aspiration is not evidence — the same rule we apply on bench protocols.</div>
<p>Citations here are indexes into the literature, not verified measurements by Orr Biologicals. Verify before you rely on them; <a href="/literature/">literature search</a> checks a DOI against public records.</p>
</div>''',
         next_links=[('/articles/', 'Read the literature'),
                     ('/research/', 'Our research approach')])


def build():
    build_bivalves()
    build_applications_hub()
    print('Applications hub (4 dossier rows) + 5 topic pages')


if __name__ == '__main__':
    build()
