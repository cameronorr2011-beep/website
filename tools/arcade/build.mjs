// FizzArcade static site builder.
//
// Reads the screened GameMonetize snapshot (data/games.json), the category
// definitions (collections.mjs), the guide content (content/guides/*.md) and
// config.mjs, then writes the whole arcade into `arcade/`. The output is
// deterministic: same inputs -> byte-identical files. No timestamps from the
// clock are written, so CI can diff the generated tree.

import { createHash } from 'node:crypto';
import {
  cpSync, existsSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync,
} from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import { config } from './config.mjs';
import { collections, collectionBySlug } from './collections.mjs';
import {
  cleanInstructions, escapeHtml as e, instructionRows, jsonLd, titleCaseTag,
} from './lib/text.mjs';
import {
  categoryFooter, gameAbout, gameFacts, gameFaqExtra, gameFooter, gameMetaDescription, gameMetaTitle,
  homeEditorial, homeFooter, playerInfo,
} from './lib/copy.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '../..');
const OUT = path.join(ROOT, config.outputDir);
const ASSET_SRC = path.join(HERE, 'assets');
const GUIDES_DIR = path.join(HERE, 'content/guides');
const BASE = config.baseUrl;
const R = config.routes;
const BRAND = config.brand;
const SITE = BRAND;

const GUIDE_ORDER = [
  'best-2-player-games-one-device',
  'best-free-car-games-online',
  'best-free-io-games',
  'best-free-shooting-games-online',
  'play-browser-games-on-iphone-android',
  'best-free-puzzle-games-for-breaks',
  'best-free-racing-games-online',
  'best-free-action-games-online',
  'are-browser-games-safe',
];

// ---------- load data ----------

// The snapshot is stored in four reviewable parts (data/games-1.json ...).
const DATA_DIR = path.join(HERE, 'data');
function loadSnapshot() {
  const parts = readdirSync(DATA_DIR).filter((f) => /^games-\d+\.json$/.test(f)).sort();
  if (!parts.length) throw new Error('No game snapshot in tools/arcade/data. Run: npm run arcade:fetch');
  const chunks = parts.map((f) => JSON.parse(readFileSync(path.join(DATA_DIR, f), 'utf8')));
  return { ...chunks[0], games: chunks.flatMap((c) => c.games) };
}
const snapshot = loadSnapshot();
const BUILD_DATE = snapshot.date;
const games = snapshot.games.map((g) => ({
  ...g,
  primaryName: collectionBySlug[g.primary].name,
  twoPlayer: g.collections.includes('two-player'),
}));
const gameBySlug = new Map(games.map((g) => [g.slug, g]));
const byCollection = Object.fromEntries(collections.map((c) => [c.slug, games.filter((g) => g.collections.includes(c.slug))]));
const collectionCount = (slug) => byCollection[slug].length;

// ---------- guides ----------

