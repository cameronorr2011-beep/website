#!/usr/bin/env node
// Orr Biologicals outreach tool. Run "node outreach/outreach.mjs help".
import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

import { loadLists, SEGMENTS, validateLists } from "./lib/lists.mjs";
import {
  loadTemplate, validateTemplate, renderTemplate, buildReviewMessage,
} from "./lib/templates.mjs";
import {
  loadState, saveDrafts, suppressedEmails, statePaths,
} from "./lib/state.mjs";
import {
  buildQueue, segmentCounts, computeUsage, planTransport, executeSend, deriveActivity,
  applyMailmeteorImport, parseMailmeteorReport, cancelMailmeteorBatch, recordBounce,
  setDraftsSaver,
} from "./lib/engine.mjs";
import { GmailClient, runGmailAuth, extractFailureAddresses } from "./lib/gmail.mjs";
import { liveVerifyLists } from "./lib/verify.mjs";
import {
  approvalCovers, buildBatchPlan, pendingBatchItems, recordBatchResults,
} from "./lib/batch.mjs";
import { newAttemptId, pacificDateTime, truncate, normalizeEmail } from "./lib/util.mjs";

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const args = parseArgs(process.argv.slice(2));
setDraftsSaver(saveDrafts);

function parseArgs(argv) {
  const out = { _: [] };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a.startsWith("--")) {
      const eq = a.indexOf("=");
      if (eq >= 0) {
        out[a.slice(2, eq)] = a.slice(eq + 1);
      } else {
        const key = a.slice(2);
        const next = argv[i + 1];
        if (next !== undefined && !next.startsWith("--")) {
          out[key] = next;
          i++;
        } else {
          out[key] = true;
        }
      }
    } else {
      out._.push(a);
    }
  }
  return out;
}

async function loadConfig() {
  return JSON.parse(await fs.readFile(path.join(ROOT, "config.json"), "utf8"));
}

function segLabel(seg, config) {
  return `Segment ${seg} (${config.segments[seg].name})`;
}

function parseSegmentFilter(value) {
  if (value === undefined) return null;
  const seg = String(value).toUpperCase();
  if (!SEGMENTS.includes(seg)) throw new Error(`--segment must be A, B, or C (got "${value}").`);
  return seg;
}

async function loadTemplates(config) {
  const out = {};
  for (const seg of SEGMENTS) {
    out[seg] = await loadTemplate(path.join(ROOT, config.segments[seg].template));
  }
  return out;
}

async function connectGmail(config) {
  const gmail = await GmailClient.fromEnv(ROOT, config);
  const profile = await gmail.assertSender();
  return { gmail, profile };
}

// ---------- audit ----------

async function cmdAudit(config) {
  const lists = await loadLists(ROOT, config);
  const state = await loadState(ROOT);
  const v = validateLists(lists, { suppressions: state.suppressions, priorContacts: state.priorContacts });
  const errors = [...v.errors];
  const warnings = [...v.warnings];
  const templates = await loadTemplates(config);
  for (const seg of SEGMENTS) {
    const res = validateTemplate(templates[seg], { linkHost: "orrbiologicals.com" });
    for (const e of res.errors) errors.push(`Template ${seg}: ${e}`);
    for (const w of res.warnings) warnings.push(`Template ${seg}: ${w}`);
  }

  console.log("Outreach audit (static checks)\n");
  console.log("Segment  Rows  Verified emails  Contact form only  Prior-contact skips");
  for (const seg of SEGMENTS) {
    const s = v.stats[seg];
    console.log(
      `   ${seg}     ${String(s.rows).padStart(2)}          ${String(s.verifiedEmails).padStart(2)}               ${String(s.manualOnly).padStart(2)}                  ${String(s.priorContactsSkipped).padStart(2)}`,
    );
  }
  console.log(`\nSuppression list: ${state.suppressions.entries.length} addresses`);
  console.log(`Prior contacts: ${state.priorContacts.contacts.length} skipped by default, ${state.priorContacts.recontactAllowed.length} named re-contacts allowed`);
  console.log(`Log events: ${state.log.length}`);

  for (const w of warnings) console.log(`WARN  ${w}`);
  for (const e of errors) console.log(`FAIL  ${e}`);
  if (!errors.length) console.log("\nStatic checks: PASS");
  else console.log(`\nStatic checks: FAIL (${errors.length} problem${errors.length === 1 ? "" : "s"})`);
  if (errors.length) process.exitCode = 1;

  if (args.live) {
    console.log("\nLive check: fetching source pages (this can take a minute)...");
    const live = await liveVerifyLists(lists);
    for (const r of live.results) {
      if (r.result === "found") continue;
      if (r.kind === "form") {
        console.log(`FORM  [${r.seg}] ${r.company}: contact page HTTP ${r.status} (${r.result}) ${r.url}`);
      } else {
        const label = r.result === "not_found" && r.kind === "email" ? "FAIL" : "CHECK";
        console.log(`${label}  [${r.seg}] ${r.company} <${r.email}> HTTP ${r.status} (${r.result}) ${r.url}`);
      }
    }
    console.log(
      `\nLive summary: ${live.summary.found} found, ${live.summary.not_found} not found, ${live.summary.blocked} blocked, ${live.summary.page_missing} page missing, ${live.summary.pdf_unconfirmed} PDF to check by hand`,
    );
    if (live.summary.not_found > 0) process.exitCode = 1;
  }
}

// ---------- dry run ----------

