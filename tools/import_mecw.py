"""Import the Marx-Engels Collected Works (English, 50 volumes) as one hosted text per volume.

Source: the MECW HTML files in github.com/MARX-EBOOKS/marx-ebooks.github.io (folder en/MECW, from the wikirouge
edition). Hosted with the rights holders' permission.

Each article becomes an all-caps heading (so it lands in the volume's contents), a line saying who wrote it and
when, its paragraphs, block quotations, pictures and numbered notes, in the plain-text format the reader expects.

Run:  python3 tools/import_mecw.py <path to en/MECW> [volume numbers...]
"""
import json, os, re, shutil, sys, textwrap
from pathlib import Path
from bs4 import BeautifulSoup, NavigableString, Tag

ROOT = Path(__file__).resolve().parent.parent
TEXTS = ROOT / 'content' / 'texts'
YEARS = {25: '1873-1883', 35: '1867', 36: '1885', 37: '1894'}
EDITION = ('Marx & Engels Collected Works, Volume {n}. Progress Publishers, Lawrence & Wishart and International '
           'Publishers, 1975-2004. Hosted with permission.')


def inline(el):
    out = []
    for c in el.children:
        if isinstance(c, NavigableString):
            out.append(str(c))
        elif isinstance(c, Tag):
            if c.name == 'sup' and 'reference' in (c.get('class') or []):
                m = re.search(r'\d+', c.get_text())
                out.append(f'[{m.group()}]' if m else '')
            elif c.name in ('i', 'em'):
                t = inline(c).strip()
                out.append(f'_{t}_' if t else '')
            elif c.name == 'br':
                out.append(' ')
            elif c.name in ('script', 'style'):
                continue
            else:
                out.append(inline(c))
    return ''.join(out)


def clean(s):
    s = s.replace('\xa0', ' ').replace('​', '')
    s = re.sub(r'\s+', ' ', s).strip()
    s = s.replace('__', '')
    return s


def heading(title):
    t = clean(title).upper()
    t = re.sub(r'\s*\((\d{4})\)$', r' (\1)', t)
    if len(t) > 78:
        t = t[:76].rsplit(' ', 1)[0] + ' …'
    return t


def article(path, vol, imgdir, tid):
    soup = BeautifulSoup(path.read_text(encoding='utf-8-sig', errors='replace'), 'html.parser')
    h1 = soup.find('h1')
    if not h1:
        return []
    title = h1.get_text()
    meta = {}
    ht = soup.find('table', class_='HeaderTable')
    if ht:
        for tr in ht.find_all('tr'):
            th, td = tr.find('th'), tr.find('td')
            if th and td:
                meta[clean(th.get_text()).lower()] = clean(td.get_text())
    blocks = [heading(title)]
    who = meta.get('author(s)') or meta.get('author')
    line = []
    if who: line.append('By ' + who)
    if meta.get('written'): line.append('written ' + meta['written'])
    if meta.get('first published') or meta.get('published'): line.append('first published ' + (meta.get('first published') or meta.get('published')))
    lead = ('. '.join(x[0].upper() + x[1:] for x in line) + '. ') if line else ''
    m = clean(lead + f'Marx-Engels Collected Works, Volume {vol}.')
    if len(m) < 64:
        m = clean(lead + f'From the Marx-Engels Collected Works in English, Volume {vol}.')
    blocks.append('_' + m + '_')
    notes = []
    body = soup.body or soup
    for el in body.find_all(['p', 'blockquote', 'h2', 'h3', 'h4', 'h5', 'h6', 'ol', 'table', 'img', 'pre'], recursive=True):
        if el.find_parent(['blockquote', 'ol', 'table', 'li']) and el.name != 'ol':
            continue
        if el.find_parent(class_=['toc', 'HeaderTable', 'NextText', 'Publication', 'Collection']):
            continue
        cls = el.get('class') or []
        if el.name == 'p':
            if el.find_parent('blockquote') or el.find_parent('li'):
                continue
            t = clean(inline(el))
            if t:
                blocks.append(t)
        elif el.name == 'blockquote':
            t = clean(inline(el))
            if t:
                blocks.append('\n'.join('  ' + x for x in textwrap.wrap(t, 70)) + ('\n  ' if len(t) < 70 else ''))
        elif el.name in ('h2', 'h3', 'h4', 'h5', 'h6'):
            if el.find_parent(class_='toc') or 'toctitle' in ' '.join(el.parent.get('class') or []):
                continue
            t = clean(el.get_text())
            if t and t.lower() not in ('contents', 'notes', 'references'):
                blocks.append('_' + t.strip('_') + '_')
        elif el.name == 'ol' and 'references' in cls:
            for li in el.find_all('li', recursive=False):
                m = re.search(r'cite_note-(?:[^-]*-)?(\d+)', li.get('id') or '')
                rt = li.find(class_='reference-text')
                if m and rt:
                    notes.append(f'[{m.group(1)}] ' + clean(inline(rt)))
        elif el.name == 'table' and 'wikitable' in cls:
            rows = []
            for tr in el.find_all('tr'):
                cells = [clean(c.get_text()) for c in tr.find_all(['th', 'td'])]
                if any(cells): rows.append('   '.join(cells))
            if rows:
                blocks.append('\n'.join('| ' + r for r in rows))
        elif el.name == 'img':
            src = el.get('src') or ''
            f = path.parent / src
            if src and f.exists() and f.suffix.lower() in ('.jpg', '.jpeg', '.png', '.gif'):
                imgdir.mkdir(parents=True, exist_ok=True)
                shutil.copy(f, imgdir / f.name)
                blocks.append(f'[[IMG:{f.name}|{clean(el.get("alt") or "")}]]')
        elif el.name == 'pre':
            t = el.get_text().rstrip()
            if t.strip():
                blocks.append('\n'.join('| ' + x for x in t.split('\n') if x.strip()))
    if notes:
        blocks.append('_Notes_')
        blocks += notes
    return blocks


