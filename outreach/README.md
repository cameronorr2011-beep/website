# Outreach tool

This folder holds the outreach setup for Cameron Orr. It has three lists of companies, three short letters, and a script that prepares Gmail drafts, sends only after approval, and keeps a log.

**No email goes out until Cameron approves the three letter drafts.** The send command requires `--live --approved --by "Cameron Orr"` or an approval on record for every segment.

**Batch status (2026-12-31):** Cameron approved all three letters ("approvalled all", recorded 2026-12-30T23:41:29Z). All 117 emails went out directly through Gmail from cameronorr2011@gmail.com: 34 in segment A, 25 in segment B, and 58 in segment C. 0 were refused at send time. 2 later bounced: dave@tritonai.com (Triton AI) and techsupport@instantocean.com (Instant Ocean). Both are suppressed and their list rows are now contact-form only. Mailmeteor was not used. The batch plan (`outreach/out/batch/plan.json`) is gitignored; run `batch plan` again to rebuild it for the items still pending.

## What is in this folder

| Path | What it is |
|---|---|
| `lists/segment-a-computer-hardware.csv` | 42 computer hardware companies (34 verified emails, 8 contact forms) |
| `lists/segment-b-algae-hardware.csv` | 26 algae hardware companies (24 verified emails, 2 contact forms) |
| `lists/segment-c-algae-components.csv` | 77 algae component companies (70 verified emails, 7 contact forms) |
| `templates/segment-a.txt`, `segment-b.txt`, `segment-c.txt` | The three letters. First line is `Subject:`, then the body. |
| `config.json` | Sender name, approval contact, daily and monthly limits, segment file paths. |
| `state/suppressions.json` | Twelve addresses that bounced: 10 on 2026-12-27 and 2 from the 2026-12-30/31 batch. They are never emailed again. |
| `state/prior-contacts.json` | 14 companies emailed on 2026-12-27 that did not bounce (skipped by default) and the 10 companies Cameron named as safe to re-contact at a corrected address. |
| `state/drafts.json` | Gmail draft IDs: the three review drafts and the prepared recipient drafts. |
| `state/log.jsonl` | Append-only log of every send, Mailmeteor queue, cancel, and bounce. |
| `dry-run/report.md` | Latest counts per segment: after the 2026-12-30/31 batch, 128 verified emails, 17 contact-form rows, 0 ready, 117 already contacted, 14 contact forms to handle by hand, 14 prior-contact skips. |
| `outreach.mjs`, `lib/` | The script and its helper modules. Only Node built-ins are used. |
| `test/` | Tests. Run `npm run outreach:test` from the repo root. |

`outreach/.env` (Gmail credentials) and `outreach/out/` (Mailmeteor batch files) are gitignored.

## List rules

- One row per company. Columns: `company, website, segment, category, email, alt_emails, contact_form_url, contact_page, source_page, detail, verification, checked_on, notes`.
- An email is used only if it is published on the company's own site (`verified_on_source`) or in a public record such as an official manual or press release (`verified_public_record`). The `source_page` says where.
- Rows with no usable email are marked `manual_form_only`. They have a `contact_form_url` and the script never emails them. Handle these by hand.
- `detail` is one true sentence about the company that starts with "You..." or "Your...". It fills `{{Detail}}`. Keep it 5 to 30 words and end it with a period.
- `{{Company}}` is filled with the `company` column.

## Letters

Edit only the three files in `templates/`. Keep the `Subject:` line first, keep `{{Company}}` and `{{Detail}}`, keep the signature (`Cameron Orr` / `Vista, California` / `orrbiologicals.com`), and keep one link in the body.

After editing, run `node outreach/outreach.mjs audit` (checks the "one link" rule, the signature, the fields, and the lists), then:

1. `node outreach/outreach.mjs drafts --review` rewrites the three approval drafts to Cameron.
2. `node outreach/outreach.mjs drafts --refresh` rewrites open recipient drafts from the new letters.

## Quick start

Run these from the repo root:

```bash
node outreach/outreach.mjs audit            # static checks: lists, letters, counts
node outreach/outreach.mjs audit --live     # also refetches source pages and re-checks every email
node outreach/outreach.mjs dry-run          # filled examples and counts; sends nothing
node outreach/outreach.mjs dry-run --out outreach/dry-run/report.md
node outreach/outreach.mjs status           # counts, limits used, review drafts, open drafts
```

