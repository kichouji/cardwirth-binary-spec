"""独立実装の wid(Area)/wsm(Summary) トレーサ。仕様書の記述だけから書き、実ファイルで検証する。"""
import struct, sys, json

OPS = {0:"Start",1:"Link Start",2:"Start Battle",3:"End",4:"End BadEnd",5:"Change Area",6:"Talk Message",7:"Play Bgm",8:"Change BgImage",9:"Play Sound",10:"Wait",11:"Effect",12:"Branch Select",13:"Branch Ability",14:"Branch Random",15:"Branch Flag",16:"Set Flag",17:"Branch MultiStep",18:"Set Step",19:"Branch Cast",20:"Branch Item",21:"Branch Skill",22:"Branch Info",23:"Branch Beast",24:"Branch Money",25:"Branch Coupon",26:"Get Cast",27:"Get Item",28:"Get Skill",29:"Get Info",30:"Get Beast",31:"Get Money",32:"Get Coupon",33:"Lose Cast",34:"Lose Item",35:"Lose Skill",36:"Lose Info",37:"Lose Beast",38:"Lose Money",39:"Lose Coupon",40:"Talk Dialog",41:"Set StepUp",42:"Set StepDown",43:"Reverse Flag",44:"Branch Step",45:"Elapse Time",46:"Branch Level",47:"Branch Status",48:"Branch PartyNumber",49:"Show Party",50:"Hide Party",51:"Effect Break",52:"Call Start",53:"Link Package",54:"Call Package",55:"Branch Area",56:"Branch Battle",57:"Branch CompleteStamp",58:"Get CompleteStamp",59:"Lose CompleteStamp",60:"Branch Gossip",61:"Get Gossip",62:"Lose Gossip",63:"Branch IsBattle",64:"Redisplay",65:"Check Flag",66:"Substitute Step",67:"Substitute Flag",68:"Branch StepValue",69:"Branch FlagValue",70:"Branch RandomSelect",71:"Branch KeyCode",72:"Check Step",73:"Branch Round"}
# 単純なプロパティ列 (s=文字列 d=dword b=byte)
SIMPLE = {0:"",1:"s",2:"d",3:"b",4:"",5:"d",6:"ss",7:"s",9:"s",10:"d",12:"bb",13:"dbdd",14:"d",15:"s",16:"sb",17:"s",18:"sd",19:"d",22:"d",24:"d",25:"sdb",26:"d",29:"d",31:"d",32:"sdb",33:"d",36:"d",38:"d",39:"sdb",41:"s",42:"s",43:"s",44:"sd",45:"",46:"bd",47:"bb",48:"d",49:"",50:"",51:"",52:"s",53:"d",54:"d",55:"",56:"",57:"s",58:"s",59:"s",60:"s",61:"s",62:"s",63:"",64:"",65:"s",66:"ss",67:"ss",68:"ss",69:"ss",71:"bbs",72:"sdb",73:"bd"}
CARD3 = {20,21,23,27,28,30,34,35,37}   # id d, (ver>2: number d, scope b)

class R:
    def __init__(s, data): s.b=data; s.p=0; s.t=[]; s.depth=0
    def rec(s, kind, off, n, val, label): s.t.append(dict(kind=kind,off=off,len=n,val=val,label=label,depth=s.depth))
    def d(s,label):
        o=s.p; v=struct.unpack_from("<i",s.b,o)[0]; s.p+=4; s.rec("dword",o,4,v,label); return v
    def by(s,label):
        o=s.p; v=struct.unpack_from("<b",s.b,o)[0]; s.p+=1; s.rec("byte",o,1,v,label); return v
    def raw(s,n,label):
        o=s.p; s.p+=n; s.rec("raw",o,n,s.b[o:o+n].hex(),label)
    def s_(s,label):
        o=s.p; n=struct.unpack_from("<i",s.b,o)[0]; s.p+=4
        body=s.b[s.p:s.p+n]; s.p+=n
        txt=body.decode("cp932","replace")
        s.rec("string",o,4+n,txt,label); return txt
    def img(s,label):
        o=s.p; n=struct.unpack_from("<i",s.b,o)[0]; s.p+=4+n; s.rec("image",o,4+n,n,label)
    def prop(s,spec,labels=None):
        for i,c in enumerate(spec):
            l=(labels[i] if labels else "prop")
            {"s":s.s_,"d":s.d,"b":s.by}[c](l)

