import json,re,numpy as np,math,time
from collections import Counter
from gensim.models import KeyedVectors
C=json.load(open('/tmp/sem/c.json'));W=json.load(open('/home/claude/tia-website/librarian/data/works.json'));kv=KeyedVectors.load('/tmp/sem/wv.kv')
WORD=re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?",re.U)
toks=lambda t:[x.replace('’',"'") for x in WORD.findall(t.lower())]
V=kv.vectors.astype('float32');V/=np.linalg.norm(V,axis=1,keepdims=True);ix=kv.key_to_index
cnt=np.array([kv.get_vecattr(w,'count') for w in kv.index_to_key],float);p=cnt/cnt.sum();sif=(3e-4/(3e-4+p)).astype('float32')
def emb(t):
    i=[ix[w] for w in t if w in ix]
    if not i: return np.zeros(V.shape[1],'float32')
    return (V[i]*sif[i][:,None]).sum(0)/len(i)
# the same rules as lines() in pluribus.js, plus: no notes, no datelines, no lists
SPL=re.compile(r'(?<=[.!?])["”’)]?\s+(?=[“"‘(]?[A-ZÀ-Ý])')
AB=re.compile(r'\b(Mr|Mrs|Dr|St|Vol|pp?|i\.e|e\.g|l\.c|No|Ch|cf|Cf|ed|op|cit|M|Herr|etc|viz)\. ')
def sents(t):
    t2=AB.sub(lambda m:m.group(0)[:-1]+'\u00a0',t);out=[];a=0;q=0
    cuts=[m.start()+1 if False else m for m in re.finditer(r'(?<=[.!?])[”"’)]?(\s+)(?=[“"‘(]?[A-ZÀ-Ý])',t2)]
    for m in [*cuts,None]:
        b=m.start(1) if m else len(t2);x=t2[a:b];into=q
        for ch in x:
            if ch=='“':q=1
            elif ch=='”':q=0
            elif ch=='"':q=0 if q else 1
        out.append((a,b,x.replace('\u00a0',' '),into));a=m.end() if m else b
    return out
BAD=re.compile(r'collected works|https?:|^(chapter|section|source|from the marx|see |cf|ibid)|\bp\. ?\d|\bvol\. ?\d|<|>|written (on|in)|published (in|for)|first published|printed (according|from)|reproduced|translated|signed:|editors?\b.{0,20}\bnote',re.I)
def ok(x,into):
    if into or re.search(r'\w[\][|·]|[\][|·]\w{1,2}\b|\[\d+\]',x) or re.match(r'[“"‘\']',x) or re.match(r'^[^“"]*[”"]\s*$',x) or BAD.search(x): return 0
    w=WORD.findall(x);n=len(w)
    if n<9 or n>58 or not re.match(r'[A-ZÀ-Ý]',x) or not re.search(r'[.!?][”"’)]?$',x): return 0
    if sum(ch in '£=+|{}\\0123456789' for ch in x)>len(x)*.03 or len(re.findall(r'[“"]',x))%2 and '“' not in x: return 0
    caps=len(re.findall(r'(?<=\s)[A-Z][a-z]{3,}',x))
    if caps>n*.16 or sum(len(y)>3 for y in w)*.6<caps: return 0
    if re.match(r'(But|And|So|This|These|It|He|She|They|Thus|Hence|Such|That|Those|Here|There|Now|Then|However|Therefore|Consequently|Moreover|Furthermore|Nevertheless|In this|On the other|On the contrary|For this|His|Her|Their|Its|The latter|The former|Yet|Or|Nor|Finally|Secondly|Firstly|Thirdly|Again|Similarly|Likewise|Accordingly)\b',x): return .9
    return 1
L=[c[3] for c in C];S=[];E=[];t0=time.time()
for ci,c in enumerate(C):
    for a,b,x,q in sents(c[3]):
        k=ok(x,q)
        if k: S.append((ci,a,b-a,k));E.append(emb(toks(x)))
E=np.array(E,'float32');print(len(S),time.time()-t0)
P=np.array([emb(toks(t)) for t in L],'float32')
mu=E.mean(0);E-=mu;P-=mu
u=np.linalg.svd(E[::37],full_matrices=False)[2][:2];E-=E@u.T@u;P-=P@u.T@u
E/=np.linalg.norm(E,axis=1,keepdims=True)+1e-9;P/=np.linalg.norm(P,axis=1,keepdims=True)+1e-9
np.save('/tmp/sem/E.npy',E.astype('float16'));np.save('/tmp/sem/P.npy',P.astype('float16'));np.save('/tmp/sem/S.npy',np.array([(a,b,c,int(k*10)) for a,b,c,k in S],'int32'))
json.dump({'mu':mu.tolist(),'u':u.tolist()},open('/tmp/sem/mu.json','w'))
