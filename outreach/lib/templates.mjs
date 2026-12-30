import fs from "node:fs/promises";
import { wordCount } from "./util.mjs";

export const TEMPLATE_FIELDS = ["Company", "Detail"];

export function parseTemplate(text) {
  const norm = String(text ?? "").replace(/^\uFEFF/, "").replace(/\r\n/g, "\n");
  const lines = norm.split("\n");
  if (!/^Subject:\s*/i.test(lines[0] || "")) {
    throw new Error("Template error: the first line must start with 'Subject:'");
  }
  const subject = lines[0].replace(/^Subject:\s*/i, "").trim();
  const body = lines.slice(1).join("\n").replace(/^\n+/, "").replace(/\s+$/, "") + "\n";
  return { subject, body };
}

export async function loadTemplate(file) {
  return parseTemplate(await fs.readFile(file, "utf8"));
}

export function templateText(tpl) {
  return `Subject: ${tpl.subject}\n\n${tpl.body}`;
}

export function placeholdersIn(text) {
  const found = new Set();
  for (const m of String(text ?? "").matchAll(/\{\{\s*([A-Za-z0-9_]+)\s*\}\}/g)) {
    found.add(m[1].toLowerCase());
  }
  return found;
}

// Every URL or bare domain in a piece of text. Used to enforce the "one link" rule.
export function findLinks(text) {
  const re = /(?:https?:\/\/[^\s)]+|www\.[^\s)]+|\b[a-z0-9][a-z0-9-]*(?:\.[a-z0-9-]+)*\.(?:com|org|net|app|io|dev|co|ai)\b)/gi;
  return [...String(text ?? "").matchAll(re)].map((m) => m[0].replace(/[.,;:]+$/, ""));
}

export function validateTemplate(tpl, opts = {}) {
  const linkHost = opts.linkHost || "orrbiologicals.com";
  const errors = [];
  const warnings = [];

  if (!tpl.subject) errors.push("Subject is empty.");
  if (tpl.subject.length > 100) errors.push("Subject is longer than 100 characters.");
  if (/\{\{/.test(tpl.subject)) errors.push("Subject must not contain merge fields.");

  const fields = placeholdersIn(tpl.body);
  for (const f of fields) {
    if (!TEMPLATE_FIELDS.map((x) => x.toLowerCase()).includes(f)) {
      errors.push(`Unknown merge field {{${f}}}. Allowed: {{Company}}, {{Detail}}.`);
    }
  }
  for (const f of TEMPLATE_FIELDS) {
    if (!fields.has(f.toLowerCase())) errors.push(`Template does not use {{${f}}}.`);
  }

  const expectedEnd = `Cameron Orr\nVista, California\n${linkHost}`;
  if (!tpl.body.trimEnd().endsWith(expectedEnd)) {
    errors.push(`Signature must end with: Cameron Orr / Vista, California / ${linkHost}`);
  }

  const links = findLinks(tpl.body);
  if (links.length !== 1) {
    errors.push(`Body must contain exactly one link, found ${links.length}: ${links.join(", ") || "(none)"}`);
  } else if (links[0].toLowerCase().replace(/^www\./, "") !== linkHost.toLowerCase()) {
    errors.push(`The only link must be ${linkHost}, found ${links[0]}`);
  }

  const offersPhotos = /\b(?:send|share)\b[^.\n]*\b(?:photos|pictures)\b/i.test(tpl.body);
  const offersDetails = /\b(?:send|share)\b[^.\n]*\b(?:details|brief|lesson plans|wiring diagrams)\b/i.test(tpl.body);
  if (!offersPhotos && !offersDetails) {
    errors.push("Template must include a line offering to send photos or details.");
  }

  const words = wordCount(tpl.body);
  if (words > 260) errors.push(`Body is ${words} words; keep it under 260.`);
  if (words < 60) warnings.push(`Body is only ${words} words.`);

  const longLine = tpl.body.split("\n").find((l) => l.length > 900);
  if (longLine) errors.push("Body has a line longer than 900 characters.");

  return { ok: errors.length === 0, errors, warnings, words, links };
}

export function renderTemplate(tpl, vars = {}) {
  const company = String(vars.company ?? "").trim();
  const detail = String(vars.detail ?? "").trim();
  if (!company) throw new Error("renderTemplate: company is required");
  if (!detail) throw new Error("renderTemplate: detail is required");
  if (/\{\{|\}\}/.test(company) || /\{\{|\}\}/.test(detail)) {
    throw new Error("renderTemplate: values must not contain template braces");
  }
  const fill = (text) =>
    text
      .replace(/\{\{\s*company\s*\}\}/gi, company)
      .replace(/\{\{\s*detail\s*\}\}/gi, detail);
  const subject = fill(tpl.subject);
  const body = fill(tpl.body);
  if (/\{\{[^}]*\}\}/.test(subject + body)) {
    throw new Error("renderTemplate: unresolved merge field remains");
  }
  return { subject, body };
}

// The approval-copy message shown to Cameron as a Gmail draft: exact template
// wording plus a short note saying what the merge fields will contain.
export function buildReviewMessage({ segment, segName, tpl, exampleCompany, exampleDetail, approvalNote }) {
  const subject = `Approval needed: Segment ${segment} letter (${segName})`;
  const body = [
    approvalNote,
    "",
    "Merge fields: {{Company}} = the company name. {{Detail}} = one true sentence about that company.",
    exampleCompany && exampleDetail ? `Example: {{Company}} = "${exampleCompany}", {{Detail}} = "${exampleDetail}"` : null,
    "",
    `----- LETTER TEMPLATE — Segment ${segment}: ${segName} -----`,
    "",
    `Subject: ${tpl.subject}`,
    "",
    tpl.body.trimEnd(),
    "",
  ].filter((l) => l !== null).join("\n");
  return { subject, body };
}
