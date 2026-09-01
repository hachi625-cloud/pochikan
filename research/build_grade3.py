# -*- coding: utf-8 -*-
"""3年生の単元を令和6年度版 光村図書に合わせて付け直す。
出力: research/grade3-new.json（新しい上/下 items）と research/grade3-diff.md（変更一覧）
"""
import re, json, sys, pathlib
sys.stdout.reconfigure(encoding="utf-8")
root = pathlib.Path(__file__).parent.parent

src = (root / "src/kanji-data.js").read_text(encoding="utf-8")
_i = src.index("const BOOKS = ") + len("const BOOKS = ")
_j = src.index("];", _i) + 1
BOOKS = json.loads(src[_i:_j])
cur = {}   # k -> item（3年。y/i/r/kp/op を再利用）
for b in BOOKS:
    if b["num"] != "3":
        continue
    for it in b["items"]:
        cur[it["k"]] = it
# 元データの単元（第1版diffから保存したスナップショット）
ORIG_U = json.loads((root / "research/grade3-orig-units.json").read_text(encoding="utf-8"))

# 令和6年度版 3年の単元 → 漢字（textbook順）。kodomoprint 19セット + 判断。
# ⚠ が付くグループは要確認（本文参照）。
# ★ 教科書「この本で習う漢字」（3年上, 令和6年度版）の巻末ページで検証済み。
UPPER = [
    ("どきん", "詩 葉 習", "教科書で確認: 着 は春風をたどって側"),
    ("春風をたどって", "着 登 物 持 旅 始 進 動 深 様 面", ""),
    ("図書館たんていだん", "館 号", ""),
    ("国語辞典を使おう", "調 使 問 意 味 湖 漢 章 発 題 酒 温 由 平", ""),
    ("もっと知りたい、友だちのこと", "決 事 落 相 服 洋", ""),
    ("漢字の音と訓", "次 所 県 有 氷 秒 農 仕 球 局", ""),
    ("こまを楽しむ", "遊 表 昔 世 界 速 横 指 鉄 安 定", ""),
    ("全体と中心", "全", "全 の所属（こまを楽しむ/全体と中心）は要確認だが現行と同じ"),
    ("気持ちをこめて、「来てください」", "運 予 送 住", ""),
    ("まいごのかぎ", "具 拾 向 坂 悲 緑 開 岸 路 感 対", "教科書で確認: 対 は「まいごのかぎ」側"),
    ("俳句を楽しもう", "区 陽 整 部", "教科書で確認"),
    ("こそあど言葉を使いこなそう", "泳 練 助 童 申", ""),
    ("仕事のくふう、見つけたよ", "品 商 客 式 去 倍 筆 銀", ""),
    ("本で知ったことをクイズにしよう", "植 集", ""),
    ("鳥になったきょうりゅうの話", "化 死 都", ""),
    ("わたしと小鳥とすずと／夕日がせなかをおしてくる", "両 負", "教科書で確認"),
    ("こんな係がクラスにほしい", "係 員", "教科書で確認"),
    ("ポスターを読もう", "祭", "教科書で確認"),
    ("書くことを考えるときは", "業", "教科書で確認"),
    ("漢字の組み立て", "板 柱 油 港 薬 笛 注 悪 者 勝 庫", "教科書で確認（部首別の例字として11字）"),
    ("ローマ字", "波 放 勉", "教科書で確認"),
]
LOWER = [
    ("ちいちゃんのかげおくり", "想 写 真 列 血 暗 橋 暑 寒 軽 命 第", ""),
    ("修飾語を使って書こう", "返 主 州 屋 根 荷 守 役", ""),
    ("すがたをかえる大豆", "豆 育 消 取 期 畑 終", ""),
    ("ことわざ・故事成語", "福 急 起 苦 待 談", ""),
    ("漢字の意味", "鼻 歯 央 階 委 級 昭 和 駅 皮 皿", ""),
    ("短歌を楽しもう", "短", ""),
    ("三年とうげ", "息 美 転 病 医 飲 重 配 度 幸", ""),
    ("わたしの町のよいところ", "流 族", ""),
    ("カンジー博士の音訓かるた", "帳 代 曲 投 炭 羊 宿 丁 宮 院 礼 等 反 君 乗", ""),
    ("ありの行列", "庭 研 究", ""),
    ("つたわる言葉で表そう", "打 受", ""),
    ("たから島のぼうけん", "島", ""),
    ("モチモチの木", "追 実 神 箱 湯 他 身", ""),
]