async function cmdDryRun(config) {
  const lists = await loadLists(ROOT, config);
  const state = await loadState(ROOT);
  const templates = await loadTemplates(config);
  const n = args.n !== undefined ? Number(args.n) : 5;
  if (!Number.isInteger(n) || n < 1 || n > 25) throw new Error("--n must be a whole number from 1 to 25.");
  const segFilter = parseSegmentFilter(args.segment);

  for (const seg of SEGMENTS) {
    const res = validateTemplate(templates[seg], { linkHost: "orrbiologicals.com" });
    if (!res.ok) throw new Error(`Template ${seg} is not valid: ${res.errors.join(" ")}`);
  }

  const queue = buildQueue(lists, state);
  const counts = segmentCounts(lists);
  const md = buildDryRunMarkdown({ config, state, queue, counts, templates, n, segFilter });

  console.log(md);
  if (args.out) {
    const outPath = path.resolve(process.cwd(), String(args.out));
    await fs.mkdir(path.dirname(outPath), { recursive: true });
    await fs.writeFile(outPath, md.endsWith("\n") ? md : md + "\n", "utf8");
    console.error(`\nWrote ${outPath}`);
  }
}

function buildDryRunMarkdown({ config, state, queue, counts, templates, n, segFilter }) {
  const segs = segFilter ? [segFilter] : SEGMENTS;
  const lines = [];
  const shortfalls = [];

  lines.push("# Dry run: Orr Biologicals outreach");
  lines.push("");
  lines.push(`Generated: ${pacificDateTime()} (Pacific)`);
  lines.push("");
  lines.push("**Preview only. The script did not send any email and did not create any draft.**");
  lines.push("");
  lines.push("## Counts per segment");
  lines.push("");
  lines.push("| Segment | Companies | Verified emails | Contact form rows | Ready to email now | Contact forms to handle by hand | Gmail drafts open | Skipped: already emailed | Skipped: other |");
  lines.push("|---|---:|---:|---:|---:|---:|---:|---:|---:|");
  const totals = { total: 0, emails: 0, manual: 0, ready: 0, manualQueue: 0, drafted: 0, priorSkip: 0, otherSkip: 0 };
  for (const seg of SEGMENTS) {
    const rows = queue.all.filter((r) => r.segment === seg);
    const eligible = rows.filter((r) => r.status === "eligible").length;
    const drafted = rows.filter((r) => r.status === "drafted").length;
    const manualQueue = rows.filter((r) => r.status === "manual").length;
    const skipped = rows.filter((r) => r.status === "skip");
    const priorSkip = skipped.filter((r) => r.skipKind === "prior_contact").length;
    const otherSkip = skipped.length - priorSkip;
    const c = counts[seg];
    totals.total += c.total; totals.emails += c.verifiedEmails; totals.manual += c.manualOnly;
    totals.manualQueue += manualQueue; totals.ready += eligible + drafted; totals.drafted += drafted;
    totals.priorSkip += priorSkip; totals.otherSkip += otherSkip;
    lines.push(`| ${seg}: ${config.segments[seg].name} | ${c.total} | ${c.verifiedEmails} | ${c.manualOnly} | ${eligible + drafted} | ${manualQueue} | ${drafted} | ${priorSkip} | ${otherSkip} |`);
  }
  lines.push(`| **Total** | **${totals.total}** | **${totals.emails}** | **${totals.manual}** | **${totals.ready}** | **${totals.manualQueue}** | **${totals.drafted}** | **${totals.priorSkip}** | **${totals.otherSkip}** |`);
  lines.push("");
  lines.push("- **Verified emails:** addresses published on the company's own site, or a public record where the list says so.");
  lines.push("- **Contact form rows:** rows on the list with no verified email. The script never emails these.");
  lines.push("- **Contact forms to handle by hand:** contact-form rows that are not already covered by an earlier email (for example, PASCO and NCMA at Bigelow were emailed on 2026-12-27). Use their contact form links by hand if you want to reach them again.");
  lines.push("- **Skipped: already emailed:** companies emailed on 2026-12-27 (or already contacted by this script's log) that did not bounce. They are not emailed a second time.");
  lines.push("- **Named re-contacts:** the 10 companies whose 2026-12-27 email bounced or timed out may be emailed once at the corrected address. Their old bad addresses stay on the bounce list.");
  lines.push(`- **Bounce list:** ${state.suppressions.entries.length} addresses. The script never emails them again.`);
  lines.push("");

  for (const seg of segs) {
    const def = config.segments[seg];
    const tpl = templates[seg];
    const checks = validateTemplate(tpl, { linkHost: "orrbiologicals.com" });
    const rows = queue.all.filter((r) => r.segment === seg);
    const eligible = rows.filter((r) => r.status === "eligible");
    const drafted = rows.filter((r) => r.status === "drafted");
    const manual = rows.filter((r) => r.status === "manual");
    const skipped = rows.filter((r) => r.status === "skip");
    const priorSkipped = skipped.filter((r) => r.skipKind === "prior_contact");
    const otherSkipped = skipped.filter((r) => r.skipKind !== "prior_contact");
    const pool = [...eligible, ...drafted];
    const examples = pool.slice(0, n);

    lines.push(`## Segment ${seg}: ${def.name}`);
    lines.push("");
    lines.push(`- Companies on the list: ${counts[seg].total}`);
    lines.push(`- Verified email addresses: ${counts[seg].verifiedEmails}`);
    lines.push(`- Contact form rows on the list: ${counts[seg].manualOnly}`);
    lines.push(`- Contact forms to handle by hand: ${manual.length}`);
    lines.push(`- Ready to email now: ${pool.length}`);
    lines.push(`- Skipped because already emailed: ${priorSkipped.length}`);
    if (otherSkipped.length) lines.push(`- Skipped for other reasons: ${otherSkipped.length}`);
    lines.push(`- Letter: ${tpl.subject.length} characters in subject, ${checks.words} words in body, ${checks.links.length} link (${checks.links.join(", ") || "none"})`);
    lines.push("");

    if (examples.length < n) {
      shortfalls.push(`Segment ${seg} has only ${examples.length} ready recipient(s), asked for ${n}.`);
    }
    lines.push(`### Filled examples (${examples.length} of ${n} asked)`);
    lines.push("");
    examples.forEach((r, i) => {
      const { subject, body } = renderTemplate(tpl, { company: r.company, detail: r.detail });
      lines.push(`#### ${i + 1}. ${r.company}`);
      lines.push("");
      lines.push(`- To: ${r.email}`);
      lines.push(`- Website: ${r.website}`);
      lines.push(`- Source page: ${r.row.source_page}`);
      lines.push(`- Verification: ${r.row.verification} (checked ${r.row.checked_on})`);
      lines.push(`- Detail used: ${r.detail}`);
      lines.push("");
      lines.push("```text");
      lines.push(`Subject: ${subject}`);
      lines.push("");
      lines.push(body.trimEnd());
      lines.push("```");
      lines.push("");
    });

    if (priorSkipped.length) {
      lines.push(`Already emailed on ${state.priorContacts.date || "an earlier date"} and skipped: ${priorSkipped.map((r) => r.company).join("; ")}.`);
      lines.push("");
    }
    if (otherSkipped.length) {
      lines.push("Skipped for other reasons:");
      for (const r of otherSkipped) lines.push(`- ${r.company}: ${r.reason}`);
      lines.push("");
    }
    if (manual.length) {
      lines.push("Contact-form only (no email sent):");
      for (const r of manual) lines.push(`- ${r.company}: ${r.contactFormUrl} (${r.reason})`);
      lines.push("");
    }
  }

  if (shortfalls.length) {
    // A shortfall is only an error while some ready recipients remain (for example,
    // more examples asked than the list holds). When nothing is ready, the batch is done.
    const stillReady = queue.all.some((r) => r.status === "eligible" || r.status === "drafted");
    if (stillReady) {
      lines.push("## Notes");
      lines.push("");
      for (const s of shortfalls) lines.push(`- ${s}`);
      lines.push("");
      process.exitCode = 1;
    }
  }
  return lines.join("\n");
}

