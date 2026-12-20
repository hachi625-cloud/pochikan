# -*- coding: utf-8 -*-
"""教科書巻末の書き起こし(research/textbook/*.txt) と kanji-data.js を突き合わせる。
使い方: python research/audit.py g1 g2u g2d ...   （引数なし=存在する全ファイル）
"""
import sys, re, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from lib import load_books, ROOT

VOL = {  # ファイル名 → (学年, 巻)
    "g1": ("1", ""), "g2u": ("2", "上"), "g2d": ("2", "下"),
    "g3u": ("3", "上"), "g3d": ("3", "下"), "g4u": ("4", "上"), "g4d": ("4", "下"),
    "g5": ("5", ""), "g6": ("6", ""),
}

def kata2hira(s):
    return "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヶ" else c for c in s)

def parse_tb(path):
    ents, unit = [], None
    for ln in path.read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        if ln.startswith("@"):
            unit = ln[1:].strip()
            continue
        k, pg, rd, ex = (ln.split("|") + ["", "", "", ""])[:4]
        reads = []
        for r in rd.split(","):
            r = r.strip()
            if not r:
                continue
            later = r.startswith("△")
            r = r.lstrip("△")
            paren = (r.startswith("(") and r.endswith(")")) or later
            core = r.strip("()")
            # 「じっ(じゅっ)」のような途中括弧は括弧内を除いた主形を採る
            core = re.sub(r"\(.*?\)", "", core)
            bold = core.split("*", 1)[1] if "*" in core else ""
            plain = core.replace("*", "")
            reads.append({"plain": kata2hira(plain), "bold": kata2hira(bold), "paren": paren, "raw": r})
        ents.append({"k": k, "pg": pg, "reads": reads,
                     "ex": [e.strip() for e in ex.split(",") if e.strip()], "u": unit})
    return ents

def main():
    names = sys.argv[1:] or [n for n in VOL if (ROOT / "research/textbook" / f"{n}.txt").exists()]
    books, *_ = load_books()
    out = {"set": [], "unit": [], "order": [], "y_extra": [], "y_missing": [], "r_untaught": [],
           "okuri": [], "ex": []}
    for n in names:
        num, vol = VOL[n]
        tb = parse_tb(ROOT / "research/textbook" / f"{n}.txt")
        ds_all = [it for b in books if b["num"] == num and (vol == "" or b["vol"] == vol) for it in b["items"]]
        tbk = [e["k"] for e in tb]
        dsk = [it["k"] for it in ds_all]
        label = f"{num}年{vol}"
        if vol:  # 上下は巻ごと
            pass
        miss = [k for k in tbk if k not in dsk]
        extra = [k for k in dsk if k not in tbk]
        if n != "g1":
            pass
        out["set"].append((label, f"教科書{len(tbk)}字/データ{len(dsk)}字", f"データに無い:{''.join(miss) or '-'}", f"教科書に無い:{''.join(extra) or '-'}"))
        if tbk != dsk and not miss and not extra:
            out["order"].append((label, "並び順が教科書と異なる"))
        dmap = {it["k"]: it for it in ds_all}
        for e in tb:
            it = dmap.get(e["k"])
            if not it:
                continue
            if it["u"] != e["u"]:
                out["unit"].append((label, e["k"], it["u"], e["u"]))
            yt = [kata2hira(t.strip()) for t in it["y"].split("・") if t.strip()]
            allr = {r["plain"] for r in e["reads"]}
            taught = {r["plain"] for r in e["reads"] if not r["paren"]}
            ex_ = [t for t in yt if t not in allr]
            if ex_:
                out["y_extra"].append((label, e["k"], it["y"], "教科書:" + "・".join(r["raw"] for r in e["reads"]), "余分:" + "・".join(ex_)))
            mi = [t for t in taught if t not in yt]
            if mi:
                out["y_missing"].append((label, e["k"], it["y"], "教科書:" + "・".join(r["raw"] for r in e["reads"]), "不足:" + "・".join(mi)))
            r = kata2hira(it["r"])
            if r not in taught:
                out["r_untaught"].append((label, e["k"], f"r={it['r']}", "教科書の習う読み:" + "・".join(sorted(taught))))
            # 送りがな
            kpop = it["kp"] + it["op"]
            cand = [x for x in e["reads"] if x["plain"] == r]
            if it["op"]:
                ok = any(x["bold"] == it["op"] for x in cand)
                if not ok:
                    out["okuri"].append((label, e["k"], f"r={it['r']} kp={it['kp']} op={it['op']}",
                                         "教科書:" + "・".join(x["raw"] for x in cand) if cand else "（rが教科書に無い）"))
            else:
                if any(x["bold"] for x in cand):
                    out["okuri"].append((label, e["k"], f"r={it['r']} kp={it['kp']} op=''",
                                         "教科書は送りがなあり:" + "・".join(x["raw"] for x in cand if x["bold"])))
            # 使い方
            tex = [t.replace(" ", "") for t in e["ex"]]
            for w in [t.strip() for t in it["i"].split("・") if t.strip()]:
                if not any(w == t or w in t for t in tex):
                    out["ex"].append((label, e["k"], f"データ「{w}」", "教科書:" + "・".join(tex)))
    for key, rows in out.items():
        print(f"\n===== {key}: {len(rows)}件 =====")
        for r in rows:
            print("  " + " | ".join(str(x) for x in r))

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
