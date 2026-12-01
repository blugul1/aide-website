#!/usr/bin/env python3
"""Append book/bundle pages to sitemap.xml (1 Dec 2026, per-book pages launch).
Keeps existing <url> blocks; refreshes books.html lastmod; adds 63 pages x 3 locales."""
import re
from pathlib import Path

ROOT = Path("/home/hatch/workspace/goals/aide-website-build/files/aide-full-site")
SM = ROOT / "sitemap.xml"
BASE = "https://imranaslam.pk"
TODAY = "2026-12-01"

text = SM.read_text(encoding="utf-8")

# refresh books.html lastmod in all three locale blocks
def bump_books(m):
    block = m.group(0)
    if "books.html" in block:
        block = re.sub(r"<lastmod>[^<]+</lastmod>", f"<lastmod>{TODAY}</lastmod>", block)
    return block

text = re.sub(r"<url>.*?</url>", bump_books, text, flags=re.S)

pages = [f"book-{n}.html" for n in range(1, 56)] + [
    f"bundle-{k}.html" for k in ["starter", "shadi", "walidain", "ghar", "dil", "community", "qiyadat", "full"]
]

def block(page, loc_prefix):
    loc = f"{BASE}/{loc_prefix}{page}"
    return f"""  <url>
    <loc>{loc}</loc>
    <lastmod>{TODAY}</lastmod>
    <xhtml:link rel="alternate" hreflang="en" href="{BASE}/{page}" />
    <xhtml:link rel="alternate" hreflang="ur" href="{BASE}/ur/{page}" />
    <xhtml:link rel="alternate" hreflang="ar" href="{BASE}/ar/{page}" />
    <xhtml:link rel="alternate" hreflang="x-default" href="{BASE}/{page}" />
  </url>"""

new_blocks = []
for page in pages:
    for prefix in ["", "ur/", "ar/"]:
        new_blocks.append(block(page, prefix))

text = text.replace("</urlset>", "\n".join(new_blocks) + "\n</urlset>")
SM.write_text(text, encoding="utf-8")
print("sitemap updated:", text.count("<url>"), "url blocks")
