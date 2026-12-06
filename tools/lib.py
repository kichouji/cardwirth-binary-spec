# -*- coding: utf-8 -*-
"""サイト生成の共通部品(レイアウト・図・表)。外部読み込みなしの純HTML/CSS/インラインSVGだけを出す。"""
import html, re

esc = html.escape

MARKS = {"実測": "ok", "ソース": "src", "推測": "guess", "不明": "unk"}

def tag(m):
    """信頼度の印。実測=実ファイルで確認 / ソース=エンジンのソースの記述 / 推測 / 不明"""
    base = re.match("(実測|ソース|推測|不明)", m).group(1)
    return '<span class="tag %s">%s</span>' % (MARKS[base], esc(m))

def code(s):
    return "<code>%s</code>" % esc(s)

# ---------- 図: フィールド配列の帯図(SVG) ----------
TYPE_STYLE = {
    "b": ("byte", "#e3d0f5", 54), "d": ("dword", "#c6dcf7", 84), "w": ("word", "#d6e7c4", 66),
    "s": ("string", "#c9efc9", 120), "S": ("複数行string", "#b9e4b9", 120),
    "i": ("image", "#ffd9a8", 110), "r": ("raw", "#e6e6e6", 90), "g": ("反復/子", "#fff2c2", 120),
}

def lay(fields, width=920, title=None, note=None):
    """fields: [(ラベル, 型記号[, 補足])]。型記号 b/d/w/s/S/i/r/g。左→右、折り返して並べる。"""
    x = y = 4; rows = []; h = 44; gap = 4; out = []
    maxx = width - 8
    for f in fields:
        lab, t = f[0], f[1]
        sub = f[2] if len(f) > 2 else ""
        nm, col, w = TYPE_STYLE[t]
        w = max(w, int(len(lab) * 11 + 14)) if len(lab) * 11 + 14 > w else w
        w = min(w, maxx)
        if x + w > maxx:
            x = 4; y += h + gap
        dash = ' stroke-dasharray="4 3"' if t == "g" else ""
        out.append('<rect x="%d" y="%d" width="%d" height="%d" rx="4" fill="%s" stroke="#667"%s/>' % (x, y, w, h, col, dash))
        out.append('<text x="%d" y="%d" text-anchor="middle" font-size="12" fill="#112">%s</text>' % (x + w / 2, y + 18, esc(lab)))
        out.append('<text x="%d" y="%d" text-anchor="middle" font-size="10" fill="#445">%s</text>' % (x + w / 2, y + 34, esc(sub or nm)))
        x += w + gap
    H = y + h + 8
    cap = ('<div class="figt">%s</div>' % esc(title)) if title else ""
    nt = ('<div class="cap">%s</div>' % note) if note else ""
    legend = ('<div class="legend">' + "".join(
        '<span><i style="background:%s"></i>%s</span>' % (c, n) for n, c, _ in
        [TYPE_STYLE[k] for k in "bdsiwrg" if True]) + "</div>")
    return '<div class="fig">%s<svg viewBox="0 0 %d %d" width="100%%" role="img" aria-label="%s">%s</svg>%s%s</div>' % (
        cap, width, H, esc(title or "フィールド配置"), "".join(out), legend, nt)

# ---------- 表 ----------
def table(head, rows, cls="t"):
    h = "".join("<th>%s</th>" % c for c in head)
    b = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % c for c in r) for r in rows)
    return '<div class="tw"><table class="%s"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (cls, h, b)

def ftable(rows):
    """rows: (名前, 型, 説明, 印) の列。番号を自動で振る。"""
    out = []
    for i, r in enumerate(rows, 1):
        nm, ty, ds, mk = r
        out.append((str(i), nm, ty, ds, tag(mk)))
    return table(["#", "項目", "型", "説明", "確認"], out)

# ---------- 図: 流れ(箱と矢印) ----------
def flow(items):
    parts = []
    for it in items:
        if isinstance(it, tuple):
            t, s = it
            parts.append('<div class="bx">%s<small>%s</small></div>' % (esc(t), esc(s)))
        else:
            parts.append('<div class="bx">%s</div>' % esc(it))
    return '<div class="flow">%s</div>' % '<div class="ar">▶</div>'.join(parts)

