"""The science shelf of the archive: takes the public-domain texts as downloaded (<folder>/<number>.txt, TeX or HTML for a few; Einstein's
Relativity from marxists.org in <folder>/mia) and writes content/texts/<id>.txt, trimmed to the work itself. The list of people and works
is in content/others.json (group NM-11), written from PEOPLE below. `python3 tools/import_science.py <folder>`"""
import html, json, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ingest_gutenberg import clean
ROOT = Path(__file__).resolve().parents[1]; SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else None
GROUP = {'code': 'NM-11', 'slug': 'scientists', 'title': 'The Scientists', 'blurb': 'Nature, from Archimedes’ levers to Einstein’s clocks: the people who worked out how it goes, in their own words. Marx and Engels read a good many of them.'}
# slug, name, years, place, what they did, [(id, slug, title, year, edition, source number, start, which one, end, blurb)]
P = [
 ('archimedes', 'Archimedes', 'c. 287 BC — 212 BC', 'Syracuse', 'He weighed shapes against each other on an imaginary lever and got their volumes, eighteen centuries before the calculus. A Roman soldier killed him.', [
  ('archimedes-method', 'the-method', 'The Method', 'c. 250 BC', 'Translated from J. L. Heiberg’s German edition by Lydia G. Robinson, Chicago, 1909.', 7825, None, 1, None, 'How he really found things out. He tells Eratosthenes that he first balanced the shapes on a lever and only then wrote the proof.')]),
 ('bacon', 'Francis Bacon', '1561 — 1626', 'London', 'He said knowledge has to be got out of nature by experiment, in order, by many people together. Marx called him the real founder of English materialism.', [
  ('bacon-1620-novum-organum', 'novum-organum', 'Novum Organum', '1620', 'Edited by Joseph Devey, 1902, from the older English translation.', 45988, r'^PREFACE$', 1, r'^END OF “NOVUM ORGANUM”', 'The idols that get in the way of thinking straight, and a method for getting past them.')]),
 ('galileo', 'Galileo Galilei', '1564 — 1642', 'Pisa → Florence', 'He pointed a telescope at the sky and found mountains on the Moon and four moons going round Jupiter. The Church locked him in his house for what followed from it.', [
  ('galileo-1610-sidereal-messenger', 'the-sidereal-messenger', 'The Sidereal Messenger', '1610', 'Translated by Edward Stafford Carlos, London, 1880.', 46036, r'^THE ASTRONOMICAL MESSENGER$', 1, r'^\s*A PART OF THE PREFACE TO', 'What he saw in the winter of 1609 and 1610, night by night, with the drawings described.')]),
 ('harvey', 'William Harvey', '1578 — 1657', 'London', 'He measured how much blood the heart moves in half an hour, saw that the body couldn’t be making that much, and concluded that it goes round.', [
  ('harvey-1628-motion-of-the-heart', 'on-the-motion-of-the-heart', 'On the Motion of the Heart and Blood in Animals', '1628', 'Translated from the Latin by Robert Willis, 1847.', 67065, r'^INTRODUCTION$', 1, r'^  AN ANATOMICAL DISQUISITION$', 'The circulation of the blood, argued from cutting, tying and counting.')]),
 ('hooke', 'Robert Hooke', '1635 — 1703', 'London', 'He ran the experiments for the Royal Society. Looking at a slice of cork through a microscope he saw little boxes, and called them cells.', [
  ('hooke-1665-micrographia', 'micrographia', 'Micrographia', '1665', 'The text of the first edition, London, 1665.', 15491, r'^PREFACE\.$', 1, r'^THE TABLE\.$', 'The point of a needle, a flea, a louse, mould, snow and cork, seen close up for the first time.')]),
 ('huygens', 'Christiaan Huygens', '1629 — 1695', 'The Hague → Paris', 'He said light was a wave, built the pendulum clock, and worked out that Saturn has a ring.', [
  ('huygens-1690-treatise-on-light', 'treatise-on-light', 'Treatise on Light', '1690', 'Translated by Silvanus P. Thompson, London, 1912.', 14725, r'^PREFACE$', 1, r'^INDEX$', 'Light as a disturbance that spreads, like sound, and what that does when it meets glass and crystal.')]),
 ('newton', 'Isaac Newton', '1642 — 1727', 'Cambridge → London', 'Gravity, the laws of motion, the calculus, and the colours in white light. He also ran the Mint and had coiners hanged.', [
  ('newton-1704-opticks', 'opticks', 'Opticks', '1704', 'The fourth edition, London, 1730.', 33504, r"^SIR ISAAC NEWTON'S ADVERTISEMENTS$", 1, None, 'White light is all the colours at once. It ends with thirty-one questions he couldn’t answer.')]),
 ('hutton', 'James Hutton', '1726 — 1797', 'Edinburgh', 'He looked at Scottish rocks and saw that the land is worn into the sea and raised again, over and over. He found no trace of a beginning.', [
  ('hutton-1795-theory-of-the-earth', 'theory-of-the-earth', 'Theory of the Earth, Volume I', '1795', 'The text of the first edition, Edinburgh, 1795.', 12861, r'^CHAPTER I\.$', 1, r'^END OF VOLUME FIRST', 'The book that gave the Earth enough time.')]),
 ('lavoisier', 'Antoine Lavoisier', '1743 — 1794', 'Paris', 'He put everything on the scales before and after, and found that nothing was lost. He named oxygen. He was also a tax collector, and they guillotined him for that.', [
  ('lavoisier-1789-elements-of-chemistry', 'elements-of-chemistry', 'Elements of Chemistry', '1789', 'Translated by Robert Kerr, Edinburgh, 1790.', 30775, r'^PREFACE OF THE AUTHOR\.$', 1, r'^_THE PLATES_$', 'Chemistry with the magic taken out: a list of the elements, and a pair of scales.')]),
 ('faraday', 'Michael Faraday', '1791 — 1867', 'London', 'A blacksmith’s son and a bookbinder’s apprentice, with hardly any mathematics. He found out how to get electricity from a moving magnet, and every power station still does it his way.', [
  ('faraday-1861-candle', 'the-chemical-history-of-a-candle', 'The Chemical History of a Candle', '1861', 'Edited by William Crookes, from lectures given at the Royal Institution.', 14474, r'^LECTURE I\.$', 2, r'^NOTES\.$', 'Six Christmas lectures for children. He lights a candle and gets to the whole of chemistry from there.')]),
 ('lyell', 'Charles Lyell', '1797 — 1875', 'London', 'He taught geologists to explain the past by causes still at work, and gave Darwin the time evolution needs.', [
  ('lyell-1863-antiquity-of-man', 'the-antiquity-of-man', 'The Antiquity of Man', '1863', 'The third edition, as printed in Everyman’s Library, without the editor’s introduction.', 6335, r'^CHAPTER 1\. -- ', 1, r'^NOTES\.$', 'Flint tools next to the bones of mammoths. People have been here far longer than the Bible says.')]),
 ('darwin', 'Charles Darwin', '1809 — 1882', 'Shrewsbury → Down', 'He showed that living things come from other living things, and how: there are more born than can live, they aren’t all the same, and the ones that fit leave more behind. Marx read him in 1860 and wrote to Engels that here was the basis in natural history for their view.', [
  ('darwin-1859-origin-of-species', 'the-origin-of-species', 'On the Origin of Species', '1859', 'The text of the first edition, London, 1859: the one Engels and Marx read.', 1228, r'^INTRODUCTION\.$', 1, r'^INDEX\.$', 'One long argument, as he called it, with pigeons, barnacles, islands and ants.'),
  ('darwin-1871-descent-of-man', 'the-descent-of-man', 'The Descent of Man', '1871', 'The second edition, London, 1874.', 2300, r'^INTRODUCTION\.$', 2, r'^INDEX\.$', 'The part he’d left out: people are in it too. Some of what he says about races and women is the prejudice of his class, and it’s here as he wrote it.')]),
 ('snow', 'John Snow', '1813 — 1858', 'York → London', 'The son of a labourer in a coal yard. He traced cholera to a water pump by going from door to door, before anybody had seen the germ.', [
  ('snow-1855-cholera', 'on-the-mode-of-communication-of-cholera', 'On the Mode of Communication of Cholera', '1855', 'The second edition, London, 1855.', 72894, r'^\s*ON THE\s*\n\s*MODE OF COMMUNICATION OF CHOLERA', 1, r'^\s*THE END\.$', 'Two water companies, the same streets, and eight and a half times the deaths in the houses drinking from the sewer.')]),
 ('lovelace', 'Ada Lovelace', '1815 — 1852', 'London', 'She translated a paper on Babbage’s Analytical Engine and added notes three times as long, with a program in them. It was for a computer nobody had built.', [
  ('lovelace-1843-analytical-engine', 'the-analytical-engine', 'Sketch of the Analytical Engine', '1843', 'The memoir by L. F. Menabrea, translated by Ada Lovelace with her own notes, from Taylor’s Scientific Memoirs.', 75107, 'H', 1, None, 'What a machine like that could do, what it couldn’t, and how to make it work out the Bernoulli numbers.')]),
 ('boole', 'George Boole', '1815 — 1864', 'Lincoln → Cork', 'A shoemaker’s son who taught himself. He turned reasoning into an algebra of ones and noughts, and every computer runs on it.', [
  ('boole-1854-laws-of-thought', 'the-laws-of-thought', 'An Investigation of the Laws of Thought', '1854', 'The text of the first edition, London, 1854.', 15114, 'T', 1, None, 'True is one, false is nothing, and the rest is arithmetic.')]),
 ('tyndall', 'John Tyndall', '1820 — 1893', 'Leighlinbridge → London', 'He measured how gases in the air hold heat in, which is the greenhouse effect, and he told an audience in Belfast that matter was enough.', [
  ('tyndall-1874-belfast-address', 'the-belfast-address', 'The Belfast Address', '1874', 'Delivered to the British Association, with additions, London, 1874.', 75664, r'^ADDRESS,$', 1, r'^.*SPOTTISWOODE AND CO', 'A history of materialism from Democritus to Darwin. The bishops were furious. Marx and Engels discussed it in their letters.')]),
 ('mendel', 'Gregor Mendel', '1822 — 1884', 'Brno', 'A friar who crossed peas for eight years, counted them, and found the laws of inheritance. Nobody noticed until he’d been dead for sixteen years.', [
  ('mendel-1866-plant-hybridisation', 'experiments-in-plant-hybridisation', 'Experiments in Plant Hybridisation', '1866', 'The Royal Horticultural Society’s translation, with William Bateson’s corrections, Cambridge, 1902.', 69362, r'^EXPERIMENTS IN PLANT-HYBRIDISATION', 1, r'^ON HIERACIUM-HYBRIDS', 'Three to one. The whole of genetics starts in this paper.')]),
 ('pasteur', 'Louis Pasteur', '1822 — 1895', 'Dole → Paris', 'He proved that fermentation and rot are the work of living things, and that they come from other living things and never out of nothing.', [
  ('pasteur-1876-studies-on-fermentation', 'studies-on-fermentation', 'Studies on Fermentation', '1876', 'Translated by Frank Faulkner and D. Constable Robb, London, 1879.', 63355, r'^\s*CHAPTER I\.?$', 2, r'^\s*THE END\.$', 'Why beer goes bad. He started it after the war of 1870, to beat the Germans at brewing.')]),
 ('wallace', 'Alfred Russel Wallace', '1823 — 1913', 'Usk → the Malay Archipelago', 'He hit on natural selection by himself, with a fever, on an island. He collected beetles for a living, and ended up a socialist.', [
  ('wallace-1870-natural-selection', 'contributions-to-natural-selection', 'Contributions to the Theory of Natural Selection', '1870', 'The second edition, London, 1871.', 22428, r'^\s*I\.$', 1, r'^INDEX\.?$', 'The two papers that made Darwin hurry, and eight more.')]),
 ('huxley', 'Thomas Henry Huxley', '1825 — 1895', 'Ealing → London', 'He argued Darwin’s case in public when Darwin wouldn’t. He also lectured to working men in the evenings, and Marx and Liebknecht went.', [
  ('huxley-1863-mans-place-in-nature', 'mans-place-in-nature', 'Evidence as to Man’s Place in Nature', '1863', 'On the natural history of the man-like apes, the first of its three essays. London, 1863.', 2931, r'^ON THE NATURAL HISTORY OF THE MAN-LIKE', 1, None, 'What was known about the great apes, and who had made things up about them.')]),
 ('poincare', 'Henri Poincaré', '1854 — 1912', 'Nancy → Paris', 'He found chaos in the three-body problem, and came within a step of relativity. Lenin argued with him in 1908.', [
  ('poincare-1902-science-and-hypothesis', 'science-and-hypothesis', 'Science and Hypothesis', '1902', 'Translated by W. J. Greenstreet, London, 1905.', 37157, 'T', 1, None, 'How much of science is found, and how much of it we choose because it’s convenient.')]),
 ('planck', 'Max Planck', '1858 — 1947', 'Kiel → Berlin', 'In 1900 he had to assume that energy comes in lumps to get a formula to fit. He spent years trying to get out of it, and couldn’t.', [
  ('planck-1909-eight-lectures', 'eight-lectures-on-theoretical-physics', 'Eight Lectures on Theoretical Physics', '1909', 'Delivered at Columbia University. Translated by A. P. Wills, New York, 1915.', 39017, 'T', 1, None, 'Irreversibility, entropy, atoms, radiation and relativity, by the man who’d just broken physics.'),
  ('planck-1920-quantum-theory', 'the-origin-of-the-quantum-theory', 'The Origin and Development of the Quantum Theory', '1920', 'His Nobel lecture. Translated by H. T. Clarke and L. Silberstein, Oxford, 1922.', 33663, 'T', 1, None, 'How he found the quantum, told without any pride in it.')]),
 ('arrhenius', 'Svante Arrhenius', '1859 — 1927', 'Uppsala → Stockholm', 'In 1896 he worked out by hand how much the Earth would warm if we doubled the carbon dioxide in the air. He thought it’d be nice.', [
  ('arrhenius-1908-worlds-in-the-making', 'worlds-in-the-making', 'Worlds in the Making', '1908', 'Translated by H. Borns, New York, 1908.', 69022, r'^\s*PREFACE$', 1, r'^\s*THE END$', 'Volcanoes, suns and the carbonic acid in the air, which the coal we burn is adding to.')]),
 ('curie', 'Marie Curie', '1867 — 1934', 'Warsaw → Paris', 'She took tonnes of ore apart in a shed to get a tenth of a gram of radium, and showed that the radiation comes from the atom itself. It killed her.', [
  ('curie-1903-radio-active-substances', 'radio-active-substances', 'Radio-active Substances', '1903', 'Her doctoral thesis, in the translation printed in the Chemical News, 1903.', 60564, r'^\s*INTRODUCTION\.$', 1, r'^\s*-{20,}\s*$', 'Four years’ work, with what she measured and how.'),
  ('curie-1921-discovery-of-radium', 'the-discovery-of-radium', 'The Discovery of Radium', '1921', 'An address at Vassar College, 14 May 1921.', 61622, r'^\s*THE DISCOVERY OF RADIUM$', 1, None, 'She tells it herself, in ten minutes.')]),
 ('rutherford', 'Ernest Rutherford', '1871 — 1937', 'Nelson → Cambridge', 'He found that the atom’s nearly all empty, with a nucleus in the middle, and was the first to break one on purpose.', [
  ('rutherford-1924-disintegration', 'the-disintegration-of-the-elements', 'The Natural and Artificial Disintegration of the Elements', '1924', 'An address at the centenary of the Franklin Institute, Philadelphia, 1924.', 69551, r'^THE NATURAL\s*\nAND ARTIFICIAL', 1, None, 'What’s inside the nucleus, as far as anybody could tell before the neutron.')]),
 ('einstein', 'Albert Einstein', '1879 — 1955', 'Ulm → Princeton', 'Time runs slower if you’re moving, mass is energy, and gravity is the shape of space. He also wrote an article called “Why Socialism?”', [
  ('einstein-1916-relativity', 'relativity', 'Relativity: The Special and the General Theory', '1916', 'Translated by Robert W. Lawson, London, 1920, from the copy at the Marxists Internet Archive, with the equations typed out again.', 0, 'E', 1, None, 'For people who haven’t got the mathematics. There’s a train, an embankment, and a good deal of lightning.'),
  ('einstein-1922-sidelights', 'sidelights-on-relativity', 'Sidelights on Relativity', '1922', 'Two addresses, translated by G. B. Jeffery and W. Perrett, London, 1922.', 7333, r'^ETHER AND THE THEORY OF RELATIVITY$', 2, None, 'Whether there’s an ether, and whether geometry is about anything.')]),
 ('eddington', 'Arthur Eddington', '1882 — 1944', 'Kendal → Cambridge', 'He went to an island off Africa in 1919 to photograph an eclipse, and the stars were where Einstein had said they’d be. Then he worked out what holds a star up.', [
  ('eddington-1920-space-time-gravitation', 'space-time-and-gravitation', 'Space, Time and Gravitation', '1920', 'The text of the first edition, Cambridge, 1920.', 29782, 'T', 1, None, 'General relativity in words, by the man who’d just checked it.'),
  ('eddington-1927-stars-and-atoms', 'stars-and-atoms', 'Stars and Atoms', '1927', 'The text of the first edition, Oxford, 1927.', 73362, r'^\s*LECTURE I$', 1, r'^\s*FOOTNOTES:$', 'The inside of a star. He guesses that they burn by turning hydrogen into helium.')]),
]
EQ = {'01': "x′ = (x − vt) / √(1 − v²/c²)", '02': "t′ = (t − (v/c²)·x) / √(1 − v²/c²)", '03': "x′ = (c − v)t / √(1 − v²/c²)", '04': "t′ = (1 − v/c)t / √(1 − v²/c²)", '05': '√(1 − v²/c²)', '05a': 'x (beginning of rod) = 0 · √(1 − v²/c²)', '05b': 'x (end of rod) = 1 · √(1 − v²/c²)', '06': '√(1 − v²/c²)', '06a': '√(1 − v²/c²) = 0', '07': "t′ = 1 / √(1 − v²/c²)", '08': '1 / √(1 − v²/c²)', '09': 'W = (v + w) / (1 + vw/c²)', '10': 'W = w + v(1 − 1/n²)', '11': 'n = c/w', '12': 'vw/c²', '13': 'W = (w + v)(1 − vw/c²)', '14': 'w + v(1 − 1/n²)', '15': 'm·v²/2', '16': 'mc² / √(1 − v²/c²)', '17': 'mc² + m·v²/2 + (3/8)·m·v⁴/c² + …', '18': 'v²/c²', '19': 'E₀ / √(1 − v²/c²)', '20': '(m + E₀/c²)c² / √(1 − v²/c²)', '21': '(m + E₀/c²)', '22': 'E₀/c²', '23': '(mc² + E₀) / √(1 − v²/c²)', '24': "t′ = (t − (v/c²)·x) / √(1 − v²/c²)", '25': '√−1·ct', '26': '(acceleration) = (gravitational mass)/(inertial mass) × (intensity of the gravitational field).', '27': 'π · sin(r/R) / (r/R)', '28': 'R² = 2/(κρ)', '29': 'a = (λ + μ)/2', '30': 'b = (λ − μ)/2', '31': "x′ = ax − bct,  ct′ = act − bx   (5).", '32': 'x = (bc/a)·t', '33': 'v = bc/a   (6).', '34': 'Δx = 1/a   (7).', '35': "x′ = a(1 − v²/c²)x", '36': "Δx′ = a(1 − v²/c²)   (7a).", '37': 'a² = 1/(1 − v²/c²)   (7b).', '38': "x′ = (x − vt) / √(1 − v²/c²),  t′ = (t − (v/c²)·x) / √(1 − v²/c²)   (8).", '39': "y′ = y,  z′ = z   (9).", '40': 'r = √(x² + y² + z²) = ct', '41': '+ 24π³a² / (T²c²(1 − e²))', '42': 'a = (1.7 seconds of arc)/Δ', '43': 'ν = ν₀ √(1 − v²/c²)', '44': 'ν = ν₀(1 − ½·v²/c²)', '45': 'ν = ν₀(1 − (1/c²)·ω²r²/2)', '46': 'φ = ω²r²/2', '47': 'ν = ν₀(1 + φ/c²)', '48': '(ν₀ − ν)/ν₀ = (K/c²)·(M/r)'}

