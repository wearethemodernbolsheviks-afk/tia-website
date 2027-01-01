exec(open('/tmp/sem/q2.py').read())
import time
S=np.load('/tmp/sem/S.npy');P=np.array([emb(toks(c[3])) for c in C],'float32')
E=np.zeros((len(S),V.shape[1]),'float32');wt=np.zeros(len(S),'float32');cw=np.zeros(len(S),'int16')
for i,(ci,a,l,k) in enumerate(S):
    t=toks(C[ci][3][a:a+l]);E[i]=emb(t);c=[w for w in t if w in ix and sif2[ix[w]]>0];cw[i]=len(c)
mu=E.mean(0);E-=mu;P-=P.mean(0);u=np.linalg.svd(E[::37],full_matrices=False)[2][:1];E-=E@u.T@u;P-=P@u.T@u
E=nrm(E);P=nrm(P);X=nrm(.8*E+.45*P[S[:,0]])
np.save('/tmp/sem/X.npy',X.astype('float16'));np.save('/tmp/sem/cw.npy',cw);np.savez('/tmp/sem/mu2.npz',mu=mu,u=u);print('ok',X.shape)
