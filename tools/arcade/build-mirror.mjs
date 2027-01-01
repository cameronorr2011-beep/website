// Build the GitHub Pages mirror of FizzArcade from the same `arcade/` tree.
//
// Every page keeps its canonical link on https://orrbiologicals.com/ so search
// engines treat the main site as the canonical copy. Only local URLs change:
// the mirror lives under a path prefix on github.io, so root-absolute links,
// the font URL and the root-absolute JavaScript strings get that prefix.
// Links to the Orr Biologicals homepage stay on the main site.
//
// Usage: node tools/arcade/build-mirror.mjs [--out .mirror-site] [--mirror id]

import { cpSync, existsSync, mkdirSync, readFileSync, readdirSync, renameSync, rmSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import { config } from './config.mjs';
import { arg } from './lib/args.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '../..');
const SRC = path.join(ROOT, config.outputDir);
const MAIN = config.baseUrl.replace(/\/+$/, '');

const mirrorId = arg('--mirror', '');
const mirrors = Array.isArray(config.mirrors) ? config.mirrors : [];
const mirror = (mirrorId ? mirrors.find((m) => m.id === mirrorId) : mirrors.find((m) => m.host === 'github-pages')) || mirrors[0];
if (!mirror) throw new Error('config.mirrors has no mirror to build');
const basePath = new URL(mirror.url).pathname.replace(/\/+$/, '') + '/';
const OUT = path.resolve(ROOT, arg('--out', '.mirror-site'));
if (OUT === ROOT || OUT === SRC || ROOT.startsWith(`${OUT}${path.sep}`)) {
  throw new Error(`mirror output would overwrite the project: ${OUT}`);
}
if (!existsSync(path.join(SRC, 'index.html'))) throw new Error('arcade/index.html is missing; run npm run arcade:build');
if (!existsSync(path.join(SRC, 'arcade-build.txt'))) throw new Error('arcade/arcade-build.txt is missing; run npm run arcade:build');
if (!readFileSync(path.join(SRC, 'index.html'), 'utf8').includes(`<link rel="canonical" href="${MAIN}/">`)) {
  throw new Error(`arcade/index.html does not point its canonical at ${MAIN}/`);
}

rmSync(OUT, { recursive: true, force: true });
mkdirSync(OUT, { recursive: true });
cpSync(SRC, OUT, { recursive: true });
// On Hostinger, .htaccess serves /arcade-assets/* from arcade/assets/*. GitHub
// Pages has no rewrite rules, so the mirror keeps that public folder name.
renameSync(path.join(OUT, 'assets'), path.join(OUT, 'arcade-assets'));
// The root sitemap maps to /arcade-sitemap.xml on the main site.
cpSync(path.join(OUT, 'sitemap.xml'), path.join(OUT, 'arcade-sitemap.xml'));

const counts = { html: 0, css: 0, js: 0 };

function rewriteHtml(text, file) {
  // The old Orr Biologicals homepage only exists on the main site.
  let out = text.replace(/\bhref="(\/homepage(?:[#?][^"]*)?)"/g, (m, url) => `href="${MAIN}${url}"`);
  // Keep canonical, og:url and JSON-LD absolute URLs pointing at the main site.
  out = out.replace(/\b(href|src|action)="\/(?!\/)/g, (m, attr) => `${attr}="${basePath}`);
  const canons = [...out.matchAll(/<link rel="canonical" href="([^"]+)"/g)].map((m) => m[1]);
  if (canons.length !== 1 || !canons[0].startsWith(`${MAIN}/`)) {
    throw new Error(`${file}: canonical must stay on ${MAIN}/ (found ${canons.join(', ') || 'none'})`);
  }
  for (const m of out.matchAll(/\b(?:href|src|action)="(\/[^"]*)"/g)) {
    const value = m[1];
    if (value.startsWith('//')) continue;
    if (!value.startsWith(basePath)) throw new Error(`${file}: root URL was not prefixed: ${value}`);
  }
  return out;
}

function rewriteCss(text, file) {
  const out = text.replace(/url\((["']?)\/arcade-assets\//g, (m, q) => `url(${q}${basePath}arcade-assets/`);
  for (const m of out.matchAll(/url\((["']?)(\/[^)"']*)\1\)/g)) {
    if (!m[2].startsWith(basePath)) throw new Error(`${file}: root asset URL was not prefixed: ${m[2]}`);
  }
  return out;
}

function rewriteJs(text, file) {
  const out = text.replace(/(['"])\/(arcade-assets|games)\//g, (m, q, seg) => `${q}${basePath}${seg}/`);
  for (const m of out.matchAll(/(['"])\/(?:arcade-assets|games|category|game-guides|search|favorites|recently-played|arcade-about|arcade-privacy|arcade-terms|backup|homepage)\//g)) {
    if (!m[0].startsWith(`${m[1]}${basePath}`)) throw new Error(`${file}: root URL string was not prefixed: ${m[0]}`);
  }
  return out;
}

function walk(dir) {
  const entries = readdirSync(dir, { withFileTypes: true }).sort((a, b) => (a.name < b.name ? -1 : a.name > b.name ? 1 : 0));
  for (const entry of entries) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) { walk(full); continue; }
    const ext = path.extname(full).toLowerCase();
    const rel = path.relative(OUT, full).split(path.sep).join('/');
    if (ext === '.html') {
      writeFileSync(full, rewriteHtml(readFileSync(full, 'utf8'), rel));
      counts.html += 1;
    } else if (ext === '.css') {
      writeFileSync(full, rewriteCss(readFileSync(full, 'utf8'), rel));
      counts.css += 1;
    } else if (ext === '.js') {
      writeFileSync(full, rewriteJs(readFileSync(full, 'utf8'), rel));
      counts.js += 1;
    }
  }
}

walk(OUT);

console.log(`mirror: ${mirror.name || mirror.id || mirror.url} site ready in ${path.relative(ROOT, OUT)} (${counts.html} pages, ${counts.css} css, ${counts.js} js, base ${basePath}), canonical stays ${MAIN}/`);
console.log(`mirror: URL ${mirror.url}`);

