# -*- coding: utf-8 -*-
"""公開前チェック: 内部リンク・アンカー、外部参照、ローカル情報らしき文字列を検査する。 python3 -I check_site.py <サイトのフォルダ>"""
import os, re, sys, glob
root = sys.argv[1]; bad = 0
pages = {os.path.basename(p): open(p, encoding="utf8").read() for p in glob.glob(os.path.join(root, "*.html"))}
ids = {n: set(re.findall(r'id="([^"]+)"', t)) for n, t in pages.items()}
for n, t in pages.items():
    for h in re.findall(r'(?:href|src)="([^"]+)"', t):
        if h.startswith(("http:", "https:", "//", "mailto:", "data:")): print("外部参照", n, h); bad += 1; continue
        f, _, a = h.partition("#")
        if f == "" : f = n
        if f.startswith("assets/"):
            if not os.path.exists(os.path.join(root, f)): print("リンク切れ", n, h); bad += 1
            continue
        if f not in pages: print("リンク切れ", n, h); bad += 1
        elif a and a not in ids[f]: print("アンカー無し", n, h); bad += 1
    for pat in [r"[A-Za-z]:\\", r"yoshi" r"moto", r"NAS", r"@gmail", r"/Users/", r"/home/", r"齋藤", r"<script", r"@import", r"url\("]:
        if re.search(pat, t): print("要確認", n, pat); bad += 1
print("pages:", len(pages), "問題:", bad)
sys.exit(1 if bad else 0)
