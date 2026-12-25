"""Translators' choices: how the hard words of Marx and Engels were put into English.

For every work in the archive that has both an English translation and the German original, the paragraphs are aligned
(tools/align.py). Then for each term in the glossary below, every German sentence that uses it is found, the matching English
sentence in the aligned paragraph is located, and the rendering the translator chose is read off it. Nothing is guessed: if
none of the known renderings appears in the aligned English, the occurrence is counted as unplaced, and the page says so.

Writes assets/translations/terms.json, read by the page /archive/translation/ (built from build_archive.py)."""
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import align

ROOT = Path(__file__).resolve().parent.parent

# (hosted English path, German Werke path, work id, short title, translator, year of the translation)
WORKS = [
    ('/archive/marx/capital-volume-one/', '/archive/werke/23-000/', 'marx-1867-capital-1', 'Capital, Volume I', 'Samuel Moore and Edward Aveling', 1887),
    ('/archive/marx/capital-volume-two/', '/archive/werke/24-000/', 'marx-1885-capital-2', 'Capital, Volume II', 'Ernest Untermann', 1907),
    ('/archive/marx/capital-volume-three/', '/archive/werke/25-000/', 'marx-1894-capital-3', 'Capital, Volume III', 'Ernest Untermann', 1909),
    ('/archive/marx/communist-manifesto/', '/archive/werke/04-459/', 'marx-engels-1848-manifesto', 'The Communist Manifesto', 'Samuel Moore', 1888),
    ('/archive/marx/eighteenth-brumaire/', '/archive/werke/08-111/', 'marx-1852-eighteenth-brumaire', 'The Eighteenth Brumaire', 'Daniel De Leon', 1898),
    ('/archive/marx/critique-of-the-gotha-programme/', '/archive/werke/19-013/', 'marx-1875-gotha', 'Critique of the Gotha Programme', 'TIA archive', 2026),
    ('/archive/engels/condition-of-the-working-class/', '/archive/werke/02-229/', 'engels-1845-condition-working-class', 'The Condition of the Working Class', 'Florence Kelley Wischnewetzky', 1887),
    ('/archive/engels/anti-duhring/', '/archive/werke/20-001/', 'engels-1878-landmarks-anti-duhring', 'Anti-Dühring (selections)', 'Austin Lewis', 1907),
    ('/archive/engels/socialism-utopian-and-scientific/', '/archive/werke/19-177/', 'engels-1880-socialism-utopian-scientific', 'Socialism: Utopian and Scientific', 'Edward Aveling', 1892),
    ('/archive/engels/origin-of-the-family/', '/archive/werke/21-025/', 'engels-1884-origin-family', 'The Origin of the Family', 'Ernest Untermann', 1902),
    ('/archive/engels/ludwig-feuerbach/', '/archive/werke/21-259/', 'engels-1886-feuerbach', 'Ludwig Feuerbach', 'Austin Lewis', 1903),
    ('/archive/marx/demands-of-the-communist-party-in-germany/', '/archive/werke/05-003/', 'marx-engels-1848-demands', 'Demands of the Communist Party', "Einde O'Callaghan", 2014),
]

# later translations of the same works, cut out of the Collected Works volumes in the archive:
# (volume page, first paragraph, end paragraph, German Werke path, work id, title, label)
MECW = '/archive/marx/collected-works-{}/'
WORKS2 = [
    (MECW.format(11), 'p306', 'p606', '/archive/werke/08-111/', 'marx-1852-eighteenth-brumaire', 'The Eighteenth Brumaire', 'Collected Works, vol. 11'),
    (MECW.format(24), 'p602', 'p770', '/archive/werke/19-013/', 'marx-1875-gotha', 'Critique of the Gotha Programme', 'Collected Works, vol. 24'),
    (MECW.format(25), 'p55', 'p1345', '/archive/werke/20-001/', 'engels-1878-landmarks-anti-duhring', 'Anti-Dühring', 'Collected Works, vol. 25'),
    (MECW.format(26), 'p736', 'p1293', '/archive/werke/21-025/', 'engels-1884-origin-family', 'The Origin of the Family', 'Collected Works, vol. 26'),
    (MECW.format(36), None, None, '/archive/werke/24-000/', 'marx-1885-capital-2', 'Capital, Volume II', 'Collected Works, vol. 36'),
    (MECW.format(37), None, None, '/archive/werke/25-000/', 'marx-1894-capital-3', 'Capital, Volume III', 'Collected Works, vol. 37'),
]
MIN_AGREE = 0.6   # works aligned worse than this are left out of the counts

