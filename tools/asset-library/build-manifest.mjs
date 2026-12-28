#!/usr/bin/env node
// Build manifest.json for the free asset library.
// Resolves real asset ids through the public APIs, probes every file URL,
// records real byte sizes (and md5 where the source publishes one).
//
// Usage:
//   node tools/asset-library/build-manifest.mjs            build + verify all URLs, write manifest.json
//   node tools/asset-library/build-manifest.mjs --sample 25  verify only a sample of the committed manifest
//   node tools/asset-library/build-manifest.mjs --no-write  build + verify, print summary only

import { readFile, writeFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const SOURCES = path.join(HERE, 'sources.json');
const OUT = path.join(HERE, 'manifest.json');
const UA = 'AssetLibraryBuilder/1.0 (https://orrbiologicals.com; free CC0 asset manifest)';

const args = process.argv.slice(2);
const sampleIdx = args.indexOf('--sample');
const SAMPLE = sampleIdx >= 0 ? Number(args[sampleIdx + 1] || 25) : 0;
const NO_WRITE = args.includes('--no-write');

const RES_BY_LEVEL = { 1: '1k', 2: '2k', 3: '4k' };
const ACG_RES_BY_LEVEL = { 1: '1K', 2: '2K', 3: '4K' };
const HDRI_RES_BY_LEVEL = { 1: '2k', 2: '4k', 3: '8k' };

const LICENSES = {
  polyhaven: {
    name: 'CC0 1.0',
    url: 'https://creativecommons.org/publicdomain/zero/1.0/',
    attribution: 'Not required. Credit "Poly Haven (polyhaven.com)" is appreciated.',
    commercial: 'Yes',
  },
  ambientcg: {
    name: 'CC0 1.0',
    url: 'https://docs.ambientcg.com/license/',
    attribution: 'Not required. Credit "ambientCG (ambientcg.com)" is appreciated.',
    commercial: 'Yes',
  },
  pexels: {
    name: 'Pexels License',
    url: 'https://www.pexels.com/license/',
    attribution: 'Not required. Do not sell unaltered clips. Do not imply endorsement by people or brands shown.',
    commercial: 'Yes, with restrictions',
  },
  freesound: {
    name: 'CC0 1.0',
    url: 'https://creativecommons.org/publicdomain/zero/1.0/',
    attribution: 'Not required. CC0 sounds only in this list.',
    commercial: 'Yes',
  },
  incompetech: {
    name: 'CC BY 4.0',
    url: 'https://creativecommons.org/licenses/by/4.0/',
    attribution: 'Required: "Title" by Kevin MacLeod (incompetech.com), licensed under CC BY 4.0.',
    commercial: 'Yes, with attribution',
  },
  nasa: {
    name: 'Public Domain (NASA)',
    url: 'https://www.nasa.gov/nasa-brand-center/images-and-media/',
    attribution: 'Not required; "Credit: NASA" is good practice. No NASA logo, no implied endorsement.',
    commercial: 'Yes',
  },
};

function slug(s) {
  return String(s).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 60);
}
function baseName(u) {
  return decodeURIComponent(new URL(u).pathname.split('/').pop());
}

// --- HTTP helpers ---------------------------------------------------------

async function fetchJson(url, tries = 4) {
  let lastErr;
  for (let i = 0; i < tries; i++) {
    try {
      const res = await fetch(url, { headers: { 'User-Agent': UA }, signal: AbortSignal.timeout(30000) });
      if (!res.ok) throw new Error(`HTTP ${res.status} for ${url}`);
      return await res.json();
    } catch (e) {
      lastErr = e;
      await sleep(800 * (i + 1));
    }
  }
  throw lastErr;
}

function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

// Probe with a 1-byte range GET (falls back to HEAD) so we never pull a full file.
async function probe(url, tries = 3) {
  let lastErr;
  for (let i = 0; i < tries; i++) {
    try {
      const res = await fetch(url, {
        redirect: 'follow',
        headers: { 'User-Agent': UA, Range: 'bytes=0-0' },
        signal: AbortSignal.timeout(30000),
      });
      const status = res.status;
      const finalUrl = res.url || url;
      let size = 0;
      const cr = res.headers.get('content-range');
      if (cr) {
        const m = cr.match(/\/(\d+)\s*$/);
        if (m) size = Number(m[1]);
      }
      if (!size) {
        const cl = res.headers.get('content-length');
        if (cl && status === 200) size = Number(cl);
      }
      try { if (res.body) await res.body.cancel(); } catch {}
      if (status === 200 || status === 206) {
        if (!size) {
          // Last resort: HEAD.
          const h = await fetch(finalUrl, { method: 'HEAD', redirect: 'follow', headers: { 'User-Agent': UA }, signal: AbortSignal.timeout(30000) });
          const cl = h.headers.get('content-length');
          if (cl) size = Number(cl);
        }
        if (size > 0) return { status, finalUrl, size };
        lastErr = new Error(`No size for ${url}`);
      } else {
        lastErr = new Error(`HTTP ${status} for ${url}`);
      }
    } catch (e) {
      lastErr = e;
    }
    await sleep(600 * (i + 1));
  }
  throw lastErr;
}

