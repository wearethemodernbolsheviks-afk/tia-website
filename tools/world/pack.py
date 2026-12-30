import numpy as np, json, gzip, struct
b=np.load('base.npz'); L=np.load('lab.npz'); C=[str(c) for c in b['C']]; I=[str(i) for i in b['I']]; nc,ni=len(C),50; N=nc*ni; Z=b['Z'].astype('f8'); x=b['x'].astype('f8'); A=Z/np.where(x>0,x,1); pl=L['pl']
def sparse(M,cover,floor):
    P=[0]; R=[]; V=[]
    for j in range(M.shape[1]):
        c=np.maximum(M[:,j],0); t=c.sum()
        if t<=0: P.append(len(R)); continue
        o=np.argsort(-c); cs=np.cumsum(c[o]); k=max(1,min(np.searchsorted(cs,cover*t)+1,(c>floor*max(t,1e-12)).sum())); s=np.sort(o[:k]); v=c[s]*t/c[s].sum(); R+=s.tolist(); V+=v.tolist(); P.append(len(R))
    return np.array(P,'u4'),np.array(R,'u2'),np.array(V)
def pack(M,cover,floor,n):
    P,R,V=T[n][:3]; scale=M.clip(0).sum(0); V=V/(np.where(x>0,x,1)[T[n][3]] if n=='A' else 1); col=np.repeat(np.arange(M.shape[1]),np.diff(P)); q=np.clip(np.round((np.log(V/scale[col])/np.log(1e-6))*65535),0,65535).astype('u2'); hi=(q>>8).astype('u1'); lo=(q&255).astype('u1'); return P,R,hi,lo,scale.astype('f4')
cfg={'A':(.988,1e-4),'Fc':(.995,5e-5),'Fg':(.995,5e-5),'Fi':(.99,1e-4)}; T={}; full={'A':Z,'Fc':b['Fc'].astype('f8').clip(0),'Fg':b['Fg'].astype('f8').clip(0),'Fi':b['Fi'].astype('f8').clip(0)}
for n,M in full.items(): P,R,V=sparse(M,*cfg[n]); T[n]=[P,R,V,np.repeat(np.arange(M.shape[1]),np.diff(P)),M.sum(0)]
rt=sum(M.sum(1) for M in full.values())
for _ in range(60):
    r=np.zeros(N)
    for P,R,V,c,cs in T.values(): np.add.at(r,R,V)
    f=np.where(r>0,rt/np.where(r>0,r,1),1).clip(.2,5)
    for t in T.values():
        t[2]=t[2]*f[t[1]]; k=np.zeros(len(t[4])); np.add.at(k,t[3],t[2]); t[2]=t[2]*np.where(k>0,t[4]/np.where(k>0,k,1),1)[t[3]]
def sparse2(n): return T[n]
parts=[]; head={'C':C,'I':I,'arr':{}}; off=0
def add(n,a):
    global off
    a=np.ascontiguousarray(a); r=a.tobytes(); r+=b'\0'*(-len(r)%4); head['arr'][n]=[a.dtype.str[1:],len(a.ravel()),off]; parts.append(r); off+=len(r)
for n,M,cv,fl in(('A',A,.988,1e-4),('Fc',b['Fc'].astype('f8'),.995,5e-5),('Fg',b['Fg'].astype('f8'),.995,5e-5),('Fi',b['Fi'].astype('f8'),.99,1e-4)):
    P,R,hi,lo,s=pack(M,cv,fl,n); print(n,len(R)); d=np.diff(R.astype('i4'),prepend=0); d[P[:-1][np.diff(P)>0]]=R[P[:-1][np.diff(P)>0]]; d=d.astype('u2'); add(n+'p',P); add(n+'r1',(d&255).astype('u1')); add(n+'r2',(d>>8).astype('u1')); add(n+'hi',hi); add(n+'lo',lo); add(n+'s',s)
h=np.where(x>0,L['H'].ravel()/np.where(x>0,x,1),0); e=np.where(x>0,L['e'].ravel()/np.where(x>0,x,1),0); p=np.array([[.6+.4*q if i[0] in 'ABC' else q for i in I] for q in pl]); hr=h.reshape(nc,ni)*p; de=hr[C.index('DEU')]; hb=np.where(x>0,np.minimum(np.minimum(hr,de)/p,h.reshape(nc,ni)).ravel(),0)
for n,a in(('h',h),('hb',hb),('e',e),('hh',L['hh']),('jobs',L['W'].sum(1)),('pop',L['pop']),('pl',pl),('avh',L['avh']),('va',b['va'].reshape(nc,ni).sum(1))): add(n,a.astype('f4'))
H=json.dumps(head).encode(); H+=b' '*(-len(H)%4); raw=struct.pack('<I',len(H))+H+b''.join(parts); z=gzip.compress(raw,9,mtime=0); print(len(raw)/1e6,'->',len(z)/1e6,'MB'); open('world.bin.gz','wb').write(z)
# how much does the trimming cost?
o=np.zeros_like(A); P,R,V,c,_=T['A']; o[R,c]=V/np.where(x>0,x,1)[c]; F=np.zeros((N,nc))
for n in('Fc','Fg','Fi'): P,R,V,c,_=T[n]; F[R,c]+=V
A2=o; X=F.copy(); Y=F
for _ in range(45): Y=A2@Y; X+=Y
M2=np.array([(h[:,None]*X)[a*ni:(a+1)*ni].sum(0) for a in range(nc)]); M=np.load('M.npy'); print('hours',M.sum(),M2.sum()); w=np.abs(M2.sum(1)-M.sum(1))/M.sum(1); u=np.abs(M2.sum(0)-M.sum(0))/M.sum(0); print('worst country, worked',C[w.argmax()],w.max(),'median',np.median(w),'used',C[u.argmax()],u.max(),np.median(u)); np.save('M2.npy',M2)