// ---------- status ----------

async function cmdStatus(config) {
  const lists = await loadLists(ROOT, config);
  const state = await loadState(ROOT);
  const counts = segmentCounts(lists);
  const queue = buildQueue(lists, state);
  const now = new Date();
  const usage = computeUsage(state.log, now.getTime(), config);

  console.log(`Outreach status: ${pacificDateTime(now)}\n`);
  console.log("List counts");
  for (const seg of SEGMENTS) {
    const c = counts[seg];
    const rows = queue.all.filter((r) => r.segment === seg);
    const by = (s) => rows.filter((r) => r.status === s).length;
    console.log(`  ${segLabel(seg, config)}: ${c.total} companies, ${c.verifiedEmails} verified emails, ${c.manualOnly} contact form only`);
    console.log(`      eligible ${by("eligible")}, drafts open ${by("drafted")}, contact-form only ${by("manual")}, skipped ${by("skip")}`);
  }
  console.log("\nLimits (rolling windows)");
  console.log(`  Mailmeteor: ${usage.mailmeteorDay}/${config.limits.mailmeteorPerDay} in 24 h, ${usage.mailmeteorMonth}/${config.limits.mailmeteorPerMonth} in 30 days`);
  console.log(`  Gmail API direct: ${usage.directDay}/${config.limits.gmailRecipientsPerDay} in 24 h`);
  console.log(`  Gmail total (Mailmeteor + direct): ${usage.gmailDay}/${config.limits.gmailRecipientsPerDay} in 24 h`);
  console.log("\nReview drafts (letters sent to Cameron for approval)");
  let anyReview = false;
  for (const seg of SEGMENTS) {
    const rv = state.drafts.review[seg];
    if (rv?.draftId) {
      anyReview = true;
      console.log(`  ${seg}: draft ${rv.draftId} to ${rv.to} — "${rv.subject}" (updated ${rv.updatedAt || rv.createdAt})`);
    } else {
      console.log(`  ${seg}: not created yet`);
    }
  }
  if (!anyReview) console.log("  Run: node outreach/outreach.mjs drafts --review");
  const ap = state.drafts.approval;
  console.log(
    ap
      ? `  Approval on record: "${ap.says}" by ${ap.by} at ${ap.at} for segment(s) ${(ap.segments || []).join(", ")}`
      : "  Approval on record: none. Run approve --by \"Cameron Orr\" --says \"approved\" after Cameron replies.",
  );
  const prepared = state.drafts.prepared || [];
  const open = prepared.filter((d) => d.status === "prepared");
  const queued = prepared.filter((d) => d.status === "queued_mailmeteor");
  console.log("\nRecipient drafts");
  console.log(`  prepared (ready to send after approval): ${open.length}`);
  console.log(`  queued for Mailmeteor: ${queued.length}`);
  console.log(`  sent: ${prepared.filter((d) => d.status === "sent").length}, bounced: ${prepared.filter((d) => d.status === "bounced").length}`);
  if (open.length) {
    for (const d of open.slice(0, 10)) console.log(`    [${d.segment}] ${d.company} <${d.email}> draft ${d.draftId}`);
    if (open.length > 10) console.log(`    ... and ${open.length - 10} more`);
  }
  console.log(`\nBounce list: ${state.suppressions.entries.length} addresses`);
  console.log(`Log: ${state.log.length} events (${statePaths(ROOT).log})`);
  if (state.log.length) {
    console.log("Last log events:");
    for (const ev of state.log.slice(-5)) console.log(`  ${ev.ts} ${ev.type} ${ev.company || ev.email || ""}`.trimEnd());
  }
}

// ---------- drafts ----------

