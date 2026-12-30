#!/usr/bin/env python3
"""Check that every link, picture, script and style on the site points to a published file of this site.

  python3 blog/check_links.py            check; lists what is broken and exits with 1
  python3 blog/check_links.py --to DIR   copy the published files to DIR (the workflow publishes that folder)

Only PUBLISH is served on kubepod.com: a new page folder or top-level file goes in it. Standard library only.
"""
import html
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUBLISH = ["index.html", "404.html", "about", "articles", "topics", "updates", "rss", "feed.xml", "sitemap.xml", "robots.txt",
           "evs", "evs-guide", "images", "assets",
           "kubepod_button.png", "CNAME", "LICENSE"]
REF = re.compile(r"""(?:\b(?:href|src)=|\burl\(|\bimport\(|\bfrom\s+)["']?([^"'()\s>]+)""")


def published():
    for top in PUBLISH:
        p = os.path.join(ROOT, top)
        if not os.path.exists(p):
            sys.exit(f"{top}: listed in PUBLISH but missing")
        if os.path.isfile(p):
            yield top
        for d, _, fs in os.walk(p):
            for f in fs:
                yield os.path.relpath(os.path.join(d, f), ROOT)


def main():
    files = set(published())
    ids, bad, n = {}, [], 0
    text = lambda f: open(os.path.join(ROOT, f), encoding="utf-8").read()

    def has_id(f, a):
        if f not in ids:
            ids[f] = set(re.findall(r"""\b(?:id|name)=["']([^"']+)""", text(f)))
        return a in ids[f]

    for f in sorted(files):
        if not f.endswith((".html", ".css", ".js", ".xml")):
            continue
        s = text(f)
        refs = REF.findall(s) if not f.endswith(".xml") else re.findall(r"<(?:loc|link|url|guid[^>]*)>([^<]+)</", s)
        for raw in refs:
            u = html.unescape(raw).replace("https://kubepod.com", "", 1) if raw.startswith("https://kubepod.com/") else html.unescape(raw)
            own = u.startswith(("/", "./")) and not u.startswith("//") or (f.endswith(".html") and u.startswith("#") and len(u) > 1)
            if not own or "$" in u or "{" in u:
                continue
            n += 1
            path, _, anchor = u.partition("#")
            path = path.split("?")[0]
            t = f if not path else os.path.normpath(os.path.join(os.path.dirname(f), path)) if path.startswith("./") else path.lstrip("/")
            if path == "/" or path.endswith("/"):
                t = os.path.join(t, "index.html").lstrip("/")
            if t not in files:
                bad.append(f"{f}: {raw} (no such published file)")
            elif anchor and t.endswith(".html") and path and not has_id(t, anchor):
                bad.append(f"{f}: {raw} (no such place on that page)")
    if bad:
        sys.exit("\n".join(sorted(set(bad))) + f"\n{len(set(bad))} broken of {n} links")
    print(f"{n} links checked in {len(files)} published files, none broken.")
    if len(sys.argv) == 3 and sys.argv[1] == "--to":
        for f in files:
            to = os.path.join(sys.argv[2], f)
            os.makedirs(os.path.dirname(to) or ".", exist_ok=True)
            shutil.copyfile(os.path.join(ROOT, f), to)


if __name__ == "__main__":
    main()
