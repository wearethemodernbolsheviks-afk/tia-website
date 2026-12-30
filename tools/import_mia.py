"""Import from the Marxists Internet Archive, with the rights holders' permission: Stalin's Works by volume, Mao's Selected Works by volume, the
Short Course, the Little Red Book, and the programmes, constitutions and textbooks of the Soviet state and party.

The pages are read from a local copy (one request a second, robots.txt kept), the scans as text from tesseract or the PDF's own layer.
Run:  python3 tools/import_mia.py <folder with p/ and ocr/>     then build_archive.py. Running it again replaces what it wrote before.
"""
import json, re, sys
from collections import Counter
from pathlib import Path
from urllib.parse import urljoin, urldefrag
from bs4 import BeautifulSoup, NavigableString

ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT / 'tools'))
from import_left import grid, caps, clean, save, MONTH, OK, inline, STALIN, MAO, NAMES
B = 'https://www.marxists.org/'; SRC = None; MONS = '|'.join(m[:3] for m in MONTH); norm = lambda t: re.sub(r'\W', '', t.lower())
SMALL = set('a an and as at but by for from in into nor of on or the to under upon with without'.split())
KEEP = re.compile(r"^(U\.?S\.?S\.?R|C\.?P\.?S\.?U|C\.?C|R\.?S\.?|S\.?D|R\.?C\.?P|C\.?P|R\.?S\.?F|G\.?P\.?U|E\.?C|I{1,3}|IV|VI{0,3}|IX|XI{0,3}|XIV|XVI{0,3}|XV|XIX|XX|NEP|TASS|MTS)\b")


def nice(t):
    """a title set in capitals, in ordinary letters"""
    t = clean(t).strip(' .*'); t = re.sub(r'(?<=[A-Za-z).”"\'])\d{1,2}$', '', t)
    if not t.isupper() and sum(c.isupper() for c in t) < .6 * sum(c.isalpha() for c in t): return t
    out = []
    for i, w in enumerate(t.split()):
        bare = w.strip('“”"\'(),.:;?!')
        if KEEP.match(bare) or re.match(r'^([A-Z]\.){1,}', bare): out.append(w); continue
        l = w.lower(); out.append(l if i and bare.lower() in SMALL and not out[-1].endswith((':', '.')) else re.sub(r'[a-zà-ÿ]', lambda m: m.group().upper(), l, count=1)); out[-1] = re.sub(r'-([a-z])', lambda m: '-' + m.group(1).upper(), out[-1])
    return ' '.join(out)


def raw(u): f = SRC / 'p' / u; return f.read_text(encoding='utf-8', errors='replace') if f.exists() else ''


def links(u, keep):
    s = BeautifulSoup(raw(u), 'lxml'); o, seen = [], set()
    for a in s.find_all('a', href=True):
        h = urldefrag(urljoin(B + u, a['href']))[0].replace(B, ''); t = clean(a.get_text())
        if not t or h in seen or not keep(h) or not raw(h): continue
        after = ''
        for x in a.next_siblings:
            after += x if isinstance(x, NavigableString) else ('' if getattr(x, 'name', '') == 'br' and after.strip() else x.get_text() if getattr(x, 'name', '') != 'a' else '|')
            if '|' in after or getattr(x, 'name', '') == 'br' or len(after) > 60: break
        d = re.search(r'\(([^()]*\d{4}[^()]*)\)', after); seen.add(h); o.append((h, t, d.group(1) if d else ''))
    return o


NAV = re.compile(r'(?i)^\W*(next|previous|prev|index|table of contents|contents|back to|return to|collected works|works by decade|marxists internet archive|soviet history|j\. ?v\. ?stalin|selected works|top of|chapter \d+:|download|speech ?:?$|notes? ?:?$)')
CRED = re.compile(r'(?i)^\W*(source|written|first published|published|publisher|speech|transcri\w+|transcription/\w+|html|markup|public domain|proofread|corrected|converted|online version|copyleft|speech/audio)\b[^.:]{0,30}:|.*(marxists\.org|marx2mao|internet archive|maoist documentation|marxist-leninist library)|^\W*this is a hosted')