def bgimage(r):
    r.d("left"); r.d("top")
    w=r.d("width(+版)"); r.d("height")
    if w<=39999: v=2
    elif w<=49999: v=4
    elif w<=59999: v=5
    else: v=6
    if v<=5:
        r.s_("画像パス"); r.by("mask")
        if v>2: r.s_("flag"); r.by("unknown")
    else:
        t=r.by("bgtype")
        if t==2:
            r.by("mask"); r.s_("text"); r.s_("font"); r.d("fontsize"); r.raw(4,"RGBA")
            st=r.by("style")
            if st&0x10: r.by("縁type"); r.raw(4,"縁RGBA"); r.d("縁width")
            r.by("?");r.d("?");r.d("?");r.by("?"); r.s_("flag"); r.by("unknown")
        elif t==3:
            r.by("blend"); g=r.by("gradient"); r.raw(4,"BGRA")
            if g: r.raw(4,"BGRA2")
            r.s_("flag"); r.by("unknown")
        else: raise ValueError("bgtype %d @%d"%(t,r.p))

def motion(r, ver):
    tab=r.by("tabtype")
    if ver>2: r.raw(5,"unk5")
    r.by("element")
    if tab!=8: r.by("type")
    if tab in (0,1): r.by("damagetype"); r.d("value")
    elif tab in (3,4):
        if ver>2: r.d("duration")
    elif tab==5:
        r.d("value")
        if ver>2: r.d("duration")
    elif tab in (2,6,7): pass
    else: raise ValueError("motion tab %d"%tab)

def content(r):
    o=r.p
    op=r.by("opcode"); name=r.s_("content name")
    n=r.d("子数(+版)")
    if n<=39999: v=2
    elif n<=49999: v=4; n-=40000
    else: v=5; n-=50000
    r.t[-1]["val"]="%d (ver%d, 子%d)"%(r.t[-1]["val"],v,n)
    r.depth+=1
    for _ in range(n): content(r)
    r.depth-=1
    if v>=5: r.d("v5 marker")
    r.t.append(dict(kind="opmark",off=o,len=0,val=OPS[op],label="op",depth=r.depth))
    if op in CARD3:
        r.d("id")
        if v>2: r.d("number"); r.by("scope")
    elif op==6: r.s_("素材パス"); r.s_("本文")
    elif op==8:
        c=r.d("bg数")
        for _ in range(c): bgimage(r)
    elif op==11:
        for l,c in [("level","d"),("target","b"),("effecttype","b"),("resist","b"),("success","d"),("sound","s"),("visual","b")]: {"d":r.d,"b":r.by,"s":r.s_}[c](l)
        m=r.d("motion数")
        for _ in range(m): motion(r,v)
    elif op==40:
        mem=r.by("member")
        if mem==3:
            c=r.d("coupon数")
            for _ in range(c): r.s_("coupon"); r.d("value")
        c=r.d("台詞数")
        for _ in range(c): r.s_("必要coupon"); r.s_("台詞")
    elif op==70:
        r.by("castranges"); st=r.by("style")
        if st&1: r.d("minLv"); r.d("maxLv")
        if st&2: r.by("status")
    elif op in SIMPLE: r.prop(SIMPLE[op])
    else: raise ValueError("op %d"%op)

def event(r):
    c=r.d("コンテント数")
    for _ in range(c): content(r)
    n=r.d("発火条件数")
    for _ in range(n): r.d("発火番号")
    r.s_("keycodes")

def area(data):
    r=R(data)
    r.by("type(0=Area)"); r.raw(4,"header4(先頭!='B')")  # first byte of these 4 is 'b' in Reboot
    r.s_("エリア名"); r.d("ID+40000")
    n=r.d("イベント数")
    for _ in range(n): event(r)
    r.by("spreadtype")
    n=r.d("メニューカード数")
    for _ in range(n):
        r.by("?"); r.img("埋込画像"); r.s_("カード名"); r.d("?"); r.s_("説明")
        k=r.d("イベント数")
        for _ in range(k): event(r)
        r.s_("flag"); r.d("scale"); r.d("left"); r.d("top"); r.s_("画像パス")
    n=r.d("背景セル数")
    for _ in range(n): bgimage(r)
    return r

def summary(data):
    r=R(data)
    r.img("画像"); r.s_("タイトル"); r.s_("解説"); r.s_("作者"); r.s_("必要coupon"); r.d("必要coupon数")
    a=r.d("開始エリア(+版)")
    n=r.d("ステップ数")
    for _ in range(n):
        r.s_("step名"); r.d("初期値")
        for i in range(10): r.s_("値%d名"%i)
    n=r.d("フラグ数")
    for _ in range(n):
        r.s_("flag名"); r.by("初期値"); r.s_("True名"); r.s_("False名")
    r.d("不明")
    if a>=20000: r.d("lvmin"); r.d("lvmax")
    return r

if __name__=="__main__":
    path=sys.argv[1]; data=open(path,"rb").read()
    r=(summary if path.lower().endswith(".wsm") else area)(data)
    print(path, "read", r.p, "of", len(data), "OK" if r.p==len(data) else "MISMATCH", len(r.t),"fields")
