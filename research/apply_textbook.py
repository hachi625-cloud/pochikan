# -*- coding: utf-8 -*-
"""教科書巻末の書き起こし(research/textbook/*.txt)に合わせて kanji-data.js を直す。
  python research/apply_textbook.py          # 試運転（変更内容だけ表示）
  python research/apply_textbook.py --write  # 実際に書き込む

方針
 - 並び順・巻の分け方・単元(帯)は教科書どおり。3年以上は、すでにある単元名が教科書の帯の
   一部ならそのまま使う（合併した帯を分けた名前は残す）。1・2年は教科書の帯の名前に揃える。
 - y(よみ): 3〜6年は「教科書に載っている読みのうち、習う読み、またはすでにデータにある読み」を
   教科書の順に並べる（教科書に無い読みは除く）。1・2年は、すでにある読みを残しつつ、習う読みを
   先頭側に足し、カタカナはひらがなにそろえる。
 - r(代表よみ): 教科書で「習う読み」でなければ、習う読みに差し替える。kp/op は教科書の太字（送りがな）から作り直す。
"""
import sys, re, pathlib, unicodedata, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from lib import load_books, save_books, ROOT
from audit import parse_tb, VOL, kata2hira

WRITE = "--write" in sys.argv
CJK = re.compile(r"[\u4e00-\u9fff々]")

# 例文の誤字など、明らかな誤りの手直し {漢字: {旧: 新}}
EX_FIX = {
    "持": {"所持品・物語": None},  # 下で個別に処理（"物語"→"気持ち"）
}
EX_REPLACE = {  # (漢字, 旧の使い方) -> 新の使い方
    ("持", "物語"): "気持ち",
    ("章", "音章"): "文章",
    ("童", "童音"): "童話",
    ("指", "指つまむ"): "指でつまむ",
    ("路", "線路"): "路線",
}
# 1・2年で r を教科書の習う読みに差し替えるとき、あえて今の r を残すもの
KEEP_R = {"国"}
# 習う読みが複数あり、先頭の読みが代表にふさわしくないものの個別指定
R_OVERRIDE = {"由": "ゆう", "入": "はいる"}

def norm(s):
    return unicodedata.normalize("NFKC", s).replace(" ", "").replace("　", "").replace("／", "")

def disp(raw):
    """教科書の読みの表記（括弧・太字記号・△を外した形）"""
    s = raw.lstrip("△")
    s = re.sub(r"\(.*?\)", "", s) if not (s.startswith("(") and s.endswith(")")) else s.strip("()")
    s = re.sub(r"\(.*?\)", "", s)
    return s.replace("*", "")

def is_kana_hira(s):
    return bool(s) and all("ぁ" <= c <= "ゖ" or c == "ー" for c in s)

