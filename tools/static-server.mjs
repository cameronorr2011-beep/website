import http from "node:http";
import { createReadStream, existsSync, statSync } from "node:fs";
import { stat } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const HOST = process.env.HOST || "127.0.0.1";
const PORT = Number(process.env.PORT || 8080);
const TYPES = new Map([
  [".html", "text/html; charset=utf-8"], [".css", "text/css; charset=utf-8"],
  [".js", "text/javascript; charset=utf-8"], [".mjs", "text/javascript; charset=utf-8"],
  [".json", "application/json; charset=utf-8"], [".svg", "image/svg+xml"],
  [".jpg", "image/jpeg"], [".jpeg", "image/jpeg"], [".png", "image/png"],
  [".webp", "image/webp"],   [".txt", "text/plain; charset=utf-8"],
  [".xml", "application/xml; charset=utf-8"],
  [".woff2", "font/woff2"],
  [".markdown", "text/markdown; charset=utf-8"],
  [".md", "text/markdown; charset=utf-8"],
  [".glb", "model/gltf-binary"], [".gltf", "model/gltf+json"],
  [".pdf", "application/pdf"], [".csv", "text/csv; charset=utf-8"],
  [".ipynb", "application/x-ipynb+json"], [".blend", "application/octet-stream"],
  [".mp4", "video/mp4"], [".webm", "video/webm"],
]);

// Directory routes that the arcade serves from root paths while live.
const ARCADE_ROUTE = /^\/((?:games|category|game-guides)\/[a-z0-9-]+|game-guides|categories|search|favorites|recently-played|arcade-about|arcade-privacy|arcade-terms|backup)(\/?)$/;

function safePath(pathname) {
  const blocked = /^(?:\/(?:server|tools|docs|sections|apps|node_modules|\.git|culturetrace)(?:\/|$)|(?:\/\.(?!well-known\/))|\/(?:\.env|\.gitignore|\.gitattributes)(?:$|\/))/i;
  if (blocked.test(pathname)) return null;
  const relative = pathname.replace(/^\/+/, "");
  const candidate = path.resolve(ROOT, relative);
  if (candidate !== ROOT && !candidate.startsWith(`${ROOT}${path.sep}`)) return null;
  return candidate;
}

async function resolveFile(candidate) {
  if (!candidate) return null;
  try {
    const info = await stat(candidate);
    if (info.isFile()) return candidate;
    if (info.isDirectory()) return resolveFile(path.join(candidate, "index.html"));
  } catch {}
  return path.extname(candidate) ? null : resolveFile(`${candidate}.html`);
}

// Emulates the FizzArcade block in .htaccess so local QA, axe and Lighthouse
// see the same routes as Hostinger: flag present -> arcade at "/", old
// homepage at /homepage; flag absent -> "/" is index.html and /homepage 301s
// to "/". The arcade's physical /arcade directory is never public.
function mapRequest(requestUrl) {
  const url = new URL(requestUrl || "/", "http://localhost");
  const pathname = decodeURIComponent(url.pathname);
  const live = existsSync(path.join(ROOT, ".arcade-live"));
  if (live) {
    if (pathname === "/") return { file: path.join(ROOT, "arcade", "index.html") };
    const route = pathname.match(ARCADE_ROUTE);
    if (route) {
      if (!route[2]) return { redirect: `${pathname}/` };
      return { file: path.join(ROOT, "arcade", ...route[1].split("/"), "index.html") };
    }
    if (pathname.startsWith("/arcade-assets/")) {
      const assetsRoot = path.join(ROOT, "arcade", "assets");
      const asset = path.resolve(assetsRoot, pathname.slice("/arcade-assets/".length));
      let isFile = false;
      try { isFile = statSync(asset).isFile(); } catch { /* missing */ }
      if (!asset.startsWith(`${assetsRoot}${path.sep}`) || !isFile) return { notFound: true };
      return { file: asset };
    }
    if (pathname === "/arcade-sitemap.xml") return { file: path.join(ROOT, "arcade", "sitemap.xml") };
    if (pathname === "/arcade-build.txt") return { file: path.join(ROOT, "arcade", "arcade-build.txt") };
    if (/^\/arcade(?:\/|$)/.test(pathname)) return { notFound: true };
    return { file: safePath(pathname) };
  }
  if (/^\/homepage(?:\/|\.html)?$/.test(pathname)) return { redirect: "/" };
  if (/^\/arcade(?:\/|$)/.test(pathname)) return { notFound: true };
  return { file: safePath(pathname) };
}

const server = http.createServer(async (request, response) => {
  try {
    const target = mapRequest(request.url);
    if (target.redirect) {
      response.writeHead(301, { Location: target.redirect });
      response.end();
      return;
    }
    const file = target.notFound ? null : await resolveFile(target.file);
    if (!file) { response.writeHead(404); response.end("Not found\n"); return; }
    const contentType = TYPES.get(path.extname(file).toLowerCase()) || "application/octet-stream";
    const size = (await stat(file)).size;
    const headers = { "Content-Type": contentType, "Accept-Ranges": "bytes", "X-Content-Type-Options": "nosniff" };
    // Byte ranges let the browser seek inside the 24 s film and its WebM/MP4 sources.
    const range = typeof request.headers.range === "string" ? /^bytes=(\d*)-(\d*)$/.exec(request.headers.range.trim()) : null;
    if (range && (range[1] || range[2])) {
      let start = range[1] ? Number(range[1]) : Math.max(0, size - Number(range[2]));
      let end = range[1] && range[2] ? Math.min(Number(range[2]), size - 1) : size - 1;
      if (!range[1] && range[2]) end = size - 1;
      if (Number.isNaN(start) || Number.isNaN(end) || start > end || start >= size) {
        response.writeHead(416, { "Content-Range": `bytes */${size}` });
        response.end();
        return;
      }
      response.writeHead(206, { ...headers, "Content-Range": `bytes ${start}-${end}/${size}`, "Content-Length": end - start + 1 });
      if (request.method === "HEAD") { response.end(); return; }
      createReadStream(file, { start, end }).on("error", () => response.destroy()).pipe(response);
      return;
    }
    response.writeHead(200, { ...headers, "Content-Length": size });
    if (request.method === "HEAD") { response.end(); return; }
    createReadStream(file).on("error", () => response.destroy()).pipe(response);
  } catch {
    response.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
    response.end("Not found\n");
  }
});

server.listen(PORT, HOST, () => console.log(`Orr Biologicals static site at http://${HOST}:${PORT}`));
