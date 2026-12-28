from pen import *
G={}
def g(*names):
    def d(f):
        for n in names: G[n]=f
        return f
    return d
def slab(p,x,y,l,r,m=1):
    """feet that only exist in the typewriter spacing"""
    k=p.m*m; p.S((x-l*k-p.V*.5*(1-0),y),(x+r*k+p.V*.5,y))
RB,ST,DG=46,66,14      # sides: round, straight, slanted
def yt(p,t=XH): return t-p.H/2
def jr(p,x): return x+p.V/2+p.g+p.H/2          # a stroke leaving a stem to the right starts here
def jl(p,x): return x-p.V/2-p.g-p.H/2
@g('n')
def n(p,h=XH,asc=None):
    p.box(446,ST,ST-4); p.S((p.xl,0),(p.xl,(asc or h)-(p.V/2)),z='/'); p.S((jr(p,p.xl),yt(p)),(p.xr,yt(p)),(p.xr,0),a='/')
@g('h')
def h(p): n(p,asc=ASC)
@g('m')
def m(p):
    p.box(716,ST,ST-4,mw=510); V=p.V*lerp(1,lerp(.80,.62,max(0,p.k)/80),p.m); a,b=p.L+V/2,p.Rt-V/2; c=(a+b)/2; g2=lerp(p.g,p.g*.55,p.m)
    p.S((a,0),(a,XH-V/2),z='/',V=V); p.S((a+V/2+g2+p.H/2,yt(p)),(c,yt(p)),(c,0),a='/',V=V,R=190); p.S((c+V/2+g2+p.H/2,yt(p)),(b,yt(p)),(b,0),a='/',V=V,R=190)
@g('r')
def r(p):
    p.box(296,ST,18,mw=372); x=lerp(p.xl,p.xl+20,p.m); p.S((x,0),(x,XH-p.V/2),z='/'); p.S((jr(p,x),yt(p)),(p.Rt-p.H*.3,yt(p)),a='/',z='/'); slab(p,x,p.H/2,58,110)
@g('u')
def u(p):
    p.box(446,ST-4,ST); p.S((p.xl,XH),(p.xl,p.H/2),(jl(p,p.xr),p.H/2),z='/'); p.S((p.xr,p.V/2),(p.xr,XH),a='/')
def bowl_r(p,b,t,R=None): x=jr(p,p.xl); p.S((x,t-p.H/2),(p.xr,t-p.H/2),(p.xr,b+p.H/2),(p.xl,b+p.H/2),a='/',R=R)
def bowl_l(p,b,t,R=None): x=jl(p,p.xr); p.S((p.xr,t-p.H/2),(p.xl,t-p.H/2),(p.xl,b+p.H/2),(x,b+p.H/2),z='/',R=R)
@g('b')
def b(p): p.box(470,ST,RB); p.S((p.xl,0),(p.xl,ASC-p.V/2),z='/'); bowl_r(p,0,XH)
@g('p','р')
def pp(p): p.box(470,ST,RB); p.S((p.xl,DESC+p.V/2),(p.xl,XH-p.V/2),a='/',z='/'); bowl_r(p,0,XH)
@g('d')
def d(p): p.box(470,RB,ST); p.S((p.xr,0),(p.xr,ASC-p.V/2),z='/'); bowl_l(p,0,XH)
@g('q')
def q(p): p.box(470,RB,ST); p.S((p.xr,DESC+p.V/2),(p.xr,XH),a='/'); bowl_l(p,0,XH)
@g('g')
def gg(p): p.box(470,RB,ST); bowl_l(p,0,XH); p.S((p.L+40,DESC+p.H/2),(p.xr,DESC+p.H/2),(p.xr,XH),a='/')
@g('y')
def y(p): u_=p.box(446,ST-4,ST); p.S((p.xl,XH),(p.xl,p.H/2),(jl(p,p.xr),p.H/2),z='/'); p.S((p.L+30,DESC+p.H/2),(p.xr,DESC+p.H/2),(p.xr,XH),a='/')
@g('a','а')
def a(p):
    p.box(434,RB+2,ST-4); t=XH*.585; x=jl(p,p.xr); p.S((p.L+52,yt(p)),(p.xr,yt(p)),(p.xr,0),a='/',R=190); p.S((p.xr,t-p.H/2),(p.xl,t-p.H/2),(p.xl,p.H/2),(x,p.H/2),z='/')
