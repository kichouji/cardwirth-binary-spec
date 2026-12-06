# -*- coding: utf-8 -*-
from lib import *

# 共通の部品図 ---------------------------------------------------------
def id_ver_fig():
    return fig("図: 「ID+版」という複合 dword の見分け方(カード類・バトル・キャスト共通)",
        '<svg viewBox="0 0 920 118" width="100%" role="img" aria-label="ID+版の範囲">'
        '<rect x="10" y="30" width="900" height="26" fill="#eef" stroke="#889"/>'
        + "".join('<rect x="%d" y="30" width="%d" height="26" fill="%s" stroke="#889"/><text x="%d" y="48" text-anchor="middle" font-size="12">%s</text>' % (x, w, c, x + w / 2, t)
                  for x, w, c, t in [(10, 180, "#d9e8ff", "0〜19999 版0"), (190, 180, "#cfe9d5", "20000〜39999 版2"), (370, 180, "#fde2b8", "40000〜49999 版4 ←実ファイル"), (550, 360, "#f0d4ee", "50000〜 版5(宿データ内のカード)")])
        + '<text x="10" y="80" font-size="12">ID = 値 − (版ごとの引く数: 0 / 20000 / 40000 / 50000)。ゴブリンの洞窟の Battle・Mate・Item はすべて版4(例: 40001 → ID 1)。</text>'
        '<text x="10" y="100" font-size="12">Mate(キャスト) と Info は 版0・2・4 の3段階、Skill/Item/Beast は 版5 まである(Reboot)。</text></svg>')

