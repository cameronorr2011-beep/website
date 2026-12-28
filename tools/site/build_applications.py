"""Curated Applications pages: practical algae and microbiology guides.

Deterministic: identical content, identical bytes. No build dates, no randomness.
Each topic has a main guide plus shorter sub-articles. Every claim is limited to
what its source supports. The shared interface (header/footer, CSS, skip link)
is applied afterwards by build_seo.py.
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
         'publisher': {'@id': f'{SITE}/#organization'},
         'isPartOf': {'@id': f'{SITE}/#website'}},
        breadcrumb,
        {'@type': 'Organization', '@id': f'{SITE}/#organization', 'name': 'Orr Biologicals', 'url': f'{SITE}/'},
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
            f'<meta property="og:image:alt" content="{og_title}">\n'
            '<meta name="twitter:card" content="summary_large_image">\n'
            f'<meta name="twitter:title" content="{og_title}">\n'
            f'<meta name="twitter:description" content="{html.escape(desc)}">\n'
            f'<meta name="twitter:image" content="{SITE}{og_image}">\n'
            f'<meta name="twitter:image:alt" content="{og_title}">\n'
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
BV_CRUMBS = [('Home', '/'), ('Applications', APP), ('Phytoplankton for bivalves', '/applications/phytoplankton-for-bivalves/')]

def build_bivalves():
    page(rel='applications/phytoplankton-for-bivalves/index.html',
         title='Live Microalgae for Bivalve Hatcheries | Orr Biologicals',
         desc='How bivalve hatcheries feed live microalgae to oyster, clam, scallop and mussel larvae: which species, how much to feed, water quality and limits.',
         og_image='/assets/real/oyster-spat.jpg', schema_type='WebPage',
         cat='Applications · Aquaculture',
         crumbs=BV_CRUMBS,
         body='''<h1>Live microalgae for bivalve hatcheries.</h1>
<p class="kit-page-dek">Oyster, clam, scallop and mussel larvae need live microalgae. They cannot eat flake, pellet or powder. Feed them the right cell species at the right size, and larval survival improves.</p>
<div class="kit-page-art"><img src="/assets/real/oyster-spat.jpg" width="1280" height="848" loading="lazy" alt="Many young oyster spat, each a few millimetres across, attached to a rough oyster shell."></div>
<p class="kit-page-meta"><span>Oyster spat on a shell. Photo: Louisiana Sea Grant, CC BY 2.0, via Wikimedia Commons.</span><span>Educational guide, not an aquaculture or veterinary certification</span></p>

<div class="prose">
<h2>Why live feed</h2>
<p>Bivalve larvae are filter feeders that do not select one cell type. They capture particles from about 1 to 10 micrometres across. Survival through the larval stages depends on how much you feed, cell size and nutritional value. Almost all commercial hatcheries feed larvae, from D-larvae to pediveligers, a mix of live species. Dried algae and yeast-based feeds have not replaced live phytoplankton at these stages.</p>

<h2>A workable mixed diet</h2>
<p>Most hatcheries use more than one species. A common pair is one golden strain (<em>Tisochrysis lutea</em> “T-Iso” or <em>Isochrysis galbana</em>) with a flagellate or a diatom such as <em>Pavlova lutheri</em> or a small <em>Chaetoceros</em> species. The two feeds cover different nutrient needs and cell sizes. Details: <a href="/applications/phytoplankton-for-bivalves/species-selection/">species and stage matching</a>.</p>

<h2>What this guide covers</h2>
<ol>
<li><a href="/applications/phytoplankton-for-bivalves/species-selection/">Species selection — matching cell size and nutrition to larval stage</a></li>
<li><a href="/applications/phytoplankton-for-bivalves/feeding-protocol/">The feeding protocol — concentration, frequency and siphoning</a></li>
<li><a href="/applications/phytoplankton-for-bivalves/water-quality/">Water quality — salinity, temperature, filtration and why copper kills tanks</a></li>
<li><a href="/applications/phytoplankton-for-bivalves/troubleshooting/">Troubleshooting — crashes, mortality, settlement failure</a></li>
</ol>

<h2>What home-scale rearing can do</h2>
<p>Hobbyists can keep a few algal cultures (<em>T-Iso</em> and Pavlova are easier to culture than many species) and raise a small batch of juvenile oysters or clams from purchased seed, often a few dozen animals. Expect 30–60 days from fertilisation to spat for warmwater oysters, high natural mortality, and strict water management. Yields are educational more than economic. <strong>Do not release farmed stock into open waters, and do not move broodstock across regions</strong> — biosecurity and hatchery regulations (including disease and genetic rules) apply; your local fisheries authority is the binding source, not this page.</p>
<h2>What this page is not</h2>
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
         title='Which Microalgae to Feed Bivalve Larvae | Orr Biologicals',
         desc='T-Iso, Pavlova, Chaetoceros and Tetraselmis: what each live feed is good for, typical cell sizes, and why hatcheries mix two or more species.',
         og_image='/assets/real/oyster-spat.jpg', schema_type='WebPage',
         cat='Applications · Bivalves / Nutrition',
         crumbs=BV_CRUMBS + [('Species selection', '/applications/phytoplankton-for-bivalves/species-selection/')],
         body='''<h1>Species selection.</h1>
<p class="kit-page-dek">Two criteria decide which feed to use: cell size and nutritional content.</p>
<div class="prose">
<h2>Common live feeds</h2>
<div class="kit-table-wrap"><table class="kit-table">
<thead><tr><th>Species (common name)</th><th>Cell size (approx.)</th><th>Notes</th></tr></thead>
<tbody>
<tr><td><em>Tisochrysis lutea</em> (“T-Iso”, golden algae)</td><td>~2–6 µm</td><td>Rich in DHA/EPA; easy to culture; widely used for larvae</td></tr>
<tr><td><em>Isochrysis galbana</em> (Tahitian golden)</td><td>~3–8 µm</td><td>Similar profile; widely used in hatcheries</td></tr>
<tr><td><em>Pavlova lutheri</em> ( Pavlova, flagellate)</td><td>~2–4 µm</td><td>Small, flagellated, good for early larvae; complements T-Iso</td></tr>
<tr><td><em>Chaetoceros calcitrans / C. muelleri</em> (diatoms)</td><td>~4–7 µm</td><td>Require silicate; dense nutrition; watch frustule size vs. larvae</td></tr>
<tr><td><em>Tetraselmis suecica</em> (green flagellate)</td><td>~7–12 µm</td><td>Larger, hardy; useful for juveniles and conditioning broodstock</td></tr>
</tbody></table></div>
<p>These sizes are approximate and vary by strain. Ask your supplier for the cell size of the strain you buy. Diatoms need silicate in the medium. They are highly nutritious, but they add one more thing to manage.</p>
<h2>Use a mix of species</h2>
<p>A mix of two species often gives better results than either species alone. Their essential fatty acids and sterols complement each other. DHA-rich T-Iso with a hardy diatom or Pavlova covers early and late larval stages. Keep at least one extra culture ready, because a single culture can crash in the week you need it.</p>
<p>Looking for a strain that is not on a supplier list? <a href="/phycolens">PhycoLens</a> scores any point on the world map out of 10 for likely microalgae. It shows the water conditions and satellite images behind the score. The score is a likelihood with evidence, not a guarantee that a species is there.</p>
<h2>No single best species</h2>
<p>The best species depends on water temperature, shellfish species, larval stage, and whether you measure survival, growth or spat yield. No single species wins in every case. Published hatchery manuals recommend tested mixes of two or three strains.</p>
<h2>Sources</h2>
<ol>
<li>Helm MM, Bourne N, Lovatelli A. <em>Hatchery culture of bivalves — A practical manual.</em> FAO Fisheries Technical Paper No. 471, Rome, 2004. <a href="https://www.fao.org/4/y5720e/y5720e00.htm">FAO</a> — species tables and rationing.</li>
</ol>
</div>''',
         next_links=[('/applications/phytoplankton-for-bivalves/', 'Back to bivalves overview'),
                     ('/applications/phytoplankton-for-bivalves/feeding-protocol/', 'The feeding protocol')])

    page(rel='applications/phytoplankton-for-bivalves/feeding-protocol/index.html',
         title='Feeding Bivalve Larvae: Amounts and Timing | Orr Biologicals',
         desc='How hatcheries feed live algae: target algal density, how often to feed, how to count larvae, and how to siphon and change water as a repeatable routine.',
         og_image='/assets/real/oyster-spat.jpg', schema_type='WebPage',
         cat='Applications · Bivalves / Protocol',
         crumbs=BV_CRUMBS + [('Feeding protocol', '/applications/phytoplankton-for-bivalves/feeding-protocol/')],
         body='''<h1>The feeding protocol.</h1>
<p class="kit-page-dek">Feeding works as a loop: count the larvae, feed what they clear, keep the tank clean, and record the result. Most hobby failures start with a guessed cell count.</p>
<div class="prose">
<h2>The feeding loop</h2>
<ol>
<li><strong>Count the larvae.</strong> Each day, sample a measured volume and estimate larvae per mL. A sudden drop points to a water problem, not hunger.</li>
<li><strong>Feed until the larvae clear the algae.</strong> A common practice is to add algae so that the larvae clear most of it within a few hours of feeding. If the tank is still bright green at the next feed, halve the dose. Target algal density depends on strain and larval stage. Suppliers publish cells per mL. A practical working range is about 10<sup>6</sup>–10<sup>7</sup> cells/mL at feeding.</li>
<li><strong>Feed twice a day</strong> for fast-growing warmwater larvae. Once a day can be enough for coldwater species.</li>
<li><strong>Siphon daily.</strong> Replace 30–50% of the tank water every 1–2 days and siphon out settled debris. Bacteria, not lack of food, usually cause young larvae to die.</li>
<li><strong>Keep a log.</strong> Record the date, ration, water temperature, counts and mortality.</li>
</ol>
<h2>Keep backup cultures</h2>
<p>Keep at least two algal stock cultures growing, and a third as a backup for crashes. The classic hobby setup is T-Iso in 1–2 L flasks with gentle aeration and cool-white fluorescent light. Scale up by doubling once a week, not by a sudden 5× jump.</p>
<h2>Mistakes to avoid</h2>
<p>Do not keep dosing algae until the tank is clear. Do not feed culture that is rotting or stagnant. Do not skip water changes because the tank looks clean. Do not raise larval density above what your algae cultures can feed.</p>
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
         desc='Salinity, temperature, pH and filtration for bivalve larvae, and the most toxic mistake in a shellfish room: copper anywhere near the system.',
         og_image='/assets/real/oyster-spat.jpg', schema_type='WebPage',
         cat='Applications · Bivalves / Water',
         crumbs=BV_CRUMBS + [('Water quality', '/applications/phytoplankton-for-bivalves/water-quality/')],
         body='''<h1>Water quality.</h1>
<p class="kit-page-dek">Bivalve larvae exchange oxygen and ammonia through their gills. Water chemistry decides whether they grow.</p>
<div class="prose">
<h2>Target ranges</h2>
<div class="kit-table-wrap"><table class="kit-table">
<thead><tr><th>Parameter</th><th>Typical marine working range</th><th>Why it matters</th></tr></thead>
<tbody>
<tr><td>Salinity</td><td>~28–34 psu for marine species</td><td>Larvae cannot control their internal salt balance and die</td></tr>
<tr><td>Temperature</td><td>Species-specific; warmwater oysters ~20–30 °C</td><td>Development speed depends on temperature. The wrong range stops settlement</td></tr>
<tr><td>pH</td><td>~7.8–8.3</td><td>Algal growth and shell formation depend on carbonate balance</td></tr>
<tr><td>Filtration</td><td>1 µm then UV for rearing water</td><td>Removes wild pathogens and competing grazers</td></tr>
<tr><td>Copper</td><td><strong>Zero, ever</strong></td><td>Copper is very toxic to shellfish larvae even at trace levels. One brass fitting can kill the whole tank</td></tr>
</tbody></table></div>
<h2>Ammonia</h2>
<p>Larvae release ammonia, and a crowded tank builds it up between water changes. Watch for slow movement, open valves and stalled growth. Replace 30–50% of the water every 1–2 days, siphon waste carefully, and do not rely on a gravel filter to break down ammonia. Marine larvae need clean water, not a biological filter.</p>
<h2>Copper: keep it out of the system</h2>
<p>Do not use copper pipes, brass valves, copper-based algaecides or hoses that leach copper. If your water comes through household plumbing, test it or assume it may contain copper. Water from a dedicated RO/DI unit with synthetic marine salt is the reliable option.</p>
<h2>Sources</h2>
<ol>
<li>Helm MM, Bourne N, Lovatelli A. <em>Hatchery culture of bivalves — A practical manual.</em> FAO Fisheries Technical Paper No. 471, Rome, 2004. <a href="https://www.fao.org/4/y5720e/y5720e00.htm">FAO</a> — water treatment, salinity and larval husbandry.</li>
</ol>
</div>''',
         next_links=[('/applications/phytoplankton-for-bivalves/', 'Back to bivalves overview'),
                     ('/applications/phytoplankton-for-bivalves/troubleshooting/', 'Troubleshooting')])

    page(rel='applications/phytoplankton-for-bivalves/troubleshooting/index.html',
         title='Troubleshooting Bivalve Larvae Failures | Orr Biologicals',
         desc='Crashing algal cultures, larval deaths and failure to settle: common failures in small-scale bivalve rearing, and which ones you cannot fix at home.',
         og_image='/assets/real/oyster-spat.jpg', schema_type='WebPage',
         cat='Applications · Bivalves / Failure modes',
         crumbs=BV_CRUMBS + [('Troubleshooting', '/applications/phytoplankton-for-bivalves/troubleshooting/')],
         body='''<h1>Troubleshooting.</h1>
<p class="kit-page-dek">Most failures show signs early. Learn to tell which failure you have before the tank is lost.</p>
<div class="prose">
<h2>Common problems</h2>
<div class="kit-table-wrap"><table class="kit-table">
<thead><tr><th>Symptom</th><th>Likely cause</th><th>What to do at home</th></tr></thead>
<tbody>
<tr><td>Algal culture turns brown or crashes</td><td>Contamination, light or nutrient exhaustion</td><td>Restart from a backup culture. Never feed a crashed culture to larvae.</td></tr>
<tr><td>Larvae clear none of the ration</td><td>Ciliates or rotifers eat the algae, or the larvae are stressed</td><td>Siphon immediately; check counts; consider a water change</td></tr>
<tr><td>Sudden overnight mortality</td><td>Temperature spike, oxygen crash, ammonia spike</td><td>Check the heater, aeration and the last water change. The cause is usually environmental, not disease.</td></tr>
<tr><td>Shells malform or stay thin</td><td>pH/alkalinity off, or a trace metal problem</td><td>Test pH and salinity; remove any brass or copper; use RO water with the proper salt mix</td></tr>
<tr><td>Larvae never settle onto spat cultch</td><td>Wrong temperature or salinity window, or unconditioned cultch</td><td>Match the species’ spawning window; use conditioned shell or spat catchers</td></tr>
<tr><td>Progressive mortality over days</td><td>Bacterial vibrio load</td><td>Stop feeding, replace at least 50% of the water, and ask a local hatchery or extension service. Home treatment options are limited.</td></tr>
</tbody></table></div>
<h2>What you cannot fix at home</h2>
<p>Basic care covers only part of larval culture. Bacterial disease, broodstock genetics and regulated disease controls need laboratory tests and expert advice. For repeated failure, contact your national fisheries institute or local extension service and ask for pathogen screening.</p>
<h2>Biosecurity</h2>
<p>Never move larvae, cultch or broodstock between estuaries or states without approval. Pathogens such as <em>Perkinsus</em> and <em>Bonamia</em> have damaged fisheries across borders. Keep hobby practice in contained systems and use purchased seed of known origin.</p>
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
         title='Algae Applications: Biotechnology in Use | Orr Biologicals',
         desc='Where algae biotechnology is used: live feed for bivalve hatcheries, microbial cultivation, silk proteins and nutrient recovery. Evidence and limits for each.',
         og_image='/assets/real/oyster-spat.jpg', schema_type='CollectionPage',
         cat='Applications · Guides and summaries',
         crumbs=[('Applications', APP)],
         body='''<h1>How algae biotechnology is used: evidence and limits</h1>
<p class="kit-page-dek">This section explains where algae and microbiology are used in practice. Each guide states the biological mechanism, what research has shown, what it has not shown, and what would still need proof. Sources are cited. Where a topic is only ready for a reading list, the page says so.</p>
<div class="prose">
<p class="kit-div-note"><span class="mono">This section</span> explains real problems and the evidence around them. The literature index is under <a href="/articles/">Articles</a>. Our own engineering projects are under <a href="/inventions/">Inventions</a>.</p>

<div class="kit-dossier">
  <a class="kit-dossier-row" href="/applications/phytoplankton-for-bivalves/">
    <div><p class="kit-tag">01 · Aquaculture biotechnology <span class="kit-status live">Full guide</span></p>
    <h3>Phytoplankton for bivalve hatcheries</h3>
    <p><strong>The problem:</strong> bivalve larvae only eat live microalgae. Hatcheries depend on feed quality and a stable supply. <strong>The mechanism:</strong> species, cell size and fatty-acid profile must match the larval stage. <strong>The evidence:</strong> established hatchery practice (FAO Fisheries Technical Paper 471). <strong>The limits:</strong> results vary by strain. Orr Biologicals has not validated these methods. This is an educational starting point, not a licensed hatchery protocol.</p>
    </div><span class="kit-dossier-go" aria-hidden="true">↗</span>
  </a>
  <div class="kit-dossier-row static">
    <div><p class="kit-tag">02 · Advanced microbiology &amp; bioprocessing <span class="kit-status map">Summary only</span></p>
    <h3>Microbial cultivation systems &amp; process monitoring</h3>
    <p><strong>The mechanism:</strong> selection pressure, carbon and nitrogen supply, gas exchange and mixing, all measured. <strong>The evidence:</strong> laboratory photobioreactor practice (Schagerl 2022; Benner 2022), and our pages on <a href="/microalgae-cultivation/">cultivation conditions</a> and <a href="/photobioreactors/">photobioreactor design</a>. <strong>The limits:</strong> scaling up changes light supply and transport. Orr Biologicals has not validated any process. See <a href="/research/">research methods</a>.</p>
    </div><span class="kit-dossier-go dim" aria-hidden="true">○</span>
  </div>
  <div class="kit-dossier-row static">
    <div><p class="kit-tag">03 · Spider silk &amp; biological materials <span class="kit-status dev">Guide in progress</span></p>
    <h3>Recombinant silk proteins &amp; biological fiber engineering</h3>
    <p><strong>The mechanism:</strong> spider silk proteins (spidroins) combine stiff crystalline regions with elastic regions. Recombinant expression (for example in <em>E. coli</em>) and protein assembly are the main engineering steps. <strong>The evidence:</strong> a reading list only. Start with Lewis, “Spider silk: the unraveling of a mystery,” <em>Accounts of Chemical Research</em>, 2006, and Kluge et al., “Spider silks and their applications,” <em>Trends in Biotechnology</em>, 2008. <strong>The limits:</strong> this page lists the field for reading. It does not present Orr Biologicals results, protocols or products. A full guide is written before it is published.</p>
    </div><span class="kit-dossier-go dim" aria-hidden="true">○</span>
  </div>
  <div class="kit-dossier-row static">
    <div><p class="kit-tag">04 · Environmental biotechnology <span class="kit-status dev">Guide in progress</span></p>
    <h3>Microalgae and nutrient recovery</h3>
    <p><strong>The mechanism:</strong> microalgae take up nitrogen and phosphorus from wastewater and produce biomass that can be harvested. The same organism removes nutrients and yields a product. <strong>The evidence:</strong> a reading list only. See Christenson &amp; Sims, “Production and harvesting of microalgae for wastewater treatment,” <em>Biotechnology Advances</em>, 2011. <strong>The limits:</strong> connecting a living culture to an engineered system is difficult. Nothing here is a treatment system, and we claim no removal percentage.</p>
    </div><span class="kit-dossier-go dim" aria-hidden="true">○</span>
  </div>
</div>

<div class="kit-note-box"><strong>About these labels.</strong> A full guide is published only when it covers the mechanism, the evidence, the limits and the sources. Until then, the page is marked as a summary or a reading list. A plan is not evidence.</div>
<p>Citations here point to published literature. They are not measurements by Orr Biologicals. Check them before you rely on them. The <a href="/literature/">literature search</a> tool checks a DOI against public records.</p>
</div>''',
         next_links=[('/articles/', 'Read the literature'),
                     ('/research/', 'Research methods')])


def build():
    build_bivalves()
    build_applications_hub()
    print('Applications hub (4 guide rows) + 5 topic pages')


if __name__ == '__main__':
    build()