@g('c','с')
def c(p): p.box(428,RB,26); e=p.Rt-p.H/2; p.S((e,yt(p)),(p.xl,yt(p)),(p.xl,p.H/2),(e,p.H/2),a='/',z='/')
@g('o','о')
def o(p): p.box(482,RB); p.O(p.L,p.Rt,0,XH,R=220)
@g('e','е')
def e(p):
    p.box(470,RB,RB-4); m_=XH*.485; p.S((jr(p,p.xl),m_),(p.xr,m_,0),(p.xr,yt(p)),(p.xl,yt(p)),(p.xl,p.H/2),(p.Rt-p.H/2-14,p.H/2),a='/',z='/')
@g('s','ѕ')
def s_(p,h=XH,w=404):
    p.box(w,38,36,mw=436); m_=h*.515 if h==XH else h*.525; p.S((p.Rt-p.H/2-8,h-p.H/2),(p.xl,h-p.H/2),(p.xl,m_),(p.xr,m_),(p.xr,p.H/2),(p.L+p.H/2+2,p.H/2),a='/',z='/',R=170)
@g('i')
def i(p):
    p.box(p.V-p.k*.85,ST+2,ST+2,mw=p.V-p.k*.42+0); x=p.xc+20*p.m; p.S((x,0),(x,XH-(p.V/2)*(1-p.m)-p.H/2*p.m*0-0),z='/' ); p.dot(x,XH+(ASC-XH)*.72); slab(p,x,p.H/2,150,150); p.S((x-150*p.m-p.V/2,XH-p.H/2-p.V*.0-(1-p.m)*p.V),(x+p.V/2*(1-p.m*.9)-0,XH-p.H/2-(1-p.m)*p.V))
@g('ı')
def di(p): i(p); del p.c[1]
@g('j','ј')
def j(p):
    p.box(188,-22,ST,mw=300); x=p.xr; p.S((p.L+p.H/2,DESC+p.H/2),(x,DESC+p.H/2),(x,XH-p.V/2),a='/',z='/',R=150); p.dot(x,XH+(ASC-XH)*.72); p.S((x-130*p.m-p.V/2,XH-p.H/2-p.V*(1-p.m)),(x+p.V/2*(1-p.m*.9),XH-p.H/2-p.V*(1-p.m)))
@g('l')
def l(p):
    p.box(168,ST+2,20,mw=360); x=lerp(p.xl,p.xc-28,p.m); p.S((x,ASC-p.V/2),(x,p.H/2),(p.Rt-p.H/2,p.H/2),a='/',z='/',R=130); p.S((x-138*p.m-p.V/2,ASC-p.H/2-p.V*(1-p.m)),(x+p.V/2*(1-p.m*.9),ASC-p.H/2-p.V*(1-p.m)))
@g('f')
def f(p):
    p.box(322,24,10,mw=432); x=lerp(p.L+96+p.k*.2,p.L+168,p.m); p.S((x,0),(x,ASC-p.H/2),(p.Rt-p.H/2+6,ASC-p.H/2),z='/',R=170); p.S((p.L+6,yt(p)),(p.Rt-p.H/2-14,yt(p)),z='/')
@g('t')
def t(p):
    p.box(316,24,22,mw=432); x=lerp(p.L+94+p.k*.2,p.L+150,p.m); p.S((x,XH+150),(x,p.H/2),(p.Rt-p.H/2,p.H/2),a='/',z='/',R=170); p.S((p.L+6,yt(p)),(p.Rt-p.H/2-10,yt(p)),z='/')
def kk(p,h,top):
    p.S((p.xl,0),(p.xl,top),z='/' if top!=h else 'f'); j0=p.L+p.V+p.g*1.1; y0=h*.27; hw=p.D(p.Rt-6,h,j0,y0,st=1,sb=-1); u=.36; x=lerp(j0+hw/2,p.Rt-6-hw/2,u); p.D(x,lerp(y0,h,u),p.Rt+4,0,st=0,sb=1)
@g('k')
def k(p): p.box(420,ST,DG); kk(p,XH,ASC-p.V/2)
def vv(p,h,l=None,r=None,a=.60):
    l=p.L if l is None else l; r=p.Rt if r is None else r; c=(l+r)/2; hw=p.G*1.10; p.D(l,h,c-hw*a,0,st=-1,sb=-1); p.D(r,h,c+hw*a,0,st=1,sb=1)