def build_index():
    body = '''
<p>CardWirth(クラシック形式)のシナリオ・セーブデータのバイナリ構造を、<b>図と表</b>で整理した非公式の解析メモです。互換エンジン CardWirthPy Reboot と CardWirthRE のソース、および公式サンプル「ゴブリンの洞窟」の実ファイルを突き合わせています。</p>
<div class="good">各項目に確認度の印を付けています: %s 実ファイルで確認済み／%s エンジンのソースの記述どおり(実ファイルでは未確認)／%s 推測を含む／%s 用途不明。</div>
<h2>ページ一覧</h2>
<div class="cards">
<div class="card"><h3><a href="guide.html">読み方</a></h3><p>基本データ型、印の意味、読み進め方。最初にここ。</p></div>
<div class="card"><h3><a href="filetypes.html">ファイル種別</a></h3><p>拡張子と先頭 byte でどのファイルか判別する図。</p></div>
<div class="card"><h3><a href="wid-wsm.html">wid / wsm(エリア)</a></h3><p>Summary.wsm と Area の完全な仕様。BgImage・編集の勘所つき。</p></div>
<div class="card"><h3><a href="battle.html">Battle</a></h3><p>バトル(敵カード・イベント・BGM)。実測済み。</p></div>
<div class="card"><h3><a href="mate.html">Mate(キャスト)</a></h3><p>キャラクターデータ。冒険者・敵・同行者の共通構造。実測済み。</p></div>
<div class="card"><h3><a href="cards.html">Item / Skill / Beast</a></h3><p>3種のカードは大半が同じ構造。差分を一覧に。</p></div>
<div class="card"><h3><a href="effect-motion.html">効果モーション</a></h3><p>カード・効果コンテント共通の「効果」の中身。</p></div>
<div class="card"><h3><a href="info-package.html">Info / Package</a></h3><p>情報カードとパッケージ(共通イベント)。</p></div>
<div class="card"><h3><a href="yado.html">セーブデータ(宿)</a></h3><p>Environment.wyd、冒険者、パーティ、アルバム、荷物袋。</p></div>
<div class="card"><h3><a href="contents.html">コンテント辞書</a></h3><p>opcode 0〜73 の全命令。プロパティ・子の規約・エンジン差。</p></div>
<div class="card"><h3><a href="enums.html">数値の意味表</a></h3><p>適用範囲・状態・属性などの数値と意味の対応。</p></div>
<div class="card"><h3><a href="goblin-walkthrough.html">実例: ゴブリンの洞窟</a></h3><p>実ファイルを先頭から読む解説。バイト列つき。</p></div>
<div class="card"><h3><a href="engine-diff.html">エンジン間の差</a></h3><p>Reboot と RE で読み方・動作が違う点のまとめ。</p></div>
<div class="card"><h3><a href="glossary.html">用語集</a></h3><p>本サイトで使う用語。</p></div>
<div class="card"><h3><a href="about.html">出典・ライセンス</a></h3><p>根拠ソース、ライセンス注意、貢献方法。</p></div>
</div>
<h2>全体像</h2>
%s
<h2>このサイトでできること・できないこと</h2>
<ul><li>できる: ファイルの構造を知る、独自ツール(文字列の修正、一覧化など)を作る手がかりにする。</li>
<li>できない: 本サイトは<b>公式仕様ではありません</b>。ソースコードと手元の実ファイルからの読み取りで、誤りや抜けがあり得ます。</li>
<li>対象はクラシック形式(拡張子 wid/wsm/wyd など)。CardWirthNext のデータ版は一部しか触れません。</li></ul>
''' % (tag("実測"), tag("ソース"), tag("推測"), tag("不明"), fig("図: CardWirth のデータファイルの全体像",
        '<svg viewBox="0 0 920 250" width="100%" role="img" aria-label="全体像">'
        '<rect x="10" y="10" width="440" height="228" rx="8" fill="#eaf3ff" stroke="#6a8cb8"/><text x="230" y="32" text-anchor="middle" font-size="14" font-weight="bold">シナリオ(1フォルダ)</text>'
        + "".join('<rect x="%d" y="%d" width="190" height="34" rx="4" fill="#fff" stroke="#6a8cb8"/><text x="%d" y="%d" text-anchor="middle" font-size="12">%s</text>' % (x, y, x + 95, y + 21, t)
            for x, y, t in [(24, 46, "Summary.wsm 概要"), (232, 46, "Area*.wid エリア"), (24, 88, "Battle*.wid バトル"), (232, 88, "Mate*.wid キャスト"),
                            (24, 130, "Item/Skill/Beast*.wid"), (232, 130, "Info*.wid / Package*.wid"), (24, 172, "素材(bmp/mid/wav…)"), (232, 172, "コンテント木(イベント)")])
        + '<rect x="470" y="10" width="440" height="228" rx="8" fill="#fff4e0" stroke="#c9a064"/><text x="690" y="32" text-anchor="middle" font-size="14" font-weight="bold">宿(セーブデータ)</text>'
        + "".join('<rect x="%d" y="%d" width="190" height="34" rx="4" fill="#fff" stroke="#c9a064"/><text x="%d" y="%d" text-anchor="middle" font-size="12">%s</text>' % (x, y, x + 95, y + 21, t)
            for x, y, t in [(484, 46, "Environment.wyd 設定・記録"), (692, 46, "*.wch / *.wcp 冒険者"), (484, 88, "*.wpl / *.wpt パーティ"), (692, 88, "*.wrm アルバム"), (484, 130, "カード置場の *.wid"), (692, 130, "荷物袋の *.wid")])
        + '<text x="690" y="205" text-anchor="middle" font-size="11" fill="#664">宿のカードは、シナリオと同じ wid 形式(版5)</text>'
        '</svg>', "左は配布される「シナリオ」、右はプレイで生成される「宿」。どちらも同じ基本データ型(dword・string・image)と、同じカード/キャスト構造を使い回しています。"))
    return "index", "CardWirth バイナリ仕様メモ", "CardWirth クラシック形式のファイルを図で読む、非公式の解析資料", body

