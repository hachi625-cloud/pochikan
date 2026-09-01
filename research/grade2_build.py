# -*- coding: utf-8 -*-
"""2年生を令和6年度版に再構築。
- kodomoprint 2年ワークシートPDF から「教材ごとの初出2年漢字」を推定
- 不足17字を追加（標準の読み・使い方）
- 手動オーバーライドで家族語などを補正
- 上/下 は「なかまのことばとかん字」までを上とする
出力: research/grade2-new.json（上/下 items）と research/grade2-diff.md
"""
import sys, glob, re, json, fitz
sys.path.insert(0, "research")
from lib import load_books, grade_map, ROOT, save_books

PDFDIR = ("C:/Users/hachi/AppData/Local/Temp/claude/"
          "C--Users-hachi-OneDrive-Desktop-AI-----pochikan/"
          "51b91349-f044-4542-b95a-6d62b3436b03/scratchpad/g2pdf")

G2 = list(dict.fromkeys(
    "引羽雲園遠何科夏家歌画回会海絵外角楽活間丸岩顔汽記帰弓牛魚京強教近兄形計"
    "元言原戸古午後語工公広交光考行高黄合谷国黒今才細作算止市矢姉思紙寺自時室"
    "社弱首秋週春書少場色食心新親図数西声星晴切雪船線前組走多太体台地池知茶昼"
    "長鳥朝直通弟店点電刀冬当東答頭同道読内南肉馬売買麦半番父風分聞米歩母方北"
    "毎妹万明鳴毛門夜野友用曜来里理話"))
assert len(G2) == 160, len(G2)

UNIT_TITLES = [
    "ふきのとう／図書館たんけん",
    "春がいっぱい／日記を書こう／ともだちはどこかな",
    "かんさつ名人になろう／同じぶぶんをもつかん字",
    "スイミー",
    "メモをとるとき／こんなもの、見つけたよ",
    "あったらいいなと思うものを、絵にかこう／夏がいっぱい",
    "ことばでみちあんない／書いたら、見直そう",
    "どうぶつ園のじゅうい",
    "ことばあそびをしよう／なかまのことばとかん字",
    "お手紙",
    "主語と述語に気をつけよう",
    "かん字の読み方",
    "秋がいっぱい／そうだんにのってください／紙コップ花火の作り方／にたいみのことば、はんたいのいみのことば",
    "みきのたからもの",
    "冬がいっぱい／かたかなで書くことば",
    "ロボット／カンジーはかせの大発明／すてきなところをつたえよう",
    "スーホの白い馬／楽しかったよ、二年生",
]
UPPER_UNITS = set(UNIT_TITLES[:9])  # 〜「ことばあそび／なかまのことばとかん字」を上とする

books, src, si, sj = load_books()
cur = grade_map(books, "2")
snap = ROOT / "research" / "grade2-orig-units.json"
ORIG_U = json.loads(snap.read_text(encoding="utf-8")) if snap.exists() else \
    {k: it["u"] for k, it in cur.items()}
snap.write_text(json.dumps(ORIG_U, ensure_ascii=False, indent=1), encoding="utf-8")

KANJI = re.compile(r"[\u4e00-\u9fff]")
assigned = {}
appear_order = []   # PDF\u51fa\u73fe\u9806\uff08\u2252\u6559\u79d1\u66f8\u9806\uff09
for n, f in enumerate(sorted(glob.glob(PDFDIR + "/[0-9][0-9].pdf"))):
    t = "".join(p.get_text() for p in fitz.open(f))
    for ch in t:
        if KANJI.match(ch) and ch in G2 and ch not in assigned:
            assigned[ch] = UNIT_TITLES[n]
            appear_order.append(ch)
# 現行データ＋追加分を「あるべき160字」とし、PDF未出現分を末尾に回収
TARGET = list(dict.fromkeys(list(cur.keys()) + ["言", "科", "外", "楽", "活", "兄",
    "午", "語", "工", "国", "算", "親", "弟", "電", "半", "父", "母", "夜"]))
for k in TARGET:
    if k not in appear_order:
        appear_order.append(k)

# --- 手動オーバーライド（教科書 巻末スクショ・意味的整合で補正）---
OVERRIDE = {
    "言": "ふきのとう／図書館たんけん",
    "弟": "ことばあそびをしよう／なかまのことばとかん字",
    "父": "ことばあそびをしよう／なかまのことばとかん字",
    "母": "ことばあそびをしよう／なかまのことばとかん字",
    "兄": "ことばあそびをしよう／なかまのことばとかん字",
    "親": "ことばあそびをしよう／なかまのことばとかん字",
    "外": "どうぶつ園のじゅうい", "電": "どうぶつ園のじゅうい", "半": "どうぶつ園のじゅうい",
}
assigned.update(OVERRIDE)
for k in appear_order:
    assigned.setdefault(k, "かん字の読み方")  # 取りこぼし保険

