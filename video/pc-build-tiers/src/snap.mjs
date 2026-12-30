// Quick still snapshot tool. Usage:
//   node src/snap.mjs --shots hook@1.2,t0@5.5,... --out stills/v1 [--bench]
import puppeteer from 'puppeteer-core';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(__dirname, '../../..');
const project = path.resolve(__dirname, '..');
const args = process.argv.slice(2);
const getArg = (n, d) => { const i = args.indexOf('--' + n); return i >= 0 ? args[i + 1] : d; };
const outDir = path.resolve(project, getArg('out', 'stills/test'));
fs.mkdirSync(outDir, { recursive: true });
const shotsArg = getArg('shots', 'hook@1.2,t0@6.0');
const shots = shotsArg.split(',').map(s => { const [name, t] = s.split('@'); return { name, t: parseFloat(t) }; });
const env = { ...process.env, LD_LIBRARY_PATH: `${root}/.tools/sysroot/usr/lib/x86_64-linux-gnu:${root}/.tools/sysroot/lib/x86_64-linux-gnu:${root}/.tools/sysroot/usr/lib/x86_64-linux-gnu/dri` };
const browser = await puppeteer.launch({
  executablePath: path.join(root, '.tools/chrome/root/opt/google/chrome/google-chrome'),
  headless: true, env,
  args: ['--no-sandbox', '--disable-setuid-sandbox', '--disable-dev-shm-usage', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--window-size=1080,1920', '--hide-scrollbars', '--allow-file-access-from-files', '--force-color-profile=srgb'],
});
const page = await browser.newPage();
await page.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
page.on('console', m => { const t = m.text(); if (m.type() === 'error' || m.type() === 'warning') console.log(`[console.${m.type()}]`, t.slice(0, 600)); });
page.on('pageerror', e => console.log('[pageerror]', String(e).slice(0, 2000)));
const t0 = Date.now();
const res = getArg('res', '810');
await page.goto('file://' + path.join(__dirname, 'index.html') + (res === '1080' ? '?res=1080' : ''), { waitUntil: 'load', timeout: 120000 });
try {
  await page.waitForFunction('window.__filmReady === true || !!window.__filmError', { timeout: 180000 });
} catch (e) { console.log('WAIT TIMEOUT', e.message); }
const err = await page.evaluate(() => window.__filmError || null);
if (err) { console.log('FILM ERROR:', err); await page.screenshot({ path: path.join(outDir, 'error.png') }); await browser.close(); process.exit(1); }
await page.evaluate(() => document.fonts.ready);
if (args.includes('--nocaptions')) await page.evaluate(() => { const c = document.getElementById('captions'); if (c) c.style.display = 'none'; });
console.log('loaded in', ((Date.now() - t0) / 1000).toFixed(1), 's');
const info = await page.evaluate(() => ({
  renderer: (() => { try { const gl = window.__film.renderer.getContext(); const ext = gl.getExtension('WEBGL_debug_renderer_info'); return ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : 'n/a'; } catch (e) { return String(e); } })(),
  fonts: [...document.fonts].map(f => `${f.family}:${f.weight}:${f.status}`),
  stages: window.__film.stages.map(s => ({ tier: s.userData.tier.id, fans: s.userData.ctx.fans.length, rgb: s.userData.ctx.rgb.length })).slice(0, 8),
}));
console.log(JSON.stringify(info));
for (const s of shots) {
  const t1 = Date.now();
  await page.evaluate((t) => window.__setTime(t), s.t);
  const t2 = Date.now();
  await page.screenshot({ path: path.join(outDir, s.name + '.jpg'), type: 'jpeg', quality: 85, optimizeForSpeed: true });
  console.log(s.name, '@', s.t, 'render', t2 - t1, 'ms, shot', Date.now() - t2, 'ms');
}
if (args.includes('--bench')) {
  const times = await page.evaluate(() => {
    const out = [];
    for (const t of [1.0, 6.0, 15.0, 32.0, 47.0, 58.0, 70.0, 80.0]) {
      const a = performance.now(); window.__setTime(t); window.__film.renderer.getContext().finish(); out.push([t, Math.round(performance.now() - a)]);
    }
    return out;
  });
  console.log('bench render ms:', JSON.stringify(times));
}
await browser.close();
