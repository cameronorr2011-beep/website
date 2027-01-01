// Check that every mirror in config.mirrors is live, serves the same FizzArcade
// build as the main site, and keeps its canonical links on the main site.
//
// The main site's Cloudflare challenge can block HTML fetches from scripts, so
// the main side is checked with two static files Cloudflare serves to checks:
// /arcade-build.txt (build marker) and /arcade-assets/app.js (script hash).
// Mirrors are free hosts (GitHub Pages) and are checked as full pages too.
//
// Usage: node tools/arcade/check-mirrors.mjs [--wait 480] [--interval 10]
// Exit 0 when the main site and every mirror match the local build, 1 otherwise.

import { createHash } from 'node:crypto';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import { config } from './config.mjs';
import { arg } from './lib/args.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '../..');
const ARCADE = path.join(ROOT, config.outputDir);
const MAIN = config.baseUrl.replace(/\/+$/, '');

if (!existsSync(path.join(ROOT, '.arcade-live'))) {
  console.log('mirror check: SKIP .arcade-live is absent; the arcade is not live at the main site');
  process.exit(0);
}

const waitSeconds = Number(arg('--wait', process.env.MIRROR_CHECK_WAIT || '0'));
const intervalSeconds = Math.max(1, Number(arg('--interval', '10')));
const mirrors = (Array.isArray(config.mirrors) ? config.mirrors : []).filter((m) => m && m.url);
if (!mirrors.length) {
  console.error('mirror check: config.mirrors is empty');
  process.exit(1);
}

const buildFile = path.join(ARCADE, 'arcade-build.txt');
if (!existsSync(buildFile)) {
  console.error('mirror check: arcade/arcade-build.txt is missing; run npm run arcade:build first');
  process.exit(1);
}
const expectedBuild = readFileSync(buildFile, 'utf8').trim();
const homeHtml = readFileSync(path.join(ARCADE, 'index.html'), 'utf8');
const homeTitle = tagText(homeHtml, 'title');
const homeH1 = tagText(homeHtml, 'h1');
const assetNames = ['styles.css', 'app.js', 'player.js'];
const assetHashes = Object.fromEntries(assetNames.map((name) => [name, sha(readFileSync(path.join(ARCADE, 'assets', name)))]));
const gameSlugs = readdirSync(path.join(ARCADE, 'games'), { withFileTypes: true })
  .filter((entry) => entry.isDirectory()).map((entry) => entry.name).sort();
if (!gameSlugs.length) {
  console.error('mirror check: arcade/games has no game pages');
  process.exit(1);
}
const gameSlug = gameSlugs[0];
const gameTitle = tagText(readFileSync(path.join(ARCADE, 'games', gameSlug, 'index.html'), 'utf8'), 'title');

function sha(buffer) {
  return createHash('sha256').update(buffer).digest('hex');
}

function tagText(html, tag) {
  const m = tag === 'title' ? html.match(/<title>([^<]*)<\/title>/) : html.match(/<h1[^>]*>([\s\S]*?)<\/h1>/);
  if (!m) return '';
  return m[1].replace(/<[^>]+>/g, '').replace(/&amp;/g, '&').replace(/&#39;/g, "'").replace(/&quot;/g, '"').replace(/\s+/g, ' ').trim();
}

function canonical(html) {
  const m = html.match(/<link rel="canonical" href="([^"]+)"/);
  return m ? m[1] : '';
}

function firstLine(text) {
  return String(text || '').trim().split(/\r?\n/)[0] || '(empty)';
}

async function get(url) {
  const res = await fetch(url, {
    redirect: 'follow',
    headers: {
      'user-agent': 'Mozilla/5.0 (compatible; FizzArcadeMirrorCheck/1.0; +https://orrbiologicals.com/)',
      'cache-control': 'no-cache',
      'pragma': 'no-cache',
      accept: '*/*',
    },
    signal: AbortSignal.timeout(20000),
  });
  const buf = Buffer.from(await res.arrayBuffer());
  return { status: res.status, url: res.url, buf, text: buf.toString('utf8') };
}

