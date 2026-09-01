# -*- coding: utf-8 -*-
"""research/grade{N}-kodomoprint.json を現行データに適用（単元付け直し＋並べ替え）。
y/i/r/kp/op は現行を再利用。上/下があれば upper/lower を各巻に反映、無ければ単巻。
使い方: python research/build_grade.py 4
      : python research/build_grade.py 4 --apply   （実際に kanji-data.js を書き換え）
出力 : research/grade{N}-new.json, research/grade{N}-diff.md
"""
import json, sys
from lib import load_books, save_books, grade_map, ROOT

num = sys.argv[1]
apply = "--apply" in sys.argv

books, src, si, sj = load_books()
cur = grade_map(books, num)

# 元の単元スナップショット（初回のみ作成、以降は再利用してdiffの「旧」を固定）
snap_path = ROOT / "research" / f"grade{num}-orig-units.json"
if snap_path.exists():
    ORIG_U = json.loads(snap_path.read_text(encoding="utf-8"))
else:
    ORIG_U = {k: it["u"] for k, it in cur.items()}
    snap_path.write_text(json.dumps(ORIG_U, ensure_ascii=False, indent=1), encoding="utf-8")

kp = json.load(open(ROOT / "research" / f"grade{num}-kodomoprint.json", encoding="utf-8"))
has_vol = "upper" in kp or "lower" in kp
ADD = kp.get("_additions", {})   # 現行に無い漢字の完全データ

def build(groups):
    items, flags = [], []
    for g in groups:
        if g.get("note"):
            flags.append((g["u"], g["note"]))
        for k in g["k"].split():
            if k in cur:
                it = dict(cur[k])
            elif k in ADD:
                it = dict(ADD[k])
                print("  ++ 追加:", k)
            else:
                print("  !!", k, "が現行にも_additionsにも無い"); continue
            it["u"] = g["u"]
            items.append(it)
    return items, flags

flags = []
if has_vol:
    up, f1 = build(kp.get("upper", []))
    lo, f2 = build(kp.get("lower", []))
    flags = f1 + f2
    newitems = up + lo
    out = {"upper": up, "lower": lo}
else:
    single, flags = build(kp.get("single", kp.get("items", [])))
    newitems = single
    out = {"single": single}

REMOVE = set(kp.get("_remove", []))
seen = [it["k"] for it in newitems]
missing = [k for k in cur if k not in seen and k not in REMOVE]
extra = [k for k in seen if (k not in cur and k not in ADD) or seen.count(k) > 1]
print(f"{num}年: 新 {len(seen)}字 / 現行 {len(cur)}字  抜け:{missing or 'なし'}  余分/重複:{sorted(set(extra)) or 'なし'}"
      + (f"  意図的削除:{sorted(REMOVE)}" if REMOVE else ""))

json.dump(out, open(ROOT / "research" / f"grade{num}-new.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

# diff
newu = {it["k"]: it["u"] for it in newitems}
changed = [k for k in cur if ORIG_U.get(k) != newu.get(k)]
gen2real = [k for k in changed if "で習う漢字" in ORIG_U.get(k, "")]
L = [f"# {num}年生 単元付け直し（令和6年度版 光村図書）\n",
     "出典: kodomoprint.com 令和6年度版準拠（1学期①〜3学期③）＋ 光村公式の教材順、",
     "および ユーザー提供の教科書 巻末「この本で習う漢字」スクリーンショット。\n",
     f"\n- 漢字数: 現行と一致（{len(cur)}字）",
     f"\n- 単元が変わった漢字: **{len(changed)}**",
     f"\n- うち「N年で習う漢字」→ 実教材名: **{len(gen2real)}**\n"]
if flags:
    L.append("\n## 要確認\n")
    for u, n in flags:
        L.append(f"- **{u}** — {n}")
L.append("\n## 単元と漢字（新しい順）\n")
for vol in (("upper", "lower") if has_vol else ("single",)):
    if has_vol:
        L.append(f"\n### {num}年{'上' if vol=='upper' else '下'}\n")
    for g in kp.get(vol, []):
        L.append(f"- **{g['u']}**: {' '.join(g['k'].split())}")
L.append("\n## 漢字ごと 旧→新\n\n| 漢字 | 旧 | 新 |\n|---|---|---|")
for k in cur:
    o, nw = ORIG_U.get(k, cur[k]["u"]), newu.get(k, "?")
    L.append(f"| {k} | {o} | {nw}{'' if o==nw else ' ←'} |")
(ROOT / "research" / f"grade{num}-diff.md").write_text("\n".join(L), encoding="utf-8")

if apply and not missing and not extra:
    if has_vol:
        for b in books:
            if b["num"] == num and b["vol"] == "上":
                b["items"] = out["upper"]
            if b["num"] == num and b["vol"] == "下":
                b["items"] = out["lower"]
    else:
        for b in books:
            if b["num"] == num:
                b["items"] = out["single"]
    save_books(books, src, si, sj)
    print("→ kanji-data.js に適用しました")
else:
    print("→ research/grade{}-new.json, grade{}-diff.md を出力（--apply で反映）".format(num, num))
