import os,sys
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
part=int(sys.argv[1]);exec(open('/tmp/sem/q2.py').read())
import pickle
S=np.load('/tmp/sem/S.npy');X=np.load('/tmp/sem/X.npy');cw=np.load('/tmp/sem/cw.npy');starts=np.array([w['s'] for w in W]);wof=np.searchsorted(starts,S[:,0],'right')-1;au=[w['author'] for w in W]
SG=['Karl Marx','Friedrich Engels','Marx and Engels'];grp=lambda a:'M' if a in SG else a;ga=np.array([grp(a) for a in au])[wof]
js=open('/home/claude/tia-website/assets/pluribus.js').read();a=js.index('const AGAINST = {')+len('const AGAINST = ');raw=js[a:js.index('};',a)+1]
AG={k.strip("' "):re.findall(r"'([^']+)'|(\w[\w ]*)",v) for k,v in re.findall(r"('[^']+'|\w+): \[([^\]]*)\]",raw)};AG={grp(k):[x or y for x,y in v] for k,v in AG.items()}
idf=np.log(1+cnt.sum()/cnt/1000);txt=lambda i:C[S[i,0]][3][S[i,1]:S[i,1]+S[i,2]]
hd=np.array([bool(re.search(r'minutes|preface|notes?\b|appendi|record of|general council|contents',(c[2] or '').lower())) for c in C]);hl=np.array([bool(re.search(r'letter|to [A-Z]|telegram|speech',(c[2] or ''))) for c in C])
pen=((S[:,3]/10)*np.where(hl[S[:,0]],.94,1)).astype('float32');cand=(cw>=7)&~hd[S[:,0]]&(S[:,2]>55);src=(cw>=4)
late=np.isin(ga,['Stalin','Mao','Ussr'])
cache={}
def con(i):
    r=cache.get(i)
    if r is None:
        if len(cache)>400000: cache.clear()
        r=cache[i]=frozenset(ix[w] for w in toks(txt(i)) if w in ix and sif2[ix[w]]>.12)
    return r
I=idf.tolist()
def ws(s): return sum(I[k] for k in s)
out={}
groups=sorted(set(ga),key=lambda g:-(ga==g).sum());mine=groups[part::2] if part else groups[0::2]
if part==0: mine=['M']
else: mine=[g for g in groups if g!='M']
def run(si,ci,kind,per,thr):
    Y=X[ci].astype('float32')*pen[ci][:,None];cpos=S[ci,0]
    for b in range(0,len(si),300):
        q=si[b:b+300];sim=X[q].astype('float32')@Y.T;r,c=np.where(sim>thr)
        v=sim[r,c];cut=np.searchsorted(r,np.arange(len(q)+1))
        for k in range(len(q)):
            lo,hi=cut[k],cut[k+1]
            if lo==hi: continue
            i=q[k];cc=c[lo:hi];vv=v[lo:hi];o=np.argsort(-vv)[:26];A=con(i);wa=ws(A)**.5+1e-6;res=[]
            for t in o:
                j=ci[cc[t]]
                if kind=='s' and abs(int(S[j,0])-int(S[i,0]))<3: continue
                B=con(j);ov=A&B
                if len(ov)>.72*min(len(A),len(B)) and len(ov)>4: continue   # the same sentence in another edition
                sc=float(vv[t])+.3*ws(ov)/(wa*(ws(B)**.5+1e-6));res.append((sc,int(j)))
            res.sort(reverse=True)
            if res: out.setdefault(int(S[i,0]),{}).setdefault(kind,[]).extend((round(sc,3),int(S[i,1]),j) for sc,j in res[:3])
        if b%15000==0: print(part,kind,len(si),b,flush=True)
for g in mine:
    me=ga==g;si=np.where(me&src)[0];run(si,np.where(me&cand)[0],'s',0,.56)
    f=AG.get(g);foe=np.isin(np.array(au)[wof],f) if f else ~me&(~late|np.isin(g,['Stalin','Mao','Ussr']))
    run(si,np.where(foe&cand)[0],'o',1,.53);print('done',g,len(si),flush=True)
pickle.dump(out,open(f'/tmp/sem/out{part}.pkl','wb'));print('ALL DONE',part,len(out),flush=True)