async function checkOnce() {
  const errors = [];
  const notes = [];
  const stamp = `fzcheck=${Date.now()}`;

  // Main site: build marker and the hashed app bundle (both allowed by Cloudflare).
  let mainBuild = '';
  try {
    const r = await get(`${MAIN}/arcade-build.txt?${stamp}`);
    if (r.status !== 200) errors.push(`main ${MAIN}/arcade-build.txt -> HTTP ${r.status}`);
    else {
      mainBuild = r.text.trim();
      if (mainBuild !== expectedBuild) {
        errors.push(`main live build is behind the repo (${firstLine(mainBuild)} != ${firstLine(expectedBuild)})`);
      }
    }
  } catch (error) {
    errors.push(`main build marker fetch failed: ${error.message}`);
  }
  try {
    const r = await get(`${MAIN}/arcade-assets/app.js?${stamp}`);
    if (r.status !== 200) errors.push(`main app.js -> HTTP ${r.status}`);
    else if (sha(r.buf) !== assetHashes['app.js']) errors.push('main live app.js differs from the local build');
  } catch (error) {
    errors.push(`main app.js fetch failed: ${error.message}`);
  }

  for (const mirror of mirrors) {
    const base = mirror.url.endsWith('/') ? mirror.url : `${mirror.url}/`;
    const label = mirror.name || mirror.id || base;
    const basePath = new URL(base).pathname.endsWith('/') ? new URL(base).pathname : `${new URL(base).pathname}/`;
    const before = errors.length;
    try {
      const home = await get(`${base}?${stamp}`);
      if (home.status !== 200) errors.push(`${label}: home -> HTTP ${home.status}`);
      else {
        const canon = canonical(home.text);
        if (canon !== `${MAIN}/`) errors.push(`${label}: canonical is ${canon || 'missing'}, expected ${MAIN}/`);
        if (tagText(home.text, 'title') !== homeTitle) errors.push(`${label}: home title differs from the main site`);
        if (tagText(home.text, 'h1') !== homeH1) errors.push(`${label}: home H1 differs from the main site`);
      }
      const info = await get(`${base}arcade-build.txt?${stamp}`);
      if (info.status !== 200) errors.push(`${label}: arcade-build.txt -> HTTP ${info.status}`);
      else {
        const mirrorBuild = info.text.trim();
        if (mirrorBuild !== expectedBuild) {
          errors.push(`${label}: build differs from the local build (${firstLine(mirrorBuild)} != ${firstLine(expectedBuild)})`);
        } else if (mainBuild && mirrorBuild !== mainBuild) {
          errors.push(`${label}: build differs from the main site`);
        }
      }
      for (const name of assetNames) {
        const r = await get(`${base}arcade-assets/${name}?${stamp}`);
        if (r.status !== 200) errors.push(`${label}: arcade-assets/${name} -> HTTP ${r.status}`);
        else {
          // The mirror rewrites root URLs with its path prefix (for example
          // /website/arcade-assets/ and /website/games/). Remove that prefix
          // and the asset must match the local file byte for byte.
          const normalized = basePath === '/' ? r.text : r.text.split(basePath).join('/');
          if (sha(Buffer.from(normalized, 'utf8')) !== assetHashes[name]) {
            errors.push(`${label}: arcade-assets/${name} differs from the local build`);
          }
        }
      }
      const game = await get(`${base}games/${gameSlug}/?${stamp}`);
      if (game.status !== 200) errors.push(`${label}: games/${gameSlug}/ -> HTTP ${game.status}`);
      else {
        const canon = canonical(game.text);
        if (canon !== `${MAIN}/games/${gameSlug}/`) {
          errors.push(`${label}: game canonical is ${canon || 'missing'}, expected ${MAIN}/games/${gameSlug}/`);
        }
        if (tagText(game.text, 'title') !== gameTitle) errors.push(`${label}: game title differs from the main site`);
      }
      if (errors.length === before) {
        notes.push(`${base} OK (canonical ${MAIN}/, build ${firstLine(expectedBuild).split('=')[1]?.slice(0, 12) || '?'})`);
      }
    } catch (error) {
      errors.push(`${label}: fetch failed: ${error.message}`);
    }
  }

  return { errors, notes };
}

const started = Date.now();
const waitMs = Math.max(0, waitSeconds) * 1000;
for (;;) {
  const { errors, notes } = await checkOnce();
  if (!errors.length) {
    for (const note of notes) console.log(`mirror check: ${note}`);
    const buildShort = firstLine(expectedBuild).split('=')[1]?.slice(0, 12) || '?';
    console.log(`mirror check: PASS main ${MAIN}/ and ${mirrors.length} mirror(s) serve the same build ${buildShort}`);
    process.exit(0);
  }
  const remaining = waitMs - (Date.now() - started);
  if (remaining <= 0) {
    for (const note of notes) console.log(`mirror check: ${note}`);
    for (const error of errors) console.error(`mirror check: ${error}`);
    console.error(`mirror check: FAIL (${errors.length} issue(s))`);
    process.exit(1);
  }
  console.log(`mirror check: waiting for deploy (${Math.ceil(remaining / 1000)}s left): ${errors[0]}`);
  await new Promise((resolve) => setTimeout(resolve, Math.min(intervalSeconds * 1000, remaining)));
}