def furniture(t, el): return len(t) < 420 and CRED.match(t) or len(t) < 90 and NAV.match(t) and (el.find('a') or len(t) < 40)


def blocks(html, title, sub=False, skip=()):
    """The text of one page. sub: a piece inside a volume, so its own headings are set lower than its title."""
    s = BeautifulSoup(html, 'lxml'); b = s.body or s; drop = {norm(x) for x in skip}; nt = norm(title); out = []; started = False
    for x in b.find_all(['nav', 'script', 'style', 'hr', 'form', 'img']): x.decompose()
    for x in b.find_all(class_=['footer', 'title', 'updat', 'next', 'toc', 'pubinfo', 'link', 'author']): x.decompose()
    for x in b.find_all('table'):
        if x.find('a') and len(x.get_text()) < 400 and re.search(r'\b(Prev|Next|Home)\b', x.get_text()): x.decompose()
    H = ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']
    for x in b.find_all(H):
        for y in x.find_all('sup'): y.decompose()
        for y in x.find_all('br'): y.replace_with(' ')
    good = lambda h: (k := norm(h.get_text())) and k != nt and k not in drop and k not in NAMES and not re.search(r'^(the)?(notes?|footnotes|endnotes)$', k)
    lv = [int(h.name[1]) for h in b.find_all(H) if good(h)]; top = min([x for x in lv if lv.count(x) > 1] or lv or [9])
    for el in b.find_all(H + ['p', 'blockquote', 'li', 'table', 'pre', 'dd']):
        if el.find_parent(['blockquote', 'li', 'table', 'p', 'pre', 'dd']): continue
        cls = ' '.join(el.get('class') or [])
        if el.name == 'table':
            rows = ['   '.join(filter(None, (clean(c.get_text(' ')) for c in r.find_all(['td', 'th'])))) for r in el.find_all('tr')]; rows = [r for r in rows if r.strip()]
            if len(rows) == 1 and len(rows[0]) > 140: out.append(rows[0])
            elif rows and (g := grid(el)): out.append(g)
            elif rows: out.append('\n'.join('| ' + r for r in rows))
            continue
        t = clean(inline(el))
        if not t: continue
        if re.fullmatch(r'[*\s•_.–—-]+', t): out.append('* * *'); continue
        if el.name in H:
            t = clean(re.sub(r'\[\d+\]', '', el.get_text())); k = norm(t)
            if not k or k == nt or k in drop or k in NAMES or not started and (k in nt or nt and nt in k): continue
            if re.fullmatch(r'(the)?(notes?|footnotes|endnotes)', k): out.append('_Notes_'); continue
            if len(t) > 300: out.append(t); continue
            num = re.fullmatch(r'\W*([IVXLC]+|\d+|[A-Z])\W*', t); out.append(f'_{"Section " + num.group(1) if num else nice(t)}_' if sub or int(el.name[1]) > top else caps(t)); continue
        if not started and (norm(t) in NAMES or norm(t) == nt or norm(t) in drop): continue
        if furniture(t.replace('_', ''), el): continue
        if 'information' in cls and not started and '_Notes_' not in out and not re.match(r'\W*\d', t) and (len(t) < 60 or CRED.match(t.replace('_', ''))): continue
        t = re.sub(r'\s*\[(?:Return|Back|Transcriber)[^\]]*\]', '', t); m = re.match(r'^[\[(]?\s*(\d{1,3})\s*[\])]\.?\s*(?=\S)|^(\d{1,3})\.\s+(?=\S)', t)
        if m and '_Notes_' in out: t = f'[{m.group(1) or m.group(2)}] ' + t[m.end():]
        started = started or len(t) >= 60; quote = el.name == 'blockquote' or re.search('quote|indentb', cls)
        out.append(('  ' if quote and len(t) >= 60 else '') + ('– ' if el.name == 'li' else '') + t)
    while out and out[-1] in ('* * *', '_Notes_'): out.pop()
    return [x for i, x in enumerate(out) if not i or x != out[i - 1]]


