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
import html
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'librarian' / 'data'
sys.path.insert(0, str(ROOT / 'tools'))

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
    wlist, chunks = [], []
    seen = set()
    for wid, path, ptitle, body in pages():
        if wid in seen:
            continue
        seen.add(wid)
        w = works.get(wid, {})
        auth = w.get('author') or path.strip('/').split('/')[1]
        title = w.get('title') or ptitle.split(' · ')[0]
        wi = len(wlist)
        wlist.append({'id': wid, 'title': title, 'author': names.get(auth, auth.replace('-', ' ').title()), 'year': str(w.get('year', '')), 'path': path})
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
    print(f'{len(wlist)} works, {len(chunks)} passages')

    # the index: BM25 statistics, postings pruned to the passages where each word counts most
    lens, post = [], defaultdict(list)
    for ci, (wi, a, h, t) in enumerate(chunks):
        ws = [x for x in words(h + ' ' + wlist[wi]['title'] + ' ' + t) if x not in STOP and len(x) > 1]
        lens.append(len(ws))
        if len(t.split()) < 25:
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


def build_page():
    """librarian/index.html: the question box, the choice of model, and where the answer and its passages appear."""
    import build_archive as B
    v = lambda f: B._v(f)
    tries = ['What did Marx mean by surplus value?', 'Why did Lenin call for smashing the state?', 'What did Bordiga think of democracy?',
             'How did Engels describe the family?', 'What lessons did Marx draw from the Paris Commune?']
    body = f"""<div class="dk-main lb" data-librarian data-mode="qwen">
  <section class="dk-hero" style="padding-bottom: 30px">
    <p class="dk-kick">{B.dm()}Ask the archive{B.dm()}</p>
    <h1 class="dk-h1">The librarian</h1>
    <p class="dk-lede">Ask a question and get an answer drawn only from the texts in this archive, every claim linked to the paragraph it came from. The model runs on your own device: nothing you ask is sent to us or to anyone else.</p>
    <p class="lb-count" data-count>{'{n}'} passages</p>
  </section>

  <form class="lb-ask" data-form>
    <label for="lb-q" class="lb-l">Your question</label>
    <div class="lb-row"><input id="lb-q" data-q type="search" autocomplete="off" placeholder="What did Lenin say about the state?" required><button type="submit" data-go>Ask</button></div>
    <div class="lb-tries"><span>Try</span>{''.join(f'<button type="button" data-try>{B.esc(t)}</button>' for t in tries)}</div>
    <p class="lb-status" data-status aria-live="polite"></p>
    <div class="lb-bar"><i data-bar></i></div>
  </form>

  <section class="lb-out" data-out hidden>
    <div class="lb-answer" data-answer aria-live="polite"></div>
    <h2 class="lb-h" data-srch>The passages the answer may use</h2>
    <ol class="lb-sources" data-sources></ol>
  </section>

  <section class="lb-engine">
    <h2 class="lb-h">Which model answers</h2>
    <div class="lb-modes">
      <label class="lb-mode"><input type="radio" name="lb-mode" value="qwen" checked><span><b>Qwen3, in this browser</b><small>An open model from Alibaba (Apache 2.0), downloaded once from the model host and kept by your browser. Runs on your graphics chip. Needs Chrome or Edge on a computer, or a recent phone.</small></span></label>
      <label class="lb-mode"><input type="radio" name="lb-mode" value="local"><span><b>A model on this computer</b><small>Bigger and better models through Ollama, LM Studio or llamafile, if you have one running.</small></span></label>
      <label class="lb-mode"><input type="radio" name="lb-mode" value="search"><span><b>No model: just find the passages</b><small>Instant, works everywhere, and nothing to download.</small></span></label>
    </div>
    <p class="lb-warn" data-nogpu hidden>This browser can’t run a model itself (no WebGPU). Use Chrome or Edge on a computer, choose a model on this computer, or search the passages without one.</p>
    <div class="lb-qwen"><div class="lb-mdls" data-qwen></div><button type="button" class="lb-small" data-forget>Remove the chosen model from this browser</button></div>
    <div class="lb-local">
      <div class="lb-two"><label>Address<input data-base value="http://localhost:11434" spellcheck="false"></label><label>Model<input data-model value="qwen3:8b" spellcheck="false"></label></div>
      <details class="lb-how"><summary>Using a model on this computer</summary>
        <p><b>Ollama.</b> Install it from ollama.com, then run <code>ollama pull qwen3:8b</code>. Let this site talk to it by starting it with <code>OLLAMA_ORIGINS=<span data-origin>https://this-site</span> ollama serve</code> (or set OLLAMA_ORIGINS in its settings). Address <code>http://localhost:11434</code>, model <code>qwen3:8b</code>.</p>
        <p><b>LM Studio.</b> Download a Qwen model, open the Developer tab, start the server and switch on CORS. Address <code>http://localhost:1234</code>, model as LM Studio names it.</p>
        <p><b>llamafile.</b> One file that runs anywhere with nothing to install. Start it and use address <code>http://localhost:8080</code>.</p>
        <p>Larger models answer better: Qwen3 14B or 32B if your machine has the memory.</p>
      </details>
    </div>
  </section>

  <section class="lb-notes">
    <h2 class="lb-h">Read this once</h2>
    <ul>
      <li><b>It answers from the archive, not from the world.</b> The librarian finds the passages that best match your question, and the model is told to use only those and to cite them. If the passages don’t answer the question, it should say so.</li>
      <li><b>It can still be wrong.</b> Small models misread, and every model can put words in a writer’s mouth. The numbers link to the exact paragraph: check anything that matters there.</li>
      <li><b>Qwen comes from China and carries the Chinese state’s line</b> on some history, from Tiananmen to the Cultural Revolution. Held to the archive’s passages that matters less here, but it does not go away. If you run a model on your own computer you can choose another, such as Mistral or OLMo.</li>
      <li><b>Private by design.</b> The search runs in your browser. The model runs on your device. Your questions are not stored or sent anywhere.</li>
      <li><b>English texts only, for now:</b> the German Werke are not in this index yet.</li>
    </ul>
  </section>
</div>
<script src="/assets/librarian.js?v={v('assets/librarian.js')}" defer></script>"""
    meta = json.loads((OUT / 'meta.json').read_text())
    body = body.replace("{'{n}'}", f"{meta['n']:,}")
    out = B.page('The librarian · Technical Invariance Authority', 'Ask the archive a question and get an answer from its texts, with every claim linked to its source.',
                 '/librarian/', body, script=False, active='Archive', head=f'<link rel="stylesheet" href="/assets/librarian.css?v={v("assets/librarian.css")}">')
    (ROOT / 'librarian' / 'index.html').write_text(out, encoding='utf-8')


if __name__ == '__main__':
    main()
    build_page()
