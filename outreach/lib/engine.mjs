import fs from "node:fs/promises";
import path from "node:path";
import {
  normalizeEmail, emailDomain, normalizeCompany, isEmail, pacificDate, pacificTimeCompact,
} from "./util.mjs";
import { toCsv, parseCsvObjects } from "./csv.mjs";
import { addSuppression, saveSuppressions, logEvent } from "./state.mjs";
import { altEmails } from "./lists.mjs";

const LIFECYCLE = new Set(["queued_mailmeteor", "mailmeteor_sent", "mailmeteor_failed", "mailmeteor_canceled", "sent"]);
const CONTACTED = new Set(["sent", "queued_mailmeteor", "mailmeteor_sent", "mailmeteor_failed"]);

// ---------- activity derived from the append-only log ----------

export function deriveActivity(log = []) {
  const byId = new Map();
  for (const ev of log) {
    if (!ev || !ev.attemptId) continue;
    let a = byId.get(ev.attemptId);
    if (!a) {
      a = {
        attemptId: ev.attemptId,
        firstTs: ev.ts,
        firstTime: Date.parse(ev.ts),
        types: new Set(),
        lifecycle: null,
        lifecycleTs: null,
        segment: ev.segment || null,
        company: ev.company || "",
        domain: ev.domain || ev.companyKey || null,
        companyKey: ev.companyKey || ev.domain || null,
        email: normalizeEmail(ev.email || ""),
        subject: ev.subject || "",
        detail: ev.detail || "",
        transport: ev.transport || null,
        batchFile: null,
        draftId: ev.draftId || null,
        messageId: null,
      };
      byId.set(ev.attemptId, a);
    }
    a.types.add(ev.type);
    // Quota counts from the first queue/send event of the current (not canceled) lifecycle.
    if (ev.type === "queued_mailmeteor" || ev.type === "sent") {
      if (!a.lifecycle || a.lifecycle === "mailmeteor_canceled" || a.lifecycle === "queued_mailmeteor") a.quotaTs = ev.ts;
    }
    if (LIFECYCLE.has(ev.type)) {
      a.lifecycle = ev.type;
      a.lifecycleTs = ev.ts;
    }
    if (ev.messageId) a.messageId = ev.messageId;
    if (ev.batchFile) a.batchFile = ev.batchFile;
    if (ev.draftId && !a.draftId) a.draftId = ev.draftId;
    for (const k of ["segment", "company", "domain", "companyKey", "subject", "detail", "transport"]) {
      if (!a[k] && ev[k]) a[k] = ev[k];
    }
    if (ev.email && !a.email) a.email = normalizeEmail(ev.email);
  }
  const attempts = [...byId.values()];
  for (const a of attempts) {
    a.quotaTime = Date.parse(a.quotaTs || a.firstTs);
    a.canceled = a.lifecycle === "mailmeteor_canceled";
    a.contacted = !a.canceled && (CONTACTED.has(a.lifecycle) || a.types.has("sent"));
    // Quota follows the current lifecycle. A canceled Mailmeteor queue that is later
    // sent directly through Gmail counts once, as a direct Gmail send.
    a.mailmeteor = ["queued_mailmeteor", "mailmeteor_sent", "mailmeteor_failed"].includes(a.lifecycle);
    a.direct = a.lifecycle === "sent";
  }
  const contactedDomains = new Set(attempts.filter((a) => a.contacted).map((a) => a.companyKey).filter(Boolean));
  return { attempts, contactedDomains };
}

export function computeUsage(log, nowMs, config) {
  const { attempts } = deriveActivity(log);
  const dayMs = config.limits.windowDayHours * 3600 * 1000;
  const monthMs = config.limits.windowMonthDays * 86400 * 1000;
  const dayStart = nowMs - dayMs;
  const monthStart = nowMs - monthMs;
  let mailmeteorDay = 0;
  let mailmeteorMonth = 0;
  let directDay = 0;
  for (const a of attempts) {
    if (a.mailmeteor) {
      if (a.quotaTime > monthStart) mailmeteorMonth++;
      if (a.quotaTime > dayStart) mailmeteorDay++;
    }
    if (a.direct && a.quotaTime > dayStart) directDay++;
  }
  const gmailDay = mailmeteorDay + directDay; // Mailmeteor also sends through Gmail
  return {
    mailmeteorDay,
    mailmeteorMonth,
    directDay,
    gmailDay,
    mailmeteorDayRemaining: Math.max(0, config.limits.mailmeteorPerDay - mailmeteorDay),
    mailmeteorMonthRemaining: Math.max(0, config.limits.mailmeteorPerMonth - mailmeteorMonth),
    gmailDayRemaining: Math.max(0, config.limits.gmailRecipientsPerDay - gmailDay),
  };
}