words = lambda bl: sum(len(x.split()) for x in bl)
def entry(tid, slug, title, year, src, **k): return {'id': tid, 'slug': slug, 'title': title, 'year': str(year), 'kind': 'hosted', 'lang': 'en', 'whole': True, 'edition': src + OK, **k}


def by_volume(who, name, tid, heading, vols, own, src):
    out = []
    for v, (idx, keep) in vols.items():
        body, n, ys, some = [], 0, [], 0
        for h, t, d in links(idx, keep):
            m = re.search(r'/(1[89]\d\d)(?:/(\d\d))?(?:/(x?)(\d\d))?[^/]*\.htm', h); y = int(m.group(1)) if m else None
            if m and not d: d = (f'{int(m.group(4))} ' if m.group(4) and not m.group(3) and m.group(2) else '') + (f'{MONTH[int(m.group(2)) - 1]} ' if m.group(2) and 1 <= int(m.group(2)) <= 12 else '') + m.group(1)
            if not y and (q := re.findall(r'1[89]\d\d', d)): y = int(q[0])
            d = clean(d); title = nice(t); k = norm(title); pre = re.match(r'(preface|foreword|authorspreface|biographical|publish|fromthemarx|notes?$|index)', k); mine = next((w for w in own if w == k or len(w) > 16 and (k.startswith(w) or w.startswith(k) and len(k) > 16)), None)
            bl = ['_This one has a page of its own in the archive, with its chapters._'] if mine else blocks(raw(h), t, sub=True, skip=[title])
            w = words(bl)
            if w < 8: print('   empty', v, title[:60]); continue
            if y and not pre: ys.append(y)
            n += 0 if mine else w; some += 1; body += [caps(title), f'_Dated {d}._' if d else '_Dated: the edition doesn’t say._' if not pre else '_Dated: written for this edition._'] + bl
        if not some: print('  nothing for volume', v); continue
        span = f'{min(ys)}–{max(ys)}' if ys and min(ys) != max(ys) else str(ys[0]) if ys else ''; T = heading.format(v); i = f'{tid}-{v:02}'
        save(i, [f'{T}, {span}'.upper(), f'by {name}', f'_{some} pieces: articles, speeches, letters and reports, in the order of the printed volume, as transcribed by the Marxists Internet Archive and its volunteers._'], body)
        out.append(entry(i, f'{re.sub("[^a-z]+", "-", heading.format("").lower()).strip("-")}-{v}', T, span, src(v), subtitle=f'{some} pieces, {span}')); print(f'{T}: {some} pieces, {n:,} words, {span}')
    return out


def book(tid, slug, title, name, year, src, pages, sub='', **k):
    body = []
    for u, head, skip in pages:
        bl = blocks(raw(u), title, sub=bool(head), skip=[head or '', *skip]) if raw(u) else []
        if not bl: print('   missing', u); continue
        body += ([caps(head)] if head else []) + bl
    save(tid, [caps(title), f'by {name}', f'_{src}_'], body); print(f'{title}: {words(body):,} words'); return entry(tid, slug, title, year, src, **({'subtitle': sub} if sub else {}), **k)


