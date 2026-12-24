// Dev QA helper: screenshots + console capture for /algaephyte/pbr/.
// Usage: node tools/algaephyte-pbr/screens.mjs [baseUrl] [outDir]
import puppeteer from "puppeteer-core";
import { mkdir } from "node:fs/promises";

const base = process.argv[2] || "http://127.0.0.1:8090/algaephyte/pbr/";
const out = process.argv[3] || "/tmp/algaephyte-tools/shots";
const exe = "/tmp/algaephyte-tools/chrome/chrome-headless-shell/linux-159.0.8154.112/chrome-headless-shell-linux64/chrome-headless-shell";
await mkdir(out, { recursive: true });

const browser = await puppeteer.launch({
  executablePath: exe,
  headless: "shell",
  args: ["--no-sandbox", "--disable-setuid-sandbox", "--use-gl=angle", "--use-angle=swiftshader",
    "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--disable-dev-shm-usage", "--hide-scrollbars"],
});
const page = await browser.newPage();
const logs = [];
page.on("console", (m) => logs.push(`[${m.type()}] ${m.text()}`));
page.on("pageerror", (e) => logs.push(`[pageerror] ${e.message}`));
page.on("requestfailed", (r) => logs.push(`[requestfailed] ${r.url()} ${r.failure()?.errorText}`));
await page.setViewport({ width: 1440, height: 1000, deviceScaleFactor: 1 });
await page.goto(base, { waitUntil: "networkidle2", timeout: 60000 });
await page.addStyleTag({ content: "html{scroll-behavior:auto!important}" });
await new Promise((r) => setTimeout(r, 1200));
// Dismiss the cookie notice (same choice as clicking Reject) so it does not cover screenshots.
await page.evaluate(() => {
  const b = Array.from(document.querySelectorAll("button")).find((x) => x.textContent.trim().toLowerCase() === "reject");
  if (b) b.click();
});
await new Promise((r) => setTimeout(r, 2500));
try {
  await page.waitForFunction("window.__pbr1 && (window.__pbr1.ready === true || window.__pbr1.error)", { timeout: 20000 });
} catch (e) { logs.push("[wait] viewer timeout"); }
const state = await page.evaluate(() => ({
  pbr1: window.__pbr1 || null,
  title: document.title,
  viewerStatus: document.getElementById("viewerStatus")?.textContent,
  bodyScroll: document.body.scrollHeight,
  overflowX: document.documentElement.scrollWidth > document.documentElement.clientWidth,
}));
console.log(JSON.stringify(state, null, 2));

async function shot(name, selector, pad = 24) {
  const el = selector ? await page.$(selector) : null;
  if (el) {
    await el.evaluate((node) => node.scrollIntoView({ block: "start" }));
    await new Promise((r) => setTimeout(r, 650));
    // Load lazy images that sit below the viewport so clipped section shots show them.
    await page.evaluate(async () => {
      document.querySelectorAll('img[loading="lazy"]').forEach((img) => { img.loading = "eager"; });
      await Promise.all(Array.from(document.images).map((img) => (img.complete && img.naturalWidth ? 0 : new Promise((res) => { img.onload = img.onerror = res; }))));
    });
    await new Promise((r) => setTimeout(r, 300));
    const box = await el.boundingBox();
    if (box) {
      await page.screenshot({ path: `${out}/${name}.png`, clip: { x: Math.max(0, box.x - pad), y: Math.max(0, box.y - pad + await page.evaluate(() => window.scrollY)), width: Math.min(1440, box.width + pad * 2), height: Math.min(box.height + pad * 2, 2400) } });
      return;
    }
  }
  await page.screenshot({ path: `${out}/${name}.png` });
}
await page.screenshot({ path: `${out}/01-hero.png` });
await shot("02-model", "#model");
await page.evaluate(() => document.getElementById("viewerStage")?.scrollIntoView({ block: "center" }));
await new Promise((r) => setTimeout(r, 900));
await page.screenshot({ path: `${out}/03-viewer.png` });
// Toggle cutaway + a camera preset
try {
  await page.click("#viewCutaway");
  await page.evaluate(() => window.__pbr1?.stage("core"));
  await new Promise((r) => setTimeout(r, 1400));
  await page.screenshot({ path: `${out}/04-viewer-cutaway.png` });
  await page.click("#viewCutaway");
  await page.evaluate(() => window.__pbr1?.stage("hero"));
} catch (e) { logs.push("[cutaway] " + e.message); }
await shot("05-light", "#light");
await shot("06-systems", "#systems");
await shot("07-twin", "#twin");
await shot("08-federated", "#federated");
await shot("09-moat", "#moat");
await shot("10-parts", "#parts");
await shot("11-factsheet", "#fact-sheet");
await shot("12-tests", "#tests");
await shot("13-sources", "#sources");

// Mobile pass
await page.setViewport({ width: 390, height: 844, deviceScaleFactor: 1 });
await page.goto(base, { waitUntil: "networkidle2", timeout: 60000 });
await page.addStyleTag({ content: "html{scroll-behavior:auto!important}" });
await new Promise((r) => setTimeout(r, 900));
await page.evaluate(() => {
  const b = Array.from(document.querySelectorAll("button")).find((x) => x.textContent.trim().toLowerCase() === "reject");
  if (b) b.click();
});
await new Promise((r) => setTimeout(r, 1800));
const mobile = await page.evaluate(() => ({
  overflowX: document.documentElement.scrollWidth > document.documentElement.clientWidth,
  scrollW: document.documentElement.scrollWidth,
  clientW: document.documentElement.clientWidth,
}));
console.log("MOBILE", JSON.stringify(mobile));
await page.screenshot({ path: `${out}/20-mobile-hero.png` });
await page.evaluate(() => document.getElementById("light")?.scrollIntoView({ block: "start" }));
await new Promise((r) => setTimeout(r, 800));
await page.screenshot({ path: `${out}/21-mobile-light.png` });
await page.evaluate(() => document.getElementById("model")?.scrollIntoView({ block: "start" }));
await new Promise((r) => setTimeout(r, 800));
await page.screenshot({ path: `${out}/22-mobile-model.png` });
await page.evaluate(() => document.getElementById("fact-sheet")?.scrollIntoView({ block: "start" }));
await new Promise((r) => setTimeout(r, 500));
await page.screenshot({ path: `${out}/23-mobile-factsheet.png` });

console.log("LOGS\n" + logs.join("\n"));
await browser.close();
