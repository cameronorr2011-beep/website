import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { execFile } from "node:child_process";
import { promisify } from "node:util";

import { parseCsv, parseCsvObjects, toCsv } from "../lib/csv.mjs";
import {
  parseTemplate, validateTemplate, renderTemplate, buildReviewMessage, placeholdersIn, findLinks,
} from "../lib/templates.mjs";
import { loadLists, validateLists } from "../lib/lists.mjs";
import { loadState, saveDrafts, suppressedEmails } from "../lib/state.mjs";
import {
  deriveActivity, computeUsage, classifyRows, buildQueue, planTransport, executeSend,
  setDraftsSaver, parseMailmeteorReport, applyMailmeteorImport, cancelMailmeteorBatch, recordBounce,
} from "../lib/engine.mjs";
import {
  buildRawMessage, base64url, fromBase64url, GmailClient, GmailError, extractFailureAddresses, parseEnvText,
} from "../lib/gmail.mjs";
import { decodePage, pageHasEmail } from "../lib/verify.mjs";
import { approvalCovers, buildBatchPlan, pendingBatchItems, recordBatchResults } from "../lib/batch.mjs";
import { normalizeDomain, normalizeCompany, domainMatches } from "../lib/util.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const execFileAsync = promisify(execFile);
const config = JSON.parse(await fs.readFile(path.join(ROOT, "config.json"), "utf8"));
const NOW = Date.parse("2026-12-30T20:00:00Z");
setDraftsSaver(saveDrafts);

// ---------- helpers ----------

function hoursAgo(h, base = NOW) {
  return new Date(base - h * 3600 * 1000).toISOString();
}

async function freshState() {
  const dir = await fs.mkdtemp(path.join(os.tmpdir(), "outreach-test-"));
  const root = path.join(dir, "root");
  const state = await loadState(root);
  return { dir, root, state };
}

function mkUsage({ mmDay = 0, mmMonth = 0, gmailDay = 0 } = {}) {
  const l = config.limits;
  return {
    mailmeteorDay: mmDay,
    mailmeteorMonth: mmMonth,
    directDay: Math.max(0, gmailDay - mmDay),
    gmailDay,
    mailmeteorDayRemaining: Math.max(0, l.mailmeteorPerDay - mmDay),
    mailmeteorMonthRemaining: Math.max(0, l.mailmeteorPerMonth - mmMonth),
    gmailDayRemaining: Math.max(0, l.gmailRecipientsPerDay - gmailDay),
  };
}

function draftDraft(i, over = {}) {
  return {
    attemptId: `attempt-${i}`, draftId: `draft-${i}`, segment: "A",
    company: `Company ${i}`, domain: `co${i}.example`, companyKey: `co${i}.example`,
    email: `info@co${i}.example`, category: "test", website: `https://co${i}.example`,
    detail: "You make test parts.", subject: "Test subject", status: "prepared",
    createdAt: new Date(NOW).toISOString(), ...over,
  };
}

function row(over = {}) {
  return {
    company: "Acme", website: "https://acme.example", segment: "A", category: "test",
    email: "info@acme.example", alt_emails: "", contact_form_url: "",
    contact_page: "https://acme.example/contact", source_page: "https://acme.example/contact",
    detail: "You make test parts.", verification: "verified_on_source", checked_on: "2026-12-30",
    notes: "", ...over,
  };
}

function normRow(r, seg) {
  const domain = normalizeDomain(r.website);
  return { ...r, __segment: seg, domain, companyKey: domain };
}

function tinyLists(bySeg = {}) {
  const out = {};
  for (const seg of ["A", "B", "C"]) {
    out[seg] = { rows: (bySeg[seg] || []).map((r) => normRow(r, seg)) };
  }
  return out;
}

function fakeGmail({ failOnCall = 0 } = {}) {
  const sent = [];
  const deleted = [];
  let calls = 0;
  return {
    sent, deleted,
    async sendDraft(id) {
      calls++;
      if (failOnCall && calls === failOnCall) throw new Error("simulated Gmail API failure");
      sent.push(id);
      return { messageId: `msg-${id}`, threadId: `th-${id}` };
    },
    async deleteDraft(id) { deleted.push(id); },
  };
}

async function queueEvent(state, d, ts) {
  const ev = {
    ts, type: "queued_mailmeteor", attemptId: d.attemptId, segment: d.segment, company: d.company,
    domain: d.domain, companyKey: d.domain, email: d.email, subject: d.subject, detail: d.detail,
    transport: "mailmeteor", draftId: d.draftId, batchFile: "/tmp/batch.csv",
  };
  state.log.push(ev);
  await fs.mkdir(path.dirname(state.paths.log), { recursive: true });
  await fs.appendFile(state.paths.log, JSON.stringify(ev) + "\n");
}

// ---------- CSV ----------

test("csv: parses quotes, commas, newlines and exposes objects", () => {
  const text = 'a,b,c\r\n"x, y","he said ""hi""","line1\nline2"\r\nplain,2,3\r\n';
  const rows = parseCsv(text);
  assert.equal(rows.length, 3);
  assert.deepEqual(rows[1], ["x, y", 'he said "hi"', "line1\nline2"]);
  const { headers, rows: objs } = parseCsvObjects(text);
  assert.deepEqual(headers, ["a", "b", "c"]);
  assert.equal(objs[0].b, 'he said "hi"');
  assert.equal(objs[0].c, "line1\nline2");
  assert.equal(objs[1].b, "2");
  const out = toCsv(["a", "b", "c"], [objs[0], objs[1]]);
  assert.deepEqual(parseCsvObjects(out).rows, objs);
});

// ---------- templates ----------

test("templates: all three real letters pass validation and render cleanly", async () => {
  for (const seg of ["A", "B", "C"]) {
    const tpl = parseTemplate(await fs.readFile(path.join(ROOT, config.segments[seg].template), "utf8"));
    const res = validateTemplate(tpl, { linkHost: "orrbiologicals.com" });
    assert.deepEqual(res.errors, [], `segment ${seg}: ${res.errors.join(" ")}`);
    assert.equal(res.links.length, 1);
    assert.equal(placeholdersIn(tpl.body).size, 2);
    assert.ok(res.words <= 260);
    assert.ok(tpl.body.trimEnd().endsWith("Cameron Orr\nVista, California\norrbiologicals.com"));
    const filled = renderTemplate(tpl, { company: "Acme Corp", detail: "You make test parts." });
    assert.ok(!/\{\{|\}\}/.test(filled.subject + filled.body));
    assert.ok(filled.body.includes("Hi Acme Corp team,"));
    assert.ok(filled.body.includes("You make test parts."));
    assert.equal(findLinks(filled.body).length, 1);
  }
});

