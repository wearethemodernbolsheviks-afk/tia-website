import pandas as pd, numpy as np
d=pd.read_pickle('icio24.pkl'); I=['A01','A02','A03','B05','B06','B07','B08','B09','C10T12','C13T15','C16','C17_18','C19','C20','C21','C22','C23','C24A','C24B','C25','C26','C27','C28','C29','C301','C302T309','C31T33','D','E','F','G','H49','H50','H51','H52','H53','I','J58T60','J61','J62_63','K','L','M','N','O','P','Q','R','S','T']
rows=[r for r in d.index if r not in('TLS','VA','OUT')]
import re
def split(x):
    for i in sorted(I+['HFCE','NPISH','GGFC','GFCF','INVNT','DPABR'],key=len,reverse=True):
        if x.endswith('_'+i): return x[:-len(i)-1],i
    raise Exception(x)
R0=[split(r) for r in rows]; reg=list(dict.fromkeys(a for a,b in R0)); print(len(reg),[r for r in reg if len(r)!=3 or r in('MX1','MX2','CN1','CN2','ROW')])
own=[r for r in reg if len(r)==3 and '_' not in r and r not in('ROW','MX1','MX2','CN1','CN2')]; 
tot={r:d.loc['OUT',[c for c in d.columns if c!='OUT' and split(c)[0]==r and split(c)[1] in I]].sum() for r in ['CHN','CN1','CN2','MEX','MX1','MX2','ROW']}; print(tot)
g=lambda r:{'MX1':'MEX','MX2':'MEX','CN1':'CHN','CN2':'CHN'}.get(r,r if r in own else 'ROW')
C=own+['ROW']; ni=len(I); pos={(c,i):a*ni+b for a,c in enumerate(C) for b,i in enumerate(I)}; N=len(C)*ni
ri=np.array([pos[g(a),b] for a,b in R0]); V=d.loc[rows].fillna(0); cols=[c for c in V.columns if c!='OUT']; sc=[split(c) for c in cols]; M=np.zeros((N,len(cols))); np.add.at(M,ri,V[cols].values)
Z=np.zeros((N,N)); F={k:np.zeros((N,len(C))) for k in('c','g','i','a')}; cat={'HFCE':'c','NPISH':'c','GGFC':'g','GFCF':'i','INVNT':'i','DPABR':'a'}
for j,(a,b) in enumerate(sc):
    if b in I: Z[:,pos[g(a),b]]+=M[:,j]
    else: F[cat[b]][:,C.index(g(a))]+=M[:,j]
x=Z.sum(1)+sum(f.sum(1) for f in F.values()); va=np.zeros(N); out=np.zeros(N); tls=np.zeros(N)
for j,(a,b) in enumerate(sc):
    if b in I: va[pos[g(a),b]]+=d.loc['VA',cols[j]]; out[pos[g(a),b]]+=d.loc['OUT',cols[j]]; tls[pos[g(a),b]]+=d.loc['TLS',cols[j]]
print('rows vs cols',np.abs(x-out).max(),x.sum()/1e6,va.sum()/1e6,{k:f.sum()/1e6 for k,f in F.items()}); print('neg Z',(Z<0).sum(),'neg F',{k:(f<0).sum() for k,f in F.items()})
np.savez_compressed('base.npz',Z=Z.astype('f4'),Fc=F['c'].astype('f4'),Fg=F['g'].astype('f4'),Fi=(F['i']+F['a']).astype('f4'),x=out,va=va,C=C,I=I)
A=Z/np.where(out>0,out,1); print('coef >1e-5 share',(A>1e-5).mean(),'mass',A[A>1e-5].sum()/A.sum(),'n',(A>1e-5).sum(),(A>1e-4).sum(),A[A>1e-4].sum()/A.sum()); print(sorted(zip(C,va.reshape(-1,ni).sum(1)/1e6),key=lambda t:-t[1])[:8])