`audit --live` fetches every `source_page` again with a plain HTTP request. Some sites block automated requests (403 or timeout) or show contact details only after JavaScript runs; those rows print `CHECK`, not `FAIL`. Only a reachable page that lacks the email prints `FAIL`, and PDF sources are listed for a quick hand check.

## Gmail API setup (one time)

Create the credentials in Google Cloud, then store them in `outreach/.env` (never commit that file):

1. Go to the Google Cloud Console and create a project (for example "Orr Biologicals Outreach").
2. Enable the **Gmail API**.
3. On the OAuth consent screen, choose **External** and add `cameronorr2011@gmail.com` as a test user.
4. Create an OAuth client ID of type **Desktop app**.
5. Copy `outreach/.env.example` to `outreach/.env` and fill in `GMAIL_CLIENT_ID` and `GMAIL_CLIENT_SECRET`.
6. Run `node outreach/outreach.mjs gmail-auth`. Open the printed URL, sign in as cameronorr2011@gmail.com, and approve.
7. Paste the printed `GMAIL_REFRESH_TOKEN=...` line into `outreach/.env`.

The script uses the scopes `gmail.modify` (drafts, read for bounce notices) and `gmail.send`. It checks that the token belongs to cameronorr2011@gmail.com before it sends or drafts anything.

Note: if the Google Cloud app stays in "Testing" mode, Google can expire the refresh token after about 7 days. Run `gmail-auth` again if the script reports a token error.

## The approval flow

1. `node outreach/outreach.mjs drafts --review` creates one Gmail draft per segment, addressed to cameronorr2011@gmail.com. Each draft holds a short note, a fill-in example, and the exact letter with its `Subject:` line. The draft IDs are saved in `state/drafts.json`.
2. Cameron reads the three drafts in Gmail and replies "approved", or replies with the changes he wants. The letters are edited in `templates/` (then `drafts --review` refreshes the approval copies). The script does not read edits made inside the Gmail drafts. Nothing is sent yet.
3. Record the approval: `node outreach/outreach.mjs approve --by "Cameron Orr" --says "approved"` (add `--segments A,B,C` for part of the list). This writes the approval, his words, the time, and the review draft IDs into `state/drafts.json`. Nothing is sent.
4. `node outreach/outreach.mjs drafts --merge --limit 10` creates recipient Gmail drafts from the eligible rows. Each draft is a real draft addressed to that company, already filled in. Use `--segment A|B|C`, `--company text`, `--limit N`, or `--all`. Drafts are not sent.
5. `node outreach/outreach.mjs send` shows the send plan and changes nothing.
6. `node outreach/outreach.mjs send --live --approved --by "Cameron Orr"` sends. Without `--live --approved --by` (with the exact sender name), without an approval on record for every segment sent, or without the approval draft on record, the command refuses to send and no draft leaves the mailbox.

`safe` rules before every send: the address must not be on the bounce list, the company must not already be contacted (log or prior contacts), and two open drafts for the same company are blocked.

## Connector batch (direct sends from chat)

When Gmail access is available through the connected Gmail account and Cameron approves in chat, a batch can go out directly, without Mailmeteor and without Gmail API keys:

```bash
node outreach/outreach.mjs approve --by "Cameron Orr" --says "approvalled all"
node outreach/outreach.mjs batch plan          # exact letters for every eligible company -> out/batch/plan.json
node outreach/outreach.mjs batch next --n 8    # JSON for the next unsent items
node outreach/outreach.mjs batch record --json '[...]'
node outreach/outreach.mjs batch status
```

The 2026-12-30/31 batch sent all 117 emails this way (see `state/log.jsonl`: 117 `sent` events with transport `gmail-connector`, then 2 `bounced` events from Gmail bounce notices on 2026-12-31). `batch plan` uses the same eligible rows as `drafts --merge`: verified emails only, no suppressed addresses, no prior contacts, no duplicates. `batch next` skips anything already sent, refused, or suppressed. Re-running `batch plan` now writes 0 recipients. `batch record` takes a JSON array of results: `{attemptId, ok:true, messageId, threadId}` logs a `sent` event with transport `gmail-connector` and closes the record in `state/drafts.json`; `{attemptId, ok:false, retryable:false, error}` adds the address to the bounce list, marks it bounced, and logs a `bounced` event; `{attemptId, ok:false, retryable:true, error}` writes nothing, so the item stays pending for a retry. A result for an attempt already logged as sent is skipped, never logged twice. Record each result right after the connector call. If a session stops between a send and `batch record`, check the Gmail Sent folder before running `batch plan` again: a new plan uses new attempt IDs, so a send that was never recorded would look pending.