test("templates: validation catches extra links, missing fields, and bad signatures", () => {
  const goodBody = [
    "Hi {{Company}} team,",
    "",
    "Short note. {{Detail}}",
    "",
    "I can send photos and details.",
    "",
    "Cameron Orr",
    "Vista, California",
    "orrbiologicals.com",
  ].join("\n");
  const ok = parseTemplate(`Subject: Hello\n\n${goodBody}\n`);
  assert.equal(validateTemplate(ok).ok, true);
  assert.equal(validateTemplate(parseTemplate(`Subject: Hello\n\n${goodBody} See also https://example.com\n`)).ok, false);
  assert.equal(validateTemplate(parseTemplate(`Subject: Hello\n\n${goodBody.replace("{{Detail}}", "no field")}\n`)).ok, false);
  assert.equal(validateTemplate(parseTemplate(`Subject: Hello\n\n${goodBody.replace("Cameron Orr", "Someone")}\n`)).ok, false);
  assert.equal(validateTemplate(parseTemplate(`Subject: Hello\n\n${goodBody.replace("{{Company}}", "{{CompanyName}}")}\n`)).ok, false);
  assert.throws(() => parseTemplate("No subject here\n\nbody"));
  assert.throws(() => renderTemplate(ok, { company: "Acme", detail: "" }));
  assert.throws(() => renderTemplate(ok, { company: "Ac{{me}}", detail: "x" }));
});

test("review message contains the exact letter and the fill-in example", async () => {
  const tpl = parseTemplate(await fs.readFile(path.join(ROOT, config.segments.A.template), "utf8"));
  const msg = buildReviewMessage({
    segment: "A", segName: config.segments.A.name, tpl,
    exampleCompany: "ASUS", exampleDetail: "Your Education Loaner Program supports esports and STEAM classrooms.",
    approvalNote: "Cameron: approve this letter.",
  });
  assert.equal(msg.subject, "Approval needed: Segment A letter (computer hardware)");
  assert.ok(msg.body.includes("Cameron: approve this letter."));
  assert.ok(msg.body.includes('{{Company}} = "ASUS"'));
  assert.ok(msg.body.includes(`Subject: ${tpl.subject}`));
  assert.ok(msg.body.includes(tpl.body.trimEnd()));
});

// ---------- real lists and state ----------

test("real lists pass static validation and keep the expected counts", async () => {
  const lists = await loadLists(ROOT, config);
  const state = await loadState(ROOT);
  const v = validateLists(lists, { suppressions: state.suppressions, priorContacts: state.priorContacts });
  assert.deepEqual(v.errors, []);
  assert.deepEqual(v.stats.A, { rows: 42, verifiedEmails: 34, manualOnly: 8, priorContactsSkipped: 0 });
  // After the batch, two addresses bounced (Triton AI and Instant Ocean) and became contact-form rows.
  assert.deepEqual(v.stats.B, { rows: 26, verifiedEmails: 24, manualOnly: 2, priorContactsSkipped: 0 });
  assert.deepEqual(v.stats.C, { rows: 77, verifiedEmails: 70, manualOnly: 7, priorContactsSkipped: 14 });
  assert.equal(state.suppressions.entries.length, 12);
  assert.equal(state.log.filter((e) => e.type === "sent").length, 117);
  assert.equal(state.log.filter((e) => e.type === "bounced").length, 2);
  // The 2026-12-30/31 batch sent all 117 emails and closed every record.
  const records = state.drafts.prepared || [];
  assert.equal(records.length, 117);
  assert.equal(records.filter((d) => d.status === "sent").length, 117);
  assert.equal(records.filter((d) => d.status !== "sent").length, 0);
});

test("real queues: first five per segment are ready, prior contacts are skipped, named re-contacts are allowed", async () => {
  const lists = await loadLists(ROOT, config);
  const state = await loadState(ROOT);
  state.drafts = { review: {}, prepared: [] };
  state.log = [];
  const q = buildQueue(lists, state);

  assert.deepEqual(q.eligible.filter((r) => r.segment === "A").slice(0, 5).map((r) => r.company), ["ASUS", "MSI", "iBUYPOWER", "Cooler Master", "Free Geek"]);
  assert.deepEqual(q.eligible.filter((r) => r.segment === "B").slice(0, 5).map((r) => r.company), [
    "Industrial Plankton", "Photon Systems Instruments (PSI)", "Qubit Systems",
    "Pentair Aquatic Eco-Systems (Pentair AES)", "Turner Designs (Solinst Water Technologies)",
  ]);
  assert.deepEqual(q.eligible.filter((r) => r.segment === "C").slice(0, 5).map((r) => r.company), [
    "Atlas Scientific", "DFRobot", "Waveform Lighting", "Alita", "UTEX Culture Collection of Algae",
  ]);
  for (const r of q.eligible.slice(0, 15)) assert.ok(r.email, `${r.company} needs an email`);
  // Two of the 117 verified addresses bounced after the batch and are now contact-form only.
  assert.equal(q.eligible.length + q.drafted.length, 115);
  assert.equal(q.manual.length, 16);
  assert.equal(q.skipped.length, 14);
  assert.ok(q.skipped.every((r) => r.segment === "C" && r.skipKind === "prior_contact" && r.reason.startsWith("already emailed 2026-12-27")));

  // all 10 named re-contacts are on the lists; 9 have a usable corrected address and 1 is contact-form only
  const allowed = state.priorContacts.recontactAllowed.map((x) => x.domain);
  const named = q.all.filter((r) => allowed.some((d) => domainMatches(r.domain, d) || domainMatches(d, r.domain)));
  assert.equal(named.length, 10);
  assert.equal(named.filter((r) => r.status === "eligible").length, 8);
  assert.deepEqual(named.filter((r) => r.status === "manual").map((r) => r.company), ["Triton AI (Triton Algae Innovations)", "Continuum Aquatics"]);
  // no bad Dec 27 address is used anywhere
  const suppressed = suppressedEmails(state);
  for (const r of q.eligible) assert.equal(suppressed.has(r.email), false, `${r.company} uses a suppressed address`);
});

