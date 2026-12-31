import fs from "node:fs/promises";
import path from "node:path";
import { parseCsvObjects } from "./csv.mjs";
import {
  normalizeEmail, emailDomain, normalizeDomain, domainMatches, normalizeCompany,
  isEmail, isHttpUrl, wordCount,
} from "./util.mjs";

export const SEGMENTS = ["A", "B", "C"];

export const LIST_COLUMNS = [
  "company", "website", "segment", "category", "email", "alt_emails",
  "contact_form_url", "contact_page", "source_page", "detail",
  "verification", "checked_on", "notes",
];

export const VERIFICATION_VALUES = new Set([
  "verified_on_source", "verified_public_record", "cameron_confirmed", "manual_form_only",
]);

export function altEmails(row) {
  return String(row.alt_emails || "")
    .split(/[;\n]/)
    .map((s) => normalizeEmail(s))
    .filter(Boolean);
}

export function allRowEmails(row) {
  return [normalizeEmail(row.email), ...altEmails(row)].filter(Boolean);
}

export async function loadLists(root, config) {
  const out = {};
  for (const seg of SEGMENTS) {
    const def = config.segments[seg];
    const file = path.join(root, def.list);
    const text = await fs.readFile(file, "utf8");
    const { headers, rows } = parseCsvObjects(text);
    rows.forEach((r, i) => {
      r.__line = i + 2;
      r.__segment = seg;
      r.website = String(r.website || "").trim();
      r.domain = normalizeDomain(r.website);
      r.email = normalizeEmail(r.email);
      r.alt_emails = String(r.alt_emails || "").trim();
      r.contact_form_url = String(r.contact_form_url || "").trim();
      r.contact_page = String(r.contact_page || "").trim();
      r.source_page = String(r.source_page || "").trim();
      r.company = String(r.company || "").trim();
      r.detail = String(r.detail || "").trim();
      r.companyKey = r.domain || normalizeCompany(r.company);
    });
    out[seg] = { headers, rows, def };
  }
  return out;
}

export function validateLists(lists, { suppressions, priorContacts } = {}) {
  const errors = [];
  const warnings = [];
  const suppressed = new Set((suppressions?.entries || []).map((e) => normalizeEmail(e.email)));
  const priorByDomain = priorContacts?.contacts || [];
  const recontactAllowed = priorContacts?.recontactAllowed || [];

  const seenDomains = new Map();
  const seenNames = new Map();
  const seenEmails = new Map();
  const stats = {};

  for (const seg of SEGMENTS) {
    const { headers, rows } = lists[seg];
    if (headers.join(",") !== LIST_COLUMNS.join(",")) {
      errors.push(`Segment ${seg}: columns do not match the expected layout.`);
    }
    const s = { rows: rows.length, verifiedEmails: 0, manualOnly: 0, priorContactsSkipped: 0 };
    for (const r of rows) {
      const where = `Segment ${seg} line ${r.__line} (${r.company || "no name"})`;
      for (const req of ["company", "website", "category", "contact_page", "source_page", "detail", "verification", "checked_on"]) {
        if (!r[req]) errors.push(`${where}: missing ${req}.`);
      }
      if (r.segment !== seg) errors.push(`${where}: segment column is "${r.segment}", expected "${seg}".`);
      if (r.website && !isHttpUrl(r.website)) errors.push(`${where}: website is not an http(s) URL.`);
      if (r.contact_page && !isHttpUrl(r.contact_page)) errors.push(`${where}: contact_page is not an http(s) URL.`);
      if (r.source_page && !isHttpUrl(r.source_page)) errors.push(`${where}: source_page is not an http(s) URL.`);
      if (!VERIFICATION_VALUES.has(r.verification)) errors.push(`${where}: unknown verification "${r.verification}".`);
      if (!/^\d{4}-\d{2}-\d{2}$/.test(r.checked_on || "")) errors.push(`${where}: checked_on must be YYYY-MM-DD.`);

      const emails = allRowEmails(r);
      if (r.email && !isEmail(r.email)) errors.push(`${where}: primary email is not a valid address.`);
      for (const a of altEmails(r)) if (!isEmail(a)) errors.push(`${where}: alternate email "${a}" is not valid.`);

      if (r.email) {
        s.verifiedEmails++;
        if (r.verification === "manual_form_only") errors.push(`${where}: has an email but is marked manual_form_only.`);
        const ed = emailDomain(r.email);
        if (!domainMatches(ed, r.domain) && !domainMatches(r.domain, ed)) {
          warnings.push(`${where}: email domain ${ed} differs from website ${r.domain}${r.notes ? " (note present)" : " — add a note"}.`);
        }
      } else {
        s.manualOnly++;
        if (!r.contact_form_url || !isHttpUrl(r.contact_form_url)) errors.push(`${where}: no email, so contact_form_url is required.`);
        if (r.verification !== "manual_form_only") errors.push(`${where}: no email, so verification must be manual_form_only.`);
      }

      if (!r.detail.endsWith(".")) errors.push(`${where}: detail must be a full sentence ending with a period.`);
      if (wordCount(r.detail) > 30) errors.push(`${where}: detail is longer than 30 words.`);
      if (/\{\{|\}\}/.test(r.detail)) errors.push(`${where}: detail must not contain template braces.`);

      for (const e of emails) {
        if (suppressed.has(e)) errors.push(`${where}: ${e} is on the bounce suppression list and must not be in a list.`);
      }
      const nameKey = normalizeCompany(r.company);
      for (const [kind, map, key] of [["domain", seenDomains, r.domain], ["company name", seenNames, nameKey], ...emails.map((e) => ["email", seenEmails, e])]) {
        if (!key) continue;
        if (map.has(key)) errors.push(`${where}: duplicate ${kind} "${key}" (also segment ${map.get(key).seg} line ${map.get(key).line}).`);
        else map.set(key, { seg, line: r.__line });
      }
      if (priorByDomain.some((c) => domainMatches(r.domain, c.domain)) && !recontactAllowed.some((c) => domainMatches(r.domain, c.domain))) {
        s.priorContactsSkipped++;
      }
    }
    stats[seg] = s;
  }

  return { errors, warnings, stats };
}