// ---------- prior contacts and eligibility ----------

export function priorContactFor(domain, priorContacts) {
  for (const c of priorContacts?.contacts || []) {
    if (domain && (domain === c.domain || domain.endsWith("." + c.domain))) return c;
  }
  return null;
}

export function recontactAllowed(domain, priorContacts) {
  return (priorContacts?.recontactAllowed || []).some(
    (c) => domain === c.domain || domain.endsWith("." + c.domain),
  );
}

// Classifies every row of all three lists. A row can be:
//   eligible  - verified email, not suppressed, company not contacted before, no draft yet
//   drafted   - eligible, but a Gmail draft already exists for it
//   manual    - contact form only, or every email is suppressed
//   skip      - already emailed on Dec 27 (and not a named re-contact), already contacted
//               by this log, or a duplicate of an earlier row
// skipKind names the reason in a stable form: prior_contact, contacted_log, duplicate,
// suppressed, or contact_form (manual rows).
export function classifyRows(lists, state) {
  const suppressed = new Set((state.suppressions.entries || []).map((e) => normalizeEmail(e.email)));
  const { contactedDomains } = deriveActivity(state.log);
  const openDrafts = new Set(
    (state.drafts.prepared || [])
      .filter((d) => d.status === "prepared" || d.status === "queued_mailmeteor")
      .map((d) => d.domain),
  );
  const seenDomains = new Set();
  const seenNames = new Set();
  const seenEmails = new Set();
  const results = [];

  for (const seg of ["A", "B", "C"]) {
    for (const row of lists[seg].rows) {
      const domain = row.domain;
      const nameKey = normalizeCompany(row.company);
      const emails = [row.email, ...altEmails(row)].filter(Boolean);
      const rec = {
        segment: seg, row, company: row.company, domain, nameKey, emails,
        website: row.website, category: row.category, detail: row.detail,
        contactFormUrl: row.contact_form_url, status: "eligible", skipKind: "", reason: "", email: null,
      };
      const duplicate = seenDomains.has(domain) || seenNames.has(nameKey) || emails.some((e) => seenEmails.has(e));
      if (duplicate) {
        rec.status = "skip";
        rec.skipKind = "duplicate";
        rec.reason = "duplicate of an earlier row";
        results.push(rec);
        continue;
      }
      seenDomains.add(domain);
      seenNames.add(nameKey);
      emails.forEach((e) => seenEmails.add(e));

      const prior = priorContactFor(domain, state.priorContacts);
      if (prior && !recontactAllowed(domain, state.priorContacts)) {
        rec.status = "skip";
        rec.skipKind = "prior_contact";
        rec.reason = `already emailed ${state.priorContacts.date || "earlier"} (${prior.email}, no bounce reported)`;
        results.push(rec);
        continue;
      }
      if (contactedDomains.has(domain)) {
        rec.status = "skip";
        rec.skipKind = "contacted_log";
        rec.reason = "already contacted by this outreach log";
        results.push(rec);
        continue;
      }
      if (!emails.length) {
        rec.status = "manual";
        rec.skipKind = "contact_form";
        rec.reason = "contact form only; no verified email";
        results.push(rec);
        continue;
      }
      const usable = emails.filter((e) => isEmail(e) && !suppressed.has(e));
      if (!usable.length) {
        rec.skipKind = "suppressed";
        if (row.contact_form_url) {
          rec.status = "manual";
          rec.reason = "all listed emails bounced earlier; use the contact form";
        } else {
          rec.status = "skip";
          rec.reason = "all listed emails are suppressed and there is no contact form";
        }
        results.push(rec);
        continue;
      }
      rec.email = usable[0];
      if (openDrafts.has(domain)) {
        rec.status = "drafted";
        rec.reason = "a Gmail draft is already open for this company";
      }
      results.push(rec);
    }
  }
  return results;
}

export function buildQueue(lists, state) {
  const all = classifyRows(lists, state);
  const by = (s) => all.filter((r) => r.status === s);
  return {
    all,
    eligible: by("eligible"),
    drafted: by("drafted"),
    manual: by("manual"),
    skipped: by("skip"),
  };
}

export function segmentCounts(lists) {
  const out = {};
  for (const seg of ["A", "B", "C"]) {
    const rows = lists[seg].rows;
    out[seg] = {
      total: rows.length,
      verifiedEmails: rows.filter((r) => Boolean(r.email)).length,
      manualOnly: rows.filter((r) => !r.email).length,
    };
  }
  return out;
}

