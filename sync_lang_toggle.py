#!/usr/bin/env python3
"""Idempotently (re)apply the EN / 中文 toggle to the HF, Patho and Chinese study sites.

- Appends lang-toggle.js to js/common.js of hf_site, patho_site, zh_site/hf, zh_site/patho
  (common.js is loaded by every page, so rebuilt pages get the toggle automatically).
- Appends lang-toggle.css to css/styles.css of the same four sites.
- Adds an English toggle to the Chinese landing page zh_site/index.html.
Run after any rebuild that regenerates common.js, styles.css or zh_site from sources:
    python3 /workspace/master_hub/sync_lang_toggle.py          # apply
    python3 /workspace/master_hub/sync_lang_toggle.py --check  # report only
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
JS = open(os.path.join(HERE, "lang-toggle.js"), encoding="utf-8").read()
CSS = open(os.path.join(HERE, "lang-toggle.css"), encoding="utf-8").read()
SITES = ["/workspace/hf_site", "/workspace/patho_site", "/workspace/zh_site/hf", "/workspace/zh_site/patho"]
JS_START, JS_END = "/* ==== EN / 中文 language toggle (sync_lang_toggle.py) ====", "/* ==== end EN / 中文 language toggle ==== */"
CSS_START, CSS_END = JS_START, JS_END
ROOT = "/workspace/zh_site/index.html"
ROOT_MARK = "<!-- lang-toggle -->"

def strip(s, a, b):
    return re.sub(r"\n*" + re.escape(a) + r".*?" + re.escape(b) + r"\n?", "\n", s, flags=re.S)

def root_block():
    return (ROOT_MARK + '\n<div style="max-width:960px;margin:0 auto;padding:14px 20px 0;display:flex;justify-content:flex-end;gap:14px;align-items:center;font-size:.95rem">'
            '<a href="https://antonetti12.github.io/" style="color:#4a5568;text-decoration:none">总中心</a>'
            '<a href="https://antonetti12.github.io/" hreflang="en" lang="en" aria-label="English: open the English master hub" '
            'style="display:inline-flex;align-items:center;min-height:36px;padding:4px 14px;border:1px solid #2b6cb0;border-radius:999px;color:#2b6cb0;text-decoration:none;font-weight:700">English</a>'
            '</div>\n')

def main():
    check = "--check" in sys.argv
    ok = True
    for site in SITES:
        for rel, snip, a, b in (("js/common.js", JS, JS_START, JS_END), ("css/styles.css", CSS, CSS_START, CSS_END)):
            p = os.path.join(site, rel)
            s = open(p, encoding="utf-8").read()
            has = a in s
            if check:
                print(("OK  " if has else "MISS") , p); ok &= has; continue
            s2 = strip(s, a, b).rstrip("\n") + "\n" + snip
            if s2 != s:
                open(p, "w", encoding="utf-8").write(s2)
            print("applied", p)
    s = open(ROOT, encoding="utf-8").read()
    has = ROOT_MARK in s
    if check:
        print(("OK  " if has else "MISS"), ROOT); ok &= has
    else:
        s2 = re.sub(re.escape(ROOT_MARK) + r".*?</div>\n", "", s, flags=re.S)
        s2 = s2.replace("<body>\n", "<body>\n" + root_block(), 1)
        if s2 != s: open(ROOT, "w", encoding="utf-8").write(s2)
        print("applied", ROOT)
    if check and not ok: sys.exit(1)

if __name__ == "__main__":
    main()
