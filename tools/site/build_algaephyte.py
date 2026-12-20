"""Build /algaephyte/ — the Algaephyte A-01 hardware design-study page.

The page is authored as tools/site/algaephyte_body.html and wrapped here in
the shop shell (the home header with the cart, and the commerce footer) so the
header/footer have one owner and cannot drift. Re-run on every `npm run build`
through build_research.build().
"""
import html
import json
import re
from pathlib import Path

from seo_audit import ROOT, SITE, route

TITLE = 'Algaephyte A-01: Benchtop Culture Instrument | Orr Biologicals'
DESCRIPTION = (
    'Algaephyte A-01 is a 5 L benchtop culture instrument design study: glass vessel, '
    'six sensors, light columns and bounded control. Renders, specs and build status.'
)
CSS_VERSION = '20261220a'


def _header(shop_header: str) -> str:
    return shop_header.replace(
        '<a href="/algaephyte/">Algaephyte</a>',
        '<a href="/algaephyte/" aria-current="page">Algaephyte</a>',
    )


def build() -> None:
    url = SITE + route(ROOT / 'algaephyte/index.html')
    body = (ROOT / 'tools/site/algaephyte_body.html').read_text(encoding='utf-8').strip()
    home = (ROOT / 'index.html').read_text(encoding='utf-8')
    shop_header = re.search(r'<header class="site-head">.*?</header>', home, re.S).group(0)
    shop_footer = re.search(r'<footer class="site-foot">.*?</footer>', home, re.S).group(0)
    og_image = SITE + '/assets/algaephyte/og-algaephyte.jpg'
    e = lambda s: html.escape(s, quote=True)
    graph = [
        {
            '@type': 'WebPage',
            '@id': url + '#page',
            'url': url,
            'name': TITLE,
            'description': DESCRIPTION,
            'isPartOf': {'@id': SITE + '/#site'},
            'about': {'@type': 'Thing', 'name': 'Algaephyte A-01 benchtop culture instrument (engineering design study)'},
            'primaryImageOfPage': {'@type': 'ImageObject', 'url': og_image, 'width': 1200, 'height': 630},
        },
        {
            '@type': 'BreadcrumbList',
            'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'Orr Biologicals', 'item': SITE + '/'},
                {'@type': 'ListItem', 'position': 2, 'name': 'Microalgae cultivation', 'item': SITE + '/microalgae-cultivation/'},
                {'@type': 'ListItem', 'position': 3, 'name': 'Algaephyte A-01', 'item': url},
            ],
        },
    ]
    head = [
        '<!doctype html>',
        '<html lang="en">',
        '<head>',
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        '<script src="/js/consent.js?v=20261211d"></script>',
        f'<title>{e(TITLE)}</title>',
        f'<meta name="description" content="{e(DESCRIPTION)}">',
        f'<link rel="canonical" href="{url}">',
        '<link rel="icon" type="image/svg+xml" href="/assets/favicon.svg">',
        '<meta property="og:type" content="website">',
        f'<meta property="og:title" content="{e(TITLE)}">',
        f'<meta property="og:description" content="{e(DESCRIPTION)}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:image" content="{og_image}">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        '<meta property="og:image:alt" content="Blender concept render of the Algaephyte A-01 benchtop culture instrument with the title Algaephyte A-01.">',
        '<meta property="og:site_name" content="Orr Biologicals">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{e(TITLE)}">',
        f'<meta name="twitter:description" content="{e(DESCRIPTION)}">',
        f'<meta name="twitter:image" content="{og_image}">',
        '<script type="application/ld+json">'
        + json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False)
        + '</script>',
        '<link rel="preconnect" href="https://fonts.googleapis.com">',
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;500;600;700;800;900&amp;family=IBM+Plex+Mono:wght@400;500;600&amp;family=Questrial&amp;display=swap">',
        '<meta name="theme-color" content="#080C09">',
        '<link rel="stylesheet" href="/styles.css?v=20261211">',
        '<link rel="stylesheet" href="/assets/cart.css?v=20261207a">',
        f'<link rel="stylesheet" href="/css/algaephyte.css?v={CSS_VERSION}">',
        '</head>',
        '<body class="algaephyte-page">',
        '<a class="skip" href="#main">Skip to content</a>',
        _header(shop_header),
        body,
        shop_footer,
        '<script src="/assets/cart.js?v=20261207a" defer></script>',
        f'<script src="/js/algaephyte-app.js?v={CSS_VERSION}" defer></script>',
        '</body>',
        '</html>',
        '',
    ]
    out = ROOT / 'algaephyte/index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text('\n'.join(head), encoding='utf-8')


if __name__ == '__main__':
    build()
    print('Built Algaephyte A-01 page')
