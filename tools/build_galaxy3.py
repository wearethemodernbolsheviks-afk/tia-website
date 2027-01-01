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
N={0:'Money and things',1:'God',2:'Letters in German',3:'The British Empire',4:'What Marxism is',5:'Socrates asks',6:'Letters, Marx and Engels',7:'Lenin at his desk',8:'Nations and treaties',9:'Revolution in Russia',10:'Mind',11:'1905 and the Duma',12:'The party',13:'Hegel in German',14:'Machines',15:'The working day',16:'Congresses',17:'In French',18:'Imperialism',19:'War in China',20:'Animals, weather, bodies',21:'Crisis and the world market',22:'Nature and science',23:'Newspapers',24:'Battles',25:'The planned economy',26:'Rent, wages, profit',27:'Law and the state',28:'Bolsheviks and Mensheviks',29:'The International',30:'Class struggle',31:'Manuscripts',32:'Surplus value',33:'Being and ideas',34:'The land',35:'Against the philosophers',36:'Banks and gold',38:'How societies change',39:'Capital',40:'1848',42:'Right and wrong',43:'England and Ireland'}
S={'Hegel in German':.55,'Letters in German':.6,'In French':.6,'Manuscripts':.7,'Newspapers':.75,'War in China':.85,'Lenin at his desk':.8,'Congresses':.75,'1905 and the Duma':.85,'Being and ideas':.85,'Socrates asks':1.15,'Nature and science':1.15,'Imperialism':1.15,'Machines':1.1,'The working day':1.15,'Surplus value':1.25,'Class struggle':1.35,'God':1.2,'Mind':1.2,'Battles':1.15,'Capital':1.3,'The land':1.1,'1848':1.15}
P=[]
for k,n in N.items():
    V=X[K==k]; m=np.median(V,0)
    for _ in range(6): d=np.linalg.norm(V-m,axis=1); m=V[d<np.percentile(d,45)].mean(0)
    P.append([n,*[round(float(v),3) for v in m],round(70*S.get(n,1),0)])
P.sort(key=lambda p:-p[4]); json.dump(P,open(ROOT+'/assets/galaxy/places.json','w'),ensure_ascii=False,separators=(',',':')); print(len(P))
W=json.load(open(ROOT+'/librarian/data/works.json'));json.dump([[w['path'],(W[i+1]['s'] if i+1<len(W) else len(C))-w['s']] for i,w in enumerate(W)],open(ROOT+'/assets/galaxy/works.json','w'),separators=(',',':'))