test("a suppressed address removes a row from the ready pool but an alternate address still works", () => {
  const state = {
    suppressions: { entries: [{ email: "info@one.example" }, { email: "sales@two.example" }, { email: "old@three.example" }] },
    priorContacts: { contacts: [], recontactAllowed: [] }, drafts: { prepared: [] }, log: [],
  };
  const lists = tinyLists({
    A: [
      row({ company: "One", email: "info@one.example" }),
      row({ company: "Two", website: "https://two.example", email: "sales@two.example", contact_form_url: "https://two.example/contact" }),
      row({ company: "Three", website: "https://three.example", email: "sales@three.example", alt_emails: "old@three.example" }),
      row({ company: "Four", website: "https://four.example", email: "" }),
      row({ company: "Five", website: "https://five.example", email: "sales@two.example" }),
    ],
  });
  const all = classifyRows(lists, state);
  assert.equal(all[0].status, "skip");
  assert.equal(all[1].status, "manual");
  assert.equal(all[2].status, "eligible");
  assert.equal(all[2].email, "sales@three.example");
  assert.equal(all[3].status, "manual");
  assert.equal(all[4].status, "skip");
  assert.match(all[4].reason, /duplicate/);
});

// ---------- throttle ----------

test("planTransport: auto fills Mailmeteor first (50/day), then Gmail; limits cap the rest", () => {
  const drafts = Array.from({ length: 60 }, (_, i) => draftDraft(i));
  const auto = planTransport(drafts, mkUsage(), config, "auto");
  assert.equal(auto.assignments.filter((a) => a.transport === "mailmeteor").length, 50);
  assert.equal(auto.assignments.filter((a) => a.transport === "gmail").length, 10);
  assert.equal(auto.skipped.length, 0);

  const mmFull = planTransport(drafts, mkUsage({ mmDay: 50, mmMonth: 50, gmailDay: 50 }), config, "auto");
  assert.equal(mmFull.assignments.filter((a) => a.transport === "mailmeteor").length, 0);
  assert.equal(mmFull.assignments.filter((a) => a.transport === "gmail").length, 60);

  const nearGmail = planTransport(drafts, mkUsage({ gmailDay: 495 }), config, "auto");
  assert.equal(nearGmail.assignments.length, 5);
  assert.equal(nearGmail.assignments.every((a) => a.transport === "mailmeteor"), true);
  assert.equal(nearGmail.skipped.length, 55);
  assert.match(nearGmail.skipped[0].reason, /Gmail daily/);

  const gmailOnly = planTransport(drafts, mkUsage(), config, "gmail");
  assert.equal(gmailOnly.assignments.length, 60);
  assert.ok(gmailOnly.assignments.every((a) => a.transport === "gmail"));

  const mmOnly = planTransport(drafts, mkUsage(), config, "mailmeteor");
  assert.equal(mmOnly.assignments.length, 50);
  assert.equal(mmOnly.skipped.length, 10);

  const mmMonthFull = planTransport(drafts, mkUsage({ mmMonth: 500, mmDay: 0, gmailDay: 0 }), config, "mailmeteor");
  assert.equal(mmMonthFull.assignments.length, 0);

  const monthCap = planTransport(drafts, mkUsage({ mmDay: 0, mmMonth: 480 }), config, "auto");
  assert.equal(monthCap.assignments.filter((a) => a.transport === "mailmeteor").length, 20);
  assert.equal(monthCap.assignments.filter((a) => a.transport === "gmail").length, 40);
});

test("usage windows: 24 h day, 30 day month, canceled queues do not count", () => {
  const log = [
    { ts: hoursAgo(3), type: "queued_mailmeteor", attemptId: "mm-day", domain: "a.example", companyKey: "a.example" },
    { ts: hoursAgo(30), type: "queued_mailmeteor", attemptId: "mm-month", domain: "b.example", companyKey: "b.example" },
    { ts: hoursAgo(2), type: "sent", attemptId: "direct-day", domain: "c.example", companyKey: "c.example" },
    { ts: hoursAgo(26), type: "sent", attemptId: "direct-old", domain: "d.example", companyKey: "d.example" },
    { ts: hoursAgo(40), type: "queued_mailmeteor", attemptId: "mm-cancel", domain: "e.example", companyKey: "e.example" },
    { ts: hoursAgo(39), type: "mailmeteor_canceled", attemptId: "mm-cancel", domain: "e.example", companyKey: "e.example" },
    { ts: hoursAgo(24 * 31), type: "queued_mailmeteor", attemptId: "mm-31d", domain: "f.example", companyKey: "f.example" },
  ];
  const u = computeUsage(log, NOW, config);
  assert.equal(u.mailmeteorDay, 1);
  assert.equal(u.mailmeteorMonth, 2);
  assert.equal(u.directDay, 1);
  assert.equal(u.gmailDay, 2);
  const { contactedDomains } = deriveActivity(log);
  assert.equal(contactedDomains.has("a.example"), true);
  assert.equal(contactedDomains.has("e.example"), false);
  assert.equal(contactedDomains.has("c.example"), true);
});

