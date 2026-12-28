from latin import *
from pen import *
AX=lambda p:(XH+ASC)/2
# ---- punctuation
def sb_(p,w,l,r=None,mw=None): p.box(w,l,r,mw=mw if mw is not None else w,grow=0)
@g(',')
def comma(p,y=0): sb_(p,p.V+6,ST-14); x=p.xc; a=p.V*.62+3; p.poly((x-a*.7,y+p.V*1.1),(x+a,y+p.V*1.1),(x+a,y+p.V*.35),(x-a*.75,y-p.V*.95-20),(x-a*1.05,y-p.V*.55-20),(x-a*.1,y+p.V*.1))
@g(':')
def colon(p): period(p); p.dot(p.xc,XH-p.V*.62,1.2)
@g(';')
def semi(p): comma(p); p.dot(p.xc,XH-p.V*.62,1.2)
@g('…')
def ell(p):
    sb_(p,3*p.V+300,60,mw=460); 
    for k in range(3): p.dot(lerp(p.L+p.V*.6,p.Rt-p.V*.6,k/2),p.V*.52+2,lerp(1.2,1.0,p.m))
@g('·')
def mid(p): sb_(p,p.V+4,ST-6); p.dot(p.xc,XH*.52,1.2)
@g('•')
def bul(p): sb_(p,210,60); p.O2(p.xc-100,p.xc+100,XH*.5-100,XH*.5+100)
@g('!')
def ex(p): sb_(p,p.V+4,ST); p.dot(p.xc,p.V*.52+2,1.2); p.S((p.xc,p.V*1.1+p.g+p.V/2+14),(p.xc,CAP),a='/')
@g('?')
def qu(p): p.box(396,24,30,mw=420); p.S((p.L+p.H/2,CAP-p.H/2),(p.xr,CAP-p.H/2),(p.xr,CAP*.46),(p.xc-10,CAP*.46,90),(p.xc-10,p.V*1.1+p.g+p.V/2+14),a='/',z='/',R=190); p.dot(p.xc-10,p.V*.52+2,1.2)
def inv(f):
    def h(p): f(p); p.turn(p.w/2,XH/2)
    return h
G['¡']=inv(ex); G['¿']=inv(qu)
def tick(p,x,y,s=1,flip=False):
    n=len(p.c); a=(p.V*.56+6)*s; p.poly((x-a*.7,y+p.V*.7*s),(x+a,y+p.V*.7*s),(x+a,y),(x-a*.55,y-p.V*1.05*s-26),(x-a,y-p.V*.75*s-24),(x-a*.1,y-p.V*.12*s))
    if flip: p.turn(x,y-p.V*.2*s,n)
Qy=lambda p:CAP-p.V*.7
def quo(n,y,flip):
    def h(p):
        d=p.V*1.36+62; sb_(p,p.V*1.36+(n-1)*d,30)
        for k in range(n): tick(p,p.xc+(k-(n-1)/2)*d,y(p)-p.V*.18,1.32,flip)
    return h
G['’']=quo(1,Qy,0);G['‘']=quo(1,Qy,1);G['”']=quo(2,Qy,0);G['“']=quo(2,Qy,1);G['‚']=quo(1,lambda p:p.V*.35,0);G['„']=quo(2,lambda p:p.V*.35,0)
def pr(n,sl=0):
    def h(p):
        d=p.V+62; sb_(p,p.V+(n-1)*d,44)
        for k in range(n): x=p.xc+(k-(n-1)/2)*d; p.S((x,CAP-230),(x,CAP-p.V/2),z='/')
    return h
G["'"]=pr(1);G['"']=pr(2)
def dash(w,y,l=40,mw=None):
    def h(p): sb_(p,w,l,mw=mw or min(w,460)); p.S((p.L+p.H/2,y),(p.Rt-p.H/2,y),a='/',z='/')
    return h
G['-']=dash(280,XH*.5,mw=380);G['‐']=G['‑']=G['\u00ad']=G['-'];G['–']=dash(480,XH*.5,34,520);G['—']=dash(860,XH*.5,30,600);G['―']=G['—'];G['−']=dash(450,CAP*.46,60);G['_']=dash(560,-120,0,600);G['¯']=dash(320,CAP-20,30)
def par(l,flip):
    def h(p):
        sb_(p,176+p.V*.3,56,26,mw=200); p.S((p.Rt-p.H*.2,ASC+10),(p.xl,ASC+10,150),(p.xl,-130,150),(p.Rt-p.H*.2,-130)); 
        if flip: p.flip(p.w/2)
    return h
def bk(p): t_=1-.36*max(0,p.k)/80; return dict(V=p.V*t_,H=p.H*t_)
def paren(flip):
    def h(p):
        sb_(p,176+p.V*.5,52,26,mw=200); c=ASC-60; p.S((p.Rt-30,ASC+34),(p.xl,ASC-150,60),(p.xl,-10,60),(p.Rt-30,-194),V=p.V*(1-.3*max(0,p.k)/80))
        if flip: p.flip(p.w/2)
    return h
def brk(flip):
    def h(p):
        sb_(p,150+p.V*.5,66,30,mw=200); p.S((p.Rt-p.H*.2,ASC+10),(p.xl,ASC+10,0),(p.xl,-150,0),(p.Rt-p.H*.2,-150),a='/' if not flip else '\\',z='/' if not flip else '\\',**bk(p))
        if flip: p.flip(p.w/2)
    return h
def brc(flip):
    def h(p):
        sb_(p,190+p.V*.6,34,26,mw=230); x=p.xc; m_=(ASC-140)/2; p.S((p.Rt-10,ASC+10),(x,ASC+10,80),(x,m_,80),(p.L,m_),**bk(p)); p.S((p.Rt-10,-150),(x,-150,80),(x,m_,80),(p.L,m_),**bk(p))
        if flip: p.flip(p.w/2)
    return h
for a_,b_,fn in(('(',')',paren),('[',']',brk),('{','}',brc)): G[a_]=fn(0); G[b_]=fn(1)
@g('/')
def sl(p): sb_(p,330,12,mw=400); p.D(p.Rt,ASC+20,p.L,-120,st=1,sb=-1)
@g('⁄')
def frs(p): p.w=lerp(140,600,p.m); p.D(p.w/2+190,CAP,p.w/2-190,0)
@g('\\')
def bsl(p): sl(p); p.flip(p.w/2)
@g('|')
def pipe(p): sb_(p,p.V,90); p.S((p.xc,-190),(p.xc,ASC+60))
@g('¦')
def bpipe(p): sb_(p,p.V,90); p.S((p.xc,-190),(p.xc,210),z='/'); p.S((p.xc,360),(p.xc,ASC+60),a='/')
MY=CAP*.46
def opw(p,w=450): sb_(p,w,56,mw=450)
@g('+')
def plus(p): opw(p); r=(p.Rt-p.L)/2; p.S((p.L,MY),(p.Rt,MY)); p.S((p.xc,MY-r),(p.xc,MY+r))
@g('±')
def pm(p): opw(p); r=(p.Rt-p.L)/2; p.S((p.L,MY+60),(p.Rt,MY+60)); p.S((p.xc,MY+60-r*.85),(p.xc,MY+60+r*.85)); p.S((p.L,p.H/2),(p.Rt,p.H/2))
@g('=')
def eq(p): opw(p); d=70+p.H*.42; p.S((p.L,MY+d),(p.Rt,MY+d)); p.S((p.L,MY-d),(p.Rt,MY-d))
@g('≠')
def neq(p): eq(p); p.D(p.xc+130,MY+270,p.xc-130,MY-270)
@g('≈')
def appr(p): tilde(p,85); tilde(p,-85,1)
@g('×')
def mul(p): opw(p,390+max(0,p.k)); r=(p.Rt-p.L)/2; p.D(p.L,MY+r,p.Rt,MY-r,st=-1,sb=1); p.D(p.Rt,MY+r,p.L,MY-r,st=1,sb=-1)
@g('÷')
def div(p): opw(p); p.S((p.L,MY),(p.Rt,MY)); e_=165+max(0,p.k)*.75; p.dot(p.xc,MY+e_,1.1-.2*max(0,p.k)/80); p.dot(p.xc,MY-e_,1.1-.2*max(0,p.k)/80)
def tilde(p,dy=0,again=0):
    if not again: opw(p,460)
    y=MY+dy; a=46; p.poly((p.L,y-a-p.H*.4),(p.L,y-a*.2+p.H*.3),(p.L+110,y+a+p.H*.5),(p.L+190,y+a+p.H*.5),(p.Rt-150,y-a+p.H*.55),(p.Rt,y+a+p.H*.4),(p.Rt,y+a*.2-p.H*.3),(p.Rt-110,y-a-p.H*.5),(p.Rt-190,y-a-p.H*.5),(p.L+150,y+a-p.H*.55))