def scan(pages, heads, first=None):
    """Paragraphs from scanned pages. Running heads and page numbers go, words split at a line's end are joined, and paragraphs run on over the page.
    heads: the book's own list of contents, [(level, title)]; each is looked for in the text, in order, so nothing else becomes a heading."""
    from difflib import SequenceMatcher as SM
    al = lambda t: re.sub(r'[^a-z0-9]', '', t.lower()); L = []; H = [(lv, t, al(t)) for lv, t in heads]
    for p in pages:
        q = [l.rstrip() for l in p.replace('\r', '').replace('\u00ad', '-').split('\n')]
        num = lambda x: re.fullmatch(r'[\W\dIlij|]{0,4}\d{1,4}[\W\d*]*', x) or len(re.sub(r'\W', '', x)) < 3
        while q and (not q[0].strip() or num(q[0].strip())): q.pop(0)
        while q and (not q[-1].strip() or num(q[-1].strip())): q.pop()
        L += q + ['\x01']
    out, buf, at, k = [], [], 0, 0
    def flush():
        if buf: t = clean(re.sub(r'([a-z])-\s+(?=[a-z])', r'\1', ' '.join(buf))); buf.clear(); len(re.sub(r'\W', '', t)) > 3 and out.append((0, t))
    ends = lambda: not buf or re.search(r'[.!?:;”"’)*]\s*$', buf[-1])
    while k < len(L):
        l = L[k]; hit = None
        if l.strip() and l != '\x01' and at < len(H) and re.match(r'\W*[A-Z\dIl]', l.strip()):
            for w in range(at, min(at + 4, len(H))):
                for n in range(1, 7):
                    g = [x for x in L[k:k + n] if x.strip() and x != '\x01']; c = al(' '.join(g))
                    if len(c) > len(H[w][2]) * 1.25 + 4: break
                    if len(c) >= .75 * len(H[w][2]) and SM(None, c, H[w][2], autojunk=False).ratio() > (.86 if len(H[w][2]) > 14 else .93): hit = (w, n)
                if hit: break
        if hit: flush(); out += [(1, h[1]) for h in H[at:hit[0]] if h[0] == 1]; out.append((H[hit[0]][0], H[hit[0]][1])); at = hit[0] + 1; k += hit[1]; continue
        if l == '\x01':
            k += 1
            while k < len(L) and L[k].strip().isupper() and len(L[k].strip()) < 90 and not any(SM(None, al(L[k]), h[2][:len(al(L[k]))]).ratio() > .85 for h in H[at:at + 3]): k += 1        # a running head
            continue
        if not l.strip():
            if ends(): flush()
        else:
            if re.match(r'^\s{2,}\S', l) and ends(): flush()
            buf.append(l.strip())
        k += 1
    flush()
    for lv, t, _ in H[at:]:                         # a last heading that the scan lost
        q = next((n for n, x in enumerate(out) if t.startswith('IX. The Legal Force') and x[1].startswith('Article 173')), None)
        if q is not None: out.insert(q, (lv, t))
    print(f'   headings found: {at} of {len(H)}, {sum(1 for a, _ in out if a)}', [t[:40] for lv, t, _ in H if (lv, t) not in out][:12])
    f = next((n for n, (lv, t) in enumerate(out) if lv and (not first or t == first)), 0); return out[f:]


SOV = 'the Marxists Internet Archive'


