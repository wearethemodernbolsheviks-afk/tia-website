"""The archive librarian's index: every full text on the site cut into passages, with a ranked word index over them,
so a model running in the reader's own browser can answer from the texts and cite the paragraph it used.

Reads the built reader pages (archive/**/index.html, the <article class="text"> in each), so every passage keeps the
paragraph anchor (#pN) of the page it came from. Writes to librarian/data/:
  works.json        the works: id, title, author, year, page
  meta.json         passage count, average length, every passage's length (for BM25), shard and group sizes
  c/NNN.gz          passages, 128 to a file, gzip'd JSON: [work, anchor, heading, text]
  i/NNN.gz          the word index in 1024 shards by a hash of the word, gzip'd JSON: {word: [df, id, tf, id, tf, ...]}
Each word keeps at most CAP postings, the passages where it counts most (impact-ordered pruning), so the index stays
small enough to fetch a few shards per question. The browser decompresses with DecompressionStream.

Run after build_archive.py (it needs the reader pages):  python3 tools/build_librarian.py
"""
import gzip
import hashlib
import html
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'librarian' / 'data'
sys.path.insert(0, str(ROOT / 'tools'))

# roughly when each writer was born, only to set them out in order on Pluribus's skyline
BORN = {'archimedes': -287, 'bacon': 1561, 'galilei': 1564, 'harvey': 1578, 'hooke': 1635, 'huygens': 1629, 'newton': 1642, 'hutton': 1726, 'lavoisier': 1743, 'faraday': 1791, 'lyell': 1797, 'darwin': 1809, 'snow': 1813, 'lovelace': 1815, 'boole': 1815, 'tyndall': 1820, 'mendel': 1822, 'pasteur': 1822, 'wallace': 1823, 'huxley': 1825, 'poincaré': 1854, 'planck': 1858, 'arrhenius': 1859, 'curie': 1867, 'rutherford': 1871, 'einstein': 1879, 'eddington': 1882,
        'heraclitus': -535, 'plato': -427, 'aristotle': -384, 'epicurus': -341, 'lucretius': -99, 'spinoza': 1632, 'locke': 1632, 'voltaire': 1694,
        'smith': 1723, 'kant': 1724, 'paine': 1737, 'jefferson': 1743, 'madison': 1751, 'malthus': 1766, 'hegel': 1770, 'ricardo': 1772,
        'feuerbach': 1804, 'stirner': 1806, 'proudhon': 1809, 'bakunin': 1814, 'marx': 1818, 'engels': 1820, 'lassalle': 1825, 'kropotkin': 1842,
        'lafargue': 1842, 'bernstein': 1850, 'kautsky': 1854, 'plekhanov': 1856, 'zetkin': 1857, 'gorter': 1864, 'goldman': 1869, 'lenin': 1870,
        'luxemburg': 1871, 'liebknecht': 1871, 'kollontai': 1872, 'hilferding': 1877, 'trotsky': 1879, 'bukharin': 1888, 'bordiga': 1889,
        'gramsci': 1891, 'damen': 1893, 'party': 1943, 'stalin': 1878, 'mao': 1893, 'zedong': 1893, 'sorel': 1847}
SCIENTISTS = ('archimedes', 'bacon', 'galilei', 'harvey', 'hooke', 'huygens', 'newton', 'hutton', 'lavoisier', 'faraday', 'lyell', 'darwin', 'snow', 'lovelace', 'boole', 'tyndall', 'mendel', 'pasteur', 'wallace', 'huxley', 'poincaré', 'planck', 'arrhenius', 'curie', 'rutherford', 'einstein', 'eddington')   # they answer about nature, and stay quiet about wages
TARGET, MAXW = 200, 320          # words per passage: aim, and the most before a long paragraph is split
GROUP, SHARDS, CAP = 128, 1024, 600