// --- Builders -------------------------------------------------------------

const entries = [];
const failures = [];
const seenUrls = new Map(); // url -> probe result (cache)

async function probeCached(url) {
  if (seenUrls.has(url)) return seenUrls.get(url);
  const p = await probe(url);
  seenUrls.set(url, p);
  return p;
}

function addEntry(e) {
  entries.push(e);
}

async function buildPolyHaven(cfg) {
  const lic = LICENSES.polyhaven;
  const fileCache = new Map();
  async function filesFor(id) {
    if (!fileCache.has(id)) fileCache.set(id, await fetchJson(`https://api.polyhaven.com/files/${encodeURIComponent(id)}`));
    return fileCache.get(id);
  }

  // HDRIs
  for (const a of cfg.hdri) {
    let files;
    try { files = await filesFor(a.id); } catch (e) { failures.push(`polyhaven hdri ${a.id}: ${e.message}`); continue; }
    const hdri = files.hdri || {};
    for (const level of [1, 2, 3]) {
      const want = HDRI_RES_BY_LEVEL[level];
      const res = hdri[want] ? want : Object.keys(hdri).sort((x, y) => parseInt(x) - parseInt(y)).filter(r => parseInt(r) <= parseInt(want)).pop();
      if (!res || !hdri[res] || !hdri[res].hdr) { failures.push(`polyhaven hdri ${a.id}: no ${want} hdr`); continue; }
      const f = hdri[res].hdr;
      addEntry({
        id: `hdri:polyhaven:${a.id}`, name: a.name, category: 'hdri', source: 'polyhaven',
        license: lic.name, licenseUrl: lic.url, attribution: 'Poly Haven (optional)', page: `https://polyhaven.com/a/${a.id}`,
        path: `hdri/polyhaven/${a.id}_${res}.hdr`, url: f.url, size: f.size, md5: f.md5 || null, level,
        tags: a.tags || [], note: `${res.toUpperCase()} Radiance HDR`,
      });
    }
  }

  // Textures
  const MAPS = [['Diffuse', 'diff'], ['nor_gl', 'nor_gl'], ['Rough', 'rough'], ['AO', 'ao'], ['Displacement', 'disp']];
  for (const a of cfg.texture) {
    let files;
    try { files = await filesFor(a.id); } catch (e) { failures.push(`polyhaven texture ${a.id}: ${e.message}`); continue; }
    for (const level of [1, 2, 3]) {
      const res = RES_BY_LEVEL[level];
      let got = 0;
      for (const [key, suffix] of MAPS) {
        const node = files[key] && files[key][res] && files[key][res].jpg;
        if (!node) continue;
        addEntry({
          id: `texture:polyhaven:${a.id}:${res}:${suffix}`, name: `${a.name} (${key})`, category: 'textures', source: 'polyhaven',
          license: lic.name, licenseUrl: lic.url, attribution: 'Poly Haven (optional)', page: `https://polyhaven.com/a/${a.id}`,
          path: `textures/polyhaven/${a.id}/${res}/${baseName(node.url)}`, url: node.url, size: node.size, md5: node.md5 || null, level,
          tags: a.tags || [], note: `${res.toUpperCase()} JPG ${key} map`,
        });
        got++;
      }
      if (!got) failures.push(`polyhaven texture ${a.id}: no ${res} jpg maps`);
    }
  }

  // Models (glTF + included textures/bin)
  for (const a of cfg.model) {
    let files;
    try { files = await filesFor(a.id); } catch (e) { failures.push(`polyhaven model ${a.id}: ${e.message}`); continue; }
    for (const level of [1, 2, 3]) {
      const res = RES_BY_LEVEL[level];
      const node = files.gltf && files.gltf[res] && files.gltf[res].gltf;
      if (!node) { failures.push(`polyhaven model ${a.id}: no ${res} gltf`); continue; }
      const dir = `models/polyhaven/${a.id}/${res}`;
      addEntry({
        id: `model:polyhaven:${a.id}:${res}`, name: a.name, category: 'models', source: 'polyhaven',
        license: lic.name, licenseUrl: lic.url, attribution: 'Poly Haven (optional)', page: `https://polyhaven.com/a/${a.id}`,
        path: `${dir}/${baseName(node.url)}`, url: node.url, size: node.size, md5: node.md5 || null, level,
        tags: a.tags || [], note: `${res.toUpperCase()} glTF model (keep the folder together)`,
      });
      const inc = node.include || {};
      for (const [rel, f] of Object.entries(inc)) {
        addEntry({
          id: `model:polyhaven:${a.id}:${res}:${rel}`, name: `${a.name} (${rel})`, category: 'models', source: 'polyhaven',
          license: lic.name, licenseUrl: lic.url, attribution: 'Poly Haven (optional)', page: `https://polyhaven.com/a/${a.id}`,
          path: `${dir}/${rel}`, url: f.url, size: f.size, md5: f.md5 || null, level,
          tags: a.tags || [], note: `part of ${a.name} glTF`,
        });
      }
    }
  }
}

