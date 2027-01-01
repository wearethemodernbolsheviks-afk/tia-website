import sys,re,json,numpy as np
exec(open('/tmp/sem/sent.py').read().split('L=[c[3]')[0])
STOP=set(w for w in kv.index_to_key[:160]);sif2=sif.copy();sif2=np.minimum(1,3e-5/(p+1e-12))**.5;sif2=sif2.astype('float32')
for w in STOP: sif2[ix[w]]=0
GEN=set('said say says saying thing things way made make great good well must long come came go went give given take taken put know known think thought see seen called call world quite indeed merely simply really matter part end'.split())
for w in GEN:
    if w in ix: sif2[ix[w]]*=.3
def emb(t):
    i=[ix[w] for w in t if w in ix and sif2[ix[w]]>0]
    if not i: return np.zeros(V.shape[1],'float32')
    return (V[i]*sif2[i][:,None]).sum(0)/(len(i)**.5)
def nrm(x): return x/(np.linalg.norm(x,axis=-1,keepdims=True)+1e-9)