async function cmdDrafts(config) {
  const state = await loadState(ROOT);
  const doReview = Boolean(args.review);
  const doMerge = Boolean(args.merge);
  const doRefresh = Boolean(args.refresh);
  const chosen = [doReview, doMerge, doRefresh].filter(Boolean).length;
  if (chosen > 1) throw new Error("Use only one of --review, --merge, or --refresh at a time.");
  if (!chosen) {
    console.log("Gmail drafts for outreach. Nothing here sends email.\n");
    console.log("  node outreach/outreach.mjs drafts --review                 Create or update the 3 approval drafts to Cameron");
    console.log(`  node outreach/outreach.mjs drafts --merge [--limit N] [--segment A|B|C]   Create recipient drafts (default ${config.draftLimitDefault}, use --all for every ready row)`);
    console.log("  node outreach/outreach.mjs drafts --refresh [--segment A|B|C]             Rewrite open recipient drafts from the current letters and details");
    console.log("\nCurrent state:");
    for (const seg of SEGMENTS) {
      const rv = state.drafts.review[seg];
      console.log(`  Review ${seg}: ${rv?.draftId ? `draft ${rv.draftId} "${rv.subject}"` : "not created"}`);
    }
    const open = (state.drafts.prepared || []).filter((d) => d.status === "prepared").length;
    console.log(`  Recipient drafts open: ${open}`);
    return;
  }

  const { gmail } = await connectGmail(config);
  const lists = await loadLists(ROOT, config);
  const templates = await loadTemplates(config);
  for (const seg of SEGMENTS) {
    const res = validateTemplate(templates[seg], { linkHost: "orrbiologicals.com" });
    if (!res.ok) throw new Error(`Template ${seg} is not valid: ${res.errors.join(" ")}`);
  }
  const nowIso = new Date().toISOString();

  if (doReview) {
    const approvalNote = "Cameron: this is the exact wording for the Segment " + "{SEG}" + " letter. Reply \"approved\" to approve it, or reply with the changes you want. The script fills {{Company}} with the company name and {{Detail}} with one true sentence about that company. Nothing is sent until you run the send command with --live --approved.";
    for (const seg of SEGMENTS) {
      const row = lists[seg].rows[0];
      const message = buildReviewMessage({
        segment: seg,
        segName: config.segments[seg].name,
        tpl: templates[seg],
        exampleCompany: row.company,
        exampleDetail: row.detail,
        approvalNote: approvalNote.replace("{SEG}", seg),
      });
      const prev = state.drafts.review[seg];
      const res = prev?.draftId
        ? await gmail.updateDraft(prev.draftId, { to: config.approvalContact, subject: message.subject, body: message.body })
        : await gmail.createDraft({ to: config.approvalContact, subject: message.subject, body: message.body });
      state.drafts.review[seg] = {
        draftId: res.draftId, messageId: res.messageId || null, threadId: res.threadId || null,
        to: config.approvalContact, subject: message.subject,
        createdAt: prev?.createdAt || nowIso, updatedAt: nowIso,
      };
      await saveDrafts(state);
      console.log(`${prev?.draftId ? "Updated" : "Created"} review draft ${res.draftId} for ${segLabel(seg, config)}`);
      console.log(`  To: ${config.approvalContact}`);
      console.log(`  Subject: ${message.subject}`);
    }
    console.log("\nOpen Gmail > Drafts to read them. Nothing has been sent.");
    return;
  }

  if (doMerge) {
    const segFilter = parseSegmentFilter(args.segment);
    let limit = config.draftLimitDefault;
    if (args.all) limit = Number.MAX_SAFE_INTEGER;
    else if (args.limit !== undefined) {
      limit = Number(args.limit);
      if (!Number.isInteger(limit) || limit < 1) throw new Error("--limit must be a whole number of 1 or more.");
    }
    const queue = buildQueue(lists, state);
    let pool = queue.eligible;
    if (segFilter) pool = pool.filter((r) => r.segment === segFilter);
    if (args.company) {
      const needle = String(args.company).toLowerCase();
      pool = pool.filter((r) => r.company.toLowerCase().includes(needle) || r.domain.includes(needle));
    }
    const rows = pool.slice(0, limit);
    if (!rows.length) {
      console.log("No eligible rows to draft. (Rows already drafted, skipped, or contact-form only are not included.)");
      return;
    }
    console.log(`Creating ${rows.length} recipient draft(s) in Gmail. Nothing is sent by this command.\n`);
    for (const r of rows) {
      const { subject, body } = renderTemplate(templates[r.segment], { company: r.company, detail: r.detail });
      const res = await gmail.createDraft({ to: r.email, subject, body });
      const attemptId = newAttemptId();
      state.drafts.prepared.push({
        attemptId, draftId: res.draftId, messageId: res.messageId || null, threadId: res.threadId || null,
        segment: r.segment, company: r.company, domain: r.domain, companyKey: r.domain,
        email: r.email, category: r.category, website: r.website, detail: r.detail,
        subject, status: "prepared", createdAt: nowIso,
      });
      await saveDrafts(state);
      console.log(`  [${r.segment}] ${r.company} <${r.email}> -> draft ${res.draftId}`);
    }
    const remaining = pool.length - rows.length;
    console.log(`\nDone: ${rows.length} draft(s) created. ${remaining} more eligible row(s) match these filters.`);
    console.log("They are NOT sent. Review them in Gmail, approve the letter, then run send with --live --approved.");
    return;
  }

  if (doRefresh) {
    const segFilter = parseSegmentFilter(args.segment);
    const targets = (state.drafts.prepared || []).filter(
      (d) => d.status === "prepared" && (!segFilter || d.segment === segFilter),
    );
    if (!targets.length) {
      console.log("No open recipient drafts to refresh.");
      return;
    }
    let updated = 0;
    for (const d of targets) {
      const { subject, body } = renderTemplate(templates[d.segment], { company: d.company, detail: d.detail });
      const res = await gmail.updateDraft(d.draftId, { to: d.email, subject, body });
      d.subject = subject;
      d.messageId = res.messageId || d.messageId;
      d.refreshedAt = nowIso;
      await saveDrafts(state);
      updated++;
      console.log(`  [${d.segment}] ${d.company} <${d.email}> draft ${d.draftId} updated`);
    }
    console.log(`\nRefreshed ${updated} draft(s). Nothing has been sent.`);
  }
}