def build_guide():
    body = '''
<h2>印の意味</h2>
<table class="t"><tbody>
<tr><td>%s</td><td>ゴブリンの洞窟などの実ファイルで、独立に書いた解析プログラムが最後のバイトまで過不足なく読めた箇所。値も実際に見ています。</td></tr>
<tr><td>%s</td><td>エンジン(CardWirthPy Reboot の読み込みコード、CardWirthRE のソース)にその読み方が書かれている箇所。手元の実ファイルには該当データが無く、未検証。</td></tr>
<tr><td>%s</td><td>名前や周辺の状況からの推測。違う可能性があります。</td></tr>
<tr><td>%s</td><td>エンジンが「不明」として読み飛ばしている箇所など。</td></tr></tbody></table>
<h2>基本データ型</h2>
<table class="t"><thead><tr><th>名前</th><th>サイズ</th><th>内容</th><th>確認</th></tr></thead><tbody>
<tr><td>byte</td><td>1</td><td>符号付き。真偽は 0 / 非0。</td><td>%s</td></tr>
<tr><td>word</td><td>2</td><td>符号付き16bit、リトルエンディアン。アルバム・宿帳ヘッダで登場。</td><td>%s</td></tr>
<tr><td>dword</td><td>4</td><td>符号付き32bit、リトルエンディアン。個数・ID・座標、そして「値+版」の複合値に使う。</td><td>%s</td></tr>
<tr><td>string</td><td>4+n</td><td>dword の n(バイト数)＋ n バイトの Shift_JIS(cp932)。通常は末尾に NUL を1つ含む。n=0 は空文字列。</td><td>%s</td></tr>
<tr><td>複数行 string</td><td>4+n</td><td>string と同形式。メッセージ・説明文など。改行は CR LF(0D 0A)。</td><td>%s</td></tr>
<tr><td>image</td><td>4+n</td><td>dword の n ＋ n バイトの画像(BMP など)。n=0 は画像なし。</td><td>%s</td></tr>
</tbody></table>
%s
<p>以降の図では、型ごとに色分けした箱を左から右へ並べます(右端で折り返し)。箱の下の小さな文字が型です。</p>
%s
<h2>「値+版」という畳み込み</h2>
<p>多くの構造は、ID や子の数に「データ版」を足した1つの dword を持ちます。古い版と新しい版で後ろに続く項目が変わるため、まず値から版を割り出し、その版に応じて読みます。</p>
%s
<div class="warn">境界値の扱いはエンジンごとに微妙に違います(例えばコンテントの子の数は、Reboot は 50000 以上すべてを版5、CardWirthRE は 59999 までを版5としそれ以上をエラー)。詳しくは <a href="engine-diff.html">エンジン間の差</a>。</div>
<h2>読み進め方</h2>
<ol><li><a href="filetypes.html">ファイル種別</a>で手元のファイルがどれかを判別する。</li><li>該当ページの「全体の流れ」の図で骨格をつかみ、表で各項目を確認する。</li><li>イベントの中身(コンテント)は <a href="contents.html">コンテント辞書</a> を引く。</li><li>実際のバイト列で確かめたいときは <a href="goblin-walkthrough.html">実例</a> を見る。</li></ol>
''' % (tag("実測"), tag("ソース"), tag("推測"), tag("不明"), tag("実測"), tag("ソース"), tag("実測"), tag("実測"), tag("実測"), tag("実測"),
       lay([("0f 00 00 00", "d", "長さ n=15"), ("83 53 …", "s", "Shift_JIS 本体(n byte)")], title="図: string のバイト配置(例: 長さ15のとき)"),
       lay([("3a 0f 00 00", "d", "長さ n"), ("画像データ n byte", "i", "BMP等。n=0なら無し")], title="図: image のバイト配置"),
       id_ver_fig())
    return "guide", "読み方", "印の意味・基本データ型・読み進め方", body