test("a canceled Mailmeteor draft is not contacted; queuing it again counts from the new queue time", async () => {
  const { root, state } = await freshState();
  const d = draftDraft(1, { status: "queued_mailmeteor", batchFile: "/tmp/batch-old.csv" });
  state.drafts.prepared.push(d);
  await queueEvent(state, d, hoursAgo(72));
  await saveDrafts(state);
  let activity = deriveActivity(state.log);
  assert.equal(activity.contactedDomains.has(d.domain), true);

  const count = await cancelMailmeteorBatch({ state, batchFile: "/tmp/batch-old.csv", now: new Date(NOW - 48 * 3600 * 1000) });
  assert.equal(count, 1);
  assert.equal(d.status, "prepared");
  activity = deriveActivity(state.log);
  assert.equal(activity.contactedDomains.has(d.domain), false);
  assert.equal(computeUsage(state.log, NOW, config).mailmeteorDay, 0);
  assert.equal(computeUsage(state.log, NOW, config).mailmeteorMonth, 0);

  const mmDir = path.join(root, "out", "mailmeteor");
  const res = await executeSend({
    state, config, prepared: state.drafts.prepared, usage: computeUsage(state.log, NOW, config),
    transport: "auto", gmail: fakeGmail(), mailmeteorDir: mmDir, now: new Date(NOW),
  });
  assert.equal(res.queued.length, 1);
  assert.equal(d.status, "queued_mailmeteor");
  const u = computeUsage(state.log, NOW, config);
  assert.equal(u.mailmeteorDay, 1, "requeued draft counts in today's window");
  assert.equal(u.mailmeteorMonth, 1);
  const reloaded = await loadState(root);
  assert.equal(reloaded.drafts.prepared[0].status, "queued_mailmeteor");
  assert.equal(reloaded.log.filter((e) => e.type === "queued_mailmeteor").length, 2);
});

// ---------- sending ----------

test("executeSend auto: queues two Mailmeteor rows as CSV and sends the rest through the Gmail API", async () => {
  const { dir, root, state } = await freshState();
  const limits = { ...config.limits, mailmeteorPerDay: 2, mailmeteorPerMonth: 3 };
  const cfg = { ...config, limits };
  for (let i = 1; i <= 3; i++) state.drafts.prepared.push(draftDraft(i));
  await saveDrafts(state);
  const gmail = fakeGmail();
  const mmDir = path.join(dir, "out", "mailmeteor");
  const res = await executeSend({
    state, config: cfg, prepared: state.drafts.prepared, usage: computeUsage(state.log, NOW, cfg),
    transport: "auto", gmail, mailmeteorDir: mmDir, now: new Date(NOW),
  });
  assert.equal(res.batches.length, 1);
  assert.equal(res.batches[0].count, 2);
  assert.deepEqual(res.queued.map((q) => q.company), ["Company 1", "Company 2"]);
  assert.deepEqual(res.sent.map((s) => s.company), ["Company 3"]);
  assert.deepEqual(gmail.sent, ["draft-3"]);
  assert.equal(state.drafts.prepared[0].status, "queued_mailmeteor");
  assert.equal(state.drafts.prepared[1].status, "queued_mailmeteor");
  assert.equal(state.drafts.prepared[2].status, "sent");

  const csv = parseCsvObjects(await fs.readFile(res.batches[0].file, "utf8"));
  assert.deepEqual(csv.headers, ["Email", "Company", "Detail", "Segment", "Category", "Website"]);
  assert.equal(csv.rows.length, 2);
  assert.deepEqual(csv.rows[0], {
    Email: "info@co1.example", Company: "Company 1", Detail: "You make test parts.",
    Segment: "A", Category: "test", Website: "https://co1.example",
  });

  const usage = computeUsage(state.log, NOW, cfg);
  assert.equal(usage.mailmeteorDay, 2);
  assert.equal(usage.directDay, 1);
  assert.equal(usage.gmailDay, 3);
  const types = state.log.map((e) => e.type);
  assert.equal(types.filter((t) => t === "queued_mailmeteor").length, 2);
  assert.equal(types.filter((t) => t === "sent").length, 1);
  const { contactedDomains } = deriveActivity(state.log);
  assert.equal(contactedDomains.size, 3);

  const reloaded = await loadState(root);
  assert.deepEqual(reloaded.drafts.prepared.map((d) => d.status), ["queued_mailmeteor", "queued_mailmeteor", "sent"]);
  assert.equal(reloaded.log.length, 3);

  // second run with the same drafts: nothing is sent twice
  const again = await executeSend({
    state, config: cfg, prepared: state.drafts.prepared.filter((d) => d.status === "prepared"),
    usage: computeUsage(state.log, NOW, cfg), transport: "auto", gmail, mailmeteorDir: mmDir, now: new Date(NOW),
  });
  assert.equal(again.sent.length + again.queued.length, 0);
});

test("executeSend gmail: stops on an API error and keeps completed sends saved", async () => {
  const { dir, root, state } = await freshState();
  state.drafts.prepared.push(draftDraft(1), draftDraft(2));
  await saveDrafts(state);
  const gmail = fakeGmail({ failOnCall: 2 });
  await assert.rejects(
    executeSend({
      state, config, prepared: state.drafts.prepared, usage: computeUsage(state.log, NOW, config),
      transport: "gmail", gmail, mailmeteorDir: path.join(dir, "mm"), now: new Date(NOW),
    }),
    /simulated Gmail API failure/,
  );
  assert.deepEqual(gmail.sent, ["draft-1"]);
  assert.equal(state.drafts.prepared[0].status, "sent");
  assert.equal(state.drafts.prepared[1].status, "prepared");
  const reloaded = await loadState(root);
  assert.deepEqual(reloaded.drafts.prepared.map((d) => d.status), ["sent", "prepared"]);
  assert.equal(reloaded.log.filter((e) => e.type === "sent").length, 1);
  assert.equal(reloaded.log[0].messageId, "msg-draft-1");
});

// ---------- Mailmeteor results ----------

test("parseMailmeteorReport accepts common header names", () => {
  const rows = parseMailmeteorReport("Email,Status,Reason\nA@B.example,Sent,\nc@d.example,Bounced,550 no such user\n");
  assert.deepEqual(rows, [
    { email: "a@b.example", status: "Sent", reason: "" },
    { email: "c@d.example", status: "Bounced", reason: "550 no such user" },
  ]);
  assert.equal(parseMailmeteorReport("recipient_email,result\na@b.example,delivered\n")[0].email, "a@b.example");
  assert.throws(() => parseMailmeteorReport("foo,bar\n1,2\n"), /email column and a status column/);
});

