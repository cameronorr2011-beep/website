#!/usr/bin/env python3
"""Upload files to quick-share.net (Quick Share) through its public web API and print the share link.

Flow (same calls the web app makes):
  1. POST /api/transfers                      -> {shareId, deleteToken}
  2. POST /api/transfers/{id}/files/multipart -> {fileId, parts?}
  3. POST /api/transfers/{id}/files/{fid}/parts/presign -> [{partNumber, uploadUrl}]
  4. PUT  <uploadUrl>  (8 MiB chunks, ETag from response header)
  5. POST /api/transfers/{id}/files/{fid}/multipart/complete
  6. POST /api/transfers/{id}/finalize
Share link: https://quick-share.net/download/{shareId}
"""
import json
import os
import sys
import time
import requests

BASE = "https://quick-share.net"
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0 Safari/537.36")
PART = 8 * 1024 * 1024
H = {"user-agent": UA, "origin": BASE, "referer": BASE + "/", "accept": "application/json"}


def api(method, path, body=None, timeout=60):
    r = requests.request(method, BASE + path, json=body, headers=H, timeout=timeout)
    try:
        j = r.json()
    except Exception:
        raise RuntimeError(f"{method} {path} -> HTTP {r.status_code}: {r.text[:300]}")
    if not r.ok or not j.get("success"):
        raise RuntimeError(f"{method} {path} -> HTTP {r.status_code}: {json.dumps(j)[:400]}")
    return j.get("data")


def upload_one(share_id, delete_token, path, mime="application/octet-stream"):
    size = os.path.getsize(path)
    name = os.path.basename(path)
    t = api("POST", f"/api/transfers/{share_id}/files/multipart",
            {"deleteToken": delete_token, "fileName": name, "mimeType": mime, "size": size, "partSize": PART})
    file_id = t["fileId"]
    parts = [p for p in (t.get("parts") or []) if not p.get("uploaded")]
    if not parts:
        ps = api("POST", f"/api/transfers/{share_id}/files/{file_id}/parts/presign",
                 {"deleteToken": delete_token})
        parts = [p for p in ps.get("parts", []) if not p.get("uploaded")]
    total = len(parts)
    done = 0
    etags = {}
    with open(path, "rb") as fh:
        i = 0
        while i < len(parts):
            batch = parts[i:i + 20]
            ps = api("POST", f"/api/transfers/{share_id}/files/{file_id}/parts/presign",
                     {"deleteToken": delete_token, "partNumbers": [p["partNumber"] for p in batch]})
            urls = {p["partNumber"]: p["uploadUrl"] for p in ps["parts"] if p.get("uploadUrl")}
            for p in batch:
                n = p["partNumber"]
                start = p["startByte"]
                end = p.get("endByte", min(size - 1, start + PART - 1))
                fh.seek(start)
                data = fh.read(end - start + 1)
                last = None
                for attempt in range(4):
                    try:
                        r = requests.put(urls[n], data=data, timeout=180,
                                         headers={"user-agent": UA, "content-type": "application/octet-stream"})
                        if r.status_code not in (200, 201):
                            raise RuntimeError(f"part {n}: HTTP {r.status_code} {r.text[:200]}")
                        last = (r.headers.get("ETag") or r.headers.get("etag") or "").strip()
                        break
                    except Exception as e:
                        if attempt == 3:
                            raise
                        time.sleep(2 * (attempt + 1))
                etags[n] = last
                done += 1
                if done % 3 == 0 or done == total:
                    print(f"  {name}: part {done}/{total} ({100 * done / max(1, total):.0f}%)", flush=True)
            i += 20
    out = api("POST", f"/api/transfers/{share_id}/files/{file_id}/multipart/complete",
              {"deleteToken": delete_token, "parts": [{"partNumber": k, "etag": etags[k]} for k in sorted(etags)]})
    print(f"  {name}: complete ({size} bytes)", flush=True)
    return out


def main():
    files = sys.argv[1:]
    if not files:
        print("usage: quick_share_upload.py FILE [FILE...]")
        return 2
    t = api("POST", "/api/transfers", {"platform": "web", "expiryDays": 7})
    share_id, delete_token = t["shareId"], t["deleteToken"]
    print(f"transfer {share_id} created", flush=True)
    for f in files:
        mime = "video/mp4" if f.lower().endswith(".mp4") else "application/octet-stream"
        upload_one(share_id, delete_token, f, mime)
    fin = api("POST", f"/api/transfers/{share_id}/finalize", {"deleteToken": delete_token})
    link = f"{BASE}/download/{share_id}"
    print("FINALIZE", json.dumps(fin)[:500])
    info = api("GET", f"/api/transfers/{share_id}")
    print("PUBLIC INFO", json.dumps(info)[:900])
    print("SHARE_LINK " + link)
    return 0


if __name__ == "__main__":
    sys.exit(main())