def build_filetypes():
    rows = [
        ("*.wsm", "(拡張子のみ)", "Summary(シナリオ概要)", "wid/wsm 仕様 §3", "実測"),
        ("*.wid", "0", "Area(エリア)", "wid/wsm 仕様 §4", "実測"),
        ("*.wid", "1", "Battle(バトル)", "Battle", "実測"),
        ("*.wid", "2", "Cast(Mate)。ただしファイル名が battle で始まれば Battle", "Mate / Battle", "実測"),
        ("*.wid", "3", "Item(アイテム)", "Item/Skill/Beast", "実測"),
        ("*.wid", "4", "名前が package… なら Package、mate… なら Cast、それ以外は Info", "Info/Package", "ソース"),
        ("*.wid", "5", "名前が item… なら Item、それ以外は Skill", "Item/Skill/Beast", "ソース"),
        ("*.wid", "6", "名前が info… なら Info、それ以外は Beast", "Info/Package", "ソース"),
        ("*.wid", "7", "Skill(スキル)", "Item/Skill/Beast", "ソース"),
        ("*.wid", "8", "Beast(召喚獣)", "Item/Skill/Beast", "ソース"),
    ]
    t1 = table(["拡張子", "先頭 byte", "判定結果", "解説ページ", "確認"], [(a, b, c, d, tag(m)) for a, b, c, d, m in rows])
    yrows = [("Environment.wyd", "宿全体の設定・ゴシップ・終了印・カード置場など", "type=-1(先頭は文字列 “DATAVERSION_n”)"),
             ("*.wch", "冒険者の宿帳用ヘッダ(名前・画像・主な能力)", "type=0"), ("*.wcp", "冒険者本体(1人分)", "type=1"),
             ("*.wpl", "パーティの概要(名前・メンバー一覧・所持金)", "type=2"), ("*.wpt", "パーティのメンバー実体と荷物袋の一覧、冒険中の状況", "type=3"),
             ("*.wrm", "アルバム(殿堂入りした冒険者)", "type=4"), ("*.whs", "1.20 の宿帳(アルバム+冒険者)", "古い形式。本サイトでは対象外")]
    t2 = table(["宿のファイル", "中身", "備考"], yrows)
    body = '''
<h2>wid / wsm の見分け方</h2>
<p>wsm は拡張子だけで Summary と決まります(先頭は即座に image)。wid は<b>先頭の1 byte</b>が種別ですが、その割り当ては<b>ファイル名にも依存</b>します。これは古いバージョンが書いた種別番号の揺れをエンジン側が吸収するためで、番号だけでは決まらない種別があります。</p>
%s
%s
<div class="warn">実ファイル(ゴブリンの洞窟)では Area=0、Battle=1、Mate=2、Item=3 を確認しました。4 以降はソースの記述のみで、実ファイルでの検証はできていません。</div>
<h2>判定の流れ</h2>
%s
<h2>宿(セーブデータ)のファイル</h2>
%s
<p>カード置場・荷物袋のカードは、シナリオと同じ形式の wid ファイルとして保存されます(版5)。詳しくは <a href="yado.html">セーブデータ(宿)</a>。</p>
''' % (t1, "", fig("図: wid の判定フロー", '<div class="flow"><div class="bx">先頭 byte を読む</div><div class="ar">▶</div><div class="bx">0 → Area</div></div>'
    '<div class="flow"><div class="bx">1 → Battle</div><div class="bx">2 → ファイル名が battle… なら Battle、そうでなければ Mate</div><div class="bx">3 → Item</div></div>'
    '<div class="flow"><div class="bx">4 → package…:Package / mate…:Mate / 他:Info</div><div class="bx">5 → item…:Item / 他:Skill</div><div class="bx">6 → info…:Info / 他:Beast</div><div class="bx">7 → Skill</div><div class="bx">8 → Beast</div></div>',
    "判定ロジックは CardWirthPy Reboot の読み込みコード(cwscenario)に基づく。Reboot 以外のエンジンはこれと同じとは限らない。"), t2)
    return "filetypes", "ファイル種別", "拡張子と先頭 byte による判別、宿のファイル一覧", body