def read(n):
    b = (SRC / f'{n}.txt').read_bytes()
    try: return b.decode('utf-8').replace('\r\n', '\n')
    except UnicodeDecodeError: return b.decode('latin-1').replace('\r\n', '\n')

def arg(s, i):
    while i < len(s) and s[i] in ' \n': i += 1
    if i >= len(s) or s[i] != '{': return None, i
    d, j = 0, i
    while j < len(s):
        if s[j] == '\\': j += 2; continue
        d += {'{': 1, '}': -1}.get(s[j], 0); j += 1
        if d == 0: return s[i + 1:j - 1], j
    return None, i

def macro(s, name, n, fn):
    o, i, pat = [], 0, re.compile(r'\\' + name + r'(?![A-Za-z])(?:\s*\[[^\]]*\])?')
    while True:
        m = pat.search(s, i)
        if not m: o.append(s[i:]); return ''.join(o)
        a, j = [], m.end()
        for _ in range(n):
            x, j = arg(s, j); a.append('' if x is None else x)
        o += [s[i:m.start()], fn(*a)]; i = j

def tex(n):
    s = read(n); s = s.split('\\begin{document}', 1)[1]
    for stop in ('\\BackMatter', '\\PGLicense', '\\printindex', '\\end{document}', '\\chapter*{INDEX'): s = s.split(stop)[0]
    s = re.split(r'End of (?:the )?Project Gutenberg|\*{3} ?END OF|END OF (?:THE|THIS) PROJECT|\\small\s*\\pagenumbering', s)[0] if n in (15114, 33663, 39017) else s
    s = re.sub(r'(?<!\\)%.*\n[ \t]*', '', s); s = re.sub(r'(?<!\\)\$\s*\$', ' ', s) if n == 15114 and 0 else s; a = s.find('\\Chapter{First Lecture') if n == 39017 else min([s.find(x) for x in ('\\MainMatter', '\\mainmatter', '\\OtherChapter{Author', '\\Prologue', '\\Chapter{First', '\\chapter[NATURE AND DESIGN') if x in s] or [0]); s = s[a:]
    up = lambda t: re.sub(r'\\[A-Za-z]+\*?|[{}]', '', t).replace('\n', ' ').upper().strip()
    H = lambda *t: '\n\n' + '\n\n'.join('HEADHEAD ' + up(x) for x in t if up(x)) + '\n\n'
    last = lambda *t: t[-1]; none = lambda *t: ''
    for k, c, f in [('PageSep', 1, none), ('Pagelabel', 1, none), ('label', 1, none), ('index', 1, none), ('IndexExtra', 1, none), ('Chg', 2, last), ('Typo', 2, last), ('Reword', 2, last), ('Add', 1, last), ('First', 1, last), ('Foreign', 1, lambda x: '\\emph{' + x + '}'), ('Title', 1, lambda x: '\\emph{' + x + '}'), ('Par', 1, lambda x: '\n\n\\emph{' + x + '}'), ('Paragraph', 1, last), ('Tag', 1, last), ('Dict', 2, lambda x, y: x + ' ' + y),
                    ('OtherChapter', 1, H), ('Part', 2, lambda a, b: H('PART ' + a, b)), ('Chapter', 2, lambda a, b: H(a if 'ecture' in a.lower() else 'CHAPTER ' + a, b)), ('Section', 2 if n == 39017 else 1, lambda *t: H(' '.join(t))), ('Subsection', 1, H), ('ChapRef', 1, lambda x: 'Chapter ' + x), ('Chapref', 1, lambda x: 'Chapter ' + x), ('Pageref', 1, none), ('Figref', 1, lambda x: 'Fig. ' + x), ('Fig', 1, lambda x: 'Fig. ' + x), ('Noteref', 1, none), ('Eqref', 2, lambda a, b: a + ' (' + b + ')'), ('Graphic', 2, none), ('Figure', 2, none), ('includegraphics', 1, none), ('caption', 1, none), ('Quote', 2, lambda a, b: '\\begin{quote}' + a + ' ' + b + '\\end{quote}'), ('AppNote', 2, lambda a, b: '\n\n' + a + ' ' + b), ('chapter', 1, lambda x: H(x)), ('chapter\\*', 1, lambda x: H(x)), ('section\\*', 1, lambda x: H(x)), ('Eq', 1, lambda x: '$' + x + '$'), ('Publine', 1, last), ('Signature', 1, last), ('SetRunningHeads', 1, none), ('protect', 0, none), ('Loosen', 0, none), ('pngcent', 4, none), ('Preface', 0, lambda: H('Preface')), ('Prologue', 0, lambda: H('Prologue')), ('Appendix', 0, lambda: H('Appendix'))]:
        s = macro(s, k, c, f)
    for a, b in {'MainMatter': '', 'mainmatter': '', 'ie': 'i.e.', 'eg': 'e.g.', 'Ditto': '”', 'Neg': '', 'Indent': '', 'QED': '', 'Transl': '[Tr.]', 'dd': 'd', 'frakv': 'v', 'frakK': 'K', 'frakE': 'E', 'frakT': 'T', 'frakH': 'H', 'frakD': 'D', 'frakB': 'B', 'tsum': '\\\\sum', 'const': '\\\\text{const}', 'erg': '\\\\text{erg}', 'cm': '\\\\text{cm}', 'sec': '\\\\text{sec}', 'gr': '\\\\text{gr}', 'Hplus': 'H^+', 'HOminus': 'HO^-', 'logten': '\\\\log', 'ibid': 'ibid.', 'Ibid': 'Ibid.', 'cleardoublepage': '', 'advert': '', 'footnotemark': '', 'dfrac': '\\\\frac', 'tfrac': '\\\\frac', 'displaystyle': '', 'boldsymbol': '', 'deg': '°', 'Magnitude': '', 'First': '', 'SameMark': ''}.items(): s = re.sub(r'\\' + a + r'(?![A-Za-z])\*?', b, s)
    s = re.sub(r'\\begin\{(figure|wrapfigure|table|longtable|picture)\*?\}.*?\\end\{\1\*?\}', '', s, flags=re.S); s = re.sub(r'\\tag\*?\{([^{}]*)\}', r'\\quad (\1)', s)
    s = re.sub(r'\\frac\s*(\d)\s*(\d)', r'\\frac{\1}{\2}', s)
    def flat(m):   # fractions as a/b, so nothing is left as TeX
        q = m
        for _ in range(6):
            i = q.find('\\frac')
            if i < 0: break
            a, j = arg(q, i + 5); b, k = arg(q, j)
            if a is None or b is None: q = q[:i] + q[i + 5:]; continue
            w = lambda x: x if re.fullmatch(r'[\w\\^.\']+(\{\w+\})?', x.strip()) else '(' + x + ')'
            q = q[:i] + w(a) + '/' + w(b) + q[k:]
        return q
    while '\\frac' in s:
        t = flat(s)
        if t == s: break
        s = t
    s = macro(s, 'sqrt', 1, lambda x: '√(' + x + ')')
    s = re.sub(r'\\begin\{(aligned|gathered|split|array|cases)\*?\}(\[\w\])?(\{[^{}]*\})?|\\end\{(aligned|gathered|split|array|cases)\*?\}', ' ', s)
    s = re.sub(r'\\begin\{(align|gather|multline|equation|eqnarray|alignat|displaymath)\*?\}(\{\d+\})?', '\n\n$$', s); s = re.sub(r'\\end\{(align|gather|multline|equation|eqnarray|alignat|displaymath)\*?\}', '$$\n\n', s); s = s.replace('\\[', '\n\n$$').replace('\\]', '$$\n\n')
    def disp(m): return '\n\n' + '\n\n'.join('FORMULA $' + re.sub(r'&|\\(left|right|biggl?|biggr|Biggl?|Biggr|bigl|bigr|big|Big|quad|qquad|,|;|!|nonumber|notag)(?![A-Za-z])', ' ', x).replace('$', '').strip() + '$' for x in re.split(r'\\\\(?:\[[^\]]*\])?', m.group(1)) if re.search(r'\w', x)) + '\n\n'
    s = re.sub(r'\$\$\s*(.*?)\s*\$\$', disp, s, flags=re.S)
    def conv(ps):      # a passage pandoc can't read is taken down by itself, and only its commands are dropped
        r = subprocess.run(['pandoc', '-f', 'latex', '-t', 'plain', '--wrap=none'], input='\\begin{document}\n' + '\n\n'.join(ps) + '\n\\end{document}', capture_output=True, text=True).stdout
        if r.strip() or not ''.join(ps).strip(): return r
        if len(ps) == 1: return tidy(re.sub(r'\\(begin|end)\{\w+\*?\}', ' ', ps[0]).replace('\n', ' ') + ' \\,') + '\n\n'
        h = len(ps) // 2; return conv(ps[:h]) + '\n\n' + conv(ps[h:])
    ps = s.split('\n\n'); t = '\n\n'.join(conv(ps[i:i + 80]) for i in range(0, len(ps), 80))
    t = re.sub(r'^\s*HEADHEAD (.*)$', lambda m: m.group(1).strip().rstrip('.') + '.', t, flags=re.M); t = re.sub(r'^\s*FORMULA (.*)$', lambda m: '| ' + tidy(m.group(1)), t, flags=re.M)
    t = re.sub(r'(?m)^\s*-{10,}.*$|^\s*\d+pt\]?\s*$', '', t)
    t = re.sub(r'(?m)\\+\s*$', '', t)
    return '\n'.join(l if l.startswith('| ') else tidy(l) for l in t.split('\n'))