test("Mailmeteor import: sent rows close the draft, failed rows are suppressed and never emailed again", async () => {
  const { root, state } = await freshState();
  const good = draftDraft(1, { company: "Good Co", domain: "good.example", companyKey: "good.example", email: "info@good.example", status: "queued_mailmeteor" });
  const bad = draftDraft(2, { company: "Bad Co", domain: "bad.example", companyKey: "bad.example", email: "info@bad.example", status: "queued_mailmeteor" });
  state.drafts.prepared.push(good, bad);
  await saveDrafts(state);
  const before = state.log.length;
  const gmail = fakeGmail();
  const reportRows = parseMailmeteorReport(
    "Email,Status,Reason\ninfo@good.example,Delivered,\ninfo@bad.example,Bounced,550 mailbox not found\nghost@nowhere.example,Bounced,550 no such user\nunknown@other.example,Sent,\n",
  );
  const summary = await applyMailmeteorImport({ state, reportRows, gmail, removeDrafts: true, now: new Date(NOW) });
  assert.deepEqual(
    { sent: summary.sent, bounced: summary.bounced, ignored: summary.ignored, matched: summary.matched, suppressedNew: summary.suppressedNew },
    { sent: 1, bounced: 2, ignored: 0, matched: 2, suppressedNew: 2 },
  );
  assert.deepEqual(summary.unmatched, ["unknown@other.example"]);
  assert.equal(good.status, "sent");
  assert.equal(bad.status, "bounced");
  assert.deepEqual(gmail.deleted.sort(), ["draft-1", "draft-2"]);

  const sup = state.suppressions.entries;
  assert.equal(sup.length, 2);
  assert.equal(sup[0].email, "info@bad.example");
  assert.match(sup[0].reason, /550 mailbox not found/);
  assert.equal(sup[1].email, "ghost@nowhere.example", "a failed address is suppressed even with no matching draft");
  assert.equal(sup[1].company, "");
  assert.equal(state.log.slice(before).map((e) => e.type).sort().join(","), "bounced,mailmeteor_failed,mailmeteor_sent");

  // the bounced address is blocked in future lists
  const lists = tinyLists({
    A: [
      row({ company: "Bad Co", website: "https://bad.example", email: "info@bad.example" }),
      row({ company: "Good Co", website: "https://good.example", email: "info@good.example" }),
    ],
  });
  const fresh = classifyRows(lists, { ...state, log: [] });
  assert.equal(fresh[0].status, "skip");
  assert.match(fresh[0].reason, /suppressed/);
  assert.equal(fresh[1].status, "eligible");
  const withLog = classifyRows(lists, state);
  assert.equal(withLog[0].status, "skip");
  assert.equal(withLog[1].status, "skip");
  assert.match(withLog[1].reason, /already contacted/);

  const reloaded = await loadState(root);
  assert.equal(reloaded.suppressions.entries[0].email, "info@bad.example");
  assert.deepEqual(reloaded.drafts.prepared.map((d) => d.status), ["sent", "bounced"]);
});

test("Mailmeteor import never closes a draft that was not queued for Mailmeteor", async () => {
  const { state } = await freshState();
  const open = draftDraft(1, { email: "open@open.example", domain: "open.example", companyKey: "open.example", status: "prepared" });
  state.drafts.prepared.push(open);
  await saveDrafts(state);
  const reportRows = parseMailmeteorReport("Email,Status,Reason\nopen@open.example,Sent,\nghost@nowhere.example,Failed,550 no such user\n");
  const summary = await applyMailmeteorImport({ state, reportRows, now: new Date(NOW) });
  assert.equal(open.status, "prepared");
  assert.equal(summary.sent, 0);
  assert.deepEqual(summary.unmatched, ["open@open.example"]);
  assert.equal(summary.bounced, 1);
  assert.deepEqual(state.suppressions.entries.map((e) => e.email), ["ghost@nowhere.example"]);
  assert.equal(state.log.filter((e) => e.type === "mailmeteor_sent").length, 0);
  assert.equal(state.log.filter((e) => e.type === "bounced").length, 1);
});

test("bounce and cancel keep the Mailmeteor batch CSV in step with the queue", async () => {
  const { dir, state } = await freshState();
  const cfg = { ...config, limits: { ...config.limits, mailmeteorPerDay: 4 } };
  state.drafts.prepared.push(
    draftDraft(1, { email: "a@co1.example" }), draftDraft(2, { email: "b@co2.example" }), draftDraft(3, { email: "c@co3.example" }),
  );
  await saveDrafts(state);
  const mmDir = path.join(dir, "mm");
  const queued = await executeSend({
    state, config: cfg, prepared: state.drafts.prepared, usage: computeUsage(state.log, NOW, cfg),
    transport: "mailmeteor", gmail: null, mailmeteorDir: mmDir, now: new Date(NOW),
  });
  assert.equal(queued.batches.length, 1);
  const file = queued.batches[0].file;
  const batchEmails = async () => parseCsvObjects(await fs.readFile(file, "utf8")).rows.map((r) => r.Email);
  assert.deepEqual(await batchEmails(), ["a@co1.example", "b@co2.example", "c@co3.example"]);

  await recordBounce({ state, email: "a@co1.example", now: new Date(NOW) });
  assert.equal(state.drafts.prepared[0].status, "bounced");
  assert.deepEqual(await batchEmails(), ["b@co2.example", "c@co3.example"]);

  const canceled = await cancelMailmeteorBatch({ state, batchFile: file, now: new Date(NOW) });
  assert.equal(canceled, 2);
  await assert.rejects(fs.stat(file), { code: "ENOENT" });
  assert.deepEqual(state.drafts.prepared.map((d) => d.status), ["bounced", "prepared", "prepared"]);
});

test("cancel then Gmail send counts one email once, as a direct send", async () => {
  const { dir, state } = await freshState();
  const d = draftDraft(1, { status: "queued_mailmeteor", batchFile: path.join(os.tmpdir(), "old-batch.csv") });
  state.drafts.prepared.push(d);
  await queueEvent(state, d, hoursAgo(1));
  await saveDrafts(state);
  await cancelMailmeteorBatch({ state, batchFile: d.batchFile, now: new Date(NOW - 30 * 60 * 1000) });
  assert.equal(d.status, "prepared");
  const gmail = fakeGmail();
  const res = await executeSend({
    state, config, prepared: state.drafts.prepared, usage: computeUsage(state.log, NOW - 10 * 60 * 1000, config),
    transport: "gmail", gmail, mailmeteorDir: path.join(dir, "mm"), now: new Date(NOW),
  });
  assert.equal(res.sent.length, 1);
  assert.equal(d.status, "sent");
  const u = computeUsage(state.log, NOW, config);
  assert.deepEqual({ mailmeteorDay: u.mailmeteorDay, mailmeteorMonth: u.mailmeteorMonth, directDay: u.directDay, gmailDay: u.gmailDay }, { mailmeteorDay: 0, mailmeteorMonth: 0, directDay: 1, gmailDay: 1 });
});