// ---------- throttle planning ----------

export function planTransport(prepared, usage, config, transport = "auto") {
  if (!["auto", "gmail", "mailmeteor"].includes(transport)) {
    throw new Error(`Unknown transport "${transport}". Use auto, gmail, or mailmeteor.`);
  }
  const assignments = [];
  const skipped = [];
  let totalRemaining = Math.max(0, config.limits.gmailRecipientsPerDay - usage.gmailDay);
  let mmDay = usage.mailmeteorDayRemaining;
  let mmMonth = usage.mailmeteorMonthRemaining;
  for (const draft of prepared) {
    if (transport === "gmail") {
      if (totalRemaining > 0) {
        assignments.push({ draft, transport: "gmail" });
        totalRemaining--;
      } else {
        skipped.push({ draft, reason: "Gmail daily recipient limit reached (500 per 24 hours)" });
      }
      continue;
    }
    const mmOk = (transport === "auto" || transport === "mailmeteor") && mmDay > 0 && mmMonth > 0 && totalRemaining > 0;
    if (mmOk) {
      assignments.push({ draft, transport: "mailmeteor" });
      mmDay--;
      mmMonth--;
      totalRemaining--;
      continue;
    }
    if (transport === "auto" && totalRemaining > 0) {
      assignments.push({ draft, transport: "gmail" });
      totalRemaining--;
      continue;
    }
    skipped.push({
      draft,
      reason: transport === "mailmeteor"
        ? "Mailmeteor limit reached (50 per 24 hours, 500 per 30 days)"
        : "Gmail daily recipient limit reached (500 per 24 hours)",
    });
  }
  return { assignments, skipped };
}

// ---------- sending ----------

const MAILMETOR_HEADER = ["Email", "Company", "Detail", "Segment", "Category", "Website"];

function mailmeteorCsv(drafts) {
  const rows = drafts.map((d) => [
    d.email, d.company, d.detail, d.segment, d.category || "", d.website || "",
  ]);
  return toCsv(MAILMETOR_HEADER, rows);
}

// Rewrites a Mailmeteor batch CSV from the drafts that are still queued for it.
// Removes the file when no queued draft remains.
export async function syncMailmeteorBatch(state, batchFile) {
  if (!batchFile) return { file: null, rows: 0, removed: false };
  const active = (state.drafts.prepared || [])
    .filter((d) => d.status === "queued_mailmeteor" && d.batchFile === batchFile)
    .sort((a, b) => String(a.queuedAt || "").localeCompare(String(b.queuedAt || "")) || String(a.email).localeCompare(String(b.email)));
  if (!active.length) {
    try {
      await fs.unlink(batchFile);
    } catch (e) {
      if (e.code !== "ENOENT") throw e;
    }
    return { file: batchFile, rows: 0, removed: true };
  }
  await fs.writeFile(batchFile, mailmeteorCsv(active), "utf8");
  return { file: batchFile, rows: active.length, removed: false };
}

export async function executeSend({
  state, config, prepared, usage, transport = "auto", gmail = null,
  mailmeteorDir, now = new Date(),
}) {
  const nowIso = now.toISOString();
  const plan = planTransport(prepared, usage, config, transport);
  const result = {
    transport,
    sent: [],
    queued: [],
    skipped: plan.skipped.map((s) => ({ company: s.draft.company, email: s.draft.email, reason: s.reason })),
    batches: [],
  };

  // 1) Mailmeteor batch (first 50 per 24 h, 500 per 30 days). Mailmeteor has no
  //    public send API, so the script writes import-ready CSV files instead.
  const mmAssignments = plan.assignments.filter((a) => a.transport === "mailmeteor");
  const segments = [...new Set(mmAssignments.map((a) => a.draft.segment))];
  for (const seg of segments) {
    const items = mmAssignments.filter((a) => a.draft.segment === seg);
    if (!mailmeteorDir) throw new Error("mailmeteorDir is required to queue Mailmeteor batches");
    await fs.mkdir(mailmeteorDir, { recursive: true });
    const batchFile = path.join(mailmeteorDir, `${pacificDate(now)}-segment-${seg}-${pacificTimeCompact(now)}.csv`);
    await fs.writeFile(batchFile, mailmeteorCsv(items.map((a) => a.draft)), "utf8");
    result.batches.push({ segment: seg, file: batchFile, count: items.length });
    for (const a of items) {
      const d = a.draft;
      d.status = "queued_mailmeteor";
      d.batchFile = batchFile;
      d.queuedAt = nowIso;
      await logEvent(state, {
        ts: nowIso, type: "queued_mailmeteor", attemptId: d.attemptId, segment: d.segment,
        company: d.company, domain: d.domain, companyKey: d.domain, email: d.email,
        subject: d.subject, detail: d.detail, transport: "mailmeteor", draftId: d.draftId,
        batchFile,
      });
      result.queued.push({ company: d.company, email: d.email, segment: d.segment, batchFile });
    }
    await saveDraftsSafe(state);
  }

  // 2) Direct Gmail API sends for everything beyond the Mailmeteor share (or all
  //    of it when --transport gmail).
  for (const a of plan.assignments.filter((x) => x.transport === "gmail")) {
    const d = a.draft;
    if (!gmail) throw new Error("Gmail API client is not configured (set GMAIL_* in outreach/.env).");
    const res = await gmail.sendDraft(d.draftId);
    d.status = "sent";
    d.sentAt = nowIso;
    d.messageId = res.messageId || d.messageId || null;
    await logEvent(state, {
      ts: nowIso, type: "sent", attemptId: d.attemptId, segment: d.segment, company: d.company,
      domain: d.domain, companyKey: d.domain, email: d.email, subject: d.subject,
      detail: d.detail, transport: "gmail", draftId: d.draftId, messageId: d.messageId,
    });
    await saveDraftsSafe(state);
    result.sent.push({ company: d.company, email: d.email, segment: d.segment, messageId: d.messageId });
  }
  return result;
}