@g('v')
def v(p): p.box(446,DG); vv(p,XH)
def ww(p,h):
    L,Rr=p.L,p.Rt; d=p.G*lerp(1,lerp(.84,.62,max(0,p.k)/80),p.m); hw=d*1.06; W=Rr-L; c1,c2=L+W*.275,Rr-W*.275; a=.58; t=h*lerp(.90,.72,p.m)
    p.D(L,h,c1-hw*a,0,d=d,st=-1,sb=-1); p.D(p.xc-hw*(1-a)*.4,t,c1+hw*a,0,d=d,st=0,sb=1); p.D(p.xc+hw*(1-a)*.4,t,c2-hw*a,0,d=d,st=0,sb=-1); p.D(Rr,h,c2+hw*a,0,d=d,st=1,sb=1)
@g('w')
def w(p): p.box(676,DG,mw=552); ww(p,XH)
def xx(p,h):
    L,R=p.L,p.Rt; p.D(R-2,h,L+2,0,st=1,sb=-1); c=p.xc; m_=h/2; s=(R-L)/h; d=(p.G*.62+p.g)*1.02
    for sg in(1,-1):
        yy=m_+sg*d; xe=c-sg*(d)*s*.80; X=L+2 if sg>0 else R-2; Y=h if sg>0 else 0; p.D(X,Y,xe,yy,st=-sg,sb=0) if sg>0 else p.D(xe,yy,X,Y,st=0,sb=1)
@g('x','х')
def x(p): p.box(440,DG+4); xx(p,XH)
def zz(p,h):
    L,R,H=p.L,p.Rt,p.H; p.S((L+6,h-H/2),(R-2,h-H/2),a='/'); p.S((L+2,H/2),(R-H/2+4,H/2),z='/'); p.D(R-2,h,L+2,0,st=1,sb=-1)
@g('z')
def z(p): p.box(404,36,34,mw=440); zz(p,XH)
# ---- capitals
def stem(p,x,h=CAP,z='f',a='f'): p.S((x,0+(p.V/2 if a=='/' else 0)),(x,h-(p.V/2 if z=='/' else 0)),a=a,z=z)
SC=70
def aa(p,bar=.30):
    c=p.xc; hw=p.G*1.08; p.D(c-hw*.60,CAP,p.L,0,st=-1,sb=-1); p.D(c+hw*.60,CAP,p.Rt,0,st=1,sb=1); y_=CAP*bar; half=(p.Rt-p.L)/2*(1-(y_)/CAP)+hw*.05
    p.S((c-half+hw+p.g*.6,y_),(c+half-hw-p.g*.6,y_),a='/',z='/')
@g('A','А')
def A(p): p.box(590,DG+2,mw=520); aa(p)
@g('B','В')
def B(p):
    p.box(506,SC,RB,mw=458); x=jr(p,p.xl); m_=CAP*.525; stem(p,p.xl); r2=p.xr-26; p.S((x,CAP-p.H/2),(r2,CAP-p.H/2),(r2,m_),(p.xl,m_),a='/',R=170); p.S((r2-60,m_),(p.xr,m_),(p.xr,p.H/2),(p.xl,p.H/2),R=180)
