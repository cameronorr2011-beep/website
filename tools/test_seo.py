"""Full public-site SEO regression checks: stdlib only."""
import hashlib
import json
import re
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent / 'site'))
from seo_audit import ROOT, SITE, Page, inventory, pages, route, SITEMAP_EXCLUDED


class Resources(HTMLParser):
    def __init__(self, text):
        super().__init__(); self.refs = []; self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ('img', 'script') and a.get('src'): self.refs.append(a['src'])
        if tag == 'link' and a.get('rel') in ('stylesheet', 'icon', 'apple-touch-icon') and a.get('href'):
            self.refs.append(a['href'])


class SEOTests(unittest.TestCase):
    def test_indexable_metadata_and_uniqueness(self):
        live = (ROOT / '.arcade-live').is_file()
        rows = [r for r in inventory() if r['indexability'] == 'indexable']
        for key in ('current_title', 'current_description', 'canonical', 'h1'):
            values = [json.dumps(r[key]) for r in rows]
            self.assertEqual(len(values), len(set(values)), key)
        for r in rows:
            with self.subTest(page=r['file']):
                self.assertTrue(r['current_title']); self.assertTrue(r['current_description'])
                self.assertEqual(r['h1_count'], 1); self.assertEqual(r['canonical'], r['url'])
                self.assertFalse(r['schema_errors']); self.assertFalse(r['duplicate_ids'])
                for key in ('twitter:title', 'twitter:description', 'twitter:image', 'og:title', 'og:description', 'og:url'):
                    self.assertTrue(r['meta'].get(key), key)
                self.assertEqual(r['meta']['og:url'], r['url'])
                if not (live and r['url'] == SITE + '/'):
                    # While the arcade is live, old pages link "/homepage";
                    # "/" is the arcade (in arcade-sitemap.xml), not part of
                    # the old-page inventory.
                    self.assertTrue(r['internal_links_in'], 'orphan in source HTML')

    def test_sitemap_matches_canonical_indexable_pages(self):
        ns = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
        xml = ET.parse(ROOT / 'sitemap.xml')
        urls = [n.text for n in xml.findall('.//s:loc', ns)]
        live = (ROOT / '.arcade-live').is_file()
        expected = []
        for r in inventory():
            if r['indexability'] != 'indexable' or urlsplit(r['url']).path in SITEMAP_EXCLUDED: continue
            expected.append(SITE + '/homepage' if live and r['url'] == SITE + '/' else r['url'])
        self.assertCountEqual(urls, expected); self.assertEqual(len(urls), len(set(urls)))
        self.assertNotIn(SITE + '/game/', urls)
        self.assertIn(SITE + '/Simulation/', urls)
        for path in SITEMAP_EXCLUDED: self.assertNotIn(SITE + path, urls)
        # The store, algae and guide pages stay in the old-site sitemap.
        for must in ('/algae', '/culturekits', '/store', '/articles/', '/research/'):
            self.assertIn(SITE + must, urls)
        self.assertTrue(any('/blog/' in u for u in urls))
        if live:
            # Root "/" is the arcade (in arcade-sitemap.xml). The old homepage
            # is listed at /homepage and must stay indexable with its own canonical.
            self.assertIn(SITE + '/homepage', urls)
            self.assertNotIn(SITE + '/', urls)
            mirror = Page((ROOT / 'homepage.html').read_text(encoding='utf-8-sig'))
            self.assertEqual(mirror.canonical, SITE + '/homepage')
            self.assertEqual(mirror.meta.get('og:url'), SITE + '/homepage')
            self.assertNotIn('noindex', mirror.robots)
            self.assertEqual(mirror.title, Page((ROOT / 'index.html').read_text(encoding='utf-8-sig')).title)
        else:
            self.assertIn(SITE + '/', urls)
            self.assertNotIn(SITE + '/homepage', urls)
        for n in xml.findall('.//s:lastmod', ns):
            self.assertRegex(n.text, r'^\d{4}-\d{2}-\d{2}$')
        robots = (ROOT / 'robots.txt').read_text(encoding='utf-8')
        self.assertIn('Sitemap: ' + SITE + '/sitemap.xml', robots)
        self.assertIn('Sitemap: ' + SITE + '/arcade-sitemap.xml', robots)
        # No blanket disallow: only the private /internal/ folder is closed.
        self.assertNotIn('Disallow: /', [line.strip() for line in robots.splitlines()])
        self.assertIn('Allow: /', [line.strip() for line in robots.splitlines()])

    def test_homepage_mirror_links_store_algae_and_guides(self):
        mirror = (ROOT / 'homepage.html').read_text(encoding='utf-8')
        for href in ('href="/algae"', 'href="/culturekits"', 'href="/store"', 'href="/articles/"', 'href="/company"'):
            self.assertIn(href, mirror)
        self.assertNotIn('href="/"', mirror)

    def test_old_pages_point_home_links_at_homepage_while_arcade_is_live(self):
        # Only homepage references move: old pages keep their own canonical and
        # og:url, sent to /homepage instead of the arcade root while the flag exists.
        live = (ROOT / '.arcade-live').is_file()
        others = [p for p in pages() if p != ROOT / 'index.html']
        for path in others:
            text = path.read_text(encoding='utf-8-sig')
            with self.subTest(page=route(path)):
                self.assertNotEqual(Page(text).canonical, SITE + '/')
                if live:
                    for bad in ('href="/"', 'href="/#', 'href="/?', '"https://orrbiologicals.com/"', 'https://orrbiologicals.com/#'):
                        self.assertNotIn(bad, text)
                else:
                    for bad in ('href="/homepage', '"https://orrbiologicals.com/homepage', 'https://orrbiologicals.com/homepage#'):
                        self.assertNotIn(bad, text)
        if live:
            self.assertTrue(any('href="/homepage' in p.read_text(encoding='utf-8-sig') for p in others))

    def test_all_source_links_and_assets(self):
        parsed = {p: Page(p.read_text(encoding='utf-8-sig')) for p in pages()}
        for path, page in parsed.items():
            text = path.read_text(encoding='utf-8-sig')
            for ref in page.links + Resources(text).refs:
                with self.subTest(page=route(path), ref=ref):
                    url = urlsplit(urljoin(SITE + route(path), ref))
                    if url.scheme not in ('http', 'https') or url.netloc != 'orrbiologicals.com': continue
                    target = ROOT / url.path.lstrip('/')
                    if target.is_dir(): target /= 'index.html'
                    elif not target.exists(): target = target.with_suffix('.html')
                    self.assertTrue(target.is_file(), 'missing local target')
                    if url.fragment and target.suffix == '.html':
                        other = parsed.get(target) or Page(target.read_text(encoding='utf-8-sig'))
                        self.assertIn(url.fragment, other.ids)
            for image in page.images:
                self.assertIn('alt', image)
                if image.get('src') and 'noindex' not in page.robots:
                    self.assertTrue(image.get('width')); self.assertTrue(image.get('height'))

    def test_scientific_status_and_article_dates(self):
        for name in ('index.html', 'cyanoflow.html'):
            p = Page((ROOT / name).read_text(encoding='utf-8'))
            self.assertNotIn('Product', [x.get('@type') for x in p.schemas])
            for node in p.schemas: self.assertNotIn('offers', node)
        for path in (ROOT / 'blog').glob('*.html'):
            if path.stem == 'index': continue
            text = path.read_text(encoding='utf-8'); page = Page(text)
            self.assertTrue(page.headings['h2']); self.assertIn('href="/research/"', text)
            self.assertIn('href="/glossary', text)
            self.assertNotIn('Reserve a reactor', text)
            published = page.meta.get('article:published_time')
            self.assertTrue(published); self.assertIn('datetime="' + published + '"', text)
            for node in page.schemas:
                if node.get('@type') in ('Article', 'BlogPosting'):
                    self.assertEqual(node['datePublished'], published)
                    self.assertEqual(node['dateModified'], page.meta['article:modified_time'])
            self.assertIn('BreadcrumbList', [x.get('@type') for x in page.schemas])

    def test_classification_and_static_directories(self):
        kb = json.loads((ROOT / 'blog/data/kb.json').read_text(encoding='utf-8'))
        al = {x['slug'] for x in kb['algaephyte']}
        self.assertTrue({'control-loop-architecture', 'digital-twin-droop-steele-model', 'six-culture-signals-main-senses'} <= al)
        text = (ROOT / 'articles/index.html').read_text(encoding='utf-8')
        for article in kb['algaephyte'] + kb['cyanoflow']:
            self.assertIn('href="' + article['url'] + '"', text)
        self.assertNotIn('fetch("/blog/data/kb.json")', text)
        self.assertNotIn('Journal figure', text)
        cyano = (ROOT / 'cyanoflow.html').read_text(encoding='utf-8')
        for article in kb['cyanoflow']: self.assertIn('href="' + article['url'] + '"', cyano)

    def test_build_is_deterministic_and_does_not_replace_home(self):
        files = [ROOT / x for x in ('index.html', 'articles/index.html', 'cyanoflow.html', 'blog/data/kb.json', 'sitemap.xml')]
        digest = lambda: [hashlib.sha256(p.read_bytes()).hexdigest() for p in files]
        before = digest()
        subprocess.run([sys.executable, str(ROOT / 'tools/site/build_seo.py')], check=True, capture_output=True)
        subprocess.run([sys.executable, str(ROOT / 'tools/site/apply_consent.py')], check=True, capture_output=True)
        # The real build then runs apply_arcade_links.py, which points old-page
        # root links and JSON-LD at /homepage while the flag exists (and
        # reverses them when it is gone). Run it too so the tree stays clean.
        subprocess.run([sys.executable, str(ROOT / 'tools/site/apply_arcade_links.py')], check=True, capture_output=True)
        self.assertEqual(before, digest())
        self.assertIn('/js/consent.js?v=', (ROOT / 'applications/index.html').read_text(encoding='utf-8'))

    def test_modular_home_sources_and_build_entrypoints(self):
        from build_home import render
        self.assertEqual((ROOT / 'index.html').read_text(encoding='utf-8'), render())
        page = render()
        h1 = ' '.join(Page(page).headings['h1'][0].split()).lower()
        self.assertEqual(h1, 'live microalgae, for hatcheries and reef tanks.')
        self.assertIn('class="site-head"', page)
        self.assertIn('class="hero2"', page)
        self.assertIn('What we grow and sell', page)
        self.assertIn('$35', page)
        for name in ('build.ps1', 'rebuild.ps1'):
            text = (ROOT / name).read_text(encoding='utf-8-sig')
            self.assertNotIn('SliceLines', text)
            self.assertNotIn('cssMarkers', text)
        rebuild = (ROOT / 'rebuild.ps1').read_text()
        self.assertIn('npm run build', rebuild)

    def test_pillars_and_species_are_connected(self):
        for slug in ('algae-biotechnology', 'microalgae-cultivation', 'photobioreactors', 'algaephyte'):
            text = (ROOT / slug / 'index.html').read_text(encoding='utf-8')
            page = Page(text)
            self.assertGreater(len(page.headings['h2']), 5)
            self.assertGreater(len(' '.join(page.text).split()), 400)
            self.assertIn('href="/research/"', text)
        blog = (ROOT / 'articles/index.html').read_text(encoding='utf-8')
        self.assertLess(blog.index('id="picks"'), blog.index('id="kb"'))
        for public in ('/blog/', '/cyanoflow', '/assets/', '/blog/data/'):
            self.assertNotIn('Disallow: ' + public, (ROOT / 'robots.txt').read_text())
        app_hub = (ROOT / 'applications/index.html').read_text(encoding='utf-8')
        self.assertIn('How algae biotechnology is used', app_hub)
        self.assertIn('href="/applications/phytoplankton-for-bivalves/"', app_hub)

    def test_header_navigation_is_consistent(self):
        expected = ('/articles/', '/applications/', '/inventions/')
        for path in pages():
            if path.relative_to(ROOT).as_posix().startswith('game/'):
                continue
            text = path.read_text(encoding='utf-8-sig')
            m = re.search(r'<header class="nav"[^>]*>[\s\S]*?</header>', text)
            if not m: continue
            header = m.group(0)
            with self.subTest(page=route(path)):
                for href in expected:
                    self.assertIn('href="' + href + '"', header)
                self.assertNotIn('href="/Simulation/"', header)
                self.assertNotIn('href="/culturetrace/"', header)
                self.assertNotIn('href="/papertrail/"', header)
                self.assertIn('href="/applications/"', header)
                self.assertIn('href="/inventions/"', header)
                self.assertNotIn('/#products', header)
                self.assertNotIn('Pilot access', header)
                self.assertNotIn('href="/blog/"', header)
        footer = (ROOT / 'sections/footer.html').read_text(encoding='utf-8')
        self.assertIn('>Contact</a>', footer)
        home = (ROOT / 'index.html').read_text(encoding='utf-8')
        for href in ('/articles/', '/algae', '/culturekits', '/company'):
            self.assertIn('href="' + href + '"', home)
        self.assertNotIn('/papertrail/', home)

    def test_prose_links_are_not_underlined(self):
        css = (ROOT / 'css/extras.css').read_text(encoding='utf-8')
        m = re.search(r'\.prose a\{[^}]*\}', css)
        self.assertTrue(m, '.prose a rule missing')
        self.assertNotIn('text-decoration', m.group(0))

    def test_support_donation_transparency(self):
        address = 'clumsyparsnip913@walletofsatoshi.com'
        support = (ROOT / 'support/index.html').read_text(encoding='utf-8')
        self.assertIn(address, support)
        self.assertIn('data-copy="', support)
        self.assertIn('/support/', support)
        self.assertIn('voluntary', support)
        # Transparency statements must be present, and the wallet identity
        # must never be presented as a charity, a returning product or a QR.
        self.assertIn('not a registered charity', support)
        self.assertIn('not tax-deductible', support)
        self.assertIn('seed phrase', support.lower())
        # No misleading claims and no QR that we cannot verify ourselves.
        self.assertNotIn('is a registered charity', support)
        self.assertNotIn('guaranteed returns', support)
        self.assertNotIn('qrcode', support.lower())

    def test_literature_engine_wiring(self):
        page = (ROOT / 'literature/index.html').read_text(encoding='utf-8')
        js = (ROOT / 'js/literature.js').read_text(encoding='utf-8')
        for host in ('api.crossref.org', 'api.openalex.org'):
            with self.subTest(host=host):
                self.assertIn(host, page)
                self.assertIn(host, js)
        # The engine must ship working states and no fabricated records.
        self.assertIn('/js/literature.js', page)
        self.assertIn('never bypasses paywalls', page)
        self.assertIn('10.1038/171737a0', page)
        self.assertIn('placeholder=', page[page.index('litQuery') - 400:page.index('litQuery') + 200])
        self.assertNotIn('innerHTML', js)
        self.assertIn('textContent', js)
        self.assertIn('AbortController', js)
        self.assertIn('sessionStorage', js)
        self.assertIn('normalizeDoi', js)
        self.assertIn('cited_by_count', js)
        self.assertIn('best_oa_location', js)
        footer = (ROOT / 'sections/footer.html').read_text(encoding='utf-8')
        self.assertIn('/literature/', footer)

    def test_retired_neuro_surfaces_are_gone(self):
        # The neuroscience and NeuroML surfaces were removed entirely: no
        # pages, no data, no styles, no imagery and no links may remain.
        self.assertFalse((ROOT / 'neuroML').exists())
        self.assertFalse((ROOT / 'neuroscience').exists())
        self.assertFalse((ROOT / 'css/neuro.css').exists())
        self.assertFalse((ROOT / 'assets/images/microns-neuron.svg').exists())
        dev = (ROOT / 'developers/index.html').read_text(encoding='utf-8')
        home = (ROOT / 'index.html').read_text(encoding='utf-8')
        for text, label in ((dev, 'developers'), (home, 'home')):
            with self.subTest(page=label):
                self.assertNotIn('/neuroML/', text)
                self.assertNotIn('/neuroscience/', text)
                self.assertNotIn('NeuroML', text)
                self.assertNotIn('Neuroscience', text)
                self.assertNotIn('connectomics', text.lower())
        # No fabricated biological quantities or completeness claims.
        for text, label in ((dev, 'developers'), (home, 'home')):
            with self.subTest(page=label):
                self.assertNotRegex(text, r'\b\d{1,3}(,\d{3})+\s+neurons')
                self.assertNotIn('fully reconstructed', text)
                self.assertNotIn('synaptic-resolution whole', text)
        # The developers page is honest about having no public API.
        self.assertIn('No API is live.', dev)
        self.assertNotIn('/api/v1/neurons/{id}', dev)
        # The developers page remains reachable from the shared site navigation.
        self.assertIn('/developers/', dev)

    def test_google_font_ranges_are_valid(self):
        for path in pages():
            text = path.read_text(encoding='utf-8-sig')
            self.assertNotIn('Source+Serif+4:opsz,wght@8..60,0..560', text, str(path))

    def test_redirect_rule_invariants(self):
        text = (ROOT / '.htaccess').read_text(encoding='utf-8-sig')
        self.assertIn('^/pavlova-lutheri', text)
        control = [line for line in text.splitlines() if line.startswith('Redirect') and '/control-loop-architecture' in line]
        self.assertEqual(len(control), 1); self.assertIn('/blog/control-loop-architecture', control[0])
        self.assertNotIn('Redirect 301 /research', text)
        self.assertLess(text.index('index(?:\\.html)?'), text.index('# --- clean URLs:'))
        self.assertIn('RewriteRule ^(?:sections|tools|docs)', text)
        # The /docs convenience redirect must be exact-match: a prefix
        # `Redirect 301 /docs` (mod_alias) runs before the per-directory F
        # rule and would 301 every /docs/* artifact to the homepage instead
        # of letting the F rule block it with 403.
        docs_lines = [line for line in text.splitlines() if line.startswith('Redirect') and '/docs' in line]
        self.assertEqual(len(docs_lines), 1)
        # The old homepage lives at /homepage while the FizzArcade flag exists,
        # so legacy section anchors target /homepage#... (see tools/test_arcade.py).
        self.assertEqual(docs_lines[0].strip(), 'RedirectMatch 301 ^/docs/?$ /homepage#journal')
        # FizzArcade root switch: flag-gated rules plus /homepage fallback.
        self.assertIn('RewriteCond %{DOCUMENT_ROOT}/.arcade-live -f', text)
        self.assertIn('RewriteRule ^$ arcade/index.html [L]', text)
        self.assertIn('RewriteCond %{DOCUMENT_ROOT}/.arcade-live !-f', text)
        self.assertIn('RewriteRule ^homepage(?:\\.html)?/?$ / [R=301,L]', text)


if __name__ == '__main__': unittest.main()
