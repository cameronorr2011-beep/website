#!/usr/bin/env node
// Deterministic offline renderer: local static server + headless Chromium (SwiftShader WebGL2).
// Usage:
//   node src/render.mjs serve [--port 8787]
//   node src/render.mjs stills --frames 0,52,110 --out qa/stills [--quality 94]
//   node src/render.mjs stage --stage 10 --time 6.0 [--split 0.5 --before 0] --out qa/stills/s10.jpg
//   node src/render.mjs frames --from 0 --to 1619 --out renders/frames [--quality 95] [--force]
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import puppeteer from 'puppeteer-core';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, '..');            // video/cyberpunk-filters
const WS = path.resolve(ROOT, '../..');                // workspace root

const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.ttf': 'font/ttf', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.json': 'application/json', '.svg': 'image/svg+xml' };

function startServer(port) {
  const server = http.createServer((req, res) => {
    try {
      const u = new URL(req.url, 'http://x');
      let p = decodeURIComponent(u.pathname);
      if (p === '/') p = '/src/index.html';
      const file = path.normalize(path.join(ROOT, p));
      if (!file.startsWith(ROOT)) { res.writeHead(403); res.end('no'); return; }
      if (!fs.existsSync(file) || !fs.statSync(file).isFile()) { res.writeHead(404); res.end('not found: ' + p); return; }
      const ext = path.extname(file).toLowerCase();
      const buf = fs.readFileSync(file);
      res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream', 'Content-Length': buf.length, 'Cache-Control': 'no-store', 'Access-Control-Allow-Origin': '*' });
      res.end(buf);
    } catch (e) { res.writeHead(500); res.end(String(e)); }
  });
  return new Promise((resolve) => server.listen(port, '127.0.0.1', () => resolve({ server, port: server.address().port })));
}

function findChrome() {
  if (process.env.CH && fs.existsSync(process.env.CH)) return process.env.CH;
  const base = path.join(WS, '.cache/cp-browser/chrome-headless-shell');
  for (const d of fs.readdirSync(base)) {
    const p = path.join(base, d, 'chrome-headless-shell-linux64/chrome-headless-shell');
    if (fs.existsSync(p)) return p;
  }
  throw new Error('chrome-headless-shell not found');
}

async function launchBrowser() {
  const CH = findChrome();
  const lib1 = path.join(WS, '.cache/sysroot/usr/lib/x86_64-linux-gnu');
  const lib2 = path.join(WS, '.cache/sysroot/lib/x86_64-linux-gnu');
  const env = { ...process.env, LD_LIBRARY_PATH: `${lib1}:${lib2}${process.env.LD_LIBRARY_PATH ? ':' + process.env.LD_LIBRARY_PATH : ''}` };
  return puppeteer.launch({
    executablePath: CH, headless: true, env,
    args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage',
      '--hide-scrollbars', '--force-device-scale-factor=1', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', '--no-first-run', '--mute-audio'],
    defaultViewport: { width: 1080, height: 1920, deviceScaleFactor: 1 },
    protocolTimeout: 900000,
  });
}

async function openPage(port, { quiet = false } = {}) {
  const browser = await launchBrowser();
  const page = await browser.newPage();
  page.on('console', (m) => { const t = m.text(); if (!quiet && (m.type() === 'error' || m.type() === 'warning' || t.startsWith('[cp]'))) console.log(`[page ${m.type()}] ${t.slice(0, 500)}`); });
  page.on('pageerror', (e) => console.log('[pageerror]', String(e).slice(0, 800)));
  await page.goto(`http://127.0.0.1:${port}/src/index.html`, { waitUntil: 'load', timeout: 0 });
  await page.waitForFunction('window.CP && (window.CP.ready || window.CP.error)', { timeout: 300000, polling: 200 });
  const err = await page.evaluate(() => window.CP.error || null);
  if (err) throw new Error('Page boot error: ' + err);
  return { browser, page };
}

