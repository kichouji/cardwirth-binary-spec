# -*- coding: utf-8 -*-
"""静的サイト生成: python3 build_site.py <出力フォルダ> <既存ページのフォルダ(binary-spec)>
ビルド不要の純HTML/CSS(外部読み込みなし)を出力する。出力先に .nojekyll と README.md も置く。"""
import os, sys, re, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib, pages1, pages2, pages3

out = os.path.abspath(sys.argv[1]); src = os.path.abspath(sys.argv[2])
os.makedirs(os.path.join(out, "assets"), exist_ok=True)
os.makedirs(os.path.join(out, "tools"), exist_ok=True)

builders = [pages1.build_index, pages1.build_guide, pages1.build_filetypes, pages1.build_battle, pages1.build_mate,
            pages2.build_cards, pages2.build_effect, pages2.build_info_pkg, pages2.build_yado,
            pages3.build_contents, pages3.build_enums, pages3.build_engine, pages3.build_glossary, pages3.build_about]
for b in builders:
    slug, title, lead, body = b()
    with open(os.path.join(out, slug + ".html"), "w", encoding="utf8", newline="\n") as f:
        f.write(lib.page(slug + ".html", title, lead, body))

with open(os.path.join(out, "assets", "style.css"), "w", encoding="utf8", newline="\n") as f:
    f.write(lib.CSS)

# 既存ページの取り込み: 本文と専用スタイルは保ち、ヘッダ・メニュー・目次・フッタは全ページ共通の lib.page に統一する
def import_page(srcname, dst, title):
    t = open(os.path.join(src, srcname), encoding="utf8").read()
    # 旧形式(サイト共通バーを後付けしたもの)が入力でも同じ結果になるよう、後付け部分を取り除く
    t = re.sub(r"<style>\.sitebar\{.*?</style><div class=\"sitebar\">.*?</div>", "", t, count=1, flags=re.S)
    t = re.sub(r'<div style="max-width:1060px;margin:0 auto;padding:6px 24px 40px;[^"]*">.*?</div></body>', "</body>", t, count=1, flags=re.S)
    # 冒頭の「免責・ライセンス上の注意」枠は about.html に集約し、ここでは1行のリンクにする(goblin 側は #s0 のアンカーを残す)
    t, k = re.subn(r'<div class="warn" id="(disc|s0)"><b>免責・ライセンス上の注意</b>.*?</ul></div>',
                   lambda m: '<p class="cap" id="%s">非公式・無保証の解析メモです。免責・ライセンス上の注意は <a href="about.html#disclaimer">出典・ライセンス</a> にまとめています。</p>' % m.group(1), t, count=1, flags=re.S)
    assert k == 1, srcname
    st = re.search(r"<style>(.*?)</style>", t, re.S).group(1)
    # サイト共通の見た目と衝突する規則(ヘッダ・メニュー・本文枠)は取り除く
    rules = re.findall(r"[^{}]+\{[^{}]*\}", st)
    keep = [r for r in rules if not re.match(r"\s*(header|nav|main|body)\b", r)]
    h = re.search(r"<header><h1>(.*?)</h1><p>(.*?)</p></header>", t, re.S)
    n = re.search(r"<nav>(.*?)</nav>", t, re.S)
    m = re.search(r"<main>(.*)</main>", t, re.S)
    if not m:  # main が無い版: nav の後ろから body 末尾まで
        m = re.search(r"</nav>\s*(.*)</body>", t, re.S)
    assert h and n and m, srcname
    h1 = h.group(1)
    return dst, title, h.group(2), m.group(1), "<style>%s</style>" % "".join(keep), n.group(1)

for srcname, dst, title in [("wid_wsm_binary_spec_public.html", "wid-wsm.html", "wid / wsm(エリア)バイナリ仕様"), ("goblin_cave_binary_walkthrough.html", "goblin-walkthrough.html", "実例: ゴブリンの洞窟")]:
    dst, title, lead, body, head_extra, toc = import_page(srcname, dst, title)
    with open(os.path.join(out, dst), "w", encoding="utf8", newline="\n") as f:
        f.write(lib.page(dst, title, lead, body, head_extra=head_extra, toc_html=toc))

open(os.path.join(out, ".nojekyll"), "w").close()
here = os.path.dirname(os.path.abspath(__file__))
for fn in ["build_site.py", "lib.py", "data_contents.py", "pages1.py", "pages2.py", "pages3.py", "spec_tracer.py", "spec_tracer_cards.py", "check_site.py"]:
    d = os.path.join(out, "tools", fn)
    if not (os.path.exists(d) and os.path.samefile(os.path.join(here, fn), d)):
        shutil.copy(os.path.join(here, fn), d)
print("built", out)

