import fs from "node:fs/promises";
import path from "node:path";
import http from "node:http";
import crypto from "node:crypto";
import { normalizeEmail, isEmail } from "./util.mjs";

export class GmailError extends Error {
  constructor(message, status = 0, body = null) {
    super(message);
    this.name = "GmailError";
    this.status = status;
    this.body = body;
  }
}

export function parseEnvText(text) {
  const env = {};
  for (const line of String(text || "").split(/\r?\n/)) {
    const t = line.trim();
    if (!t || t.startsWith("#")) continue;
    const i = t.indexOf("=");
    if (i < 0) continue;
    const key = t.slice(0, i).trim();
    let val = t.slice(i + 1).trim();
    if ((val.startsWith('"') && val.endsWith('"')) || (val.startsWith("'") && val.endsWith("'"))) {
      val = val.slice(1, -1);
    }
    env[key] = val;
  }
  return env;
}

export async function readOutreachEnv(root) {
  let fileEnv = {};
  try {
    fileEnv = parseEnvText(await fs.readFile(path.join(root, ".env"), "utf8"));
  } catch (e) {
    if (e.code !== "ENOENT") throw e;
  }
  const env = { ...fileEnv };
  for (const key of ["GMAIL_CLIENT_ID", "GMAIL_CLIENT_SECRET", "GMAIL_REFRESH_TOKEN", "OUTREACH_SENDER_EMAIL"]) {
    if (process.env[key]) env[key] = process.env[key];
  }
  return env;
}

