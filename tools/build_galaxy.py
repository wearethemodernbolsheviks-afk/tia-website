"""The galaxy: every substantial paragraph of the English full texts, placed in 3D by what it is about.
Latent semantic analysis (TF-IDF + truncated SVD) gives each paragraph a 64-number meaning vector; t-SNE folds those
into three dimensions so that paragraphs about the same things sit near each other. Run by hand after adding texts:
python3 tools/build_galaxy.py   (about two minutes). Writes assets/galaxy/."""
import sys, re, html, json, time, struct
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_archive as b
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize
from sklearn.cluster import KMeans
from sklearn.manifold import TSNE

OUT = b.ROOT / 'assets' / 'galaxy'
OUT.mkdir(exist_ok=True)
P = re.compile(r'<p id="(p\d+)"[^>]*>(.*?)</p>', re.S)
authors, byslug, works, cats = b.load()
nm = b.nm_load(byslug)
rows = []
for w in works.values():
    if w['kind'] == 'hosted' and w.get('lang', 'en') == 'en':
        a = byslug.get(w['author'], {})
        rows.append((w, a.get('display', ''), w['author'], b.colour_of(w['author'], byslug) if w['author'] in byslug else '#B48CFF'))
seen = {r[0]['id'] for r in rows}
for p in (nm['people'] if nm else []):
    for w in p['works']:
        if w['kind'] == 'hosted' and w.get('path') and w.get('lang', 'en') == 'en' and w['id'] not in seen:
            seen.add(w['id']); rows.append((w, p['name'], p['slug'], b.GROUP_C.get(p['grp']['slug'], '#B48CFF')))
texts, docs, meta = [], [], []
for ti, (w, by, slug, col) in enumerate(sorted(rows, key=lambda r: r[0]['id'])):
    f = b.ROOT / w['path'].strip('/') / 'index.html'
    if not f.exists():
        continue
    h = f.read_text(encoding='utf-8')
    k = len(texts)
    yr = re.match(r'-?\d+', str(w.get('year', '')))
    texts.append([w['title'], by, w['path'], col, int(yr.group(0)) if yr else 0])
    for pid, t in P.findall(h):
        t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t))).strip()
        if 200 <= len(t) and not re.search(r'Gutenberg|Transcriber', t):
            docs.append(t); meta.append((k, int(pid[1:])))
print(len(texts), 'texts,', len(docs), 'paragraphs')
rng = np.random.default_rng(1848)
CAP, PER = 30000, 450   # at most PER paragraphs from any one text, so the 50 MECW volumes don't drown everyone else
by = {}
for i, (k, _) in enumerate(meta):
    by.setdefault(k, []).append(i)
MECW = 4500   # the 50 Collected Works volumes count as one group
mecw = [k for k, t in enumerate(texts) if '/collected-works-' in t[2]]
pool = []
for k, ii in by.items():
    if k not in mecw:
        pool += ii if len(ii) <= PER else list(rng.choice(ii, PER, replace=False))
mi = [i for k in mecw for i in by.get(k, [])]
pool += mi if len(mi) <= MECW else list(rng.choice(mi, MECW, replace=False))
print('mecw volumes', len(mecw), 'non-mecw pool', len(pool) - min(len(mi), MECW))
pool = np.array(sorted(pool))
idx = pool if len(pool) <= CAP else np.sort(rng.choice(pool, CAP, replace=False))
print('max para id', max(p for _, p in meta))
docs = [docs[i] for i in idx]; meta = [meta[i] for i in idx]
t0 = time.time()
tf = TfidfVectorizer(stop_words='english', max_features=16000, min_df=3, max_df=0.4, sublinear_tf=True, token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z\-]{2,}\b")
X = tf.fit_transform(docs)
svd = TruncatedSVD(64, random_state=7)
Z = normalize(svd.fit_transform(X))
print('lsa', round(time.time() - t0, 1), 's')
km = KMeans(22, n_init=4, random_state=7).fit(Z)
terms = np.array(tf.get_feature_names_out())
centres = normalize(km.cluster_centers_) @ svd.components_
labels = []
for c in range(22):
    top = [t for t in terms[np.argsort(-centres[c])][:12]][:4]
    labels.append(' · '.join(top))
Y = TSNE(3, perplexity=40, init='pca', random_state=7, learning_rate='auto', max_iter=750).fit_transform(Z)
Y = (Y - Y.mean(0)) / np.abs(Y).max()
print('tsne', round(time.time() - t0, 1), 's')
cl_pos = [Y[km.labels_ == c].mean(0).round(3).tolist() for c in range(22)]
# points: x y z int16, text u16, para u16, cluster u8 (packed little-endian, 11 bytes)
buf = bytearray()
for (k, p), y, c in zip(meta, Y, km.labels_):
    buf += struct.pack('<hhhHHB', *(int(v * 32000) for v in y), k, p, int(c))
(OUT / 'points.bin').write_bytes(bytes(buf))
# search: vocabulary, idf, projection (int8) and point vectors (int8)
q = lambda M, s: np.clip(np.round(M / s * 127), -127, 127).astype(np.int8)
comp = svd.components_.T                       # vocab x 64
sc = float(np.abs(comp).max())
(OUT / 'proj.bin').write_bytes(q(comp, sc).tobytes())
(OUT / 'vecs.bin').write_bytes(q(Z, 1.0).tobytes())
json.dump({'texts': texts, 'clusters': labels, 'cpos': cl_pos, 'n': len(meta), 'vocab': terms.tolist(), 'idf': [round(float(v), 3) for v in tf.idf_], 'scale': sc, 'dims': 64},
          open(OUT / 'meta.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('done', len(meta))