# term: (German pattern, note, [(rendering label, English pattern)])
W = r'\w*'
TERMS = [
    ('Aufhebung', r'\b[Aa]ufheb' + W + r'|\b[Aa]ufgehoben' + W + r'|\baufzuheben\b',
     'Hegel\'s word for a change that cancels, keeps and lifts up at once. English has no single word for it.',
     [('abolish / abolition', r'\babolish' + W + r'|\babolition\b'), ('supersede', r'\bsupersed' + W + r'|\bsupersession\b'), ('transcend', r'\btranscend' + W),
      ('sublate', r'\bsublat' + W), ('annul', r'\bannul' + W), ('suspend', r'\bsuspen' + W), ('cancel', r'\bcancel' + W), ('do away with', r'\bdo(?:ne|es|ing)? away with\b|\bdid away with\b'),
      ('put an end to', r'\bput an end to\b'), ('remove', r'\bremov' + W), ('neutralise', r'\bneutrali[sz]' + W), ('set aside', r'\bset aside\b')]),
    ('bürgerliche Gesellschaft', r'\bbürgerliche[nmrs]? Gesellschaft\b',
     'The same two words mean "civil society" in Hegel and "bourgeois society" in Marx. Translators have to choose.',
     [('bourgeois society', r'\bbourgeois society\b'), ('civil society', r'\bcivil society\b'), ('middle-class society', r'\bmiddle[- ]class society\b'), ('modern society', r'\bmodern society\b')]),
    ('Kleinbürger', r'\b[Kk]leinbürger' + W, 'The small owners between capital and labour: shopkeepers, master craftsmen, small farmers.',
     [('petty bourgeois', r'\bpett[yi]-?\s?bourgeois' + W), ('small bourgeois', r'\bsmall bourgeois' + W), ('lower middle class', r'\blower middle[- ]class' + W),
      ('small tradesman', r'\bsmall trades(?:man|men|people)\b'), ('small middle class', r'\bsmall middle[- ]class\b')]),
    ('Lumpenproletariat', r'\bLumpenproletariat' + W, 'The déclassé poor outside regular work.',
     [('lumpenproletariat', r'\blumpen-?\s?proletariat' + W), ('slum proletariat', r'\bslum[- ]proletariat\b'), ('dangerous class', r'\bdangerous class' + W), ('rabble', r'\brabble\b'),
      ('ragged proletariat', r'\bragged proletariat\b'), ('scum', r'\bscum\b')]),
    ('Arbeitskraft', r'\bArbeitskr[aä]ft' + W, 'What the worker sells: not labour, but the capacity to labour. The distinction is the whole theory of surplus value.',
     [('labour-power', r'\blabou?r-power\b'), ('labour power', r'\blabou?r power\b'), ('working power', r'\bworking[- ]power\b'), ('power of labour', r'\bpower of labou?r\b'),
      ('labour force', r'\blabou?r[- ]force\b'), ('hands / workers', r'\bhands\b|\bworkers\b|\blabourers\b')]),
    ('Verwertung', r'\b(?:Selbst)?[Vv]erwert' + W, 'Capital making more of itself: value increasing its own value.',
     [('self-expansion', r'\bself-expan' + W), ('expansion of value', r'\bexpansion of (?:its )?value\b'), ('valorisation', r'\bvalori[sz]' + W), ('realisation', r'\breali[sz]' + W),
      ('increase of value', r'\bincrease (?:of|in) value\b'), ('utilisation', r'\butili[sz]' + W), ('creation of value', r'\bcreat\w* (?:of )?(?:surplus[- ])?value\b'), ('expand', r'\bexpan' + W)]),
    ('Mehrwert', r'\bMehrwert' + W, 'Value produced by the worker beyond the value of his labour-power.',
     [('surplus-value', r'\bsurplus-value\b'), ('surplus value', r'\bsurplus value\b'), ('surplus', r'\bsurplus\b')]),
    ('Gebrauchswert', r'\bGebrauchswert' + W, 'The usefulness of a thing, what it is good for, as against what it will fetch.', [('use-value', r'\buse-values?\b'), ('use value', r'\buse values?\b'), ('value in use', r'\bvalues? in use\b'), ('utility', r'\butilit' + W)]),
    ('Tauschwert', r'\bTauschwert' + W, 'What a thing exchanges for: the form in which value shows itself.', [('exchange-value', r'\bexchange-values?\b'), ('exchange value', r'\bexchange values?\b'), ('value in exchange', r'\bvalues? in exchange\b')]),
    ('Wertform', r'\bWertform' + W, 'The form value takes when it appears: as an amount of another commodity, and finally as money.',
     [('form of value', r'\bforms? of value\b'), ('value-form', r'\bvalue-forms?\b'), ('value form', r'\bvalue forms?\b')]),
    ('Fetischcharakter', r'\bFetisch' + W, 'Things made by people appearing to rule them.', [('fetishism', r'\bfetishism\b'), ('fetish', r'\bfetish\b|\bfetishes\b'), ('fetish character', r'\bfetish[- ]character\b'), ('mystical character', r'\bmystical character\b')]),
    ('Produktionsweise', r'\bProduktionsweise' + W, 'The way a society produces, taken as a whole: forces and relations together.',
     [('mode of production', r'\bmodes? of production\b'), ('method of production', r'\bmethods? of production\b'), ('system of production', r'\bsystems? of production\b'),
      ('manner of production', r'\bmanner of production\b'), ('form of production', r'\bforms? of production\b'), ('production', r'\bproduction\b')]),
    ('Produktivkräfte', r'\bProduktivkr[aä]ft' + W, 'In the plural, the forces of production of a whole society; in the singular, Produktivkraft der Arbeit, usually the productivity of labour. Translators had to tell the two apart, and did not always agree.',
     [('productive forces', r'\bproductive forces\b'), ('forces of production', r'\bforces of production\b'), ('productive powers', r'\bproductive powers?\b'), ('powers of production', r'\bpowers? of production\b'),
      ('productiveness', r'\bproductiveness\b'), ('productivity', r'\bproductivity\b')]),
    ('Produktionsverhältnisse', r'\bProduktionsverhältniss' + W, 'The relations people enter into to produce: who owns, who works, who takes the product. Older translations often say "conditions", which loses the point that these are relations between people.',
     [('relations of production', r'\brelations? of production\b'), ('conditions of production', r'\bconditions? of production\b'), ('production relations', r'\bproduction relations\b'),
      ('relations in production', r'\brelations in production\b')]),
    ('ursprüngliche Akkumulation', r'\bursprüngliche[nmrs]? Akkumulation\b', 'Marx\'s ironic name for how capital first got its start: enclosure, conquest, slavery and plunder.',
     [('primitive accumulation', r'\bprimitive accumulation\b'), ('original accumulation', r'\boriginal accumulation\b'), ('primary accumulation', r'\bprimary accumulation\b'), ('previous accumulation', r'\bprevious accumulation\b')]),
    ('Lohnarbeit', r'\bLohnarbeit(?!er)' + W, 'Work done for a wage, the defining relation of capitalism.', [('wage-labour', r'\bwage[- ]labou?r\b'), ('wage-work', r'\bwage[- ]work\b'), ('hired labour', r'\bhired labou?r\b'), ('wage system', r'\bwages? system\b'), ('wage-slavery', r'\bwage[- ]slavery\b')]),
    ('Klassenkampf', r'\bKlassenk[aä]mpf' + W, 'Rendered the same way by almost everyone: some words cross over whole.',
     [('class struggle', r'\bclass[- ]struggles?\b'), ('struggle of classes', r'\bstruggles? (?:of|between) (?:the )?classes\b'), ('class war', r'\bclass[- ]war' + W), ('class conflict', r'\bclass[- ]conflicts?\b'), ('class fight', r'\bclass[- ]fights?\b')]),
    ('Gemeinwesen', r'\bGemeinwes' + W, 'Engels proposed it in 1875 as the word for what replaces the state; it has no exact English twin.',
     [('community', r'\bcommunit' + W), ('commonwealth', r'\bcommonwealth\b'), ('commune', r'\bcommunes?\b'), ('polity', r'\bpolit(?:y|ies)\b'), ('body politic', r'\bbody politic\b'), ('state', r'\bstates?\b')]),
    ('Elend', r'\bElend' + W, 'Misery, poverty, wretchedness: the word carries both destitution and degradation.', [('misery', r'\bmiser' + W), ('wretchedness', r'\bwretched' + W), ('poverty', r'\bpovert' + W), ('distress', r'\bdistress' + W), ('want', r'\bwant\b'), ('destitution', r'\bdestitut' + W)]),
    ('Absterben (des Staates)', r'\b[Aa]bsterb' + W + r'|\babzusterben\b|\babgestorben\b|\bstirbt\b[^.]{0,60}\bab\b',
     'Engels on the state after the revolution: it is not abolished, it dies out.', [('wither away', r'\bwither' + W), ('die out', r'\bdi(?:e|es|ed|ing) out\b'), ('die away', r'\bdi(?:e|es|ed|ing) away\b'),
                                                                                      ('dies of itself', r'\bdies? of itself\b'), ('fall asleep', r'\bfalls? asleep\b'), ('disappear', r'\bdisappear' + W)]),
    ('Aneignung', r'\b[Aa]neign' + W + r'|\bangeeignet' + W, 'Making something one\'s own: of nature by labour, of others\' labour by capital.', [('appropriation', r'\bappropriat' + W), ('acquisition', r'\bacqui' + W), ('seizure', r'\bseiz' + W), ('taking possession', r'\btak\w* possession\b')]),
    ('Genossenschaft', r'\bGenossenschaft' + W, 'A co-operative, or a fellowship of equals.', [('co-operative', r'\bco-?operati' + W), ('association', r'\bassociat' + W), ('co-operation', r'\bco-?operation\b'), ('society', r'\bsociet' + W)]),
    ('Entfremdung', r'\b[Ee]ntfremd' + W + r'|\b[Ee]ntäußer' + W, 'Labour and its product becoming alien to the worker.',
     [('alienation', r'\balienat' + W), ('estrangement', r'\bestrang' + W), ('externalisation', r'\bexternali[sz]' + W), ('divestment', r'\bdivest' + W)]),
    ('Bourgeois / Bürger', r'\bBürger(?!lich|krieg|tum|schaft)\w*|\bBürgertum' + W,
     'Bürger is both "citizen" and "bourgeois"; Bürgertum both "the bourgeoisie" and "the middle class".',
     [('bourgeois / bourgeoisie', r'\bbourgeois' + W), ('citizen', r'\bcitizen' + W), ('middle class', r'\bmiddle[- ]class' + W), ('burgher', r'\bburgher' + W), ('townsman', r'\btowns(?:man|men|people)\b')]),
]

