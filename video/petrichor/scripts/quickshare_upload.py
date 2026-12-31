#!/usr/bin/env python3
"""Upload files to quickshare.now (Quick Share web) and print the share link.

Uses the public web upload flow: create transfer -> multipart upload per file
(presigned part PUTs) -> complete -> finalize. No account is needed.

Usage:
  python3 quickshare_upload.py --expiry 7 file1 [file2 ...]
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

BASE = "https://quickshare.now"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
PART = 8 * 1024 * 1024


def api(path, payload=None, method=None):
    url = BASE + path
    data = None
    headers = {"User-Agent": UA, "Accept": "application/json", "Origin": BASE, "Referer": BASE + "/"}
    if payload is not None:
        data = json.dumps(payload).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method or ("POST" if data is not None else "GET"))
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            body = r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        raise RuntimeError(f"{path} HTTP {e.code}: {body[:400]}")
    try:
        j = json.loads(body)
    except Exception:
        raise RuntimeError(f"{path} non-JSON: {body[:300]}")
    if not j.get("success"):
        raise RuntimeError(f"{path} failed: {j}")
    return j.get("data")


def put_part(url, blob, headers=None):
    h = {"User-Agent": UA, "Content-Type": "application/octet-stream"}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, data=blob, headers=h, method="PUT")
    with urllib.request.urlopen(req, timeout=600) as r:
        etag = r.headers.get("ETag") or r.headers.get("etag")
        r.read()
    if not etag:
        raise RuntimeError("no ETag in part upload response")
    return etag.strip().strip('"')


def upload_file(tr, path, log=print):
    p = Path(path)
    size = p.stat().st_size
    mime = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
    info = api(f"/api/transfers/{tr['shareId']}/files/multipart",
               {"deleteToken": tr["deleteToken"], "fileName": p.name, "mimeType": mime, "size": size, "partSize": PART})
    fid = info["fileId"]
    parts = info.get("parts") or []
    uploaded = 0
    etags = {}
    # presign in batches of 20
    def presign(nums):
        r = api(f"/api/transfers/{tr['shareId']}/files/{fid}/parts/presign",
                {"deleteToken": tr["deleteToken"], "partNumbers": nums})
        return {x["partNumber"]: x for x in r.get("parts", [])}

    numbers = [x["partNumber"] for x in parts] if parts else list(range(1, (size + PART - 1) // PART + 1))
    for x in parts:
        if x.get("uploaded") and x.get("etag"):
            etags[x["partNumber"]] = x["etag"].strip().strip('"')
    todo = [n for n in numbers if n not in etags]
    log(f"[qshare] {p.name}: {size / 1e6:.1f} MB, {len(numbers)} parts, {len(todo)} to upload")
    with open(p, "rb") as fh:
        for i in range(0, len(todo), 20):
            batch = todo[i:i + 20]
            urls = presign(batch)
            for n in batch:
                u = urls.get(n, {})
                if u.get("uploaded") and u.get("etag"):
                    etags[n] = u["etag"].strip().strip('"')
                    continue
                url = u.get("uploadUrl")
                if not url:
                    raise RuntimeError(f"no uploadUrl for part {n}: {u}")
                start = u.get("startByte", (n - 1) * PART)
                end = u.get("endByte", min(size - 1, n * PART - 1))
                fh.seek(start)
                blob = fh.read(end - start + 1)
                last = None
                for attempt in range(4):
                    try:
                        etags[n] = put_part(url, blob, u.get("headers"))
                        break
                    except Exception as e:  # refresh presign and retry
                        last = e
                        time.sleep(1.5 * (attempt + 1))
                        u = presign([n]).get(n, u)
                        url = u.get("uploadUrl", url)
                else:
                    raise RuntimeError(f"part {n} upload failed: {last}")
                uploaded += len(blob)
                log(f"[qshare] {p.name}: part {n} ok ({uploaded / 1e6:.1f}/{size / 1e6:.1f} MB)")
    all_parts = sorted(({"partNumber": n, "etag": etags[n]} for n in numbers), key=lambda x: x["partNumber"])
    api(f"/api/transfers/{tr['shareId']}/files/{fid}/multipart/complete",
        {"deleteToken": tr["deleteToken"], "parts": all_parts})
    log(f"[qshare] {p.name}: complete")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--expiry", type=int, default=7, choices=[1, 3, 7])
    ap.add_argument("--subject", default="")
    ap.add_argument("--message", default="")
    ap.add_argument("--json-out", default="")
    a = ap.parse_args()
    payload = {"platform": "web", "expiryDays": a.expiry}
    if a.subject:
        payload["subject"] = a.subject
    if a.message:
        payload["message"] = a.message
    tr = api("/api/transfers", payload)
    print(json.dumps({k: tr[k] for k in tr if k != "deleteToken"}))
    for f in a.files:
        upload_file(tr, f)
    fin = api(f"/api/transfers/{tr['shareId']}/finalize", {"deleteToken": tr["deleteToken"]})
    link = f"{BASE}/download/{tr['shareId']}?mode=link"
    out = {"shareId": tr["shareId"], "link": link, "files": a.files, "finalize": fin}
    print("LINK", link)
    if a.json_out:
        Path(a.json_out).write_text(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
