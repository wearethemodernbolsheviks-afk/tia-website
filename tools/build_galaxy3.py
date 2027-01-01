"""Places every passage in space for /archive/galaxy/. Run by hand after tools/near/1_learn.py (which writes /tmp/sem/c.json and the word vectors, wv.kv)
when texts have been added. Needs gensim, umap-learn and scikit-learn; takes about three minutes. The cloud comes out different every time, so look at
the groups again (the words typical of each) and rewrite the names in N before publishing. Then: python3 tools/galaxy_page.py"""
import json,re,numpy as np,time,os
from gensim.models import KeyedVectors
t0=time.time();C=json.load(open('/tmp/sem/c.json'));kv=KeyedVectors.load('/tmp/sem/wv.kv');WORD=re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?",re.U)
V=kv.vectors.astype('float32');V/=np.linalg.norm(V,axis=1,keepdims=True);ix=kv.key_to_index;cnt=np.array([kv.get_vecattr(w,'count') for w in kv.index_to_key],float);p=cnt/cnt.sum();sif=(3e-4/(3e-4+p)).astype('float32')
E=np.zeros((len(C),160),'float32')
for i,c in enumerate(C):
    k=[ix[w] for w in (x.replace('’',"'") for x in WORD.findall(c[3].lower())) if w in ix]
    if k: E[i]=(V[k]*sif[k][:,None]).sum(0)/len(k)
E-=E.mean(0);u=np.linalg.svd(E[::7],full_matrices=False)[2][:2];E-=E@u.T@u;E/=np.linalg.norm(E,axis=1,keepdims=True)+1e-9;np.save('/tmp/sem/PE.npy',E.astype('float16'));print(len(C),round(time.time()-t0),flush=True)
import umap
U=umap.UMAP(n_components=3,n_neighbors=18,min_dist=.28,spread=1.6,metric='euclidean',n_epochs=180,init='pca',low_memory=True,verbose=True,random_state=None).fit_transform(E);np.save('/tmp/sem/U.npy',U);print('umap',round(time.time()-t0),flush=True)
from sklearn.cluster import MiniBatchKMeans
K=MiniBatchKMeans(44,n_init=4,random_state=3,batch_size=8192).fit(np.hstack([E,U/np.abs(U).max()*.8]));np.save('/tmp/sem/K.npy',K.labels_);print('k',round(time.time()-t0))
K=K.labels_;ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
c=np.median(U,0); X=U-c
for _ in range(3): X/=np.sqrt((np.clip(X,*np.percentile(X,[1,99],axis=0))**2).mean(0))**.35   # let a little of the longest axis go
r=np.linalg.norm(X,axis=1); o=np.argsort(r); q=np.empty(len(r)); q[o]=(np.arange(len(r))+.5)/len(r)
n=.42*(r/np.percentile(r,97))+.58*q**(1/2.6); n=np.minimum(n,1.0+.06*np.maximum(0,n-1)); X*=(n/np.maximum(r,1e-9))[:,None]; print(np.abs(X).max())
X=np.clip(X,-1.09,1.09); (X*30000).round().astype('<i2').tofile(ROOT+'/assets/galaxy/pts.bin')
N={0: 'Serve the people', 1: 'Letters, Marx and Engels', 2: 'Rent, wages, profit', 3: 'God', 4: 'Nations and treaties', 5: 'The land', 6: 'Right and wrong', 7: 'Fire, water, air', 8: 'Surplus value', 9: 'Streets and houses', 10: 'War in China', 11: 'The planned economy', 12: 'The ancients', 13: 'The British Empire', 14: 'Being and ideas', 15: 'The International', 16: 'Love and prison', 17: 'Manuscripts', 18: 'Imperialism', 19: 'Class struggle', 20: 'The origin of species', 21: 'Newspapers', 22: 'The working day', 23: 'Hegel in German', 24: 'In French', 25: 'Socrates asks', 26: 'Light, space and time', 28: 'Bolsheviks and Mensheviks', 29: 'Birds and beasts', 30: 'World revolution', 32: 'Battles', 34: '1848', 35: 'Lenin at his desk', 36: '1905 and the Duma', 37: 'Congresses', 38: 'Law and the state', 39: 'Letters in German', 40: 'How societies change', 41: 'Banks and gold', 42: 'The party', 43: 'Lords and peasants'}
S={'Hegel in German': 0.55, 'Letters in German': 0.6, 'In French': 0.6, 'Manuscripts': 0.7, 'Newspapers': 0.75, 'War in China': 0.85, 'Lenin at his desk': 0.8, 'Congresses': 0.75, '1905 and the Duma': 0.85, 'Being and ideas': 0.85, 'Socrates asks': 1.15, 'Light, space and time': 1.25, 'The origin of species': 1.25, 'Fire, water, air': 1.05, 'Birds and beasts': 0.85, 'The ancients': 0.8, 'Imperialism': 1.15, 'The working day': 1.15, 'Surplus value': 1.25, 'Class struggle': 1.35, 'God': 1.2, 'Battles': 1.15, 'The land': 1.1, '1848': 1.15}
P=[]
for k,n in N.items():
    V=X[K==k]; m=np.median(V,0)
    for _ in range(6): d=np.linalg.norm(V-m,axis=1); m=V[d<np.percentile(d,45)].mean(0)
    P.append([n,*[round(float(v),3) for v in m],round(70*S.get(n,1),0)])
P.sort(key=lambda p:-p[4]); json.dump(P,open(ROOT+'/assets/galaxy/places.json','w'),ensure_ascii=False,separators=(',',':')); print(len(P))
W=json.load(open(ROOT+'/librarian/data/works.json'));json.dump([[w['path'],(W[i+1]['s'] if i+1<len(W) else len(C))-w['s']] for i,w in enumerate(W)],open(ROOT+'/assets/galaxy/works.json','w'),separators=(',',':'))