G['~']=tilde
def ang(p,x0,x1,y0,y1):
    """a pointed hook, point at x0"""
    m_=(y0+y1)/2; p.D(x1,y1,x0,m_-0,d=p.G*.92,st=1,sb=-1); p.D(x1,y0,x0,m_,d=p.G*.92,st=1,sb=-1)
@g('<')
def lt(p): opw(p,430); ang(p,p.L,p.Rt,MY-220,MY+220)
@g('>')
def gt(p): lt(p); p.flip(p.w/2)
@g('≤')
def le(p): opw(p,430); ang(p,p.L,p.Rt,150,570); p.S((p.L,p.H/2),(p.Rt,p.H/2))
@g('≥')
def ge(p): le(p); p.flip(p.w/2)
@g('^')
def hat(p): opw(p,400); hw=p.G; p.D(p.xc-hw*.5,CAP,p.L,CAP-260,st=-1,sb=-1); p.D(p.xc+hw*.5,CAP,p.Rt,CAP-260,st=1,sb=1)
def guil(n,flip):
    def h(p):
        d=p.V+92; sb_(p,150+p.V*.5+(n-1)*d,40,mw=150+p.V*.5+(n-1)*d); w=p.Rt-p.L-(n-1)*d
        for k in range(n): ang(p,p.L+k*d,p.L+k*d+w,XH*.5-150,XH*.5+150)
        if flip: p.flip(p.w/2)
    return h
G['‹']=guil(1,0);G['›']=guil(1,1);G['«']=guil(2,0);G['»']=guil(2,1)
@g('*')
def ast(p):
    sb_(p,330,40,mw=400); y_=CAP-160; r=150; p.S((p.xc,y_-r),(p.xc,y_+r)); 
    for s in(1,-1): p.D(p.xc+s*r*.92,y_+r*.55,p.xc-s*r*.92,y_-r*.55,d=p.G*.9)
@g('#')
def hash_(p):
    p.box(560,34,mw=500); d=(p.Rt-p.L)*.18
    for s in(-1,1): p.D(p.xc+s*d+46,CAP,p.xc+s*d-46,0,d=p.G*.86)
    for y_ in(CAP*.33,CAP*.67): p.S((p.L+p.H*.4,y_),(p.Rt-p.H*.4,y_),a='/',z='/',H=p.H*.88)
def ringat(p,x0,x1,y0,y1,k=.82,R=140): p.O(x0,x1,y0,y1,R=R,V=p.V*k,H=p.H*k)
@g('%')
def pct(p): p.box(740,30,mw=550); q=lerp(270,232,p.m)+p.k*.35; k=lerp(.82,.68,p.m); ringat(p,p.L,p.L+q,CAP*.5,CAP,k); ringat(p,p.Rt-q,p.Rt,0,CAP*.5,k); p.D(p.xc+175,CAP,p.xc-175,0,d=p.G*k)
@g('‰')
def pml(p): p.box(1080,30,mw=580); q=lerp(270,175,p.m)+p.k*.3*(1-p.m*.6); k=lerp(.82,.5,p.m); ringat(p,p.L,p.L+q,CAP*.5,CAP,k); ringat(p,p.Rt-q,p.Rt,0,CAP*.5,k); x=p.Rt-q*2-lerp(46,16,p.m); ringat(p,x,x+q,0,CAP*.5,k); p.D(p.L+q+lerp(200,70,p.m),CAP,p.L+q-lerp(150,130,p.m),0,d=p.G*k)
@g('&')
def amp(p): p.box(560,RB,20,mw=490); m_=CAP*.52; r2=p.Rt-140; p.S((r2,CAP-p.H/2),(p.xl+24,CAP-p.H/2),(p.xl+24,m_),(p.L+150+p.k*.4,m_),a='/',R=150); p.S((p.Rt,m_),(p.xl,m_),(p.xl,p.H/2),(r2-p.V/2,p.H/2),(r2-p.V/2,m_+110),z='/',R=190)
@g('@')
def at(p):
    p.box(800,40,mw=550); k=lerp(.8,.64,p.m); V=p.V*k; H=p.H*k; l,r_=p.L+V/2,p.Rt-V/2; b_=-130+H/2; t_=CAP-H/2; a0=lerp(p.L+205,p.L+150,p.m); a1=p.Rt-lerp(200,130,p.m)
    p.S((r_-90,b_),(l,b_),(l,t_),(r_,t_),(r_,130),(a1,130,70),(a1,CAP*.66),z='/',a='/',V=V,H=H,R=230); p.S((a1,CAP*.66-H/2),(a0,CAP*.66-H/2),(a0,130),(a1-V/2-p.g*.8-H/2,130),z='/',V=V,H=H,R=110)
@g('$')
def dol(p): fg(p,440); s2(p); p.S((p.xc,CAP-20),(p.xc,CAP+96),z='/',V=p.V*.86); p.S((p.xc,-96),(p.xc,20),a='/',V=p.V*.86)
def s2(p): m_=CAP*.525; p.S((p.Rt-p.H/2-8,CAP-p.H/2),(p.xl,CAP-p.H/2),(p.xl,m_),(p.xr,m_),(p.xr,p.H/2),(p.L+p.H/2+2,p.H/2),a='/',z='/',R=180)
@g('¢')
def cent(p): fg(p,410); y0,y1=70,CAP-70; e_=p.Rt-p.H/2; p.S((e_,y1-p.H/2),(p.xl,y1-p.H/2),(p.xl,y0+p.H/2),(e_,y0+p.H/2),a='/',z='/'); x=p.xc+20; p.S((x,y1-20),(x,y1+90),z='/',V=p.V*.86); p.S((x,y0-90),(x,y0+20),a='/',V=p.V*.86)
@g('€')
def eur(p):
    fg(p,480); e_=p.Rt-p.H/2; x=p.xl+36; p.S((e_,CAP-p.H/2),(x,CAP-p.H/2),(x,p.H/2),(e_,p.H/2),a='/',z='/',R=240)
    for y_ in(CAP*.5+p.H*.42+24,CAP*.5-p.H*.42-24): p.S((p.L-20,y_),(p.Rt-130,y_),z='/',H=p.H*.8)
@g('£')
def gbp(p): fg(p,460); x=p.L+110; p.S((p.Rt-p.H/2-10,CAP-p.H/2),(x,CAP-p.H/2),(x,p.H/2),a='/',R=190); p.S((p.L,p.H/2),(p.Rt-p.H/2+6,p.H/2),z='/'); p.S((p.L+6,CAP*.42),(p.Rt-130,CAP*.42),z='/',H=p.H*.9)
@g('¥')
def yen(p):
    fg(p,500); c=p.xc; m_=CAP*.46; hw=p.G*1.12; p.D(p.L,CAP,c-hw*.6,m_,st=-1,sb=-1); p.D(p.Rt,CAP,c+hw*.6,m_,st=1,sb=1); p.S((c,0),(c,m_))
    for y_ in(CAP*.36,CAP*.19): p.S((p.L+50,y_),(p.Rt-50,y_),H=p.H*.8)
@g('₽')
def rub(p): fg(p,470); x=p.L+110; m_=CAP*.42; p.S((x,0),(x,CAP)); p.S((x,CAP-p.H/2),(p.xr,CAP-p.H/2),(p.xr,m_),(p.L,m_)); p.S((p.L,m_-p.H-60),(p.Rt-130,m_-p.H-60),z='/',H=p.H*.85)
@g('§')
def sect(p):
    p.box(400,40,mw=430); a_,b_=CAP*.30,CAP*.66; p.O(p.L,p.Rt,a_,b_,R=110); p.S((p.Rt-p.H/2-8,CAP-p.H/2),(p.xl+16,CAP-p.H/2),(p.xl+16,b_-p.H/2),(p.xc,b_-p.H/2),a='/',R=130); p.S((p.L+p.H/2+8,-60),(p.xr-16,-60),(p.xr-16,a_+p.H/2),(p.xc,a_+p.H/2),a='/',R=130)