STOP = set('''a about above after again against all am an and any are as at be because been before being below between both but by
can could did do does doing down during each few for from further had has have having he her here hers herself him himself his how i
if in into is it its itself just me more most my myself no nor not now of off on once only or other our ours ourselves out over own
same she should so some such than that the their theirs them themselves then there these they this those through to too under until
up very was we were what when where which while who whom why will with would you your yours yourself yourselves also upon thus one
two may must shall us its it's i.e e.g viz ibid p pp'''.split())
WORD = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?", re.U)


def words(text):
    return [w.replace('’', "'") for w in WORD.findall(text.lower())]


def fnv(s):
    """32-bit FNV-1a over UTF-8 bytes; the browser computes the same to find a word's shard."""
    h = 0x811c9dc5
    for b in s.encode('utf-8'):
        h ^= b
        h = (h * 0x01000193) & 0xffffffff
    return h


TAG = re.compile(r'<[^>]+>')
BLOCK = re.compile(r'<(h[1-4]|p)\b[^>]*\bid="(p\d+)"[^>]*>(.*?)</\1>', re.S)


def clean(s):
    s = re.sub(r'<(sup|a)\b[^>]*class="[^"]*(?:fn|note)[^"]*"[^>]*>.*?</\1>', '', s, flags=re.S)  # drop footnote markers
    return re.sub(r'\s+', ' ', html.unescape(TAG.sub('', s))).strip()


def pages():
    for f in sorted((ROOT / 'archive').rglob('index.html')):
        if '/archive/werke/' in str(f):
            continue                           # the German Werke: a German index of its own later, not mixed into this one
        h = f.read_text(encoding='utf-8', errors='replace')
        m = re.search(r'<article class="text"[^>]*data-id="([^"]+)"[^>]*>(.*?)</article>', h, re.S)
        if not m:
            continue
        title = re.search(r'<title>([^<]*)</title>', h)
        yield m.group(1), '/' + str(f.parent.relative_to(ROOT)) + '/', html.unescape(title.group(1)) if title else '', m.group(2)