## Limits and transport

- **Mailmeteor share:** first 50 recipients per rolling 24 hours, and 500 per rolling 30 days. Mailmeteor has no public send API, so the script writes an import-ready CSV to `out/out/mailmeteor/` and marks those drafts `queued_mailmeteor`. Import that CSV in Mailmeteor and send it from the Mailmeteor campaign.
- **Gmail API direct:** everything beyond the Mailmeteor share in `--transport auto` (the default), capped at 500 recipients per rolling 24 hours in total (Mailmeteor plus direct, because both use Gmail). `--transport gmail` sends all of it directly without Mailmeteor. `--transport mailmeteor` writes only the Mailmeteor batch and skips the rest.
- Windows are rolling: the 24-hour day and 30-day month are measured from each queued/sent event in `state/log.jsonl`. Canceled Mailmeteor queues do not count.

Mailmeteor batch columns: `Email, Company, Detail, Segment, Category, Website`. Use the segment letter as the campaign body, with `{{Company}}` and `{{Detail}}` as the merge tags. `Subject` is chosen in Mailmeteor; the subjects are in `templates/segment-*.txt` and in `state/drafts.json` (`subject`).

After a Mailmeteor campaign:

```bash
node outreach/outreach.mjs mailmeteor import <report.csv> --remove-drafts
node outreach/outreach.mjs mailmeteor cancel <batch.csv>   # if you did not send the batch
```

`import` reads a CSV with an email column and a status column (for example `email,status,reason`). `Sent`/`Delivered` closes a queued draft as sent (a draft that was never queued for Mailmeteor is left open and reported as unmatched). `Bounced`/`Failed` marks the queued draft bounced, logs `mailmeteor_failed`, and adds the address to the bounce list even when no draft matches. `--remove-drafts` also deletes those Gmail drafts. `cancel` returns queued drafts to `prepared`, rewrites the batch CSV with the rows still queued (or removes it when empty), and does not count the rows as sent or toward the limits.

## Bounces and duplicates

- `node outreach/outreach.mjs bounce --email addr --reason "550 user unknown"` adds one address to the bounce list, marks any open draft for it as bounced, and rewrites (or removes) the Mailmeteor batch CSV that held it.
- `node outreach/outreach.mjs scan-bounces --days 30` reads Gmail bounce and delay notices and suppresses the failed addresses. Use `--dry-run` to look first. After the 2026-12-30/31 batch, the Gmail bounce notices were checked on 2026-12-31: dave@tritonai.com (550 5.1.1, address not found) and techsupport@instantocean.com (550 5.4.1, access denied) bounced. Both were added with the `bounce` command and their list rows now show contact form only. `scan-bounces` itself needs Gmail API credentials, which are not set in this workspace.
- The script never emails an address on the bounce list. A row whose only address is suppressed becomes contact-form only (or is skipped if it has no contact form).
- Duplicates are checked by website domain, normalized company name, and every email across all three lists and against the log. The same company is never emailed twice.
- Companies in `state/prior-contacts.json` (emailed 2026-12-27 without a bounce) are skipped by default. The 10 named re-contact companies may be emailed once at the corrected address; their old bad addresses stay on the bounce list.

## Commands

```text
audit [--live]                     Check lists and letters; --live re-checks source pages
dry-run [--n 5] [--segment A|B|C] [--out file]
status                             Counts, limits used, drafts, log tail
drafts --review                    Create or update the 3 approval drafts to Cameron
drafts --merge [--limit N|--all] [--segment A|B|C] [--company text]
drafts --refresh [--segment A|B|C]
approve --by "Cameron Orr" --says "approved" [--segments A,B,C]
batch plan | next [--n N] | record --json '<json>' | status
send [--live --approved --by "Cameron Orr"] [--transport auto|gmail|mailmeteor] [--limit N] [--segment A|B|C]
mailmeteor import <report.csv> [--remove-drafts]
mailmeteor cancel <batch.csv>
bounce --email addr [--reason text] [--company name]
scan-bounces [--days 30] [--dry-run]
gmail-auth
```

## Tests

```bash
npm run outreach:test
```

The tests cover CSV parsing, template checks, list checks, throttle planning and rolling windows, cancel/requeue behavior, send execution with a fake Gmail client, Mailmeteor report import, bounce suppression, Gmail message building, and bounce notice parsing. They do not call Gmail or any other network service.