@g('¶')
def pil(p): p.box(500,30,ST,mw=470); p.S((p.xr,-120),(p.xr,CAP)); x=p.xr-p.V-70; p.S((x,-120),(x,CAP)); p.poly((x,CAP),(x,CAP*.42),(p.L+90,CAP*.42),(p.L,CAP*.42+90),(p.L,CAP-90),(p.L+90,CAP))
@g('†')
def dag(p): sb_(p,340,30,mw=380); p.S((p.xc,-120),(p.xc,CAP),a='/',z='/'); p.S((p.L+p.H/2,CAP*.68),(p.Rt-p.H/2,CAP*.68),a='/',z='/')
@g('‡')
def ddag(p): dag(p); p.S((p.L+p.H/2,CAP*.18),(p.Rt-p.H/2,CAP*.18),a='/',z='/')
@g('°')
def deg(p): sb_(p,250+p.k*.4,34,mw=260+p.k*.4); ringat(p,p.L,p.Rt,CAP-(p.Rt-p.L),CAP,.8)
def small(src,k,y,w=1.0):
    """a small raised or lowered copy, drawn heavier so it keeps its colour"""
    def h(p):
        q=Pen(min(800,p.wt*1.0+ (190 if p.wt<=400 else 190*(800-p.wt)/400)),p.m); G[src](q); q.scale(k); base=len(p.c)
        ww_=q.w*k; p.w=lerp(ww_,600,p.m); q.shift(p.m*(600-ww_)/2,y); p.c+=q.c; p.L,p.Rt,p.xc=0,p.w,p.w/2
    return h
for i_,ch in enumerate('0123456789'): G['⁰¹²³⁴⁵⁶⁷⁸⁹'[i_]]=small(ch,.60,CAP*.42+6); G['₀₁₂₃₄₅₆₇₈₉'[i_]]=small(ch,.60,-110)
G['ª']=small('a',.62,CAP-XH*.62);G['º']=small('o',.62,CAP-XH*.62);G['ⁿ']=small('n',.62,CAP-XH*.62)
def frac(a_,b_):
    def h(p):
        W_=0; k=lerp(.60,.50,p.m); q=[Pen(min(800,p.wt+(190 if p.wt<=400 else 190*(800-p.wt)/400)),0) for _ in(0,1)]; G[a_](q[0]); G[b_](q[1]); q[0].scale(k); q[1].scale(k); w1,w2=q[0].w*k,q[1].w*k; o=lerp(w1+w2+70,600,p.m); p.w=o
        gap=(o-w1-w2); q[0].shift(gap*.0,CAP*(1-k)); q[1].shift(o-w2,0); p.D(o/2+150,CAP,o/2-150,0,d=p.G*.86); p.c+=q[0].c+q[1].c; p.L,p.Rt,p.xc=0,p.w,p.w/2
    return h
for ch,x_ in{'½':'12','⅓':'13','⅔':'23','¼':'14','¾':'34','⅛':'18','⅜':'38','⅝':'58','⅞':'78'}.items(): G[ch]=frac(*x_)
def circ(ch,k):
    def h(p): p.box(740,36,mw=560); p.O(p.L,p.Rt,-10,CAP+10,R=330,V=p.V*.62,H=p.H*.66); q=Pen(min(700,p.wt),0); G[ch](q); k2=k*lerp(1,.76,p.m); q.scale(k2); q.shift(p.xc-q.w*k2/2,CAP/2-CAP*k2/2); p.c+=q.c
    return h
G['©']=circ('C',.52);G['®']=circ('R',.52)
@g('™')
def tm(p):
    p.w=0; a_=Pen(min(800,p.wt+120 if p.wt<=400 else 520+(p.wt-400)*.7),0); b_=Pen(a_.wt,0); G['T'](a_); G['M'](b_); k=lerp(.46,.42,p.m); a_.scale(k); b_.scale(k); b_.shift(a_.w*k,0); p.w=lerp((a_.w+b_.w)*k+20,600,p.m); d=(p.w-(a_.w+b_.w)*k)/2; a_.shift(d,CAP*(1-k)); b_.shift(d,CAP*(1-k)); p.c+=a_.c+b_.c; p.L,p.Rt,p.xc=0,p.w,p.w/2
@g('№')
def num(p): p.box(900,SC,30,mw=560); V=lerp(p.V,p.V*.72,p.m); w1=lerp(540,290,p.m); l=p.L; r_=l+w1; p.S((l+V/2,0),(l+V/2,CAP),V=V); p.S((r_-V/2,0),(r_-V/2,CAP),V=V); p.D(l,CAP,r_,0,d=p.G*lerp(1,.76,p.m),st=-1,sb=1); x0=r_+lerp(60,30,p.m); p.O(x0,p.Rt,CAP*.42,CAP,R=150,V=V*.84,H=p.H*.8); p.S((x0,CAP*.24),(p.Rt,CAP*.24),H=p.H*.8)
def arrow(dx,dy):
    def h(p):
        p.box(640,60,mw=520); c=p.xc; r=(p.Rt-p.L)/2; y_=MY; a=.42
        if dx and not dy:
            p.S((c-r,y_),(c+r-p.G*.5,y_)); p.D(c+r-p.G*.2,y_-0,c+r-230,y_+215,st=1,sb=0); p.D(c+r-p.G*.2,y_,c+r-230,y_-215,st=1,sb=0)
            if dx<0: p.flip(p.w/2)
        elif dy and not dx:
            p.S((c,y_-r),(c,y_+r-p.G*.5)); hw=p.G; p.D(c-hw*.0,y_+r,c-215,y_+r-230,st=0,sb=0); p.D(c,y_+r,c+215,y_+r-230)
            if dy<0: n=len(p.c); p.turn(c,y_)
        else:
            p.D(c+r*.8,y_+r*.8,c-r*.8,y_-r*.8); p.S((c+r*.8+p.V*.2,y_-r*.45),(c+r*.8+p.V*.2,y_+r*.8+p.H*.4,0),(c-r*.45,y_+r*.8+p.H*.4)); 
            if dx<0: p.flip(p.w/2)
            if dy<0: p.turn(p.w/2,y_); p.flip(p.w/2)
    return h
for ch,(a_,b_) in{'→':(1,0),'←':(-1,0),'↑':(0,1),'↓':(0,-1),'↗':(1,1),'↖':(-1,1),'↘':(1,-1),'↙':(-1,-1)}.items(): G[ch]=arrow(a_,b_)
@g('■')
def bsq(p): p.box(500,50,grow=0); p.poly((p.L,CAP/2-230),(p.L,CAP/2+230),(p.Rt,CAP/2+230),(p.Rt,CAP/2-230))
@g('●')
def bci(p): p.box(500,50,grow=0); r=(p.Rt-p.L)/2; p.O2(p.L,p.Rt,CAP/2-r,CAP/2+r)
@g('▶')
def tri(p): p.box(460,50,grow=0); p.poly((p.L,CAP/2-250),(p.L,CAP/2+250),(p.Rt,CAP/2))
@g('✓')
def tick_(p): p.box(560,40,mw=500); p.D(p.Rt,CAP-60,p.L+210,60,st=1,sb=0); p.D(p.L,CAP*.42,p.L+210,60,st=-1,sb=0)
for ch_,(k_,s0) in{'`':('grave',1),'´':('acute',1),'¨':('dier',1),'¸':('cedil',0)}.items():
    def mm(k,up):
        def h(p): p.box(250,24,mw=300); mark(p,k,p.xc,CAP-120 if up else 0)
        return h
    G[ch_]=mm(k_,s0)
def prime(n):
    def h(p):
        d=p.V+50; sb_(p,90+p.V+(n-1)*d,24)
        for k in range(n): p.D(p.L+k*d+90+p.V*.9,CAP,p.L+k*d,CAP-230,d=p.G*.9,st=1,sb=-1)
    return h
G['′']=prime(1);G['″']=prime(2)
@g('↔')
def lra(p):
    p.box(760,50,mw=540); c=p.xc; r=(p.Rt-p.L)/2; q=min(1,lerp(1,.8,p.m)); p.S((c-r+p.G*.5,MY),(c+r-p.G*.5,MY))
    for s in(1,-1): p.D(c+s*(r-p.G*.2),MY,c+s*(r-215*q),MY+205*q,st=s,sb=0); p.D(c+s*(r-p.G*.2),MY,c+s*(r-215*q),MY-205*q,st=s,sb=0)
