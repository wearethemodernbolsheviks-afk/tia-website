"""Import Lenin's writings in English, year by year, and single works by Lenin, Bordiga, Stalin and Mao.

Sources, both public repositories: github.com/alicirce/leninature (data/lenin.rda: every page of the Lenin Internet Archive,
which follows the Collected Works of Progress Publishers, as a table of paragraphs) and github.com/lynm3ow/cominternlib
(clean HTML of single works); two more Bordiga texts from github.com/redtexts/texts. Hosted with the rights holders' permission.

Run:  python3 tools/import_left.py <lenin.rda> <cominternlib> <redtexts/texts>     then build_archive.py
It writes content/texts/*.txt, the entries in catalogue.json and others.json, and content/lenin_index.json, which takes every
line of the by-date index of Lenin's works to its place in these volumes. Running it again replaces what it wrote before.
"""
import json, posixpath, re, shutil, sys
from pathlib import Path
from bs4 import BeautifulSoup, NavigableString

ROOT = Path(__file__).resolve().parent.parent; TEXTS = ROOT / 'content' / 'texts'; sys.path.insert(0, str(ROOT / 'tools'))
MON = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec']
MONTH = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
BIG = 200_000                                   # words in one volume before a year is split
OK = ' Hosted with permission.'
clean = lambda s: re.sub(r'\s+', ' ', str(s).replace('\xa0', ' ').replace('\u200b', '')).strip()


def caps(t):
    """A heading: capitals, long ones on up to four lines, which the reader joins again."""
    t = re.sub(r'^["“](.*?)["”]', r'‘\1’', clean(t).upper().replace('ß', 'ẞ')).rstrip(':'); out = ['']
    for w in t.split():
        if len(out[-1]) + len(w) > 74 and len(out) < 4: out.append('')
        out[-1] = (out[-1] + ' ' + w).strip()
    if len(out[-1]) > 78: out[-1] = out[-1][:74].rsplit(' ', 1)[0] + ' …'
    while len(out) > 1 and len(out[-1]) < 24 and out[-2].count(' ') > 3: a, b = out[-2].rsplit(' ', 1); out[-2:] = [a, b + ' ' + out[-1]]
    return '\n\n'.join(out)


def save(tid, head, blocks):
    (TEXTS / f'{tid}.txt').write_text('\n\n'.join(head + [b for b in blocks if b]) + '\n', encoding='utf-8')


# ------------------------------------------------------------------ Lenin, year by year
OWN = {'witbd': 'What Is to Be Done?', 'staterev': 'The State and Revolution', 'imp-hsc': 'Imperialism, the Highest Stage of Capitalism', 'lwc': '“Left-Wing” Communism, an Infantile Disorder',
       'onestep': 'One Step Forward, Two Steps Back', 'tactics': 'Two Tactics of Social-Democracy in the Democratic Revolution', 'prrk': 'The Proletarian Revolution and the Renegade Kautsky',
       'self-det': 'The Right of Nations to Self-Determination', 'ichtci': 'The Impending Catastrophe and How to Combat It'}
PART = {'dcr8': 'The Development of Capitalism in Russia'}
DROP = {'1918/mar/soviets.htm', '1913/apr/rl-acc-capital-article.htm', '1913/apr/rl-acc-capital-notes.htm', '1920/oct/02-abs.htm'}     # introductions and summaries by later editors, not by Lenin
GIVEN = {'1896/apr/19.htm': 'May Day Leaflet', '1917/apr/07.htm': 'The Tasks of the Proletariat in the Present Revolution (The April Theses)', '1917/apr/ap-may.htm': 'Materials Relating to the Revision of the Party Programme', '1901/feb/02.htm': 'The Drafting of 183 Students into the Army',
         '1918/jun/14.htm': 'Decision on the Commissariat for Railways', '1918/jun/02.htm': 'On the Management of Nationalised Enterprises', '1918/jun/07.htm': 'On the Rules of the Socialist Academy', '1918/aug/11c.htm': 'Telegram to the Penza Communists', '1919/mar/guardian.htm': 'Interview with the Manchester Guardian', '1918/mar/28.htm': 'The Immediate Tasks of the Soviet Government, First Draft',
         '1918/mar/01.htm': 'A Painful but Necessary Lesson', '1919/jun/19.htm': 'A Great Beginning', '1919/oct/21.htm': 'Results of Party Week in Moscow and Our Tasks', '1921/mar/25b.htm': 'To the Petrovskoye Industrial Group', '1921/jun/lenin-ecci01-1921.htm': 'Speech to the Executive of the Communist International', '1922/nov/22.htm': 'To the Congress of Soviet Employees',
         '1922/dec/testamnt/autonomy.htm': 'The Question of Nationalities or “Autonomisation”', '1922/dec/testamnt/congress.htm': 'Letter to the Congress', '1922/dec/testamnt/state.htm': 'Granting Legislative Functions to the State Planning Commission',
         '1915/misc/x03.htm': 'Conspectus of Hegel’s Lectures on the Philosophy of History', '1915/misc/x04.htm': 'On Georges Noël’s La logique de Hegel', '1894/friends/index.htm': 'What the “Friends of the People” Are and How They Fight the Social-Democrats'}


def nameless(u, d):
    """A title for a page that has none. Nearly all of these are letters by Krupskaya, printed with Lenin's to his family."""
    if u in GIVEN: return GIVEN[u]
    t = ' '.join(clean(x) for _, x in d['p'][:4]) + ' ' + ' '.join(clean(x) for _, x in d['p'][-5:])
    who = 'Anna' if re.search(r'Dear Anya|^A\.I\.,', t) and 'Maria Alexandrovna and' not in t else 'Maria Ulyanova' if re.search(r'Manyasha|Dear Manya|Manya dear', t) and 'Dear Maria Alex' not in t else 'Lenin’s mother' if re.search(r'Maria Alexandro|Volodya', t) else ''
    if who: return 'Letter from N. K. Krupskaya to ' + {'Anna': 'Anna Yelizarova'}.get(who, who)
    print('  no title:', u, t[:90]); return 'Untitled'