let saveDraftsImpl = null;
export function setDraftsSaver(fn) {
  saveDraftsImpl = fn;
}
async function saveDraftsSafe(state) {
  if (saveDraftsImpl) await saveDraftsImpl(state);
}

// ---------- Mailmeteor import / cancel ----------

export function parseMailmeteorReport(text) {
  const { headers, rows } = parseCsvObjects(text);
  const lower = headers.map((h) => h.toLowerCase());
  const find = (names) => headers[lower.findIndex((h) => names.includes(h))];
  const emailKey = find(["email", "e-mail", "recipient", "to", "email address", "recipient email", "email_address", "recipient_email", "recipient email address"]);
  const statusKey = find(["status", "result", "state", "delivery", "event", "delivery status", "delivery_status"]);
  const reasonKey = find(["reason", "error", "message", "details", "bounce", "note", "error message", "error_message", "failure reason"]);
  if (!emailKey || !statusKey) {
    throw new Error("Mailmeteor report needs an email column and a status column (for example: email,status,reason).");
  }
  return rows.map((r) => ({
    email: normalizeEmail(r[emailKey] || ""),
    status: String(r[statusKey] || "").trim(),
    reason: reasonKey ? String(r[reasonKey] || "").trim() : "",
  }));
}

export function classifyMailmeteorStatus(status) {
  const s = String(status || "").toLowerCase();
  if (/(bounc|fail|error|undeliver|invalid|reject|block|complaint|spam)/.test(s)) return "failed";
  if (/(sent|deliver|success|complete|done|\bok\b)/.test(s)) return "sent";
  return "unknown";
}

