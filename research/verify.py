# -*- coding: utf-8 -*-
"""research/grade{N}-kodomoprint.json の漢字集合を現行データと突き合わせる。
使い方: python research/verify.py 4
"""
import json, sys
from lib import load_books, grade_map

num = sys.argv[1]
books, *_ = load_books()
cur = grade_map(books, num)
kp = json.load(open(f"research/grade{num}-kodomoprint.json", encoding="utf-8"))

kpk = []
for vol in ("upper", "lower", "single", "items"):
    for grp in kp.get(vol, []):
        kpk += grp["k"].split()

cs, ks = set(cur), set(kpk)
from collections import Counter
dups = [k for k, v in Counter(kpk).items() if v > 1]

print(f"{num}年  現行 {len(cur)}字  /  kodomoprint {len(kpk)}字")
print("  現行にあって kodomoprint に無い:", " ".join(sorted(cs - ks)) or "なし")
print("  kodomoprint にあって現行に無い:", " ".join(sorted(ks - cs)) or "なし")
print("  kodomoprint 内の重複:", " ".join(sorted(set(dups))) or "なし")
for vol in ("upper", "lower"):
    n = sum(len(g["k"].split()) for g in kp.get(vol, []))
    if n:
        print(f"  kodomoprint {vol}: {n}字  ({len(kp[vol])}単元)")
for b in books:
    if b["num"] == num:
        print(f"  現行 {b['vol'] or '(単巻)'}: {len(b['items'])}字")
