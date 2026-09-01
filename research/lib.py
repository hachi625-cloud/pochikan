# -*- coding: utf-8 -*-
"""共通ユーティリティ: kanji-data.js の BOOKS 読み書き。"""
import json, re, sys, pathlib

sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).parent.parent
DATA = ROOT / "src" / "kanji-data.js"


def load_books():
    src = DATA.read_text(encoding="utf-8")
    m = re.search(r"const BOOKS\s*=\s*", src)
    i = m.end()
    depth = 0
    for n, ch in enumerate(src[i:], i):
        if ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
            if depth == 0:
                j = n + 1
                break
    return json.loads(src[i:j]), src, i, j


def save_books(books, src, i, j):
    arr = json.dumps(books, ensure_ascii=False, separators=(",", ":"))
    DATA.write_text(src[:i] + arr + src[j:], encoding="utf-8", newline="\n")


def grade_map(books, num):
    """num の全項目を k -> item で返す（上下まとめて）。"""
    out = {}
    for b in books:
        if b["num"] == num:
            for it in b["items"]:
                out[it["k"]] = it
    return out