def main():
    books, src, bi, bj = load_books()
    gmaps = {}
    for b in books:
        for it in b["items"]:
            gmaps.setdefault(b["num"], {})[it["k"]] = it
    # 教育漢字（データ全体）
    all_k = {it["k"]: b["num"] for b in books for it in b["items"]}
    new_books = []
    log = collections.defaultdict(list)
    for name, (num, vol) in VOL.items():
        tb = parse_tb(ROOT / "research/textbook" / f"{name}.txt")
        gm = gmaps[num]
        # --- 単元の決定 ---
        strips = collections.OrderedDict()
        for e in tb:
            strips.setdefault(e["u"], []).append(e)
        unit_new = {}
        for u, ents in strips.items():
            if num in "12":
                for e in ents:
                    unit_new[e["k"]] = u
                continue
            ok = collections.Counter()
            for e in ents:
                du = gm[e["k"]]["u"]
                if du and norm(du) in norm(u):
                    ok[du] += 1
            for e in ents:
                du = gm[e["k"]]["u"]
                if du and norm(du) in norm(u):
                    unit_new[e["k"]] = du
                elif ok:
                    unit_new[e["k"]] = ok.most_common(1)[0][0]
                else:
                    unit_new[e["k"]] = u
        items = []
        for e in tb:
            old = gm[e["k"]]
            it = dict(old)
            k = e["k"]
            tag = f"{num}年{vol}"
            # 単元
            if it["u"] != unit_new[k]:
                log["unit"].append(f"{tag} {k}: {it['u']} → {unit_new[k]}")
                it["u"] = unit_new[k]
            # --- よみ y ---
            reads = e["reads"]
            old_y = [t.strip() for t in old["y"].split("・") if t.strip()]
            old_h = [kata2hira(t) for t in old_y]
            seen, ys = set(), []
            hira_grade = num in "12"
            for rd in reads:
                if rd["paren"] and rd["plain"] not in old_h:
                    continue
                d = disp(rd["raw"])
                if kata2hira(d) in seen or not d:
                    continue
                seen.add(kata2hira(d)); ys.append(d)
            if hira_grade:
                # 習う読みを先頭側に、既存の読みは残す（カタカナ→ひらがな）
                extras = [h for h in old_h if h not in seen]
                taught_first = ys
                ys = [kata2hira(x) for x in taught_first] + [h for h in extras if h not in {kata2hira(x) for x in taught_first}]
                seen = {kata2hira(x) for x in ys}
            # --- 代表よみ r / kp / op ---
            taught = [rd for rd in reads if not rd["paren"]]
            tplain = [rd["plain"] for rd in taught]
            r_old = kata2hira(old["r"])
            rd_sel = None
            if k in R_OVERRIDE and R_OVERRIDE[k] in tplain:
                r_new = R_OVERRIDE[k]
                rd_sel = next(rd for rd in taught if rd["plain"] == r_new)
            elif r_old in tplain or (num in "12" and k in KEEP_R):
                r_new = r_old
                cands = [rd for rd in reads if rd["plain"] == r_old]
                rd_sel = next((c for c in cands if c["bold"]), cands[0] if cands else None)
            elif taught:
                if hira_grade:
                    cand = [rd for rd in taught if rd["bold"]] \
                        or [rd for h in old_h for rd in taught if rd["plain"] == h] \
                        or taught
                else:
                    kun = [rd for rd in taught if is_kana_hira(disp(rd["raw"]))]
                    cand = kun or taught
                rd_sel = cand[0]
                r_new = rd_sel["plain"]
            else:
                r_new = r_old
                cands = [rd for rd in reads if rd["plain"] == r_old]
                rd_sel = next((c for c in cands if c["bold"]), cands[0] if cands else None)
            if rd_sel is not None:
                op = rd_sel["bold"]
                if op and r_new.endswith(op) and len(r_new) > len(op):
                    kp = r_new[: -len(op)]
                else:
                    kp, op = r_new, ""
            else:
                kp, op = old["kp"], old["op"]
            if r_new not in seen:
                d = kata2hira(r_new)
                ys.append(d if hira_grade else (disp(rd_sel["raw"]) if rd_sel else d)); seen.add(r_new)
            y_new = "・".join(ys)
            if y_new != old["y"]:
                log["y"].append(f"{tag} {k}: {old['y']} → {y_new}")
            if (r_new, kp, op) != (old["r"], old["kp"], old["op"]):
                log["r"].append(f"{tag} {k}: r={old['r']} kp={old['kp']} op={old['op']!r} → r={r_new} kp={kp} op={op!r}")
            it["y"], it["r"], it["kp"], it["op"] = y_new, r_new, kp, op
            # --- 使い方 ---
            words = [w.strip() for w in it["i"].split("・") if w.strip()]
            tbex = [x.replace(" ", "") for x in e["ex"]]
            nw = []
            for w in words:
                w2 = EX_REPLACE.get((k, w), w)
                # 教育漢字でない漢字を含み、教科書の使い方にも無い語 → 教科書の使い方に差し替える
                bad = any(CJK.match(c) and c != "々" and c not in all_k for c in w2) and w2 not in tbex
                if bad:
                    cand = [x for x in tbex if x not in nw and x not in words and x not in nw]
                    w3 = cand[0] if cand else None
                    log["ex"].append(f"{tag} {k}: {w2} → {w3 if w3 else '(削除)'}")
                    if w3:
                        nw.append(w3)
                    continue
                if w2 != w:
                    log["ex"].append(f"{tag} {k}: {w} → {w2}")
                nw.append(w2)
            if not nw:
                nw = tbex[:2]
            it["i"] = "・".join(nw)
            items.append(it)
        new_books.append({"num": num, "vol": vol, "items": items})
    # 2年は上下を作り直したので、元の並び(上→下)に差し替え。他学年も同じ順で差し替える。
    # 元の books の順に合わせる
    out = []
    for b in books:
        nb = next(x for x in new_books if x["num"] == b["num"] and x["vol"] == b["vol"])
        extra = {k: v for k, v in b.items() if k not in ("items",)}
        extra["items"] = nb["items"]
        out.append(extra)
    # 検証
    allk = [it["k"] for b in out for it in b["items"]]
    assert len(allk) == len(set(allk)), "漢字の重複"
    for b in out:
        for it in b["items"]:
            assert it["kp"] + it["op"] == it["r"], (it["k"], it["kp"], it["op"], it["r"])
            ys = [kata2hira(t) for t in it["y"].split("・")]
            assert it["r"] in ys, (it["k"], it["r"], it["y"])
            assert it["u"], it["k"]
    # 例文に、その漢字より後の学年の漢字・教育漢字でない漢字が入っていないか
    cjk = re.compile(r"[\u4e00-\u9fff々]")
    grade_of = {it["k"]: b["num"] for b in out for it in b["items"]}
    for b in out:
        for it in b["items"]:
            for w in [t.strip() for t in it["i"].split("・") if t.strip()]:
                for c in cjk.findall(w):
                    if c == "々":
                        continue
                    if c not in grade_of:
                        log["exkanji"].append(f"{b['num']}年 {it['k']}: 「{w}」に教育漢字でない「{c}」")
                    elif int(grade_of[c]) > int(b["num"]):
                        log["exkanji"].append(f"{b['num']}年 {it['k']}: 「{w}」に{grade_of[c]}年の「{c}」")
    print("総字数:", len(allk))
    for b in out:
        print(f"{b['num']}年{b['vol']}: {len(b['items'])}字")
    for key in ("unit", "y", "r", "ex", "exkanji"):
        print(f"\n===== {key}: {len(log[key])}件 =====")
        for s in log[key]:
            print("  " + s)
    if WRITE:
        save_books(out, src, bi, bj)
        print("\n書き込みました")

if __name__ == "__main__":
    main()