// ---------- send ----------

async function cmdSend(config) {
  const state = await loadState(ROOT);
  const lists = await loadLists(ROOT, config);
  const segFilter = parseSegmentFilter(args.segment);
  const transport = String(args.transport || "auto").toLowerCase();
  if (!["auto", "gmail", "mailmeteor"].includes(transport)) {
    throw new Error('--transport must be "auto", "gmail", or "mailmeteor".');
  }
  const now = new Date();
  const live = Boolean(args.live);
  if (live) {
    if (!args.approved) {
      throw new Error("Refusing to send: add --approved only after you approved the three letter drafts in Gmail.");
    }
    const by = typeof args.by === "string" ? args.by.trim() : "";
    if (by.toLowerCase() !== config.sender.name.toLowerCase()) {
      throw new Error(`Refusing to send: --by must be "${config.sender.name}" after you review the drafts.`);
    }
  }

  // Safety pass: never send to a suppressed address or a company already contacted.
  const suppressed = suppressedEmails(state);
  const { contactedDomains } = deriveActivity(state.log);
  let candidates = (state.drafts.prepared || []).filter((d) => d.status === "prepared");
  if (segFilter) candidates = candidates.filter((d) => d.segment === segFilter);
  if (args.limit !== undefined) {
    const lim = Number(args.limit);
    if (!Number.isInteger(lim) || lim < 1) throw new Error("--limit must be a whole number of 1 or more.");
    candidates = candidates.slice(0, lim);
  }
  const safe = [];
  const blocked = [];
  const seenDomains = new Set();
  for (const d of candidates) {
    const addr = normalizeEmail(d.email);
    if (suppressed.has(addr)) blocked.push({ d, reason: "email is on the bounce list" });
    else if (contactedDomains.has(d.domain) || contactedDomains.has(d.companyKey)) blocked.push({ d, reason: "company was already contacted" });
    else if (seenDomains.has(d.domain)) blocked.push({ d, reason: "two open drafts for the same company" });
    else {
      seenDomains.add(d.domain);
      safe.push(d);
    }
  }

  console.log(`Send plan: ${pacificDateTime(now)} (Pacific)`);
  console.log(`Transport: ${transport}`);
  console.log(`Open prepared drafts: ${candidates.length} (after filters)`);
  for (const b of blocked) console.log(`  BLOCKED [${b.d.segment}] ${b.d.company} <${b.d.email}>: ${b.reason}`);

  if (!safe.length) {
    console.log("\nNo prepared drafts to send.");
    console.log("Create recipient drafts first: node outreach/outreach.mjs drafts --merge");
    return;
  }

  const usage = computeUsage(state.log, now.getTime(), config);
  const plan = planTransport(safe, usage, config, transport);
  console.log(`\nQuota used now: Mailmeteor ${usage.mailmeteorDay}/${config.limits.mailmeteorPerDay} per 24 h, ${usage.mailmeteorMonth}/${config.limits.mailmeteorPerMonth} per 30 days; Gmail total ${usage.gmailDay}/${config.limits.gmailRecipientsPerDay} per 24 h.`);
  const mm = plan.assignments.filter((a) => a.transport === "mailmeteor");
  const direct = plan.assignments.filter((a) => a.transport === "gmail");
  console.log(`\nThis run would:`);
  console.log(`  - queue ${mm.length} draft(s) for Mailmeteor (scripts/Mailmeteor account, 50/day and 500/month first)`);
  console.log(`  - send ${direct.length} draft(s) directly through the Gmail API`);
  console.log(`  - skip ${plan.skipped.length} draft(s) because a limit is reached`);
  for (const a of plan.assignments) console.log(`    ${a.transport === "mailmeteor" ? "MAILMETOR" : "GMAIL    "} [${a.draft.segment}] ${a.draft.company} <${a.draft.email}>`);
  for (const s of plan.skipped) console.log(`    SKIP      [${s.draft.segment}] ${s.draft.company} <${s.draft.email}>: ${s.reason}`);

  if (!live) {
    console.log("\nPreview only. Nothing was sent and no files were written.");
    console.log('To send for real: node outreach/outreach.mjs send --live --approved --by "Cameron Orr"');
    return;
  }
  // The gate also needs the approval draft for every segment being sent on record.
  const segsToSend = [...new Set(safe.map((d) => d.segment))];
  const missingReview = segsToSend.filter((seg) => !state.drafts.review?.[seg]?.draftId);
  if (missingReview.length) {
    throw new Error(`Refusing to send: no approval draft on record for segment(s) ${missingReview.join(", ")}. Run "node outreach/outreach.mjs drafts --review" first.`);
  }
  const approval = approvalCovers(state, segsToSend);
  if (!approval.ok || String(approval.approval?.by || "").toLowerCase() !== config.sender.name.toLowerCase()) {
    const missing = approval.ok ? segsToSend : approval.missing;
    throw new Error(`Refusing to send: Cameron's approval is not on record for segment(s) ${missing.join(", ")}. Run: node outreach/outreach.mjs approve --by "${config.sender.name}" --says "approved" --segments ${segsToSend.join(",")}`);
  }
  if (mm.length && direct.length) {
    console.log("\nNote: Mailmeteor has no public send API. The script writes the Mailmeteor batch CSV and queues those drafts; it does not press send in Mailmeteor.");
  }

  let gmail = null;
  if (direct.length) {
    const connected = await connectGmail(config);
    gmail = connected.gmail;
    console.log(`Gmail account checked: ${connected.profile.emailAddress}`);
  }

  const result = await executeSend({
    state, config, prepared: safe, usage, transport, gmail,
    mailmeteorDir: path.join(ROOT, "out", "mailmeteor"), now,
  });

  console.log("\nResult");
  if (result.batches.length) {
    for (const b of result.batches) {
      console.log(`  Mailmeteor batch ready: ${b.file} (${b.count} recipient(s), segment ${b.segment})`);
    }
    console.log("  Next: open Mailmeteor > New campaign > personalization, import that CSV, set the From account to cameronorr2011@gmail.com.");
    console.log("  Use the same segment letter template in Mailmeteor so {{Company}} and {{Detail}} fill from the columns.");
    console.log("  After the campaign, export the Mailmeteor report and run: node outreach/outreach.mjs mailmeteor import <report.csv> --remove-drafts");
  }
  if (result.sent.length) {
    console.log(`  Sent through Gmail API: ${result.sent.length}`);
    for (const s of result.sent) console.log(`    [${s.segment}] ${s.company} <${s.email}> message ${s.messageId || "?"}`);
  }
  for (const s of result.skipped) console.log(`  Skipped ${s.company} <${s.email}>: ${s.reason}`);
  for (const b of blocked) console.log(`  Blocked [${b.d.segment}] ${b.d.company} <${b.d.email}>: ${b.reason}`);
  console.log("\nEvery send is logged in outreach/state/log.jsonl. Run status to see limits and remaining drafts.");
}