SENT = re.compile(r'(?<=[.!?;:])\s+(?=[„"“«(A-ZÄÖÜ0-9])')


def sentences(t):
    return [s for s in SENT.split(t) if s.strip()]


def _key(en, de):
    h = hashlib.sha1()
    for _, t in en + de:
        h.update(t.encode('utf-8', 'ignore'))
    return h.hexdigest()[:16]


def build(log=print):
    cache_p = ROOT / 'assets' / 'translations' / 'align-cache.json'
    cache_p.parent.mkdir(parents=True, exist_ok=True)
    cache = json.loads(cache_p.read_text()) if cache_p.exists() else {}
    terms = {t[0]: {'de': t[0], 'note': t[2], 'renderings': [r for r, _ in t[3]], 'by': defaultdict(Counter), 'unplaced': Counter(), 'n': Counter(), 'ex': [], 'par': defaultdict(dict)} for t in TERMS}
    rx = [(t[0], re.compile(t[1]), [(r, re.compile(p, re.I)) for r, p in t[3]]) for t in TERMS]
    works_out = []
    jobs = [(en_p, None, None, de_p, wid, title, tr, year) for en_p, de_p, wid, title, tr, year in WORKS]
    jobs += [(v, a0, a1, de_p, wid, title, lab, None) for v, a0, a1, de_p, wid, title, lab in WORKS2]
    for en_p, a0, a1, de_p, wid, title, tr, year in jobs:
        en, de = align.paragraphs(en_p, a0, a1), align.paragraphs(de_p)
        if not en or not de:
            log(f'  translations: skipped {title} (pages missing)')
            continue
        k = _key(en, de)
        ck = wid + '|' + tr
        if cache.get(ck, {}).get('key') == k:
            path = cache[ck]['path']
        else:
            path = align.align_work(en, de)
            cache[ck] = {'key': k, 'path': path}
        q, nq = align.quality(en, de, path)
        works_out.append({'id': wid, 'title': title, 'translator': tr, 'year': year, 'en': en_p, 'de': de_p, 'pairs': sum(1 for I, J in path if I and J), 'agree': round(q, 3), 'used': q >= MIN_AGREE})
        if q < MIN_AGREE:
            log(f'  translations: {title} ({tr}) left out, alignment too uncertain ({q:.0%})')
            continue
        for I, J in path:
            if not I or not J:
                continue
            de_txt = ' '.join(de[j][1] for j in J)
            en_s = [s for i in I for s in sentences(en[i][1])]
            de_s = sentences(de_txt)
            if not en_s or not de_s:
                continue
            # sentence alignment inside the paragraph pair, so each German sentence is read against its own English
            if not any(dre.search(de_txt) for _, dre, _ in rx):
                continue
            if len(de_s) == 1 and len(en_s) == 1:
                sp = [([0], [0])]
            else:
                sp = align.align([(str(i), x) for i, x in enumerate(en_s)], [(str(j), x) for j, x in enumerate(de_s)], band=max(len(en_s), len(de_s)))
            for EI, DJ in sp:
                if not EI or not DJ:
                    continue
                ds = ' '.join(de_s[j] for j in DJ)
                es = ' '.join(en_s[i] for i in EI)
                for name, dre, rens in rx:
                    m = dre.search(ds)
                    if not m:
                        continue
                    T = terms[name]
                    T['n'][tr] += 1
                    hit = None
                    for r, rre in rens:
                        mm = rre.search(es)
                        if mm and (hit is None or mm.start() < hit[2][0]):
                            hit = (r, rre, mm.span())
                    if hit is None:
                        T['unplaced'][tr] += 1
                        continue
                    r, _, span = hit
                    T['by'][tr][r] += 1
                    if len(es) < 520 and len(ds) < 520:
                        T['par'][(wid, ds)][tr] = {'en': es, 'em': list(span), 'r': r, 'ep': en_p + '#' + en[I[0]][0], 'dp': de_p + '#' + de[J[0]][0], 'dm': list(m.span()), 'wt': title}
                    if len(es) < 420 and len(ds) < 460:
                        T['ex'].append({'tr': tr, 'w': wid, 'wt': title, 'r': r, 'de': ds, 'dm': list(m.span()), 'en': es, 'em': list(span),
                                        'dp': de_p + '#' + de[J[0]][0], 'ep': en_p + '#' + en[I[0]][0]})
    cache_p.write_text(json.dumps(cache, separators=(',', ':')))
    out = []
    for t in TERMS:
        T = terms[t[0]]
        total = sum(T['n'].values())
        if total < 3:
            continue
        # keep up to three examples per translator per rendering, preferring short ones
        ex, seen = [], Counter()
        for e in sorted(T['ex'], key=lambda e: len(e['de']) + len(e['en'])):
            kk = (e['tr'], e['r'])
            if seen[kk] < 3:
                ex.append(e); seen[kk] += 1
        # the same German sentence in two translations: differing renderings first
        par = []
        for (wid, ds), v in T['par'].items():
            if len(v) < 2:
                continue
            first = next(iter(v.values()))
            par.append({'w': wid, 'wt': first['wt'], 'de': ds, 'dm': first['dm'], 'dp': first['dp'], 'v': [dict(tr=k, **{x: y for x, y in e.items() if x in ('en', 'em', 'r', 'ep')}) for k, e in v.items()]})
        par.sort(key=lambda p: (len({x['r'] for x in p['v']}) == 1, len(p['de'])))
        out.append({'de': T['de'], 'note': T['note'], 'renderings': T['renderings'], 'total': total, 'par': par[:6],
                    'by': {tr: dict(c) for tr, c in T['by'].items()}, 'unplaced': dict(T['unplaced']), 'n': dict(T['n']), 'ex': ex})
    data = {'works': works_out, 'terms': out}
    (ROOT / 'assets' / 'translations' / 'terms.json').write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    log(f'  translations: {len(works_out)} works, {len(out)} terms, {sum(t["total"] for t in out):,} occurrences')
    return data