// ---------- bounces ----------

test("recordBounce suppresses an address, logs it, and pulls any open draft", async () => {
  const { root, state } = await freshState();
  const d = draftDraft(1, { company: "Acme", domain: "acme.example", companyKey: "acme.example", email: "info@acme.example" });
  state.drafts.prepared.push(d);
  await saveDrafts(state);
  const res = await recordBounce({ state, email: "INFO@acme.example", reason: "550 user unknown", now: new Date(NOW) });
  assert.equal(res.added, true);
  assert.equal(res.matchedAttempt, true);
  assert.equal(res.markedDrafts, 1);
  assert.equal(d.status, "bounced");
  assert.equal(state.suppressions.entries[0].email, "info@acme.example");
  assert.equal(state.suppressions.entries[0].date, "2026-12-30");
  const ev = state.log.find((e) => e.type === "bounced");
  assert.equal(ev.email, "info@acme.example");
  assert.equal(ev.attemptId, "attempt-1");

  const again = await recordBounce({ state, email: "info@acme.example", now: new Date(NOW) });
  assert.equal(again.added, false);
  assert.equal(state.suppressions.entries.length, 1);
  await assert.rejects(recordBounce({ state, email: "not-an-address", now: new Date(NOW) }), /Not a valid email/);

  const reloaded = await loadState(root);
  assert.equal(reloaded.drafts.prepared[0].status, "bounced");
  assert.equal(reloaded.suppressions.entries.length, 1);
});

// ---------- Gmail helpers ----------

test("gmail MIME builder: headers, unicode subject, and body round trip", () => {
  const body = "Hello Acme team,\n\nLine with an em dash — and more.\n\nCameron Orr\nVista, California\norrbiologicals.com\n";
  const raw = buildRawMessage({ fromName: "Cameron Orr", fromEmail: "cameronorr2011@gmail.com", to: "info@acme.example", subject: "Open-source project (Algaephyte) — request", body });
  assert.ok(!/[+/=]/.test(raw), "base64url must be URL safe");
  const mime = fromBase64url(raw);
  assert.ok(mime.startsWith("From: Cameron Orr <cameronorr2011@gmail.com>\r\n"));
  assert.ok(mime.includes("\r\nTo: <info@acme.example>\r\n"));
  assert.ok(mime.includes("Subject: =?UTF-8?B?"));
  assert.ok(mime.includes('Content-Type: text/plain; charset="UTF-8"'));
  const encodedBody = mime.split("\r\n\r\n")[1].replace(/\r\n/g, "");
  assert.equal(Buffer.from(encodedBody, "base64").toString("utf8"), body);
  assert.throws(() => buildRawMessage({ fromName: "x", fromEmail: "a@b.example", to: "bad", subject: "s", body: "b" }));
  assert.throws(() => buildRawMessage({ fromName: "x", fromEmail: "a@b.example", to: "a@b.example\r\nBcc: c@d.example", subject: "s", body: "b" }));
});

test("gmail client: token refresh, sender check, draft create and send", async () => {
  const calls = [];
  const fakeFetch = async (url, opts = {}) => {
    calls.push({ url, opts });
    if (url === "https://oauth2.googleapis.com/token") {
      return new Response(JSON.stringify({ access_token: "tok-1", expires_in: 3600 }), { status: 200 });
    }
    if (url.endsWith("/users/me/profile")) {
      return new Response(JSON.stringify({ emailAddress: "cameronorr2011@gmail.com" }), { status: 200 });
    }
    if (url.endsWith("/users/me/drafts") && opts.method === "POST") {
      return new Response(JSON.stringify({ id: "draft-9", message: { id: "msg-9", threadId: "th-9" } }), { status: 200 });
    }
    if (url.endsWith("/drafts/send")) {
      return new Response(JSON.stringify({ id: "msg-10", threadId: "th-9" }), { status: 200 });
    }
    return new Response("{}", { status: 200 });
  };
  const gmail = new GmailClient({
    clientId: "cid", clientSecret: "sec", refreshToken: "ref", senderEmail: "cameronorr2011@gmail.com",
    fetchImpl: fakeFetch,
  });
  const profile = await gmail.assertSender();
  assert.equal(profile.emailAddress, "cameronorr2011@gmail.com");
  const created = await gmail.createDraft({ to: "info@acme.example", subject: "Hi", body: "Hello there\n" });
  assert.deepEqual(created, { draftId: "draft-9", messageId: "msg-9", threadId: "th-9" });
  const sent = await gmail.sendDraft("draft-9");
  assert.equal(sent.messageId, "msg-10");
  const tokenCall = calls.find((c) => c.url.includes("oauth2"));
  assert.match(tokenCall.opts.body, /grant_type=refresh_token/);
  assert.equal(calls.filter((c) => c.url.includes("oauth2")).length, 1, "token is cached");
  const sendCall = calls.find((c) => c.url.endsWith("/drafts/send"));
  assert.equal(sendCall.opts.method, "POST");
  assert.deepEqual(JSON.parse(sendCall.opts.body), { id: "draft-9" });
  assert.equal(sendCall.opts.headers.Authorization, "Bearer tok-1");
  const createCall = calls.find((c) => c.url.endsWith("/users/me/drafts"));
  const raw = JSON.parse(createCall.opts.body).message.raw;
  assert.ok(fromBase64url(raw).includes("To: <info@acme.example>"));

  const wrong = new GmailClient({ clientId: "cid", clientSecret: "sec", refreshToken: "ref", senderEmail: "someone@else.example", fetchImpl: fakeFetch });
  await assert.rejects(wrong.assertSender(), (err) => err instanceof GmailError && /belongs to cameronorr2011@gmail.com/.test(err.message));
});