GREEK = {k: v for k, v in zip('alpha beta gamma delta epsilon varepsilon zeta eta theta vartheta iota kappa lambda mu nu xi pi rho sigma tau upsilon phi varphi chi psi omega Gamma Delta Theta Lambda Xi Pi Sigma Phi Psi Omega'.split(), 'αβγδεεζηθϑικλμνξπρστυφφχψωΓΔΘΛΞΠΣΦΨΩ')}
GREEK.update({'times': '×', 'cdot': '·', 'leq': '≤', 'geq': '≥', 'neq': '≠', 'infty': '∞', 'partial': '∂', 'int': '∫', 'sum': '∑', 'pm': '±', 'rightarrow': '→', 'to': '→', 'dots': '…', 'ldots': '…', 'cdots': '…', 'equiv': '≡', 'approx': '≈', 'propto': '∝', 'nabla': '∇', 'prod': '∏', 'sim': '∼', 'therefore': '∴', 'div': '÷', 'prime': '′', 'lt': '<', 'gt': '>', 'infty': '∞', 'overline': '', 'bar': '', 'dot': '', 'ddot': '', 'vec': '', 'mathbf': '', 'mathrm': '', 'text': '', 'textit': '', 'emph': '', 'left': '', 'right': '', 'quad': ' ', 'qquad': ' ', 'log': 'log', 'sin': 'sin', 'cos': 'cos', 'tan': 'tan', 'lim': 'lim', 'mathfrak': '', 'mathcal': '', 'mathit': '', 'nobreak': '', 'limits': ''})
SUP, SUB = dict(zip('0123456789+-n', '⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻ⁿ')), dict(zip('0123456789+-', '₀₁₂₃₄₅₆₇₈₉₊₋'))
def tidy(l):
    if '\\' not in l and '$' not in l and '_{' not in l and '^{' not in l: return l
    l = l.replace('$', ''); l = re.sub(r'\\([A-Za-z]+)', lambda m: GREEK.get(m.group(1), m.group(1) if len(m.group(1)) < 5 else ''), l)
    for c, T in (('^', SUP), ('_', SUB)): l = re.sub(re.escape(c) + r'(?:\{([^{}]*)\}|(\w))', lambda m: (lambda x: ''.join(T[y] for y in x) if x and all(y in T for y in x) else (c + '(' + x + ')' if len(x) > 1 else c + x))(m.group(1) if m.group(1) is not None else m.group(2)), l)
    return re.sub(r'\\.', ' ', re.sub(r'[{}]', '', l)).replace('  ', ' ').strip()

