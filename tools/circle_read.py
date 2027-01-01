"""The passages a study circle reads aloud, one for each question in build_circle.TRACKS. Each is cut from the text itself: first words, last words.
`python3 tools/circle_read.py` finds them in the librarian's passages and writes content/circle.json, which build_circle.py uses; it stops if any can't be found."""
import gzip, html, json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
CM, SU, K1, K2, K3 = 'marx/communist-manifesto', 'engels/socialism-utopian-and-scientific', 'marx/capital-volume-one', 'marx/capital-volume-two', 'marx/capital-volume-three'
LZ, SR, IM, JP, GP = 'lafargue/the-right-to-be-lazy', 'lenin/the-state-and-revolution', 'lenin/imperialism-the-highest-stage-of-capitalism', 'luxemburg/junius-pamphlet', 'marx/critique-of-the-gotha-programme'
SP, OL, PC, DP, LT, DS, FU = 'bordiga/seize-power-or-seize-the-factory', 'gorter/open-letter-to-comrade-lenin', 'bordiga/party-and-class', 'bordiga/the-democratic-principle', 'bordiga/the-lyon-theses', 'icp/dialogue-with-stalin', 'icp/the-fundamentals-of-revolutionary-communism'
R = {
 'first': [
  [(CM, 'Our epoch, the epoch of the bourgeoisie', 'Bourgeoisie and Proletariat.'), (CM, 'The bourgeoisie, wherever it has got the upper hand', 'egotistical calculation.'), (CM, 'Constant revolutionising of production', 'relations with his kind.')],
  [(SU, 'Society presented nothing but wrongs', 'pure phantasies.'), (SU, 'Now the owner of the instruments of labor', 'but by the capitalists.'), (SU, 'State interference in social relations becomes', 'It dies out.')],
  [(K1, 'The value of commodities is the very opposite', 'impossible to grasp it.'), (K1, 'Some people might think that if the value', 'labour power.'), (K1, 'It is as clear as noon-day', 'ever was.')],
  [(K1, 'The capitalist maintains his rights as a purchaser', 'force decides.'), (K1, 'Capital is dead labour', 'robs the capitalist.'), (K1, '“If you allow me', 'elements of profit.”')],
  [(LZ, 'A strange delusion possesses', 'his progeny.'), (LZ, 'It must return to its natural instincts', 'leisure and feasting.'), (LZ, 'To force the capitalists to improve their machines', 'as before.')],
  [(SR, 'The state is a product and a manifestation of the irreconcilability', 'antagonisms are irreconcilable.'), (SR, "Marx's idea is that the working class must break up", 'laying hold of it.'), (SR, 'This pamphlet was written in August and September 1917', 'than to write about it.')],
  [(IM, 'It is characteristic of capitalism in general', 'vast proportions.'), (IM, 'Typical of the old capitalism', 'export of capital.'), (IM, '(1) the concentration of production', 'powers is completed.')],
  [(JP, 'Shamed, dishonored, wading in blood', 'all its hideous nakedness.'), (JP, 'Friedrich Engels once said', 'reversion to barbarism.”'), (JP, 'A week before the war broke out', 'smoking battlefield.')]],
 'left': [
  [(GP, 'From this there must now be deducted', 'economic necessity'), (GP, 'In a higher phase of communist society', 'according to his needs!'), (GP, 'Between capitalist and communist society lies', 'dictatorship of the proletariat.')],
  [(SP, 'The factory will be conquered by the working class', 'illusions are dispelled.'), (SP, 'The workers have understood this', 'vain illusions.'), (SP, 'We would not like the working masses to get hold of the idea', 'dangerous illusion.')],
  [(OL, 'For the factories, the workers in the factories', 'the evolutionary period.'), (OL, 'The revolution in Russia was victorious', 'terrible defeat.'), (OL, 'The Russian proletariat had to take roundabout ways', 'straight, clear road.')],
  [(PC, 'The class presupposes the party', 'attain in it.'), (PC, 'However if it is only remembered', 'officers it;'), (PC, 'if the consciousness of human beings is the result', 'only be the exception.')],
  [(DP, 'It is clear that the principle of democracy has no intrinsic virtue', 'minority is wrong.'), (DP, 'Democracy cannot be a principle for us', '«organic centralism».'), (DP, 'The democratic criterion has been for us so far', 'platform for them.')],
  [(LT, 'As far as the central problem of the State is concerned', 'Government”.'), (LT, 'The building of full socialism extended', 'imperialist powers.'), (LT, 'Marx and Lenin’s conception of the party stands', 'by right.')],
  [(DS, 'every system of commodity production is a non-socialist system', 'what we will reaffirm.'), (DS, 'But Stalin wants to prove that in a', 'capitalist abyss.'), (DS, 'The allocation of products on the contrary', 'law of value is buried.')],
  [(FU, 'One cannot therefore detach party from class', 'crust of bread.'), (FU, 'The obvious superiority of the economic system', 'theorised by Marx.'), (FU, 'It is merely a question of revolutionary force', 'party without frontiers.')]],
 'economy': [
  [(K1, 'There it is a definite social relation between men', 'production of commodities.'), (K1, 'Compulsory labour is just as properly', 'products of labour.'), (K1, 'The life-process of society', 'settled plan.')],
  [(K1, 'The circuit C—M—C starts with one commodity', 'mere exchange-value.'), (K1, 'Turn and twist then as we may', 'begets no value.'), (K1, 'The value of labour-power is determined, as in the case', 'incorporated in it.')],
  [(K1, 'that part of capital, represented by labour-power, does', 'variable capital.'), (K1, 'The method of calculating the rate of surplus-value', 'actually created.'), (K1, 'The rate of surplus-value is therefore an exact expression', 'by the capitalist.')],
  [(K1, 'The surplus-value produced by prolongation', 'relative surplus-value.'), (K1, 'Now, however much the use of machinery may increase', 'amount of capital.'), (K1, 'In one, the collective labourer', 'central moving-power.')],
  [(K1, 'It forms a disposable industrial reserve army', 'ready for exploitation.'), (K1, 'Accumulation of wealth at one pole', 'form of capital.'), (K1, 'The overwork of the employed part of the working class', 'dictates of capital.')],
  [(K2, 'Recapitulation: Total annual product', 'our assumption.'), (K2, 'The 1000 v and 1000 s of department I must likewise', 'the product of I'), (K2, 'Under simple reproduction, both of them must be equal', 'which is important.')],
  [(K3, 'The various capitalists, so far as profits are concerned', 'according to his shares.'), (K3, 'Every 100 of any invested capital', 'the same period.'), (K3, 'Consequently the sum of the profits of all spheres', 'sum of its values.')],
  [(K3, 'This progressive tendency of the average rate', 'progressively increasing.'), (K3, 'the same causes, which produce a falling tendency', 'long periods.'), (K3, 'Capitalist production is continually engaged', 'capital itself.')]],
}