README = """# CardWirth バイナリ仕様メモ(非公式)

CardWirth クラシック形式(wid / wsm / wyd など)のバイナリ構造を、**図と表**で整理した静的サイトです。
互換エンジン CardWirthPy Reboot・CardWirthRE のソースと、公式サンプルシナリオ「ゴブリンの洞窟」の実ファイルを突き合わせて作っています。

公開URL(GitHub Pages): https://kichouji.github.io/cardwirth-binary-spec/
リポジトリ: https://github.com/kichouji/cardwirth-binary-spec

> **非公式・無保証**: CardWirth、CardWirthPy Reboot、CardWirthRE の作者・権利者とは無関係の個人による解析メモです。内容の正確さは保証しません。使用は自己責任でお願いします。

## 中身

| ページ | 内容 |
|---|---|
| index.html | トップ・全体像 |
| guide.html | 読み方・基本データ型・確認度の印(実測/ソース/推測/不明) |
| filetypes.html | 拡張子と先頭 byte によるファイル種別の判別 |
| wid-wsm.html | Summary.wsm と Area(エリア)、BgImage、編集の勘所 |
| battle.html / mate.html / cards.html / effect-motion.html / info-package.html | 各ファイル種別の構造 |
| yado.html | セーブデータ(宿): Environment.wyd・冒険者・パーティ・アルバム |
| contents.html | コンテント(イベント命令) opcode 0〜73 の辞書 |
| enums.html | 数値と意味の対応表 |
| goblin-walkthrough.html | 実ファイル(ゴブリンの洞窟)を先頭から読む解説 |
| engine-diff.html | エンジン間の差 |
| glossary.html / about.html | 用語集 / 出典・ライセンス・貢献方法 |

各項目には確認度の印を付けています。実測=実ファイルで確認、ソース=エンジンのソースの記述、推測、不明。

## 公開方法(GitHub Pages)

ビルドは不要です(純粋な静的 HTML/CSS。JavaScript・外部読み込みなし)。このフォルダの中身をリポジトリのルート、または `docs/` に置き、
Settings → Pages で公開元を「Deploy from a branch」、Branch を `main` / `/ (root)` にします(このリポジトリはルート公開)。`.nojekyll` を同梱しているので Jekyll 処理は行われません。

## 再生成と検証(tools/)

    python3 tools/build_site.py <出力先> <既存ページの置き場>   # HTML を生成(既存ページ=wid-wsm・実例の元HTMLが必要)
    python3 tools/check_site.py <サイトのフォルダ>             # リンク・外部参照・ローカル情報の検査
    python3 tools/spec_tracer_cards.py <wid のあるフォルダ>     # Battle/Mate/Item 等の独立トレーサ

`spec_tracer.py`(wid/wsm)と `spec_tracer_cards.py` は、サイトの記述だけから書いた独立の読み取りプログラムです。
手元の実ファイルを最後の1バイトまで過不足なく読めるかで、記述を検証しています(実ファイルは同梱していません)。

## 出典とライセンスの注意

- CardWirthPy Reboot: プログラム本体は MIT ライセンス(同梱の画像・音声・外部ライブラリは別)。コードや文章は転載していません。
- CardWirthRE: **リポジトリにライセンスの記載が見当たりません**。コードや文章は転載していません。公開前に作者へ確認することを推奨します。
- 「ゴブリンの洞窟」は CardWirth 付属の公式サンプルで、著作権は権利者に帰属します。構造の説明に必要な名称・数値・短いバイト列だけを例示し、本文や画像は含めていません。
- 他者の文章・表の転載はしていません。構造の事実を自分の言葉と図で記述しています。

## このサイトのライセンス

このリポジトリの**文章・図・HTML・生成スクリプト(tools/)**は [MIT License](LICENSE) です(Copyright (c) 2026 kichouji)。

ただし次は**MIT の対象外**で、それぞれの権利者に帰属します。
- 公式サンプルシナリオ「ゴブリンの洞窟」の名称・文言・データ(構造説明のために名称・数値・短いバイト列を例示しているのみ)。
- CardWirth、CardWirthPy Reboot、CardWirthRE およびその作者・権利者の名称・著作物。本サイトはそれらのコードや文章を転載していません。
- 注意: CardWirthRE のリポジトリにはライセンスの記載が見当たりません。参照して書いた記述を含むため、不安があれば作者に確認してください。公式サンプルの配布条件は付属の規約も確認してください。

## 貢献方法

誤りや抜けの報告、追記は Issue か Pull Request で。根拠(ソースの箇所、または再現できる実ファイルの条件)を添え、確認度の印を付けてください。
個人の環境(パス、ユーザー名、宿の名前)や、配布が許されていないデータは載せないでください。
HTML は `tools/` の生成スクリプトが作るので、`tools/data_contents.py`(命令辞書)や `tools/pages*.py` を直してください。
"""
LICENSE = """MIT License

Copyright (c) 2026 kichouji

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

Note: third-party materials (e.g. names/data of the official sample scenario,
and the works of CardWirth / CardWirthPy Reboot / CardWirthRE and their
authors) are not covered by this license. See README.md.
"""
with open(os.path.join(out, "LICENSE"), "w", encoding="utf8", newline="\n") as f:
    f.write(LICENSE)
with open(os.path.join(out, ".gitignore"), "w", encoding="utf8", newline="\n") as f:
    f.write("__pycache__/\n*.pyc\n*.wid\n*.wsm\n*.wyd\n*.wch\n*.wcp\n*.wpl\n*.wpt\n*.wrm\n*.bmp\n*.mid\n*.wav\n.DS_Store\nThumbs.db\n")
with open(os.path.join(out, "README.md"), "w", encoding="utf8", newline="\n") as f:
    f.write(README)
