#!/usr/bin/env python3
"""Tell Bing (and other IndexNow search engines) about new or changed pages.

  python3 src/indexnow.py page1.html posts/page2.html ...

Paths are relative to the site root. The key is the 32-character .txt file at
the site root. Google doesn't use IndexNow; it reads sitemap.xml instead.
Failures are reported but never fail the build.
"""
import json, os, re, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
repo = os.environ.get("SITE_REPO") or os.path.basename(ROOT)
owner = os.environ.get("SITE_OWNER", "muzztea")
base = f"https://{owner}.github.io/{repo}/"
keys = [f[:-4] for f in os.listdir(ROOT) if re.fullmatch(r"[0-9a-f]{32}\.txt", f)]
paths = [p for p in sys.argv[1:] if p.endswith(".html") and p != "404.html" and os.path.exists(os.path.join(ROOT, p))]
if not keys or not paths:
    print("IndexNow: nothing to send.")
    sys.exit(0)
urls = [base + (p[:-10] if p.endswith("index.html") else p) for p in paths]
body = json.dumps({"host": f"{owner}.github.io", "key": keys[0], "keyLocation": f"{base}{keys[0]}.txt", "urlList": urls}).encode()
req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, headers={"Content-Type": "application/json; charset=utf-8"})
try:
    with urllib.request.urlopen(req, timeout=20) as r:
        print(f"IndexNow: sent {len(urls)} URLs, status {r.status}.")
except Exception as e:
    print(f"IndexNow: not sent ({e}).")