// ---------- approval ----------

async function cmdApprove(config) {
  const state = await loadState(ROOT);
  const by = typeof args.by === "string" ? args.by.trim() : "";
  if (by.toLowerCase() !== config.sender.name.toLowerCase()) {
    throw new Error(`--by must be "${config.sender.name}" to record approval.`);
  }
  const says = typeof args.says === "string" ? args.says.trim() : "";
  if (!says) throw new Error('Add --says with Cameron\'s words, for example --says "approved".');
  const segs = args.segments
    ? String(args.segments).toUpperCase().split(",").map((s) => s.trim()).filter(Boolean)
    : [...SEGMENTS];
  for (const seg of segs) {
    if (!SEGMENTS.includes(seg)) throw new Error("--segments must list segments A, B, and/or C.");
  }
  const missingDrafts = segs.filter((seg) => !state.drafts.review?.[seg]?.draftId);
  if (missingDrafts.length) {
    throw new Error(`No review draft on record for segment(s) ${missingDrafts.join(", ")}. Run "node outreach/outreach.mjs drafts --review" first.`);
  }
  const nowIso = new Date().toISOString();
  state.drafts.approval = {
    by: config.sender.name,
    at: nowIso,
    says,
    segments: segs,
    review: Object.fromEntries(segs.map((seg) => [seg, {
      draftId: state.drafts.review[seg].draftId,
      subject: state.drafts.review[seg].subject,
    }])),
  };
  for (const seg of segs) state.drafts.review[seg].approvedAt = nowIso;
  await saveDrafts(state);
  console.log(`Approval recorded for segment(s) ${segs.join(", ")}.`);
  console.log(`  Approved by: ${config.sender.name}`);
  console.log(`  Words: "${says}"`);
  console.log(`  Time: ${nowIso}`);
  console.log("Nothing was sent by this command.");
}

// ---------- connector batch ----------

async function cmdBatch(config) {
  const sub = args._[1] || "status";
  const state = await loadState(ROOT);
  const batchDir = path.join(ROOT, "out", "batch");
  const planFile = path.join(batchDir, "plan.json");

  if (sub === "plan") {
    const lists = await loadLists(ROOT, config);
    const templates = await loadTemplates(config);
    for (const seg of SEGMENTS) {
      const res = validateTemplate(templates[seg], { linkHost: "orrbiologicals.com" });
      if (!res.ok) throw new Error(`Template ${seg} is not valid: ${res.errors.join(" ")}`);
    }
    const plan = await buildBatchPlan({ lists, templates, state, now: new Date() });
    await fs.mkdir(batchDir, { recursive: true });
    await fs.writeFile(planFile, JSON.stringify(plan, null, 2) + "\n", "utf8");
    const by = {};
    for (const it of plan.items) by[it.segment] = (by[it.segment] || 0) + 1;
    console.log(`Batch plan written: ${planFile}`);
    console.log(`Recipients: ${plan.items.length} (${SEGMENTS.map((s) => `${s}: ${by[s] || 0}`).join(", ")})`);
    console.log(`Approved by ${plan.approvedBy} at ${plan.approvalAt}: "${plan.approvalSays}"`);
    console.log("Plan only. Nothing was sent.");
    return;
  }

  let plan;
  try {
    plan = JSON.parse(await fs.readFile(planFile, "utf8"));
  } catch (e) {
    if (e.code === "ENOENT") throw new Error('No batch plan found. Run "node outreach/outreach.mjs batch plan" first.');
    throw e;
  }

  if (sub === "next") {
    const n = args.n !== undefined ? Number(args.n) : 5;
    if (!Number.isInteger(n) || n < 1 || n > 50) throw new Error("--n must be a whole number from 1 to 50.");
    const skip = args.skip !== undefined ? Number(args.skip) : 0;
    if (!Number.isInteger(skip) || skip < 0) throw new Error("--skip must be a whole number of 0 or more.");
    const pending = pendingBatchItems(plan, state);
    const batch = pending.slice(skip, skip + n).map((it) => ({
      attemptId: it.attemptId, to: it.email, company: it.company, segment: it.segment,
      subject: it.subject, body: it.body,
    }));
    console.log(JSON.stringify({ pending: pending.length, skip, count: batch.length, batch }, null, 2));
    return;
  }

  if (sub === "record") {
    let raw = args.json;
    if (raw === undefined || raw === true) {
      if (!args.file) throw new Error('batch record needs --json \'<results array>\' or --file <path>');
      raw = await fs.readFile(path.resolve(process.cwd(), String(args.file)), "utf8");
    }
    let results;
    try {
      results = JSON.parse(String(raw));
    } catch {
      throw new Error("--json is not valid JSON. Use a JSON array of result objects.");
    }
    if (!Array.isArray(results)) throw new Error("Results must be a JSON array.");
    const summary = await recordBatchResults({ state, plan, results, now: new Date() });
    const pending = pendingBatchItems(plan, state).length;
    console.log(`Recorded: sent ${summary.sent.length}, refused and suppressed ${summary.failedPermanent.length}, retryable ${summary.retryable.length}, skipped ${summary.skipped.length}. Pending: ${pending}`);
    for (const s of summary.sent) console.log(`  SENT [${s.segment}] ${s.company} <${s.email}> ${s.messageId}`);
    for (const f of summary.failedPermanent) console.log(`  REFUSED (suppressed) ${f.company} <${f.email}>: ${f.error}`);
    for (const f of summary.retryable) console.log(`  RETRY ${f.company} <${f.email}>: ${f.error}`);
    for (const s of summary.skipped) console.log(`  SKIPPED ${s.company} <${s.email}>: ${s.reason}`);
    return;
  }

  if (sub === "status") {
    const pending = pendingBatchItems(plan, state);
    const { attempts } = deriveActivity(state.log);
    const sent = attempts.filter((a) => a.types.has("sent"));
    const by = {};
    for (const a of sent) by[a.segment] = (by[a.segment] || 0) + 1;
    console.log(`Plan: ${plan.items.length} recipient(s). Sent: ${sent.length} (${SEGMENTS.map((s) => `${s}: ${by[s] || 0}`).join(", ")}). Pending: ${pending.length}.`);
    const ap = state.drafts.approval;
    console.log(ap ? `Approval: "${ap.says}" by ${ap.by} at ${ap.at} for ${(ap.segments || []).join(", ")}` : "Approval: none");
    return;
  }

  throw new Error('Usage: node outreach/outreach.mjs batch plan | batch next [--n N] | batch record --json \'<json>\' | batch status');
}