@g('√')
def root(p): p.box(560,20,mw=520); p.D(p.L+230,0,p.L+60,CAP*.42,st=0,sb=0); p.D(p.L+230,0,p.L+400,ASC,st=0,sb=0); p.S((p.L+400-p.V*.4,ASC-p.H/2),(p.Rt,ASC-p.H/2)); p.S((p.L,CAP*.42-p.H/2),(p.L+60+p.V*.4,CAP*.42-p.H/2))
@g('□')
def wsq(p): p.box(500,50,grow=0); p.O(p.L,p.Rt,CAP/2-230,CAP/2+230,R=0.01,V=p.V*.8,H=p.H*.86)
def trg(dx,dy,k):
    def h(p):
        w=500*k; p.box(w,50*k+10,mw=min(w,500),grow=0); r=(p.Rt-p.L)/2; c,y=p.xc,CAP/2; P_=[(c-dx*r-dy*r,y-dy*r+dx*r),(c+dx*r,y+dy*r),(c-dx*r+dy*r,y-dy*r-dx*r)]; p.poly(*P_)
    return h
for ch_,(x_,y_,k_) in{'▲':(0,1,1),'▼':(0,-1,1),'◀':(-1,0,1),'▴':(0,1,.66),'▾':(0,-1,.66),'►':(1,0,.9),'◄':(-1,0,.9)}.items(): G[ch_]=trg(x_,y_,k_)
@g('◆')
def dia(p): p.box(540,40,mw=520,grow=0); r=(p.Rt-p.L)/2; p.poly((p.L,CAP/2),(p.xc,CAP/2+r),(p.Rt,CAP/2),(p.xc,CAP/2-r))
@g('✕')
def crs(p): p.box(470,44,mw=470); r=(p.Rt-p.L)/2; p.D(p.L,CAP/2+r,p.Rt,CAP/2-r,st=-1,sb=1); p.D(p.Rt,CAP/2+r,p.L,CAP/2-r,st=1,sb=-1)
# ---- more latin
@g('ß')
def ss(p): p.box(480,ST,RB-6,mw=462); r2=p.xr-34; m_=ASC*.565; p.S((p.xl,0),(p.xl,ASC-p.H/2),(r2,ASC-p.H/2),(r2,m_),(p.xc-20,m_),z='/',R=190); p.S((r2-80,m_),(p.xr,m_),(p.xr,p.H/2),(p.xc-40,p.H/2),z='/',R=180)
@g('ẞ')
def Ss(p): p.box(560,SC,RB,mw=466); r2=p.xr-30; m_=CAP*.55; p.S((p.xl,0),(p.xl,CAP-p.H/2),(r2,CAP-p.H/2),(r2,m_),(p.xc-10,m_),z='/',R=190); p.S((r2-80,m_),(p.xr,m_),(p.xr,p.H/2),(p.xc-40,p.H/2),z='/',R=180)
@g('æ')
def ae(p):
    p.box(764,RB,RB-4,mw=540); V=p.V*lerp(1,lerp(.8,.6,max(0,p.k)/80),p.m); c=lerp(p.L+400+p.k*.4,p.xc,p.m); t=XH*.585; r_=p.Rt-V/2; l=p.L+V/2; m_=XH*.485
    p.S((p.L+52,yt(p)),(c,yt(p)),(c,p.H/2),(p.Rt-p.H/2-14,p.H/2),a='/',z='/',V=V,R=170); p.S((c,t-p.H/2),(l,t-p.H/2),(l,p.H/2),(c-V/2-p.g*.7-p.H/2,p.H/2),z='/',V=V,R=150); p.S((c,m_),(r_,m_,0),(r_,yt(p)),(c,yt(p)),V=V,R=170)
@g('œ')
def oe(p):
    p.box(804,RB,RB-4,mw=540); V=p.V*lerp(1,lerp(.8,.6,max(0,p.k)/80),p.m); c=lerp(p.L+440+p.k*.4,p.xc,p.m); r_=p.Rt-V/2; m_=XH*.485; p.O(p.L,c+V/2,0,XH,V=V,R=200); p.S((c,m_),(r_,m_,0),(r_,yt(p)),(c,yt(p)),V=V,R=170); p.S((c,m_),(c,p.H/2),(p.Rt-p.H/2-14,p.H/2),z='/',V=V,R=170)
@g('Æ')
def AE(p): p.box(800,DG,30,mw=550); c=lerp(p.L+420,p.xc-10,p.m); e_=p.Rt-p.H/2; p.S((c,0),(c,CAP)); p.D(c-p.V*.2,CAP,p.L,0,st=0,sb=-1); p.S((p.L+(c-p.L)*.42,CAP*.24),(c,CAP*.24)); p.S((c,CAP-p.H/2),(e_,CAP-p.H/2),z='/'); p.S((c+p.V/2+p.g+p.H/2,CAP*.515),(e_-30,CAP*.515),a='/',z='/'); p.S((c,p.H/2),(e_,p.H/2),z='/')
@g('Œ')
def OE(p): p.box(860,RB,30,mw=550); c=lerp(p.L+460,p.xc,p.m); e_=p.Rt-p.H/2; p.S((c,0),(c,CAP)); p.S((c,CAP-p.H/2),(p.xl,CAP-p.H/2),(p.xl,p.H/2),(c,p.H/2),R=270); p.S((c,CAP-p.H/2),(e_,CAP-p.H/2),z='/'); p.S((c+p.V/2+p.g+p.H/2,CAP*.515),(e_-30,CAP*.515),a='/',z='/'); p.S((c,p.H/2),(e_,p.H/2),z='/')
def slash_(f,h,k=1):
    def q(p): f(p); d=30; p.D(p.Rt+4*k,h+d,p.L-4*k,-d,d=p.G*.8,st=1,sb=-1)
    return q
G['ø']=slash_(o,XH);G['Ø']=slash_(O,CAP)
@g('đ')
def dcr(p): d(p); p.S((p.xc+20,XH+(ASC-XH)*.46),(p.Rt+42,XH+(ASC-XH)*.46),H=p.H*.8)
@g('Đ','Ð')
def Dcr(p): D(p); p.S((p.L-52,CAP*.515),(p.xc,CAP*.515),z='/',H=p.H*.9)
@g('ħ')
def hbar(p): h(p); p.S((p.L-42,XH+(ASC-XH)*.46),(p.xc-10,XH+(ASC-XH)*.46),H=p.H*.8)
@g('Ħ')
def Hbar(p): Hh(p); p.S((p.L-40,CAP*.76),(p.Rt+40,CAP*.76),H=p.H*.8)
@g('ł')
def lsl(p): l(p); x=(p.c[0][0][0]+p.c[0][-1][0])/2; p.D(x+118,XH*.86,x-118,XH*.56,d=p.H*.86)
@g('Ł')
def Lsl(p): L(p); p.D(p.xl+190,CAP*.60,p.xl-90,CAP*.33,d=p.H*.9)
@g('ŧ')
def tbar(p): t(p); p.S((p.L+10,XH*.52),(p.Rt-70,XH*.52),H=p.H*.8)
@g('Ŧ')
def Tbar(p): T(p); p.S((p.xc-130,CAP*.42),(p.xc+130,CAP*.42),H=p.H*.8)
@g('þ')
def thorn(p): p.box(470,ST,RB); p.S((p.xl,DESC+p.V/2),(p.xl,ASC-p.V/2),a='/',z='/'); bowl_r(p,0,XH)
@g('Þ')
def Thorn(p): p.box(494,SC,RB-4,mw=456); stem(p,p.xl); x=jr(p,p.xl); p.S((x,CAP*.80),(p.xr,CAP*.80),(p.xr,CAP*.24),(p.xl,CAP*.24),a='/')
@g('ð')
def eth(p): p.box(474,RB); p.O(p.L,p.Rt,0,XH*.92,R=210); p.S((p.xr,XH*.5),(p.xr,XH*.86),(p.L+90,ASC-p.H/2),R=0); p.D(p.xc+140,ASC-20,p.xc-60,XH+40,d=p.H*.8)
@g('ŋ')
def eng(p): p.box(446,ST,ST-4); p.S((p.xl,0),(p.xl,XH-p.V/2),z='/'); p.S((jr(p,p.xl),yt(p)),(p.xr,yt(p)),(p.xr,DESC+p.H/2),(p.xc-10,DESC+p.H/2),a='/',z='/')
@g('Ŋ')
def Eng(p): p.box(566,SC,mw=462); p.S((p.xl,0),(p.xl,CAP-p.V/2),z='/'); p.S((jr(p,p.xl),CAP-p.H/2),(p.xr,CAP-p.H/2),(p.xr,-120),(p.xc,-120),a='/',z='/')
@g('ȷ')
def dj(p): j(p); del p.c[1]
# ---- cyrillic
def cy(lo,up,wl,wu):
    """one drawing for the small letter and the capital"""
    def d_(f):
        def mk(h,w,cap):
            def q(p): f(p,h,w,SC if cap else ST)
            return q
        G[lo]=mk(XH,wl,0); G[up]=mk(CAP,wu,1); return f
    return d_