@g('C','С')
def C(p): p.box(560,RB+4,30,mw=470); e_=p.Rt-p.H/2; p.S((e_,CAP-p.H/2),(p.xl,CAP-p.H/2),(p.xl,p.H/2),(e_,p.H/2),a='/',z='/',R=270)
@g('D')
def D(p): p.box(560,SC,RB+4,mw=466); stem(p,p.xl); x=jr(p,p.xl); p.S((x,CAP-p.H/2),(p.xr,CAP-p.H/2),(p.xr,p.H/2),(p.xl,p.H/2),a='/',R=270)
@g('E','Е')
def E(p): p.box(470,SC,34,mw=440); e_=p.Rt-p.H/2; p.S((e_,CAP-p.H/2),(p.xl,CAP-p.H/2),(p.xl,p.H/2),(e_,p.H/2),a='/',z='/',R=120); p.S((jr(p,p.xl),CAP*.515),(e_-34,CAP*.515),a='/',z='/')
@g('F')
def F(p): p.box(450,SC,20,mw=430); e_=p.Rt-p.H/2; p.S((e_,CAP-p.H/2),(p.xl,CAP-p.H/2),(p.xl,0),a='/',R=120); p.S((jr(p,p.xl),CAP*.49),(e_-34,CAP*.49),a='/',z='/')
@g('G')
def Gg(p): p.box(584,RB+4,SC-8,mw=472); e_=p.Rt-p.H/2-8; p.S((e_,CAP-p.H/2),(p.xl,CAP-p.H/2),(p.xl,p.H/2),(p.xr,p.H/2),(p.xr,CAP*.46,0),(p.Rt-250-p.k*.4,CAP*.46),a='/',z='/',R=270)
@g('H','Н')
def Hh(p): p.box(566,SC,mw=462); stem(p,p.xl); stem(p,p.xr); p.S((jr(p,p.xl),CAP*.515),(p.xr,CAP*.515),a='/')
@g('I','І')
def I(p): p.box(p.V-p.k*.85,SC+6,mw=p.V-p.k*.42); stem(p,p.xc); slab(p,p.xc,p.H/2,140,140); slab(p,p.xc,CAP-p.H/2,140,140)
@g('J','Ј')
def J(p): p.box(410,26,SC-4,mw=440); p.S((p.L+p.H/2,p.H/2),(p.xr,p.H/2),(p.xr,CAP),a='/',R=230)
@g('K','К')
def K(p): p.box(520,SC,DG,mw=470); kk(p,CAP,CAP)
@g('L')
def L(p): p.box(440,SC,22,mw=430); p.S((p.xl,CAP),(p.xl,p.H/2),(p.Rt-p.H/2,p.H/2),z='/',R=120)
@g('M','М')
def M(p):
    p.box(690,SC,mw=512); V=p.V*lerp(1,lerp(.86,.70,max(0,p.k)/80),p.m); a_,b_=p.L+V/2,p.Rt-V/2; p.S((a_,0),(a_,CAP),V=V); p.S((b_,0),(b_,CAP),V=V); c_=p.xc; d_=p.G*lerp(1,.84,p.m); lo=CAP*lerp(.26,.36,p.m); hw=d_*1.15
    p.D(p.L,CAP,c_-hw*.58,lo,d=d_,st=-1,sb=-1); p.D(p.Rt,CAP,c_+hw*.58,lo,d=d_,st=1,sb=1)
@g('N')
def N(p): p.box(580,SC,mw=466); stem(p,p.xl); stem(p,p.xr); p.D(p.L,CAP,p.Rt,0,st=-1,sb=1)
@g('O','О')
def O(p): p.box(628,RB+4,mw=480); p.O(p.L,p.Rt,0,CAP,R=286)
@g('P','Р')
def P(p): p.box(494,SC,RB-4,mw=456); stem(p,p.xl); x=jr(p,p.xl); m_=CAP*.42; p.S((x,CAP-p.H/2),(p.xr,CAP-p.H/2),(p.xr,m_),(p.xl,m_),a='/')
@g('Q')
def Q(p): O(p); p.D(p.xc+40,175,p.Rt+16,-74,st=-1,sb=1)
@g('R')
def R(p): p.box(510,SC,24,mw=462); stem(p,p.xl); x=jr(p,p.xl); m_=CAP*.44; r2=p.xr-14; p.S((x,CAP-p.H/2),(r2,CAP-p.H/2),(r2,m_),(p.xl,m_),a='/'); p.D(p.L+(p.Rt-p.L)*.42,m_-p.H*.4,p.Rt+4,0,st=-1,sb=1)
@g('S','Ѕ')
def S(p): s_(p,CAP,500); 
@g('T','Т')
def T(p): p.box(528,18,mw=470); p.S((p.L,CAP-p.H/2),(p.Rt,CAP-p.H/2),a='/',z='/'); p.S((p.xc,0),(p.xc,CAP-p.H-p.g-p.V/2),z='/')
@g('U')
def U(p): p.box(556,SC-4,mw=464); p.S((p.xl,CAP),(p.xl,p.H/2),(p.xr,p.H/2),(p.xr,CAP),R=260)
@g('V')
def V(p): p.box(578,DG,mw=520); vv(p,CAP)
@g('W')
def W(p):
    p.box(850,DG,mw=560); V=p.V*lerp(1,lerp(.82,.64,max(0,p.k)/80),p.m); a_,b_=p.L+V/2,p.Rt-V/2; c_=(a_+b_)/2; y_=p.H/2; g2=lerp(p.g,p.g*.55,p.m)
    ww(p,CAP)
