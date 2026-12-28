import os,sys,math,unicodedata,shutil,datetime
from pen import *; import more; G=more.G
from latin import n0
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph,GlyphCoordinates
from fontTools.ttLib.tables.ttProgram import Program
from fontTools.designspaceLib import *
from fontTools import varLib,agl
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
FAM='Invariance Text'; OUT='out'; os.makedirs(OUT,exist_ok=True); os.makedirs('/tmp/itb',exist_ok=True)
used=set()
def nm(ch):
    if ch=='\0': return '.notdef'
    u=ord(ch); x=agl.UV2AGL.get(u) or 'uni%04X'%u
    if x in used: x='uni%04X'%u
    used.add(x); return x
CH=['\0']+sorted(k for k in G if k!='\0'); N={c:nm(c) for c in CH}; ORDER=[N[c] for c in CH]+['zero.slash']
def make(ch,wt,m):
    p=Pen(wt,m); (n0(p,1) if ch=='zero.slash' else G[ch](p)); return p
def base(ch):
    d=unicodedata.normalize('NFD',ch); return d[0]
LIKE={'А':'A','В':'B','Е':'E','К':'K','М':'M','Н':'H','О':'O','Р':'P','С':'C','Т':'T','Х':'X','а':'a','е':'e','о':'o','р':'p','с':'c','у':'y','х':'x','і':'i','Α':'A','Β':'B','Ε':'E','Ζ':'Z','Η':'H','Ι':'I','Κ':'K','Μ':'M','Ν':'N','Ο':'O','Ρ':'P','Τ':'T','Υ':'Y','Χ':'X','ο':'o','ν':'v','κ':'к','χ':'x','Γ':'Г','Π':'П','Φ':'Ф','φ':'ф','ø':'o','Ø':'O','’':"'",'‘':"'",'”':"'",'“':"'",'"':"'",'„':',','‚':',','.':',','…':',','–':'-','—':'-','‐':'-','‑':'-','»':'›','«':'‹','ł':'l','đ':'d'}
grp={}
for ch in CH[1:]:
    b=base(ch); b=LIKE.get(b,b); grp.setdefault(b,[]).append(ch)
KL=list("AFKLPRTVWXYDOQBrfktvwxyzcebopas'-,›‹/УГРЬЪЯЧгтукьъжхДФЭЮэюяфΛΔΣγλτ"); KR=list("AJTVWXYZOCGQSaceodgqsvwxyztfmnrupi'-,‹›/УТХЧЖЛДЗЭЯФСтухчжлдзэяфмнпиΔΛγλτασο")
KL=[c for c in dict.fromkeys(KL) if c in grp]; KR=[c for c in dict.fromkeys(KR) if c in grp]
def flat(r):
    out=[]; n=len(r)
    for i in range(n):
        x,y,o=r[i]
        if o: out.append((x,y))
        else:
            a,b=r[i-1],r[(i+1)%n]; out+=[((1-t)**2*a[0]+2*t*(1-t)*x+t*t*b[0],(1-t)**2*a[1]+2*t*(1-t)*y+t*t*b[1]) for t in(.2,.4,.6,.8)]
    return out
YS=[y+.37 for y in range(-200,770,16)]
def prof(p):
    lo=[None]*len(YS); hi=[None]*len(YS)
    for r in p.c:
        q=flat(r)
        for i in range(len(q)):
            (x0,y0),(x1,y1)=q[i],q[(i+1)%len(q)]
            if y0==y1: continue
            for k,y in enumerate(YS):
                if min(y0,y1)<=y<max(y0,y1): x=x0+(x1-x0)*(y-y0)/(y1-y0); lo[k]=x if lo[k] is None else min(lo[k],x); hi[k]=x if hi[k] is None else max(hi[k],x)
    return lo,hi,p.w
def kern(wt,m):
    P={c:prof(make(c,wt,m)) for c in set(KL)|set(KR)|set('nHo')}; CAPD=230
    def met(a,b):
        lo,hi,w=P[a]; l2,_,_=P[b]; v=[]; mn=999
        ink=[k for k in range(len(YS)) if hi[k] is not None or l2[k] is not None]
        ka=[k for k in ink if hi[k] is not None]; kb=[k for k in ink if l2[k] is not None]; lo_,hi_=max(min(ka),min(kb)),min(max(ka),max(kb))
        if hi_-lo_<6: lo_,hi_=min(min(ka),min(kb)),max(max(ka),max(kb))
        lo_=max(lo_,12); 
        for k in range(lo_,hi_+1):
            near=[(w-hi[j]) for j in range(max(0,k-3),min(len(YS),k+4)) if hi[j] is not None]; ner=[l2[j] for j in range(max(0,k-3),min(len(YS),k+4)) if l2[j] is not None]
            d=(min(near) if near else CAPD)+(min(ner) if ner else CAPD); mn=min(mn,d); v.append(min(d,CAPD))
        return sum(v)/len(v),mn
    ref=(met('n','n')[0]*.35+met('o','o')[0]*.65); out={}
    for a in KL:
        for b in KR:
            g_,mn=met(a,b); k=-(g_-ref-16)*.80; k=max(k,-(mn-46-p0)) if mn>46+p0 else min(0,k)*0; k=min(0,max(-96,k))
            if b==',' and a not in"rvwyfktxTVWYFPDOQ7УГРТЬЪгтукьъфФτγ/'": k=0
            if a==',' and b not in"TVWYvwyt'УТЧтч": k=0
            if b==',': k=max(-64,round(k*.8))
            if (a in"-‹›/" and b in"-‹›/") or(a==',' and b==','): k=0
            out[a,b]=round(k*(1-m))
    return out