test("bounce notice parsing finds the failed recipient and flags delays", () => {
  const dsn = [
    "Reporting-MTA: dns; googlemail.com",
    "",
    "Final-Recipient: rfc822; Info@Bad.example",
    "Action: failed",
    "Status: 5.1.1",
  ].join("\r\n");
  const payload = {
    mimeType: "multipart/report",
    headers: [{ name: "Subject", value: "Delivery Status Notification (Failure)" }],
    parts: [
      { mimeType: "text/plain", body: { data: base64url(Buffer.from("Delivery failed.")) } },
      { mimeType: "message/delivery-status", body: { data: base64url(Buffer.from(dsn)) } },
    ],
  };
  const res = extractFailureAddresses(payload);
  assert.deepEqual(res, { addresses: ["info@bad.example"], delayed: false });

  const delayed = extractFailureAddresses(
    {
      mimeType: "text/plain",
      headers: [{ name: "Subject", value: "Delivery Status Notification (Delay)" }],
      body: { data: base64url(Buffer.from("Your message to slow@maybe.example hasn't been delivered yet.")) },
    },
  );
  assert.deepEqual(delayed, { addresses: ["slow@maybe.example"], delayed: true });
});

test("env parsing, page decoding, and email helpers", () => {
  const env = parseEnvText('# comment\nA=1\nB="two words"\nC=\n');
  assert.deepEqual(env, { A: "1", B: "two words", C: "" });

  const page = { body: '<p>sales (at) acme (dot) com</p> <p>support [at] acme [dot] org</p> j\u0040k.example' };
  assert.equal(pageHasEmail(page, "sales@acme.com"), true);
  assert.equal(pageHasEmail(page, "support@acme.org"), true);
  assert.equal(pageHasEmail(page, "jk@example.com"), false);
  // Cloudflare email protection: XOR each byte after the first with the first byte
  const key = 0x45;
  const cfHex = [key, ...[..."info@example.com"].map((c) => c.charCodeAt(0) ^ key)].map((b) => b.toString(16).padStart(2, "0")).join("");
  const cf = decodePage(`<span data-cfemail="${cfHex}">Email</span>`);
  assert.equal(pageHasEmail({ body: cf }, "info@example.com"), true);
  // HTML numeric entities (decimal and hex) used in mailto links
  const entities = decodePage("&#105;&#110;&#102;&#111;&#64;alita.com and &#x73;&#x61;&#x6c;&#x65;&#x73;&#64;seachem.com");
  assert.equal(pageHasEmail({ body: entities }, "info@alita.com"), true);
  assert.equal(pageHasEmail({ body: entities }, "sales@seachem.com"), true);
  assert.equal(pageHasEmail({ body: "no contact here" }, "info@acme.example"), false);

  assert.equal(normalizeDomain("https://www.Example.com/Path?x=1"), "example.com");
  assert.equal(normalizeCompany("Acme Corporation, Inc."), "acme");
  assert.equal(normalizeCompany("Ward's Science"), "wards science");
  assert.equal(normalizeCompany("Wards Science"), "wards science");
  assert.equal(normalizeCompany("Acme (US) LLC"), "acme");
  assert.equal(domainMatches("ncma.bigelow.org", "bigelow.org"), true);
  assert.equal(domainMatches("notbigelow.org", "bigelow.org"), false);
});

test("approval record covers segments; batch plan renders exact approved letters for the 115 eligible rows", async () => {
  const live = await loadState(ROOT);
  const approval = { by: "Cameron Orr", at: "2026-12-31T00:00:00.000Z", says: "approvalled all", segments: ["A", "B", "C"] };
  // The original batch had 117 rows; 2 addresses later bounced and their rows are now contact-form only.
  const base = { suppressions: live.suppressions, priorContacts: live.priorContacts, log: [] };
  const approved = { ...base, drafts: { review: live.drafts.review, prepared: [], approval } };
  const unapproved = { ...base, drafts: { review: live.drafts.review, prepared: [], approval: null } };

  assert.equal(approvalCovers(unapproved, ["A", "B", "C"]).ok, false);
  assert.equal(approvalCovers(approved, ["A", "B", "C"]).ok, true);
  assert.deepEqual(approvalCovers({ drafts: { approval: { ...approval, segments: ["A"] } } }, ["A", "B"]).missing, ["B"]);

  const lists = await loadLists(ROOT, config);
  const templates = {};
  for (const seg of ["A", "B", "C"]) {
    templates[seg] = parseTemplate(await fs.readFile(path.join(ROOT, config.segments[seg].template), "utf8"));
  }
  const plan = await buildBatchPlan({ lists, templates, state: approved, now: new Date(NOW) });
  assert.equal(plan.count, 115);
  const count = (s) => plan.items.filter((it) => it.segment === s).length;
  assert.deepEqual([count("A"), count("B"), count("C")], [34, 24, 57]);
  assert.equal(new Set(plan.items.map((it) => it.email)).size, 115);
  assert.equal(new Set(plan.items.map((it) => it.attemptId)).size, 115);
  assert.equal(plan.approvedBy, "Cameron Orr");
  assert.equal(plan.approvalSays, "approvalled all");
  for (const it of plan.items) {
    assert.ok(!/\{\{|\}\}/.test(it.subject + it.body), `${it.company} has an unresolved merge field`);
    assert.ok(it.body.includes(`Hi ${it.company} team,`), `${it.company} greeting`);
    assert.ok(it.body.includes(it.detail), `${it.company} detail`);
    assert.ok(it.body.trimEnd().endsWith("Cameron Orr\nVista, California\norrbiologicals.com"));
  }
  const first = plan.items[0];
  assert.equal(first.company, "ASUS");
  assert.equal(first.email, "b4b@asus.com");
  assert.equal(first.subject, "Can your hardware help me teach AI for beginners?");
  assert.equal(first.body, templates.A.body.replace(/\{\{\s*company\s*\}\}/gi, "ASUS").replace(/\{\{\s*detail\s*\}\}/gi, first.detail));
  assert.equal(plan.items.find((it) => it.company.startsWith("Pentair Aquatic")).email, "paes.general@pentair.com");
  assert.equal(plan.items.some((it) => it.email === "info@hannainst.com" || it.company === "Continuum Aquatics"), false);
  // The 2 bounced companies are contact-form only now and never appear in a new plan.
  assert.equal(plan.items.some((it) => it.company === "Triton AI (Triton Algae Innovations)" || it.company === "Instant Ocean"), false);
  await assert.rejects(buildBatchPlan({ lists, templates, state: unapproved, now: new Date(NOW) }), /Approval on record does not cover/);
});