@g('X','Х')
def X(p): p.box(556,DG+2,mw=490); xx(p,CAP)
@g('Y')
def Y(p):
    p.box(552,DG,mw=500); c=p.xc; m_=CAP*.42; hw=p.G*1.12; p.D(p.L,CAP,c-hw*.60,m_,st=-1,sb=-1); p.D(p.Rt,CAP,c+hw*.60,m_,st=1,sb=1); p.S((c,0),(c,m_-p.g-p.V/2),z='/')
@g('Z')
def Z(p): p.box(506,34,32,mw=460); zz(p,CAP)
# ---- figures, all the same width so that columns line up
def fg(p,w=466): p.box(w,(568-w)/2,mw=456,grow=.5,squeeze=.25)
@g('0')
def n0(p,k_=None): fg(p,474); p.O(p.L,p.Rt,0,CAP,R=232); k_=p.m if k_ is None else k_; x=p.xc; h=95*k_; W_=p.V*.85*k_; p.poly((x-W_/2,CAP/2-h),(x-W_/2,CAP/2+h-W_*.6),(x+W_/2,CAP/2+h+W_*.4),(x+W_/2,CAP/2-h+W_*.6))
@g('1')
def n1(p): fg(p); x=p.xc+lerp(34,20,p.m); p.S((x,0),(x,CAP)); p.D(x-p.V/2+4,CAP,x-190-p.k*.3,CAP-150-p.k*.2,d=p.G*.94,st=0,sb=-1); slab(p,x,p.H/2,160,140)
@g('2')
def n2(p): fg(p); H_=p.H; p.S((p.L+H_/2,CAP-H_/2),(p.xr,CAP-H_/2),(p.xr,CAP*.52),a='/',R=230); p.D(p.Rt,CAP*.525,p.L,0,st=1,sb=-1); p.S((p.L,H_/2),(p.Rt-H_/2+6,H_/2),z='/')
@g('3')
def n3(p): fg(p); m_=CAP*.525; H_=p.H; r2=p.xr-16; p.S((p.L+H_/2+8,CAP-H_/2),(r2,CAP-H_/2),(r2,m_),(p.L+150,m_),a='/',z='/',R=170); p.S((r2-70,m_),(p.xr,m_),(p.xr,H_/2),(p.L+H_/2,H_/2),z='/',R=180)
@g('4')
def n4(p): fg(p,490); x=p.Rt-p.V/2-88; y_=CAP*.235; p.S((x,0),(x,y_-p.H/2-p.g*.0),(x,CAP*.62-p.V/2),z='/',R=0); p.D(p.L+(p.Rt-p.L)*.62,CAP,p.L,y_,st=1,sb=-1); p.S((p.L+4,y_),(p.Rt,y_))
@g('5')
def n5(p): fg(p); m_=CAP*.575; H_=p.H; p.S((p.Rt-H_/2-14,CAP-H_/2),(p.xl+8,CAP-H_/2,0),(p.xl+8,m_,0),(p.xr,m_),(p.xr,H_/2),(p.L+H_/2,H_/2),a='/',z='/',R=215)
@g('6')
def n6(p): fg(p,470); H_=p.H; m_=CAP*.575; p.S((p.Rt-H_/2-30,CAP-H_/2),(p.xl,CAP-H_/2),(p.xl,H_/2),(p.xr,H_/2),(p.xr,m_),(jr(p,p.xl),m_),a='/',z='/',R=222)
@g('7')
def n7(p): fg(p); p.S((p.L+2,CAP-p.H/2),(p.Rt,CAP-p.H/2),a='/'); p.D(p.Rt,CAP,p.L+110,0,st=1,sb=-1)
@g('8')
def n8(p): fg(p,472); m_=CAP*.53; p.O(p.L+20,p.Rt-20,m_-p.H/2,CAP,R=190); p.O(p.L,p.Rt,0,m_+p.H/2,R=205)
@g('9')
def n9(p): n6(p); p.turn(p.xc,CAP/2)
@g('.')
def period(p): p.box(p.V-p.k*.85+4,ST-6,mw=p.V*1.3); p.dot(p.xc,p.V*.52+2,1.2)