// ---------- mailmeteor ----------

async function cmdMailmeteor(config) {
  const sub = args._[1];
  const state = await loadState(ROOT);
  if (sub === "import") {
    const file = args._[2];
    if (!file) throw new Error("Usage: node outreach/outreach.mjs mailmeteor import <report.csv> [--remove-drafts]");
    const text = await fs.readFile(path.resolve(process.cwd(), file), "utf8");
    const reportRows = parseMailmeteorReport(text);
    const removeDrafts = Boolean(args["remove-drafts"]);
    let gmail = null;
    if (removeDrafts) {
      const connected = await connectGmail(config);
      gmail = connected.gmail;
    }
    const summary = await applyMailmeteorImport({ state, reportRows, gmail, removeDrafts });
    console.log("Mailmeteor report imported");
    console.log(`  rows read: ${reportRows.length}`);
    console.log(`  sent: ${summary.sent}`);
    console.log(`  failed or bounced: ${summary.bounced} (new addresses added to bounce list: ${summary.suppressedNew})`);
    console.log(`  ignored: ${summary.ignored}`);
    if (summary.unmatched.length) {
      console.log(`  sent rows with no queued Mailmeteor draft (left open, not marked sent): ${summary.unmatched.join(", ")}`);
    }
    if (removeDrafts) console.log("  Gmail drafts for sent/bounced rows were deleted where a draft ID was known.");
    console.log("\nBounced or failed addresses stay on the bounce list and are never emailed again.");
    return;
  }
  if (sub === "cancel") {
    const file = args._[2];
    if (!file) throw new Error("Usage: node outreach/outreach.mjs mailmeteor cancel <batch.csv>");
    const batchFile = path.resolve(process.cwd(), file);
    const count = await cancelMailmeteorBatch({ state, batchFile });
    const remaining = (state.drafts.prepared || []).filter((d) => d.status === "queued_mailmeteor").length;
    console.log(`Returned ${count} draft(s) from ${batchFile} to "prepared". They were not counted as sent.`);
    console.log("The batch CSV was rewritten with the rows still queued, or removed when none remain.");
    console.log(`Still queued for Mailmeteor: ${remaining}`);
    return;
  }
  throw new Error("Usage: node outreach/outreach.mjs mailmeteor import <report.csv> [--remove-drafts] | mailmeteor cancel <batch.csv>");
}

// ---------- bounce ----------

async function cmdBounce(config) {
  const state = await loadState(ROOT);
  const email = typeof args.email === "string" ? args.email : "";
  if (!email) throw new Error('Usage: node outreach/outreach.mjs bounce --email "name@example.com" [--reason "text"] [--company "Name"]');
  const reason = typeof args.reason === "string" ? args.reason : "Bounced or undeliverable";
  const company = typeof args.company === "string" ? args.company : "";
  const res = await recordBounce({ state, email, reason, company });
  console.log(res.added ? `Added to bounce list: ${res.email}` : `Already on bounce list: ${res.email}`);
  if (res.company) console.log(`  company: ${res.company}`);
  console.log(`  matched a send record: ${res.matchedAttempt ? "yes" : "no"}`);
  if (res.batches?.length) {
    for (const b of res.batches) {
      console.log(b.removed ? `  Mailmeteor batch file removed (no rows left): ${b.file}` : `  Mailmeteor batch file updated (${b.rows} row(s) left): ${b.file}`);
    }
  }
  console.log("  This address will not be emailed again. Any open draft for it is marked bounced.");
}