# --- 不足字の完全データ（言 は誤操作で一時的に消えたため復元） ---
ADD = {
 "言": {"y": "いう・げん", "i": "いけんを言う", "r": "いう", "kp": "い", "op": "う"},
 "科": {"y": "カ", "i": "理科・教科・科目", "r": "か", "kp": "か", "op": ""},
 "外": {"y": "ガイ・ゲ・そと・ほか・はずす・はずれる", "i": "外・外国・そとで遊ぶ", "r": "そと", "kp": "そと", "op": ""},
 "楽": {"y": "ガク・ラク・たのしい・たのしむ", "i": "音楽・楽しい・楽しむ", "r": "たのしい", "kp": "たの", "op": "しい"},
 "活": {"y": "カツ", "i": "生活・活どう", "r": "かつ", "kp": "かつ", "op": ""},
 "兄": {"y": "ケイ・キョウ・あに", "i": "兄・兄弟", "r": "あに", "kp": "あに", "op": ""},
 "午": {"y": "ゴ", "i": "午前・午後・正午", "r": "ご", "kp": "ご", "op": ""},
 "語": {"y": "ゴ・かたる・かたらう", "i": "国語・言語・物語", "r": "ご", "kp": "ご", "op": ""},
 "工": {"y": "コウ・ク", "i": "工作・図工・工場", "r": "こう", "kp": "こう", "op": ""},
 "国": {"y": "コク・くに", "i": "国・国語・外国", "r": "くに", "kp": "くに", "op": ""},
 "算": {"y": "サン", "i": "算数・計算", "r": "さん", "kp": "さん", "op": ""},
 "親": {"y": "シン・おや・したしい・したしむ", "i": "親・両親・親しい友", "r": "おや", "kp": "おや", "op": ""},
 "弟": {"y": "テイ・ダイ・デ・おとうと", "i": "弟・兄弟", "r": "おとうと", "kp": "おとうと", "op": ""},
 "電": {"y": "デン", "i": "電気・電車・電話", "r": "でん", "kp": "でん", "op": ""},
 "半": {"y": "ハン・なかば", "i": "半分・半日", "r": "はん", "kp": "はん", "op": ""},
 "父": {"y": "フ・ちち", "i": "父・父母", "r": "ちち", "kp": "ちち", "op": ""},
 "母": {"y": "ボ・はは", "i": "母・父母", "r": "はは", "kp": "はは", "op": ""},
 "夜": {"y": "ヤ・よ・よる", "i": "夜・今夜・夜空", "r": "よる", "kp": "よる", "op": ""},
}

# --- items を単元順→教科書順に組み立て ---
order_index = {u: i for i, u in enumerate(UNIT_TITLES)}
def item_for(k):
    if k in cur:
        it = dict(cur[k])
    else:
        it = {"k": k, **ADD[k]}
    it["u"] = assigned[k]
    return it

# G2 を「単元の並び順」でソート（同単元内は元の相対順を保つのが理想だが、
# ここでは kodomoprint 出現順 = G2 の並びを流用）
bucket = {u: [] for u in UNIT_TITLES}
for k in appear_order:
    bucket[assigned[k]].append(k)

upper, lower = [], []
for u in UNIT_TITLES:
    for k in bucket[u]:
        (upper if u in UPPER_UNITS else lower).append(item_for(k))

print(f"上 {len(upper)}字 / 下 {len(lower)}字 / 計 {len(upper)+len(lower)}")
for u in UNIT_TITLES:
    ks = bucket[u]
    print(f"  [{len(ks):2d}] {u}: {''.join(ks)}")

json.dump({"upper": upper, "lower": lower},
          open(ROOT / "research/grade2-new.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

# diff
newu = {it["k"]: it["u"] for it in upper + lower}
L = ["# 2年生 単元付け直し・不足字の補完（令和6年度版 光村図書）\n",
     "出典: kodomoprint.com 2年 単元別ワークシート（令和6年度版準拠、PDFから抽出）",
     "＋ 教科書 巻末「この本でならう かん字」スクリーンショット。\n",
     f"\n- 現行 143字 → **160字**（不足していた17字を補完）",
     f"\n- 補完した17字: {' '.join(ADD)}",
     "\n\n## 単元と漢字（新しい順）\n\n### 2年上\n"]
for u in UNIT_TITLES:
    if u in UPPER_UNITS:
        L.append(f"- **{u}**: {' '.join(bucket[u])}")
L.append("\n### 2年下\n")
for u in UNIT_TITLES:
    if u not in UPPER_UNITS:
        L.append(f"- **{u}**: {' '.join(bucket[u])}")
L.append("\n## ⚠ 注意\n")
L.append("- 2年は kodomoprint が『新出漢字リスト』ではなく練習ワークシートのため、"
         "初出教材の推定に誤差が出やすい。教科書巻末での確認を推奨。")
L.append("- 上/下の境目は『なかまのことばとかん字』まで＝上、とした。")
L.append("\n## 漢字ごと 旧→新\n\n| 漢字 | 旧 | 新 |\n|---|---|---|")
for k in appear_order:
    o = ORIG_U.get(k, "（新規）")
    nw = newu.get(k, "?")
    L.append(f"| {k} | {o} | {nw}{'' if o == nw else ' ←'} |")
(ROOT / "research/grade2-diff.md").write_text("\n".join(L), encoding="utf-8")

if "--apply" in sys.argv:
    for b in books:
        if b["num"] == "2" and b["vol"] == "上":
            b["items"] = upper
        if b["num"] == "2" and b["vol"] == "下":
            b["items"] = lower
    save_books(books, src, si, sj)
    print("→ kanji-data.js に適用")