def st_(p,x,h,V=None): p.S((x,0),(x,h),V=V)
@cy('г','Г',330,430)
def ge_(p,h,w,sb): p.box(w,sb,16,mw=400); p.S((p.xl,0),(p.xl,h-p.H/2),(p.Rt-p.H/2,h-p.H/2),z='/',R=0)
@cy('ґ','Ґ',330,430)
def gu_(p,h,w,sb): p.box(w,sb,16,mw=400); p.S((p.xl,0),(p.xl,h-p.H/2,0),(p.Rt-p.V/2,h-p.H/2,0),(p.Rt-p.V/2,h+105),z='/')
@cy('п','П',446,566)
def pe_(p,h,w,sb): p.box(w,sb); p.S((p.xl,0),(p.xl,h-p.H/2),(p.xr,h-p.H/2),(p.xr,0),R=0)
@g('н')
def en_(p): p.box(446,ST); st_(p,p.xl,XH); st_(p,p.xr,XH); p.S((jr(p,p.xl),XH*.505),(p.xr,XH*.505),a='/')
@cy('и','И',450,580)
def i_c(p,h,w,sb): p.box(w,sb,mw=460); st_(p,p.xl,h); st_(p,p.xr,h); p.D(p.Rt,h,p.L,0,st=1,sb=-1)
@g('в')
def ve(p): p.box(434,ST,RB-4); m_=XH*.525; r2=p.xr-20; p.S((p.xl,0),(p.xl,XH)); p.S((jr(p,p.xl),yt(p)),(r2,yt(p)),(r2,m_),(p.xl,m_),a='/',R=130); p.S((r2-50,m_),(p.xr,m_),(p.xr,p.H/2),(p.xl,p.H/2),R=140)
@g('т')
def te(p): p.box(410,16,mw=440); p.S((p.L+p.H*.3,yt(p)),(p.Rt-p.H*.3,yt(p)),a='/',z='/'); p.S((p.xc,0),(p.xc,XH-p.H-p.g-p.V/2),z='/')
@g('к')
def ka(p): p.box(420,ST,DG); kk(p,XH,XH)
@g('м')
def em(p):
    p.box(580,ST,mw=512); V=p.V*lerp(1,lerp(.86,.70,max(0,p.k)/80),p.m); p.S((p.L+V/2,0),(p.L+V/2,XH),V=V); p.S((p.Rt-V/2,0),(p.Rt-V/2,XH),V=V); d_=p.G*lerp(1,.84,p.m); hw=d_*1.2; p.D(p.L,XH,p.xc-hw*.58,XH*.20,d=d_,st=-1,sb=-1); p.D(p.Rt,XH,p.xc+hw*.58,XH*.20,d=d_,st=1,sb=1)
@cy('л','Л',446,570)
def el_(p,h,w,sb): p.box(w,16,sb,mw=470); x=p.L+110+p.k*.2; p.S((p.L+p.H/2-4,p.H/2),(x,p.H/2),(x,h-p.H/2),(p.xr,h-p.H/2,0),(p.xr,0),a='/',R=120)
@cy('д','Д',500,620)
def de_(p,h,w,sb): p.box(w,20,mw=520); x=p.L+110; r_=p.Rt-p.V/2-54; t_=p.H/2; p.S((x,t_),(x+14,h-p.H/2,130),(r_,h-p.H/2,0),(r_,t_)); p.S((p.L+p.V/2,-118),(p.L+p.V/2,t_,0),(p.Rt-p.V/2,t_,0),(p.Rt-p.V/2,-118),a='/',z='\\')
@cy('ж','Ж',660,830)
def zh_(p,h,w,sb):
    p.box(w,DG,mw=560); V=p.V*lerp(1,lerp(.85,.66,max(0,p.k)/80),p.m); d_=p.G*lerp(1,lerp(.85,.66,max(0,p.k)/80),p.m); c=p.xc; st_(p,c,h,V); gx=V/2+p.g; 
    for s in(1,-1):
        X=p.Rt if s>0 else p.L; j0=c+s*gx; y0=h*.27; hw=p.D(X-s*6,h,j0,y0,d=d_,st=s,sb=-s); u_=.36; x=lerp(j0+s*hw/2,X-s*6-s*hw/2,u_); p.D(x,lerp(y0,h,u_),X+s*2,0,d=d_,st=0,sb=s)
@cy('з','З',400,470)
def ze_(p,h,w,sb): p.box(w,28,RB-6,mw=430); m_=h*.525; r2=p.xr-18; p.S((p.L+p.H/2+6,h-p.H/2),(r2,h-p.H/2),(r2,m_),(p.L+130,m_),a='/',z='/',R=170 if h>600 else 130); p.S((r2-60,m_),(p.xr,m_),(p.xr,p.H/2),(p.L+p.H/2,p.H/2),z='/',R=180 if h>600 else 140)
@g('б')
def be(p): p.box(474,RB); p.O(p.L,p.Rt,0,XH*.98,R=212); p.S((p.xl,XH*.45),(p.xl,ASC-p.H/2),(p.Rt-p.H/2-6,ASC-p.H/2),z='/',R=230)
@g('Б')
def Be(p): p.box(500,SC,RB,mw=458); m_=CAP*.55; p.S((p.Rt-p.H/2-20,CAP-p.H/2),(p.xl,CAP-p.H/2,0),(p.xl,p.H/2,0),(p.xr,p.H/2),(p.xr,m_),(jr(p,p.xl),m_),a='/',z='/',R=190)
def soft(p,x,h,r_,z='/'): m_=h*.56; p.S((x,h),(x,p.H/2,0),(r_,p.H/2),(r_,m_),(x+p.V/2+p.g+p.H/2,m_),z=z,R=170 if h>600 else 135)
@cy('ь','Ь',420,490)
def so_(p,h,w,sb): p.box(w,sb,RB-4,mw=440); soft(p,p.xl,h,p.xr)
@cy('ъ','Ъ',480,590)
def ha_(p,h,w,sb): p.box(w,14,RB-4,mw=500); x=p.L+120; soft(p,x,h,p.xr); p.S((p.L+p.H/2,h-p.H/2),(x,h-p.H/2),a='/')
@cy('ы','Ы',560,680)
def yi_(p,h,w,sb): p.box(w,sb,mw=520); soft(p,p.xl,h,p.xr-p.V-lerp(74,46,p.m)); st_(p,p.xr,h)
@cy('э','Э',428,560)
def ev_(p,h,w,sb): p.box(w,26,RB,mw=450); s_x=p.L+p.H/2; R_=270 if h>600 else None; p.S((s_x,h-p.H/2),(p.xr,h-p.H/2),(p.xr,p.H/2),(s_x,p.H/2),a='/',z='/',R=R_); p.S((p.L+110,h*.505),(jl(p,p.xr),h*.505),a='/',z='/')
@cy('є','Є',428,560)
def ye_(p,h,w,sb): p.box(w,RB,26,mw=450); s_x=p.Rt-p.H/2; R_=270 if h>600 else None; p.S((s_x,h-p.H/2),(p.xl,h-p.H/2),(p.xl,p.H/2),(s_x,p.H/2),a='/',z='/',R=R_); p.S((jr(p,p.xl),h*.505),(p.Rt-120,h*.505),a='/',z='/')
@cy('ю','Ю',660,840)
def yu_(p,h,w,sb): p.box(w,sb,RB,mw=540); V=p.V*lerp(1,.8,p.m); x=p.L+V/2; st_(p,x,h,V); l_=p.L+V+lerp(110,60,p.m); p.O(l_,p.Rt,0,h,V=V,R=230 if h>600 else 200); p.S((x+V/2+p.g*.6+p.H/2,h*.505),(l_+V/2,h*.505),a='/')
@cy('я','Я',430,510)
def ya_(p,h,w,sb): p.box(w,24,sb,mw=460); m_=h*.44; l_=p.xl+14; st_(p,p.xr,h); p.S((p.xr,h-p.H/2),(l_,h-p.H/2),(l_,m_),(jl(p,p.xr),m_),z='/',R=212 if h>600 else 140); p.D(p.Rt-(p.Rt-p.L)*.42,m_-p.H*.4,p.L-4,0,st=1,sb=-1)
@cy('ч','Ч',420,520)
def ch_(p,h,w,sb): p.box(w,sb-6,sb,mw=440); m_=h*.40; st_(p,p.xr,h); p.S((p.xl,h),(p.xl,m_),(jl(p,p.xr),m_),z='/',R=180)
@cy('ц','Ц',470,590)
def ts_(p,h,w,sb): p.box(w,sb,22,mw=490); r_=p.xr-70; p.S((p.xl,h),(p.xl,p.H/2,0),(p.xr,p.H/2,0),(p.xr,-118),z='\\'); st_(p,r_,h)
@cy('џ','Џ',446,566)
def dz_(p,h,w,sb): p.box(w,sb); p.S((p.xl,h),(p.xl,p.H/2),(p.xr,p.H/2),(p.xr,h),R=0); p.S((p.xc,-118),(p.xc,p.H/2),a='/')
def sh3(p,h,r_): 
    V=p.V*lerp(1,lerp(.8,.62,max(0,p.k)/80),p.m); p.S((p.L+V/2,h),(p.L+V/2,p.H/2),(r_-V/2,p.H/2),(r_-V/2,h),R=0,V=V); p.S(((p.L+r_)/2,0),((p.L+r_)/2,h),V=V); return V
