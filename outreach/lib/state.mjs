import path from "node:path";
import {
  readJson, writeJsonAtomic, readJsonl, appendJsonl, normalizeEmail, pacificDate,
} from "./util.mjs";

export function statePaths(root) {
  const dir = path.join(root, "state");
  return {
    dir,
    suppressions: path.join(dir, "suppressions.json"),
    priorContacts: path.join(dir, "prior-contacts.json"),
    log: path.join(dir, "log.jsonl"),
    drafts: path.join(dir, "drafts.json"),
  };
}

export async function loadState(root) {
  const paths = statePaths(root);
  const suppressions = await readJson(paths.suppressions, { updatedAt: null, entries: [] });
  if (!Array.isArray(suppressions.entries)) suppressions.entries = [];
  const priorContacts = await readJson(paths.priorContacts, { date: null, contacts: [], recontactAllowed: [] });
  if (!Array.isArray(priorContacts.contacts)) priorContacts.contacts = [];
  if (!Array.isArray(priorContacts.recontactAllowed)) priorContacts.recontactAllowed = [];
  const drafts = await readJson(paths.drafts, { review: {}, prepared: [], approval: null });
  if (!drafts.review || typeof drafts.review !== "object") drafts.review = {};
  if (!Array.isArray(drafts.prepared)) drafts.prepared = [];
  if (!("approval" in drafts)) drafts.approval = null;
  const log = await readJsonl(paths.log);
  return { root, paths, suppressions, priorContacts, drafts, log };
}

export async function saveSuppressions(state) {
  state.suppressions.updatedAt = pacificDate();
  await writeJsonAtomic(state.paths.suppressions, state.suppressions);
}

export async function saveDrafts(state) {
  await writeJsonAtomic(state.paths.drafts, state.drafts);
}

// Appends one event to state/log.jsonl and to the in-memory log.
export async function logEvent(state, event, { persist = true } = {}) {
  state.log.push(event);
  if (persist) await appendJsonl(state.paths.log, event);
  return event;
}

export function suppressedEmails(state) {
  return new Set((state.suppressions.entries || []).map((e) => normalizeEmail(e.email)));
}

// Adds an address to the suppression list. Returns true when it was new.
export function addSuppression(state, { email, domain, company, reason, date, source }) {
  const addr = normalizeEmail(email);
  if (!addr) return false;
  if ((state.suppressions.entries || []).some((x) => normalizeEmail(x.email) === addr)) return false;
  state.suppressions.entries.push({
    email: addr,
    domain: domain || addr.split("@")[1] || "",
    company: company || "",
    reason: reason || "Bounced or undeliverable",
    date: date || pacificDate(),
    source: source || "bounce report",
  });
  return true;
}