export function base64url(buf) {
  return Buffer.from(buf).toString("base64").replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

export function fromBase64url(str) {
  const s = String(str || "").replace(/-/g, "+").replace(/_/g, "/");
  return Buffer.from(s, "base64").toString("utf8");
}

export function encodeHeaderWord(value) {
  const s = String(value ?? "");
  if (/^[\x20-\x7E]*$/.test(s)) return s;
  return `=?UTF-8?B?${Buffer.from(s, "utf8").toString("base64")}?=`;
}

// Builds a plain-text RFC 5322 message and returns base64url for the Gmail API.
export function buildRawMessage({ fromName, fromEmail, to, subject, body }) {
  if (!isEmail(to)) throw new Error(`Invalid recipient address: ${to}`);
  if (/[\r\n]/.test(String(to))) throw new Error("Recipient address must not contain newlines.");
  const toB64 = Buffer.from(String(body ?? ""), "utf8").toString("base64").replace(/.{1,76}/g, "$&\r\n").replace(/\r\n$/, "");
  const headers = [
    `From: ${encodeHeaderWord(fromName)} <${fromEmail}>`,
    `To: <${to}>`,
    `Subject: ${encodeHeaderWord(subject)}`,
    "MIME-Version: 1.0",
    "Content-Type: text/plain; charset=\"UTF-8\"",
    "Content-Transfer-Encoding: base64",
  ];
  const mime = headers.join("\r\n") + "\r\n\r\n" + toB64 + "\r\n";
  return base64url(Buffer.from(mime, "utf8"));
}

export class GmailClient {
  constructor({ clientId, clientSecret, refreshToken, senderEmail, fromName = "Cameron Orr", fetchImpl = fetch, tokenUrl = "https://oauth2.googleapis.com/token", apiBase = "https://gmail.googleapis.com/gmail/v1" }) {
    this.clientId = clientId;
    this.clientSecret = clientSecret;
    this.refreshToken = refreshToken;
    this.senderEmail = normalizeEmail(senderEmail);
    this.fromName = fromName;
    this.fetchImpl = fetchImpl;
    this.tokenUrl = tokenUrl;
    this.apiBase = apiBase;
    this.cachedToken = null;
    this.cachedExpiry = 0;
  }

  static async fromEnv(root, config) {
    const env = await readOutreachEnv(root);
    const senderEmail = normalizeEmail(env.OUTREACH_SENDER_EMAIL || config.sender.email);
    const missing = ["GMAIL_CLIENT_ID", "GMAIL_CLIENT_SECRET", "GMAIL_REFRESH_TOKEN"].filter((k) => !env[k]);
    if (missing.length) {
      throw new GmailError(`Gmail API is not configured. Missing ${missing.join(", ")}. Copy outreach/.env.example to outreach/.env, fill it in, and run "node outreach/outreach.mjs gmail-auth".`);
    }
    return new GmailClient({
      clientId: env.GMAIL_CLIENT_ID,
      clientSecret: env.GMAIL_CLIENT_SECRET,
      refreshToken: env.GMAIL_REFRESH_TOKEN,
      senderEmail,
      fromName: config.sender.name,
    });
  }

  async accessToken() {
    if (this.cachedToken && Date.now() < this.cachedExpiry) return this.cachedToken;
    const res = await this.fetchImpl(this.tokenUrl, {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: new URLSearchParams({
        client_id: this.clientId,
        client_secret: this.clientSecret,
        refresh_token: this.refreshToken,
        grant_type: "refresh_token",
      }).toString(),
    });
    const text = await res.text();
    let json = {};
    try { json = JSON.parse(text); } catch { /* keep raw */ }
    if (!res.ok || !json.access_token) {
      throw new GmailError(`Google token refresh failed (${res.status}): ${json.error_description || json.error || text.slice(0, 200)}`, res.status, json);
    }
    this.cachedToken = json.access_token;
    this.cachedExpiry = Date.now() + Math.max(30, Number(json.expires_in || 3600) - 120) * 1000;
    return this.cachedToken;
  }

  async api(pathname, { method = "GET", body } = {}) {
    const call = async (token) => this.fetchImpl(`${this.apiBase}${pathname}`, {
      method,
      headers: {
        Authorization: `Bearer ${token}`,
        ...(body !== undefined ? { "Content-Type": "application/json" } : {}),
      },
      body: body !== undefined ? JSON.stringify(body) : undefined,
    });
    let res = await call(await this.accessToken());
    if (res.status === 401) {
      this.cachedToken = null;
      res = await call(await this.accessToken());
    }
    const text = await res.text();
    let json = {};
    try { json = text ? JSON.parse(text) : {}; } catch { json = { raw: text }; }
    if (!res.ok) {
      if (method === "DELETE" && res.status === 404) return null;
      const msg = json?.error?.message || (typeof json === "string" ? json : JSON.stringify(json)).slice(0, 300);
      throw new GmailError(`Gmail API ${method} ${pathname} failed (${res.status}): ${msg}`, res.status, json);
    }
    return json;
  }

  async getProfile() {
    return this.api("/users/me/profile");
  }

  // Refuses to work if the OAuth token belongs to a different mailbox.
  async assertSender() {
    const profile = await this.getProfile();
    const actual = normalizeEmail(profile.emailAddress);
    if (actual !== this.senderEmail) {
      throw new GmailError(`This Gmail token belongs to ${actual}, not ${this.senderEmail}. Refusing to continue.`);
    }
    return profile;
  }

  async createDraft({ to, subject, body }) {
    const raw = buildRawMessage({ fromName: this.fromName, fromEmail: this.senderEmail, to, subject, body });
    const res = await this.api("/users/me/drafts", { method: "POST", body: { message: { raw } } });
    return { draftId: res.id, messageId: res.message?.id || null, threadId: res.message?.threadId || null };
  }

  async updateDraft(draftId, { to, subject, body }) {
    const raw = buildRawMessage({ fromName: this.fromName, fromEmail: this.senderEmail, to, subject, body });
    const res = await this.api(`/users/me/drafts/${encodeURIComponent(draftId)}`, { method: "PUT", body: { message: { raw } } });
    return { draftId: res.id || draftId, messageId: res.message?.id || null, threadId: res.message?.threadId || null };
  }

  async sendDraft(draftId) {
    const res = await this.api("/users/me/drafts/send", { method: "POST", body: { id: draftId } });
    return { messageId: res.id || null, threadId: res.threadId || null };
  }

  async deleteDraft(draftId) {
    await this.api(`/users/me/drafts/${encodeURIComponent(draftId)}`, { method: "DELETE" });
  }

  async searchMessageIds(query, max = 50) {
    const ids = [];
    let pageToken = null;
    do {
      const params = new URLSearchParams({ q: query, maxResults: String(Math.min(100, max - ids.length)) });
      if (pageToken) params.set("pageToken", pageToken);
      const res = await this.api(`/users/me/messages?${params.toString()}`);
      ids.push(...(res.messages || []).map((m) => m.id));
      pageToken = res.nextPageToken || null;
    } while (pageToken && ids.length < max);
    return ids.slice(0, max);
  }

  async getMessageFull(id) {
    return this.api(`/users/me/messages/${encodeURIComponent(id)}?format=full`);
  }
}

// ---------- bounce message parsing ----------

export function payloadTexts(payload) {
  const out = [];
  const walk = (part) => {
    if (!part) return;
    const mime = String(part.mimeType || "");
    if (part.body?.data && (mime.startsWith("text/") || mime === "message/delivery-status")) {
      out.push(fromBase64url(part.body.data));
    }
    for (const p of part.parts || []) walk(p);
  };
  walk(payload);
  return out;
}

export function extractFailureAddresses(payload, subject = "") {
  const texts = payloadTexts(payload);
  const subjectText = payload?.headers?.find((h) => String(h.name).toLowerCase() === "subject")?.value || subject || "";
  const delayed = /delay/i.test(subjectText);
  const found = new Set();
  for (const t of texts) {
    for (const m of t.matchAll(/Final-Recipient:\s*rfc822;\s*<?([^\s<>;]+@[^\s<>;]+)>?/gi)) {
      found.add(normalizeEmail(m[1]));
    }
  }
  if (!found.size) {
    for (const t of texts) {
      for (const m of t.matchAll(/(?:wasn't delivered to|could not be delivered to|delivery to|message to)\s+<?([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})>?/gi)) {
        found.add(normalizeEmail(m[1]));
      }
    }
  }
  return { addresses: [...found].filter(isEmail), delayed };
}

// ---------- one-time OAuth helper ----------

export async function runGmailAuth(root) {
  const env = await readOutreachEnv(root);
  if (!env.GMAIL_CLIENT_ID || !env.GMAIL_CLIENT_SECRET) {
    throw new Error("Set GMAIL_CLIENT_ID and GMAIL_CLIENT_SECRET in outreach/.env first.");
  }
  const port = 53682;
  const redirectUri = `http://127.0.0.1:${port}/oauth2callback`;
  const scope = [
    "https://www.googleapis.com/auth/gmail.compose",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.modify",
  ].join(" ");
  const verifier = base64url(crypto.randomBytes(32));
  const challenge = base64url(crypto.createHash("sha256").update(verifier).digest());
  const state = base64url(crypto.randomBytes(12));
  const authUrl = "https://accounts.google.com/o/oauth2/v2/auth?" + new URLSearchParams({
    client_id: env.GMAIL_CLIENT_ID,
    redirect_uri: redirectUri,
    response_type: "code",
    scope,
    access_type: "offline",
    prompt: "consent",
    state,
    code_challenge: challenge,
    code_challenge_method: "S256",
  }).toString();
  console.log("Open this URL in a browser signed in as cameronorr2011@gmail.com, approve access, then return here:\n");
  console.log(authUrl + "\n");
  const code = await new Promise((resolve, reject) => {
    const server = http.createServer((req, res) => {
      const u = new URL(req.url, redirectUri);
      if (u.pathname !== "/oauth2callback") { res.writeHead(404); res.end(); return; }
      const err = u.searchParams.get("error");
      if (err) { res.end("Authorization failed: " + err); server.close(); reject(new Error(err)); return; }
      if (u.searchParams.get("state") !== state) { res.writeHead(400); res.end("State mismatch"); return; }
      res.end("Orr Biologicals outreach: Gmail access approved. You can close this tab and return to the terminal.");
      server.close();
      resolve(u.searchParams.get("code"));
    });
    server.on("error", reject);
    server.listen(port, "127.0.0.1");
  });
  const res = await fetch("https://oauth2.googleapis.com/token", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({
      code, client_id: env.GMAIL_CLIENT_ID, client_secret: env.GMAIL_CLIENT_SECRET,
      redirect_uri: redirectUri, grant_type: "authorization_code", code_verifier: verifier,
    }).toString(),
  });
  const json = await res.json();
  if (!res.ok || !json.refresh_token) {
    throw new Error(`Token exchange failed: ${json.error_description || json.error || "no refresh_token returned"}`);
  }
  console.log("\nApproved. Add this line to outreach/.env (never commit it):\n");
  console.log(`GMAIL_REFRESH_TOKEN=${json.refresh_token}\n`);
}