// ---------- scan-bounces ----------

async function cmdScanBounces(config) {
  const state = await loadState(ROOT);
  const days = args.days !== undefined ? Number(args.days) : 30;
  if (!Number.isInteger(days) || days < 1 || days > 365) throw new Error("--days must be a whole number from 1 to 365.");
  const dryRun = Boolean(args["dry-run"]);
  const { gmail, profile } = await connectGmail(config);
  console.log(`Scanning ${profile.emailAddress} for bounce notices from the last ${days} day(s)...`);
  const query = `(from:mailer-daemon OR from:postmaster OR subject:"Delivery Status Notification" OR subject:"Undeliverable" OR subject:"Delivery delayed") newer_than:${days}d`;
  const ids = await gmail.searchMessageIds(query, 150);
  console.log(`Found ${ids.length} message(s).`);
  let found = 0;
  let added = 0;
  let matched = 0;
  for (const id of ids) {
    let msg;
    try {
      msg = await gmail.getMessageFull(id);
    } catch (e) {
      console.log(`  Could not read message ${id}: ${e.message || e}`);
      continue;
    }
    const subject = msg.payload?.headers?.find((h) => String(h.name).toLowerCase() === "subject")?.value || "";
    const { addresses, delayed } = extractFailureAddresses(msg.payload, subject);
    for (const addr of addresses) {
      found++;
      if (dryRun) {
        console.log(`  would suppress ${addr} (${delayed ? "delayed" : "bounced"}; ${truncate(subject, 60)})`);
        continue;
      }
      const res = await recordBounce({
        state, email: addr,
        reason: delayed ? "Delivery delayed or timed out (Gmail notice)" : "Bounced (Gmail delivery failure notice)",
        source: `Gmail bounce scan: message ${msg.id}`,
      });
      if (res.added) {
        added++;
        console.log(`  suppressed ${addr}${res.company ? ` (${res.company})` : ""}${res.matchedAttempt ? " [matched a draft/send]" : ""}`);
      }
      if (res.matchedAttempt) matched++;
    }
  }
  console.log(`\nDone: ${ids.length} notice(s) read, ${found} address(es) found, ${added} newly added to the bounce list, ${matched} matched to a draft or send.`);
  if (dryRun) console.log("Dry run: nothing was written.");
}

// ---------- help ----------

function printHelp(config) {
  console.log(`Orr Biologicals outreach tool

Usage: node outreach/outreach.mjs <command> [flags]

Commands:
  audit [--live]                 Check lists and letters. --live refetches source pages and re-checks every email.
  dry-run [--n 5] [--segment A|B|C] [--out file]
                                 Preview filled letters for real companies and counts per segment. Sends nothing.
  status                         Show list counts, throttle usage, review drafts, and open drafts.
  drafts --review                Create or update the 3 approval drafts to Cameron (one per segment).
  drafts --merge [--limit N|--all] [--segment A|B|C] [--company text]
                                 Create recipient Gmail drafts from the lists. Default limit ${config?.draftLimitDefault ?? 10}. Sends nothing.
  drafts --refresh [--segment A|B|C]
                                 Rewrite open recipient drafts from the current letters and details.
  approve --by "Cameron Orr" --says "approved" [--segments A,B,C]
                                 Record Cameron's approval of the letter drafts in the state. Sends nothing.
  batch plan                     Build the exact letters for every eligible company in out/batch/plan.json (for connector sends).
  batch next [--n N]             Print the next unsent items (JSON) for sending through the Gmail connector.
  batch record --json '<json>'   Record connector results: sent events, refusals (suppressed), retryable failures.
  batch status                   Show sent and pending counts for the connector batch.
  send                           Preview the send plan. Sends nothing.
  send --live --approved --by "Cameron Orr" [--transport auto|gmail|mailmeteor] [--limit N] [--segment A|B|C]
                                 Send approved recipient drafts. auto = Mailmeteor share first (50/day, 500/month), then Gmail API.
                                 gmail = all direct through the Gmail API. mailmeteor = only write Mailmeteor batch CSVs.
  mailmeteor import <report.csv> [--remove-drafts]
                                 Record Mailmeteor results. Bounced/failed addresses are suppressed; --remove-drafts deletes those Gmail drafts.
  mailmeteor cancel <batch.csv>  Return a Mailmeteor batch's drafts to "prepared" (not counted as sent).
  bounce --email addr [--reason text] [--company name]
                                 Put one address on the bounce list so it is never emailed again.
  scan-bounces [--days 30] [--dry-run]
                                 Read Gmail for bounce and delay notices and suppress the addresses found.
  gmail-auth                     One-time Gmail OAuth helper. Prints the refresh token for outreach/.env.
  help                           Show this text.

Safety: send does nothing without --live --approved --by "Cameron Orr" and an approval on record for each segment. Nothing else sends email by itself.`);
}

// ---------- main ----------

async function main() {
  const command = args._[0] || "help";
  const config = await loadConfig();
  if (command === "help" || args.help || command === "--help") {
    printHelp(config);
    return;
  }
  switch (command) {
    case "audit": return cmdAudit(config);
    case "dry-run": return cmdDryRun(config);
    case "status": return cmdStatus(config);
    case "drafts": return cmdDrafts(config);
    case "approve": return cmdApprove(config);
    case "batch": return cmdBatch(config);
    case "send": return cmdSend(config);
    case "mailmeteor": return cmdMailmeteor(config);
    case "bounce": return cmdBounce(config);
    case "scan-bounces": return cmdScanBounces(config);
    case "gmail-auth": return runGmailAuth(ROOT);
    default:
      throw new Error(`Unknown command "${command}". Run: node outreach/outreach.mjs help`);
  }
}

main().catch((err) => {
  console.error(`\nError: ${err?.message || err}`);
  process.exitCode = 1;
});