@cy('ш','Ш',680,840)
def sh_(p,h,w,sb): p.box(w,sb,mw=516); sh3(p,h,p.Rt)
@cy('щ','Щ',750,910)
def sq_(p,h,w,sb): p.box(w,sb,20,mw=556); V=sh3(p,h,p.Rt-lerp(74,48,p.m)); p.S((p.xc,p.H/2),(p.Rt-V/2,p.H/2,0),(p.Rt-V/2,-118),z='\\',V=V)
@cy('ф','Ф',650,760)
def ef_(p,h,w,sb): p.box(w,RB,mw=540); V=p.V*lerp(1,lerp(.86,.68,max(0,p.k)/80),p.m); c=h>600; t_=h-60 if c else h; b_=60 if c else 0; p.O(p.L,p.Rt,b_,t_,V=V,R=230 if c else 205); p.S((p.xc,-10 if c else DESC+V/2),(p.xc,CAP+10 if c else ASC-V/2),V=V,a='/' if not c else 'f',z='/' if not c else 'f')
@g('У')
def Uc(p): p.box(546,DG,mw=500); hw=p.D(p.Rt,CAP,p.L+120,0,st=1,sb=0); y1=CAP*.36; x=lerp(p.L+120,p.Rt-hw/2,y1/CAP); p.D(p.L,CAP,x-hw*.1,y1,st=-1,sb=0); p.S((p.L+p.H/2+10,p.H/2),(p.L+120,p.H/2),a='/')
G['у']=G['y']
@g('љ')
def lj(p): p.box(690,14,RB-4,mw=560); x=p.L+100; c=p.L+(p.Rt-p.L)*.52; p.S((p.L+p.H/2,p.H/2),(x,p.H/2),(x,yt(p)),(c,yt(p),0),(c,0),a='/',R=110); soft(p,c,XH,p.xr)
@g('Љ')
def Lj(p): p.box(860,14,RB-4,mw=570); x=p.L+120; c=p.L+(p.Rt-p.L)*.52; p.S((p.L+p.H/2,p.H/2),(x,p.H/2),(x,CAP-p.H/2),(c,CAP-p.H/2,0),(c,0),a='/',R=120); soft(p,c,CAP,p.xr)
@g('њ')
def nj(p): p.box(680,ST,RB-4,mw=550); c=p.L+(p.Rt-p.L)*.50; st_(p,p.xl,XH); soft(p,c,XH,p.xr); p.S((p.xl,XH*.505),(c,XH*.505))
@g('Њ')
def Nj(p): p.box(840,SC,RB-4,mw=560); c=p.L+(p.Rt-p.L)*.50; st_(p,p.xl,CAP); soft(p,c,CAP,p.xr); p.S((p.xl,CAP*.505),(c,CAP*.505))
@g('ћ')
def tsh(p): hbar(p)
@g('ђ')
def dje(p): p.box(446,ST,ST-4); p.S((p.xl,0),(p.xl,ASC-p.V/2),z='/'); p.S((jr(p,p.xl),yt(p)),(p.xr,yt(p)),(p.xr,DESC+p.H/2),(p.xc-10,DESC+p.H/2),a='/',z='/'); p.S((p.L-42,XH+(ASC-XH)*.46),(p.xc-10,XH+(ASC-XH)*.46),H=p.H*.8)
@g('Ћ')
def Tsh(p): p.box(610,16,SC-6,mw=520); x=p.L+150; p.S((p.L,CAP-p.H/2),(p.Rt-90,CAP-p.H/2)); st_(p,x,CAP); m_=CAP*.52; p.S((x+p.V/2+p.g+p.H/2,m_),(p.xr,m_),(p.xr,0),a='/')
@g('Ђ')
def Dje(p): p.box(610,16,SC-6,mw=520); x=p.L+150; p.S((p.L,CAP-p.H/2),(p.Rt-90,CAP-p.H/2)); st_(p,x,CAP); m_=CAP*.52; p.S((x+p.V/2+p.g+p.H/2,m_),(p.xr,m_),(p.xr,p.H/2),(p.xc+30,p.H/2),a='/',z='/')
# ---- greek
for a_,b_ in zip('ΑΒΕΖΗΙΚΜΝΟΡΤΥΧο','ABEZHIKMNOPTYXo'): G[a_]=G[b_]
G['Γ']=G['Г'];G['Π']=G['П'];G['Φ']=G['Ф'];G['µ']=None
@g('Δ')
def Del(p): p.box(600,DG,mw=530); c=p.xc; hw=p.G*1.08; p.D(c-hw*.6,CAP,p.L,0,st=-1,sb=-1); p.D(c+hw*.6,CAP,p.Rt,0,st=1,sb=1); p.S((p.L+20,p.H/2),(p.Rt-20,p.H/2))
@g('Λ')
def Lam(p): p.box(590,DG,mw=520); c=p.xc; hw=p.G*1.08; p.D(c-hw*.6,CAP,p.L,0,st=-1,sb=-1); p.D(c+hw*.6,CAP,p.Rt,0,st=1,sb=1)
@g('Θ')
def The(p): O(p); p.S((p.L+p.V+p.g+p.H/2+20,CAP*.5),(p.Rt-p.V-p.g-p.H/2-20,CAP*.5),a='/',z='/')
@g('Ξ')
def Xi(p): p.box(500,40,mw=470); [p.S((p.L+p.H/2+d_,y_),(p.Rt-p.H/2-d_,y_),a='/',z='/') for y_,d_ in((CAP-p.H/2,0),(CAP/2,40),(p.H/2,0))]
@g('Σ')
def Sig(p): p.box(500,40,24,mw=470); p.S((p.L,CAP-p.H/2),(p.Rt-p.H/2,CAP-p.H/2),z='/'); p.S((p.L,p.H/2),(p.Rt-p.H/2,p.H/2),z='/'); p.D(p.L,CAP,p.L+270,CAP/2-p.H*.2,st=-1,sb=1); p.D(p.L+270,CAP/2+p.H*.2,p.L,0,st=1,sb=-1)
@g('Ψ')
def Psi(p): p.box(700,SC-6,mw=540); V=p.V*lerp(1,.8,p.m); m_=CAP*.30; p.S((p.L+V/2,CAP),(p.L+V/2,m_),(p.Rt-V/2,m_),(p.Rt-V/2,CAP),V=V,R=220); p.S((p.xc,0),(p.xc,CAP),V=V)
@g('Ω','Ω')
def Ome(p): p.box(620,34,mw=520); i_=150; p.S((p.L,p.H/2),(p.L+i_,p.H/2,0),(p.L+i_,CAP*.28,0),(p.xl,CAP*.36),(p.xl,CAP-p.H/2),(p.xr,CAP-p.H/2),(p.xr,CAP*.36),(p.Rt-i_,CAP*.28,0),(p.Rt-i_,p.H/2,0),(p.Rt,p.H/2),R=0)
@g('α')
def alp(p): p.box(490,RB,30); x=p.xr-20; p.S((x,XH),(x,p.H/2),(p.Rt+4,p.H/2),R=90); p.S((x,yt(p)),(p.xl,yt(p)),(p.xl,p.H/2),(jl(p,x),p.H/2),z='/')
@g('β')
def bet(p): p.box(460,ST,RB-6,mw=450); m_=ASC*.545; r2=p.xr-26; p.S((p.xl,DESC+p.V/2),(p.xl,ASC-p.H/2),(r2,ASC-p.H/2),(r2,m_),(p.xc-40,m_),a='/',z='/',R=180); p.S((r2-70,m_),(p.xr,m_),(p.xr,p.H/2),(p.xl,p.H/2),R=180)
@g('γ')
def gam(p): p.box(440,DG,mw=450); c=p.xc; hw=p.G*1.1; m_=30; p.D(p.L,XH,c-hw*.6,m_,st=-1,sb=-1); p.D(p.Rt,XH,c+hw*.6,m_,st=1,sb=1); p.S((c,DESC+p.V/2),(c,m_+30),a='/')
@g('δ')
def dlt(p): p.box(474,RB); p.O(p.L,p.Rt,0,XH*.96,R=212); p.S((p.xr,XH*.5),(p.xr-6,XH*.8),(p.L+100,ASC*.86,60),(p.L+110,ASC-p.H/2,40),(p.Rt-60,ASC-p.H/2),z='/',R=0)
@g('ε')
def eps(p): p.box(398,30,26,mw=430); m_=XH*.51; l2=p.xl+16; p.S((p.Rt-p.H/2,yt(p)),(l2,yt(p)),(l2,m_),(p.Rt-120,m_),a='/',z='/',R=130); p.S((l2+60,m_),(p.xl,m_),(p.xl,p.H/2),(p.Rt-p.H/2,p.H/2),z='/',R=140)
@g('ζ')
def zet(p): p.box(400,34,22,mw=430); p.S((p.L+30,ASC-p.H/2),(p.Rt-8,ASC-p.H/2),a='/'); p.D(p.Rt-10,ASC,p.L,XH*.42,st=1,sb=-1); p.S((p.xl,XH*.44),(p.xl,p.H/2),(p.xr,p.H/2),(p.xr,DESC+p.H*.9),z='/',R=130)
@g('η')
def eta(p): p.box(446,ST,ST-4); p.S((p.xl,0),(p.xl,XH-p.V/2),z='/'); p.S((jr(p,p.xl),yt(p)),(p.xr,yt(p)),(p.xr,DESC+p.V/2),a='/',z='/')
@g('θ')
def tht(p): p.box(460,RB,mw=446); p.O(p.L,p.Rt,0,ASC,R=212); p.S((p.xl,ASC/2),(p.xr,ASC/2))
@g('ι')
def iot(p): p.box(150,ST,18,mw=300); x=lerp(p.xl,p.xc-20,p.m); p.S((x,XH-p.V/2),(x,p.H/2),(p.Rt-p.H/2+4,p.H/2),a='/',z='/',R=110)
G['κ']=G['к']
@g('λ')
def lam(p): p.box(456,DG,mw=460); hw=p.D(p.L+40,ASC,p.Rt,0,st=-1,sb=1); y_=XH*.70; x=lerp(p.Rt-hw/2,p.L+40+hw/2,y_/ASC); p.D(x,y_,p.L,0,st=0,sb=-1)
@g('μ','µ')
def mu(p): p.box(446,ST,ST); p.S((p.xl,DESC+p.V/2),(p.xl,XH),a='/'); p.S((p.xl,p.H/2),(jl(p,p.xr),p.H/2),z='/'); p.S((p.xr,p.V/2),(p.xr,XH),a='/')
G['ν']=G['v']
@g('ξ')
def xi(p): p.box(400,34,22,mw=430); m_=ASC*.60; l2=p.xl+20; p.S((p.Rt-p.H/2-10,ASC-p.H/2),(l2,ASC-p.H/2),(l2,m_),(p.Rt-90,m_),a='/',z='/',R=130); p.S((l2+60,m_),(p.xl,m_),(p.xl,p.H/2),(p.xr,p.H/2),(p.xr,DESC+p.H*.9),z='/',R=150)
@g('π')
def pi(p): p.box(520,20,mw=500); p.S((p.L+p.H/2,yt(p)),(p.Rt-p.H/2,yt(p)),a='/',z='/'); st_(p,p.L+110,XH-10); st_(p,p.Rt-110,XH-10)
@g('ρ')
def rho(p): p.box(470,ST-6,RB); p.S((p.xl,DESC+p.V/2),(p.xl,yt(p)),(p.xr,yt(p)),(p.xr,p.H/2),(jr(p,p.xl),p.H/2),a='/',z='/')
@g('σ')
def sig(p): p.box(490,RB,14); r_=p.Rt-60; p.O(p.L,r_,0,XH,R=215); p.S((p.xc-40,yt(p)),(p.Rt-p.H/2,yt(p)),z='/')
@g('ς')
def sg2(p): p.box(420,RB,24,mw=440); p.S((p.Rt-p.H/2,yt(p)),(p.xl,yt(p)),(p.xl,p.H/2),(p.xr-20,p.H/2),(p.xr-20,DESC+p.H*.9),a='/',z='/',R=180)
@g('τ')
def tau(p): p.box(400,18,mw=440); p.S((p.L+p.H/2,yt(p)),(p.Rt-p.H/2,yt(p)),a='/',z='/'); st_(p,p.xc,XH-10)
@g('υ')
def ups(p): p.box(446,ST-6,RB); p.S((p.xl,XH-p.V/2),(p.xl,p.H/2),(p.xr,p.H/2),(p.xr,XH),a='/')
G['φ']=G['ф'];G['χ']=G['x']
@g('ψ')
def psi(p): p.box(620,ST-6,mw=530); V=p.V*lerp(1,.8,p.m); p.S((p.L+V/2,XH-V/2),(p.L+V/2,p.H/2),(p.Rt-V/2,p.H/2),(p.Rt-V/2,XH),a='/',V=V); p.S((p.xc,DESC+V/2),(p.xc,ASC-V/2),a='/',z='/',V=V)
@g('ω')
def omg(p):
    p.box(660,RB,mw=530); V=p.V*lerp(1,.8,p.m); c=p.xc; p.S((p.L+V/2,XH-V/2),(p.L+V/2,p.H/2),(c,p.H/2),(c,XH*.72),a='/',z='/',V=V,R=180); p.S((c,p.H/2),(p.Rt-V/2,p.H/2),(p.Rt-V/2,XH),V=V,R=180)
