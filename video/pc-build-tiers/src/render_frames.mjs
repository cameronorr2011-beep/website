// Headless Chrome + SwiftShader frame renderer.
// Usage: node src/render_frames.mjs --worker 0 --workers 4 --start 0 --end 2650 --fps 30 --out renders/frames [--limit N]
import puppeteer from 'puppeteer-core';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(__dirname, '../../..');
const project = path.resolve(__dirname, '..');
const args = process.argv.slice(2);
const arg = (n, d) => { const i = args.indexOf('--' + n); return i >= 0 ? args[i + 1] : d; };
const worker = parseInt(arg('worker', '0'), 10);
const workers = parseInt(arg('workers', '1'), 10);
const start = parseInt(arg('start', '0'), 10);
const end = parseInt(arg('end', '2650'), 10);
const fps = parseInt(arg('fps', '30'), 10);
const quality = parseInt(arg('quality', '93'), 10);
const limit = parseInt(arg('limit', '0'), 10);
const outDir = path.resolve(project, arg('out', 'renders/frames'));
fs.mkdirSync(outDir, { recursive: true });

let frames = [];
for (let i = start; i < end; i++) if (i % workers === worker) frames.push(i);
if (limit > 0) frames = frames.slice(0, limit);
const tag = `[w${worker}/${workers}]`;
console.log(tag, 'frames', frames.length, 'range', frames[0], '..', frames[frames.length - 1]);
if (!frames.length) process.exit(0);

const env = { ...process.env, LD_LIBRARY_PATH: `${root}/.tools/sysroot/usr/lib/x86_64-linux-gnu:${root}/.tools/sysroot/lib/x86_64-linux-gnu:${root}/.tools/sysroot/usr/lib/x86_64-linux-gnu/dri` };
const browser = await puppeteer.launch({
  executablePath: path.join(root, '.tools/chrome/root/opt/google/chrome/google-chrome'),
  headless: true, env,
  args: ['--no-sandbox', '--disable-setuid-sandbox', '--disable-dev-shm-usage', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--window-size=1080,1920', '--hide-scrollbars', '--allow-file-access-from-files', '--force-color-profile=srgb', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'],
});
const page = await browser.newPage();
await page.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
page.on('pageerror', e => console.log(tag, 'pageerror', String(e).slice(0, 400)));
const tLoad = Date.now();
await page.goto('file://' + path.join(__dirname, 'index.html'), { waitUntil: 'load', timeout: 180000 });
await page.waitForFunction('window.__filmReady === true || !!window.__filmError', { timeout: 240000 });
const err = await page.evaluate(() => window.__filmError || null);
if (err) { console.log(tag, 'FILM ERROR', err); process.exit(2); }
await page.evaluate(() => document.fonts.ready);
console.log(tag, 'loaded in', ((Date.now() - tLoad) / 1000).toFixed(1), 's');
const t0 = Date.now();
let done = 0;
for (const idx of frames) {
  const name = `f_${String(idx).padStart(5, '0')}.jpg`;
  const file = path.join(outDir, name);
  if (fs.existsSync(file) && fs.statSync(file).size > 5000) { done++; continue; }
  const t = idx / fps;
  let ok = false;
  for (let attempt = 0; attempt < 2 && !ok; attempt++) {
    try {
      await page.evaluate((tt) => window.__setTime(tt), t);
      await page.screenshot({ path: file, type: 'jpeg', quality, optimizeForSpeed: true });
      ok = true;
    } catch (e) {
      console.log(tag, 'retry frame', idx, String(e).slice(0, 200));
      await new Promise(r => setTimeout(r, 800));
    }
  }
  if (!ok) { console.log(tag, 'FAILED frame', idx); process.exit(3); }
  done++;
  if (done % 20 === 0 || done === frames.length) {
    const el = (Date.now() - t0) / 1000;
    const ms = done ? (Date.now() - t0) / done : 0;
    console.log(tag, `done ${done}/${frames.length} frame ${idx} t=${t.toFixed(2)} avg ${ms.toFixed(0)} ms/frame elapsed ${el.toFixed(0)}s eta ${((frames.length - done) * ms / 1000).toFixed(0)}s`);
  }
}
await browser.close();
console.log(tag, 'FINISHED', frames.length, 'frames in', ((Date.now() - t0) / 1000).toFixed(0), 's');
