// Batch sending through an external transport (the Gmail connector in chat).
// The script builds the exact letters and records each result in the same
// state and log that the normal send path uses.
import { normalizeEmail, pacificDate } from "./util.mjs";
import { addSuppression, saveSuppressions, saveDrafts, logEvent } from "./state.mjs";
import { deriveActivity, buildQueue } from "./engine.mjs";
import { renderTemplate } from "./templates.mjs";
import { SEGMENTS } from "./lists.mjs";

export function approvalCovers(state, segments = SEGMENTS) {
  const approval = state.drafts?.approval || null;
  if (!approval || !approval.by) return { ok: false, missing: [...segments], approval: null };
  const covered = new Set(approval.segments || []);
  const missing = segments.filter((s) => !covered.has(s));
  return { ok: missing.length === 0, missing, approval };
}

// One item per eligible row, in list order (A, then B, then C).
export async function buildBatchPlan({ lists, templates, state, now = new Date() }) {
  const check = approvalCovers(state, SEGMENTS);
  if (!check.ok) {
    throw new Error(`Approval on record does not cover segment(s): ${check.missing.join(", ")}. Record approval with the approve command first.`);
  }
  const queue = buildQueue(lists, state);
  if (queue.drafted.length) {
    throw new Error(`${queue.drafted.length} recipient draft(s) are already open in Gmail. Send or remove them before a connector batch.`);
  }
  const stamp = now.toISOString().replace(/[-:.TZ]/g, "");
  const items = [];
  queue.eligible.forEach((r, i) => {
    const { subject, body } = renderTemplate(templates[r.segment], { company: r.company, detail: r.detail });
    items.push({
      index: i + 1,
      attemptId: `b${stamp}-${String(i + 1).padStart(3, "0")}`,
      segment: r.segment,
      company: r.company,
      domain: r.domain,
      companyKey: r.companyKey || r.domain,
      email: r.email,
      category: r.category || "",
      website: r.website || "",
      detail: r.detail,
      subject,
      body,
    });
  });
  return {
    createdAt: now.toISOString(),
    approvedBy: check.approval.by,
    approvalSays: check.approval.says,
    approvalAt: check.approval.at,
    transport: "gmail-connector",
    count: items.length,
    items,
  };
}

// Items that are not yet sent, not refused, not suppressed, and whose company
// has not been contacted by any earlier attempt.
export function pendingBatchItems(plan, state) {
  const { attempts, contactedDomains } = deriveActivity(state.log);
  const closed = new Set();
  for (const a of attempts) {
    if (a.types.has("sent") || a.types.has("bounced")) closed.add(a.attemptId);
  }
  const suppressed = new Set((state.suppressions.entries || []).map((e) => normalizeEmail(e.email)));
  return (plan.items || []).filter((it) => {
    if (closed.has(it.attemptId)) return false;
    if (suppressed.has(normalizeEmail(it.email))) return false;
    if (contactedDomains.has(it.companyKey || it.domain)) return false;
    return true;
  });
}

// Applies connector results. ok=true logs a sent event and closes the record.
// A permanent refusal adds the address to the bounce list and marks it bounced.
// A retryable failure is not written, so the item stays pending for a retry.
export async function recordBatchResults({ state, plan, results, now = new Date() }) {
  const summary = { sent: [], failedPermanent: [], retryable: [], skipped: [] };
  const byAttempt = new Map((plan.items || []).map((it) => [it.attemptId, it]));
  const { attempts } = deriveActivity(state.log);
  const alreadySent = new Set(attempts.filter((a) => a.types.has("sent")).map((a) => a.attemptId));
  for (const res of results) {
    const item = byAttempt.get(res.attemptId);
    if (!item) throw new Error(`Unknown attemptId in results: ${res.attemptId}`);
    if (alreadySent.has(item.attemptId)) {
      summary.skipped.push({ company: item.company, email: item.email, reason: "already logged as sent" });
      continue;
    }
    if (res.ok) {
      const messageId = String(res.messageId || "").trim();
      if (!messageId) throw new Error(`Result for ${item.company} is ok but has no messageId`);
      const ts = res.sentAt && !Number.isNaN(Date.parse(res.sentAt)) ? new Date(res.sentAt).toISOString() : now.toISOString();
      await logEvent(state, {
        ts, type: "sent", attemptId: item.attemptId, segment: item.segment, company: item.company,
        domain: item.domain, companyKey: item.companyKey, email: item.email, subject: item.subject,
        detail: item.detail, transport: "gmail-connector", method: "gmail_connector",
        draftId: null, messageId, threadId: res.threadId || null,
      });
      let rec = (state.drafts.prepared || []).find((d) => d.attemptId === item.attemptId);
      if (!rec) {
        rec = {
          attemptId: item.attemptId, draftId: null, messageId, threadId: res.threadId || null,
          segment: item.segment, company: item.company, domain: item.domain, companyKey: item.companyKey,
          email: item.email, category: item.category || "", website: item.website || "",
          detail: item.detail, subject: item.subject, status: "sent",
          createdAt: ts, sentAt: ts, transport: "gmail-connector",
        };
        state.drafts.prepared.push(rec);
      } else {
        rec.status = "sent";
        rec.messageId = messageId;
        rec.sentAt = ts;
      }
      await saveDrafts(state);
      summary.sent.push({ company: item.company, email: item.email, segment: item.segment, messageId });
    } else {
      const errText = String(res.error || "Gmail refused the message").slice(0, 500);
      if (res.retryable) {
        summary.retryable.push({ company: item.company, email: item.email, error: errText });
        continue;
      }
      const added = addSuppression(state, {
        email: item.email, domain: item.domain, company: item.company,
        reason: `Gmail refused the send: ${errText}`, date: pacificDate(now), source: "Gmail connector send",
      });
      await saveSuppressions(state);
      await logEvent(state, {
        ts: now.toISOString(), type: "bounced", attemptId: item.attemptId, segment: item.segment,
        company: item.company, domain: item.domain, companyKey: item.companyKey, email: item.email,
        reason: errText, source: "Gmail connector send",
      });
      if (!(state.drafts.prepared || []).some((d) => d.attemptId === item.attemptId)) {
        state.drafts.prepared.push({
          attemptId: item.attemptId, draftId: null, segment: item.segment, company: item.company,
          domain: item.domain, companyKey: item.companyKey, email: item.email, subject: item.subject,
          detail: item.detail, status: "bounced", createdAt: now.toISOString(), bouncedAt: now.toISOString(),
          bounceReason: errText, transport: "gmail-connector",
        });
      }
      await saveDrafts(state);
      summary.failedPermanent.push({ company: item.company, email: item.email, error: errText, added });
    }
  }
  return summary;
}
