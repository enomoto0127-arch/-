#!/usr/bin/env python3
"""ソースHTML と images/ から、画像を全て埋め込んだ単一HTMLを生成する。
   使い方: python tools/build_single.py [出力ファイル名] [入力ファイル名]
   入力ファイル名省略時は index.html を使用（従来どおり）。
"""
import base64
import os
import re
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "campaign.html"
SRC = sys.argv[2] if len(sys.argv) > 2 else "index.html"


def data_uri(path: str) -> str:
    if not os.path.exists(path):
        raise SystemExit(f"画像が見つかりません: {path}")
    mime = "image/png" if path.lower().endswith(".png") else "image/jpeg"
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    return f"data:{mime};base64,{b64}"


def main() -> None:
    html = open(SRC, encoding="utf-8").read()
    # CSS の url("images/..") を data URI に
    html = re.sub(r'url\("(images/[^"]+)"\)',
                  lambda m: f'url("{data_uri(m.group(1))}")', html)
    # <img src="images/.."> を data URI に
    html = re.sub(r'src="(images/[^"]+)"',
                  lambda m: f'src="{data_uri(m.group(1))}"', html)

    # 実際の画像参照だけを検査する。コメントや説明文中の "images/" には反応させない。
    leftover = re.findall(r"""(?:url\(["']?|src=["'])images/[^"')]+""", html)
    if leftover:
        raise SystemExit("埋め込み漏れがあります: " + ", ".join(sorted(set(leftover))[:5]))

    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"built {OUT} ({len(html.encode('utf-8')) / 1048576:.2f} MB)")


if __name__ == "__main__":
    main()