function parseArgs(argv) {
  const a = { _: [] }; for (let i = 0; i < argv.length; i++) { if (argv[i].startsWith('--')) { const k = argv[i].slice(2); const v = argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[++i] : true; a[k] = v; } else a._.push(argv[i]); } return a;
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  const mode = args._[0] || 'serve';
  const { server, port } = await startServer(mode === 'serve' ? Number(args.port || 8787) : 0);

  if (mode === 'serve') {
    console.log(`[serve] http://127.0.0.1:${port}/src/index.html`);
    return; // keep server alive
  }

  const { browser, page } = await openPage(port);
  try {
    if (mode === 'stills') {
      const frames = String(args.frames || '0,25,53').split(',').map(Number);
      const out = path.resolve(ROOT, args.out || 'qa/stills'); fs.mkdirSync(out, { recursive: true });
      const quality = Number(args.quality || 94);
      for (const f of frames) {
        const info = await page.evaluate((f) => window.CP.renderFrame(f), f);
        const file = path.join(out, `frame_${String(f).padStart(4, '0')}.jpg`);
        await page.screenshot({ path: file, type: 'jpeg', quality });
        console.log(`[still] ${path.relative(ROOT, file)} ${JSON.stringify(info)}`);
      }
    } else if (mode === 'stage') {
      const stage = Number(args.stage ?? 10), time = Number(args.time ?? 6.0), split = Number(args.split ?? 0), before = Number(args.before ?? 0), quality = Number(args.quality || 94);
      const out = path.resolve(ROOT, args.out || `qa/stills/stage_${stage}.jpg`); fs.mkdirSync(path.dirname(out), { recursive: true });
      const t0 = Date.now();
      const info = await page.evaluate((stage, time, split, before) => window.CP.debugStage(stage, time, split, before), stage, time, split, before);
      await page.screenshot({ path: out, type: 'jpeg', quality });
      console.log(`[stage] ${path.relative(ROOT, out)} ${JSON.stringify(info)} in ${Date.now() - t0} ms`);
    } else if (mode === 'frames') {
      const from = Number(args.from ?? 0), to = Number(args.to ?? 1619), quality = Number(args.quality || 95);
      const out = path.resolve(ROOT, args.out || 'renders/frames'); fs.mkdirSync(out, { recursive: true });
      const force = !!args.force;
      const tStart = Date.now(); let done = 0, skipped = 0;
      const total = to - from + 1;
      for (let f = from; f <= to; f++) {
        const file = path.join(out, `f_${String(f).padStart(5, '0')}.jpg`);
        if (!force && fs.existsSync(file) && fs.statSync(file).size > 5000) { skipped++; continue; }
        const info = await page.evaluate((f) => window.CP.renderFrame(f), f);
        await page.screenshot({ path: file, type: 'jpeg', quality });
        done++;
        if (done % 15 === 0 || f === to) {
          const el = (Date.now() - tStart) / 1000, rate = done / Math.max(0.001, el);
          const remain = (total - done - skipped) / Math.max(0.001, rate);
          console.log(`[frames] f=${f} done=${done}/${total} skip=${skipped} ${rate.toFixed(2)} fps eta=${Math.round(remain)}s last=${JSON.stringify(info)}`);
        }
      }
      console.log(`[frames] COMPLETE ${from}-${to} rendered=${done} skipped=${skipped} in ${((Date.now() - tStart) / 1000).toFixed(1)}s`);
    } else if (mode === 'bench') {
      const frames = String(args.frames || '60,200,320,600,720,1000,1200,1350,1500,1560').split(',').map(Number);
      for (const f of frames) {
        await page.evaluate((f) => window.CP.bench(f), f); // warm
        const info = await page.evaluate((f) => window.CP.bench(f), f);
        const t0 = Date.now(); await page.screenshot({ type: 'jpeg', quality: 95 }); info.screenshot = Date.now() - t0;
        console.log(`[bench] ${JSON.stringify(info)}`);
      }
    } else {
      console.log('unknown mode', mode);
    }
  } finally {
    await browser.close().catch(() => {});
    server.close();
  }
}

main().catch((e) => { console.error('RENDER ERROR', e); process.exit(1); });
