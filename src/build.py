"""ポチッと漢字 ビルド: src/shell.html + src/kanji-data.js + src/app.js -> ../index.html

使い方:  python src/build.py   （プロジェクト直下から実行）
編集は src/ の中の shell.html / kanji-data.js / app.js を触り、これを実行して
単一ファイルの index.html を作り直す。
"""
import sys
import pathlib

src = pathlib.Path(__file__).parent
root = src.parent
shell = (src / "shell.html").read_text(encoding="utf-8")
data = (src / "kanji-data.js").read_text(encoding="utf-8")
app = (src / "app.js").read_text(encoding="utf-8")

for name, txt in (("kanji-data.js", data), ("app.js", app)):
    if "</script" in txt.lower():
        sys.exit(f"ERROR: {name} に </script> が含まれています")

out = shell.replace(
    '<script src="kanji-data.js"></script>',
    "<script>\n" + data + "\n</script>",
).replace(
    '<script src="app.js"></script>',
    "<script>\n" + app + "\n</script>",
)

(root / "index.html").write_text(out, encoding="utf-8", newline="\n")
print(f"index.html を書き出しました ({len(out):,} 文字)")
