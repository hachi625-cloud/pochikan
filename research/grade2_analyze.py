# -*- coding: utf-8 -*-
"""2年生: 標準160字と現行データを突き合わせ、不足字を特定。
kodomoprint 2年PDF から抽出した「教材ごとの出現漢字」で初出教材を推定。
"""
import sys, glob, re
sys.path.insert(0, "research")
from lib import load_books, grade_map

# 小2 教育漢字 160字（学年別漢字配当表）
G2 = ("引羽雲園遠何科夏家歌画回会海絵外角楽活間丸岩顔汽記帰弓牛魚京強教近兄形計"
      "元言原戸古午後語工公広交光考行高黄合谷国黒今才細作算止市矢姉思紙寺自時室"
      "社弱首秋週春書少場色食心新親図数西声星晴切雪船線前組走多太体台地池知茶昼"
      "長鳥朝直通弟店点電刀冬当東答頭同道読内南肉馬売買麦半番父風分聞米歩母方北"
      "毎妹万明鳴毛門夜野友用曜来里理話草")
G2 = list(dict.fromkeys(G2))
print("標準160字:", len(G2))

books, *_ = load_books()
cur = grade_map(books, "2")
print("現行2年:", len(cur), "字")
missing = [k for k in G2 if k not in cur]
extra = [k for k in cur if k not in G2]
print("不足（標準にあって現行に無い）:", "".join(missing), f"  ({len(missing)}字)")
print("余分（現行にあって標準に無い）:", "".join(extra))

# --- 教材ごとの初出推定 ---
titles = ["ふきのとう／図書館たんけん", "春がいっぱい／日記を書こう／ともだちはどこかな",
          "かんさつ名人になろう／同じぶぶんをもつかん字", "スイミー",
          "メモをとるとき／こんなもの、見つけたよ", "あったらいいなと思うものを、絵にかこう／夏がいっぱい",
          "ことばでみちあんない／書いたら、見直そう", "どうぶつ園のじゅうい",
          "ことばあそびをしよう／なかまのことばとかん字", "お手紙",
          "主語と述語に気をつけよう", "かん字の読み方",
          "秋がいっぱい／そうだんにのってください／紙コップ花火の作り方／にたいみのことば、はんたいのいみのことば",
          "みきのたからもの", "冬がいっぱい／かたかなで書くことば",
          "ロボット／カンジーはかせの大発明／すてきなところをつたえよう",
          "スーホの白い馬／楽しかったよ、二年生"]
import fitz
pdfdir = "C:/Users/hachi/AppData/Local/Temp/claude/C--Users-hachi-OneDrive-Desktop-AI-----pochikan/51b91349-f044-4542-b95a-6d62b3436b03/scratchpad/g2pdf"
KANJI = re.compile(r'[\u4e00-\u9fff]')
assigned = {}
per_unit = []
for n, f in enumerate(sorted(glob.glob(pdfdir + "/[0-9][0-9].pdf"))):
    d = fitz.open(f)
    t = "".join(p.get_text() for p in d).replace("\n", "").replace(" ", "")
    here = []
    for ch in t:
        if KANJI.match(ch) and ch in G2 and ch not in assigned:
            assigned[ch] = titles[n]
            here.append(ch)
    per_unit.append((titles[n], here))

print("\n=== 教材ごとの初出2年漢字（kodomoprint PDF由来）===")
tot = 0
for u, ks in per_unit:
    tot += len(ks)
    print(f"[{len(ks):2d}] {u}\n     {''.join(ks)}")
print("合計:", tot, " / 未割当:", "".join(k for k in G2 if k not in assigned))
