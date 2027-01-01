import json,gzip,re,sys,time
import numpy as np
from gensim.models import Word2Vec
D='/home/claude/tia-website/librarian/data/'
WORD=re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?",re.U)
W=json.load(open(D+'works.json'));M=json.load(open(D+'meta.json'));n=M['n']
C=[]
for g in range((n+127)//128): C+=json.loads(gzip.open(D+f'c/{g:03d}.gz').read())
json.dump(C,open('/tmp/sem/c.json','w'),ensure_ascii=False)
class S:
    def __iter__(s):
        for c in C:
            w=[x.replace('’',"'") for x in WORD.findall(c[3].lower())]
            for i in range(0,len(w),60): yield w[i:i+60]
t=time.time();m=Word2Vec(S(),vector_size=160,window=8,min_count=8,sg=1,negative=8,sample=1e-4,epochs=4,workers=2,seed=1);print('trained',time.time()-t,len(m.wv))
m.wv.save('/tmp/sem/wv.kv')
for q in('bourgeoisie','proletariat','state','strike','surplus','religion','parliament','machinery','wages'): print(q,[a for a,_ in m.wv.most_similar(q,topn=10)])