export async function applyMailmeteorImport({
  state, reportRows, gmail = null, removeDrafts = false, now = new Date(),
}) {
  const nowIso = now.toISOString();
  const summary = { matched: 0, sent: 0, bounced: 0, suppressedNew: 0, ignored: 0, unmatched: [] };
  for (const row of reportRows) {
    const outcome = classifyMailmeteorStatus(row.status);
    if (outcome === "unknown" || !row.email) {
      summary.ignored++;
      continue;
    }
    // Only drafts this script queued for Mailmeteor can be closed by its report.
    const d = (state.drafts.prepared || []).find(
      (x) => normalizeEmail(x.email) === row.email && x.status === "queued_mailmeteor",
    );
    if (!d) {
      if (outcome === "failed") {
        // A failed address is suppressed even when no local draft matches it.
        const addr = row.email;
        const domain = emailDomain(addr);
        const reason = row.reason || row.status;
        const added = addSuppression(state, {
          email: addr, domain, company: "", reason: `Mailmeteor reported: ${reason}`,
          date: pacificDate(now), source: "Mailmeteor import",
        });
        await saveSuppressions(state);
        await logEvent(state, {
          ts: nowIso, type: "bounced", email: addr, domain, companyKey: domain, company: "",
          attemptId: null, reason, source: "Mailmeteor import",
        });
        summary.bounced++;
        if (added) summary.suppressedNew++;
      } else {
        summary.unmatched.push(row.email);
      }
      continue;
    }
    summary.matched++;
    if (outcome === "sent") {
      d.status = "sent";
      d.sentAt = nowIso;
      d.mailmeteorStatus = row.status;
      await logEvent(state, {
        ts: nowIso, type: "mailmeteor_sent", attemptId: d.attemptId, segment: d.segment,
        company: d.company, domain: d.domain, companyKey: d.domain, email: d.email,
        subject: d.subject, detail: d.detail, transport: "mailmeteor", batchFile: d.batchFile || null,
        remoteStatus: row.status,
      });
      summary.sent++;
    } else {
      d.status = "bounced";
      d.bouncedAt = nowIso;
      d.mailmeteorStatus = row.status;
      d.bounceReason = row.reason || row.status;
      await logEvent(state, {
        ts: nowIso, type: "mailmeteor_failed", attemptId: d.attemptId, segment: d.segment,
        company: d.company, domain: d.domain, companyKey: d.domain, email: d.email,
        subject: d.subject, detail: d.detail, transport: "mailmeteor", batchFile: d.batchFile || null,
        remoteStatus: row.status, reason: d.bounceReason,
      });
      const added = addSuppression(state, {
        email: d.email, domain: d.domain, company: d.company,
        reason: `Mailmeteor reported: ${d.bounceReason}`, date: pacificDate(now), source: "Mailmeteor import",
      });
      await saveSuppressions(state);
      summary.bounced++;
      if (added) summary.suppressedNew++;
    }
    if (removeDrafts && gmail && d.draftId) {
      try {
        await gmail.deleteDraft(d.draftId);
        d.draftRemoved = true;
      } catch (e) {
        d.draftRemoveError = String(e?.message || e);
      }
    }
    if (saveDraftsImpl) await saveDraftsImpl(state);
  }
  return summary;
}

export async function cancelMailmeteorBatch({ state, batchFile, now = new Date() }) {
  const nowIso = now.toISOString();
  let count = 0;
  for (const d of state.drafts.prepared || []) {
    if (d.status === "queued_mailmeteor" && d.batchFile === batchFile) {
      d.status = "prepared";
      delete d.batchFile;
      delete d.queuedAt;
      await logEvent(state, {
        ts: nowIso, type: "mailmeteor_canceled", attemptId: d.attemptId, segment: d.segment,
        company: d.company, domain: d.domain, companyKey: d.domain, email: d.email,
        subject: d.subject, transport: "mailmeteor", batchFile,
      });
      count++;
    }
  }
  if (saveDraftsImpl) await saveDraftsImpl(state);
  // Keep the import file in step: rewrite it, or remove it when empty.
  if (count && batchFile) await syncMailmeteorBatch(state, batchFile);
  return count;
}

// ---------- bounce reporting ----------

export async function recordBounce({
  state, email, reason = "Bounced or undeliverable", company = "", source = "manual bounce report", now = new Date(),
}) {
  const addr = normalizeEmail(email);
  if (!isEmail(addr)) throw new Error(`Not a valid email address: ${email}`);
  const { attempts } = deriveActivity(state.log);
  const match = attempts.find((a) => a.email === addr) || (state.drafts.prepared || []).find((d) => normalizeEmail(d.email) === addr);
  const domain = match?.domain || addr.split("@")[1] || "";
  const comp = company || match?.company || "";
  const added = addSuppression(state, {
    email: addr, domain, company: comp, reason, date: pacificDate(now), source,
  });
  await saveSuppressions(state);
  await logEvent(state, {
    ts: now.toISOString(), type: "bounced", email: addr, domain, companyKey: domain,
    company: comp, attemptId: match?.attemptId || null, reason, source,
  });
  // Take any open draft for this address out of the send queue, and refresh the
  // Mailmeteor batch CSV of any queued draft so the file never lists a bad address.
  let marked = 0;
  const touchedBatches = new Set();
  for (const d of state.drafts.prepared || []) {
    if (normalizeEmail(d.email) === addr && (d.status === "prepared" || d.status === "queued_mailmeteor")) {
      if (d.status === "queued_mailmeteor" && d.batchFile) touchedBatches.add(d.batchFile);
      d.status = "bounced";
      d.bouncedAt = now.toISOString();
      d.bounceReason = reason;
      marked++;
    }
  }
  if (marked && saveDraftsImpl) await saveDraftsImpl(state);
  const batches = [];
  for (const file of touchedBatches) batches.push(await syncMailmeteorBatch(state, file));
  return {
    added, email: addr, company: comp, domain, matchedAttempt: Boolean(match?.attemptId),
    markedDrafts: marked, batches,
  };
}