def einstein():
    out = []; d = SRC / 'mia'
    for f in ['preface'] + [f'ch{i:02d}' for i in range(1, 33)] + [f'ap{i:02d}' for i in range(1, 5)]:
        t = (d / (f + '.htm')).read_bytes().decode('latin-1'); m = re.search(r'<p class="title">(.*?)</p>', t, re.S); part = {'ch01': 'PART I. THE SPECIAL THEORY OF RELATIVITY.', 'ch18': 'PART II. THE GENERAL THEORY OF RELATIVITY.', 'ch30': 'PART III. CONSIDERATIONS ON THE UNIVERSE AS A WHOLE.'}.get(f)
        b = t[t.index('<h3'):]; h = re.search(r'<h3[^>]*>(.*?)</h3>', b, re.S); b = b[h.end():]; b = re.split(r'<p class="(?:next|link|footer|updat)|<hr[^>]*>\s*<p[^>]*>\s*(?:<a|Next)', b)[0]; notes = ''
        b = re.sub(r'<img[^>]+src="pics/eq(\w+)\.gif"[^>]*>', lambda q: ' ' + EQ[q.group(1)] + ' ', b); b = re.sub(r'<img[^>]+table01[^>]*>', '', b); b = re.sub(r'<img[^>]+arrow[^>]*>', '→', b); b = re.sub(r'<img[^>]*>', '', b); b = re.sub(r'<sup>\s*([\d+-]+)\s*</sup>', lambda q: ''.join(SUP.get(x, x) for x in q.group(1)), b); b = re.sub(r'<sub>\s*([\d]+)\s*</sub>', lambda q: ''.join(SUB[x] for x in q.group(1)), b); b = re.sub(r'</?(?:em|i)>', '_', b)
        ps = re.findall(r'<(p|h4|h5|li)([^>]*)>(.*?)</\1>', b, re.S); title = ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', h.group(1))).split())
        if part: out.append(part)
        out.append(title.upper().rstrip('.') + '.')
        for tag, at, x in ps:
            x = ' '.join(html.unescape(re.sub(r'<[^>]+>', '', x)).split()).replace('\xa0', ' ').strip()
            if not x or re.match(r'^(Next|Next:|Relativity: The Special|Table of Contents|Albert Einstein)', x): continue
            out.append('| ' + x if 'equation' in at else x.upper() + '.' if tag[0] == 'h' else x)
    return '\n\n'.join(out)