def main():
    import build_archive as B
    authors, byslug, works, cols = B.load()
    names = {a['slug']: a.get('name') or a['slug'] for a in authors}
    full = {x['slug']: x['name'] for x in json.loads((ROOT / 'content' / 'others.json').read_text(encoding='utf-8'))['people'] if x.get('group') == 'NM-11'}
    wlist, chunks = [], []
    seen, skip = set(), set()
    for wid, path, ptitle, body in pages():
        if wid in seen:
            continue
        seen.add(wid)
        w = works.get(wid, {})
        auth = w.get('author') or path.strip('/').split('/')[1]
        title = w.get('title') or ptitle.split(' · ')[0]
        wi = len(wlist)
        an = names.get(auth, auth.replace('-', ' ').title())
        if an.isupper():                       # 'KARL MARX' -> 'Karl Marx', keeping 'G. W. F.' and the like
            an = re.sub(r"[A-Za-z]+(?:'[A-Za-z]+)?", lambda m: m.group(0).capitalize() if len(m.group(0)) > 1 else m.group(0), an.lower()).replace(' Of ', ' of ')
            an = re.sub(r'\b([a-z])\.', lambda m: m.group(1).upper() + '.', an)
        an = full.get(path.strip('/').split('/')[1], an)
        cw = '/collected-works-' in path      # the MECW volumes hold both men
        if cw:
            an = 'Marx and Engels'
        wlist.append({'id': wid, 'title': title, 'author': an, 'b': 1819 if cw else BORN.get(an.split()[-1].lower(), 1900), 'year': str(w.get('year', '')), 'path': path, 's': len(chunks), **({'sci': 1} if not cw and an.split()[-1].lower() in SCIENTISTS else {})})
        head, buf, bufw, anchor = '', [], 0, None

        def flush():
            nonlocal buf, bufw, anchor
            if buf:
                chunks.append([wi, anchor, head, ' '.join(buf)])
            buf, bufw, anchor = [], 0, None

        for tag, pid, inner in BLOCK.findall(body):
            t = clean(inner)
            if not t:
                continue
            if tag.startswith('h'):
                flush()
                head = t[:140]
                continue
            n = len(t.split())
            if n > MAXW:                       # a very long paragraph: cut at sentence ends into passage-sized pieces
                flush()
                sent = re.split(r'(?<=[.!?;])\s+', t)
                part, pw = [], 0
                for s in sent:
                    part.append(s); pw += len(s.split())
                    if pw >= TARGET:
                        chunks.append([wi, pid, head, ' '.join(part)]); part, pw = [], 0
                if part:
                    chunks.append([wi, pid, head, ' '.join(part)])
                continue
            if anchor is None:
                anchor = pid
            buf.append(t); bufw += n
            if bufw >= TARGET:
                flush()
        flush()
        if cw:                                 # and open with the editors' preface, which is neither of them: kept to read, not to be found
            k = wlist[wi]['s']
            while k < len(chunks) and chunks[k][2].strip().lower() in ('', 'preface'):
                k += 1
            skip.update(j for j in range(wlist[wi]['s'], len(chunks)) if re.match(r'\[\d+\]\s', chunks[j][3]))   # their numbered notes
            if k - wlist[wi]['s'] < 80:
                skip.update(range(wlist[wi]['s'], k))
    print(f'{len(wlist)} works, {len(chunks)} passages, {len(skip)} of them editors’ prefaces and notes')

    # the index: BM25 statistics, postings pruned to the passages where each word counts most
    lens, post = [], defaultdict(list)
    for ci, (wi, a, h, t) in enumerate(chunks):
        ws = [x for x in words(h + ' ' + wlist[wi]['title'] + ' ' + t) if x not in STOP and len(x) > 1]
        lens.append(len(ws))
        if ci in skip or len(t.split()) < 25:
            continue                           # signatures, datelines and stray lines: kept to read, not to be found
        for word, tf in Counter(ws).items():
            post[word].append((tf, ci))
    avg = sum(lens) / max(1, len(lens))
    shards = [dict() for _ in range(SHARDS)]
    kept = 0
    for word, ps in post.items():
        df = len(ps)
        if df < 2 and len(word) > 24:
            continue                           # long one-off strings: OCR debris, not words anyone will search
        # rank by the BM25 term weight so pruning keeps the passages where the word matters most
        ps.sort(key=lambda p: -(p[0] * 2.2 / (p[0] + 1.2 * (0.25 + 0.75 * lens[p[1]] / avg))))
        ps = ps[:CAP]
        flat = [df]
        for tf, ci in sorted(ps, key=lambda p: p[1]):
            flat += [ci, tf]
        shards[fnv(word) % SHARDS][word] = flat
        kept += len(ps)
    print(f'{len(post)} words, {kept} postings kept')

    if OUT.exists():
        import shutil
        shutil.rmtree(OUT)
    (OUT / 'c').mkdir(parents=True)
    (OUT / 'i').mkdir()
    tot = 0
    for g in range(0, len(chunks), GROUP):
        b = gzip.compress(json.dumps(chunks[g:g + GROUP], ensure_ascii=False, separators=(',', ':')).encode(), 9, mtime=0)
        (OUT / 'c' / f'{g // GROUP:03d}.gz').write_bytes(b); tot += len(b)
    for s, d in enumerate(shards):
        b = gzip.compress(json.dumps(d, ensure_ascii=False, separators=(',', ':')).encode(), 9, mtime=0)
        (OUT / 'i' / f'{s:04d}.gz').write_bytes(b); tot += len(b)
    (OUT / 'works.json').write_text(json.dumps(wlist, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    (OUT / 'meta.json').write_text(json.dumps({'n': len(chunks), 'avg': round(avg, 2), 'group': GROUP, 'shards': SHARDS, 'lens': lens,
                                               'stop': sorted(STOP)}, separators=(',', ':')), encoding='utf-8')
    print(f'{tot / 1e6:.1f} MB written')
    import pluribus_canon
    canon, lost = pluribus_canon.resolve(wlist, chunks)   # the classic questions, answered by sentences found in the texts just now
    (ROOT / 'librarian' / 'canon.json').write_text(json.dumps({'canon': canon, 'notes': notes(), 'quips': [[k, [x.replace('{works}', str(len(wlist))) for x in l]] for k, l in pluribus_canon.QUIPS], 'kind': pluribus_canon.KIND, 'plain': pluribus_canon.PLAIN, 'grief': pluribus_canon.GRIEF, 'never': pluribus_canon.NEVER}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print(f'{sum(len(r) for _, r in canon)} classic answers' + (', not found: ' + '; '.join(lost) if lost else ''))


def notes():
    """What Pluribus explains in its own words (content/pluribus-notes.txt): [pattern, id, title, searches, points, about nature or not]."""
    out, sci = [], False
    for b in re.split(r'^== ', (ROOT / 'content' / 'pluribus-notes.txt').read_text(encoding='utf-8'), flags=re.M)[1:]:
        head, *l = [x.strip() for x in b.splitlines() if x.strip()]; i, t = [x.strip() for x in head.split('|', 1)]
        sci = (sci or i == 'e_mc2') and i != 'unemploy_future'       # the second half of the file is about nature
        q = next(x[1:].strip() for x in l if x[0] == '?'); s = next((x[1:].strip() for x in l if x[0] == '>'), ''); re.compile(q.replace('’', "'"))
        out.append([q, i, t, [x.strip() for x in s.split(';') if x.strip()], [x for x in l if x[0] not in '?>'], int(bool(sci))])
    return out


def sun(n, width, size=600, r=112):
    """Pluribus's sign: a thread for each writer, all of them running up into one red sun. width(i) is how thick each is."""
    c, out = size / 2, []
    for i in range(n):
        x = 14 + (size - 28) * i / (n - 1); q = (x - c) / c
        out.append(f'<path d="M{x:.1f} {size}C{x:.1f} {size * .7:.0f} {c + q * r * 1.5:.1f} {size * .72:.0f} {c + q * r * .86:.1f} {size * .317 + r * .3:.0f}" stroke-width="{width(i):.1f}"/>')
    return ''.join(out) + f'<circle cx="{c:.0f}" cy="190" r="{r}"/>'


def build_page():
    """librarian/index.html: Pluribus. The question box, the skyline, the answers, and the choice of model."""
    import build_archive as B
    v = lambda f: B._v(f)
    meta = json.loads((OUT / 'meta.json').read_text()); wl = json.loads((OUT / 'works.json').read_text(encoding='utf-8'))
    # the same sign with fewer threads, for a browser tab
    icon = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600"><rect width="600" height="600" fill="#E6DCC6"/><g transform="translate(300 300) scale(.88) translate(-300 -306)"><g fill="none" stroke="#17110C" stroke-linecap="round">'
            + sun(9, lambda i: 20, r=165).replace('<circle', '</g><circle fill="#D3141C"') + '</g></svg>')
    (ROOT / 'assets' / 'pluribus.svg').write_text(icon, encoding='utf-8')
    tries = [('answer', 'Will AI take my job?'), ('answer', 'Why am I always broke?'), ('answer', 'What did Marx learn from the Paris Commune?'), ('compare', 'What is freedom?')]
    dv = hashlib.sha256(b''.join(x.read_bytes() for x in sorted(OUT.rglob('*')) if x.is_file())).hexdigest()[:10]
    cv = hashlib.sha256((ROOT / 'librarian' / 'canon.json').read_bytes()).hexdigest()[:10]
    # where else the same thing is said (tools/near). It only counts if it was made for these passages
    f = ROOT / 'librarian' / 'near' / 'meta.json'; near = int(f.exists() and json.loads(f.read_text())['for'] == hashlib.sha256((OUT / 'works.json').read_bytes() + (OUT / 'meta.json').read_bytes()).hexdigest()[:12])
    if not near: print('  the links between passages are out of date: run tools/near again')
    # what we've put in plain words ourselves (content/plain), by the work's id
    pl = []; (ROOT / 'librarian' / 'plain').mkdir(exist_ok=True)
    for x in wl:
        f = ROOT / 'content' / 'plain' / (x['path'].strip('/').split('/')[-1] + '.txt')
        if f.exists():
            t = json.dumps(dict(l.split('|', 1) for l in f.read_text(encoding='utf-8').splitlines() if l.strip()), ensure_ascii=False, separators=(',', ':'))
            (ROOT / 'librarian' / 'plain' / f"{x['id']}.json").write_text(t, encoding='utf-8'); pl.append(x['id'] + ':' + hashlib.sha256(t.encode()).hexdigest()[:8])
    body = f"""<div class="dk-main pl" data-pluribus data-mode="qwen" data-v="{dv}" data-canon="{cv}" data-plain="{' '.join(pl)}" data-near="{near}" data-prompts="{v('assets/pluribus/prompts.js')}">
  <section class="bs"></section>
  <section class="dk-hero" id="pl-top">
    <canvas class="pl-art" data-art aria-hidden="true"></canvas>
    <h1 class="dk-h1"><span class="pl-word">Pluribus</span> <span class="pl-ver">1.3</span></h1>
    <div class="pl-in">
    <p class="dk-lede">Ask the archive something. Pluribus searches {meta['n']:,} passages from {len(wl)} works, reads the best of them, and answers with their own words and a link to every paragraph it used. Reply if you don’t agree. It runs on your own device, so nobody sees the question unless you switch to Fast, and you can <a href="#pl-take">download it</a> and use it with no connection.</p>
    <form class="pl-ask" data-form>
      <div class="pl-box"><input data-q type="text" enterkeyhint="search" autocomplete="off" maxlength="400" aria-label="Your question" placeholder="Why do I hate my job?" required><button type="submit" data-go>Ask</button></div>
      <div class="pl-fast" data-fast hidden><div role="group" aria-label="Where it’s answered"><button type="button" data-to="" aria-pressed="true">On this device</button><button type="button" data-to="fast" aria-pressed="false">Fast</button></div><p role="status"></p></div>
      <div class="pl-opts"><label><input type="radio" name="pl-way" value="answer" checked>Answer me</label><label><input type="radio" name="pl-way" value="compare">Compare the writers</label><select data-writer aria-label="Which writer"><option value="">All the writers</option></select><button type="button" class="pl-lk" data-again hidden>Start again</button></div>
      <div class="pl-try">{''.join(f'<button type="button" data-try="{k}">{B.esc(t)}</button>' for k, t in tries)}</div>
      <p data-status role="status"></p><div class="pl-bar"><i data-bar></i></div>
    </form>
    </div>
  <div class="pl-sky"><canvas data-sky role="img" aria-label="Every passage in the archive as a small square, stacked into a tower for each writer"></canvas><div class="pl-tip" data-tip hidden></div></div>
  </section>
  <p class="pl-cap">Every square is a passage and every tower a writer, oldest on the left. The biggest is the Collected Works of Marx and Engels. Ask something and you’ll see where the answer comes from, or click a square to read it.</p>
  <section data-thread hidden></section>
  <section class="pl-sec" id="pl-take">
    <h2>Choose your Pluribus</h2>
    <div class="pl-levels" data-qwen></div>
    <div class="pl-take"><button type="button" class="pl-b on" data-take>Download Pluribus</button><p data-told role="status"></p></div><div class="pl-bar"><i data-tbar></i></div>
    <p class="pl-no" data-nogpu hidden>This browser can’t use the graphics chip. Pocket doesn’t need it. The others will run on the processor instead, and they’ll be slow.</p>
    <p class="pl-cap">It brings all {meta['n']:,} passages with it. Once it’s on your phone or computer you can ask it things on a plane, or with the internet switched off. <button type="button" class="pl-lk" data-forget>Take the chosen one off this device</button></p>
  </section>
  <section class="pl-sec">
    <h2>Or bring your own</h2>
    <div class="pl-set">
      <label><input type="radio" name="pl-mode" value="qwen" checked><span><b>Pluribus</b><small>The one you chose above. It’s downloaded once and then runs on this device.</small></span></label>
      <label><input type="radio" name="pl-mode" value="local"><span><b>A model of your own</b><small>If you already run Ollama, LM Studio or llamafile, Pluribus can search and check for that instead.</small></span></label>
    </div>
    <div class="pl-more l"><div class="pl-set"><label class="t">Address<input data-base value="http://localhost:11434" spellcheck="false"></label><label class="t">Model<input data-model value="qwen3:8b" spellcheck="false"></label></div>
      <details><summary>How to set it up</summary><div class="pl-notes">
        <p>Ollama: install it from ollama.com and run <code>ollama pull qwen3:8b</code>. Then start it with <code>OLLAMA_ORIGINS=<span data-origin>https://invariancetech.info</span> ollama serve</code>, which lets this site talk to it. The address above is already right.</p>
        <p>LM Studio: download a model, open the Developer tab, start the server and switch on CORS. The address is <code>http://localhost:1234</code>, and the model is whatever LM Studio calls it.</p>
        <p>llamafile: start it and use <code>http://localhost:8080</code>.</p></div></details></div>
  </section>
  <section class="pl-sec pl-notes">
    <h2>Before you trust it</h2>
    <p>Pluribus Pocket doesn’t write anything. It looks through the archive for the sentences that come closest to your question and shows them to you as they stand. One sentence on its own can be a writer repeating what an opponent said, so follow the link and read around it. The other three write an answer as well, and for that they have an open model called Qwen3 inside, with our search in front of it and a check behind it. Desk has the 1.7B size, Workshop 4B and Institute 8B. Alibaba made them and gives them away under the Apache 2.0 licence, and we use them unchanged. We haven’t trained it on the archive. A trained model would write more like Marx and remember him badly, and then you’d get sentences he never wrote. This one has to look things up.</p>
    <p>Some things it explains itself before it quotes anybody: {len(notes())} of them, from surplus value to black holes. We wrote those. They’re where we stand, and they’re marked as ours, so argue with them. The jokes are ours too.</p>
    <p>If you don’t name a writer, it answers from Marx, Engels, Lenin and the communist left first. On nature it goes to the scientists. Stalin, Mao and the Soviet textbooks are in the archive too, and they come up when you ask for them or compare the writers.</p>
    <p>When it quotes somebody, the page looks for those words in what it read. If they’re there, they’re underlined in red. If they aren’t, they’re struck out. The check can’t tell whether a real quotation is being used to say something the writer didn’t mean, so follow the number and read the paragraph.</p>
    <p>The model comes to you through our own address, so our server can see that somebody downloaded it. If that doesn’t work, the page asks Hugging Face, where the file is kept. The question and the answer stay on your device, unless you use Fast.</p>
    <p>Fast is different. It sends your question, the passages and your last two turns to Cloudflare, where a much bigger open model writes the answer: Gemma 4, made by Google and given away under the Apache 2.0 licence. We don’t write any of it down, and Cloudflare says it doesn’t keep it or train on it. To share it out we count answers under a code made from your address, and that’s thrown away every night. You get 25 a day. When the day’s free answers are gone, Pluribus goes back to the one on your device. If the question’s private, leave Fast off.</p>
    <p>The ones that write can misread a passage. The bigger ones do it less.</p>
    <p>The Collected Works volumes hold Marx, Engels and their editors’ footnotes, and the search can’t always tell a footnote from the text. If a line sounds like a history book, it probably is one, so look at the page.</p>
    <p>Qwen repeats the Chinese government’s line on some history. Holding it to the passages helps. If that bothers you, bring a different model of your own.</p>
    <p>The search covers the English texts. The German Werke aren’t in it yet.</p>
  </section>
</div>
<script src="/assets/pluribus.js?v={v('assets/pluribus.js')}" defer></script>"""
    out = B.page('Pluribus 1.3 · Technical Invariance Authority', 'Ask the archive a question. Pluribus reads the passages that fit, links to every paragraph it used, and strikes out any quotation that isn’t in the text.',
                 '/librarian/', body, script=False, active='Archive', head=f'<script>if(/[?&]beside/.test(location.search)&&parent!==window){{document.documentElement.classList.add("beside");document.write(\'<link rel="stylesheet" href="/assets/beside.css?v={v("assets/beside.css")}">\')}}</script><link rel="icon" type="image/svg+xml" href="/assets/pluribus.svg?v={v("assets/pluribus.svg")}"><link rel="stylesheet" href="/assets/pluribus.css?v={v("assets/pluribus.css")}">')
    out = re.sub(r'<link rel="icon"(?![^>]*pluribus)[^>]*>', '', out)
    # on this page the thing to install is Pluribus, not the whole site
    out = out.replace('href="/manifest.webmanifest"', 'href="/librarian/app.webmanifest"').replace('name="apple-mobile-web-app-title" content="TIA"', 'name="apple-mobile-web-app-title" content="Pluribus"')
    out = re.sub(r'<link rel="apple-touch-icon"[^>]*>', '<link rel="apple-touch-icon" href="/assets/app/pluribus-180.png">', out)
    (ROOT / 'librarian' / 'app.webmanifest').write_text(json.dumps({'name': 'Pluribus', 'short_name': 'Pluribus', 'id': '/librarian/', 'start_url': '/librarian/?source=app', 'scope': '/librarian/',
        'description': f"Ask the archive a question. {meta['n']:,} passages from {len(wl)} works, and it can run on your own device.", 'display': 'standalone', 'background_color': '#E6DCC6', 'theme_color': '#000000', 'lang': 'en', 'categories': ['books', 'education'],
        'icons': [{'src': f'/assets/app/pluribus-{n}.png', 'sizes': f'{n}x{n}', 'type': 'image/png', 'purpose': u} for n, u in ((192, 'any'), (512, 'any'), (512, 'maskable'))]}, ensure_ascii=False, indent=1), encoding='utf-8')
    shell = ['/librarian/'] + list(dict.fromkeys(re.findall(r'<(?:link|script)[^>]*?(?:href|src)="(/assets/[^"]+\.(?:css|js|svg)(?:\?[^"]*)?)"', out))) + ['/assets/pluribus/wllama.js', '/assets/pluribus/prompts.js?v=' + v('assets/pluribus/prompts.js'), '/librarian/app.webmanifest', '/librarian/canon.json?v=' + cv, '/assets/app/pluribus-192.png']
    sw = (ROOT / 'tools' / 'pluribus_sw.js').read_text(encoding='utf-8').replace('__SHELL__', json.dumps(shell)).replace('__DATA__', dv)
    (ROOT / 'librarian' / 'sw.js').write_text(sw.replace('__V__', hashlib.sha256((sw + out).encode()).hexdigest()[:10]), encoding='utf-8')
    (ROOT / 'librarian' / 'index.html').write_text(out, encoding='utf-8')
    B.redirect_stub('/pluribus/', '/librarian/', 'Pluribus', True)


if __name__ == '__main__':
    main()
    build_page()
