"""assets/mass.json: who wrote each paragraph in the galaxy sample, when, and in what tradition, for assets/mass.js.
The positions themselves come from assets/galaxy/points.bin (tools/build_galaxy.py)."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOPICS = ['Ethics', 'Production', 'The Russian revolution', 'State and government', 'Marx and Engels, letters', 'Philosophy', 'Surplus value', 'Socrates',
          'Religion', 'The world war', 'Price, rent and labour', 'Reason and existence', 'Class', 'Speeches and stories', 'The International', 'Human nature',
          'Nature and the body', 'Work, women and children', 'Value and money', 'Unions and soviets', 'Society', 'The party']
KEYS = 'good production revolution government marx philosophy capital socrates god war price reason class time international man body work value workers society party'.split()

NAMES = {'Bolshevik': 'Bolsheviks', 'Founder': 'Marx and Engels', 'Spartacist': 'Spartacists', 'The stalinist line': 'The Stalinist line', 'Second international': 'Second International',
         'The philosophers': 'Philosophers', 'The anarchists': 'Anarchists', 'The revisionists': 'Revisionists', 'The economists': 'Economists'}


def build(B):
    m = json.loads((ROOT / 'assets/galaxy/meta.json').read_text(encoding='utf-8'))
    assert [c.split(' · ')[0] for c in m['clusters']] == KEYS, 'the galaxy was rebuilt: name its subjects again in tools/build_mass.py'
    cat = json.loads((ROOT / 'archive/catalogue.json').read_text(encoding='utf-8'))
    years = {w['url']: str(w['year']) or (re.findall(r'\d{4}', w.get('sub', '')) or ['0'])[0] for w in cat['works']}   # the volumes of letters carry their dates in the subtitle
    tg = {a['slug']: a['tg'] for a in cat['authors']}
    trads, authors, texts = [], [], []
    def tidy(t):
        t = t.replace('NON-MARXISTS · ', '').replace('&amp;', '&').strip()
        t = t[:1] + t[1:].lower() if t.isupper() else t
        return NAMES.get(t, t)
    for title, who, path, _, year in m['texts']:
        slug = path.split('/')[2]
        t = tidy(tg.get(slug, 'Other'))
        if t not in trads:
            trads.append(t)
        if [who, slug] not in [a[:2] for a in authors]:
            authors.append([who, slug, trads.index(t)])
        y = years.get(path, str(year))
        g = re.search(r'\d+', y)
        y = -int(g.group(0)) if g and 'BC' in y else (int(g.group(0)) if g else 0)
        texts.append([title, [a[:2] for a in authors].index([who, slug]), path, y])
    near = []
    P = m['cpos']
    for i, p in enumerate(P):
        d = sorted((sum((a - b) ** 2 for a, b in zip(p, q)), j) for j, q in enumerate(P) if j != i)
        for _, j in d[:3]:
            if [min(i, j), max(i, j)] not in near:
                near.append([min(i, j), max(i, j)])
    out = {'n': m['n'], 'texts': texts, 'authors': authors, 'trads': trads, 'topics': TOPICS, 'cpos': [[round(x, 3) for x in p] for p in P], 'near': near}
    (ROOT / 'assets/mass.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    return out


if __name__ == '__main__':
    o = build(None)
    print(len(o['texts']), 'texts', len(o['authors']), 'writers', o['trads'])
    print([t for t in o['texts'] if t[3] == 0][:9], sorted(t[3] for t in o['texts'])[:12])