function buildAmbientCG(cfg) {
  const lic = LICENSES.ambientcg;
  for (const a of cfg.material) {
    for (const level of [1, 2, 3]) {
      const res = ACG_RES_BY_LEVEL[level];
      const file = `${a.id}_${res}-JPG.zip`;
      addEntry({
        id: `texture:ambientcg:${a.id}:${res}`, name: `${a.name} ${res}`, category: 'textures', source: 'ambientcg',
        license: lic.name, licenseUrl: lic.url, attribution: 'ambientCG (optional)', page: `https://ambientcg.com/view?id=${a.id}`,
        path: `textures/ambientcg/${a.id}/${file}`, url: `https://ambientcg.com/get?file=${file}`, size: 0, md5: null, level,
        tags: a.tags || [], note: `${res} JPG PBR zip (extract before use)`, extract: true,
      });
    }
  }
  for (const a of cfg.model) {
    for (const level of [1, 2, 3]) {
      const res = ACG_RES_BY_LEVEL[level];
      const file = `${a.id}_HQ-${res}-JPG.zip`;
      addEntry({
        id: `model:ambientcg:${a.id}:${res}`, name: `${a.name} ${res}`, category: 'models', source: 'ambientcg',
        license: lic.name, licenseUrl: lic.url, attribution: 'ambientCG (optional)', page: `https://ambientcg.com/view?id=${a.id}`,
        path: `models/ambientcg/${a.id}/${file}`, url: `https://ambientcg.com/get?file=${file}`, size: 0, md5: null, level,
        tags: a.tags || [], note: `${res} JPG model zip (extract before use)`, extract: true,
      });
    }
  }
}

async function buildPexels(cfg) {
  for (const c of cfg.clips) {
    const pageUrl = `https://www.pexels.com/video/${c.id}/`;
    let p;
    try {
      // The public download endpoint redirects to the CDN file; resolve it once.
      p = await probe(`https://www.pexels.com/download/video/${c.id}/`);
    } catch (e) {
      failures.push(`pexels ${c.id}: ${e.message}`);
      continue;
    }
    addEntry({
      id: `video:pexels:${c.id}`, name: c.name, category: 'video', source: 'pexels',
      license: cfg.license, licenseUrl: cfg.licenseUrl, attribution: cfg.attribution, page: pageUrl,
      path: `video/pexels/${c.id}_${c.slug}.mp4`, url: p.finalUrl, size: p.size, md5: null, level: 0,
      tags: c.tags || [], note: 'MP4 clip',
    });
  }
}

async function buildFreesound(cfg) {
  for (const s of cfg.sounds) {
    const prefix = String(Math.floor(Number(s.id) / 1000));
    const url = `https://cdn.freesound.org/previews/${prefix}/${s.id}_${s.userId}-hq.mp3`;
    const page = `https://freesound.org/people/${encodeURIComponent(s.user)}/sounds/${s.id}/`;
    // Confirm the sound page really says CC0.
    try {
      const res = await fetch(page, { headers: { 'User-Agent': UA }, signal: AbortSignal.timeout(30000) });
      const html = await res.text();
      if (!html.includes('creativecommons.org/publicdomain/zero/1.0')) {
        failures.push(`freesound ${s.id}: page does not confirm CC0`);
        continue;
      }
    } catch (e) {
      failures.push(`freesound ${s.id}: license check failed: ${e.message}`);
      continue;
    }
    addEntry({
      id: `sfx:freesound:${s.id}`, name: s.name, category: 'sfx', source: 'freesound',
      license: cfg.license, licenseUrl: cfg.licenseUrl, attribution: `Freesound: ${s.user} (CC0, optional)`, page,
      path: `sfx/freesound/${s.id}_${slug(s.name)}.mp3`, url, size: 0, md5: null, level: 0,
      tags: s.tags || [], note: 'MP3 preview, CC0 sound',
    });
  }
}

function buildIncompetech(cfg) {
  for (const t of cfg.tracks) {
    addEntry({
      id: `music:incompetech:${t.slug}`, name: t.name, category: 'music', source: 'incompetech',
      license: cfg.license, licenseUrl: cfg.licenseUrl,
      attribution: `"${t.name}" by Kevin MacLeod (incompetech.com), licensed under CC BY 4.0`,
      page: 'https://incompetech.com/music/royalty-free/music.html',
      path: `music/incompetech/${t.slug}.mp3`,
      url: `https://incompetech.com/music/royalty-free/mp3-royaltyfree/${encodeURIComponent(t.file)}`,
      size: 0, md5: null, level: 0, tags: t.tags || [], note: 'MP3 music bed (attribution required)',
    });
  }
}