INFO = {}; HAVE = []; PARTS = {}                 # PARTS: how many volumes each year is in already, so that the addresses stay put
SKIP = {'footer', 'toc', 'next', 'updat', 'index', 'box', 'nil'}
ROMAN = {'i': 1, 'v': 5, 'x': 10, 'l': 50}


def roman(s):
    if not s or not re.fullmatch(r'(x{0,4})(ix|iv|v?i{0,3})', s): return None
    n = 0
    for a, b in zip(s, s[1:] + ' '): n += -ROMAN[a] if ROMAN.get(b, 0) > ROMAN[a] else ROMAN[a]
    return n


def natural(name):
    n = name.lower()
    if re.match(r'(pref|intro|fore|00)', n): return (-1, 0, n)
    if re.match(r'(postsc|app|concl|supp|note|epilog)', n): return (900, 0, n)
    m = re.match(r'([a-z]*?)(\d+)', n); r = roman(re.match(r'[ivx]*', n).group())
    if re.match(r'^[ivx]+([^a-z]|$)', n) and r: return (r, int((re.search(r'\d+', n) or [0])[0]), n)
    return (int(m.group(2)), 0, n) if m else (500, 0, n)


def tidy(t):
    t = clean(t); t = re.sub(r'^Vladimir (Ilyich )?Lenin (?=\w)', '', t).replace('all-Russia', 'All-Russia'); t = re.sub(r'^To:\s*', 'Letter to ', t); t = re.sub(r'\b([a-z])\.(?=\s|[A-Z]|$)', lambda m: m.group(1).upper() + '.', t)
    t = re.sub(r'\b(?:[A-Za-z]\.){2,}', lambda m: m.group().upper() if m.group() not in ('i.e.', 'e.g.') else m.group(), t); t = re.sub(r'\b(Ii|Iii|Iv|Vi|Vii|Viii|Ix|Xi|Xii)\b', lambda m: m.group().upper(), t); return t[:1].upper() + t[1:]


COUNT = 'one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split()
def parted(pieces):
    """The parts of one work come with the work's title on every part. Give each the heading it has on its own page, and say what it is part of."""
    g = {}
    for p in pieces: g.setdefault((p[1].rsplit('/', 1)[0], p[6]), []).append(p)
    head = lambda x: re.fullmatch(r'_[^\n]{2,240}_', x) and '_ ' not in x.strip('_') and x != '_Notes_'; new = {}
    for (d, name), L in g.items():
        if len(L) < 2 or re.match(r'(Letter|Telegram|Note |Telephone|To |Marginal|Letters)', name): continue
        lead = {}
        for p in L:
            h = []
            for i, x in enumerate(p[3][1:6]):
                if head(x): h.append((i + 1, x))
                elif h: break
            lead[p[1]] = h
        seen = [x for h in lead.values() for x in {x for _, x in h}]; common = {x for x in seen if seen.count(x) > max(1, len(L) * .4)}
        for p in L:
            h = [(i, x) for i, x in lead[p[1]] if x not in common and not DATE.match(x.strip('_()')) and not re.match(r'_\(?\w+ \d+ \(', x)]
            if not h: continue
            sec = re.fullmatch(r'_(?:Section|Chapter) (\w+)\.?_', h[0][1]); use = h[:2] if sec and len(h) > 1 else h[:1]; t = use[-1][1].strip('_').replace('_', '').strip().rstrip('.'); t = t[1:-1].strip() if re.fullmatch(r'\([^()]*\)', t) else t
            if len(t) > 170: continue
            t = re.sub(r'(?<=[\w”’),] )(Of|The|And|In|For|To|A|An|At|On|By|With|From|Into|As)(?= )', lambda m: m[0].lower(), t); num = sec and str(COUNT.index(sec.group(1).lower()) + 1 if sec.group(1).lower() in COUNT else sec.group(1))
            if re.fullmatch(r'\d+[IVXivx]*', t): t = f'{name}: part {t.lower()}'
            elif sec and 'Chapter' in h[0][1]: t = f'Chapter {num}: {t}' if len(use) > 1 else f'{name}: chapter {num}'
            elif sec: t = f'{num}. {t}' if len(use) > 1 else f'{name}: section {num}'
            elif len(t.split()) < 4 or re.match(r'(Preface|Introduction|Conclusion|Postscript|Source Ref|Notes?\b|Contents|Article)', t): t = f'{name}: {t[0].lower() + t[1:] if re.match(r"(Preface|Introduction|Conclusion|Postscript|Notes|Contents)", t) else t}'
            gone = {i for i, _ in use}; line = p[3][0]; line = line if 'Part of' in line or t.startswith(name) else line[:-1].rstrip('.') + f'. Part of {name}._'
            new[p[1]] = p[:2] + (caps(t), [line] + [x for i, x in enumerate(p[3]) if i and i not in gone]) + p[4:6] + (t,)
    return [new.get(p[1], p) for p in pieces]