def main(src, vols):
    src = Path(src)
    idx = (src / 'index.html').read_text(encoding='utf-8-sig')
    desc = {int(m.group(1)): m.group(2).strip() for m in re.finditer(r'<a href="(\d+)/index.html"[^>]*>Volume \d+</a>\s*([^<]*)', idx)}
    entries = []
    for n in vols:
        d = src / str(n)
        files = sorted(set(d.glob(f'MECW{n}-[0-9]*.html')) | set(d.glob(f'MECW{n:02d}-[0-9]*.html')), key=lambda p: int(re.search(r'-(\d+)\.html', p.name).group(1)))
        tid = f'marx-engels-mecw-{n:02d}'
        imgdir = TEXTS / 'img' / tid
        about = desc.get(n, '')
        years = (re.match(r'[\d-]+', about) or [YEARS.get(n, '')])[0] if about else YEARS.get(n, '')
        years = years or YEARS.get(n, '')
        sub = re.sub(r'^[\d-]+\s*', '', about).strip('() ')
        out = [f'COLLECTED WORKS, VOLUME {n}', 'by Karl Marx and Frederick Engels',
               f'_Marx & Engels Collected Works, Volume {n}' + (f', {years}' if years else '') + (f': {sub}' if sub else '') + '._']
        for f in files:
            out += article(f, n, imgdir, tid)
        text = '\n\n'.join(out).replace('\n\n\n', '\n\n') + '\n'
        (TEXTS / f'{tid}.txt').write_text(text, encoding='utf-8')
        words = len(text.split())
        print(f'volume {n}: {len(files)} pieces, {words:,} words')
        y0 = re.match(r'\d{4}', years or '')
        entries.append({'id': tid, 'slug': f'collected-works-{n}', 'title': f'Collected Works, Volume {n}',
                        'subtitle': (years.replace('-', '–') + (': ' + sub if sub else '')) if years else sub,
                        'with': ['engels'], 'year': y0.group() if y0 else '', 'kind': 'hosted', 'lang': 'en',
                        'edition': EDITION.format(n=n), 'cols': ['collected-works']})
    cat = json.loads((ROOT / 'content' / 'catalogue.json').read_text())
    if not any(c['slug'] == 'collected-works' for c in cat['collections']):
        cat['collections'].append({'slug': 'collected-works', 'code': 'COL-%02d' % (len(cat['collections']) + 1), 'title': 'THE COLLECTED WORKS',
                                   'span': '1835 — 1924', 'desc': 'Everything: the fifty volumes of the Marx-Engels Collected Works in English, every article, manuscript and letter, and the collected works of Lenin.'})
    marx = next(a for a in cat['authors'] if a['slug'] == 'marx')
    have = {w['id'] for w in marx['works']}
    for e in entries:
        if e['id'] in have:
            marx['works'] = [e if w['id'] == e['id'] else w for w in marx['works']]
        else:
            marx['works'].append(e)
    (ROOT / 'content' / 'catalogue.json').write_text(json.dumps(cat, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    vols = [int(x) for x in sys.argv[2:]] or list(range(1, 51))
    main(sys.argv[1], vols)
