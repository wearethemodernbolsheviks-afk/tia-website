"""Where else the same thing is said: librarian/near/NNN.gz, for the panel next to a text (the last part of assets/pluribus.js).
How it was made, in order (each step leaves its files in /tmp/sem; needs gensim and numpy, and takes about half an hour):
  1_learn.py      a small word2vec model, trained on nothing but the archive, so it knows what these words mean to these writers
  2_sentences.py  every sentence that can stand on its own, and its place by meaning
  3_place.py      the same again with the common words turned down and the paragraph around it mixed in (weights.py)
  4_compare.py    for every sentence, the closest ones by the same writer and by the people he argued with (run it twice: 0 and 1)
  5_pack.py       this: the ones above the cut-off, and the famous lines in pins.txt, which are chosen by hand
Run it again when texts are added: the passages are numbered in order, and near/meta.json says which numbering this belongs to."""
import pickle, json, gzip, hashlib, re, os, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; D = ROOT / 'librarian'; S = np.load('/tmp/sem/S.npy'); C = json.load(open('/tmp/sem/c.json')); n = len(C); W = json.loads((D / 'data/works.json').read_text()); starts = np.array([w['s'] for w in W]); wo = lambda c: W[int(np.searchsorted(starts, c, 'right') - 1)]
O = {}
for p in (0, 1): O.update(pickle.load(open(f'/tmp/sem/out{p}.pkl', 'rb')))
CUT = {'s': .68, 'o': .7}; MOST = {'s': 3, 'o': 3}; G = {}; tot = {'s': 0, 'o': 0}
for ci, d in O.items():
    e = {}
    for k in 'so':
        for sc, off, j in sorted(d.get(k, []), reverse=True):
            if sc < CUT[k]: break
            L = e.setdefault(off, {}).setdefault(k, [])
            if len(L) < MOST[k] and all(q[0] != int(S[j, 0]) for q in L): L.append([int(S[j, 0]), int(S[j, 1]), int(S[j, 2]), round(sc * 100)]); tot[k] += 1
    if e: G.setdefault(ci // 128, {})[ci % 128] = {o: [x.get('s', []), x.get('o', [])] for o, x in e.items()}
# the ones chosen by hand
nm = lambda s: s.replace('’', "'").replace('‘', "'").lower(); T = [nm(c[3]) for c in C]; by = {}
for s in S: by.setdefault(int(s[0]), []).append((int(s[1]), int(s[2])))
def sentence(ci, at):
    t = C[ci][3]; a = max([0] + [m.end() for m in re.finditer(r'[.!?][”"’)]?\s+(?=[“"‘(]?[A-Z])', t) if m.end() <= at]); m = re.search(r'[.!?][”"’)]?(?=\s+[“"‘(]?[A-Z]|\s*$)', t[at:]); return a, (at + m.end() if m else len(t)) - a
def find(test, ph):
    p = nm(ph); r = [(i, t.index(p)) for i, t in enumerate(T) if p in t and test(wo(i))]; r.sort(key=lambda x: ('collected-works' in wo(x[0])['path'], x[0])); return r
cur = None; pins = 0
for l in (Path(__file__).parent / 'pins.txt').read_text(encoding='utf-8').splitlines():
    if not l.strip() or l[0] == '#': continue
    if l[0] in '=!':
        au, ph = l[2:].split(' :: '); r = find(lambda w: any(a in w['author'] for a in au.split('|')), ph)
        if not r: sys.exit('not in the archive: ' + l)
        a, ln = sentence(*r[0]); k = 0 if l[0] == '=' else 1
        for ci, off in cur: L = G.setdefault(ci // 128, {}).setdefault(ci % 128, {}).setdefault(off, [[], []])[k]; L[:] = [[r[0][0], a, ln, 300 - len([x for x in L if x[3] > 200])]] + [x for x in L if x[0] != r[0][0]]; pins += 1
    else:
        slug, ph = l.split(' | '); r = find(lambda w: w['path'].endswith('/' + slug + '/'), ph)
        if not r: sys.exit('no such line: ' + l)
        cur = [(r[0][0], sentence(*r[0])[0])]
(D / 'near').mkdir(exist_ok=True); sz = 0
for g in range((n + 127) // 128):
    b = gzip.compress(json.dumps(G.get(g, {}), separators=(',', ':')).encode(), 9, mtime=0); (D / f'near/{g:03d}.gz').write_bytes(b); sz += len(b)
(D / 'near/meta.json').write_text(json.dumps({'for': hashlib.sha256((D / 'data/works.json').read_bytes() + (D / 'data/meta.json').read_bytes()).hexdigest()[:12]}))
print(f'{n} passages, {tot}, {pins} by hand, {sz / 1e6:.1f} MB')
