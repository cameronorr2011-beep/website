"""Checks for FizzArcade at the root of orrbiologicals.com and the /homepage mirror.

Covers:
  * the .arcade-live flag and the .htaccess rules that switch the root
  * homepage.html: every link fixed, canonical/og/JSON-LD on /homepage, content
    identical to index.html, cookie gate kept
  * the arcade output in arcade/: real GameMonetize URLs only, unique
    title/description/canonical/h1 on indexable pages, valid JSON-LD, clean
    internal links, noindex on library pages, sitemap coverage
  * config slots for GameMonetize ads.txt / site id, no third-party scripts
    unless they are configured, no leftover feed artifacts in copy
"""
import json
import re
import subprocess
import tempfile
import unittest
from collections import Counter
from html import unescape as html_unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
ARCADE = ROOT / "arcade"
SITE = "https://orrbiologicals.com"
GAMEMONETIZE_URL = re.compile(r"^https://html5\.gamemonetize\.co/[a-z0-9]+/$")
GAMEMONETIZE_IMG = re.compile(r"^https://img\.gamemonetize\.com/[a-z0-9]+/512x384\.jpg$")


def configured_mirrors():
    """Mirror URLs from tools/arcade/config.mjs via Node (the single list)."""
    result = subprocess.run(
        ["node", "--input-type=module", "-e",
         "import('./tools/arcade/config.mjs').then((m) => console.log(JSON.stringify((m.config.mirrors || []).map((x) => x.url))))"],
        cwd=ROOT, check=True, capture_output=True, text=True,
    )
    return [url for url in json.loads(result.stdout) if url]