# ---- accents: drawn round (x, y), y being the foot of the mark
def mark(p,k,x,y,cap=False):
    H,V,G_=p.H*.86,p.V*.9,p.G*.84; q=0 if cap else 0; h=118
    if k=='grave': p.D(x-78,y+h,x+22,y,d=G_)
    elif k=='acute': p.D(x+78,y+h,x-22,y,d=G_)
    elif k=='circ': p.D(x-G_*.32,y+h,x-104,y,d=G_*.92,st=0); p.D(x+G_*.32,y+h,x+104,y,d=G_*.92)
    elif k=='caron': p.D(x-104,y+h,x-G_*.32,y,d=G_*.92); p.D(x+104,y+h,x+G_*.32,y,d=G_*.92)
    elif k=='tilde': a=24; b=y+58; l,r_=x-122,x+122; p.poly((l,b-a-H*.45),(l,b-a*.1+H*.35),(l+66,b+a+H*.5),(l+112,b+a+H*.5),(r_-84,b-a+H*.6),(r_,b+a+H*.45),(r_,b+a*.1-H*.35),(r_-66,b-a-H*.5),(r_-112,b-a-H*.5),(l+84,b+a-H*.6))
    elif k=='dier': dx=V*.5+56; p.dot(x-dx,y+58,1.02); p.dot(x+dx,y+58,1.02)
    elif k=='dot': p.dot(x,y+58,1.1)
    elif k=='ring': r_=82+p.k*.2; p.O(x-r_,x+r_,y-10,y-10+2*r_,R=r_,V=V*.52+8,H=H*.56+8)
    elif k=='macron': p.S((x-130,y+58),(x+130,y+58),H=H)
    elif k=='breve': p.S((x-108,y+h+10),(x-108,y+H/2),(x+108,y+H/2),(x+108,y+h+10),R=100,V=V*.8,H=H*.94)
    elif k=='hung': p.D(x+10,y+h,x-90,y,d=G_*.9); p.D(x+140,y+h,x+40,y,d=G_*.9)
    elif k=='tonos': p.D(x+42,y+h+20,x-14,y,d=G_)
    elif k=='dial': dx=V*.5+92; p.dot(x-dx,y+58,.95); p.dot(x+dx,y+58,.95); p.D(x+34,y+h+30,x-10,y+14,d=G_*.86)
    elif k=='cedil': p.S((x+6,14),(x+6,-60),(x+70,-60,0),(x+70,-165,50),(x-60,-165),z='/',R=0,V=V*.7,H=H*.72)
    elif k=='ogon': p.S((x+30,10),(x-26,-96),(x-26,-160,50),(x+84,-160),z='/',R=0,V=V*.76,H=H*.8)
    elif k=='comma': s=.8; tick(p,x,-80,.86)
    elif k=='tcomma': tick(p,x,-90,.86); p.turn(x,-100,len(p.c)-1)
    elif k=='dotb': p.dot(x,-110,1.1)
    elif k=='horn': tick(p,x,ASC-20,.86)
