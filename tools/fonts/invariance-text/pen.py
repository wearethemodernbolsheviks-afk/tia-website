"""Strokes for Invariance Text. A letter is a few strokes with round corners; where one stroke meets another it stops just short,
and every loose end is cut along the same diagonal. Point counts never depend on the weight or the spacing, so masters blend."""
import math
CAP,XH,ASC,DESC=710,532,760,-206
def lerp(a,b,t): return a+(b-a)*t
def tab(wt,a,b,c): return lerp(a,b,(wt-250)/150) if wt<=400 else lerp(b,c,(wt-400)/400)
def unit(a,b): d=math.hypot(b[0]-a[0],b[1]-a[1]) or 1; return ((b[0]-a[0])/d,(b[1]-a[1])/d)
def isect(p,u,q,v):
    d=u[0]*v[1]-u[1]*v[0]
    if abs(d)<1e-9: return ((p[0]+q[0])/2,(p[1]+q[1])/2)
    t=((q[0]-p[0])*v[1]-(q[1]-p[1])*v[0])/d; return (p[0]+u[0]*t,p[1]+u[1]*t)
def area(r): return sum(r[i][0]*r[(i+1)%len(r)][1]-r[(i+1)%len(r)][0]*r[i][1] for i in range(len(r)))/2
KH=.64
def corner(P,u,w,ra,rb):
    """from P-u*ra round to P+w*rb: four curve points, always"""
    a=(P[0]-u[0]*ra,P[1]-u[1]*ra); d=(P[0]+w[0]*rb,P[1]+w[1]*rb); b=(a[0]+u[0]*ra*KH,a[1]+u[1]*ra*KH); c=(d[0]-w[0]*rb*KH,d[1]-w[1]*rb*KH)
    m=lambda p,q:((p[0]+q[0])/2,(p[1]+q[1])/2); ab,bc,cd=m(a,b),m(b,c),m(c,d); abc,bcd=m(ab,bc),m(bc,cd); mid=m(abc,bcd)
    q=lambda A,B,C,D:((3*(B[0]+C[0])-A[0]-D[0])/4,(3*(B[1]+C[1])-A[1]-D[1])/4)
    return [(*a,1),(*q(a,ab,abc,mid),0),(*mid,1),(*q(mid,bcd,cd,d),0),(*d,1)]