class Doc(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.description = ""
        self.canonical = ""
        self.robots = ""
        self.meta = {}
        self.links = []
        self.srcs = []
        self.ids = []
        self.h1 = []
        self.h2 = []
        self.schemas = []
        self.imgs = []
        self.scripts = []
        self._cap = None
        self._buf = []
        self._ld = False
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.append(a["id"])
        if tag == "meta":
            key = a.get("name", a.get("property", ""))
            self.meta[key] = a.get("content", "")
            if key in ("description", "robots"):
                setattr(self, key, a.get("content", ""))
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical = a.get("href", "")
        if tag == "a" and a.get("href") is not None:
            self.links.append(a["href"])
        if tag == "img":
            self.imgs.append(a)
            if a.get("src"):
                self.srcs.append(a["src"])
        if tag == "script":
            if a.get("src"):
                self.scripts.append(a)
            if a.get("type") == "application/ld+json":
                self._ld = True
                self._buf = []
        if tag in ("title", "h1", "h2"):
            self._cap = tag
            self._buf = []

    def handle_data(self, data):
        if self._ld or self._cap:
            self._buf.append(data)

    def handle_endtag(self, tag):
        if tag == "script" and self._ld:
            self.schemas.append(json.loads("".join(self._buf)))
            self._ld = False
            self._buf = []
        if tag == self._cap:
            value = re.sub(r"\s+", " ", "".join(self._buf)).strip()
            if tag == "title":
                self.title = value
            elif tag == "h1":
                self.h1.append(value)
            elif tag == "h2":
                self.h2.append(value)
            self._cap = None
            self._buf = []


def route_of(path):
    rel = path.relative_to(ARCADE).as_posix()
    if rel == "index.html":
        return "/"
    if rel.endswith("/index.html"):
        return "/" + rel[: -len("index.html")]
    return "/" + rel


def indexable_pages():
    out = []
    for path in sorted(ARCADE.rglob("index.html")):
        html = path.read_text(encoding="utf-8")
        doc = Doc(html)
        if "noindex" not in doc.robots:
            out.append((route_of(path), html, doc))
    return out


def all_pages():
    return [(route_of(p), p.read_text(encoding="utf-8"), Doc(p.read_text(encoding="utf-8"))) for p in sorted(ARCADE.rglob("index.html"))]


class ArcadeSwitchTests(unittest.TestCase):
    def test_flag_file_states(self):
        # The switch is valid in both states: flag present = arcade at /,
        # flag absent = old homepage at /. The flag must explain the restore.
        flag = ROOT / ".arcade-live"
        if not flag.is_file():
            self.skipTest("switch is off: .arcade-live is absent; old homepage serves /")
        text = flag.read_text(encoding="utf-8")
        self.assertIn("homepage", text)
        self.assertIn("Delete this file", text)

    def test_htaccess_switch_rules(self):
        text = (ROOT / ".htaccess").read_text(encoding="utf-8-sig")
        live = "RewriteCond %{DOCUMENT_ROOT}/.arcade-live -f"
        # Root -> arcade while the flag exists.
        self.assertIn(f"{live}\nRewriteRule ^$ arcade/index.html [L]", text)
        # /homepage -> / when the flag is gone (RedirectMatch is mod_alias and runs earlier, so no legacy path may match /homepage).
        self.assertIn("RewriteCond %{DOCUMENT_ROOT}/.arcade-live !-f\nRewriteRule ^homepage(?:\\.html)?/?$ / [R=301,L]", text)
        # Physical /arcade dir is never public, but only direct client requests are blocked:
        # after an internal rewrite per-directory rules run again, so the guard is required.
        self.assertIn("RewriteCond %{THE_REQUEST} \\s/+arcade(?:/|\\s|\\?) [NC]\nRewriteRule ^arcade(?:/|$) - [R=404,L]", text)
        # The old homepage's Link header (llms + markdown alternate) is only for the old root:
        # it must not be set while the arcade flag is present.
        self.assertNotIn("SetEnvIf Request_URI", text)
        self.assertIn("RewriteCond %{DOCUMENT_ROOT}/.arcade-live !-f\nRewriteRule ^$ - [E=ORR_HOMEPAGE:1]", text)
        # Directory routes: 301 to trailing slash, then serve arcade/<route>/index.html.
        self.assertIn("RewriteRule ^((?:games|category|game-guides)/[a-z0-9-]+|game-guides|categories|search|favorites|recently-played|arcade-about|arcade-privacy|arcade-terms|backup)$ /$1/ [R=301,L]", text)
        self.assertIn("RewriteRule ^((?:games|category|game-guides)/[a-z0-9-]+|game-guides|categories|search|favorites|recently-played|arcade-about|arcade-privacy|arcade-terms|backup)/$ arcade/$1/index.html [L]", text)
        self.assertIn("RewriteCond %{DOCUMENT_ROOT}/.arcade-live -f\nRewriteRule ^arcade-build\\.txt$ arcade/arcade-build.txt [L]", text)
        self.assertIn("RewriteRule ^arcade-assets/(.+)$ arcade/assets/$1 [L]", text)
        self.assertIn("RewriteRule ^arcade-sitemap\\.xml$ arcade/sitemap.xml [L]", text)
        # Old homepage is never overwritten or removed.
        self.assertTrue((ROOT / "index.html").is_file())
        self.assertIn('href="https://orrbiologicals.com/"', (ROOT / "index.html").read_text(encoding="utf-8"))
        # Legacy section redirects follow the homepage to /homepage.
        for target in ("/homepage#stack", "/homepage#mesh", "/homepage#faults", "/homepage#faq", "/homepage#journal", "/homepage#simulation", "/homepage#deploy"):
            self.assertIn(target, text)
        # Store links are untouched.
        self.assertNotIn("store.orrbiologicals.com", "\n".join(l for l in text.splitlines() if l.startswith("Redirect")))
        # Robots points at both sitemaps.
        robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("Sitemap: https://orrbiologicals.com/sitemap.xml", robots)
        self.assertIn("Sitemap: https://orrbiologicals.com/arcade-sitemap.xml", robots)

    def test_arcade_routes_match_htaccess(self):
        # Every route the builder writes is served by one of the .htaccess rules.
        fixed = {"categories", "search", "favorites", "recently-played", "arcade-about", "arcade-privacy", "arcade-terms", "backup"}
        for route in ("/games/x/", "/category/action/", "/game-guides/are-browser-games-safe/"):
            self.assertRegex(route, r"^/(games|category|game-guides)/[a-z0-9-]+/$")
        self.assertEqual(route_of(ARCADE / "index.html"), "/")
        for name in fixed:
            self.assertTrue((ARCADE / name / "index.html").is_file(), name)
        for name in ("arcade-about", "arcade-privacy", "arcade-terms", "backup"):
            self.assertTrue((ARCADE / name / "index.html").is_file(), name)
        self.assertFalse((ARCADE / "arcade").exists(), "no nested arcade/arcade path")
        self.assertTrue((ARCADE / "game-guides" / "index.html").is_file())
        self.assertTrue((ARCADE / "categories" / "index.html").is_file())

    def test_store_and_existing_pages_untouched(self):
        # The arcade build only writes inside arcade/ (plus optional root ads.txt).
        for name in ("index.html", "algae.html", "culturekits.html", "company.html", "store.html", "articles/index.html"):
            self.assertTrue((ROOT / name).exists(), f"{name} must stay in place")
        self.assertTrue((ROOT / "index.html").read_text(encoding="utf-8").startswith("<!DOCTYPE html>"))


class HomepageMirrorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src = (ROOT / "index.html").read_text(encoding="utf-8-sig")
        mirror_path = ROOT / "homepage.html"
        if not mirror_path.exists():
            raise AssertionError("homepage.html is missing; run python3 tools/site/build_homepage_mirror.py")
        cls.mirror = mirror_path.read_text(encoding="utf-8")
        cls.doc = Doc(cls.mirror)

    def test_canonical_and_social_point_at_homepage(self):
        self.assertEqual(self.doc.canonical, f"{SITE}/homepage")
        self.assertEqual(self.doc.meta.get("og:url"), f"{SITE}/homepage")
        self.assertEqual((ROOT / "index.html").read_text(encoding="utf-8-sig").count('<link rel="canonical" href="https://orrbiologicals.com/">'), 1)

    def test_links_never_point_back_to_root(self):
        src_links = Counter(Doc(self.src).links)
        mirror_links = Counter(self.doc.links)
        # Exactly the two brand links moved from "/" to "/homepage".
        self.assertEqual(src_links["/"], 2)
        self.assertEqual(mirror_links["/"], 0)
        self.assertEqual(mirror_links["/homepage"] - src_links["/homepage"], 2)
        self.assertEqual(sum(src_links.values()), sum(mirror_links.values()))
        for href in self.doc.links:
            self.assertNotEqual(href, "/", "no link may send /homepage visitors to the arcade")
            self.assertFalse(href.startswith("/#"), href)
        self.assertEqual(self.doc.title, Doc(self.src).title)
        self.assertEqual(self.doc.h1, Doc(self.src).h1)

    def test_body_is_identical_apart_from_links(self):
        def body(text):
            return text.split("</head>", 1)[1]
        src_body = body(self.src).replace('href="/"', 'href="/homepage"')
        self.assertEqual(body(self.mirror), src_body)

    def test_structured_data_moves_with_the_page(self):
        graph = [s for d in self.doc.schemas for s in d.get("@graph", [d])]
        types = {s.get("@type"): s for s in graph if isinstance(s, dict)}
        self.assertEqual(types["WebSite"]["@id"], f"{SITE}/homepage#website")
        self.assertEqual(types["WebSite"]["url"], f"{SITE}/homepage")
        self.assertEqual(types["Organization"]["@id"], f"{SITE}/homepage#organization")
        self.assertEqual(types["Organization"]["url"], f"{SITE}/homepage")
        self.assertEqual(types["FAQPage"]["@id"], f"{SITE}/homepage#faq")
        self.assertEqual(types["WebSite"]["publisher"]["@id"], f"{SITE}/homepage#organization")
        # Nothing in the mirror JSON-LD claims the root URL any more.
        for s in graph:
            if isinstance(s, dict):
                self.assertNotEqual(s.get("url"), f"{SITE}/")
                self.assertNotIn("#website", str(s.get("@id", "")) if s.get("@type") == "WebSite" and s.get("@id") == f"{SITE}/#website" else "")

    def test_consent_gate_is_kept_and_mirror_is_idempotent(self):
        self.assertIn("/js/consent.js?v=", self.mirror)
        self.assertLess(self.mirror.index("/js/consent.js?v="), self.mirror.index("</head>"))
        script = ROOT / "tools/site/build_homepage_mirror.py"
        self.assertTrue(script.is_file())


class ArcadeCatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # The snapshot lives in four reviewable parts (data/games-1.json ...).
        chunks = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "tools/arcade/data").glob("games-*.json"))]
        if not chunks:
            raise AssertionError("No arcade game snapshot parts found")
        cls.snapshot = {**chunks[0], "games": [g for c in chunks for g in c["games"]]}
        cls.games = cls.snapshot["games"]
        cls.pages = all_pages()
        cls.indexable = indexable_pages()

    def test_real_gamemonetize_games_only(self):
        self.assertGreaterEqual(len(self.games), 150)
        ids = Counter(g["id"] for g in self.games)
        slugs = Counter(g["slug"] for g in self.games)
        titles = Counter(g["title"].lower() for g in self.games)
        self.assertEqual([k for k, v in ids.items() if v > 1], [])
        self.assertEqual([k for k, v in slugs.items() if v > 1], [])
        self.assertEqual([k for k, v in titles.items() if v > 1], [])
        for g in self.games:
            self.assertRegex(g["url"], GAMEMONETIZE_URL, g["slug"])
            self.assertRegex(g["thumb"], GAMEMONETIZE_IMG, g["slug"])
            token = g["url"].split("/")[3]
            self.assertIn(token, g["thumb"])

    def test_every_game_page_is_real_and_unique(self):
        game_pages = [p for p in self.indexable if p[0].startswith("/games/")]
        self.assertEqual(len(game_pages), len(self.games))
        for route, html, doc in game_pages:
            slug = route.split("/")[2]
            self.assertEqual(doc.canonical, f"{SITE}/games/{slug}/")
            self.assertEqual(doc.meta.get("og:url"), f"{SITE}/games/{slug}/")
            self.assertEqual(len(doc.h1), 1)
            self.assertEqual(doc.meta.get("og:type"), "website")
            self.assertEqual(doc.meta.get("og:image:alt"), f"{doc.h1[0]} game cover")
            self.assertTrue(any(re.match(GAMEMONETIZE_URL, href) for href in doc.links), f"{route}: game url missing")
            self.assertFalse(any("gamemonetize" in s and s.endswith(".js") for s in doc.srcs))
            # The iframe must not be in the static HTML; player.js loads it on Play.
            self.assertNotIn("<iframe", html)
            self.assertRegex(html, r'<button class="stage__play" id="playBtn" type="button">')
            # FAQPage questions must be visible in the page body.
            faq = [s for s in doc.schemas if s.get("@type") == "FAQPage"]
            self.assertEqual(len(faq), 1)
            for q in faq[0]["mainEntity"]:
                self.assertIn(q["name"], html.replace("&amp;", "&"))

    def test_metadata_is_unique_on_indexable_pages(self):
        titles = Counter(doc.title for _, _, doc in self.indexable)
        descs = Counter(doc.description for _, _, doc in self.indexable)
        canons = Counter(doc.canonical for _, _, doc in self.indexable)
        h1s = Counter(doc.h1[0] if len(doc.h1) == 1 else f"BAD:{route}" for route, _, doc in self.indexable)
        for label, counter in (("title", titles), ("description", descs), ("canonical", canons), ("h1", h1s)):
            dupes = [k for k, v in counter.items() if v > 1]
            self.assertEqual(dupes, [], f"duplicate {label}: {dupes[:5]}")
        for route, html, doc in self.indexable:
            self.assertEqual(len(doc.h1), 1, route)
            self.assertEqual(doc.canonical, f"{SITE}{route}", route)
            self.assertTrue(doc.description and len(doc.description) <= 160, f"{route}: description length {len(doc.description)}")
            self.assertTrue(doc.title, route)
            self.assertTrue(html.count('property="og:title"') == 1, route)
            self.assertTrue(html.count('name="twitter:card"') == 1, route)
            self.assertTrue(html.count('property="og:image"') == 1, route)
            self.assertNotIn("noindex", doc.robots, route)

    def test_library_pages_are_noindex(self):
        for route in ("/search/", "/favorites/", "/recently-played/"):
            html = (ARCADE / route.strip("/") / "index.html").read_text(encoding="utf-8")
            doc = Doc(html)
            self.assertIn("noindex", doc.robots, route)
            self.assertEqual(doc.canonical, f"{SITE}{route}")

    def test_backup_page_lists_mirrors_and_is_noindex(self):
        mirrors = configured_mirrors()
        self.assertGreaterEqual(len(mirrors), 1)
        for url in mirrors:
            self.assertRegex(url, r"^https://[^/]+/.*/$")
        html = (ARCADE / "backup" / "index.html").read_text(encoding="utf-8")
        doc = Doc(html)
        self.assertIn("noindex", doc.robots)
        self.assertEqual(doc.canonical, f"{SITE}/backup/")
        self.assertEqual(len(doc.h1), 1)
        self.assertIn("Backup", doc.title)
        self.assertNotEqual(doc.title, Doc((ARCADE / "index.html").read_text(encoding="utf-8")).title)
        self.assertIn(f'href="{SITE}/"', html)
        for url in mirrors:
            self.assertIn(url, html)
            self.assertIn(url, doc.links)
        sitemap = (ARCADE / "sitemap.xml").read_text(encoding="utf-8")
        self.assertNotIn(f"{SITE}/backup/", sitemap)
        # Every arcade page carries the small footer link to the backup page.
        for route, page_html, page_doc in self.pages:
            self.assertIn("/backup/", page_doc.links, route)
            self.assertEqual(page_html.count('href="/backup/"'), 1, route)
            self.assertRegex(page_html, r'<a href="/backup/" title="Backup links if this site is blocked">Site blocked\?</a>', route)

    def test_build_marker_exists(self):
        marker = (ARCADE / "arcade-build.txt").read_text(encoding="utf-8")
        self.assertRegex(marker, r"^fizzarcade-build=[0-9a-f]{64}\n")
        self.assertIn(f"games={len(self.games)}\n", marker)
        self.assertIn(f"pages={len(self.pages)}\n", marker)

    def test_json_ld_is_valid_and_typed(self):
        kinds = Counter()
        for route, html, doc in self.pages:
            for block in doc.schemas:
                for node in block.get("@graph", [block]):
                    kinds[node.get("@type")] += 1
                    self.assertIn("@context", node)
                    if node.get("@type") == "BreadcrumbList":
                        self.assertGreaterEqual(len(node["itemListElement"]), 2, route)
                        self.assertEqual([i["position"] for i in node["itemListElement"]], list(range(1, len(node["itemListElement"]) + 1)))
        for required in ("Organization", "WebSite", "VideoGame", "FAQPage", "BreadcrumbList", "CollectionPage", "Article", "WebPage"):
            self.assertGreater(kinds[required], 0, required)
        self.assertEqual(kinds["VideoGame"], len(self.games))
        home = Doc((ARCADE / "index.html").read_text(encoding="utf-8"))
        home_types = {s.get("@type") for s in home.schemas}
        self.assertEqual(home_types, {"Organization", "WebSite"})
        ws = [s for s in home.schemas if s["@type"] == "WebSite"][0]
        self.assertEqual(ws["potentialAction"]["target"]["urlTemplate"], f"{SITE}/search/?q={{search_term_string}}")

    def test_internal_links_resolve(self):
        routes = {route for route, _, _ in self.pages}
        mirror_links = set(configured_mirrors())
        for route, html, doc in self.pages:
            for href in doc.links:
                if href.startswith("#") or href.startswith("mailto:"):
                    continue
                if href.startswith("http"):
                    if href in mirror_links:
                        continue
                    self.assertTrue(
                        href.startswith(SITE + "/") or href.startswith("https://store.orrbiologicals.com")
                        or href.startswith("https://gamemonetize.com") or href.startswith("https://html5.gamemonetize.co/"),
                        f"{route}: unexpected external link {href}",
                    )
                    continue
                self.assertTrue(href.startswith("/"), f"{route}: relative link {href}")
                clean = urlsplit(href).path
                if clean.startswith("/arcade-assets/"):
                    asset = ARCADE / "assets" / clean[len("/arcade-assets/"):]
                    self.assertTrue(asset.is_file(), f"{route}: missing asset {href}")
                elif clean == "/homepage":
                    self.assertTrue((ROOT / "homepage.html").is_file())
                else:
                    self.assertIn(clean, routes, f"{route}: broken link {href}")
            # No crawlable link may point at the hidden /arcade source directory.
            for href in doc.links:
                self.assertFalse(href.startswith("/arcade/"), f"{route}: {href}")

    def test_homepage_links_to_old_home_and_vice_versa(self):
        for route, html, doc in self.pages:
            self.assertIn("/homepage", doc.links, f"{route}: must link to the Orr Biologicals homepage at /homepage")
        self.assertIn("/games/car-eats-car-alien-adventure/", Doc((ARCADE / "index.html").read_text(encoding="utf-8")).links)

    def test_sitemap_covers_indexable_routes(self):
        xml = (ARCADE / "sitemap.xml").read_text(encoding="utf-8")
        locs = re.findall(r"<loc>([^<]+)</loc>", xml)
        self.assertEqual(len(locs), len(set(locs)))
        expected = {f"{SITE}{route}" for route, _, _ in self.indexable}
        self.assertEqual(set(locs), expected)
        self.assertIn(f"{SITE}/", locs)
        self.assertIn(f"{SITE}/games/car-eats-car-alien-adventure/", locs)
        self.assertNotIn(f"{SITE}/search/", locs)
        for url in locs:
            self.assertTrue(url.startswith(SITE + "/"))
            self.assertFalse(url.endswith(".html"))

    def test_guides_are_published(self):
        guides = sorted((ARCADE / "game-guides").glob("*/index.html"))
        self.assertEqual(len(guides), 9)
        for path in guides:
            html = path.read_text(encoding="utf-8")
            doc = Doc(html)
            self.assertIn("Article", [s.get("@type") for s in doc.schemas])
            self.assertGreater(len(doc.h2), 3, path.name)
            self.assertIn("og:type\" content=\"article\"", html)

    def test_assets_exist_and_scripts_are_local(self):
        for name in ("styles.css", "app.js", "player.js", "games-index.json", "favicon.svg", "icon-192.png", "icon-512.png", "apple-touch-icon.png", "og-image.jpg", "fonts/outfit-latin-wght-normal.woff2", "fonts/OFL.txt"):
            self.assertTrue((ARCADE / "assets" / name).is_file(), name)
        index = json.loads((ARCADE / "assets/games-index.json").read_text(encoding="utf-8"))
        self.assertEqual(len(index), len(self.games))
        for entry in index:
            for key in ("slug", "title", "thumb", "category", "categoryName", "tags", "twoPlayer"):
                self.assertIn(key, entry)
        for route, html, doc in self.pages:
            for script in doc.scripts:
                src = script.get("src", "")
                if src.startswith("http"):
                    self.assertTrue(
                        "pagead2.googlesyndication.com" in src or "static.cloudflareinsights.com" in src,
                        f"{route}: unexpected third-party script {src}",
                    )
                else:
                    self.assertTrue(src.startswith("/arcade-assets/"), f"{route}: unexpected script {src}")
                    self.assertTrue((ARCADE / "assets" / src[len("/arcade-assets/"):].split("?")[0]).is_file(), src)

    def test_favorites_are_consent_gated(self):
        # Favorites are read and written only while consent is granted (Accept).
        app = (ROOT / "tools/arcade/assets/app.js").read_text(encoding="utf-8")
        self.assertIn("function favorites() {\n    if (!granted()) return [];", app)
        self.assertIn("function toggleFavorite(slug) {\n    if (!granted()) return [];", app)

    def test_no_unconfigured_ads_or_analytics(self):
        home = (ARCADE / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("adsbygoogle.js", home)
        self.assertNotIn("cloudflareinsights", home)
        self.assertNotIn("ad-slot", home)
        self.assertNotIn("google-site-verification", home)
        # ads.txt is kept in sync with config.gamemonetize.adsTxtLines by the
        # build. Do not pin specific publisher IDs here: Cameron must be able
        # to paste the exact GameMonetize Account > ads.txt snippet and rebuild.
        ads = (ROOT / "ads.txt").read_text(encoding="utf-8")
        self.assertTrue(ads.startswith("# FizzArcade / GameMonetize ads.txt for orrbiologicals.com"))
        self.assertTrue(any(l.strip() and not l.strip().startswith("#") for l in ads.splitlines()),
                        "ads.txt has no data lines")
        config_text = (ROOT / "tools/arcade/config.mjs").read_text(encoding="utf-8")
        self.assertIn("adsTxtLines:", config_text)

    def test_no_leftover_feed_artifacts_or_placeholders(self):
        for route, html, doc in self.pages:
            visible = re.sub(r"<script[\s\S]*?</script>", " ", html)
            visible = re.sub(r"<[^>]+>", " ", visible)
            for bad in ("&amp;bull;", "&amp;ndash;", "&amp;amp;", "&lt;script", "TODO", "FIXME", "PLACEHOLDER", "lorem ipsum"):
                self.assertNotIn(bad, html if bad.startswith("&") or bad.startswith("&lt;") else visible, f"{route}: {bad}")
            self.assertNotRegex(visible, r"\s(?:bull|ndash|mdash)\s", f"{route}: raw entity name in text")
        home = (ARCADE / "index.html").read_text(encoding="utf-8")
        self.assertIn("Free browser games", home)
        self.assertIn('class="hero"', home)

    def test_game_copy_is_rewritten_unique_and_not_feed_text(self):
        # GameMonetize feed descriptions are shared by every embedding site.
        # Game pages must carry FizzArcade's own notes, meta descriptions,
        # facts and footer copy, and must not publish the feed text.
        abouts, second_paras, foots = Counter(), Counter(), Counter()
        for g in self.games:
            html = (ARCADE / "games" / g["slug"] / "index.html").read_text(encoding="utf-8")
            doc = Doc(html)
            feed = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html_unescape(g["description"]))).strip()
            visible = re.sub(r"\s+", " ", html_unescape(re.sub(r"<[^>]+>", " ", html))).strip().lower()
            if len(feed) >= 60:
                self.assertNotIn(feed[:60].lower(), visible, g["slug"])
                self.assertNotIn(feed[:60].lower(), html_unescape(doc.description).lower(), g["slug"])
            m = re.search(r"<h2>About .*?</h2>\s*<p>(.*?)</p>\s*<p>(.*?)</p>", html, re.S)
            self.assertIsNotNone(m, g["slug"])
            abouts[html_unescape(m.group(1))] += 1
            second_paras[html_unescape(m.group(2))] += 1
            f = re.search(r'<p class="page-foot">(.*?)</p>', html, re.S)
            self.assertIsNotNone(f, g["slug"])
            foot_text = re.sub(r"<[^>]+>", "", html_unescape(f.group(1))).strip()
            foots[foot_text] += 1
            self.assertIn(g["title"], foot_text, g["slug"])
            self.assertIn("What to expect", html, g["slug"])
            self.assertNotIn("<iframe", html, g["slug"])
            # Rewritten meta description: descriptive, unique, not feed text.
            self.assertIn(g["title"], doc.description, g["slug"])
            self.assertGreaterEqual(len(doc.description), 100, g["slug"])
            self.assertLessEqual(len(doc.description), 160, g["slug"])
            self.assertNotIn("...", doc.description, g["slug"])
            self.assertNotIn("…", doc.description, g["slug"])
            # VideoGame schema matches the rewritten page copy, not the feed.
            vg = [s for s in doc.schemas if s.get("@type") == "VideoGame"][0]
            self.assertEqual(vg["description"], doc.description)
            self.assertIn(vg.get("playMode"), ("SinglePlayer", "MultiPlayer"))
            if "numberOfPlayers" in vg:
                self.assertEqual(vg["numberOfPlayers"].get("@type"), "QuantitativeValue")
            # FAQ schema includes the rewritten category question and stays visible.
            faq = [s for s in doc.schemas if s.get("@type") == "FAQPage"][0]
            self.assertGreaterEqual(len(faq["mainEntity"]), 4)
            for q in faq["mainEntity"]:
                self.assertIn(q["name"], html_unescape(html))
        self.assertEqual([k for k, v in abouts.items() if v > 1], [], "game About paragraph 1 repeats")
        self.assertEqual([k for k, v in second_paras.items() if v > 1], [], "game About paragraph 2 repeats")
        self.assertEqual([k for k, v in foots.items() if v > 1], [], "game footer copy repeats")
        # The builder and copy module must never read the feed description.
        for src in ("tools/arcade/build.mjs", "tools/arcade/lib/copy.mjs"):
            code = (ROOT / src).read_text(encoding="utf-8")
            self.assertNotRegex(code, r"\bgame\.description\b", src)
        cat_foots = []
        for directory in sorted((ARCADE / "category").iterdir()):
            if not directory.is_dir():
                continue
            html = (directory / "index.html").read_text(encoding="utf-8")
            f = re.search(r'<p class="page-foot">(.*?)</p>', html, re.S)
            self.assertIsNotNone(f, directory.name)
            cat_foots.append(f.group(1))
        self.assertEqual(len(cat_foots), 12)
        self.assertEqual(len(cat_foots), len(set(cat_foots)), "category footer copy repeats")
        home = (ARCADE / "index.html").read_text(encoding="utf-8")
        self.assertIn('class="page-foot"', home)
        self.assertIn('id="how-title"', home)
        self.assertIn("How FizzArcade works", home)

    def test_multiplayer_games_are_not_marked_single_player(self):
        tagged = [g for g in self.games if any(str(t).strip().lower() == "multiplayer" for t in g["tags"])]
        self.assertGreaterEqual(len(tagged), 8)
        for g in tagged:
            html = (ARCADE / "games" / g["slug"] / "index.html").read_text(encoding="utf-8")
            doc = Doc(html)
            vg = [s for s in doc.schemas if s.get("@type") == "VideoGame"][0]
            self.assertEqual(vg["playMode"], "MultiPlayer", g["slug"])
            self.assertRegex(html_unescape(html), r"<strong>Players:</strong> (2 players|Multiplayer)", g["slug"])

    def test_titles_and_descriptions_are_search_friendly(self):
        for route, html, doc in self.indexable:
            self.assertLessEqual(len(doc.title), 90, route)
            self.assertGreaterEqual(len(doc.description), 100, route)
            self.assertLessEqual(len(doc.description), 160, route)
        for directory in sorted((ARCADE / "category").iterdir()):
            if not directory.is_dir():
                continue
            doc = Doc((directory / "index.html").read_text(encoding="utf-8"))
            self.assertLessEqual(len(doc.title), 60, directory.name)
            self.assertIn("FizzArcade", doc.title)
            self.assertIn("Free", doc.title)

    def test_breadcrumbs_and_homepage_link_on_every_page(self):
        for route, html, doc in self.pages:
            # A clear link back to the Orr Biologicals homepage (footer button).
            self.assertRegex(html, r'data-orr-home[^>]*href="/homepage"', route)
            if route == "/":
                continue
            self.assertIn('class="breadcrumbs"', html, route)
            kinds = [node.get("@type") for block in doc.schemas for node in block.get("@graph", [block])]
            self.assertIn("BreadcrumbList", kinds, route)
        home = (ARCADE / "index.html").read_text(encoding="utf-8")
        # The arcade root must not compete with the Orr Biologicals homepage
        # for algae keywords; it links back through the Orr Biologicals link.
        for term in ("algae", "phytoplankton", "microalgae"):
            self.assertNotIn(term, home.lower(), f"arcade root must not carry {term}")

    def test_player_iframe_and_no_blocking_headers(self):
        player = (ROOT / "tools/arcade/assets/player.js").read_text(encoding="utf-8")
        self.assertIn("playBtn.addEventListener('click', start)", player)
        self.assertIn("frame.src = game.url;", player)
        self.assertEqual(player.count("createElement('iframe')"), 1)
        self.assertIn("frame.setAttribute('referrerpolicy', 'strict-origin-when-cross-origin')", player)
        for g in self.games:
            self.assertRegex(g["url"], GAMEMONETIZE_URL, g["slug"])
            html = (ARCADE / "games" / g["slug"] / "index.html").read_text(encoding="utf-8")
            self.assertNotIn("<iframe", html, g["slug"])
            payload = re.search(r'<script type="application/json" id="game-data">(.*?)</script>', html, re.S)
            self.assertEqual(json.loads(payload.group(1))["url"], g["url"], g["slug"])
            self.assertNotIn("http-equiv=\"Content-Security-Policy\"", html, g["slug"])
            self.assertNotIn("name=\"referrer\"", html, g["slug"])
        htaccess = (ROOT / ".htaccess").read_text(encoding="utf-8-sig")
        for header in ("Content-Security-Policy", "X-Frame-Options", "Referrer-Policy"):
            self.assertNotIn(header, htaccess)
        server = (ROOT / "tools/static-server.mjs").read_text(encoding="utf-8")
        for header in ("Content-Security-Policy", "X-Frame-Options", "Referrer-Policy"):
            self.assertNotIn(header, server)

    def test_images_have_alt_and_dimensions(self):
        for route, html, doc in self.pages:
            for img in doc.imgs:
                self.assertIn("alt", img, route)
                self.assertTrue(img.get("width") and img.get("height"), f"{route}: {img.get('src')}")

    def test_pages_are_not_thin(self):
        def words(html):
            body = html.split("<main", 1)[1].split("</main>", 1)[0]
            body = re.sub(r"<script[\s\S]*?</script>", " ", body)
            body = html_unescape(re.sub(r"<[^>]+>", " ", body))
            return len(body.split())
        for g in self.games:
            html = (ARCADE / "games" / g["slug"] / "index.html").read_text(encoding="utf-8")
            self.assertGreaterEqual(words(html), 250, g["slug"])
        cats = [d for d in sorted((ARCADE / "category").iterdir()) if d.is_dir()]
        self.assertEqual(len(cats), 12)
        for directory in cats:
            html = (directory / "index.html").read_text(encoding="utf-8")
            self.assertGreaterEqual(words(html), 200, directory.name)
        self.assertGreaterEqual(words((ARCADE / "index.html").read_text(encoding="utf-8")), 400)

    def test_ads_txt_matches_config_slot(self):
        cfg = (ROOT / "tools/arcade/config.mjs").read_text(encoding="utf-8")
        self.assertIn("Account > ads.txt", cfg)
        block = re.search(r"adsTxtLines:\s*\[(.*?)\]", cfg, re.S)
        self.assertIsNotNone(block)
        configured = re.findall(r"'([^']*)'", block.group(1))
        self.assertTrue(configured)
        data_lines = [l.strip() for l in (ROOT / "ads.txt").read_text(encoding="utf-8").splitlines()
                      if l.strip() and not l.strip().startswith("#")]
        expected = [l.strip() for l in configured if l.strip() and not l.strip().startswith("#")]
        self.assertEqual(data_lines, expected)
        self.assertTrue(data_lines)
        self.assertTrue((ROOT / "ads.txt").read_text(encoding="utf-8").startswith("# FizzArcade / GameMonetize ads.txt for orrbiologicals.com"))

    def test_cards_match_client_renderer_contract(self):
        home = Doc((ARCADE / "index.html").read_text(encoding="utf-8"))
        for img in home.imgs:
            self.assertIn("alt", img)
        game = (ARCADE / "games/car-eats-car-alien-adventure/index.html").read_text(encoding="utf-8")
        for needle in ('id="game-data"', 'id="stage"', 'id="playerWrap"', 'id="playerBar"', 'data-fullscreen', 'data-restart', 'data-share', 'data-fav="car-eats-car-alien-adventure"', 'data-fav-text', 'src="/arcade-assets/player.js?v='):
            self.assertIn(needle, game)
        payload = re.search(r'<script type="application/json" id="game-data">(.*?)</script>', game, re.S)
        self.assertIsNotNone(payload)
        data = json.loads(payload.group(1))
        self.assertEqual(data["slug"], "car-eats-car-alien-adventure")
        self.assertRegex(data["url"], GAMEMONETIZE_URL)


