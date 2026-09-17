# -*- coding: utf-8 -*-
"""全学年の kp/op（送りがな分割）を検査する。
1) kp+op が r と一致するか（そもそもの再構成ミス）
2) r が「しい」で終わる形容詞なのに op が「い」だけになっていないか
   （送り仮名の付け方 通則2: 「しい」で終わる形容詞はしい全体が送りがな）
"""
import sys
sys.path.insert(0, "research")
from lib import load_books
sys.stdout.reconfigure(encoding="utf-8")

books, *_ = load_books()
issues = []
for b in books:
    label = f"{b['num']}年{b['vol']}"
    for it in b["items"]:
        k, y, i, r, kp, op = it["k"], it["y"], it["i"], it["r"], it["kp"], it["op"]
        if not op:
            continue
        if kp + op != r:
            issues.append((label, k, r, kp, op, "kp+op != r"))
            continue
        if r.endswith("しい") and op != "しい":
            issues.append((label, k, r, kp, op, "「しい」形容詞なのに op が短い"))

print(f"検査対象: {sum(len(b['items']) for b in books)}字 / 問題: {len(issues)}件\n")
for label, k, r, kp, op, why in issues:
    print(f"{label}  {k}  r={r}  kp={kp!r} op={op!r}   <- {why}   正: kp={r[:-2]!r} op='しい'" if why.startswith("「") else f"{label}  {k}  r={r}  kp={kp!r} op={op!r}   <- {why}")