class Pen:
    def __init__(s,wt,mono=0):
        s.wt,s.m=wt,mono; s.V=tab(wt,52,87,162); s.H=tab(wt,48,75,127); s.G=tab(wt,51,83,148); s.g=tab(wt,34,34,30); s.c=[]; s.w=600; s.anch={}
        s.R=212; s.k=s.V-87
    def ring(s,r,hole=False):
        r=[(p[0],p[1],p[2] if len(p)>2 else 1) for p in r]
        rv=(area(r)>0)!=hole; s.rv=getattr(s,'rv',[])+[rv]
        if rv: r=r[::-1]
        s.c.append(r)
    def wid(s,u,V=None,H=None):
        if abs(u[0])<1e-6: return V or s.V
        if abs(u[1])<1e-6: return H or s.H
        return s.G
    def S(s,*pts,a='f',z='f',R=None,V=None,H=None):
        """a centre line. (x,y) or (x,y,radius). Ends: f square, / and \\ along a diagonal, - level, | upright"""
        q=[(p[0],p[1]) for p in pts]; n=len(q); us=[unit(q[i],q[i+1]) for i in range(n-1)]; ws=[s.wid(u,V,H) for u in us]
        ln=[math.hypot(q[i+1][0]-q[i][0],q[i+1][1]-q[i][1]) for i in range(n-1)]; rad=[0]*n
        for i in range(1,n-1):
            r=pts[i][2] if len(pts[i])>2 else (s.R if R is None else R)
            for j,far in((i-1,i-2),(i,i+1)):          # the straight on either side has to have room for it
                two=0<=far<n-1; L=ln[j]+ws[i if j==i-1 else i-1]/2+(ws[far]/2 if two else (-ws[j]/2 if (a if j==0 else z) in '/\\' and (j==0 or j==n-2) else 0)); L=max(L,8); r=min(r,L/2 if two else L)
            rad[i]=r
        dirs={'/':(math.sqrt(.5),math.sqrt(.5)),'\\':(math.sqrt(.5),-math.sqrt(.5)),'-':(1,0),'|':(0,1)}
        def side(sg):
            out=[]; L=[((q[i][0]-us[i][1]*ws[i]/2*sg,q[i][1]+us[i][0]*ws[i]/2*sg),us[i]) for i in range(n-1)]
            for i in range(n):
                if i in(0,n-1):
                    e=a if i==0 else z; l=L[0] if i==0 else L[-1]; u=l[1]; out.append((*isect(l[0],u,q[i],dirs[e] if e!='f' else (-u[1],u[0])),1)); continue
                P=isect(*L[i-1],*L[i]); t=us[i-1][0]*us[i][1]-us[i-1][1]*us[i][0]; r=rad[i]
                if r<=0: out.append((*P,1)); continue
                if t*sg>0: ra,rb=max(r-ws[i],r*.12,3),max(r-ws[i-1],r*.12,3)
                else: ra=rb=r
                out+=corner(P,us[i-1],us[i],ra,rb)
            return out
        s.ring(side(1)+side(-1)[::-1])
    def O(s,l,r,b,t,R=None,V=None,H=None):
        V,H=V or s.V,H or s.H; R=min(R or s.R,(r-l)/2,(t-b)/2)
        def bx(l,r,b,t,rx,ry): return corner((l,t),(0,1),(1,0),ry,rx)+corner((r,t),(1,0),(0,-1),rx,ry)+corner((r,b),(0,-1),(-1,0),ry,rx)+corner((l,b),(-1,0),(0,1),rx,ry)
        s.ring(bx(l,r,b,t,R,R)); s.ring(bx(l+V,r-V,b+H,t-H,max(R-V,R*.12),max(R-H,R*.12)),True)
    def D(s,xt,yt,xb,yb,d=None,st=0,sb=0):
        """slanted, level ends. st, sb: -1 xt is the left edge, 0 the middle, 1 the right edge"""
        d=d or s.G; hw=d
        for _ in range(14):
            ct,cb=xt-st*hw/2,xb-sb*hw/2; hw=d*math.hypot(ct-cb,yt-yb)/abs(yt-yb)
        s.ring([(ct-hw/2,yt),(ct+hw/2,yt),(cb+hw/2,yb),(cb-hw/2,yb)]); return hw
    def poly(s,*p,hole=False): s.ring(list(p),hole)
    def dot(s,x,y,k=1.16,w=None):
        """a short upright bar, both ends on the diagonal"""
        w=w or s.V*k+6; h=w*.5; c=w*.24; s.ring([(x-w/2,y-h-c*0),(x-w/2,y+h-c),(x-w/2+c,y+h),(x+w/2,y+h),(x+w/2,y-h+c),(x+w/2-c,y-h)])
    def disc(s,x,y,r): s.O2(x-r,x+r,y-r,y+r)
    def O2(s,l,r,b,t):
        R=(r-l)/2; s.ring(corner((l,t),(0,1),(1,0),R,R)+corner((r,t),(1,0),(0,-1),R,R)+corner((r,b),(0,-1),(-1,0),R,R)+corner((l,b),(-1,0),(0,1),R,R))
    def box(s,w,l=64,r=None,mw=452,grow=.85,squeeze=.20):
        """room for a letter w wide; in the typewriter spacing every letter gets 600"""
        r=l if r is None else r; l+=3; r+=3; w=w+3+s.k*grow; l=max(12,l-s.k*squeeze); r=max(12,r-s.k*squeeze); mw=mw+s.k*.42; ml=(600-mw)/2
        L=lerp(l,ml,s.m); W=lerp(w,mw,s.m); s.w=lerp(l+w+r,600,s.m); s.L,s.Rt=L,L+W; s.xl,s.xr=L+s.V/2,L+W-s.V/2; s.xc=L+W/2; return L,L+W
    def shift(s,dx,dy=0,frm=0): s.c[frm:]=[[(x+dx,y+dy,o) for x,y,o in r] for r in s.c[frm:]]
    def scale(s,k,cx=0,cy=0,frm=0): s.c[frm:]=[[(cx+(x-cx)*k,cy+(y-cy)*k,o) for x,y,o in r] for r in s.c[frm:]]
    def turn(s,cx,cy,frm=0): s.c[frm:]=[[(2*cx-x,2*cy-y,o) for x,y,o in r] for r in s.c[frm:]]
    def flip(s,cx,frm=0): s.c[frm:]=[[(2*cx-x,y,o) for x,y,o in r][::-1] for r in s.c[frm:]]