def fig(title, inner, cap=""):
    return '<div class="fig"><div class="figt">%s</div>%s%s</div>' % (esc(title), inner, ('<div class="cap">%s</div>' % cap) if cap else "")

def warn(s): return '<div class="warn">%s</div>' % s
def good(s): return '<div class="good">%s</div>' % s
def note(s): return '<p class="cap">%s</p>' % s

# ---------- ページ ----------
NAV = [
    ("index.html", "トップ"),
    ("guide.html", "読み方"),
    ("filetypes.html", "ファイル種別"),
    ("wid-wsm.html", "wid/wsm(エリア)"),
    ("battle.html", "Battle"),
    ("mate.html", "Mate(キャスト)"),
    ("cards.html", "Item/Skill/Beast"),
    ("effect-motion.html", "効果モーション"),
    ("info-package.html", "Info/Package"),
    ("yado.html", "セーブデータ(宿)"),
    ("contents.html", "コンテント辞書"),
    ("enums.html", "数値の意味表"),
    ("goblin-walkthrough.html", "実例:ゴブリンの洞窟"),
    ("engine-diff.html", "エンジン間の差"),
    ("glossary.html", "用語集"),
    ("about.html", "出典・ライセンス"),
]

DISCLAIMER = ('非公式の解析メモです。CardWirth・CardWirthPy Reboot・CardWirthRE の作者・権利者とは無関係で、内容は無保証です。'
              '誤りを見つけたら <a href="about.html#contrib">貢献方法</a> を参照してください。')

def nav_html(cur):
    return "".join('<a href="%s"%s>%s</a>' % (h, ' class="cur"' if h == cur else "", esc(t)) for h, t in NAV)

SITEBAR_STYLE = ("<style>.sitebar{background:#16233a;color:#dbe6f6;font:13px/1.8 'Yu Gothic',Meiryo,sans-serif;padding:6px 16px;display:flex;flex-wrap:wrap;gap:4px 12px}"
                 ".sitebar a{color:#9cc3ff;text-decoration:none}.sitebar a.cur{color:#fff;font-weight:bold;text-decoration:underline}</style>")

def sitebar(cur):
    return SITEBAR_STYLE + '<div class="sitebar">%s</div>' % nav_html(cur)

def page(slug, title, lead, body, sub=None, head_extra="", toc_html=None):
    """通常ページを組み立てる。h2 から目次を作る。"""
    ids = []
    def addid(m):
        n = len(ids) + 1
        t = re.sub("<[^>]+>", "", m.group(2))
        mm = re.search(r'id="([^"]+)"', m.group(1) or "")
        i = mm.group(1) if mm else "s%d" % n
        ids.append((i, t))
        return '<h2 id="%s">%s</h2>' % (i, m.group(2))
    if toc_html is None:
        body = re.sub(r"<h2( [^>]*)?>(.*?)</h2>", addid, body)
    toc = toc_html if toc_html is not None else "".join('<a href="#%s">%s</a>' % (n, esc(t)) for n, t in ids)
    return ('<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>%s | CardWirth バイナリ仕様メモ</title><link rel="stylesheet" href="assets/style.css">%s</head><body>'
            '<header><div class="hin"><div class="brand"><a href="index.html">CardWirth バイナリ仕様メモ</a></div><h1>%s</h1><p>%s</p></div></header>'
            '<nav class="top">%s</nav>%s<main>%s</main>'
            '<footer><p>%s</p><p>この内容はコード・文章の転載ではなく、構造の事実を筆者の言葉と図で整理したものです。出典とライセンスは <a href="about.html">出典・ライセンス</a> を参照。</p></footer>'
            '</body></html>') % (esc(title), head_extra, esc(title), lead, nav_html(slug),
                                 ('<nav class="toc"><b>このページ:</b>%s</nav>' % toc) if toc else "", body, DISCLAIMER)