function buildNasa(cfg) {
  for (const im of cfg.images) {
    const file = `${im.id}~orig.jpg`;
    addEntry({
      id: `image:nasa:${im.id}`, name: im.name, category: 'images', source: 'nasa',
      license: cfg.license, licenseUrl: cfg.licenseUrl, attribution: cfg.attribution,
      page: `https://images.nasa.gov/details/${encodeURIComponent(im.id)}`,
      path: `images/nasa/${im.slug}.jpg`, url: `https://images-assets.nasa.gov/image/${im.id}/${file}`,
      size: 0, md5: null, level: 0, tags: im.tags || [], note: 'JPEG still, public domain',
    });
  }
}

// --- Main -----------------------------------------------------------------

const sources = JSON.parse(await readFile(SOURCES, 'utf8'));
await buildPolyHaven(sources.polyhaven);
buildAmbientCG(sources.ambientcg);
await buildPexels(sources.pexels);
await buildFreesound(sources.freesound);
buildIncompetech(sources.incompetech);
buildNasa(sources.nasa);

// Probe every distinct URL (with a small concurrency pool).
const urls = [...new Set(entries.map(e => e.url))];
let toProbe = urls;
if (SAMPLE > 0) toProbe = urls.filter((_, i) => i % Math.max(1, Math.floor(urls.length / SAMPLE)) === 0).slice(0, SAMPLE);
const results = new Map();
let cursor = 0;
async function worker() {
  while (cursor < toProbe.length) {
    const u = toProbe[cursor++];
    try { results.set(u, await probeCached(u)); }
    catch (e) { failures.push(`probe ${u}: ${e.message}`); }
  }
}
await Promise.all(Array.from({ length: 6 }, worker));

for (const e of entries) {
  const p = results.get(e.url);
  if (p) {
    e.size = p.size;
    if (e.source === 'pexels') e.url = p.finalUrl;
  }
}

// In --sample mode only the sampled URLs were probed, so only they can fail.
const probedSet = new Set(toProbe);
const failedEntries = entries.filter(e => probedSet.has(e.url) && !e.size);
for (const e of failedEntries) failures.push(`no size / unreachable: ${e.path} -> ${e.url}`);

entries.sort((a, b) => a.category.localeCompare(b.category) || a.path.localeCompare(b.path));

function summaryFor(level) {
  const sel = entries.filter(e => e.level === 0 || e.level === level);
  const byCategory = {};
  for (const e of sel) {
    byCategory[e.category] = byCategory[e.category] || { files: 0, bytes: 0 };
    byCategory[e.category].files++;
    byCategory[e.category].bytes += e.size || 0;
  }
  return {
    level,
    name: sources.tiers[String(level)].name,
    budgetGB: sources.tiers[String(level)].budgetGB,
    files: sel.length,
    bytes: sel.reduce((s, e) => s + (e.size || 0), 0),
    byCategory,
    downloadNote: sources.tiers[String(level)].note,
  };
}

const manifest = {
  name: sources.name,
  version: sources.version,
  generatedAt: new Date().toISOString(),
  note: 'Generated by build-manifest.mjs from sources.json. Every URL was probed with an HTTP GET (1-byte range) and returned 200/206 with a real size.',
  levels: sources.tiers,
  licenses: LICENSES,
  summary: [1, 2, 3].map(summaryFor),
  files: entries,
};

function gb(n) { return (n / 1e9).toFixed(2) + ' GB'; }

console.log(`entries: ${entries.length}, unique urls: ${urls.length}, probed: ${toProbe.length}`);
for (const s of manifest.summary) {
  console.log(`level ${s.level} (${s.name}, budget ${s.budgetGB} GB): ${s.files} files, ${gb(s.bytes)}`);
  for (const [cat, v] of Object.entries(s.byCategory)) console.log(`   ${cat.padEnd(9)} ${String(v.files).padStart(4)} files  ${gb(v.bytes)}`);
}

if (failures.length) {
  console.error(`\n${failures.length} FAILURES:`);
  for (const f of failures.slice(0, 40)) console.error(' - ' + f);
  process.exitCode = 1;
} else {
  console.log('\nAll URLs resolved with HTTP 200/206 and a real size.');
}

if (!NO_WRITE && !SAMPLE && !failures.length) {
  await writeFile(OUT, JSON.stringify(manifest, null, 2) + '\n', 'utf8');
  console.log('wrote ' + path.relative(process.cwd(), OUT));
}
