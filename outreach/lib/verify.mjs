import zlib from "node:zlib";
import { normalizeEmail } from "./util.mjs";
import { altEmails } from "./lists.mjs";

const UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36";

function pdfText(buf) {
  const raw = buf.toString("latin1");
  const chunks = [raw];
  for (const m of raw.matchAll(/stream\r?\n([\s\S]*?)\r?\nendstream/g)) {
    const stream = Buffer.from(m[1], "latin1");
    for (const fn of [zlib.inflateSync, zlib.inflateRawSync]) {
      try { chunks.push(fn(stream).toString("latin1")); break; } catch { /* not zlib */ }
    }
  }
  return chunks.join("\n");
}

export async function fetchSource(url) {
  try {
    const res = await fetch(url, {
      redirect: "follow",
      headers: {
        "User-Agent": UA,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
      },
      signal: AbortSignal.timeout(25000),
    });
    const buf = Buffer.from(await res.arrayBuffer());
    const isPdf = buf.subarray(0, 5).toString("latin1") === "%PDF-" || /\.pdf(\?|$)/i.test(url);
    return {
      status: res.status,
      finalUrl: res.url || url,
      body: isPdf ? pdfText(buf) : buf.toString("utf8"),
      isPdf,
    };
  } catch (e) {
    return { status: 0, finalUrl: url, body: "", isPdf: false, error: String(e?.message || e) };
  }
}

function cfDecode(hex) {
  try {
    const bytes = Buffer.from(hex, "hex");
    const key = bytes[0];
    return [...bytes.subarray(1)].map((b) => String.fromCharCode(b ^ key)).join("");
  } catch {
    return "";
  }
}

function decodeEntity(entity, code) {
  return Number.isInteger(code) && code > 0 && code <= 0x10ffff ? String.fromCodePoint(code) : entity;
}

export function decodePage(body) {
  let b = String(body || "");
  b = b
    // HTML numeric entities for every character, e.g. &#105; or &#x69; (used for mailto links).
    .replace(/&#x([0-9a-f]{1,6});/gi, (m, hex) => decodeEntity(m, parseInt(hex, 16)))
    .replace(/&#(\d{1,7});/g, (m, dec) => decodeEntity(m, Number(dec)))
    .replace(/\\u0040/gi, "@")
    .replace(/%40/g, "@")
    .replace(/\[\s*at\s*\]|\(\s*at\s*\)|_at_/gi, "@")
    .replace(/\s*(?:\[\s*dot\s*\]|\(\s*dot\s*\)|\s+dot\s+)\s*/gi, ".")
    .replace(/[ \t]*@[ \t]*/g, "@");
  const extras = [];
  for (const m of b.matchAll(/data-cfemail="([0-9a-fA-F]+)"/g)) extras.push(cfDecode(m[1]));
  for (const m of b.matchAll(/email-protection#([0-9a-fA-F]+)/g)) extras.push(cfDecode(m[1]));
  return b + "\n" + extras.join("\n");
}

export function pageHasEmail(page, email) {
  const addr = normalizeEmail(email);
  if (!addr) return false;
  const decoded = decodePage(page.body).toLowerCase();
  if (decoded.includes(addr)) return true;
  const encoded = encodeURIComponent(addr).toLowerCase();
  return decoded.includes(encoded);
}

async function mapLimit(items, limit, fn) {
  const out = new Array(items.length);
  let next = 0;
  const workers = Array.from({ length: Math.min(limit, items.length) }, async () => {
    while (next < items.length) {
      const i = next++;
      out[i] = await fn(items[i], i);
    }
  });
  await Promise.all(workers);
  return out;
}

// Live re-check of source pages. Only a reachable page (HTTP 200) without the
// email counts as "not_found". Blocked, rate-limited, missing pages and PDFs are
// reported for manual review instead of failing.
export async function liveVerifyLists(lists) {
  const jobs = [];
  for (const seg of ["A", "B", "C"]) {
    for (const row of lists[seg].rows) {
      if (row.email) {
        jobs.push({ seg, company: row.company, kind: "email", email: row.email, url: row.source_page });
        for (const a of altEmails(row)) {
          jobs.push({ seg, company: row.company, kind: "alt", email: a, url: row.source_page, alternateUrl: row.contact_page });
        }
      } else {
        jobs.push({ seg, company: row.company, kind: "form", email: null, url: row.contact_form_url || row.source_page });
      }
    }
  }
  const cache = new Map();
  const getPage = async (url) => {
    if (!cache.has(url)) cache.set(url, await fetchSource(url));
    return cache.get(url);
  };
  const results = await mapLimit(jobs, 5, async (job) => {
    const page = await getPage(job.url);
    if (!job.email) {
      const ok = page.status >= 200 && page.status < 400;
      const blocked = [401, 403, 405, 429].includes(page.status) || page.status >= 500 || page.status === 0;
      return { ...job, status: page.status, result: ok ? "found" : blocked ? "blocked" : "page_missing", isPdf: page.isPdf };
    }
    if (page.status === 200 && pageHasEmail(page, job.email)) {
      return { ...job, status: page.status, result: "found", isPdf: page.isPdf };
    }
    if (job.alternateUrl && job.alternateUrl !== job.url) {
      const altPage = await getPage(job.alternateUrl);
      if (altPage.status === 200 && pageHasEmail(altPage, job.email)) {
        return { ...job, status: altPage.status, url: job.alternateUrl, result: "found", isPdf: altPage.isPdf };
      }
    }
    let result;
    if (page.status === 200) result = page.isPdf ? "pdf_unconfirmed" : "not_found";
    else if (page.status === 404 || page.status === 410) result = "page_missing";
    else result = "blocked";
    return { ...job, status: page.status, result, isPdf: page.isPdf };
  });
  const summary = { found: 0, not_found: 0, blocked: 0, page_missing: 0, pdf_unconfirmed: 0 };
  for (const r of results) {
    if (r.kind === "alt" || (r.kind === "form" && r.result === "found")) continue;
    if (r.kind === "form") {
      if (r.result === "page_missing") summary.page_missing++;
      else if (r.result === "blocked") summary.blocked++;
      continue;
    }
    summary[r.result] = (summary[r.result] || 0) + 1;
  }
  return { results, summary };
}

