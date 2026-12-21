/* Render tools/algaephyte/spec-sheet/spec_sheet.html to:
     - algaephyte-a01-spec-sheet-source.png (2480x3508, A4 at 300 dpi) for Canva import
     - a fallback A4 PDF at tools/algaephyte/spec-sheet/fallback-a4.pdf
   The published PDF is the Canva export fitted to A4 by make_a4_pdf.py (see README.md);
   this script never overwrites it.
   Needs Playwright with Chromium:
     npm i playwright && npx playwright install chromium
     node tools/algaephyte/spec-sheet/render_spec_sheet.cjs
   On a bare Linux box without system libs, Playwright may need
   `npx playwright install-deps chromium` (root) or local libs + FONTCONFIG_FILE. */
const path = require('node:path');
const fs = require('node:fs');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');

(async () => {
  const here = __dirname;
  const root = path.resolve(here, '../../..');
  const src = pathToFileURL(path.join(here, 'spec_sheet.html')).href;
  const pngOut = path.join(here, 'algaephyte-a01-spec-sheet-source.png');
  const pdfOut = path.join(here, 'fallback-a4.pdf');
  const browser = await chromium.launch({ args: ['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu'] });
  const page = await browser.newPage({ viewport: { width: 1240, height: 1754 }, deviceScaleFactor: 2 });
  await page.goto(src, { waitUntil: 'load', timeout: 60000 });
  await page.evaluate(() => document.fonts && document.fonts.ready);
  await page.waitForTimeout(500);
  const fit = await page.evaluate(() => {
    const s = document.querySelector('.sheet');
    return { scrollH: s.scrollHeight, clientH: s.clientHeight, scrollW: s.scrollWidth, clientW: s.clientWidth };
  });
  console.log('sheet fit', JSON.stringify(fit));
  await page.screenshot({ path: pngOut, fullPage: false });
  await page.emulateMedia({ media: 'print' });
  await page.pdf({ path: pdfOut, format: 'A4', printBackground: true, scale: 0.64, margin: { top: 0, right: 0, bottom: 0, left: 0 }, pageRanges: '1' });
  console.log('wrote', pngOut, fs.statSync(pngOut).size, 'bytes');
  console.log('wrote', pdfOut, fs.statSync(pdfOut).size, 'bytes');
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