def soviet():
    W = []; ch = lambda d, n, f: [(f'{d}/{f.format(i)}', '', []) for i in range(1, n + 1)]
    P = 'subject/economy/authors/pe'; pe = []
    s = BeautifulSoup(raw(f'{P}/index.htm'), 'lxml'); heads = {}
    for a in s.find_all('a', href=True):
        m = re.search(r'(pe-ch\d\d|conclusion)\.htm$', a['href']); t = clean(a.get_text())
        if m and (t.startswith('Chapter') or t == 'CONCLUSION'): heads.setdefault(m.group(1), nice(t))
    front = blocks(raw(f'{P}/index.htm'), 'Political Economy', sub=True, skip=['Contents'])
    body = []
    i = next((k for k, x in enumerate(front) if 'foreword' in norm(x)[:12] and len(x) < 60 and k + 1 < len(front) and len(front[k + 1]) > 150), None)
    if i is not None:
        for x in front[i:]:
            m = norm(x) if len(x) < 60 else ''
            if m.startswith(('foreword', 'introduction')): body.append(caps(x.strip('_')))
            elif not re.match(r'^_?(Chapter|Part)\b.{0,140}$', x.strip('_– ')): body.append(x)
    for f, t in heads.items():
        body += [caps(t)] + [x for x in blocks(raw(f'{P}/{f}.htm'), t, sub=True, skip=['Political Economy', re.sub(r'^Chapter \d+\.\s*', '', t)]) if not re.match(r'^_(Part|A\.|B\.|C\.|Chapter|A Textbook)\b.{0,160}_$', x)]
    src = 'Issued by the Institute of Economics of the Academy of Sciences of the USSR, Moscow, 1954. This is the second edition of 1955, in the English of Lawrence & Wishart, London, 1957.'
    save('ussr-1954-political-economy', ['POLITICAL ECONOMY: A TEXTBOOK', 'by the Institute of Economics of the Academy of Sciences of the USSR', f'_{src}_'], body); print(f'Political Economy: {words(body):,} words, {len(heads)} chapters'); W.append(entry('ussr-1954-political-economy', 'political-economy-a-textbook', 'Political Economy: A Textbook', 1954, src, subtitle='The official textbook, ordered by Stalin and published after he died'))
    C = 'reference/archive/stalin/works/1939/x01'; names = ['One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten', 'Eleven', 'Twelve']; pg = [(f'{C}/intro.htm', 'Introduction', [])]
    for k, x in enumerate(names):
        u = f'{C}/ch{k + 1:02}.htm'; q = BeautifulSoup(raw(u), 'lxml').find('h5'); [b.replace_with(' ') for b in (q.find_all('br') if q else [])]; t = clean(q.get_text()) if q else ''; pg.append((u, f'Chapter {x}: {nice(t)}', [t, f'chapter {x}']))
    pg.append((f'{C}/ch13.htm', 'Conclusion', []))
    short = book('stalin-1938-short-course', 'history-of-the-cpsu-b-short-course', 'History of the Communist Party of the Soviet Union (Bolsheviks): Short Course', 'a commission of the Central Committee', 1938, 'Edited by a commission of the Central Committee and authorised by it, 1938. English edition: International Publishers, New York, 1939.', pg)
    W.append(book('ussr-1903-programme', 'programme-of-the-rsdlp', 'Programme of the Russian Social-Democratic Labour Party', 'the Second Congress of the RSDLP', 1903, 'Adopted at the Second Congress, 1903.', [('history/international/social-democracy/rsdlp/1903/program.htm', '', ['Program of the Social-Democratic Workers’ Party', '1903'])]))
    W.append(book('ussr-1919-programme', 'programme-of-the-russian-communist-party', 'Programme of the Russian Communist Party (Bolsheviks)', 'the Eighth Congress of the RCP(B)', 1919, 'Adopted at the Eighth Congress, 22 March 1919.', [('history/ussr/government/1919/03/22.htm', '', ['Political Program of the CPSU', 'Program of the CPSU (Bolsheviks)'])]))
    W.append(book('ussr-1918-constitution', 'constitution-of-1918', 'Constitution of the Russian Soviet Federative Socialist Republic', 'the Fifth All-Russian Congress of Soviets', 1918, 'Adopted on 10 July 1918.', [(f'history/ussr/government/constitution/1918/article{i}.htm', f'Article {n}', []) for i, n in enumerate(['One', 'Two', 'Three', 'Four', 'Five', 'Six'], 1)]))
    W.append(book('ussr-1986-programme', 'programme-of-the-cpsu-1986', 'Programme of the Communist Party of the Soviet Union, 1986', 'the 27th Congress of the CPSU', 1986, 'The new edition of the third programme, adopted at the 27th Congress, 1986.', [('history/ussr/cpsu/1986/1986-cpsu-program.htm', '', ['Political Program of the CPSU', '(1986)'])]))
    D = 'reference/archive/spirkin/works/dialectical-materialism'; pg = []
    for f in ['intro01.html'] + sorted({p.name for p in (SRC / 'p' / D).glob('ch*.html')}, key=lambda n: (n[:4], n[4:] != '.html', n)):
        h = raw(f'{D}/{f}'); q = BeautifulSoup(h, 'lxml'); t = clean((q.find('h1') or q.find('h2')).get_text()) if q.find(['h1', 'h2']) else 'Introduction'; pg.append((f'{D}/{f}', t, []))
    W.append(book('ussr-1983-spirkin-dialectical-materialism', 'dialectical-materialism-spirkin', 'Dialectical Materialism', 'A. Spirkin', 1983, 'By A. Spirkin. Progress Publishers, Moscow, 1983. Translated by Robert Daglish.', pg, 'A university textbook by A. Spirkin'))
    # from the scans
    O = lambda k: [(SRC / 'ocr' / f'{k}-{i}.txt').read_text(encoding='utf-8') for i in range(1, 400) if (SRC / 'ocr' / f'{k}-{i}.txt').exists()]
    def scanned(tid, slug, title, name, year, src, paras, sub=''):
        paras = [(lv, re.sub(r'^[\W_]*ARTICLE\s+(\d+|[|Il])\W*$', lambda m: f'_Article {m.group(1) if m.group(1).isdigit() else 1}_', t)) for lv, t in paras if lv or not re.fullmatch(r'[A-Z ,.’\'-]{12,}\s\d{1,3}\W*', t)]
        body = [caps(t) if lv == 1 else f'_{t}_' if lv == 2 else t for lv, t in paras]; save(tid, [caps(title), f'by {name}', f'_{src}_'], body); print(f'{title}: {words(body):,} words'); W.append(entry(tid, slug, title, year, src + ' Read from a scan by machine, so look at a printed copy before you quote it.', **({'subtitle': sub} if sub else {})))
    return W, short, O, scanned