CSS = r"""
:root{--bg:#f4f6f9;--fg:#222;--accent:#3a6ea5;--dark:#24344d}
*{box-sizing:border-box}
body{font-family:"Yu Gothic","Meiryo","Hiragino Sans",sans-serif;margin:0;background:var(--bg);color:var(--fg);line-height:1.75}
header{background:var(--dark);color:#fff;padding:18px 40px}.hin{max-width:1060px;margin:0 auto}
header h1{margin:2px 0;font-size:26px}header p{margin:4px 0 0;color:#c8d4e8}.brand a{color:#9cc3ff;font-size:13px;text-decoration:none}
nav.top{background:#fff;border-bottom:1px solid #ccd;padding:8px 40px;font-size:13px;display:flex;flex-wrap:wrap;gap:2px 14px}
nav.top a{color:#245;text-decoration:none}nav.top a.cur{font-weight:bold;border-bottom:2px solid var(--accent)}
nav.toc{background:#eef3fa;border-bottom:1px solid #ccd;padding:6px 40px;font-size:12.5px;position:sticky;top:0;z-index:5;display:flex;flex-wrap:wrap;gap:2px 12px}
nav.toc a{color:#345;text-decoration:none}nav.toc b{color:#567}
main{max-width:1060px;margin:0 auto;padding:6px 24px 70px}
h2{border-left:8px solid var(--accent);padding:2px 12px;margin-top:46px;background:#e8eff8}h3{margin-top:30px;color:#24446b}h4{margin:18px 0 4px;color:#35557f}
a{color:#1d5aa6}
.fig{background:#fff;border:1px solid #cdd;border-radius:6px;padding:10px 14px;margin:14px 0;overflow-x:auto}.figt{font-weight:bold;font-size:13px;color:#345;margin-bottom:6px}
.legend{font-size:11px;color:#556;margin-top:4px}.legend span{margin-right:12px}.legend i{display:inline-block;width:12px;height:12px;margin-right:3px;vertical-align:-2px;border:1px solid #889}
.tw{overflow-x:auto}table.t{border-collapse:collapse;background:#fff;font-size:13px;margin:10px 0;width:100%}table.t td,table.t th{border:1px solid #bcc;padding:4px 8px;vertical-align:top}table.t th{background:#dde6f2;text-align:left}
table.t td:first-child{white-space:nowrap}
.tag{display:inline-block;font-size:11px;padding:0 7px;border-radius:9px;color:#fff;margin-right:3px;white-space:nowrap}.ok{background:#2e8b57}.src{background:#3a6ea5}.guess{background:#c0742d}.unk{background:#888}
.flow{display:flex;flex-wrap:wrap;align-items:stretch;gap:4px;margin:8px 0}.flow .bx{border:1px solid #556;border-radius:4px;padding:5px 9px;font-size:12px;text-align:center;min-width:70px;background:#fbfdff}.flow .ar{align-self:center;color:#778}
.bx small{display:block;color:#445;font-size:10px}
.cap{font-size:12px;color:#556}.warn{background:#fff6e0;border-left:5px solid #e0a030;padding:6px 12px;margin:10px 0}.good{background:#eaf7ee;border-left:5px solid #2e8b57;padding:6px 12px;margin:10px 0}
code{background:#eef;padding:0 3px;border-radius:3px;font-family:Consolas,monospace;font-size:.92em}
pre{background:#fff;border:1px solid #cdd;border-radius:6px;padding:10px;overflow-x:auto;font-size:12.5px}
footer{max-width:1060px;margin:0 auto;padding:10px 24px 40px;color:#556;font-size:12px;border-top:1px solid #ccd}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px;margin:14px 0}
.card{background:#fff;border:1px solid #cdd;border-radius:8px;padding:10px 14px}.card h3{margin:0 0 4px;font-size:16px}.card p{margin:2px 0;font-size:13px}
.op{background:#fff;border:1px solid #cdd;border-radius:6px;margin:10px 0;padding:6px 14px}.op h3{margin:4px 0;font-size:16px;color:#1c3d66}.op .meta{font-size:12px;color:#556}
.op dl{margin:4px 0;display:grid;grid-template-columns:7em 1fr;gap:2px 8px;font-size:13px}.op dt{color:#567}.op dd{margin:0}
.filter{margin:10px 0;font-size:13px}.filter a{display:inline-block;margin:2px 6px 2px 0;padding:1px 10px;border:1px solid #9ab;border-radius:12px;background:#fff;text-decoration:none}
@media (max-width:640px){header,nav.top,nav.toc{padding-left:14px;padding-right:14px}main{padding:4px 12px 50px}}
"""