if __name__ == '__main__':
    build()


# ---------------------------------------------------------------- the page: /archive/translation/
PAL = ['#FF2A2A', '#F2C14E', '#4DA3FF', '#34CFB0', '#B48CFF', '#FF9F43', '#FF4FA3', '#9CE37D', '#8A93B8', '#C9824A', '#7FE3FF', '#EDE6DC']
MIN_PLACED = 8

CSS = """
.tr-wrap { max-width: 1180px; }
.tr-stats { display: flex; flex-wrap: wrap; gap: 10px 28px; margin: 18px 0 8px; font: 13px var(--mono); color: #CFC6BD; }
.tr-stats b { color: #FFFFFF; font-size: 22px; display: block; }
.tr-ix { display: grid; grid-template-columns: repeat(auto-fill, minmax(190px, 1fr)); gap: 8px; margin: 26px 0 10px; }
@media (max-width: 760px) { .tr-wrap table, main table { display: block; max-width: 100%; overflow-x: auto; } }
.tr-ix a { min-width: 0; overflow-wrap: anywhere; display: flex; justify-content: space-between; gap: 8px; padding: 10px 12px; border: 1px solid #2A2A2A; background: #0A0A0A; color: #EDE6DC; font: 14px var(--serif); text-decoration: none; }
.tr-ix a:hover { border-color: #FF2A2A; color: #FFFFFF; }
.tr-ix a span { font: 11px var(--mono); color: #8A817A; align-self: center; }
.tr-term { padding: 34px 0 10px; border-top: 1px solid #222; scroll-margin-top: 20px; }
.dk-main .tr-term h2, .tr-term h2 { font: 700 clamp(30px, 3.4vw, 48px)/1.05 var(--display, inherit) !important; margin: 0 0 10px !important; color: #FFFFFF; letter-spacing: 0; }
.tr-note { max-width: 760px; font: 17px/1.55 var(--serif); color: #CFC6BD; margin: 0 0 18px; }
.tr-bar { display: flex; height: 22px; width: 100%; background: #141414; overflow: hidden; }
.tr-bar i { display: block; height: 100%; min-width: 2px; }
.tr-leg { display: flex; flex-wrap: wrap; gap: 4px 16px; margin: 8px 0 18px; font: 12px var(--mono); color: #CFC6BD; }
.tr-leg span::before { content: ""; display: inline-block; width: 10px; height: 10px; margin-right: 6px; vertical-align: -1px; background: var(--c); }
.tr-rows { display: grid; grid-template-columns: minmax(180px, 260px) 1fr minmax(90px, auto); gap: 8px 16px; align-items: center; margin: 0 0 18px; }
.tr-rows .who { font: 14px/1.3 var(--serif); color: #EDE6DC; } .tr-rows .who small { display: block; font: 11px var(--mono); color: #8A817A; margin-top: 2px; }
.tr-rows .n { font: 12px var(--mono); color: #8A817A; text-align: right; }
@media (max-width: 700px) { .tr-rows { grid-template-columns: 1fr; gap: 4px; } .tr-rows .n { text-align: left; margin-bottom: 10px; } }
.tr-par { margin: 8px 0 14px; border: 1px solid #262626; background: #090909; }
.tr-par > p { margin: 0; padding: 12px 16px; font: 16px/1.55 var(--serif); color: #EDE6DC; border-top: 1px solid #1E1E1E; }
.tr-par > p:first-child { border-top: 0; color: #FFFFFF; }
.tr-par > p small { display: block; font: 11px var(--mono); letter-spacing: 0.06em; color: #8A817A; margin-bottom: 4px; }
.tr-par > p small a { color: #8A817A; }
.tr-par mark { background: none; color: inherit; border-bottom: 2px solid var(--c, #FF2A2A); padding: 0 1px; }
.tr-h3 { font: 600 12px var(--mono); letter-spacing: 0.14em; text-transform: uppercase; color: #FF6B5E; margin: 22px 0 10px; }
.tr-more > summary { cursor: pointer; font: 13px var(--mono); color: #CFC6BD; margin: 6px 0 10px; }
.tr-method { max-width: 820px; font: 17px/1.6 var(--serif); color: #DED6CD; }
.tr-method table { width: 100%; border-collapse: collapse; font: 13px/1.4 var(--serif); margin: 12px 0; }
.tr-method th, .tr-method td { text-align: left; padding: 7px 8px; border-top: 1px solid #262626; vertical-align: top; }
.tr-method th { font: 600 11px var(--mono); letter-spacing: 0.08em; color: #FF6B5E; text-transform: uppercase; }
.tr-method td.out { color: #8A817A; }
"""