UN={0x323:'dotb',0x300:'grave',0x301:'acute',0x302:'circ',0x303:'tilde',0x304:'macron',0x306:'breve',0x307:'dot',0x308:'dier',0x30a:'ring',0x30b:'hung',0x30c:'caron',0x327:'cedil',0x326:'comma',0x328:'ogon'}
import unicodedata
def comp(base,marks,ch):
    cap=base.isupper(); 
    def h(p):
        b_={'i':'ı','j':'ȷ'}.get(base,base) if any(UN[m_] not in('ogon','cedil','comma','dotb') for m_ in marks) else base
        if b_=='ı' and False: pass
        G[b_](p); x=getattr(p,'xc',p.w/2)
        if base in 'ij': pts=p.c[0]; x=(min(a[0] for a in pts if a[1]>XH*.7)+max(a[0] for a in pts if a[1]>XH*.7))/2
        if base in 'íj' and p.m==0: pass
        y=(CAP+58) if cap else (XH+72); nar=base in 'iIjІ'
        if nar and any(UN[m_] in('circ','dier','tilde','macron','breve','caron') for m_ in marks): e_=lerp(46,0,p.m); p.shift(e_); p.w+=2*e_; x+=e_; p.L+=e_; p.Rt+=e_
        for m_ in marks:
            k=UN[m_]
            if k=='caron' and base in 'dlt': tick(p,p.Rt+46 if base!='l' else p.xl+118,ASC-60,.9); p.w+=lerp(70,0,p.m); continue
            if k=='caron' and base=='L': tick(p,p.xc+70,CAP-60,.95); continue
            if k in('cedil','comma','ogon','dotb'):
                if base=='g': mark(p,'tcomma',x,0); p.shift(0,XH+230,len(p.c)-1) if False else None; n=len(p.c)-1; p.shift(0,XH+190,n); continue
                if k=='cedil' and base in 'KkLlNnRrGg': k='comma'
                if k=='ogon': mark(p,k,p.Rt-70 if base not in 'iI' else x,0); continue
                mark(p,k,x,0,cap); continue
            mark(p,k,x+(10 if base in'aA' else 0),y,cap); y+=150
    return h
G['і']=G['i']
want=[*range(0xC0,0x180),*range(0x1CD,0x1DD),0x1F8,0x1F9,0x1FA,0x1FB,0x1FC,0x1FD,0x218,0x219,0x21A,0x21B,0x226,0x227,0x232,0x233,0x1E3F,0x1E80,0x1E81,0x1E82,0x1E83,0x1E84,0x1E85,0x1E24,0x1E25,0x1EBC,0x1EBD,0x1EF2,0x1EF3,0x1EF8,0x1EF9,0x400,0x401,0x403,0x407,0x40C,0x40D,0x40E,0x419,0x439,0x450,0x451,0x453,0x457,0x45C,0x45D,0x45E]
for u_ in want:
    ch=chr(u_)
    if G.get(ch): continue
    d_=unicodedata.normalize('NFD',ch)
    if len(d_)>1 and d_[0] in G and all(ord(m_) in UN for m_ in d_[1:]):
        b0={'і':'i','І':'I'}.get(d_[0],d_[0]); G[ch]=comp(b0,[ord(m_) for m_ in d_[1:]],ch)
for ch,b0 in zip('άέήίόύώ','αεηιουω'):
    def mk(b0,k):
        def h(p): G[b0](p); mark(p,k,p.xc if b0!='ι' else (p.c[0][0][0]+p.c[0][-1][0])/2,XH+72)
        return h
    G[ch]=mk(b0,'tonos')
G['ϊ']=mk('ι','dier');G['ϋ']=mk('υ','dier');G['ΐ']=mk('ι','dial');G['ΰ']=mk('υ','dial')
for ch,b0 in zip('ΆΈΉΊΌΎΏ','ΑΕΗΙΟΥΩ'):
    def mk2(b0):
        def h(p): G[b0](p); s=lerp(96,0,p.m); p.shift(s*.9); p.w+=s*.9; n=len(p.c); mark(p,'tonos',lerp(66,50,p.m),CAP-120)
        return h
    G[ch]=mk2(b0)
G['Ϊ']=comp('I',[0x308],'Ϊ');G['Ϋ']=comp('Y',[0x308],'Ϋ')
@g('ŉ')
def napo(p): n(p); s=lerp(110,0,p.m); p.shift(s); p.w+=s; tick(p,lerp(50,60,p.m),ASC-50,.86)
@g('ſ')
def lgs(p): p.box(260,ST,10,mw=380); p.S((p.xl,0),(p.xl,ASC-p.H/2),(p.Rt-p.H/2,ASC-p.H/2),z='/',R=170)
@g('ĸ')
def kra(p): ka(p)
def pair(a_,b_):
    def h(p):
        q1,q2=Pen(p.wt,p.m),Pen(p.wt,p.m); G[a_](q1); G[b_](q2); s1=lerp(1,.5,p.m)
        for q in(q1,q2): q.c=[[(x*s1,y,o_) for x,y,o_ in r_] for r_ in q.c]
        q2.shift(q1.w*s1); p.c=q1.c+q2.c; p.w=lerp(q1.w+q2.w,600,p.m); p.L,p.Rt,p.xc=0,p.w,p.w/2
    return h
G['ĳ']=pair('i','j');G['Ĳ']=pair('I','J')
G['ŀ']=pair('l','·');G['Ŀ']=pair('L','·')
def space(w,m=1):
    def h(p): p.w=lerp(w,600 if m else 0,p.m)
    return h
for ch,w_ in{' ':236,'\u00a0':236,'\u2002':500,'\u2003':1000,'\u2004':333,'\u2005':250,'\u2006':167,'\u2007':568,'\u2008':200,'\u2009':140,'\u200a':80,'\u202f':140}.items(): G[ch]=space(w_)
G['\u200b']=G['\u200c']=G['\u200d']=G['\ufeff']=space(0,0)
G={k:v for k,v in G.items() if v}
import latin; latin.G.clear(); latin.G.update(G); G=latin.G
@g('\0')
def notdef(p): p.box(420,60); p.poly((p.L,0),(p.L,CAP),(p.Rt,CAP),(p.Rt,0)); p.poly((p.L+60,60),(p.Rt-60,60),(p.Rt-60,CAP-60),(p.L+60,CAP-60),hole=True)
if __name__=='__main__':
    from look import draw; from PIL import Image
    miss=[c for c in map(chr,want) if c not in G and unicodedata.category(c)[0]=='L']; print(len(G),'letters; missing',''.join(miss))
    bad=[]
    for ch in G:
        sig=None
        for wt in(250,400,800):
            for m_ in(0,1):
                p=Pen(wt,m_)
                try: G[ch](p)
                except Exception as e_: print('ERR',repr(ch),e_); break
                k_=([len(r_) for r_ in p.c],p.rv if hasattr(p,'rv') else 0),[[a[2] for a in r_] for r_ in p.c]
                if sig is None: sig=k_
                elif sig[0]!=k_[0]: bad.append(ch)
                if m_ and abs(p.w-600)>.01 and ch not in '\u200b\u200c\u200d\ufeff': print('mono width',repr(ch),p.w)
    print('unblendable:',sorted(set(bad)))