p0=0
print('kerning…'); MAST=[(400,0,0),(250,0,0),(800,0,0),(400,1,0),(250,1,0),(800,1,0),(400,0,-10)]
KN={(w,m):kern(w,m) for w,m in{(a,b) for a,b,_ in MAST} if m==0}
pairs=sorted(k for k in KN[400,0] if min(KN[w,0][k] for w in(250,400,800))<=-9); print(len(pairs),'pairs')
def fea(w,m):
    s='languagesystem DFLT dflt;languagesystem latn dflt;languagesystem cyrl dflt;languagesystem grek dflt;\n'
    for c in KL: s+='@L%04X=[%s];\n'%(ord(c),' '.join(N[x] for x in grp[c]))
    for c in KR: s+='@R%04X=[%s];\n'%(ord(c),' '.join(N[x] for x in grp[c]))
    s+='feature kern {\n'+''.join('pos @L%04X @R%04X %d;\n'%(ord(a),ord(b),KN[w,0][a,b] if not m else 0) for a,b in pairs)+'} kern;\n'
    s+='feature zero { sub zero by zero.slash; } zero;\n'
    sup=dict(zip('0123456789aon','⁰¹²³⁴⁵⁶⁷⁸⁹ªºⁿ')); s+='feature sups {'+''.join('sub %s by %s;'%(N[a],N[b]) for a,b in sup.items())+'} sups;\nfeature subs {'+''.join('sub %s by %s;'%(N[a],N[b]) for a,b in zip('0123456789','₀₁₂₃₄₅₆₇₈₉'))+'} subs;\n'
    return s
def master(w,m,sl,path):
    fb=FontBuilder(1000,isTTF=True); fb.setupGlyphOrder(ORDER); fb.setupCharacterMap({ord(c):N[c] for c in CH if c!='\0'}); gl={}; mt={}; tn=math.tan(math.radians(-sl))
    for c in CH+['zero.slash']:
        p=make(c,w,m); co=[]; fl=[]; en=[]
        for r in p.c:
            for x,y,o in r: co.append((round(x+y*tn),round(y))); fl.append(1 if o else 0)
            en.append(len(co)-1)
        n_=N.get(c,c); q=Glyph(); q.numberOfContours=len(en)
        if en: q.coordinates=GlyphCoordinates(co); q.flags=bytearray(fl); q.endPtsOfContours=en; q.program=Program(); q.program.fromBytecode(b'')
        gl[n_]=q; mt[n_]=(round(p.w),0)
    fb.setupGlyf(gl); g_=fb.font['glyf']; fb.setupHorizontalMetrics({k:(v[0],g_[k].xMin if g_[k].numberOfContours else 0) for k,v in mt.items()})
    fb.setupHorizontalHeader(ascent=960,descent=-260); fb.setupNameTable({'familyName':FAM,'styleName':'Regular','uniqueFontIdentifier':FAM+' 1.0','fullName':FAM,'psName':'InvarianceText-Regular','version':'Version 1.000','copyright':'Drawn for Invariance Tech, 2026','designer':'Invariance Tech','vendorURL':'https://invariancetech.info'})
    fb.setupOS2(version=4,sTypoAscender=960,sTypoDescender=-260,sTypoLineGap=0,usWinAscent=1010,usWinDescent=290,sxHeight=XH,sCapHeight=CAP,usWeightClass=400,fsSelection=0x40|0x80,achVendID='INVT',ulCodePageRange1=(1|1<<1|1<<2|1<<3|1<<4|1<<7)); fb.setupPost(underlinePosition=-110,underlineThickness=64)
    for k in g_.keys():
        x=g_[k]
        if x.numberOfContours>0: x.flags[0]|=0x40
    fb.font['gasp']=__import__('fontTools.ttLib.tables._g_a_s_p',fromlist=['x']).table__g_a_s_p(); fb.font['gasp'].version=1; fb.font['gasp'].gaspRange={0xFFFF:0xF}
    addOpenTypeFeaturesFromString(fb.font,fea(w,m)); fb.save(path)
d=DesignSpaceDocument()
for tag,name,a,b,c in(('wght','Weight',250,400,800),('MONO','Monospace',0,0,1),('slnt','Slant',-10,0,0)): x=AxisDescriptor(); x.tag,x.name,x.minimum,x.default,x.maximum=tag,name,a,b,c; d.addAxis(x)
for w,m,s in MAST:
    pt='/tmp/itb/%d-%d-%d.ttf'%(w,m,-s); master(w,m,s,pt); q=SourceDescriptor(); q.path=pt; q.name=pt; q.location={'Weight':w,'Monospace':m,'Slant':s}; q.familyName=FAM; q.styleName='%d'%w; d.addSource(q)
W_=[('Light',300),('Regular',400),('Medium',500),('SemiBold',600),('Bold',700),('ExtraBold',800)]
for m in(0,1):
    for n_,w in W_: i=InstanceDescriptor(); i.familyName=FAM+(' Mono' if m else ''); i.styleName=('Mono ' if m else '')+n_; i.location={'Weight':w,'Monospace':m,'Slant':0}; d.addInstance(i)
vf,_,_=varLib.build(d); 
from fontTools.otlLib.builder import buildStatTable
buildStatTable(vf,[dict(tag='wght',name='Weight',values=[dict(value=w,name=n_,flags=2 if n_=='Regular' else 0) for n_,w in W_]),dict(tag='MONO',name='Monospace',values=[dict(value=0,name='Text',flags=2),dict(value=1,name='Mono')]),dict(tag='slnt',name='Slant',values=[dict(value=0,name='Upright',flags=2),dict(value=-10,name='Slanted')])])
vf.save(OUT+'/InvarianceText-Variable.ttf'); print('variable',os.path.getsize(OUT+'/InvarianceText-Variable.ttf'),len(ORDER))