def lovelace():
    t = subprocess.run(['pandoc', '-f', 'html', '-t', 'plain', '--wrap=none', str(SRC / '75107.txt')], capture_output=True, text=True).stdout; i = re.search(r'^WITH NOTES BY THE TRANSLATOR\.?\s*$', t, re.M); t = t[i.end():]
    return tidy_all(re.split(r'\*\*\* ?END OF', t)[0])
tidy_all = lambda t: '\n'.join(tidy(l) for l in t.split('\n'))

def body(w):
    n, start, k, end = w[5], w[6], w[7], w[8]
    if start == 'E': return einstein()
    if start == 'H': return lovelace()
    if start == 'T' or start is None and n == 7825: return tex(n)
    t = clean(read(n)); m = list(re.finditer(start, t, re.M)) if start else []
    if start and len(m) < k: raise SystemExit(f'{w[0]}: no start {start} ({len(m)})')
    if start: t = t[m[k - 1].start():]
    if end:
        e = re.search(end, t[2000:], re.M)
        if not e: raise SystemExit(f'{w[0]}: no end {end}')
        t = t[:2000 + e.start()]
    t = re.sub(r'\[Sidenote:[^\]]*\]\s*', '', t); t = re.sub(r'\[Illustration[^\]]*\]', '', t); t = re.sub(r'^\s*-{20,}\s*$', '', t, flags=re.M); t = re.sub(r'=([^=\n]{2,80})=', r'\1', t); t = re.sub(r'\s*(?:\* ){4}\*\s*_FINIS\._[\s*]*$', '\n\n_FINIS._', t)
    return t