PAGES = None                                    # a folder of the pages themselves (crawl of archive/lenin/works), which keep their headings, tables and notes
def body(u, name, main):
    """One piece from its own page: paragraphs, sub-headings, tables, Lenin's footnotes and the editors' notes with their numbers."""
    f = PAGES and PAGES / u
    if not f or not f.is_file(): return None
    from import_mia import blocks
    h = f.read_text(encoding='utf-8', errors='replace'); s = BeautifulSoup(h, 'lxml'); b = s.body or s
    for x in b.find_all(class_=['information', 'infobloc_copyleft', 'footer-backward', 'footer-forward', 'skip']): x.decompose()
    for x in b.find_all(class_='footnote-as-sidebar'):                              # a footnote set into the middle of a paragraph goes back to its place at the foot
        x.extract(); n = x.find('a', href=True); slot = n and next((p for p in b.find_all('p', class_='endnote') if 'moved into the body' in p.get_text() and p.find('a', href=n['href'])), None); x.name = 'p'
        if slot: slot.replace_with(x)
        else: b.append(x)
    for x in b.find_all(['h1', 'h2', 'h3', 'h4']):                                  # what stands over the title: the author's name, the number of the letter, the title
        t = clean(re.sub(r'\[\d+\]', '', x.get_text(' '))); k = re.sub(r'\W', '', t.lower())
        if x.find_previous('p') and len(clean(x.find_previous('p').get_text())) > 90: break
        if not k or re.fullmatch(r'v?i?lenin|vladimirilyichlenin|\d{1,4}[a-z]?', k): x.decompose()
        else: 
            for y in x.find_all('u'): y.unwrap()
    for x in b.find_all('img'):                                                     # tables, sketches and pages of manuscript that the edition gives as pictures
        k = re.sub(r'[^\w.-]|_', '-', posixpath.normpath(posixpath.join(posixpath.dirname(u), x.get('src') or '-'))); f = PAGES.parents[2].parent / 'img' / k
        if x.find_parent(class_='footer') or not f.is_file(): continue
        alt = re.sub(r'[\[\]|_]+', ' ', x.get('alt') or '').strip(); alt = 'Table' if not alt or re.fullmatch(r'[\d-]+(\.\w+)?', alt) else alt; x.name = 'p' if not x.find_parent(['p', 'td', 'a']) else 'span'; x.string = f'[[IMG:{k}|{alt}]]'
    first = next((clean(x.get_text(' ')) for x in b.find_all(['h1', 'h2', 'h3', 'h4']) if clean(x.get_text())), '')
    out = blocks(str(s), name, True, [main, re.sub(r'\s*\[\d+\]', '', first)] if main else [re.sub(r'\s*\[\d+\]', '', first)])
    out = [re.sub(r'(?<=[.!?”"_)])\s+pp?\. \d+(-\d+)?\.?$', '', x) if x.startswith('[') else x for x in out]     # the printed page the note belongs to
    if '_Notes_' in out:                                                                        # the notes in the order of their numbers, each with the paragraphs that go with it
        i = out.index('_Notes_') + 1; g = []
        for x in out[i:]:
            if re.match(r'\[\d+\]', x) or not g: g.append([x])
            else: g[-1].append(x)
        if all(re.match(r'\[\d+\]', y[0]) for y in g): g.sort(key=lambda y: int(re.match(r'\[(\d+)', y[0]).group(1)))
        out[i:] = [x for y in g for x in y]
    return out or None


