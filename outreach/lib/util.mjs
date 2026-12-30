import fs from "node:fs/promises";
import path from "node:path";
import crypto from "node:crypto";

export function normalizeEmail(v) {
  return String(v ?? "").trim().toLowerCase();
}

export function emailDomain(v) {
  const e = normalizeEmail(v);
  const i = e.lastIndexOf("@");
  return i < 0 ? "" : e.slice(i + 1);
}

export function normalizeDomain(url) {
  let s = String(url ?? "").trim().toLowerCase();
  s = s.replace(/^[a-z][a-z0-9+.-]*:\/\//, "");
  s = s.split(/[/?#]/)[0];
  s = s.replace(/^www\./, "");
  s = s.replace(/:\d+$/, "");
  return s;
}

export function domainMatches(domain, parent) {
  const d = String(domain || "").toLowerCase();
  const p = String(parent || "").toLowerCase();
  return Boolean(d && p) && (d === p || d.endsWith("." + p));
}

const LEGAL_WORDS = new Set([
  "inc", "incorporated", "llc", "ltd", "limited", "corp", "corporation", "co", "company",
  "gmbh", "bv", "b", "v", "as", "a", "s", "oy", "srl", "spa", "sa", "ag", "kk", "pte",
  "plc", "group", "holdings", "the",
]);

export function normalizeCompany(name) {
  let s = String(name ?? "").toLowerCase();
  s = s.replace(/\([^)]*\)/g, " ");
  s = s.replace(/['\u2019]/g, "");
  s = s.replace(/&/g, " and ");
  s = s.replace(/[^a-z0-9]+/g, " ");
  const tokens = s.split(/\s+/).filter(Boolean).filter((t) => !LEGAL_WORDS.has(t));
  return tokens.join(" ") || s.trim();
}

export function isEmail(v) {
  const s = String(v ?? "").trim();
  if (!s || /\s/.test(s)) return false;
  return /^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$/.test(s);
}

export function isHttpUrl(v) {
  try {
    const u = new URL(String(v));
    return u.protocol === "http:" || u.protocol === "https:";
  } catch {
    return false;
  }
}

export function escapeRegExp(s) {
  return String(s).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

export function wordCount(s) {
  return String(s ?? "").trim().split(/\s+/).filter(Boolean).length;
}

export async function readJson(file, fallback) {
  try {
    return JSON.parse(await fs.readFile(file, "utf8"));
  } catch (e) {
    if (e.code === "ENOENT") return fallback;
    throw e;
  }
}

export async function writeJsonAtomic(file, data) {
  await fs.mkdir(path.dirname(file), { recursive: true });
  const tmp = `${file}.tmp-${process.pid}-${Date.now()}`;
  await fs.writeFile(tmp, JSON.stringify(data, null, 2) + "\n", "utf8");
  await fs.rename(tmp, file);
}

export async function readJsonl(file) {
  try {
    const text = await fs.readFile(file, "utf8");
    return text.split(/\r?\n/).filter((l) => l.trim()).map((l) => JSON.parse(l));
  } catch (e) {
    if (e.code === "ENOENT") return [];
    throw e;
  }
}

export async function appendJsonl(file, obj) {
  await fs.mkdir(path.dirname(file), { recursive: true });
  await fs.appendFile(file, JSON.stringify(obj) + "\n", "utf8");
}

export function newAttemptId(now = new Date()) {
  const stamp = now.toISOString().replace(/[-:.TZ]/g, "");
  return `a${stamp}-${crypto.randomBytes(3).toString("hex")}`;
}

const PACIFIC = "America/Los_Angeles";

export function pacificDate(now = new Date()) {
  return new Intl.DateTimeFormat("en-CA", {
    timeZone: PACIFIC, year: "numeric", month: "2-digit", day: "2-digit",
  }).format(now);
}

export function pacificTimeCompact(now = new Date()) {
  return new Intl.DateTimeFormat("en-GB", {
    timeZone: PACIFIC, hour: "2-digit", minute: "2-digit", second: "2-digit", hour12: false,
  }).format(now).replace(/:/g, "");
}

export function pacificDateTime(now = new Date()) {
  return new Intl.DateTimeFormat("en-US", {
    timeZone: PACIFIC, year: "numeric", month: "short", day: "2-digit",
    hour: "2-digit", minute: "2-digit", hour12: false,
  }).format(now) + " PT";
}

export function truncate(s, n = 80) {
  const str = String(s ?? "");
  return str.length > n ? str.slice(0, n - 1) + "…" : str;
}