CUT = {'boole-1854-laws-of-thought': r'\s*THE END\.\s*PROJECT GUTENBERG', 'tyndall-1874-belfast-address': r'\s*LONDON: PRINTED BY\s*$', 'planck-1909-eight-lectures': r'\n\s*TYPOGRAPHICAL ERRORS', 'planck-1920-quantum-theory': r'\s*Alph\s*$', 'eddington-1920-space-time-gravitation': r'\n\s*(?:\[\w\])?INDEX\.?\s*(?:\n|$)|\n\s*Absolute,? [^\n]{0,80}\d+[;,]'}
def main():
    f = ROOT / 'content/others.json'; d = json.loads(f.read_text(encoding='utf-8')); d['groups'] = [g for g in d['groups'] if g['code'] != 'NM-11'] + [GROUP]; d['people'] = [p for p in d['people'] if p['group'] != 'NM-11']; tot = 0
    for slug, name, years, place, role, works in P:
        d['people'].append({'slug': slug, 'name': name, 'years': years, 'place': place, 'group': 'NM-11', 'role': role, 'works': [{'id': w[0], 'slug': w[1], 'title': w[2], 'year': w[3], 'kind': 'hosted', 'lang': 'en', 'edition': w[4], 'key': True} for w in works]})
        for w in works:
            b = re.sub(r'\n{3,}', '\n\n', body(w).replace('\xad', '')).strip(); b = re.split(CUT[w[0]], b)[0].strip() if w[0] in CUT else b; head = f"{w[2].upper()}\n\nby {name}\n\n_{w[9]}_\n\n"; (ROOT / 'content/texts' / (w[0] + '.txt')).write_text(head + b + '\n', encoding='utf-8'); n = len(b.split()); tot += n; print(f'{w[0]:40s}{n:8,d} words  {" ".join(b.split())[:70]!r} … {" ".join(b.split())[-60:]!r}')
    f.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf-8'); print(f'{tot:,} words')
if __name__ == '__main__': main()