function parseGuide(file) {
  const raw = readFileSync(path.join(GUIDES_DIR, file), 'utf8').replace(/\r\n/g, '\n');
  const match = raw.match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/);
  if (!match) throw new Error(`Guide ${file} has no front matter`);
  const meta = {};
  for (const line of match[1].split('\n')) {
    const at = line.indexOf(':');
    if (at === -1) continue;
    const key = line.slice(0, at).trim();
    let value = line.slice(at + 1).trim();
    if (value.startsWith('[') && value.endsWith(']')) {
      meta[key] = value.slice(1, -1).split(',').map((s) => s.trim().replace(/^["']|["']$/g, '')).filter(Boolean);
    } else {
      value = value.replace(/^["']|["']$/g, '');
      meta[key] = key === 'read' ? Number(value) : value;
    }
  }
  return { ...meta, slug: meta.slug || file.replace(/\.md$/, ''), body: match[2].trim(), file };
}

const guideFiles = readdirSync(GUIDES_DIR).filter((f) => f.endsWith('.md'));
const guides = GUIDE_ORDER.map((slug) => {
  const file = guideFiles.find((f) => f === `${slug}.md` || f.endsWith(`/${slug}.md`));
  const found = file || guideFiles.map(parseGuide).find((g) => g.slug === slug);
  if (!found) throw new Error(`Missing guide: ${slug}`);
  return typeof found === 'string' ? parseGuide(found) : found;
});
const guideBySlug = new Map(guides.map((g) => [g.slug, g]));

// ---------- asset versions ----------

function hashFile(file) {
  return createHash('sha256').update(readFileSync(file)).digest('hex').slice(0, 10);
}
const cssV = hashFile(path.join(ASSET_SRC, 'styles.css'));
const appV = hashFile(path.join(ASSET_SRC, 'app.js'));
const playerV = hashFile(path.join(ASSET_SRC, 'player.js'));
const cssHref = `${R.assets}styles.css?v=${cssV}`;
const appSrc = `${R.assets}app.js?v=${appV}`;
const playerSrc = `${R.assets}player.js?v=${playerV}`;

// ---------- icons ----------

const ICON = {
  arrow: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
  search: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>',
  heart: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20.8 5.6a5.2 5.2 0 0 0-7.4 0L12 7l-1.4-1.4a5.2 5.2 0 1 0-7.4 7.4l1.4 1.4L12 21.8l7.4-7.4 1.4-1.4a5.2 5.2 0 0 0 0-7.4z"/></svg>',
  play: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M7 4.5v15l13-7.5z"/></svg>',
  restart: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/></svg>',
  expand: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M8 3H3v5M16 3h5v5M8 21H3v-5M16 21h5v-5"/></svg>',
  share: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="m8.6 13.5 6.8 4M15.4 6.5l-6.8 4"/></svg>',
  external: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 4h6v6M20 4 10 14M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg>',
  bolt: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="currentColor"><path d="M13.5 2 4 14h6l-1.5 8L19 9.5h-6.5z"/></svg>',
  shield: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3 4.5 6v6c0 4.4 3.2 8.2 7.5 9 4.3-.8 7.5-4.6 7.5-9V6z"/><path d="m9 12 2.2 2.2L15.2 10"/></svg>',
  device: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="2.5" y="4" width="15" height="10.5" rx="1.6"/><path d="M7 19h6M10 14.5V19"/><rect x="16.5" y="9" width="5" height="10.5" rx="1.4"/></svg>',
};

const BRAND_MARK = '<svg class="brand__mark" viewBox="0 0 64 64" aria-hidden="true" focusable="false"><rect width="64" height="64" rx="16" fill="#0a1322"/><rect x="1.5" y="1.5" width="61" height="61" rx="14.5" fill="none" stroke="#c8ff3d" stroke-opacity=".38" stroke-width="2"/><path d="M37 8 17 36h11.5L25 56l21-30H33.5z" fill="#c8ff3d"/><circle cx="48" cy="14" r="4.6" fill="#4dd8ff"/><circle cx="52.5" cy="45" r="3" fill="#c8ff3d" opacity=".8"/><circle cx="12" cy="51" r="2.6" fill="#4dd8ff" opacity=".8"/></svg>';

// ---------- small helpers ----------

const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
function formatDate(iso) {
  const [y, m, d] = String(iso).split('-').map(Number);
  if (!y || !m || !d) return String(iso);
  return `${MONTHS[m - 1]} ${d}, ${y}`;
}
const DATE_LABEL = formatDate(BUILD_DATE);

function abs(urlPath) {
  return `${BASE}${urlPath}`;
}

function gameHref(g) { return `${R.game}${g.slug}/`; }
function categoryHref(slug) { return `${R.category}${slug}/`; }
function guideHref(slug) { return `${R.guides}${slug}/`; }

function adsEnabled() {
  return config.ads.enabled === true && /^ca-pub-\d+$/.test(config.ads.client || '');
}

function adSlot(name) {
  const slotId = config.ads.slots ? config.ads.slots[name] : '';
  if (!adsEnabled() || !slotId) return '';
  return `\n<aside class="ad-slot" aria-label="Advertisement"><span class="ad-slot__label">Advertisement</span><ins class="adsbygoogle" style="display:block" data-ad-client="${e(config.ads.client)}" data-ad-slot="${e(slotId)}" data-ad-format="auto" data-full-width-responsive="true"></ins><script>(adsbygoogle=window.adsbygoogle||[]).push({});</script></aside>\n`;
}

// ---------- cards ----------

function cardHtml(game, opts = {}) {
  const saved = false;
  const eager = opts.eager === true;
  const imgLoading = eager ? ' loading="eager" fetchpriority="high"' : ' loading="lazy"';
  const flag = game.twoPlayer && game.primary !== 'two-player' ? '<span class="thumb__flag">2P</span>' : '';
  const title = e(game.title);
  return `<article class="game-card">` +
    `<a class="game-card__link" href="${gameHref(game)}">` +
      `<div class="thumb">` +
        `<img src="${e(game.thumb)}" alt="${title} game cover" width="512" height="384"${imgLoading} decoding="async">` +
        `<span class="thumb__tag">${e(game.primaryName)}</span>${flag}` +
      `</div>` +
      `<h3 class="game-card__title">${title}</h3>` +
    `</a>` +
    `<button type="button" class="fav-btn" data-fav="${e(game.slug)}" data-fav-name="${title}" aria-pressed="${saved ? 'true' : 'false'}" aria-label="Save ${title} to favorites">${ICON.heart}</button>` +
  `</article>`;
}

function cardGrid(list, opts = {}) {
  const cls = opts.cls ? ` ${opts.cls}` : '';
  const attrs = opts.attrs ? ` ${opts.attrs}` : '';
  const eagerCount = opts.eagerCount || 0;
  const body = list.map((g, i) => cardHtml(g, { eager: i < eagerCount })).join('\n');
  return `<div class="card-grid${cls}"${attrs}>\n${body}\n</div>`;
}

function tileHtml(c) {
  return `<a class="tile" href="${categoryHref(c.slug)}" style="--accent:${c.accent}">` +
    `<span class="tile__mono" aria-hidden="true">${e(c.monogram)}</span>` +
    `<span class="tile__text"><strong>${e(c.name)}</strong><small>${collectionCount(c.slug)} games · ${e(c.blurb)}</small></span>` +
  `</a>`;
}

function guideCardHtml(g) {
  return `<a class="guide-card" href="${guideHref(g.slug)}">` +
    `<span class="guide-card__eyebrow">Guide · ${g.read} min read</span>` +
    `<h3>${e(g.title)}</h3>` +
    `<p>${e(g.description)}</p>` +
    `<span class="guide-card__more">Read guide ${ICON.arrow}</span>` +
  `</a>`;
}

function miniCardHtml(g, index, withRank) {
  const rank = withRank ? `<span class="mini-card__num" aria-hidden="true">${index + 1}</span>` : '';
  return `<li><a class="mini-card" href="${gameHref(g)}">${rank}` +
    `<img src="${e(g.thumb)}" alt="" width="92" height="68" loading="lazy" decoding="async">` +
    `<span class="mini-card__text"><strong>${e(g.title)}</strong><small>${e(g.primaryName)}</small></span>` +
  `</a></li>`;
}

// ---------- breadcrumbs, head, shell ----------

function breadcrumbsHtml(items) {
  const parts = [];
  items.forEach((item, i) => {
    if (i === items.length - 1) {
      parts.push(`<span aria-current="page">${e(item.name)}</span>`);
    } else {
      parts.push(`<a href="${item.url}">${e(item.name)}</a>`);
      parts.push('<span class="breadcrumbs__sep" aria-hidden="true">/</span>');
    }
  });
  return `<nav class="breadcrumbs" aria-label="Breadcrumb">${parts.join('')}</nav>`;
}

function breadcrumbsLd(items) {
  return {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: items.map((item, i) => ({
      '@type': 'ListItem',
      position: i + 1,
      name: item.name,
      ...(item.url ? { item: abs(item.url) } : {}),
    })),
  };
}

const ORG_LD = {
  '@context': 'https://schema.org',
  '@type': 'Organization',
  '@id': `${BASE}/#fizzarcade`,
  name: SITE,
  url: `${BASE}/`,
  logo: { '@type': 'ImageObject', url: abs(`${R.assets}icon-512.png`), width: 512, height: 512 },
  email: config.contactEmail,
  founder: { '@type': 'Person', name: config.ownerName },
};

const WEBSITE_LD = {
  '@context': 'https://schema.org',
  '@type': 'WebSite',
  '@id': `${BASE}/#website`,
  name: SITE,
  url: `${BASE}/`,
  description: config.description,
  inLanguage: 'en',
  publisher: { '@id': `${BASE}/#fizzarcade` },
  potentialAction: {
    '@type': 'SearchAction',
    target: { '@type': 'EntryPoint', urlTemplate: `${BASE}/search/?q={search_term_string}` },
    'query-input': 'required name=search_term_string',
  },
};

function webPageLd(name, description, urlPath) {
  return {
    '@context': 'https://schema.org',
    '@type': 'WebPage',
    name,
    description,
    url: abs(urlPath),
    isPartOf: { '@id': `${BASE}/#website` },
    inLanguage: 'en',
  };
}

function listLd(name, description, urlPath, items, type = 'CollectionPage', itemType = 'ItemList') {
  return {
    '@context': 'https://schema.org',
    '@type': type,
    name,
    description,
    url: abs(urlPath),
    isPartOf: { '@id': `${BASE}/#website` },
    mainEntity: {
      '@type': itemType,
      numberOfItems: items.length,
      itemListElement: items.map((it, i) => ({
        '@type': 'ListItem',
        position: i + 1,
        url: abs(it.url),
        name: it.name,
      })),
    },
  };
}

function headHtml(opts) {
  const {
    title, description, canonicalPath, robots, ogType = 'website', ogImage, ogImageAlt,
    ogImageWidth = 1200, ogImageHeight = 630, article = null, schemas = [],
  } = opts;
  const canonical = abs(canonicalPath);
  const image = ogImage || abs(`${R.assets}og-image.jpg`);
  const imageAlt = ogImageAlt || `${SITE} - free browser games`;
  const lines = [
    '<meta charset="utf-8">',
    '<meta name="viewport" content="width=device-width, initial-scale=1">',
    `<title>${e(title)}</title>`,
    `<meta name="description" content="${e(description)}">`,
    `<meta name="robots" content="${e(robots || 'index,follow,max-image-preview:large')}">`,
    `<link rel="canonical" href="${e(canonical)}">`,
    '<meta name="theme-color" content="#070b12">',
    '<meta name="color-scheme" content="dark">',
    `<meta property="og:site_name" content="${SITE}">`,
    `<meta property="og:type" content="${ogType}">`,
    `<meta property="og:title" content="${e(title)}">`,
    `<meta property="og:description" content="${e(description)}">`,
    `<meta property="og:url" content="${e(canonical)}">`,
    `<meta property="og:image" content="${e(image)}">`,
    '<meta property="og:image:type" content="image/jpeg">',
    `<meta property="og:image:width" content="${ogImageWidth}">`,
    `<meta property="og:image:height" content="${ogImageHeight}">`,
    `<meta property="og:image:alt" content="${e(imageAlt)}">`,
    `<meta property="og:locale" content="${config.locale}">`,
    '<meta name="twitter:card" content="summary_large_image">',
    `<meta name="twitter:title" content="${e(title)}">`,
    `<meta name="twitter:description" content="${e(description)}">`,
    `<meta name="twitter:image" content="${e(image)}">`,
  ];
  if (config.twitter) {
    lines.push(`<meta name="twitter:site" content="@${e(config.twitter)}">`);
  }
  if (article) {
    lines.push(`<meta property="article:published_time" content="${e(article.published)}">`);
    lines.push(`<meta property="article:modified_time" content="${e(article.modified)}">`);
    lines.push('<meta property="article:section" content="Game guides">');
  }
  lines.push(
    `<link rel="icon" href="${R.assets}favicon.svg" type="image/svg+xml">`,
    `<link rel="icon" href="${R.assets}icon-192.png" type="image/png" sizes="192x192">`,
    `<link rel="apple-touch-icon" href="${R.assets}apple-touch-icon.png">`,
    `<link rel="preload" href="${R.assets}fonts/outfit-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>`,
    `<link rel="stylesheet" href="${cssHref}">`,
  );
  if (config.searchConsoleVerification) {
    lines.push(`<meta name="google-site-verification" content="${e(config.searchConsoleVerification)}">`);
  }
  if (config.gamemonetize.publisherSiteId) {
    lines.push(`<meta name="gamemonetize-site-id" content="${e(config.gamemonetize.publisherSiteId)}">`);
  }
  if (config.gamemonetize.verificationMeta) {
    const v = String(config.gamemonetize.verificationMeta).trim();
    if (/^<meta\b/i.test(v)) lines.push(v);
  }
  if (adsEnabled()) {
    lines.push(`<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=${e(config.ads.client)}" crossorigin="anonymous"></script>`);
  }
  if (config.analytics.cloudflareToken) {
    lines.push(`<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='${JSON.stringify({ token: config.analytics.cloudflareToken })}'></script>`);
  }
  for (const schema of schemas.filter(Boolean)) {
    lines.push(`<script type="application/ld+json">\n${jsonLd(schema)}\n</script>`);
  }
  return lines.join('\n');
}

const HEADER_NAV = [
  { label: 'Categories', href: R.categories, match: (p) => p === R.categories },
  { label: '2 Player', href: categoryHref('two-player'), match: (p) => p === categoryHref('two-player') },
  { label: 'Racing', href: categoryHref('racing'), match: (p) => p === categoryHref('racing') },
  { label: 'Puzzle', href: categoryHref('puzzle'), match: (p) => p === categoryHref('puzzle') },
  { label: 'Guides', href: R.guides, match: (p) => p.startsWith(R.guides) },
];

function headerHtml(currentPath) {
  const nav = HEADER_NAV.map((it) => `<a href="${it.href}"${it.match(currentPath) ? ' aria-current="page"' : ''}>${e(it.label)}</a>`).join('');
  const cats = collections.map((c) => `<a href="${categoryHref(c.slug)}"${currentPath === categoryHref(c.slug) ? ' aria-current="page"' : ''}>${e(c.name)}</a>`).join('');
  return `<header class="site-header">
<div class="wrap header-in">
<a class="brand" href="/">${BRAND_MARK}<span class="brand__name">Fizz<span>Arcade</span></span></a>
<span class="brand__tag">Free browser games</span>
<nav class="header-nav" aria-label="Main">${nav}</nav>
<form class="search" action="${R.search}" method="get" role="search" aria-label="Site search">
<label class="visually-hidden" for="site-search">Search games</label>
<span class="search__icon" aria-hidden="true">${ICON.search}</span>
<input id="site-search" type="search" name="q" placeholder="Search games" autocomplete="off" enterkeyhint="search">
<button type="submit" aria-label="Search">${ICON.arrow}</button>
</form>
</div>
<nav class="catbar" aria-label="Game categories"><div class="wrap catbar__in"><a class="catbar__all" href="${R.categories}"${currentPath === R.categories ? ' aria-current="page"' : ''}>All categories</a>${cats}</div></nav>
</header>`;
}

function footerHtml() {
  const topCats = collections.slice(0, 6).map((c) => `<li><a href="${categoryHref(c.slug)}">${e(c.name)} games</a></li>`).join('');
  return `<footer class="site-footer">
<div class="wrap footer-grid">
<div class="footer-brand">
<a class="brand" href="/">${BRAND_MARK}<span class="brand__name">Fizz<span>Arcade</span></span></a>
<p>Free browser games from the GameMonetize catalog. No downloads, no sign-up. FizzArcade is visiting the root of orrbiologicals.com for a short time.</p>
<a class="btn orr-home-link" data-orr-home href="${R.legacyHome}">Orr Biologicals homepage ${ICON.arrow}</a>
</div>
<div class="footer-col">
<h2>Play</h2>
<ul>
<li><a href="/">Home</a></li>
<li><a href="${R.categories}">All categories</a></li>
<li><a href="${R.search}">Search games</a></li>
<li><a href="${R.favorites}">Favorites</a></li>
<li><a href="${R.recentlyPlayed}">Recently played</a></li>
</ul>
</div>
<div class="footer-col">
<h2>Categories</h2>
<ul>${topCats}<li><a href="${R.categories}">All 12 categories</a></li></ul>
</div>
<div class="footer-col">
<h2>More</h2>
<ul>
<li><a href="${R.guides}">Game guides</a></li>
<li><a href="${R.about}">About FizzArcade</a></li>
<li><a href="${R.privacy}">Privacy</a></li>
<li><a href="${R.terms}">Terms</a></li>
<li><a href="${R.legacyHome}">Orr Biologicals homepage</a></li>
<li><a href="mailto:${e(config.contactEmail)}">Contact</a></li>
</ul>
</div>
</div>
<div class="wrap footer-base">
<p>© 2026 FizzArcade. Games belong to their developers and are served by GameMonetize. The <a href="${R.legacyHome}">Orr Biologicals homepage</a> stays at /homepage while the arcade is live.</p>
<p>FizzArcade is not directed to children under 13. <a href="${R.privacy}">Privacy</a> · <a href="${R.terms}">Terms</a> · <a href="${R.backup}" title="Backup links if this site is blocked">Site blocked?</a></p>
</div>
</footer>`;
}

function consentHtml() {
  return `<div class="consent" id="fz-consent" hidden>
<div class="consent__inner" role="region" aria-label="Cookie choice">
<p>FizzArcade saves favorites and recently played games only on this device, and only if you choose Accept. Read more in the <a href="${R.privacy}">privacy notice</a>.</p>
<div class="consent__actions">
<button class="btn" type="button" data-consent-reject>Reject</button>
<button class="btn btn--primary" type="button" data-consent-accept>Accept</button>
</div>
</div>
</div>`;
}

function shell(opts) {
  const scripts = [`<script src="${appSrc}" defer></script>`];
  if (opts.playerScript) scripts.push(`<script src="${playerSrc}" defer></script>`);
  const pageFoot = opts.pageFoot ? `\n<div class="wrap"><p class="page-foot">${opts.pageFoot}</p></div>` : '';
  return `<!doctype html>
<html lang="en">
<head>
${headHtml(opts)}
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
${headerHtml(opts.canonicalPath)}
${opts.main}${pageFoot}
${footerHtml()}
${consentHtml()}
${opts.extraHtml || ''}
${scripts.join('\n')}
</body>
</html>
`;
}

// ---------- page writers ----------

const written = []; // { urlPath, file }

function writePage(urlPath, html) {
  // urlPath like "/games/slug/" -> arcade/games/slug/index.html; "/" -> arcade/index.html
  const rel = urlPath === '/' ? 'index.html' : `${urlPath.replace(/^\/|\/$/g, '')}/index.html`;
  const file = path.join(OUT, rel);
  mkdirSync(path.dirname(file), { recursive: true });
  writeFileSync(file, html);
  written.push({ urlPath, file });
}

// ---------- home ----------

function buildHome() {
  const fresh = games.slice(0, 12);
  const heroTop = games.slice(0, 3);
  const twoPlayerPicks = byCollection['two-player'].slice(0, 6);
  const ioPicks = byCollection.io.slice(0, 6);
  const homeGuides = ['best-2-player-games-one-device', 'play-browser-games-on-iphone-android', 'are-browser-games-safe'].map((s) => guideBySlug.get(s));
  const how = homeEditorial(games, collections, guides);

  const heroCards = heroTop.map((g, i) => `<a class="hero-card hero-card--${i + 1}" href="${gameHref(g)}"><img src="${e(g.thumb)}" alt="${e(g.title)} game cover" width="512" height="384" loading="eager" fetchpriority="high" decoding="async"><span class="hero-card__label"><span>${e(g.title)}</span><span>Play</span></span></a>`).join('\n');

  const main = `<main id="main">
<section class="hero">
<div class="wrap hero__in">
<div class="hero__copy">
<p class="kicker"><span class="kicker__dot" aria-hidden="true"></span>Free browser games · no download</p>
<h1>Free browser games, <em>poured fresh.</em></h1>
<p class="hero__lead">Play ${games.length} hand-screened action, racing, car, shooting, puzzle, 2 player and .io games right here in your browser. Real games from GameMonetize, one click to start, no sign-up.</p>
<form class="hero__search" action="${R.search}" method="get" role="search" aria-label="Search the arcade">
<label class="visually-hidden" for="hero-search">Search games</label>
<input id="hero-search" type="search" name="q" placeholder="Search ${games.length} games: car, puzzle, 2 player..." autocomplete="off" enterkeyhint="search">
<button class="btn btn--primary" type="submit">Search</button>
</form>
<div class="hero__chips chips">
<a class="chip chip--hot" href="${categoryHref('two-player')}">2 Player</a>
<a class="chip" href="${categoryHref('car')}">Car games</a>
<a class="chip" href="${categoryHref('puzzle')}">Puzzle</a>
<a class="chip" href="${categoryHref('io')}">.io games</a>
<a class="chip" href="${categoryHref('shooting')}">Shooting</a>
<a class="chip" href="${categoryHref('racing')}">Racing</a>
</div>
<div class="hero__recent" data-recent-strip><span class="hero__recent-label">Jump back in</span><span class="recent-none">Games you play will show up here.</span></div>
</div>
<div class="hero__art">
${heroCards}
</div>
</div>
</section>
<div class="wrap">
<section class="section" aria-labelledby="fresh-title">
<div class="section-head"><div><h2 id="fresh-title">Fresh picks</h2><p>Newest additions to the arcade, picked from the GameMonetize feed.</p></div><a class="section-head__link" href="${R.search}">All games ${ICON.arrow}</a></div>
${cardGrid(fresh, { eagerCount: 4 })}
</section>
${adSlot('homeAfterTrending')}
<section class="section" aria-labelledby="cats-title">
<div class="section-head"><div><h2 id="cats-title">Browse by category</h2><p>Twelve shelves, from quick puzzle breaks to 2 player battles on one keyboard.</p></div><a class="section-head__link" href="${R.categories}">All categories ${ICON.arrow}</a></div>
<div class="tile-grid">
${collections.map(tileHtml).join('\n')}
</div>
</section>
<section class="section" aria-label="Staff-style picks">
<div class="panels">
<div class="panel">
<div class="section-head"><div><h2>2 player picks</h2><p>Share one keyboard, one phone or one couch.</p></div><a class="section-head__link" href="${categoryHref('two-player')}">All 2 player games ${ICON.arrow}</a></div>
${cardGrid(twoPlayerPicks, { cls: 'card-grid--compact' })}
</div>
<div class="panel">
<div class="section-head"><div><h2>.io picks</h2><p>Simple rules, short rounds, one more go.</p></div><a class="section-head__link" href="${categoryHref('io')}">All .io games ${ICON.arrow}</a></div>
${cardGrid(ioPicks, { cls: 'card-grid--compact' })}
</div>
</div>
</section>
<section class="section" aria-labelledby="guides-title">
<div class="section-head"><div><h2 id="guides-title">Game guides</h2><p>Controls, tips and honest answers about browser games.</p></div><a class="section-head__link" href="${R.guides}">All guides ${ICON.arrow}</a></div>
<div class="guide-grid">
${homeGuides.map(guideCardHtml).join('\n')}
</div>
</section>
<section class="section" aria-labelledby="how-title">
<div class="note-panel">
<h2 id="how-title">${e(how.heading)}</h2>
${how.paragraphs.map((p) => `<p>${p}</p>`).join('\n')}
<p><a class="btn orr-home-link" data-orr-home href="${R.legacyHome}">Orr Biologicals homepage ${ICON.arrow}</a></p>
</div>
</section>
<section class="section" aria-label="Why play here">
<div class="trust">
<div class="trust__item"><span class="trust__num" aria-hidden="true">${ICON.bolt}</span><div><strong>No download needed</strong><span>Games start inside your browser tab. Press Play and the game loads in the page.</span></div></div>
<div class="trust__item"><span class="trust__num" aria-hidden="true">${ICON.shield}</span><div><strong>Picked and link-checked</strong><span>Every game is screened and its link is checked before it is listed. Real games only.</span></div></div>
<div class="trust__item"><span class="trust__num" aria-hidden="true">${ICON.device}</span><div><strong>Phone or desktop</strong><span>Play with touch, mouse or keyboard. Use fullscreen for a bigger view.</span></div></div>
</div>
</section>
</div>
</main>`;

  const html = shell({
    title: 'FizzArcade - Free Online Games to Play in Your Browser',
    description: config.description,
    canonicalPath: R.home,
    schemas: [ORG_LD, WEBSITE_LD],
    main,
    pageFoot: homeFooter(games, collections, guides, { date: DATE_LABEL, homeHref: R.legacyHome }),
  });
  writePage(R.home, html);
}

// ---------- categories index ----------

function buildCategoriesIndex() {
  const guidesHere = ['best-2-player-games-one-device', 'best-free-puzzle-games-for-breaks', 'play-browser-games-on-iphone-android'].map((s) => guideBySlug.get(s));
  const main = `<main id="main">
<section class="page-head">
<div class="wrap">
${breadcrumbsHtml([{ name: 'Home', url: R.home }, { name: 'Categories' }])}
<h1>Game Categories</h1>
<p>Every shelf on FizzArcade, from action and racing to puzzle and 2 player games. Pick a genre and start playing in one click.</p>
</div>
</section>
<div class="wrap">
<section class="section" aria-label="All categories">
<div class="tile-grid">
${collections.map(tileHtml).join('\n')}
</div>
</section>
<section class="section" aria-labelledby="all-games-title">
<div class="section-head"><div><h2 id="all-games-title">Looking for something specific?</h2><p>Search all ${games.length} games by name, genre or tag, or start with the newest picks.</p></div><a class="section-head__link" href="${R.search}">Search games ${ICON.arrow}</a></div>
<div class="chips">
${collections.map((c) => `<a class="chip" href="${categoryHref(c.slug)}">${e(c.name)}</a>`).join('\n')}
<a class="chip" href="${R.guides}">Game guides</a>
</div>
</section>
<section class="section" aria-labelledby="cat-guides-title">
<div class="section-head"><div><h2 id="cat-guides-title">Game guides</h2><p>How to pick games, learn the controls and play safe in a browser.</p></div><a class="section-head__link" href="${R.guides}">All guides ${ICON.arrow}</a></div>
<div class="guide-grid">
${guidesHere.map(guideCardHtml).join('\n')}
</div>
</section>
</div>
</main>`;
  const title = 'All Game Categories - Browse Free Games by Genre | FizzArcade';
  const description = `Browse all ${collections.length} FizzArcade categories: action, racing, car, shooting, puzzle, 2 player, .io, sports, arcade, adventure, fighting and casual.`;
  writePage(R.categories, shell({
    title,
    description,
    canonicalPath: R.categories,
    schemas: [
      listLd('Game Categories', description, R.categories, collections.map((c) => ({ name: `${c.name} games`, url: categoryHref(c.slug) }))),
      breadcrumbsLd([{ name: 'Home', url: R.home }, { name: 'Categories' }]),
    ],
    main,
  }));
}

// ---------- category pages ----------

function buildCategory(c) {
  const list = byCollection[c.slug];
  const urlPath = categoryHref(c.slug);
  const relatedCats = collections.filter((x) => x.slug !== c.slug);
  const catGuides = c.guides.map((s) => guideBySlug.get(s)).filter(Boolean);
  // Rotate the list slightly so the top row is not identical to the home grid.
  const ordered = list.slice(6).concat(list.slice(0, 6));

  const main = `<main id="main">
<section class="page-head">
<div class="wrap">
${breadcrumbsHtml([{ name: 'Home', url: R.home }, { name: 'Categories', url: R.categories }, { name: c.name }])}
<div class="cat-hero">
<span class="cat-hero__mono" style="--accent:${c.accent}" aria-hidden="true">${e(c.monogram)}</span>
<h1>${e(c.h1)}</h1>
</div>
<p>${e(c.blurb)}</p>
</div>
</section>
<div class="wrap">
<div class="section">
<div class="cat-intro">
<p>${e(c.intro[0])}</p>
<p>${e(c.intro[1])}</p>
</div>
${adSlot('categoryAfterIntro')}
<h2 class="subhead" id="games">All ${list.length} ${e(c.name)} games</h2>
${cardGrid(ordered, { eagerCount: 4 })}
<section class="section" aria-labelledby="tips-title">
<div class="note-panel">
<h2 id="tips-title">How to play ${e(c.name)} games</h2>
<ul>
${c.tips.map((t) => `<li>${e(t)}</li>`).join('\n')}
</ul>
</div>
</section>
<section class="section" aria-labelledby="related-cats-title">
<div class="section-head"><div><h2 id="related-cats-title">More categories</h2></div><a class="section-head__link" href="${R.categories}">All categories ${ICON.arrow}</a></div>
<div class="chips">
${relatedCats.map((x) => `<a class="chip" href="${categoryHref(x.slug)}">${e(x.name)} games</a>`).join('\n')}
</div>
</section>
${catGuides.length ? `<section class="section" aria-labelledby="cat-guide-title">
<div class="section-head"><div><h2 id="cat-guide-title">${e(c.name)} game guides</h2><p>Tips and controls to get more from this shelf.</p></div><a class="section-head__link" href="${R.guides}">All guides ${ICON.arrow}</a></div>
<div class="guide-grid">
${catGuides.map(guideCardHtml).join('\n')}
</div>
</section>` : ''}
</div>
</div>
</main>`;

  const schemas = [
    listLd(c.h1, c.meta, urlPath, list.map((g) => ({ name: g.title, url: gameHref(g) }))),
    breadcrumbsLd([{ name: 'Home', url: R.home }, { name: 'Categories', url: R.categories }, { name: c.name }]),
  ];
  writePage(urlPath, shell({
    title: c.title,
    description: c.meta,
    canonicalPath: urlPath,
    schemas,
    main,
    pageFoot: categoryFooter(c, list.length, { date: DATE_LABEL, homeHref: R.legacyHome, categoriesHref: R.categories }),
  }));
}

// ---------- game pages ----------

function relatedFor(game, limit = 12) {
  const out = [];
  const seen = new Set([game.slug]);
  const order = [game.primary, ...game.collections, 'arcade', 'casual'];
  for (const c of order) {
    for (const g of byCollection[c] || []) {
      if (out.length >= limit) break;
      if (seen.has(g.slug)) continue;
      seen.add(g.slug);
      out.push(g);
    }
  }
  for (const g of games) {
    if (out.length >= limit) break;
    if (seen.has(g.slug)) continue;
    seen.add(g.slug);
    out.push(g);
  }
  return out.slice(0, limit);
}

function playNextFor(game, limit = 6) {
  const out = [];
  const seen = new Set([game.slug]);
  const primary = [...(byCollection[game.primary] || [])].reverse();
  const others = game.collections.filter((s) => s !== game.primary);
  for (const g of primary) {
    if (out.length >= limit) break;
    if (seen.has(g.slug)) continue;
    seen.add(g.slug);
    out.push(g);
  }
  for (const c of [...others, 'arcade', 'casual', 'puzzle', 'action']) {
    for (const g of byCollection[c] || []) {
      if (out.length >= limit) break;
      if (seen.has(g.slug)) continue;
      seen.add(g.slug);
      out.push(g);
    }
    if (out.length >= limit) break;
  }
  return out.slice(0, limit);
}

function stageClassAndStyle(game) {
  const w = Number(game.width) || 0;
  const h = Number(game.height) || 0;
  if (!w || !h) return { cls: '', style: '' };
  const ratio = w / h;
  if (ratio <= 0.8) return { cls: ' stage--portrait', style: '' };
  if (ratio >= 0.9 && ratio <= 1.1) return { cls: ' stage--square', style: '' };
  if (ratio >= 1.2 && ratio <= 1.9) return { cls: '', style: ` style="aspect-ratio:${w}/${h}"` };
  return { cls: '', style: '' };
}

function buildGame(game) {
  const urlPath = gameHref(game);
  const c = collectionBySlug[game.primary];
  const related = relatedFor(game, 12);
  const playNext = playNextFor(game, 6);
  const controls = instructionRows(cleanInstructions(game.instructions));
  const tags = [...new Set(game.tags.map(titleCaseTag).filter(Boolean))]
    .filter((t) => t.toLowerCase() !== c.name.toLowerCase())
    .slice(0, 6);
  const stage = stageClassAndStyle(game);
  const guide = guideBySlug.get(c.guides[0]);
  const metaTitle = gameMetaTitle(game, c);
  const metaDescription = gameMetaDescription(game, c, collectionBySlug);
  const about = gameAbout(game, c, collectionBySlug);
  const facts = gameFacts(game, c, collectionBySlug, { date: DATE_LABEL });

  const faqs = [
    {
      q: `Is ${game.title} free to play?`,
      a: `Yes. ${game.title} is free to play in your browser at FizzArcade. Ads inside the game come from GameMonetize and support the developer.`,
    },
    {
      q: `Can I play ${game.title} on my phone?`,
      a: `${game.title} runs in modern mobile browsers. Check the controls above: if they list only keyboard keys, the game is easier on a computer.`,
    },
    {
      q: `Do I need to download ${game.title}?`,
      a: `No. Press Play above to load ${game.title} from GameMonetize inside this page. Nothing is installed and no account is needed.`,
    },
    gameFaqExtra(game, c, collectionBySlug),
  ];

  const controlsHtml = controls.length
    ? `<ul class="controls">\n${controls.map((row) => `<li>${e(row)}</li>`).join('\n')}\n</ul>`
    : `<p>The game's publisher does not list separate controls. Press Play and try the mouse, the arrow keys or the on-screen buttons.</p>`;

  const main = `<main id="main" class="wrap game-main">
${breadcrumbsHtml([{ name: 'Home', url: R.home }, { name: c.name, url: categoryHref(c.slug) }, { name: game.title }])}
<div class="play-layout">
<div class="player-shell">
<div class="player-wrap" id="playerWrap">
<div class="stage${stage.cls}" id="stage"${stage.style}>
<img class="stage__poster" src="${e(game.thumb)}" alt="${e(game.title)} game cover" width="512" height="384" fetchpriority="high" decoding="async">
<div class="stage__shade" id="stageShade">
<button class="stage__play" id="playBtn" type="button">${ICON.play} Play</button>
<span class="stage__hint">Press Play to load the game</span>
</div>
</div>
</div>
<p class="stage__error" id="stageError" hidden></p>
<div class="player-bar" id="playerBar">
<button class="btn" type="button" data-fullscreen aria-pressed="false">${ICON.expand}<span data-fs-text>Fullscreen</span></button>
<button class="btn" type="button" data-restart>${ICON.restart}Restart</button>
<button class="btn btn--fav" type="button" data-fav="${e(game.slug)}" data-fav-label="1" aria-pressed="false">${ICON.heart}<span data-fav-text>Favorite</span><span class="visually-hidden">: ${e(game.title)}</span></button>
<button class="btn" type="button" data-share>${ICON.share}Share</button>
<span class="player-bar__spacer"></span>
<a class="btn" href="${e(game.url)}" target="_blank" rel="noopener nofollow">${ICON.external}New tab</a>
</div>
${adSlot('gameAfterPlayer')}
<header class="game-head">
<h1>${e(game.title)}</h1>
<div class="game-meta">
<a class="game-meta__cat" href="${categoryHref(c.slug)}">${e(c.name)}</a>
${game.twoPlayer ? '<span class="game-meta__flag">2 player</span>' : ''}
${tags.map((t) => `<span class="chip">${e(t)}</span>`).join('\n')}
</div>
</header>
<div class="prose">
<h2>About ${e(game.title)}</h2>
<p>${e(about[0])}</p>
<p>${e(about[1])}</p>
<h2>What to expect</h2>
<ul class="facts">
${facts.map((row) => `<li>${row}</li>`).join('\n')}
</ul>
<h2>How to play ${e(game.title)}</h2>
${controlsHtml}
<p class="play-note">Press <strong>Play</strong> to load the game from GameMonetize. If it takes too long, press <strong>Restart</strong> or open it in a new tab. Playing on a phone? Read <a href="${guideHref('play-browser-games-on-iphone-android')}">how to play browser games on iPhone and Android</a>.</p>
<h2>Tips for ${e(c.name)} games</h2>
<ul>
${c.tips.map((t) => `<li>${e(t)}</li>`).join('\n')}
</ul>
<h2>Frequently asked questions</h2>
<div class="faq">
${faqs.map((f) => `<details><summary>${e(f.q)}</summary><p>${e(f.a)}</p></details>`).join('\n')}
</div>
</div>
<section class="related-grid" aria-labelledby="related-title">
<h2 class="subhead" id="related-title">More ${e(c.name)} games</h2>
${cardGrid(related)}
<div class="chips" style="margin-top:16px">
<a class="chip chip--hot" href="${categoryHref(c.slug)}">All ${e(c.name)} games</a>
${game.collections.filter((s) => s !== game.primary).map((s) => `<a class="chip" href="${categoryHref(s)}">${e(collectionBySlug[s].name)} games</a>`).join('\n')}
<a class="chip" href="${R.categories}">All categories</a>
</div>
</section>
</div>
<aside class="side">
<section class="upnext" aria-labelledby="upnext-title">
<h2 id="upnext-title">Play next</h2>
<ol class="upnext__list">
${playNext.map((g, i) => miniCardHtml(g, i, true)).join('\n')}
</ol>
</section>
<section class="upnext" aria-labelledby="side-guide-title">
<h2 id="side-guide-title">Game guide</h2>
<a class="guide-card" href="${guideHref(guide.slug)}">
<span class="guide-card__eyebrow">Guide · ${guide.read} min read</span>
<h3>${e(guide.title)}</h3>
<span class="guide-card__more">Read guide ${ICON.arrow}</span>
</a>
</section>
</aside>
</div>
</main>`;

  const players = playerInfo(game);
  const videoGameLd = {
    '@context': 'https://schema.org',
    '@type': 'VideoGame',
    name: game.title,
    url: abs(urlPath),
    description: metaDescription,
    image: game.thumb,
    genre: [...new Set([game.primaryName, ...game.collections.map((s) => collectionBySlug[s].name)])],
    gamePlatform: ['Web browser'],
    applicationCategory: 'GameApplication',
    operatingSystem: 'Any (web browser)',
    playMode: players.playMode,
    ...(players.maxPlayers ? { numberOfPlayers: { '@type': 'QuantitativeValue', minValue: 1, maxValue: players.maxPlayers } } : {}),
    inLanguage: 'en',
    offers: { '@type': 'Offer', price: '0', priceCurrency: 'USD', availability: 'https://schema.org/InStock' },
    publisher: { '@id': `${BASE}/#fizzarcade` },
  };
  const faqLd = {
    '@context': 'https://schema.org',
    '@type': 'FAQPage',
    mainEntity: faqs.map((f) => ({
      '@type': 'Question',
      name: f.q,
      acceptedAnswer: { '@type': 'Answer', text: f.a },
    })),
  };
  const crumbs = [{ name: 'Home', url: R.home }, { name: c.name, url: categoryHref(c.slug) }, { name: game.title }];

  const gameData = jsonLd({ slug: game.slug, title: game.title, url: game.url });

  writePage(urlPath, shell({
    title: metaTitle,
    description: metaDescription,
    canonicalPath: urlPath,
    ogImage: game.thumb,
    ogImageAlt: `${game.title} game cover`,
    ogImageWidth: 512,
    ogImageHeight: 384,
    schemas: [videoGameLd, faqLd, breadcrumbsLd(crumbs)],
    main,
    playerScript: true,
    extraHtml: `<script type="application/json" id="game-data">${gameData}</script>`,
    pageFoot: gameFooter(game, c, { date: DATE_LABEL, homeHref: R.legacyHome, categoryCount: byCollection[c.slug].length }),
  }));
}

// ---------- guides ----------

function renderMarkdown(md) {
  const inline = (text) => {
    let s = e(text);
    s = s.replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (m, label, href) => {
      const external = /^https?:\/\//.test(href);
      return `<a href="${e(href)}"${external ? ' rel="noopener"' : ''}>${label}</a>`;
    });
    s = s.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
    return s;
  };
  const out = [];
  let para = [];
  let listType = null;
  const flushPara = () => {
    if (para.length) {
      out.push(`<p>${inline(para.join(' '))}</p>`);
      para = [];
    }
  };
  const closeList = () => {
    if (listType) {
      out.push(`</${listType}>`);
      listType = null;
    }
  };
  for (const rawLine of md.split('\n')) {
    const line = rawLine.trimEnd();
    if (!line.trim()) {
      flushPara();
      closeList();
      continue;
    }
    const h2 = line.match(/^##\s+(.*)$/);
    const h3 = line.match(/^###\s+(.*)$/);
    if (h2) {
      flushPara();
      closeList();
      out.push(`<h2>${inline(h2[1])}</h2>`);
      continue;
    }
    if (h3) {
      flushPara();
      closeList();
      out.push(`<h3>${inline(h3[1])}</h3>`);
      continue;
    }
    const ul = line.match(/^[-*]\s+(.*)$/);
    const ol = line.match(/^\d+\.\s+(.*)$/);
    if (ul || ol) {
      flushPara();
      const type = ul ? 'ul' : 'ol';
      if (listType !== type) {
        closeList();
        listType = type;
        out.push(`<${type}>`);
      }
      out.push(`<li>${inline((ul || ol)[1])}</li>`);
      continue;
    }
    closeList();
    para.push(line.trim());
  }
  flushPara();
  closeList();
  return out.join('\n');
}

function picksForGuide(guide) {
  const pools = guide.categories.map((s) => byCollection[s] || []).filter((p) => p.length);
  const idx = pools.map(() => 0);
  const out = [];
  const seen = new Set();
  let guard = 0;
  while (out.length < 8 && guard < 200) {
    guard += 1;
    for (let i = 0; i < pools.length && out.length < 8; i += 1) {
      while (idx[i] < pools[i].length && seen.has(pools[i][idx[i]].slug)) idx[i] += 1;
      if (idx[i] < pools[i].length) {
        const g = pools[i][idx[i]];
        idx[i] += 1;
        seen.add(g.slug);
        out.push(g);
      }
    }
  }
  return out;
}

function buildGuidesIndex() {
  const urlPath = R.guides;
  const main = `<main id="main">
<section class="page-head">
<div class="wrap">
${breadcrumbsHtml([{ name: 'Home', url: R.home }, { name: 'Game guides' }])}
<h1>Game Guides</h1>
<p>Plain guides to free browser games: how to pick good ones, learn the controls, play on a phone and stay safe online.</p>
</div>
</section>
<div class="wrap">
<section class="section" aria-labelledby="all-guides-title">
<h2 class="visually-hidden" id="all-guides-title">All game guides</h2>
<div class="guide-grid">
${guides.map(guideCardHtml).join('\n')}
</div>
</section>
<section class="section">
<div class="note-panel">
<h2>Start with a category</h2>
<div class="chips">
${collections.map((c) => `<a class="chip" href="${categoryHref(c.slug)}">${e(c.name)} games</a>`).join('\n')}
</div>
</div>
</section>
</div>
</main>`;
  const title = 'Browser Game Guides - Controls, Tips and Safety | FizzArcade';
  const description = 'FizzArcade game guides: the best 2 player, car, .io, racing, shooting, puzzle and action games to try, plus phone tips and safety.';
  writePage(urlPath, shell({
    title,
    description,
    canonicalPath: urlPath,
    schemas: [
      listLd('Game Guides', description, urlPath, guides.map((g) => ({ name: g.title, url: guideHref(g.slug) }))),
      breadcrumbsLd([{ name: 'Home', url: R.home }, { name: 'Game guides' }]),
    ],
    main,
  }));
}

function buildGuide(guide) {
  const urlPath = guideHref(guide.slug);
  const picks = picksForGuide(guide);
  const firstCat = collectionBySlug[guide.categories[0]];
  const more = guides.filter((g) => g.slug !== guide.slug && (g.categories.some((c) => guide.categories.includes(c)) || g.slug === 'are-browser-games-safe')).slice(0, 3);
  const moreFinal = more.length >= 2 ? more : guides.filter((g) => g.slug !== guide.slug).slice(0, 3);
  const updated = guide.updated || guide.date;

  const main = `<main id="main">
<div class="wrap">
<article class="article">
<header class="article-head">
${breadcrumbsHtml([{ name: 'Home', url: R.home }, { name: 'Game guides', url: R.guides }, { name: guide.title }])}
<h1>${e(guide.title)}</h1>
<div class="article-meta"><span>Updated ${formatDate(updated)}</span><span>${guide.read} min read</span><span>By FizzArcade</span></div>
</header>
<div class="prose article-body">
${renderMarkdown(guide.body)}
</div>
<section class="picks" aria-labelledby="picks-title">
<div class="section-head"><div><h2 id="picks-title">Picks to try</h2><p>Real games from the shelves in this guide.</p></div><a class="section-head__link" href="${categoryHref(firstCat.slug)}">More ${e(firstCat.name)} games ${ICON.arrow}</a></div>
${cardGrid(picks)}
</section>
<nav class="next-guides" aria-label="More guides">
${moreFinal.map((g) => `<a href="${guideHref(g.slug)}">${e(g.title)}<span>${g.read} min</span></a>`).join('\n')}
<a href="${R.guides}">All game guides<span>Index</span></a>
</nav>
</article>
</div>
</main>`;

  const crumbs = [{ name: 'Home', url: R.home }, { name: 'Game guides', url: R.guides }, { name: guide.title }];
  const articleLd = {
    '@context': 'https://schema.org',
    '@type': 'Article',
    headline: guide.title,
    description: guide.description,
    image: abs(`${R.assets}og-image.jpg`),
    datePublished: guide.date,
    dateModified: updated,
    author: { '@type': 'Organization', name: SITE, url: abs(R.about) },
    publisher: {
      '@type': 'Organization',
      name: SITE,
      logo: { '@type': 'ImageObject', url: abs(`${R.assets}icon-512.png`), width: 512, height: 512 },
    },
    mainEntityOfPage: abs(urlPath),
    articleSection: 'Game guides',
    inLanguage: 'en',
  };
  writePage(urlPath, shell({
    title: `${guide.title} | FizzArcade`,
    description: guide.description,
    canonicalPath: urlPath,
    ogType: 'article',
    article: { published: guide.date, modified: updated },
    schemas: [articleLd, breadcrumbsLd(crumbs)],
    main,
  }));
}

// ---------- library pages ----------

function buildSearch() {
  const urlPath = R.search;
  const main = `<main id="main">
<section class="page-head">
<div class="wrap">
${breadcrumbsHtml([{ name: 'Home', url: R.home }, { name: 'Search' }])}
<h1>Search Games</h1>
<p>Type a game name, a genre or a tag. Filter by category to narrow the list.</p>
<div class="search-big">
<form class="hero__search" action="${R.search}" method="get" role="search" aria-label="Search all games" data-search-page>
<label class="visually-hidden" for="search-page-q">Search games</label>
<input id="search-page-q" type="search" name="q" placeholder="Search ${games.length} games" autocomplete="off" enterkeyhint="search">
<button class="btn btn--primary" type="submit">Search</button>
</form>
</div>
</div>
</section>
<div class="wrap search-page">
<div class="filter-row" role="group" aria-label="Filter by category">
<button class="filter-chip" type="button" data-filter-cat="all" aria-pressed="true">All</button>
${collections.map((c) => `<button class="filter-chip" type="button" data-filter-cat="${c.slug}" aria-pressed="false">${e(c.name)}</button>`).join('\n')}
</div>
<p class="results-meta" data-search-count>Browse all ${games.length} games, or type a name, genre or tag.</p>
<h2 class="visually-hidden">Search results</h2>
<div class="card-grid" data-search-results></div>
<div class="empty-state" data-search-empty hidden>
<h2>No games found</h2>
<p>Try a shorter word, check the spelling, or pick a category below.</p>
<div class="chips">
${collections.slice(0, 6).map((c) => `<a class="chip" href="${categoryHref(c.slug)}">${e(c.name)}</a>`).join('\n')}
</div>
</div>
<noscript><p class="results-meta">Search needs JavaScript. You can <a href="${R.categories}">browse all categories</a> instead.</p></noscript>
</div>
</main>`;
  const title = 'Search Games - Find a Browser Game | FizzArcade';
  const description = `Search ${games.length} free browser games on FizzArcade by name, genre or tag. Filter by category and press Play.`;
  writePage(urlPath, shell({
    title,
    description,
    canonicalPath: urlPath,
    robots: 'noindex,follow',
    schemas: [webPageLd(title, description, urlPath), breadcrumbsLd([{ name: 'Home', url: R.home }, { name: 'Search' }])],
    main,
  }));
}

function buildLibrary(kind) {
  const isFav = kind === 'favorites';
  const urlPath = isFav ? R.favorites : R.recentlyPlayed;
  const title = isFav ? 'Favorite Games - Saved on This Device | FizzArcade' : 'Recently Played Games | FizzArcade';
  const h1 = isFav ? 'Favorite Games' : 'Recently Played';
  const description = isFav
    ? 'Your saved FizzArcade games, stored only in this browser on this device. Tap the heart on any game to add it here.'
    : 'Jump back into the FizzArcade games you played most recently. The list is stored only in this browser on this device.';
  const attr = isFav ? 'data-favorites' : 'data-recent';
  const emptyTitle = isFav ? 'No favorites yet' : 'No recently played games yet';
  const emptyText = isFav
    ? 'Tap the heart on any game card and it will show up here. Favorites are kept on this device, in this browser.'
    : 'Press Play on any game and it will show up here, so you can jump back in with one tap. The list stays on this device.';

  const main = `<main id="main">
<section class="page-head">
<div class="wrap">
${breadcrumbsHtml([{ name: 'Home', url: R.home }, { name: h1 }])}
<h1>${e(h1)}</h1>
<p>${e(description)}</p>
</div>
</section>
<div class="wrap search-page">
<p class="results-meta">This list is saved on this device only, and only after you choose Accept in the cookie banner. <a href="#cookie-choice" data-consent-open>Change your cookie choice</a>.</p>
<p class="results-meta" ${attr}-count></p>
<div class="card-grid" ${attr}-grid></div>
<div class="empty-state" ${attr}-empty hidden>
<h2>${e(emptyTitle)}</h2>
<p>${e(emptyText)}</p>
<div class="chips">
<a class="chip chip--hot" href="${categoryHref('action')}">Action games</a>
<a class="chip" href="${categoryHref('puzzle')}">Puzzle games</a>
<a class="chip" href="${categoryHref('racing')}">Racing games</a>
<a class="chip" href="${R.search}">Search all games</a>
</div>
</div>
<noscript><p class="results-meta">This list needs JavaScript. You can <a href="${R.categories}">browse all categories</a> instead.</p></noscript>
</div>
</main>`;

  writePage(urlPath, shell({
    title,
    description,
    canonicalPath: urlPath,
    robots: 'noindex,follow',
    schemas: [webPageLd(title, description, urlPath), breadcrumbsLd([{ name: 'Home', url: R.home }, { name: h1 }])],
    main,
  }));
}

// ---------- static info pages ----------

function infoPage({ urlPath, title, h1, description, crumb, body }) {
  const main = `<main id="main">
<section class="page-head">
<div class="wrap">
${breadcrumbsHtml([{ name: 'Home', url: R.home }, { name: crumb }])}
<h1>${e(h1)}</h1>
<p>${e(description)}</p>
</div>
</section>
<div class="wrap">
<article class="article">
<div class="prose article-body">
${body}
</div>
</article>
</div>
</main>`;
  writePage(urlPath, shell({
    title,
    description,
    canonicalPath: urlPath,
    schemas: [webPageLd(title, description, urlPath), breadcrumbsLd([{ name: 'Home', url: R.home }, { name: crumb }])],
    main,
  }));
}

function buildAbout() {
  const body = `
<h2>What FizzArcade is</h2>
<p>FizzArcade is a free browser arcade. You can open a game page, press Play and start playing in seconds. No download, no account and no payment. For a short time the arcade lives at the root of <strong>orrbiologicals.com</strong>. The normal Orr Biologicals homepage is still online at <a href="${R.legacyHome}">/homepage</a>, and all its other pages are unchanged.</p>
<h2>Where the games come from</h2>
<p>Every game here comes from the public GameMonetize publisher catalog. GameMonetize is a game distribution network: developers upload HTML5 games, and sites like FizzArcade embed them through the official game link. The game runs on GameMonetize's own servers inside the page. FizzArcade does not host or change the game files.</p>
<p>Read more in <a href="${guideHref('are-browser-games-safe')}">Are browser games safe?</a></p>
<h2>How games are picked</h2>
<ul>
<li>Games are fetched from the public GameMonetize feed and screened before listing.</li>
<li>Adult, gambling, crypto, gore, horror, lookalike and toddler titles are left out.</li>
<li>A game needs a real description and real instructions to be listed.</li>
<li>Each game link and cover image is fetched and checked before a catalog update is saved.</li>
</ul>
<p>This catalog snapshot holds ${games.length} games in ${collections.length} categories and was checked on ${formatDate(BUILD_DATE)}. The screen is not a guarantee: a developer can change a game after we check it. Tell us if something looks wrong.</p>
<h2>How it is paid for</h2>
<p>Many games show ads inside the game frame. Those ads come from GameMonetize and pay the developers. FizzArcade does not block or hide them. FizzArcade pages do not open pop-ups, and no display ads load on this site in this version. If display ad slots are switched on later, they will sit in clearly labelled boxes outside the game.</p>
<h2>Privacy and accounts</h2>
<p>FizzArcade has no sign-up, no comments and no player database. Your favorites and recently played list stay in your browser on your device, and only after you choose Accept in the cookie banner. See the <a href="${R.privacy}">privacy notice</a>.</p>
<h2>For developers and rights holders</h2>
<p>If you own a game listed here and want it removed, email <a href="mailto:${e(config.contactEmail)}">${e(config.contactEmail)}</a> with the game name and page link. Removals are applied at the next catalog update.</p>
<h2>Contact</h2>
<p>Questions, bugs or game suggestions: <a href="mailto:${e(config.contactEmail)}">${e(config.contactEmail)}</a>.</p>`;
  infoPage({
    urlPath: R.about,
    title: 'About FizzArcade - How This Free Browser Arcade Works',
    h1: 'About FizzArcade',
    description: 'What FizzArcade is, where the games come from, how games are picked, how the arcade is paid for and how to contact the site.',
    crumb: 'About FizzArcade',
    body,
  });
}

function buildPrivacy() {
  const body = `
<p>Last updated: ${formatDate(BUILD_DATE)}</p>
<p>This notice explains what FizzArcade does with data when you visit this site. It is written to be read, not to hide things.</p>
<h2>The short version</h2>
<ul>
<li>No account, no sign-up and no email address is needed to play.</li>
<li>Favorites and recently played games stay in your browser on your device.</li>
<li>Those two lists are saved only if you choose <strong>Accept</strong> in the cookie banner.</li>
<li>Games load from GameMonetize only after you press Play.</li>
</ul>
<h2>What is stored on your device</h2>
<p>FizzArcade uses a small amount of local storage in your browser:</p>
<ul>
<li><strong>fizzarcade-consent-v1</strong> remembers your cookie choice for one year.</li>
<li><strong>fizzarcade-favorites-v1</strong> stores the games you save with the heart button, after you choose Accept.</li>
<li><strong>fizzarcade-recent-v1</strong> stores the games you played recently, after you choose Accept.</li>
</ul>
<p>If you choose <strong>Reject</strong>, the favorites and recently played lists are cleared and nothing new is saved. Games still play normally. You can clear these items at any time in your browser's site data settings, or choose <a href="#cookie-choice" data-consent-open>Reject</a> in the banner.</p>
<h2>What FizzArcade does not collect</h2>
<p>FizzArcade has no accounts, no contact forms, no comments and no advertising identifiers of its own. FizzArcade does not sell personal data. This version of the site ships no analytics script.</p>
<h2>Games and ads from GameMonetize</h2>
<p>When you press Play, the game loads from GameMonetize inside a frame on the page. GameMonetize and the game developers may use cookies or similar storage in that frame, for example to show ads, limit ad frequency, prevent fraud or save game progress. Their privacy policy applies to that frame, not this notice. Ads shown inside a game come from GameMonetize and its partners.</p>
<h2>Hosting and security</h2>
<p>This site is hosted on Hostinger with Cloudflare in front. Like most web hosts, they may keep standard server logs such as IP address, browser type and the page requested. Those logs are used to deliver the site and keep it secure.</p>
<h2>Cookies banner and your choice</h2>
<p>The banner appears the first time you visit a FizzArcade page. Accept saves favorites and recently played games on this device. Reject turns that saving off. A new banner appears after one year or if you clear site data.</p>
<h2>Children</h2>
<p>FizzArcade is a general-audience arcade and is not directed to children under 13. The site does not knowingly collect personal information from anyone, including children. If you believe a child's data has reached us, contact us and it will be removed.</p>
<h2>Changes to this notice</h2>
<p>If the site changes how it handles data, this page will be updated with a new date. Bigger changes, such as turning on display ads or analytics, will be described here first.</p>
<h2>Contact</h2>
<p>Privacy questions: <a href="mailto:${e(config.contactEmail)}">${e(config.contactEmail)}</a>. The <a href="${R.legacyHome}">Orr Biologicals homepage</a> has its own site for its own content and store.</p>`;
  infoPage({
    urlPath: R.privacy,
    title: 'Privacy Notice - FizzArcade',
    h1: 'Privacy Notice',
    description: 'How FizzArcade handles favorites, recently played games, consent choices and the games loaded from GameMonetize.',
    crumb: 'Privacy',
    body,
  });
}

function buildTerms() {
  const body = `
<p>Last updated: ${formatDate(BUILD_DATE)}</p>
<p>By using FizzArcade you agree to these plain terms. If you do not agree, please do not use the site.</p>
<h2>Free to use</h2>
<p>FizzArcade is free to use for personal, non-commercial play. The arcade is provided as it is, for as long as it is online. It is a temporary visitor at the root of orrbiologicals.com and may move or close at any time.</p>
<h2>Games belong to their developers</h2>
<p>Each game is owned by its developer and distributed through GameMonetize. FizzArcade does not host the games and does not claim any rights in them. Game names, images and logos belong to their owners. Game descriptions and instructions come from the publisher and are shown for reference.</p>
<h2>Ads</h2>
<p>Games may show ads from GameMonetize inside the game frame. FizzArcade pages do not show pop-ups, and in this version no display ads run on page content. Do not click ads to support the site; only click them if you are genuinely interested.</p>
<h2>No warranty</h2>
<p>Games and pages are provided "as is" and "as available". FizzArcade does not promise that a game will always load, save progress or be free of errors. Browser games depend on GameMonetize, the developer and your own device.</p>
<h2>Acceptable use</h2>
<ul>
<li>Do not attack, overload or scrape the site in a way that harms other visitors.</li>
<li>Do not try to bypass security controls or interfere with the site's hosting.</li>
<li>Do not copy the site's own text or design to pass it off as another service.</li>
</ul>
<h2>Links to other sites</h2>
<p>Game pages link to games served by GameMonetize, and footer links point to orrbiologicals.com and its store. FizzArcade is not responsible for content, ads or privacy practices on other sites.</p>
<h2>Removals and takedowns</h2>
<p>Rights holders can ask for a game to be removed by emailing <a href="mailto:${e(config.contactEmail)}">${e(config.contactEmail)}</a>. Include the game name and its page link.</p>
<h2>Changes</h2>
<p>These terms may be updated as the arcade changes. The date at the top shows the latest version. If a change is significant, it will be noted in the <a href="${R.about}">about page</a>.</p>
<h2>Contact</h2>
<p>Questions about these terms: <a href="mailto:${e(config.contactEmail)}">${e(config.contactEmail)}</a>.</p>`;
  infoPage({
    urlPath: R.terms,
    title: 'Terms of Use - FizzArcade',
    h1: 'Terms of Use',
    description: 'Plain terms for using FizzArcade: free personal play, game ownership, ads, no warranty, acceptable use and takedown requests.',
    crumb: 'Terms',
    body,
  });
}

// ---------- backup links page ----------

function buildBackup() {
  const urlPath = R.backup;
  const mirrors = (Array.isArray(config.mirrors) ? config.mirrors : []).filter((m) => m && m.url);
  if (!mirrors.length) throw new Error('config.mirrors needs at least one working mirror URL');
  for (const mirror of mirrors) {
    if (!/^https:\/\//.test(mirror.url) || mirror.url === `${BASE}/`) {
      throw new Error(`config.mirrors entry has an invalid URL: ${mirror.url}`);
    }
  }
  const mirrorItems = mirrors.map((m) =>
    `<li><strong>${e(m.name || m.id || 'Mirror')} mirror:</strong> <a href="${e(m.url)}">${e(m.url)}</a></li>`,
  ).join('\n');
  const main = `<main id="main">
<section class="page-head">
<div class="wrap">
${breadcrumbsHtml([{ name: 'Home', url: R.home }, { name: 'Backup links' }])}
<h1>FizzArcade Backup Links</h1>
<p>If your school, workplace or home network blocks orrbiologicals.com, open FizzArcade on one of these backup addresses.</p>
</div>
</section>
<div class="wrap">
<article class="article">
<div class="prose article-body">
<h2>Working addresses</h2>
<ul>
<li><strong>Main site:</strong> <a href="${BASE}/">${BASE}/</a> (use this first when it is not blocked)</li>
${mirrorItems}
</ul>
<p>${mirrors.length} backup ${mirrors.length === 1 ? 'address is' : 'addresses are'} listed. Each one serves the same FizzArcade build as the main site.</p>
<h2>What to know</h2>
<ul>
<li>Every mirror shows the same free browser games, categories, guides and game pages.</li>
<li>Each mirror page keeps its canonical link on <a href="${BASE}/">${BASE}/</a>, so search engines keep the main site as the main address.</li>
<li>Mirrors do not hide their address. The browser address bar shows the host you opened.</li>
<li>Games load from GameMonetize only after you press Play, on the main site and on every mirror.</li>
</ul>
<p>If a backup address stops working, email <a href="mailto:${e(config.contactEmail)}">${e(config.contactEmail)}</a>.</p>
<p>This is a backup page for blocked networks. It carries noindex so search engines do not list it.</p>
</div>
</article>
</div>
</main>`;
  const title = 'FizzArcade Backup Links - Play on a Mirror Site';
  const description = 'If orrbiologicals.com is blocked on your network, open FizzArcade on a working mirror address. Same free browser games, same pages.';
  writePage(urlPath, shell({
    title,
    description,
    canonicalPath: urlPath,
    robots: 'noindex,follow',
    schemas: [webPageLd(title, description, urlPath), breadcrumbsLd([{ name: 'Home', url: R.home }, { name: 'Backup links' }])],
    main,
  }));
}

// ---------- sitemap ----------

function buildSitemap() {
  const rows = [];
  const add = (urlPath, lastmod, priority, changefreq) => rows.push({ loc: abs(urlPath), lastmod, priority, changefreq });
  add(R.home, BUILD_DATE, '1.0', 'daily');
  add(R.categories, BUILD_DATE, '0.9', 'weekly');
  for (const c of collections) add(categoryHref(c.slug), BUILD_DATE, '0.8', 'weekly');
  add(R.guides, BUILD_DATE, '0.7', 'weekly');
  for (const g of guides) add(guideHref(g.slug), g.updated || g.date, '0.6', 'monthly');
  add(R.about, BUILD_DATE, '0.4', 'monthly');
  add(R.privacy, BUILD_DATE, '0.2', 'yearly');
  add(R.terms, BUILD_DATE, '0.2', 'yearly');
  for (const g of games) add(gameHref(g), BUILD_DATE, '0.7', 'weekly');

  const xml = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${rows.map((r) => `  <url><loc>${r.loc}</loc><lastmod>${r.lastmod}</lastmod><changefreq>${r.changefreq}</changefreq><priority>${r.priority}</priority></url>`).join('\n')}
</urlset>
`;
  writeFileSync(path.join(OUT, 'sitemap.xml'), xml);
  return rows;
}

// ---------- assets ----------

function buildAssets() {
  const assetsOut = path.join(OUT, 'assets');
  mkdirSync(path.join(assetsOut, 'fonts'), { recursive: true });
  for (const file of ['styles.css', 'app.js', 'player.js']) {
    cpSync(path.join(ASSET_SRC, file), path.join(assetsOut, file));
  }
  for (const file of ['favicon.svg', 'icon-192.png', 'icon-512.png', 'apple-touch-icon.png', 'og-image.jpg']) {
    cpSync(path.join(ASSET_SRC, file), path.join(assetsOut, file));
  }
  for (const file of readdirSync(path.join(ASSET_SRC, 'fonts'))) {
    cpSync(path.join(ASSET_SRC, 'fonts', file), path.join(assetsOut, 'fonts', file));
  }
  const index = games.map((g) => ({
    slug: g.slug,
    title: g.title,
    thumb: g.thumb,
    category: g.primary,
    categoryName: g.primaryName,
    tags: g.tags.slice(0, 10).map(titleCaseTag),
    twoPlayer: g.twoPlayer,
  }));
  writeFileSync(path.join(assetsOut, 'games-index.json'), JSON.stringify(index));
}

// ---------- ads.txt ----------

function writeAdsTxt() {
  const lines = (config.gamemonetize.adsTxtLines || []).map((l) => String(l).trim()).filter(Boolean);
  const file = path.join(ROOT, 'ads.txt');
  const marker = '# FizzArcade / GameMonetize ads.txt for orrbiologicals.com';
  const existing = existsSync(file) ? readFileSync(file, 'utf8') : null;
  const dataLines = (text) => text.split(/\r?\n/).map((l) => l.trim()).filter((l) => l && !l.startsWith('#'));
  if (!lines.length) {
    if (existing !== null && existing.startsWith(marker)) {
      rmSync(file);
      console.log('arcade: ads.txt removed (no adsTxtLines configured)');
    } else if (existing !== null) {
      console.log('arcade: root ads.txt left untouched (no adsTxtLines configured)');
    }
    return;
  }
  const want = dataLines(lines.join('\n'));
  // An existing root ads.txt may be hand-added (Cameron committed the
  // GameMonetize lines on 2026-12-30). Accept it only when the data lines match.
  if (existing !== null && !existing.startsWith(marker) && JSON.stringify(dataLines(existing)) !== JSON.stringify(want)) {
    throw new Error('Root ads.txt has different lines than config.gamemonetize.adsTxtLines. Merge the GameMonetize lines by hand.');
  }
  const content = `${marker}\n# Generated by tools/arcade/build.mjs. Edit config.gamemonetize.adsTxtLines, not this file.\n${lines.join('\n')}\n`;
  if (existing === content) {
    console.log(`arcade: ads.txt is up to date (${want.length} data lines)`);
    return;
  }
  writeFileSync(file, content);
  console.log(`arcade: wrote ads.txt with ${want.length} data line(s)`);
}

// ---------- build marker ----------

// A deterministic SHA-256 of the generated tree (everything except this file).
// /arcade-build.txt is served at the site root while the arcade is live, so
// mirrors and CI can prove they serve the exact same build as the main site.
function writeBuildInfo() {
  const files = [];
  const walk = (dir) => {
    const entries = readdirSync(dir, { withFileTypes: true }).sort((a, b) => (a.name < b.name ? -1 : a.name > b.name ? 1 : 0));
    for (const entry of entries) {
      const full = path.join(dir, entry.name);
      if (entry.isDirectory()) walk(full);
      else if (entry.name !== 'arcade-build.txt') files.push(full);
    }
  };
  walk(OUT);
  const hash = createHash('sha256');
  for (const file of files) {
    hash.update(path.relative(OUT, file).split(path.sep).join('/'));
    hash.update('\0');
    hash.update(readFileSync(file));
    hash.update('\0');
  }
  const build = hash.digest('hex');
  const content = [
    `fizzarcade-build=${build}`,
    `games=${games.length}`,
    `pages=${written.length}`,
    `snapshot=${BUILD_DATE}`,
    `css=${cssV}`,
    `app=${appV}`,
    `player=${playerV}`,
    '',
  ].join('\n');
  writeFileSync(path.join(OUT, 'arcade-build.txt'), content);
  return build;
}

// ---------- validation ----------

function validate(links) {
  const errors = [];
  const routes = new Set(written.map((w) => w.urlPath));
  // The old Orr Biologicals homepage mirror is generated at the repo root.
  routes.add(R.legacyHome);
  const allowedAssets = new Set(readdirSync(path.join(OUT, 'assets')).filter((f) => !f.startsWith('.')));
  const htmlFiles = written.map((w) => w.file);
  const hrefRe = /\bhref="([^"]+)"/g;
  const srcRe = /\bsrc="([^"]+)"/g;

  for (const file of htmlFiles) {
    const html = readFileSync(file, 'utf8');
    const rel = path.relative(OUT, file);
    let m;
    while ((m = hrefRe.exec(html))) {
      const href = m[1];
      if (!href.startsWith('/') || href.startsWith('//')) continue;
      const clean = href.split('#')[0].split('?')[0];
      if (clean.startsWith(R.assets)) {
        const asset = clean.slice(R.assets.length);
        if (!allowedAssets.has(asset.split('/')[0])) errors.push(`${rel}: missing asset ${clean}`);
        else if (asset.includes('/')) {
          const p = path.join(OUT, 'assets', asset);
          if (!existsSync(p)) errors.push(`${rel}: missing asset ${clean}`);
        }
        continue;
      }
      if (!routes.has(clean)) errors.push(`${rel}: broken internal link ${href}`);
      else links.add(clean);
    }
    while ((m = srcRe.exec(html))) {
      const src = m[1];
      if (src.startsWith('/')) {
        const clean = src.split('?')[0];
        if (clean.startsWith(R.assets)) {
          const asset = clean.slice(R.assets.length);
          const p = path.join(OUT, 'assets', asset);
          if (!existsSync(p)) errors.push(`${rel}: missing src ${src}`);
        } else {
          errors.push(`${rel}: unexpected local src ${src}`);
        }
      }
    }
  }

  // Unique titles, descriptions, canonicals on indexable pages.
  const seen = { title: new Map(), description: new Map(), canonical: new Map() };
  for (const file of htmlFiles) {
    const html = readFileSync(file, 'utf8');
    const rel = path.relative(OUT, file);
    const robots = (html.match(/<meta name="robots" content="([^"]*)"/) || [])[1] || '';
    if (robots.includes('noindex')) continue;
    const title = (html.match(/<title>([^<]*)<\/title>/) || [])[1] || '';
    const description = (html.match(/<meta name="description" content="([^"]*)"/) || [])[1] || '';
    const canonical = (html.match(/<link rel="canonical" href="([^"]*)"/) || [])[1] || '';
    for (const [kind, value] of [['title', title], ['description', description], ['canonical', canonical]]) {
      if (!value) { errors.push(`${rel}: missing ${kind}`); continue; }
      if (kind === 'description' && (value.length < 90 || value.length > 160)) errors.push(`${rel}: description length ${value.length}`);
      if (kind === 'title' && value.length > 90) errors.push(`${rel}: title length ${value.length}`);
      if (seen[kind].has(value)) errors.push(`${rel}: duplicate ${kind} with ${seen[kind].get(value)}: ${value}`);
      else seen[kind].set(value, rel);
    }
    const h1Count = (html.match(/<h1[\s>]/g) || []).length;
    if (h1Count !== 1) errors.push(`${rel}: ${h1Count} h1 headings`);
  }

  // Every route must be reachable from the home page or the sitemap is checked separately.
  if (errors.length) {
    console.error('arcade: validation failed');
    for (const err of errors.slice(0, 40)) console.error('  ' + err);
    throw new Error(`${errors.length} validation error(s)`);
  }
}

// ---------- main ----------

function main() {
  rmSync(OUT, { recursive: true, force: true });
  mkdirSync(OUT, { recursive: true });

  buildAssets();
  buildHome();
  buildCategoriesIndex();
  for (const c of collections) buildCategory(c);
  for (const g of games) buildGame(g);
  buildGuidesIndex();
  for (const g of guides) buildGuide(g);
  buildSearch();
  buildLibrary('favorites');
  buildLibrary('recently-played');
  buildAbout();
  buildPrivacy();
  buildTerms();
  buildBackup();
  buildSitemap();

  const links = new Set();
  validate(links);

  // Every internal route must be linked from somewhere (no orphans).
  const orphaned = written.filter((w) => w.urlPath !== R.home && !links.has(w.urlPath)).map((w) => w.urlPath);
  if (orphaned.length) {
    console.error('arcade: orphaned pages (not linked from any page):', orphaned.slice(0, 20));
    throw new Error(`${orphaned.length} orphaned page(s)`);
  }

  const sitemap = readFileSync(path.join(OUT, 'sitemap.xml'), 'utf8');
  const locCount = (sitemap.match(/<loc>/g) || []).length;
  const noindexRoutes = written.filter((w) => readFileSync(w.file, 'utf8').includes('content="noindex,follow"')).map((w) => w.urlPath);
  const buildId = writeBuildInfo();
  console.log(`arcade: ${written.length} pages, ${games.length} games, ${collections.length} categories, ${guides.length} guides, ${locCount} sitemap URLs, ${noindexRoutes.length} noindex`);
  console.log(`arcade: assets version css=${cssV} app=${appV} player=${playerV}`);
  console.log(`arcade: build ${buildId.slice(0, 12)}`);

  writeAdsTxt();
}

main();