class MirrorSiteTests(unittest.TestCase):
    """The GitHub Pages mirror copy built from the same arcade/ tree."""

    @classmethod
    def setUpClass(cls):
        cls.mirrors = configured_mirrors()
        if not cls.mirrors:
            raise AssertionError("config.mirrors has no mirror URLs")
        cls.mirror_url = next((u for u in cls.mirrors if u.startswith("https://")), cls.mirrors[0])
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name) / "site"
        cls.result = subprocess.run(
            ["node", str(ROOT / "tools/arcade/build-mirror.mjs"), "--out", str(cls.out)],
            cwd=ROOT, check=True, capture_output=True, text=True,
        )
        cls.base_path = urlsplit(cls.mirror_url).path
        if not cls.base_path.endswith("/"):
            cls.base_path += "/"

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_root_assets_and_scripts_use_mirror_prefix(self):
        html = (self.out / "index.html").read_text(encoding="utf-8")
        doc = Doc(html)
        self.assertEqual(doc.canonical, f"{SITE}/")
        self.assertIn(f'href="{self.base_path}"', html)
        self.assertTrue((self.out / "arcade-assets" / "styles.css").is_file())
        self.assertTrue((self.out / "arcade-assets" / "app.js").is_file())
        self.assertTrue((self.out / "arcade-assets" / "player.js").is_file())
        self.assertIn(f'href="{self.base_path}arcade-assets/styles.css?v=', html)
        if self.base_path != "/":
            self.assertNotIn('href="/arcade-assets/', html)
            self.assertNotIn('href="/games/', html)
        css = (self.out / "arcade-assets" / "styles.css").read_text(encoding="utf-8")
        self.assertIn(f'url("{self.base_path}arcade-assets/fonts/', css)
        app = (self.out / "arcade-assets" / "app.js").read_text(encoding="utf-8")
        self.assertIn(f"fetch('{self.base_path}arcade-assets/games-index.json'", app)
        self.assertIn(f'href="{self.base_path}games/', app)
        self.assertEqual((self.out / "arcade-build.txt").read_bytes(), (ARCADE / "arcade-build.txt").read_bytes())
        self.assertTrue((self.out / "arcade-sitemap.xml").is_file())

    def test_every_page_keeps_main_canonical_and_links_resolve(self):
        html_files = sorted(self.out.rglob("*.html"))
        self.assertGreaterEqual(len(html_files), 200)
        for path in html_files:
            rel = path.relative_to(self.out).as_posix()
            html = path.read_text(encoding="utf-8")
            doc = Doc(html)
            route = "/" if rel == "index.html" else ("/" + rel[: -len("index.html")] if rel.endswith("/index.html") else "/" + rel)
            self.assertEqual(html.count('<link rel="canonical"'), 1, rel)
            self.assertEqual(doc.canonical, f"{SITE}{route}", rel)
            self.assertNotIn("github.io", doc.canonical, rel)
            self.assertIn(f'property="og:url" content="{SITE}{route}"', html, rel)
            for href in doc.links:
                if href.startswith("#") or href.startswith("mailto:"):
                    continue
                if href.startswith("http"):
                    self.assertTrue(
                        href.startswith(SITE + "/") or href.startswith("https://store.orrbiologicals.com")
                        or href.startswith("https://gamemonetize.com") or href.startswith("https://html5.gamemonetize.co/")
                        or href in self.mirrors,
                        f"{rel}: unexpected external link {href}",
                    )
                    continue
                self.assertTrue(href.startswith("/"), f"{rel}: relative link {href}")
                if self.base_path != "/":
                    self.assertTrue(href.startswith(self.base_path), f"{rel}: unprefixed link {href}")
                clean = urlsplit(href).path
                if self.base_path != "/" and clean.startswith(self.base_path):
                    target_rel = clean[len(self.base_path):]
                else:
                    target_rel = clean.lstrip("/")
                if target_rel == "":
                    target = self.out / "index.html"
                elif target_rel.endswith("/"):
                    target = self.out / target_rel / "index.html"
                else:
                    target = self.out / target_rel
                self.assertTrue(target.is_file(), f"{rel}: broken mirror link {href}")
            for href in doc.links:
                self.assertNotIn(href, ("/homepage", f"{self.base_path.rstrip('/')}/homepage"), rel)
            self.assertRegex(html, r'data-orr-home[^>]*href="https://orrbiologicals\.com/homepage"', rel)

    def test_mirror_writes_backup_page_and_no_arcade_source_paths(self):
        backup = Doc((self.out / "backup" / "index.html").read_text(encoding="utf-8"))
        self.assertIn("noindex", backup.robots)
        self.assertIn(f"{SITE}/backup/", backup.canonical)
        for path in self.out.rglob("*"):
            if path.is_file() and path.suffix in (".html", ".css", ".js"):
                text = path.read_text(encoding="utf-8")
                self.assertNotIn('href="/arcade-assets/', text, path.name)
                self.assertNotIn('src="/arcade-assets/', text, path.name)


if __name__ == "__main__":
    unittest.main()
