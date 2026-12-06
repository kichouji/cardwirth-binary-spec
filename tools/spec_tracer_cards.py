"""Battle / Mate(Cast) / Item / Skill / Beast / Info / Package の独立トレーサ。
サイトの仕様ページの記述だけから書き、実ファイルを最後まで過不足なく読めるかで検証する。
使い方: python -I spec_tracer_cards.py <フォルダ または ファイル>...   (spec_tracer.py と同じフォルダに置く)
"""
import sys, os, struct, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spec_tracer as T
R = T.R

def split_ver(v, edges):
    """id+版 の複合値を (版, id) に分ける。edges=[(上限, 版, 引く値), ...]"""
    for up, ver, sub in edges:
        if v <= up: return ver, v - sub
    raise ValueError(v)
EDGE_CARD = [(19999,0,0),(39999,2,20000),(49999,4,40000),(10**12,5,50000)]
EDGE_OLD = [(19999,0,0),(39999,2,20000),(10**12,4,40000)]

def event_simple(r):
    n = r.d("コンテント数")
    for _ in range(n): T.content(r)

def effect_block(r, ver):
    """効果ブロック(スキル/アイテム/召喚獣 共通)"""
    r.s_("説明"); r.d("身体適性"); r.d("精神適性"); r.by("沈黙"); r.by("全体対象")
    r.by("対象"); r.by("効果種別"); r.by("抵抗"); r.d("成功率"); r.by("視覚効果")
    m = r.d("モーション数")
    for _ in range(m): T.motion(r, ver)
    r.d("回避補正"); r.d("抵抗補正"); r.d("防御補正")
    r.s_("効果音1"); r.s_("効果音2")
    for i in range(5): r.s_("キーコード%d" % (i+1))
    if ver > 2:
        r.by("レア度"); r.s_("シナリオ名"); r.s_("作者")
        n = r.d("カードイベント数")
        for _ in range(n): event_simple(r)
        r.by("hold")
    elif ver > 0:
        r.by("レア度")

def card(data, kind):
    r = R(data)
    r.by("type"); r.img("画像"); r.s_("名前")
    idl = r.d("ID+版"); ver, _ = split_ver(idl, EDGE_CARD)
    effect_block(r, ver)
    if ver >= 5: r.d("宿データ付加(4)")
    if kind == "skill": r.d("必要レベル"); r.d("使用回数")
    elif kind == "item":
        r.d("使用回数"); r.d("最大使用回数"); r.d("価格"); r.d("回避補正2"); r.d("抵抗補正2"); r.d("防御補正2")
    elif kind == "beast":
        r.d("使用回数")
        if ver >= 5: r.by("付帯召喚")
    return r

def info(data):
    r = R(data); r.by("type"); r.img("画像"); r.s_("名前"); r.d("ID+版"); r.s_("説明"); return r

def package(data):
    r = R(data); r.d("先頭4byte"); r.s_("名前"); r.d("ID")
    n = r.d("イベント数")
    for _ in range(n): event_simple(r)
    return r

def cast(data, with_header=True):
    r = R(data)
    r.by("type"); r.img("画像"); r.s_("名前")
    idl = r.d("ID+版"); ver, _ = split_ver(idl, EDGE_OLD)
    for i in range(10): r.by("属性%d" % i)
    r.d("レベル")
    if ver <= 4: r.d("所持金")
    r.s_("説明"); r.d("生命力"); r.d("最大生命力"); r.d("麻痺"); r.d("中毒")
    r.d("回避"); r.d("抵抗"); r.d("防御")
    for n in "dex agl int str vit min".split(): r.d(n)
    for n in "aggressive cheerful brave cautious trickish".split(): r.d(n)
    r.by("精神状態"); r.d("精神持続")
    for n in "bind silence faceup antimagic".split(): r.d("持続" + n)
    for n in "action avoid resist defense".split(): r.d("修正" + n); r.d("持続" + n)
    for k, fn in (("items", lambda: card(None, "item")),):
        pass
    for kind in ("item", "skill", "beast"):
        c = r.d("%s数" % kind)
        for _ in range(c): sub_card(r, kind)
    if ver > 0:
        c = r.d("coupon数")
        for _ in range(c): r.s_("coupon"); r.d("value")
    return r

def sub_card(r, kind):
    r.by("type"); r.img("画像"); r.s_("名前")
    idl = r.d("ID+版"); ver, _ = split_ver(idl, EDGE_CARD)
    effect_block(r, ver)
    if ver >= 5: r.d("宿データ付加(4)")
    if kind == "skill": r.d("必要レベル"); r.d("使用回数")
    elif kind == "item": r.d("使用回数"); r.d("最大使用回数"); r.d("価格"); r.d("a"); r.d("b"); r.d("c")
    else:
        r.d("使用回数")
        if ver >= 5: r.by("付帯召喚")

def battle(data):
    r = R(data)
    r.by("type"); b = r.by("判別byte")
    if b == ord("B"):
        r.raw(69, "不明69"); r.s_("名前"); idl = r.d("ID+版")
    else:
        r.by("?"); r.by("?"); r.by("?"); r.s_("名前"); idl = r.d("ID+40000")
        ver = 4
    n = r.d("イベント数")
    for _ in range(n): T.event(r)
    r.by("spreadtype")
    n = r.d("敵カード数")
    for _ in range(n):
        r.d("敵cast ID"); k = r.d("イベント数")
        for _ in range(k): T.event(r)
        r.s_("フラグ"); r.d("scale"); r.d("left"); r.d("top"); r.by("escape")
    if b != ord("B") or True:
        r.s_("BGM")
    return r

def check(path):
    data = open(path, "rb").read(); t = data[0]; name = os.path.basename(path).lower()
    if name.startswith("battle"): r = battle(data)
    elif name.startswith("mate"): r = cast(data)
    elif name.startswith("item"): r = card(data, "item")
    elif name.startswith("area"):
        r = T.area(data)
    elif name.startswith("skill"): r = card(data, "skill")
    elif name.startswith("beast"): r = card(data, "beast")
    elif name.startswith("info"): r = info(data)
    elif name.startswith("package"): r = package(data)
    else: return None
    return r.p, len(data)

if __name__ == "__main__":
    paths = []
    for a in sys.argv[1:]:
        paths += sorted(glob.glob(os.path.join(a, "*.wid"))) if os.path.isdir(a) else [a]
    bad = 0
    for p in paths:
        try:
            res = check(p)
            if res is None: print("skip", p); continue
            ok = res[0] == res[1]; bad += (not ok)
            print("%-14s 読了 %6d / %6d byte  %s" % (os.path.basename(p), res[0], res[1], "OK(過不足なし)" if ok else "NG"))
        except Exception as e:
            bad += 1; print("%-14s 例外 %r" % (os.path.basename(p), e))
    sys.exit(1 if bad else 0)