def _slug(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower().replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue').replace('ß', 'ss')).strip('-')


def _mark(text, span, colour, esc):
    a, b = span
    return esc(text[:a]) + f'<mark style="--c: {colour}">' + esc(text[a:b]) + '</mark>' + esc(text[b:])


def page(B, data=None):
    esc = B.esc
    data = data or json.loads((ROOT / 'assets' / 'translations' / 'terms.json').read_text(encoding='utf-8'))
    works = data['works']
    used = [w for w in works if w['used']]
    who_works = defaultdict(list)
    for w in used:
        who_works[w['translator']].append(w)
    def who(tr):
        ws = who_works.get(tr, [])
        yrs = sorted({w['year'] for w in ws if w['year']})
        sub = ', '.join(w['title'] for w in ws)
        return f'<div class="who">{esc(tr)}{(" (" + ", ".join(map(str, yrs)) + ")") if yrs else ""}<small>{esc(sub)}</small></div>'
    terms = [t for t in data['terms'] if sum(sum(c.values()) for c in t['by'].values()) >= MIN_PLACED]
    placed_all = sum(sum(sum(c.values()) for c in t['by'].values()) for t in terms)
    secs, ix = [], []
    for t in terms:
        tot = Counter()
        for c in t['by'].values():
            tot.update(c)
        order = [r for r, _ in tot.most_common()]
        col = {r: PAL[i % len(PAL)] for i, r in enumerate(order)}
        placed = sum(tot.values())
        sid = _slug(t['de'])
        ix.append(f'<a href="#{sid}" lang="de">{esc(t["de"])}<span>{placed:,}</span></a>')
        bar = lambda c: '<div class="tr-bar" role="img" aria-label="' + esc('; '.join(f'{r}: {n}' for r, n in sorted(c.items(), key=lambda x: -x[1]))) + '">' + ''.join(
            f'<i style="width: {100 * c[r] / max(1, sum(c.values())):.2f}%; background: {col[r]}" title="{esc(r)}: {c[r]}"></i>' for r in order if c.get(r)) + '</div>'
        leg = '<div class="tr-leg">' + ''.join(f'<span style="--c: {col[r]}">{esc(r)} · {tot[r]:,}</span>' for r in order) + '</div>'
        rows = ''.join(f'{who(tr)}{bar(Counter(c))}<div class="n">{sum(c.values()):,} placed{(" · " + str(t["unplaced"].get(tr, 0)) + " not") if t["unplaced"].get(tr) else ""}</div>'
                       for tr, c in sorted(t['by'].items(), key=lambda kv: -sum(kv[1].values())))
        pars = ''
        for p in t.get('par', [])[:3]:
            pars += (f'<div class="tr-par"><p lang="de"><small>{esc(p["wt"])} · <a href="{esc(p["dp"])}">German</a></small>{_mark(p["de"], p["dm"], "#FFFFFF", esc)}</p>' +
                     ''.join(f'<p><small>{esc(v["tr"])} · <a href="{esc(v["ep"])}">read it</a></small>{_mark(v["en"], v["em"], col.get(v["r"], "#FF2A2A"), esc)}</p>' for v in p['v']) + '</div>')
        exs = ''
        for e in t['ex'][:12]:
            exs += (f'<div class="tr-par"><p lang="de"><small>{esc(e["wt"])} · <a href="{esc(e["dp"])}">German</a></small>{_mark(e["de"], e["dm"], "#FFFFFF", esc)}</p>'
                    f'<p><small>{esc(e["tr"])} · {esc(e["r"])} · <a href="{esc(e["ep"])}">read it</a></small>{_mark(e["en"], e["em"], col.get(e["r"], "#FF2A2A"), esc)}</p></div>')
        secs.append(f"""<section class="tr-term" id="{sid}">
  <h2 lang="de">{esc(t['de'])}</h2>
  {f'<p class="tr-note">{esc(t["note"])}</p>' if t['note'] else ''}
  {bar(tot)}{leg}
  <div class="tr-rows">{rows}</div>
  {f'<p class="tr-h3">Two translators, one sentence</p>{pars}' if pars else ''}
  <details class="tr-more"><summary>Examples, translator by translator</summary>{exs}</details>
</section>""")
    left = [w for w in works if not w['used']]
    table = ''.join(f'<tr><td>{esc(w["title"])}</td><td>{esc(w["translator"])}{(", " + str(w["year"])) if w["year"] else ""}</td><td>{w["pairs"]:,}</td>'
                    f'<td class="{"" if w["used"] else "out"}">{w["agree"]:.0%}{"" if w["used"] else ", left out"}</td></tr>' for w in works)
    n_tr = len({w['translator'] for w in used})
    body = f"""<div class="dk-main">
<section class="dk-hero ab-wrap tr-wrap">
  <p class="dk-kick">{B.dm()}Archive · Translators' choices{B.dm()}</p>
  <h1 class="dk-h1">The same German, different English</h1>
  <p class="dk-lede">Most readers meet Marx and Engels in English, and English had to choose. Was <i lang="de">Arbeitskraft</i> labour-power or working power? Is <i lang="de">bürgerliche Gesellschaft</i> civil society or bourgeois society? Here every sentence in which they used one of {len(terms)} hard words is matched to its English, across {len(used)} translations by {n_tr} translators, from 1887 to now.</p>
  <div class="tr-stats"><div><b>{placed_all:,}</b>sentences matched</div><div><b>{len(terms)}</b>German words</div><div><b>{n_tr}</b>translators</div></div>
  <nav class="tr-ix" aria-label="Words">{''.join(ix)}</nav>
</section>
<div class="ab-wrap tr-wrap">
{''.join(secs)}
<section class="tr-term" id="method">
  <h2>How this was done</h2>
  <div class="tr-method">
    <p>For each work that the archive holds both in German (from the Marx-Engels-Werke) and in English, the two texts were lined up paragraph by paragraph, then sentence by sentence, by the lengths of the passages and by the numbers and names that pass through translation unchanged. Footnotes were lined up separately, because editions put them in different places.</p>
    <p>Then every German sentence using one of the words was read against its own English sentence, and the rendering was taken from a list of known translations of that word. Where none of them appears, the sentence counts as not placed: the translator may have used a rare word, rephrased the sentence, or the lines may not have matched. Nothing is filled in by guesswork, and every example links to both texts so you can check it.</p>
    <p>The Collected Works translations are cut from the volumes of the Marx-Engels Collected Works in the archive. Works whose German and English could not be lined up reliably (because one is abridged or rearranged) are left out; the share of matched passages that share their numbers and names is shown for each.</p>
    <table><tr><th>Work</th><th>Translation</th><th>Passages matched</th><th>Agreement</th></tr>{table}</table>
  </div>
</section>
</div>
</div>"""
    out = B.page("Translators' choices · Technical Invariance Authority",
                 'How the hard words of Marx and Engels were put into English: Aufhebung, Arbeitskraft, bürgerliche Gesellschaft and more, matched sentence by sentence across ' + str(len(used)) + ' translations.',
                 '/archive/translation/', body, css=B.ABOUT_CSS + CSS, script=False, active='Archive')
    d = ROOT / 'archive' / 'translation'
    d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(out, encoding='utf-8')
    return len(terms)
