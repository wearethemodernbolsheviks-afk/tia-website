import re, glob, collections, sys
FR = {'lafargue-1880-droit-a-la-paresse.txt'}            # French: a space before ; : ! ? is correct there
files = sorted(glob.glob('*.txt'))
# vocabulary of the whole corpus, to judge repairs
vocab = collections.Counter()
for f in files:
    vocab.update(w.lower() for w in re.findall(r"[A-Za-zÀ-ÿ]+", open(f, encoding='utf-8').read()))
def known(w, n=3): return vocab[w.lower()] >= n
log = collections.Counter(); perfile = collections.defaultdict(collections.Counter)
def tally(f, k, n):
    if n: log[k] += n; perfile[f][k] += n
CONJ = {'and', 'or', 'nor', 'to', 'und', 'oder', 'bis', 'as', 'but', 'et', 'ou', 'than', 'with', 'from', 'in', 'resp', 'sowie', 'als', 'zu', 'wie'}
for f in files:
    s0 = s = open(f, encoding='utf-8').read()
    eng = f not in FR and not re.search(r'\b(und|der|die|das)\b', s[:20000]) or s.count(' the ') > s.count(' der ')
    # 1 control characters: the one seen is a lost pound sign before a figure
    s, n = re.subn(r'\x1c(?=\d)', '£', s); tally(f, 'lost £ sign', n)
    s, n = re.subn(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', s); tally(f, 'control characters', n)
    # 2 mojibake
    s, n = re.subn('â€š', ',', s); tally(f, 'mojibake', n)
    # 3 soft hyphens: a word broken at a line end
    s, n = re.subn(r'­\s*(?=[a-zäöüß])', '', s); tally(f, 'soft hyphen join', n)
    s, n = re.subn('­', '', s); tally(f, 'soft hyphen removed', n)
    # 4 apostrophe followed by a space: Marx’ s -> Marx’s
    s, n = re.subn(r"(?<=\w)([’']) (?=(s|t|d|ll|re|ve|m)\b)", r'\1', s); tally(f, 'apostrophe space', n)
    # 6 words split by a line-end hyphen and a space: revolu- tionary -> revolutionary, only when the joined word is common
    def hfix(m):
        a, b = m.group(1), m.group(2)
        if b.lower() in CONJ: return m.group(0)
        j = a + b
        if known(j, 3) and not (known(a, 50) and known(b, 50) and not known(j, 20)): return j
        return m.group(0)
    s2 = re.sub(r'\b([A-Za-zäöüß]{2,})- ([a-zäöüß]{2,})\b', hfix, s); tally(f, 'split word joined', len(re.findall(r'\b[A-Za-zäöüß]{2,}- [a-zäöüß]{2,}\b', s)) - len(re.findall(r'\b[A-Za-zäöüß]{2,}- [a-zäöüß]{2,}\b', s2))); s = s2
    if f not in FR:
        # 7 space before , ; : in running text (not ratios like a : b : : c : d, not French)
        s, n = re.subn(r'(?<=[A-Za-z]) +(?=[,;](\s|$))', '', s); tally(f, 'space before , ;', n)
        s, n = re.subn(r'(?<=[a-z]) +(?=:\s+[a-z])(?![^\n]*: :)', '', s); tally(f, 'space before :', n)
        # 8 a stray full stop: "Lenin ." at a sentence end attaches; "regarding . the" mid-sentence goes
        s, n = re.subn(r'(?<=[a-z]{3}) \.(?=\s+[a-z]{3})', '', s); tally(f, 'stray full stop removed', n)
        s, n = re.subn(r'(?<=[a-z]) \.(?=\s+[A-Z“"]|\s*\n|$)', '.', s); tally(f, 'full stop attached', n)
    # 9 quotation marks set backwards: ”word ...“ -> “word ...”
    s, n = re.subn(r'(^|[\s(\[])”(\w[^“”\n]{0,300}?)“', r'\1“\2”', s, flags=re.M); tally(f, 'backwards quote pairs', n)
    if s != s0 and '--dry' not in sys.argv:
        open(f, 'w', encoding='utf-8').write(s)
print('FIXES'); [print(f'  {k}: {v}') for k, v in log.most_common()]
print('files changed:', len(perfile)); [print('  ', f, dict(c)) for f, c in sorted(perfile.items(), key=lambda x: -sum(x[1].values()))[:12]]