def main(src):
    global SRC; SRC = Path(src); of = ROOT / 'content/others.json'; oth = json.loads(of.read_text(encoding='utf-8')); P = {p['slug']: p for p in oth['people']}
    for g in ('stalin-works-vol-*', 'mao-selected-works-vol-*', 'ussr-*'):
        for f in (ROOT / 'content/texts').glob(g + '.txt'): f.unlink()
    st = lambda v: ('reference/archive/stalin/works/collected/volume%d/index.htm' % v, lambda h: '/stalin/works/1' in h or re.search(r'/volume\d+/(?!index)', h))
    ma = lambda v: ('reference/archive/mao/selected-works/volume-%d/index.htm' % v, lambda h: f'/volume-{v}/' in h and 'index' not in h)
    own = lambda L: [norm(x) for t in L for x in ((t[3] if len(t) > 3 and t[3] else t[0]), t[0]) if len(norm(x)) > 8]
    S = by_volume('stalin', 'J. V. Stalin', 'stalin-works-vol', 'Works, Volume {}', {v: st(v) for v in range(1, 17)}, own(STALIN), lambda v: f'J. V. Stalin, Works, volume {v}. ' + ('Foreign Languages Publishing House, Moscow, 1952–1955.' if v < 14 else 'Red Star Press, London. The Moscow edition stopped at volume 13, after Stalin’s death.'))
    M = by_volume('mao', 'Mao Tse-tung', 'mao-selected-works-vol', 'Selected Works, Volume {}', {v: ma(v) for v in range(1, 10)}, own(MAO), lambda v: f'Selected Works of Mao Tse-tung, volume {v}. ' + ('Foreign Languages Press, Peking, 1961–1965.' if v < 5 else 'Foreign Languages Press, Peking, 1977.' if v == 5 else 'Kranti Publications, Secunderabad, India. This volume isn’t part of the official Peking edition.'))
    R = 'reference/archive/mao/works/red-book'; red = book('mao-1964-quotations', 'quotations-from-chairman-mao-tse-tung', 'Quotations from Chairman Mao Tse-tung', 'Mao Tse-tung', 1964, 'The Little Red Book. Foreign Languages Press, Peking, 1966.', [(u, f'{i + 1}. {nice(t)}', [f'{i + 1}. {t}', t, 'Quotations from Mao Tse Tung']) for i, (u, t, _) in enumerate(links(f'{R}/index.htm', lambda h: re.search(r'red-book/ch\d', h)))], 'The Little Red Book')
    U, short, O, scanned = soviet()
    import mia_heads as T
    scanned('ussr-1961-programme', 'programme-of-the-cpsu-1961', 'Programme of the Communist Party of the Soviet Union, 1961', 'the 22nd Congress of the CPSU', 1961, 'Adopted at the 22nd Congress, 31 October 1961. American edition of the official English text.', scan(O('61')[5:], T.P61), 'The one that promised communism by 1980')
    scanned('ussr-1936-constitution', 'constitution-of-1936', 'Constitution of the USSR, 1936', 'the Eighth Congress of Soviets', 1936, 'Adopted on 5 December 1936. English text printed in London, fifth impression, June 1942.', scan(O('36')[6:], T.C36))
    lay = lambda f: (SRC / 'p' / f).read_text(errors='replace').split('\f')
    scanned('ussr-1977-constitution', 'constitution-of-1977', 'Constitution of the USSR, 1977', 'the Supreme Soviet of the USSR', 1977, 'Adopted on 7 October 1977. Novosti Press Agency, Moscow.', scan(lay('history/ussr/government/constitution/1977/constitution-ussr-1977.pdf.txt')[T.S77:], T.C77))
    scanned('ussr-1962-history-cpsu', 'history-of-the-cpsu-1962', 'History of the Communist Party of the Soviet Union', 'B. N. Ponomaryov and others', 1962, 'By B. N. Ponomaryov and others. Second, revised edition, translated from the Russian and edited by Andrew Rothstein and Clemens Dutt. Foreign Languages Publishing House, Moscow.', scan(lay('history/ussr/cpsu/1962-history-of-cpsu.pdf.txt')[9:], T.H62), 'The book that replaced the Short Course after 1956')

    def put(p, new): ids = {w['id'] for w in new}; p['works'] = [w for w in p['works'] if w['id'] not in ids and w['id'] != 'mao-selected-works' and not re.match(r'(stalin-works-vol|mao-selected-works-vol|ussr)-', w['id'])] + new
    put(P['stalin'], S + [short]); put(P['mao'], M + [red]); P['stalin']['note'] = 'Everything here is hosted in full, in the official English translations where there is one.'; P['mao']['note'] = 'Everything here is hosted in full. The poems open on the Marxists Internet Archive.'
    if 'ussr' not in P: P['ussr'] = {'slug': 'ussr', 'works': []}; k = oth['people'].index(P['stalin']); oth['people'].insert(k + 1, P['ussr'])
    P['ussr'].update({'img': '/assets/hexl/ussr.webp', 'name': 'The Soviet Union', 'years': '1922 — 1991', 'place': 'Moscow', 'group': 'NM-08', 'role': 'Party programmes, constitutions, the official histories and the textbooks: what the Soviet state and its party said Marxism was.', 'mia': B + 'history/ussr/index.htm', 'note': 'Hosted in full. The 1903 programme is from before the split between Bolsheviks and Mensheviks, and it’s here because the later ones replaced it.'}); put(P['ussr'], U)
    of.write_text(json.dumps(oth, ensure_ascii=False, indent=len(re.search(r'\n( +)', of.read_text(encoding='utf-8')[:400]).group(1))) + '\n', encoding='utf-8')


if __name__ == '__main__': main(sys.argv[1])
