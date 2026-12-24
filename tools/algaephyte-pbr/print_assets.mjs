// Build the PBR-1 fact sheet PDF and the 1200x630 social card with headless Chrome.
// Usage: node tools/algaephyte-pbr/print_assets.mjs
// Requires the Chrome + shared-library paths recorded in this workspace's tool folder.
import puppeteer from "puppeteer-core";
import { stat, readFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "../..");
const exe = "/tmp/algaephyte-tools/chrome/chrome-headless-shell/linux-159.0.8154.112/chrome-headless-shell-linux64/chrome-headless-shell";

const libs = [
  "/tmp/algaephyte-tools/syslibs/usr/lib/x86_64-linux-gnu",
  "/tmp/algaephyte-tools/syslibs/lib/x86_64-linux-gnu",
  "/tmp/algaephyte-tools/syslibs/usr/lib/x86_64-linux-gnu/nss",
].join(":");
process.env.LD_LIBRARY_PATH = `${libs}:${process.env.LD_LIBRARY_PATH || ""}`;
process.env.FONTCONFIG_FILE = "/tmp/algaephyte-tools/fonts-conf/fonts.conf";
process.env.XDG_CACHE_HOME = "/tmp/algaephyte-tools/cache";

const browser = await puppeteer.launch({
  executablePath: exe,
  headless: "shell",
  env: process.env,
  args: ["--no-sandbox", "--disable-setuid-sandbox", "--use-gl=angle", "--use-angle=swiftshader",
    "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--disable-dev-shm-usage", "--hide-scrollbars",
    "--allow-file-access-from-files", "--font-render-hinting=none"],
});

async function load(page, file) {
  await page.goto(pathToFileURL(path.join(here, file)).href, { waitUntil: "networkidle0", timeout: 90000 });
  await page.evaluate(async () => {
    if (document.fonts && document.fonts.ready) await document.fonts.ready;
    await Promise.all(Array.from(document.images).map((img) => (img.complete ? Promise.resolve() : new Promise((res) => { img.onload = img.onerror = res; }))));
  });
  await new Promise((r) => setTimeout(r, 600));
}

// ---------- fact sheet PDF ----------
const pdfPage = await browser.newPage();
await pdfPage.setViewport({ width: 794, height: 1123, deviceScaleFactor: 1 });
const pdfLogs = [];
pdfPage.on("pageerror", (e) => pdfLogs.push("[pageerror] " + e.message));
pdfPage.on("requestfailed", (r) => pdfLogs.push("[requestfailed] " + r.url()));
await load(pdfPage, "fact-sheet.print.html");
const checks = await pdfPage.evaluate(() => ({
  fonts: Array.from(document.fonts).filter((f) => f.status === "loaded").map((f) => `${f.family} ${f.weight}`).slice(0, 10),
  images: Array.from(document.images).map((i) => ({ src: i.currentSrc.split("/").pop(), ok: i.complete && i.naturalWidth > 0, w: i.naturalWidth, h: i.naturalHeight })),
  pages: Array.from(document.querySelectorAll(".page")).map((p) => ({ h: p.getBoundingClientRect().height, scrollH: p.scrollHeight })),
}));
console.log("PRINT CHECK", JSON.stringify(checks));
const pdfOut = path.join(root, "assets/algaephyte-pbr/algaephyte-pbr-1-fact-sheet.pdf");
await pdfPage.pdf({ path: pdfOut, format: "A4", printBackground: true, preferCSSPageSize: true, margin: { top: 0, right: 0, bottom: 0, left: 0 } });
const pdfBytes = await readFile(pdfOut);
const pageCount = (pdfBytes.toString("latin1").match(/\/Type\s*\/Page[^s]/g) || []).length;
console.log(`PDF: ${pdfOut} (${(pdfBytes.length / 1024).toFixed(0)} KB, ${pageCount} pages)`);
if (pdfLogs.length) console.log("PDF logs:", pdfLogs.join("\n"));

// ---------- social card ----------
const ogPage = await browser.newPage();
await ogPage.setViewport({ width: 1200, height: 630, deviceScaleFactor: 1 });
await load(ogPage, "og.html");
const ogOut = path.join(root, "assets/algaephyte-pbr/pbr-1-og.jpg");
await ogPage.screenshot({ path: ogOut, type: "jpeg", quality: 90 });
console.log(`OG: ${ogOut} (${((await stat(ogOut)).size / 1024).toFixed(0)} KB)`);

await browser.close();