def build_battle():
    ev = lay([("コンテント数", "d"), ("コンテント木×n", "g", "T"), ("発火条件数", "d"), ("発火番号×m", "d"), ("キーコード", "S")], title="図: イベント(Event)の構造(Battle・Area・敵カード・メニューカード共通)")
    flow_ = lay([("type=1", "b"), ("判別 byte", "b", "'B'か否か"), ("(版4) 3byte", "r"), ("名前", "s"), ("ID+40000", "d"), ("イベント数", "d"), ("Event×n", "g"), ("展開方式", "b", "spreadtype"), ("敵カード数", "d"), ("EnemyCard×n", "g"), ("BGM", "s")], title="図: Battle 全体の流れ(版4・実ファイル形式)")
    enemy = lay([("キャストID", "d", "Mate の ID"), ("イベント数", "d"), ("Event×n", "g"), ("フラグ名", "s"), ("拡大率", "d", "scale"), ("左", "d"), ("上", "d"), ("逃走可", "b", "escape")], title="図: EnemyCard(敵カード1枚)")
    rows = [("type", "byte", "ファイル種別。Battle は 1", "実測"), ("判別 byte", "byte", "ここが 'B'(0x42)なら旧形式(69byte の不明領域を持つ)。0 なら新しい形式", "実測(0)/ソース('B')"),
            ("(新形式) 不明3byte", "3×byte", "実測では 00 00 00", "不明"), ("名前", "string", "バトル名(実測例:「ＶＳ見張兵」「決戦」)", "実測"), ("ID+版", "dword", "新形式は ID+40000(実測 40001〜40004)。旧形式は 0/20000 の2段階", "実測"),
            ("イベント数", "dword", "このバトル自体のイベント", "実測"), ("Event×n", "Event", "上の図。発火番号の意味は下記", "実測"), ("展開方式", "byte", "敵カードの並べ方。0=自動 1=カスタム(座標を使う)", "実測(0/1)"),
            ("敵カード数", "dword", "", "実測"), ("EnemyCard×n", "—", "下の図", "実測"), ("BGM", "string", "バトル中のBGM。実測は全て “DefBattle.mid”。旧形式の“版0”では欠落し既定値扱い", "実測")]
    body = '''
<h2>全体の流れ</h2>
%s
<p>Battle は「バトルの設定+敵として並べる Mate(キャスト)の参照+戦闘中に発火するイベント」を持ちます。敵の中身(能力値・スキル)は Battle には入っておらず、<b>キャストID で別ファイル(Mate)を参照</b>します。</p>
<h2>項目表</h2>
%s
<h2>イベント(Event)</h2>
%s
<p>発火番号(確認: %s ＝実ファイル、%s ＝ソース):</p>
<ul><li>負の値 = そのラウンド数(例: <code>-3</code> はラウンド3の開始時)。実ファイルの Battle2 では、ツリー名「ラウンド ３」「ラウンド ４」のイベントがそれぞれ <code>-3</code>・<code>-4</code> で発火。%s</li>
<li><code>4</code> = 毎ラウンド(1.50〜)、<code>5</code> = バトル開始(1.50〜)、<code>6</code> = ラウンド終了(Wsn.4)。%s</li>
<li>それ以外の正の値(例: Battle1 のツリー「逃走」は <code>2</code>、敵の「死亡イベント」は <code>1</code>)は状況イベント。名前から<b>逃走=2、死亡=1</b>と推測しています。%s</li></ul>
<p>キーコード文字列(複数行 string)は、先頭が <code>MatchingType=All</code> のとき「全て一致」で発火(1.50〜)。それ以外は「どれか一致」。%s</p>
<h2>敵カード(EnemyCard)</h2>
%s
<div class="cap">実測: Battle1 は敵1体(Mate ID 2)。Battle2 は5体(展開方式=カスタム、ID 2,1,1,2,2)。Battle3 は8体(カスタム)。Battle4 は1体(自動、ID 3)。</div>
<h2>実測した例(ゴブリンの洞窟)</h2>
%s
<div class="good">独立トレーサ(<code>tools/spec_tracer_cards.py</code>)で Battle1〜4 の4ファイルを最後のバイトまで過不足なく読めました。</div>
''' % (flow_, ftable(rows), ev + '<div class="cap">コンテント木の中身は <a href="contents.html">コンテント辞書</a> と <a href="wid-wsm.html">wid/wsm 仕様の§コンテント木</a>。</div>',
       tag("実測"), tag("ソース"), tag("実測"), tag("ソース"), tag("推測"), tag("ソース"), enemy + ftable([("キャストID", "dword", "敵として使う Mate の ID", "実測"), ("イベント数/Event×n", "dword+…", "この敵固有のイベント(例: 死亡イベント)", "実測"), ("フラグ名", "string", "出現を制御するフラグ。空文字=常に出現", "ソース"), ("拡大率", "dword", "100=等倍", "実測"), ("左 / 上", "dword×2", "カスタム配置時の座標", "実測"), ("逃走可", "byte", "", "ソース")]),
       table(["ファイル", "サイズ", "ID", "イベント数", "展開", "敵数", "BGM"], [("Battle1", "286", "1", "1", "自動", "1", "DefBattle.mid"), ("Battle2", "1061", "2", "3", "カスタム", "5", "DefBattle.mid"), ("Battle3", "1562", "3", "3", "カスタム", "8", "DefBattle.mid"), ("Battle4", "610", "4", "3", "自動", "1", "DefBattle.mid")]))
    return "battle", "Battle(バトル)", "敵カード・戦闘イベント・BGM。公式サンプルで実測済み", body

