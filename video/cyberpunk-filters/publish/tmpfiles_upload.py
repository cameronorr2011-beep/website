#!/usr/bin/env python3
"""Upload a local file to tmpfiles.org and print a direct /dl/ URL.

Used as a transfer bridge: Google Drive's "upload from URL" tool needs a public
URL, and tmpfiles.org gives a direct link that the Drive fetcher can download
(limit 100 MB per file, link lives about 60 minutes).
"""
import re
import sys
import requests

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0 Safari/537.36")


def upload(path):
    with open(path, "rb") as fh:
        r = requests.post("https://tmpfiles.org/api/v1/upload",
                          files={"file": (path.split("/")[-1], fh, "application/octet-stream")},
                          headers={"user-agent": UA}, timeout=600)
    r.raise_for_status()
    j = r.json()
    page_url = j["data"]["url"]
    page = requests.get(page_url, headers={"user-agent": UA}, timeout=60).text
    m = re.search(r"https://tmpfiles\.org/dl/[^\"'\s<>]+", page)
    dl = m.group(0) if m else page_url.replace("tmpfiles.org/", "tmpfiles.org/dl/")
    return page_url, dl


if __name__ == "__main__":
    for p in sys.argv[1:]:
        page, dl = upload(p)
        print("PAGE", page)
        print("DL", dl)