def paras(path):
    t = (ROOT / path.strip('/') / 'index.html').read_text(encoding='utf-8'); a = t[t.index('<article'):]; a = a[:a.index('</article>')]
    for m in re.finditer(r'<(?:h[1-4]|p|li|blockquote|div)\b[^>]*\bid="(p\d+)"[^>]*>(.*?)(?=<(?:h[1-4]|p|li|blockquote|div|section|ul|ol|table|figure)\b|$)', a, re.S):
        s = re.sub(r'<(sup|a)\b[^>]*class="[^"]*(?:fn|note)[^"]*"[^>]*>.*?</\1>', '', m[2], flags=re.S); yield m[1], re.sub(r'\s*\[\d+\]', '', re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip())

def main():
    notes = dict(l.rstrip('\n').split('|', 1) for l in open(ROOT / 'content/circle-plain.txt', encoding='utf-8') if '|' in l and l[0] != '#'); P = {}
    D = ROOT / 'librarian/data'; W = json.loads((D / 'works.json').read_text(encoding='utf-8')); n = json.loads((D / 'meta.json').read_text(encoding='utf-8'))['n']
    got = {}; C = lambda i: (got.setdefault(i >> 7, json.loads(gzip.decompress((D / f'c/{i >> 7:03d}.gz').read_bytes()))))[i & 127]
    at = {w['path']: (w['s'], W[k + 1]['s'] if k + 1 < len(W) else n) for k, w in enumerate(W)}; out, bad = {}, 0
    for t, weeks in R.items():
        out[t] = []
        for wi, qs in enumerate(weeks):
            row = []
            for qi, (slug, a, b) in enumerate(qs):
                path = f'/archive/{slug}/'; s, e = at[path]; hit = None
                for i in range(s, e):
                    x = C(i)[3]; k = x.find(a)
                    if k < 0: continue
                    y = x if x.find(b, k) >= 0 or i + 1 >= e else x + ' ' + C(i + 1)[3]; j = y.find(b, k)
                    if j >= 0: z = re.sub(r'\s*\[\d+\]', '', y[k:j + len(b)]); z += '”' * (z.count('“') > z.count('”')); hit = [path + ('#' + C(i)[1] if C(i)[1] else ''), (z if z[0].isupper() or z[0] in '“(' else '… ' + z) + (' …' if z[-1] not in '.!?”»' else '')]; break
                if not hit:
                    bad += 1; print('NOT FOUND', t, wi + 1, a, '|', b)
                    for i in range(s, e):
                        x = C(i)[3]; k = x.find(a)
                        if k >= 0: print('    starts:', x[k:k + 900])
                if hit:   # the paragraph it really starts in (a librarian passage can cover several), and our plain words
                    if path not in P: P[path] = list(paras(path))
                    k = re.sub(r'\s*\[\d+\]', '', a)[:38]; pid = next((i for i, t in P[path] if k in t), None)
                    if pid: hit[0] = path + '#' + pid
                    else: print('no paragraph for', t, wi + 1, qi + 1)
                    hit.append(notes[f'{t}{wi + 1}.{qi + 1}'])
                row.append(hit)
            out[t].append(row)
    if '-v' in sys.argv: print('\n'.join(f'{t}{i + 1}.{j + 1} {len(q[1].split())}w {q[1]}' for t, w in out.items() for i, r in enumerate(w) for j, q in enumerate(r) if q))
    if bad: sys.exit(1)
    (ROOT / 'content/circle.json').write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding='utf-8'); print('circle:', sum(len(r) for w in out.values() for r in w), 'passages')

if __name__ == '__main__': main()