def build_mate():
    full = lay([("type=2", "b"), ("画像", "i"), ("名前", "s"), ("ID+版", "d"), ("属性×10", "b"), ("レベル", "d"), ("所持金", "d", "版≤4"), ("説明", "S", "先頭に TEXT"), ("生命/最大/麻痺/中毒", "d", "×4"), ("回避/抵抗/防御", "d", "×3"), ("能力×6", "d", "器敏知筋生精"), ("性格×5", "d"), ("精神状態", "b"), ("持続", "d"), ("状態持続×4", "d", "束縛沈黙暴露魔無"), ("能力修正×4", "d", "(値,持続)×4"), ("Item数+カード", "g"), ("Skill数+カード", "g"), ("Beast数+カード", "g"), ("クーポン数+(名,値)", "g")], title="図: Mate(キャスト)全体の流れ")
    rows = [("type", "byte", "2", "実測"), ("画像", "image", "カード画像(実測は 3878 byte の BMP)", "実測"), ("名前", "string", "", "実測"), ("ID+版", "dword", "版0/2/4。実測は 40001〜40004", "実測"),
            ("属性×10", "byte×10", "武器無効/魔法無効/不死/自動人形/聖邪/構造物/火耐性/氷耐性/火弱点/氷弱点(の順。名前はソース上のコメント由来)", "ソース(値は実測:全0)"),
            ("レベル", "dword", "実測 1〜3", "実測"), ("所持金", "dword", "版≤4では存在(Mate は常に版≤4)", "実測"), ("説明", "複数行 string", "先頭に “TEXT” と改行が付く。エンジンは先頭の1回だけ取り除く", "実測"),
            ("生命力 / 最大生命力", "dword×2", "", "実測"), ("麻痺 / 中毒", "dword×2", "状態の持続ターン数", "実測"), ("回避 / 抵抗 / 防御", "dword×3", "能力修正の既定値", "実測"),
            ("能力×6", "dword×6", "器用・敏捷・知力・筋力・生命・精神", "実測"), ("性格×5", "dword×5", "好戦・社交・勇敢・慎重・狡猾", "実測"),
            ("精神状態", "byte", "0=正常 1=睡眠 2=混乱 3=激昂 4=勇敢 5=恐慌", "ソース"), ("精神持続", "dword", "", "ソース"), ("状態持続×4", "dword×4", "束縛・沈黙・暴露・魔法無効", "ソース"), ("能力修正×4", "(dword,dword)×4", "行動力・回避力・抵抗力・防御力の(増減値, 持続)", "ソース"),
            ("所持カード", "3種", "Item数→ItemCard×n、Skill数→SkillCard×n、Beast数→BeastCard×n。各カードは「Item/Skill/Beast」ページの構造", "実測(Mate4 のスキル3枚)"),
            ("クーポン", "dword+…", "版>0 のときのみ。個数 n の後に (名前 string, 値 dword)×n", "実測")]
    body = '''
<h2>全体の流れ</h2>
%s
<p>Mate は敵・同行NPC・(宿では)冒険者の「キャラクター1人分」の基本形です。宿の冒険者(<a href="yado.html">セーブデータ</a>)もこれとほぼ同じ並びで、違いは先頭に画像と type が無く、名前から始まる点などです。</p>
<h2>項目表</h2>
%s
<h2>実測した例</h2>
%s
<div class="warn">説明文の先頭の “TEXT” とそれに続く改行は、古い形式の名残のようです(推測)。エンジンは読み込み時に最初の1つを取り除いています。書き換えツールを作るときは、取り除かずに元の形を保つほうが安全です。</div>
<div class="good">独立トレーサ(<code>tools/spec_tracer_cards.py</code>)で Mate1〜4 を最後のバイトまで過不足なく読めました。Mate4 はスキル3枚(SkillCard)・クーポン3個を含むので、Mate 内の Skill 構造と クーポン構造も同時に検証できています。</div>
''' % (full, ftable(rows), table(["ファイル", "サイズ", "ID", "レベル", "生命力", "スキル", "クーポン"], [("Mate1", "4383", "1", "1", "8", "0", "0"), ("Mate2", "4365", "2", "2", "14", "0", "0"), ("Mate3", "4417", "3", "3", "24", "0", "0"), ("Mate4", "17178", "4", "3", "22", "3(魔法の矢・眠りの雲・精神破壊)", "3")]))
    return "mate", "Mate(キャスト)", "敵・同行者・冒険者に共通するキャラクター構造。公式サンプルで実測済み", body
