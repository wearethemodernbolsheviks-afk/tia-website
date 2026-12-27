"""Capital in motion, volume two, chapters 18 to 21: does it fit? (/capital/does-it-fit/). Scenes: tools/capital/218.js. Shared parts: capital_motion.py."""
import re
from capital_motion import R, I, D, M, cut, buttons as b, slider as sl, out
VOL, NUM, SLUG, TITLE, LABEL = 2, 218, 'does-it-fit', 'Does it fit?', 'Volume two, chapters 18 to 21'
GO, W = '#D9A93F', '#B9A98A'
ALT = 'Dots in two heaps, the things that make things and the things people live on, and what has to pass between them. Each step describes what they show.'
LEDE = 'One factory can sell its yarn and buy its coal, and that’s that. But somebody has to have made the coal, and somebody has to want the yarn. These are some of the last pages Marx wrote for Capital. He adds up everything everybody makes in a year and asks whether it can possibly come out even.'
DESC = 'Chapters 18 to 21 of Marx’s Capital, volume two, in moving pictures: everything a country makes in a year in six numbers, who has to buy what from whom, why it only fits by accident, and what he said about crises and higher wages. With the four chapters in English and German.'
SECT = [('Introduction', 'Einleitung'), ('Former discussions of the subject', 'Frühere Darstellungen des Gegenstandes'), ('Simple reproduction', 'Einfache Reproduktion'), ('Accumulation and expanded reproduction', 'Akkumulation und erweiterte Reproduktion')]
EN_HEADS = [r'CHAPTER XVIII:|PART III', r'CHAPTER XIX:', r'CHAPTER XX:', r'CHAPTER XXI:']
DE_HEADS = [r'ACHTZEHNTES KAPITEL', r'NEUNZEHNTES KAPITEL', r'ZWANZIGSTES KAPITEL', r'EINUNDZWANZIGSTES KAPITEL']
NOWHEAD = 'Does it fit now?'
NOW = [
    ('1,908 to 638', 'The world’s factories can turn out 1,908 gigawatts of solar panels in 2026, and 638 are expected to go up. Nobody thinks we’ve got too much sun.', [('pv magazine, 28 August 2026', 'https://pv-magazine-usa.com/2026/08/28/global-pv-additions-forecast-to-reach-638-gw-in-2026')]),
    ('40%', 'of what China produces in a year is bought by its own households. That was in 2024, and it was 35% in 2010. The rest is mostly built, used by the state or sold abroad.', [('Peterson Institute, December 2025', 'https://www.piie.com/sites/default/files/2025-12/pb25-7.pdf')]),
    ('45.8%', 'of everything Americans spent in 2025 was spent by the richest tenth, by one estimate. The economist who worked it out says he wouldn’t swear to the figure, only that it’s been going up. If they stop, a lot of cooks and drivers go home.', [('Bloomberg, 7 April 2026', 'https://www.bloomberg.com/opinion/articles/2026-04-07/the-k-shaped-economy-s-defining-statistic-has-some-problems'), ('Advisor Perspectives, 7 April 2026', 'https://www.advisorperspectives.com/articles/2026/04/07/k-shaped-economys-statistic-problems')]),
]
LOST = [
    ('Solche Art Überproduktion ist gleich mit Kontrolle der Gesellschaft über die gegenständlichen Mittel ihrer eignen Reproduktion', 'This sort of reproduction may take place when society controls the material requirements of its own reproduction', 'This one’s a real mistake. Marx says overproduction. A society that’s in charge of its own affairs makes too much on purpose, so there’s always some in the cupboard. The first English edition lost the over, and the point went with it.'),
    ('immer nur als Sturmvogel einer Krise', 'always as a harbinger of a coming crisis', 'It’s a stormy petrel, the little seabird that sailors saw just before the weather turned. So that’s what a good year for wages is.'),
    ('Schwindelblüte', 'bogus prosperity', 'Schwindel is a swindle, and it’s also what you feel at the top of a ladder. Blüte is blossom.'),
    ('diese Arbeiter selbst sind pro tanto Luxusartikel', 'these laborers are themselves luxuries', 'He means the servants. “To that extent luxury articles”, it says, like an entry in a customs form.'),
]


def english(L): return [(p, t) for p, t in cut(L, r'PART III: THE REP', r'\[57\] From here', r'(PART|CHAPTER) |[IVX]+\. |\(?\d+\)?\. ', 'en') if not t.startswith('[58]')]
def german(L): return [(p, t) for p, t in cut(L + [('p0', 'ENDE')], r'^ACHTZEHNTES KAPITEL', r'^ENDE$', r'([A-ZÄÖÜ]+ KAPITEL|[IVX]+\. |\d+\. )', 'de')]


