# CardWirth バイナリ仕様メモ(非公式)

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