test("connector batch record: logs sent, suppresses refusals, keeps retryable items pending, never logs twice", async () => {
  const { root, state } = await freshState();
  const mk = (i, email, seg = "A") => ({
    index: i, attemptId: `b-att-${i}`, segment: seg, company: `Co ${i}`, domain: `co${i}.example`,
    companyKey: `co${i}.example`, email, category: "test", website: `https://co${i}.example`,
    detail: "You make test parts.", subject: "Subj", body: `Body ${i}`,
  });
  const plan = { items: [mk(1, "info@co1.example"), mk(2, "info@co2.example"), mk(3, "info@co3.example", "B"), mk(4, "info@co4.example")] };
  assert.equal(pendingBatchItems(plan, state).length, 4);

  const summary = await recordBatchResults({ state, plan, now: new Date(NOW), results: [
    { attemptId: "b-att-1", ok: true, messageId: "msg-1", threadId: "th-1" },
    { attemptId: "b-att-2", ok: false, retryable: false, error: "Invalid recipient (400)" },
    { attemptId: "b-att-3", ok: false, retryable: true, error: "429 rate limit" },
  ] });
  assert.equal(summary.sent.length, 1);
  assert.equal(summary.failedPermanent.length, 1);
  assert.equal(summary.retryable.length, 1);
  assert.deepEqual(state.suppressions.entries.map((e) => e.email), ["info@co2.example"]);
  const sentEv = state.log.find((e) => e.type === "sent");
  assert.equal(sentEv.ts, new Date(NOW).toISOString());
  assert.equal(sentEv.company, "Co 1");
  assert.equal(sentEv.email, "info@co1.example");
  assert.equal(sentEv.segment, "A");
  assert.equal(sentEv.messageId, "msg-1");
  assert.equal(sentEv.transport, "gmail-connector");
  assert.equal(state.log.find((e) => e.type === "bounced").attemptId, "b-att-2");
  assert.equal(state.drafts.prepared.find((d) => d.attemptId === "b-att-1").status, "sent");
  assert.equal(state.drafts.prepared.find((d) => d.attemptId === "b-att-2").status, "bounced");
  assert.equal(state.drafts.prepared.length, 2);

  assert.deepEqual(pendingBatchItems(plan, state).map((it) => it.attemptId), ["b-att-3", "b-att-4"]);
  const again = await recordBatchResults({ state, plan, now: new Date(NOW + 1000), results: [
    { attemptId: "b-att-1", ok: true, messageId: "msg-1-again" },
    { attemptId: "b-att-3", ok: true, messageId: "msg-3", threadId: "th-3" },
    { attemptId: "b-att-4", ok: true, messageId: "msg-4", sentAt: new Date(NOW + 500).toISOString() },
  ] });
  assert.equal(again.sent.length, 2);
  assert.equal(again.skipped.length, 1);
  assert.deepEqual(pendingBatchItems(plan, state), []);
  assert.equal(state.log.filter((e) => e.type === "sent").length, 3);
  assert.equal(state.log.filter((e) => e.type === "sent" && e.attemptId === "b-att-1").length, 1);
  assert.equal(state.log.find((e) => e.attemptId === "b-att-4").ts, new Date(NOW + 500).toISOString());

  const reloaded = await loadState(root);
  assert.equal(reloaded.log.filter((e) => e.type === "sent").length, 3);
  assert.equal(reloaded.suppressions.entries.length, 1);
  assert.equal(reloaded.drafts.prepared.filter((d) => d.status === "sent").length, 3);
});

test("CLI: dry-run reports true list counts; send refuses to send without approval", async () => {
  const repoRoot = path.dirname(ROOT);
  const cli = path.join(ROOT, "outreach.mjs");
  const dry = await execFileAsync(process.execPath, [cli, "dry-run"], { cwd: repoRoot, maxBuffer: 4 * 1024 * 1024 });
  // After the 117-email batch, no verified address is ready; every sent row is skipped.
  assert.match(dry.stdout, /\| C: algae components \| 77 \| 70 \| 7 \| 0 \| 5 \| 0 \| 14 \| 58 \|/);
  assert.match(dry.stdout, /\| B: algae hardware \| 26 \| 24 \| 2 \| 0 \| 1 \| 0 \| 0 \| 25 \|/);
  assert.match(dry.stdout, /\| A: computer hardware \| 42 \| 34 \| 8 \| 0 \| 8 \| 0 \| 0 \| 34 \|/);
  assert.match(dry.stdout, /\| \*\*Total\*\* \| \*\*145\*\* \| \*\*128\*\* \| \*\*17\*\* \| \*\*0\*\* \| \*\*14\*\* \| \*\*0\*\* \| \*\*14\*\* \| \*\*117\*\* \|/);
  const segC = dry.stdout.slice(dry.stdout.indexOf("## Segment C"));
  assert.match(segC, /- Verified email addresses: 70/);
  assert.match(segC, /- Contact form rows on the list: 7/);
  assert.doesNotMatch(segC, /Verified email addresses: 58/);
  assert.match(segC, /- Ready to email now: 0/);
  assert.match(segC, /Already emailed on 2026-12-27 and skipped: /);

  const preview = await execFileAsync(process.execPath, [cli, "send"], { cwd: repoRoot });
  assert.match(preview.stdout, /No prepared drafts to send/);

  for (const flags of [["--live"], ["--live", "--approved"], ["--live", "--approved", "--by", "Someone Else"], ["--live", "--by", "Cameron Orr"]]) {
    await assert.rejects(
      execFileAsync(process.execPath, [cli, "send", ...flags], { cwd: repoRoot }),
      (err) => /Refusing to send/.test(err.stderr),
      `expected refusal for: ${flags.join(" ")}`,
    );
  }
});