def lenin(rda):
    import pyreadr
    df = list(pyreadr.read_r(rda).values())[0]; docs = {}
    for u, t, k, x, y in df[['url', 'title', 'text_annotation', 'text', 'year']].itertuples(index=False):
        docs.setdefault(u[6:] if u.startswith('works/') else u, {'t': t if isinstance(t, str) else '', 'y': int(y), 'p': []})['p'].append((k if isinstance(k, str) else '', x))
    bib, at, last = {}, {}, None
    for i, l in enumerate((ROOT / 'content/bibliography/lenin.tsv').read_text(encoding='utf-8').splitlines()):
        c = l.split('\t')
        if len(c) < 3 or l[0] == '#': continue
        u = c[2].lstrip('~'); bib[u] = c[1]; m = re.match(r'(\d{4})/([a-z]{3})/x?(\d*)', u)
        if m and m.group(2) in MON: last = (int(c[0]), MON.index(m.group(2)) + 1, min(31, int(m.group(3) or 0)))
        else: last = (int(c[0]), 13, 0)               # the index gives a year and nothing closer
        at[u] = last; d = u.rsplit('/', 1)[0]
        if not re.fullmatch(r'\d{4}/[a-z]{3}', d): at.setdefault(d, last); bib.setdefault(d, c[1])
    vols = {}
    for u, d in docs.items():
        parts = u.split('/'); y = d['y']; dirn = '/'.join(parts[:-1]); m = re.match(r'\d{4}/([a-z]{3})/(x?)(\d{0,2})(.*?)\.html?$', u); dated = m and m.group(1) in MON
        if u in DROP: continue
        if re.fullmatch(r'[\d\s,.]*', d['t']) and not re.search('[A-Za-z]', bib.get(u, '')) and (dated or u in GIVEN or not dated and '/dec/' in u): d['t'] = nameless(u, d)
        if u.endswith('index.htm') and sum(len(str(x).split()) for _, x in d['p']) < 400: continue
        if dated and len(parts) == 3:
            mo = MON.index(m.group(1)) + 1; day = int(m.group(3) or 0) if not m.group(2) and int(m.group(3) or 0) <= 31 else 0
            key, book, sub, name = (y, mo, day), u, (0, 0, parts[-1]), tidy(bib.get(u) or d['t'] or 'Untitled')
        else:
            if dated: dirn = '/'.join(parts[:3]); 
            dcr = re.match(r'(\d{4})/dcr8(\w+)$', dirn); g = f'{dcr.group(1)}/dcr8' if dcr else dirn
            key = at.get(u) or at.get(dirn) or at.get(f'{y}/devel') or (y, MON.index(m.group(1)) + 1, 0) if dated else at.get(dirn) or at.get(u) or (at.get(f'{y}/devel') if dcr else None) or (y, 13, 0)
            mo, day = key[1], 0; book = g; ch = natural(re.sub(r'\.html?$', '', '/'.join(parts[len(dirn.split('/')):])))
            sub = ((roman(dcr.group(2)) or 9,) + ch) if dcr else ch; main = PART.get('dcr8') if dcr else tidy(bib.get(dirn) or '')
            own = tidy(bib.get(u) or d['t'] or ''); name = own if not main or (own and re.sub(r'\W', '', own.lower()) != re.sub(r'\W', '', main.lower())) else main; d['main'] = main; nm = re.sub(r'\.html?$', '', parts[-1]); c = re.match(r'(?:ch|c)?0*(\d+)(?:s0*(\d+))?$', nm)
            if name == main and not re.search('index', nm): name = main + (f': chapter {c.group(1)}' + (f', section {c.group(2)}' if c.group(2) else '') if c and nm.startswith('c') else f': part {c.group(1)}' if c else f': part {roman(nm)}' if roman(nm) else ': preface' if nm.startswith('pref') else ': postscript' if nm.startswith('post') else '')
        vols.setdefault(y, []).append(((key[1], key[2], str(book), sub), u, d, name or 'Untitled', mo, day, book))
    out, index = [], {}
    for y in sorted(vols):
        L = sorted(vols[y], key=lambda x: (x[0][0], x[0][1], x[0][2], tuple(map(str, [f'{z:05}' if isinstance(z, int) else z for z in x[0][3]])))); pieces, stub = [], set()
        for _, u, d, name, mo, day, book in L:
            own = OWN.get(book.split('/')[-1]) if '/' in book else None; when = (f'{day} ' if day else '') + (MONTH[mo - 1] + ' ' if 1 <= mo <= 12 else '') + str(y)
            if own:
                if book in stub: index[u] = (len(out), None); continue
                stub.add(book); pieces.append((mo, u, caps(own), [f'_Dated {when}. This one is a book, and it has a page of its own in the archive, with its chapters and notes._'], 20, day, own)); continue
            paras, n, notes = [], 0, False; main = d.get('main', '')
            real = body(u, name, main); HAVE.append((u, bool(real)))
            if real: paras, n = real, sum(len(x.split()) for x in real)
            for k, x in ([] if real else d['p']):
                x = clean(x)
                x = clean(x.replace('[PLACEHOLDER]', '').replace('PLACEHOLDER', ''))
                if k in SKIP or not x or x == '*' or x in ('NB',) and len(x) < 2: continue
                if len(x) < 160 and re.search(r'Lenin Works Index|L\.\s?I\.\s?A\. Ind|Lenin Works Archive|Lenin Internet Archive', x): continue
                if re.fullmatch(r'[\d.,%()\s–—-]{1,60}', x) and not re.fullmatch(r'[.\s]*|\d{1,2}\.\s?\d{1,2}\.\s?\d{2,4}|\d{4}', x):
                    if paras and paras[-1].startswith('[Figures from a table: '): paras[-1] = paras[-1][:-1] + ' · ' + x + ']'
                    else: paras.append(f'[Figures from a table: {x}]')
                    continue
                if re.fullmatch(r'(Collected Works Volume \d+ ?)?(Collected Works Table of Contents ?)?(Lenin Works Archive)?', x): continue
                n += len(x.split())
                if k.startswith('pagenote'): x = f'Editors’ note: {x}'
                if re.search(r'—\s?Lenin$', x) and k in ('fst', 'indent', 'inline') and not notes and len(paras) > 1: notes = True; paras.append('_Lenin’s own notes_')
                if notes and not re.match(r'\[\d', x): x = '* ' + x
                paras.append(' ' * 24 + re.sub(r'\.(?=[A-Z])', '. ', x) if re.fullmatch(r'(?:[A-Z]\. ?){2,3}', x) else x)
            if n < 3: continue
            title = name + (f', {day} {MONTH[mo - 1]}' if day and re.match(r'(Letter|Telegram|Note|Telephone|To )', name) and not name.startswith('Notes on') else '')
            line = f'_Dated {when}' + (f'. Part of {main}' if main and main != name else '') + '._'
            pieces.append((mo, u, caps(title), [line] + paras, n, day, name))
        pieces = parted(pieces)
        total = sum(p[4] for p in pieces); k = PARTS.get(str(y)) or max(1, -(-total // BIG)); runs, run, acc = [], [], 0
        for i, p in enumerate(pieces):
            if run and len(runs) < k - 1 and acc >= total / k and p[0] != pieces[i - 1][0]: runs.append(run); run, acc = [], 0
            run.append(p); acc += p[4]
        runs.append(run)
        for r, run in enumerate(runs):
            tid = f'lenin-writings-{y}' + (f'-{r + 1}' if len(runs) > 1 else ''); ms = [p[0] for p in run if p[0] < 13]; loose = len(ms) < len(run)
            span = str(y) if len(runs) == 1 else (f'{MONTH[min(ms) - 1]} to {MONTH[max(ms) - 1]} {y}' if min(ms) < max(ms) else f'{MONTH[ms[0] - 1]} {y}') if ms else f'{y}, without a date'; words = sum(p[4] for p in run)
            pics = {x for p in run for b in p[3] for x in re.findall(r'\[\[IMG:([\w.-]+)', b)}
            if pics:
                d = TEXTS / 'img' / tid; d.mkdir(parents=True, exist_ok=True)
                for x in pics: shutil.copy(PAGES.parents[2].parent / 'img' / x, d / x)
            save(tid, [f'WRITINGS, {span.upper()}', 'by V. I. Lenin', f'_{len(run)} pieces in date order: articles, pamphlets, speeches, letters and telegrams. The English text is the Collected Works, as transcribed by the Lenin Internet Archive._'], [b for p in run for b in [p[2]] + p[3]])
            out.append({'id': tid, 'slug': tid[6:], 'title': f'Writings, {span}', 'subtitle': f'{len(run):,} pieces in date order' + (', the undated ones last' if loose and ms else ''), 'year': str(y), 'kind': 'hosted', 'lang': 'en', 'cols': ['collected-works'],
                        'edition': f'{'What Lenin wrote' if len(runs) > 1 else 'Everything by Lenin'} from {span.replace(', without', ' without')} in the Lenin Internet Archive’s English text, which follows the Collected Works, Progress Publishers, Moscow, 1960–1970. Sub-headings, tables and notes are where the edition has them. Letters by Nadezhda Krupskaya that the edition prints with his are kept in their places.' + OK})
            for p in run: index[p[1]] = (tid, p[2]); INFO[p[1]] = [y, p[0] if p[0] < 13 else 0, p[5], p[6], p[4]]
            print(f'{tid}: {len(run)} pieces, {words:,} words')
    return out, index


# ------------------------------------------------------------------ single works from cominternlib
def inline(el):
    o = []
    for c in el.children:
        if isinstance(c, NavigableString): o.append(str(c)); continue
        if c.name == 'br': o.append(' '); continue
        t = inline(c)
        if c.name in ('i', 'em', 'cite') and t.strip() and '_' not in t: a, b = t[:len(t) - len(t.lstrip())], t[len(t.rstrip()):]; t = f'{a}_{clean(t)}_{b}'
        if c.name == 'sup' and re.fullmatch(r'\s*[\[(]?\d{1,3}[\])]?\s*', c.get_text()): t = f'[{re.search(r"[0-9]+", c.get_text())[0]}]'
        o.append(t)
    return ''.join(o)


def grid(tb):
    """A table as lines of text: cells apart by ¦, with < for a cell that runs on from the left and ^ for one that runs down from above."""
    rows, down = [], {}
    if tb.find('table'): return None
    for r, tr in enumerate(tb.find_all('tr')):
        row, c = {}, 0
        for td in tr.find_all(['td', 'th']):
            while down.get(c, 0) > 0: row[c] = '^'; down[c] -= 1; c += 1
            num = lambda k: max(1, min(40, int(re.sub(r'\D', '', td.get(k) or '') or 1))); w, h = num('colspan'), num('rowspan')
            t = clean(inline(td)).replace('¦', '|'); t = re.sub(r'^[<^]$', '', t); t = '' if t in ('{', '}') else t
            for k in range(w): row[c + k] = t if not k else '<'; down[c + k] = h - 1
            c += w
        while down.get(c, 0) > 0: row[c] = '^'; down[c] -= 1; c += 1
        rows.append(row)
    n = max([max(r) + 1 for r in rows if r] or [0]); rows = [[r.get(c, '') for c in range(n)] for r in rows if any(v not in ('', '<', '^') for v in r.values())]
    keep = [c for c in range(n) if any(r[c] not in ('', '<', '^') for r in rows)]; rows = [[r[c] for c in keep] for r in rows]
    for r in rows:                                                              # a cell that ran on from a column left out has nothing to run on from
        if r and r[0] == '<': r[0] = ''
    if len(keep) < 2 or len(rows) < 2: return None
    return '\n'.join('| ' + ' ¦ '.join(r) for r in rows)


def top(b, nt):
    """The highest level of heading that the work really uses for its parts."""
    lv = [int(h.name[1]) for h in b.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']) if (k := re.sub(r'\W', '', h.get_text().lower())) and k not in nt and nt not in k and k not in NAMES and not DATE.match(clean(h.get_text())) and k not in ('notes', 'footnotes', 'endnotes', 'contents')]
    many = [x for x in lv if lv.count(x) > 1]; return min(many or lv) if lv else 9


NAMES = {'vilenin', 'vladimirilyichlenin', 'vladimirlenin', 'vladimirlenins', 'jvstalin', 'josephstalin', 'amadeobordiga', 'maozedong', 'maotsetung', 'contents', 'tableofcontents'}
DATE = re.compile(r'^[\W]*((\d{1,2}[\s–-]*)?(%s)\w*\.?[\s,–-]*.{0,22}\d{4}|\d{4}|(%s) \d+)\W*$' % (('|'.join(m[:3] for m in MONTH),) * 2))


def page(path, title):
    s = BeautifulSoup(path.read_text(encoding='utf-8', errors='replace'), 'lxml'); b = s.body or s
    for x in b.find_all(['nav', 'script', 'svg', 'style', 'hr', 'form', 'button']): x.decompose()
    for x in b.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
        for y in x.find_all('sup'): y.decompose()
        for y in x.find_all('br'): y.replace_with(' ')
    out, started = [], False; nt = re.sub(r'\W', '', title.lower()); lead = top(b, nt)
    for el in b.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'blockquote', 'li', 'table', 'pre']):
        if el.find_parent(['blockquote', 'li', 'table', 'p', 'pre']): continue
        cls = el.get('class') or []
        if el.name == 'table':
            rows = ['   '.join(clean(c.get_text()) for c in r.find_all(['td', 'th'])) for r in el.find_all('tr')]
            rows = [r for r in rows if r.strip()]
            if rows: out.append('\n'.join('| ' + r for r in rows))
            continue
        t = clean(inline(el))
        if not t: continue
        if re.fullmatch(r'[*\s•_]+', t): out.append('* * *'); continue
        if el.name[0] == 'h':
            t = clean(re.sub(r'\[\d+\]', '', el.get_text())); k = re.sub(r'\W', '', t.lower())
            if not k or k == nt or k in NAMES or (not started and (len(k) > 8 and k in nt or nt in k or el.name == 'h1')): continue
            if k in ('notes', 'footnotes', 'endnotes'): out.append('_Notes_')
            elif k == 'tobecontinued': pass
            elif not started and re.match(r'(Speech|Report|Reply|Joint Plenum|Political Report|Dedicated|A Speech|\(?Verbatim|Prefer?ace to)', t, re.I): out.append(f'_{t}_')
            elif DATE.match(t): started or out.append(f'_{t.strip("() ")}_')
            else: out.append(caps(t) if int(el.name[1]) <= lead or t.isupper() and len(t) > 3 else f'_{t}_')
            continue
        if re.match(r'^[_\s]*(Source|First [Pp]ublished|Written|Transcri\w+|HTML|Publisher|Published|Translated|Translation|Produced|Proofread|Online Version|Delivered|Markup|Copyleft)\b\s*(/\w+)?[^.]{0,25}:', t) and len(t) < 700: continue
        if re.search(r'(?i)marxists\.org|marx2mao|transcription by|html revis|internet archive', t) and len(t) < 400: continue
        if re.match(r'^(Top of the page|Back to|Return to|Last updated|Public Domain:|Next:|Table of Contents)', t): continue
        if not started and len(t) < 60 and (DATE.match(t) or re.sub(r'\W', '', t.lower()) in NAMES): continue
        m = re.match(r'^[\[(](\d{1,3})[\])][).\s]*(?=\S)', t)
        if m: t = f'[{m.group(1)}] ' + t[m.end():]
        if len(t) >= 60: started = True
        out.append(('  ' if el.name == 'blockquote' and len(t) >= 60 else '') + (t if el.name != 'li' else '– ' + t))
    return [x for i, x in enumerate(out) if not i or x != out[i - 1]]


# the party texts already hosted under the Internationalist Communist Party are left as they are
BORDIGA = [('Commentary on the Manuscripts of 1844', 1959, 'Il Programma Comunista, nos. 15–18, 1959.'),
    ('Fragments of an Interview with Amadeo Bordiga', 1970, 'From a filmed interview, date uncertain. Translated by Domenico Sambataro.'),
    ('Immutable Tablets of the Communist Theory of the Party', 1960, 'Il Programma Comunista, no. 5, March 1960. Translated by AnythingForProximity.'),
    ('In Janitzio Death Is Not Scary', 1961, 'Il Programma Comunista, no. 23, December 1961. Translated by Conor Murray.'),
    ('In the Red Light of Sacrifice - Karl Liebknecht Rosa Luxemburg', 1919, 'Il Soviet, 26 January 1919, unsigned.', 'In the Red Light of Sacrifice: Karl Liebknecht, Rosa Luxemburg'),
    ('The 1st of May in Italy', 1922, 'International Press Correspondence, 30 May 1922.'),
    ('The Communist Left in the Third International', 1926, 'Speech at the enlarged executive of the Communist International, 1926.'),
    ('The Meeting of the National Council of the Italian C.G.L. at Verona', 1921, 'International Press Correspondence, 2 December 1921.'),
    ('The Significance of the Socialist Split in Italy', 1922, 'International Press Correspondence, 17 October 1922.'),
    ('The Solution of Bukharin', 1956, 'Chapters 111–113 of Economic and Social Structure of the Russia of Today. Translated by Leon Thalheimer, 2019.'),
    ('Vae Victis Germany', 1960, 'Il Programma Comunista, no. 11, June 1960. Translated by AnythingForProximity.', '“Vae Victis,” Germany!')]
FL = lambda v: f'Works, volume {v}, Foreign Languages Publishing House, Moscow, 1953–1955.'
STALIN = [('Anarchism Or Socialism _', 1906, FL(1), 'Anarchism or Socialism?', 'stalin-1906-anarchism-socialism'), ('Briefly About Disagreements in the Party', 1905, FL(1)), ('The Agrarian Question', 1906, FL(1)),
    ('Marxism and the National Question', 1913, 'Prosveshcheniye, nos. 3–5, March–May 1913.', None, 'stalin-1913-national-question'), ('Report to Comrade Lenin', 1919, FL(4)), ('Our Disagreements', 1921, FL(5)), ('Thirteenth Conference of the R.C.P.(B)', 1924, FL(6), 'Speeches at the Thirteenth Conference of the R.C.P.(B.)'),
    ('On The Death Of Lenin', 1924, 'Pravda, 30 January 1924.', 'On the Death of Lenin'), ('The Foundations of Leninism', 1924, 'Lectures at the Sverdlov University, April–May 1924.', None, 'stalin-1924-foundations'), ('1924_ Trotskyism or Leninism_', 1924, 'Speech, 19 November 1924. Pravda, 26 November 1924.', 'Trotskyism or Leninism?'),
    ('October Revolution & Tactics of the Russian Communists', 1924, 'Preface to On the Road to October, December 1924.', 'The October Revolution and the Tactics of the Russian Communists'), ('The Fourteenth Congress of the C.P.S.U.(B.)', 1925, FL(7), 'Political Report to the Fourteenth Congress'),
    ('Concerning Questions of Leninism', 1926, FL(8), None, 'stalin-1926-questions'), ('The Social-Democratic Deviation in our Party', 1926, FL(8), 'The Social-Democratic Deviation in Our Party'), ('Reply to the Discussion on the Report on _The Social-Democratic Deviation in our Party_', 1926, FL(8), 'Reply to the Discussion on the Social-Democratic Deviation'),
    ('The Seventh Enlarged Plenum of the ECCI', 1926, FL(9), 'Once More on the Social-Democratic Deviation in Our Party'), ('Revolution in China and Tasks of the Comintern', 1927, FL(9), 'The Revolution in China and the Tasks of the Comintern'), ('The Trotskyist Opposition Before and Now', 1927, FL(10)), ('The Fifteenth Congress of the C.P.S.U.(B.)', 1927, FL(10), 'Political Report to the Fifteenth Congress'),
    ('The Work of the April Joint Plenum of the Central Committee and Central Control Commission', 1928, FL(11), 'The Work of the April Joint Plenum'), ('Results of the July Plenum of the C.C., C.P.S.U.(B.)', 1928, FL(11), 'Results of the July Plenum'), ('The Right Danger in the C.P.S.U.(B.)', 1928, FL(11)), ('Industrialisation of the country and the Right Deviation in the C.P.S.U.(B.)', 1928, FL(11), 'Industrialisation of the Country and the Right Deviation'),
    ('The Right Danger in the German Communist Party', 1928, FL(11)), ('The National Question and Leninism', 1929, FL(11)), ('The Right Deviation in the C.P.S.U.(B.)', 1929, FL(12)), ('Concerning Questions of Agrarian Policy in the U.S.S.R', 1929, FL(12), 'Concerning Questions of Agrarian Policy in the USSR'), ('The Tasks of Business Executives', 1931, FL(13)),
    ('The Results of the First Five-Year Plan', 1933, FL(13)), ('On the Draft Constitution of the U.S.S.R', 1936, 'Report of 25 November 1936.', 'On the Draft Constitution of the USSR'), ('Mastering Bolshevism', 1937, 'Moscow, 1937.'), ('Dialectical and Historical Materialism', 1938, 'Written for the Short Course, September 1938.', None, 'stalin-1938-dialectical'),
    ('Report to the Eighteenth Congress of the C.P.S.U.(B.)', 1939, 'Delivered 10 March 1939.', 'Report to the Eighteenth Congress'), ('Marxism and Problems of Linguistics', 1950, 'Pravda, June–August 1950. Foreign Languages Publishing House, Moscow.'), ('Economic Problems of Socialism in the U.S.S.R', 1952, 'Foreign Languages Publishing House, Moscow, 1952.', 'Economic Problems of Socialism in the USSR', 'stalin-1952-economic-problems')]
FP = 'Selected Works, Foreign Languages Press, Peking.'
MAO = [('Analysis of the Classes in Chinese Society', 1926, 'March 1926.'), ('Report on an Investigation of the Peasant Movement in Hunan', 1927, 'March 1927.'), ('On Correcting Mistaken Ideas in the Party', 1929, 'December 1929.'), ('A Single Spark Can Start a Prairie Fire', 1930, '5 January 1930.'), ('Oppose Book Worship', 1930, 'May 1930.'),
    ('Be Concerned With the Well-Being of the Masses, Pay Attention to Methods of Work', 1934, '27 January 1934.'), ('On Practice', 1937, 'July 1937.', None, 'mao-1937-practice'), ('On Contradiction', 1937, 'August 1937.', None, 'mao-1937-contradiction'), ('Combat Liberalism', 1937, '7 September 1937.'), ('On Protracted War', 1938, 'May 1938.'), ('In Memory of Norman Bethune', 1939, '21 December 1939.'),
    ('On New Democracy', 1940, 'January 1940.', None, 'mao-1940-new-democracy'), ('Talks at the Yenan Forum on Literature and Art', 1942, 'May 1942.'), ('Serve the People', 1944, '8 September 1944.'), ('The Foolish Old Man Who Removed the Mountains', 1945, '11 June 1945.'), ("On the People's Democratic Dictatorship", 1949, '30 June 1949.', 'On the People’s Democratic Dictatorship'), ('On the Correct Handling of Contradictions Among the People', 1957, '27 February 1957.')]
LCW = 'From the Collected Works, Progress Publishers.'
LENIN = [('The Heritage We Renounce', 1897, LCW), ('One Step Forward, Two Steps Back', 1904, LCW), ('Two Tactics of Social-Democracy in the Democratic Revolution', 1905, LCW), ('The Three Sources and Three Component Parts of Marxism', 1913, LCW), ('Karl Marx A Brief Biographical Sketch With an Exposition of Marxism', 1914, LCW, 'Karl Marx'), ('The Right of Nations to Self-Determination', 1914, LCW),
    ('The Military Programme of the Proletarian Revolution', 1916, LCW), ('The April Theses', 1917, LCW), ('The Tasks of the Proletariat in Our Revolution', 1917, LCW), ('Lessons of the Revolution', 1917, LCW), ('The Impending Catastrophe and How to Combat It', 1917, LCW), ('The Crisis Has Matured', 1917, LCW), ('The Immediate Tasks of the Soviet Government', 1918, LCW), ('Left-Wing Childishness and the Petty-Bourgeois Mentality', 1918, LCW, '“Left-Wing” Childishness and the Petty-Bourgeois Mentality'),
    ('The Proletarian Revolution and the Renegade Kautsky', 1918, LCW), ('Economics And Politics in the Era of the Dictatorship of the Proletariat', 1919, LCW, 'Economics and Politics in the Era of the Dictatorship of the Proletariat'), ('Once Again On The Trade Unions', 1921, LCW, 'Once Again on the Trade Unions'), ('The Tax in Kind', 1921, LCW), ('Role and Functions of the Trade Unions Under The New Economic Policy', 1922, LCW, 'Role and Functions of the Trade Unions under the New Economic Policy')]


FULL = {'Lenin': 'V. I. Lenin', 'Bordiga': 'Amadeo Bordiga', 'Stalin': 'J. V. Stalin', 'Mao': 'Mao Tse-tung'}


def singles(lib, folder, who, L, extra=''):
    out = []
    for f, y, src, *r in L:
        title = (r[0] if r and r[0] else f); slug = re.sub(r'[^a-z0-9]+', '-', re.sub(r'[’“”\'"]', '', title.lower())).strip('-')[:60].strip('-'); tid = r[1] if len(r) > 1 else f'{who}-{y}-{slug[:36].strip("-")}'
        b = page(lib / folder / f'{f}.htm', title); save(tid, [caps(title), f'by {FULL[folder]}', f'_{src}_'], b); n = sum(len(x.split()) for x in b)
        if n < 400: print('  short:', tid, n)
        out.append({'id': tid, 'slug': slug, 'title': title, 'year': str(y), 'kind': 'hosted', 'lang': 'en', 'whole': True, 'edition': src + (' ' + extra if extra else '') + OK})
    print(folder, len(out), 'works'); return out


def red(lib, f, tid, title, y, src):
    t = (lib / f).read_text(encoding='utf-8'); t = re.sub(r'^---\n.*?\n(\.\.\.|---)\n', '', t, count=1, flags=re.S); b = []; fn = {}
    t = re.sub(r'^\[\^([\w-]+)\]:\s*(.*?)(?=\n\[\^|\n\n(?! )|\Z)', lambda m: fn.setdefault(m.group(1), clean(m.group(2))) and '', t, flags=re.S | re.M); num = {k: i + 1 for i, k in enumerate(fn)}
    t = re.sub(r'\[\^([\w-]+)\]', lambda m: f'[{num.get(m.group(1), "")}]' if m.group(1) in num else '', t)
    for x in re.split(r'\n\s*\n', t):
        q = x.lstrip().startswith('>'); x = clean(re.sub(r'^\s*>\s?', '', x, flags=re.M)); x = re.sub(r'\[([^\]]+)\]\(https?:[^)]*\)', r'\1', x).replace('**', '').replace('\\', '')
        if x: b.append(caps(re.sub(r'\[\d+\]|_', '', x.lstrip('# '))) if x.startswith('#') else x)
    save(tid, [caps(title), 'by Amadeo Bordiga', f'_{src}_'], b + [f'[{num[k]}] {v}' for k, v in fn.items()])
    return {'id': tid, 'slug': re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')[:60].strip('-'), 'title': title, 'year': str(y), 'kind': 'hosted', 'lang': 'en', 'whole': True, 'edition': src + OK}


def main(rda, lib, reds, pages=None):
    global PAGES; PAGES = Path(pages) if pages else None; lib, reds = Path(lib), Path(reds); cf, of = ROOT / 'content/catalogue.json', ROOT / 'content/others.json'; cat, oth = json.loads(cf.read_text(encoding='utf-8')), json.loads(of.read_text(encoding='utf-8'))
    for f in TEXTS.glob('lenin-writings-*.txt'): f.unlink()
    for w in next(a for a in cat['authors'] if a['slug'] == 'lenin')['works']:
        if m := re.match(r'lenin-writings-(\d{4})', w['id']): PARTS[m.group(1)] = PARTS.get(m.group(1), 0) + 1
    vols, index = lenin(rda); A = {a['slug']: a for a in cat['authors']}; P = {p['slug']: p for p in oth['people']}

    def put(a, new, drop=()):
        ids, titles = {w['id'] for w in new}, {re.sub(r'\W', '', w['title'].lower()) for w in new}
        a['works'] = [w for w in a['works'] if w['id'] not in ids and not (w['kind'] == 'link' and re.sub(r'\W', '', w['title'].lower()) in titles) and not re.match(r'lenin-writings-', w['id'])] + new
    ls = singles(lib, 'Lenin', 'lenin', LENIN); [w.update(cols=['lenin-and-october']) for w in ls]; put(A['lenin'], ls + vols)
    bs = singles(lib, 'Bordiga', 'bordiga', BORDIGA) + [red(reds, 'bordiga_1952_activism.md', 'bordiga-1952-activism', 'Activism', 1952, 'Battaglia Comunista, 1952.')]
    [w.update(cols=['the-communist-left']) for w in bs]; party = [w for w in bs if 1943 < int(w['year']) < 1970]; [w.update({'with': ['bordiga']}) for w in party]
    put(A['bordiga'], [w for w in bs if w not in party]); put(A['icp'], party); put(P['stalin'], singles(lib, 'Stalin', 'stalin', STALIN)); put(P['mao'], singles(lib, 'Mao', 'mao', MAO, FP))
    P['stalin']['note'] = 'The works marked as hosted are here in full, in the official English translations. The rest open on the Marxists Internet Archive.'; P['mao']['note'] = 'The works marked as hosted are here in full, in the Foreign Languages Press translations. The rest open on the Marxists Internet Archive.'
    dump = lambda f, d: f.write_text(json.dumps(d, ensure_ascii=False, indent=json_indent(f)) + '\n', encoding='utf-8'); dump(cf, cat); dump(of, oth)
    import build_archive as B
    where = {}
    for w in vols:                                # where each piece landed: the heading's own anchor
        items = B.trim_front(B.parse(B.prep((TEXTS / f"{w['id']}.txt").read_text(encoding='utf-8'), 'en'), 'en'), w['id']); n = 0; want = [(u, h) for u, (t, h) in index.items() if t == w['id']]; j = bad = 0
        for k, v in items:
            if k != 'hr': n += 1
            if k in ('h', 'cap') and j < len(want):
                for x in (v if isinstance(v, list) else [v]):
                    if j < len(want) and x == want[j][1].split('\n\n')[0]: where[want[j][0]] = [w['id'], f'p{n}']; j += 1; bad += k != 'h'
        if bad: print('  not headings', w['id'], bad)
        if j < len(want): print('  lost', w['id'], j, 'of', len(want), want[j])
    (ROOT / 'content/lenin_index.json').write_text(json.dumps(where, separators=(',', ':')), encoding='utf-8'); print(len(where), 'pieces indexed')
    ids = [w['id'] for w in vols]; rows = [INFO[u] + [ids.index(t), p] for u, (t, p) in where.items()]
    (ROOT / 'content/lenin_days.json').write_text(json.dumps({'v': [[w['slug'], w['title']] for w in vols], 'p': rows}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')


def json_indent(f): m = re.search(r'\n( +)', f.read_text(encoding='utf-8')[:400]); return len(m.group(1)) if m else None
if __name__ == '__main__': main(*sys.argv[1:5])