def steps(x):
    q = x.quote
    x.has('I. 4000 c+1000 v+1000 s=6000 means of production. II. 2000 c+ 500 v+ 500 s=3000 articles of consumption', 'Total value 9000', 'four years of reproduction on an expanded scale', 'has risen from 5400 c + 1750 v = 7150', 'The consumed surplus-value was originally 500 for I and 535 for II', 'permit the working class to enjoy that relative prosperity only momentarily')
    return [
        ('all', [('Everybody’s goods', W), ('Yours', R)], 'All of it at once', f"""<p>Up to now it’s been one man and his mill. When the yarn was sold it was off the page. But somebody bought it, with money they got from selling something, and they needed something too.</p>
          <p>So stand further back. Here’s a whole country’s work for a year, in a heap. Where does each thing go, so that next year can start?</p>"""),
        ('two', [('Used up in making it', M), ('Wages', GO), ('Profit', R)], 'Two heaps', f"""<p>There are millions of different things. For this he only needs to sort them into two. There’s stuff for making things with, like coal and looms and steel, and there’s stuff people live on.</p>{b('Look at', 'two', 'Making things', 'Living')}{out('two', 6.4)}
          <p>The numbers are millions of anything you like. They’re made up, and he picked them to be easy.</p>"""),
        ('swap', [('Used up', M), ('Wages', GO), ('Profit', R)], 'Three handovers', f"""<p>The first heap is all steel and coal, and you can’t eat it. The second’s all bread and shirts, and you can’t mend a loom with those. So:</p>{b('Follow', 'swap', 'Bread for bread', 'Steel for steel', 'Across')}{out('swap', 8)}
          <p>That last one’s the hinge. What the steel people earn has to be exactly as much as what the bread people wear out.</p>"""),
        ('try', [('Going across', I), ('Traded', GO), ('Left over', R)], 'Move it a little', f"""<p>Nobody arranges that. There’s no office where the bread people ring the steel people. Everyone guesses.</p>{sl('What the first heap has to trade', 'fit', 1400, 2600, 2000, 50).replace('>2000<', '>2,000<')}{out('try', 6.4)}
          {q('a balance is an accident under the crude conditions of this production')}<p>It isn’t that anyone’s been stupid. Each of them ran his own business perfectly well.</p>"""),
        ('smith', [('Wages and profit', GO), ('Used up', M)], 'It’s wages all the way down', f"""<p>Adam Smith thought you didn’t need the first heap. The price of bread is wages, profit, and some wheat. The wheat’s price is wages, profit and a plough. The plough’s is wages, profit and iron. Go back far enough and it’s all wages and profit.</p>{sl('Steps back', 'back', 0, 9, 1)}{out('smith', 6.4)}
          {q('He refers us from one line of production to another, and from that to a third.')}<p>It never runs out. If you believe Smith a country could eat everything it makes, every year, and nobody would notice that the machines were gone.</p>"""),
        ('luxury', [('Bread and shirts', W), ('Champagne', GO), ('Out of work', R)], 'Somebody has to buy the champagne', f"""<p>The second heap has two halves as well. There’s what everybody needs, and there’s what only the owners can afford. The people who make the second kind live on the owners’ good mood.</p>{b('Times', 'lux', 'Good', 'Bad')}{out('luxury', 6.4)}
          {q('Every crisis momentarily lessens the consumption of luxuries.')}<p>Then the cooks and the coachmen can’t buy bread, so the bakers are stuck with it.</p>"""),
        ('bird', [('Wages', GO), ('Crisis', R)], 'Would higher wages fix it?', f"""<p>People say crises happen because the workers can’t afford to buy what they’ve made. Marx has no patience with it. Of course it wasn’t sold. That’s what the word means.</p>
          {q('crises are precisely always preceded by a period in which wages rise generally and the working class actually get a larger share of the annual product intended for consumption')}
          <p>So by that reasoning the good years should cure it, and the good years are when it comes. It’s no argument against higher wages. Take them. But you can’t pay people enough to make this thing run smoothly.</p>"""),
        ('renew', [('Still going', M), ('Worn out this year', R), ('New ones made', GO), ('Spare', I)], 'Too much, on purpose', f"""<p>Looms don’t die evenly. Some years a few go, some years a lot. The people who make looms can’t know.</p>{sl('Looms that go this year, out of a hundred', 'dead', 2, 20, 10)}{b('Who’s deciding', 'renew', 'The market', 'Everybody together')}{out('renew', 8)}
          {q('Such a surplus is not an evil in itself, but it is an evil under the capitalist system of production.')}<p>You’d want spare looms, and a cellar full of grain. Here a full cellar’s a disaster and people get sacked over it.</p>"""),
        ('grow', [('Things to make things', M), ('Things to live on', W)], 'And now it has to grow', f"""<p>Standing still was only to get the idea. An owner who eats all his profit won’t last, so he puts half of it back.</p>{sl('Years', 'grow', 0, 5, 0)}{out('grow', 6.4)}
          <p>It can go up like that for ever, on paper. Every year both sides have to grow by just the right amount, and without a word to each other.</p>
          {q('The complicatedness of this process presents so many opportunities for abnormal deviations.')}"""),
        ('stop', [('What he wrote', I)], 'It stops here', f"""<p>There’s no conclusion. In the middle of an argument about who’s holding on to whose money, the notebook runs out. He was ill. Engels said you could see it in these pages.</p>
          <p>It’s an odd place to end, and a good one. He’s got a whole society on one sheet of paper: what it uses up, what it lives on, and what has to go where. He was showing why it can’t work this way. You could also read it as the first page of a plan.</p>"""),
    ]


def about(link):
    return f"""<p>These are chapters 18 to 21 of volume two, the end of the book. The English is Ernest Untermann’s, Chicago 1907, and every quotation on this page is checked against it word for word when the page is made. The notes are in <a href="{link}">the archive’s copy</a>.</p>
    <p>The 9,000 and the way it’s split are Marx’s, and so is the growing example. The old edition has a slip in the fourth year, where 2,129, 1,065 and 1,065 are added up to 4,249, so our total there is ten higher than the printed one. The slider that upsets the balance, the hundred looms and the steps back from the loaf of bread are ours.</p>
    <p>People have fought over these pages ever since. Some read them as proof that capitalism could go on growing for ever, and Rosa Luxemburg wrote a whole book to say it couldn’t. We haven’t settled it here. The figures for today were looked up in December 2026.</p>
    <p>Back to <a href="/capital/fast-and-slow/">fast and slow</a>, or to <a href="/capital/">the start</a>. What planning like this could look like now is on <a href="/plan/">the page about the plan</a>.</p>"""