def build(plan, vol):
    items, seen, flags = [], [], []
    for unit, chars, note in plan:
        if note:
            flags.append((unit, note))
        for k in chars.split():
            if k not in cur:
                print(f"  !! {k} が現行3年データに無い"); continue
            it = dict(cur[k]); it["u"] = unit
            items.append(it); seen.append(k)
    return items, seen, flags

up_items, up_seen, up_flags = build(UPPER, "上")
lo_items, lo_seen, lo_flags = build(LOWER, "下")

allnew = up_seen + lo_seen
allcur = list(cur.keys())
missing = [k for k in allcur if k not in allnew]
extra = [k for k in allnew if k not in allcur]
dup = [k for k in allnew if allnew.count(k) > 1]
print(f"新: 上{len(up_items)} 下{len(lo_items)} 計{len(allnew)}  / 現行 計{len(allcur)}")
print("抜け:", missing, " 余分:", extra, " 重複:", sorted(set(dup)))

json.dump({"upper": up_items, "lower": lo_items},
          open(root / "research/grade3-new.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

# diff report
newu = {it["k"]: it["u"] for it in up_items + lo_items}
changed = sum(1 for k in allcur if ORIG_U.get(k, cur[k]["u"]) != newu.get(k))
gen2real = sum(1 for k in allcur
               if "で習う漢字" in ORIG_U.get(k, cur[k]["u"]) and ORIG_U.get(k) != newu.get(k))
lines = ["# 3年生 単元付け直し（令和6年度版 光村図書）\n",
         "**出典**\n",
         "- 光村図書 デジタル教科書 3年上 巻末「この本で習う漢字」（ユーザー提供のスクリーンショットで直接確認）\n",
         "- kodomoprint.com 令和6年度版準拠 3年 1学期①〜3学期③（全19ページ）\n",
         "- 光村図書 公式サイト 教材別ページ（教材の並び順）\n",
         f"\n漢字は200字で現行と完全一致。上/下の分割(115/85)も一致。順番と単元名のみ変更。\n",
         f"\n- 単元が変わった漢字: **{changed} / 200**\n",
         f"- うち「N年で習う漢字」の仮ラベル → 実際の教材名: **{gen2real}**\n",
         "\n## 補足メモ\n"]
for u, n in up_flags + lo_flags:
    lines.append(f"- **{u}** — {n}")
lines.append("\n## 全単元と漢字（新しい順）\n\n### 3年上\n")
for unit, chars, note in UPPER:
    lines.append(f"- **{unit}**: {' '.join(chars.split())}" + (f"  〔{note}〕" if note else ""))
lines.append("\n### 3年下\n")
for unit, chars, note in LOWER:
    lines.append(f"- **{unit}**: {' '.join(chars.split())}" + (f"  〔{note}〕" if note else ""))
lines.append("\n## 漢字ごとの 旧単元 → 新単元\n\n| 漢字 | 旧 | 新 |\n|---|---|---|")
newu = {it["k"]: it["u"] for it in up_items + lo_items}
for k in allcur:
    o = ORIG_U.get(k, cur[k]["u"]); nw = newu.get(k, "?")
    mark = "" if o == nw else " ←"
    lines.append(f"| {k} | {o} | {nw}{mark} |")
(root / "research/grade3-diff.md").write_text("\n".join(lines), encoding="utf-8")
print("→ research/grade3-new.json, research/grade3-diff.md")
