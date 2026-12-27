"""Capital in motion, volume two, chapters 7 to 17: fast and slow (/capital/fast-and-slow/). Scenes: tools/capital/207.js. Shared parts: capital_motion.py."""
import re
from capital_motion import R, I, D, M, cut, buttons as b, slider as sl, out
VOL, NUM, SLUG, TITLE, LABEL = 2, 207, 'fast-and-slow', 'Fast and slow', 'Volume two, chapters 7 to 17'
GO, W = '#D9A93F', '#B9A98A'
ALT = 'Dots that show how long money takes to come home. Each step describes what they show.'
LEDE = 'The same money can go round ten times in a year or once in ten years. That decides what gets built, which trees get cut down, and roughly how often the whole thing falls over.'
DESC = 'Chapters 7 to 17 of Marx’s Capital, volume two, in moving pictures: machines that lose their value standing still, the ten-year cycle, why nobody plants a forest for money, and how you’d build a railway without a crash. With the eleven chapters in English and German.'
SECT = [('The period and number of turnovers', 'Umschlagszeit und Umschlagszahl'), ('Fixed capital and circulating capital', 'Fixes Kapital und zirkulierendes Kapital'), ('The total turnover and its cycles', 'Der Gesamtumschlag des vorgeschoßnen Kapitals'), ('Theories: the Physiocrats and Adam Smith', 'Theorien: die Physiokraten und Adam Smith'), ('Theories: Ricardo', 'Theorien: Ricardo'), ('The working period', 'Die Arbeitsperiode'),
        ('The time of production', 'Die Produktionszeit'), ('The time of circulation', 'Die Umlaufszeit'), ('How turnover changes what has to be advanced', 'Wirkung der Umschlagszeit auf die Größe des Kapitalvorschusses'), ('The turnover of variable capital', 'Der Umschlag des variablen Kapitals'), ('The circulation of surplus-value', 'Die Zirkulation des Mehrwerts')]
EN_HEADS = [r'CHAPTER %s:' % n for n in ('VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII')]
DE_HEADS = [r'%s KAPITEL' % n for n in ('SIEBENTES', 'ACHTES', 'NEUNTES', 'ZEHNTES', 'ELFTES', 'ZWÖLFTES', 'DREIZEHNTES', 'VIERZEHNTES', 'FÜNFZEHNTES', 'SECHZEHNTES', 'SIEBZEHNTES')]
NOW = [
    ('5 or 6 years', 'is how long Microsoft, Amazon, Alphabet and Meta say the machines they run AI on will last. One fund manager thinks they’ll have stopped earning their keep in three. They’d still switch on.', [('Fortune, 15 April 2026', 'https://fortune.com/2026/04/15/data-centers-hyperscalers-spending-billions-on-hardware-thats-worthless-in-3-years/')]),
    ('$208.7 billion', 'went into new buildings and equipment at those same four companies in three months of 2026. It’s Marx’s railway: all that work and steel goes in now, and what it’s good for comes later.', [('The Motley Fool, on the third quarter of 2026', 'https://www.fool.com/research/ai-companies-spending-on-data-centers/')]),
    ('112 days to 47', 'That’s how long an American chicken lived before it was sold, in 1925 and in 2024. It weighs more than twice as much now. If you can’t speed up the money you speed up the bird.', [('National Chicken Council', 'https://www.nationalchickencouncil.org/?p=162')]),
]
NOWHEAD = 'The same hurry now'
LOST = [
    ('der moralische Verschleiß', 'the virtual wear and tear', 'It’s moral wear, as opposed to physical. A machine gets old because there’s a better one. Later translators kept moral, and it’s a good word for it, since the machine hasn’t done anything wrong.'),
    ('wo der gesellschaftliche Verstand sich immer erst post festum geltend macht', 'where social intelligence does not act until after the fact', 'Post festum is after the party. Everyone’s gone home and society looks round the room and starts to think.'),
    ('eine vollständig verschwindende Größe', 'infinitesimal', 'He says that everything anybody’s ever done to save the forests is a quantity that disappears completely.'),
]
NOTE = r'\[33\] In the manuscript'


def english(L): return [(p, t) for p, t in cut(L, r'PART II: THE TURN', r'PART III: THE REP', r'(PART|CHAPTER) |' + NOTE, 'en')]
def german(L): return [(p, t) for p, t in cut(L, r'^SIEBENTES KAPITEL Um', r'^Dritter Abschnitt Die Rep', r'([A-ZÄÖÜ]+ KAPITEL|\(32\) Im Man)', 'de')]


def steps(x):
    q = x.quote
    x.has('After the lapse of ten years, one can generally buy the same quantity of cars and locomotives for 30,000 pounds sterling', 'for as much as 18 months', 'only after as much as 150 years', 'This requires, say, four months', 'it takes eight months, before the same capital can again serve', '(Since then the Suez canal has revolutionized all this.)', 'the annual rate of surplus-value. In the present case, this is as 5000 to 500, or 1000%', 'How can they continually draw 600 p. st. out of circulation, when they continually throw only 500 p. st. into it?', 'The production of grain extends over nearly a year')
    return [
        ('race', [('Money out and back', GO), ('Still tied up', M)], 'Yarn and a locomotive', f"""<p>Two owners start with the same money. One spins cotton, and at the end of every week he’s sold it and he’s got his money back. The other’s building a locomotive.</p>
          {q('While the building of a locomotive requires three months, that of an ironclad requires one year or more.')}<p>He pays wages every week too, but nothing comes in until the thing’s standing on the rails. So he needs far more money to do the same amount of business.</p>"""),
        ('ten', [('Wages he put up', GO), ('What he makes on them', R)], 'Five hundred pounds, ten times', f"""<p>He puts up £500 for wages. It comes back with another £500 on it, and he sends it out again.</p>{sl('Times round in the year', 'turns', 1, 10, 10)}{out('ten', 6.4)}
          <p>His workers aren’t treated any worse than anybody else’s. Half their day’s unpaid, and that’s the usual. But he only had to find the £500 once. Seen from his desk it looks like a miracle, and he’ll tell you it’s because he moves fast.</p>"""),
        ('wear', [('Still in the machine', M), ('Come home as money', GO)], 'A machine comes home in pieces', f"""<p>The cotton goes out of the door all at once. The machine stays put. A little of what it cost goes out with every bale and comes back as cash.</p>{sl('Years', 'years', 0, 10, 4)}{out('wear', 6.4)}
          {q('It need not be replaced until this period has expired')}<p>So for years he’s got a growing pile of money that isn’t really his to spend. All of them do. It sits in banks, and the banks lend it out.</p>"""),
        ('moral', [('What it’s worth', M), ('What’s gone', '#4A4740')], 'Nobody touched it', f"""<p>He bought £40,000 worth of engines and carriages. Say they’ve been standing in the shed the whole time.</p>{b('When', 'moral', 'The day he bought them', 'Ten years later')}{out('moral', 6.4)}
          {q('competition enforces the introduction of new machinery before the old is worn out')}<p>That’s why they run machines day and night. The race isn’t against rust, it’s against the next model.</p>"""),
        ('cycle', [('Quiet', M), ('Average', I), ('Overspeeding', GO), ('Crisis', R)], 'Every ten years or so', f"""<p>Put those together. Machines last about ten years, and a lot of people bought theirs at the same time, right after the last crash, when everything was cheap.</p>
          {q('a crisis is always the starting point of a large amount of new investments')}<p>So the next one’s already being built. Marx says that’s one of the things underneath it, and he won’t swear to the ten: “it is not a question of any one definite number here”.</p>""" + x.has('it is not a question of any one definite number here')),
        ('wait', [('Somebody’s working', I), ('Waiting', D)], 'Nobody’s working, and it’s still being made', f"""{b('What', 'wait', 'Yarn', 'Corn', 'Shoe lasts', 'Timber')}{out('wait', 6.4)}
          {q('not all time during which capital is engaged in the process of production is necessarily a working time')}<p>You make a profit on people, and while the wood’s drying there aren’t any. So the whole of modern industry pushes at that gap. It wants quicker drying, quicker corn and quicker pigs.</p>"""),
        ('forest', [('Trees', '#7E9A6B')], 'A hundred and fifty years', f"""<p>Some trees take that long. The man who plants them won’t see the money, and neither will his children.</p>{sl('How many years he can wait', 'cut', 5, 150, 30, 5)}{out('forest', 4.8)}
          {q('The development of civilization and of industry in general has ever shown itself so active in the destruction of forests, that everything done by it for their preservation and production, compared to its destructive effect, appears infinitesimal.')}
          <p>If the land were everybody’s, he says, you wouldn’t need capital for it. You’d have to ask {q('simply how much land the community can spare from its cultivated and pasturing area for forestry').replace('<blockquote><p>“', '“').replace('”</p><a', '”. <a').replace('</a></blockquote>', '</a>.')}</p>"""),
        ('sea', [('Goods going out', W), ('Money coming back', GO)], 'Four months there, four months back', f"""<p>He’s sold cloth to India. It’s four months on the water, and then the money’s four months coming home.</p>{b('Way', 'sea', 'Round Africa', 'Through Suez')}{out('sea', 6.4)}
          <p>What does he do in between? He borrows. Nobody can wait eight months, so the sailing time turned into paper that people bought and sold. Marx says it’s one of the places credit came from. Then there’s this, in brackets:</p>{q('(Since then the Suez canal has revolutionized all this.)')}"""),
        ('money', [('What went in', GO), ('The extra', R)], 'Where does the money come from?', f"""<p>Nobody had an answer to this one, says Marx. All the owners together put £500 into circulation, and every year they take £600 out. How can they?</p>{b('Ask', 'ask', 'The workers', 'The other owners', 'Himself')}{out('money', 8)}
          {q('From nothing comes nothing.')}"""),
        ('poor', [('Workers', I), ('Goods for sale', W), ('What they can buy', GO)], 'His workers and everybody else’s', f"""<p>Every owner wants his own people paid as little as possible. He’d like everybody else’s to be well off, because they’re the customers.</p>{sl('Wages', 'wages', 20, 80, 50, 5)}{out('poor', 6.4)}
          <p>It’s a note Marx wrote to himself, to work out later. Goods can’t all be sold, because buying is limited</p>{q('by the consumptive demand of a society in which the majority are poor and must always remain poor')}<p>Raise the wages, then? <a href="/capital/does-it-fit/">He’s got an answer to that too, and it isn’t the one you’d expect.</a></p>"""),
        ('plan', [('In the shop', GO), ('In the railway', M), ('Missing', R), ('Set aside first', I)], 'How to build a railway', f"""<p>For years a railway only takes. The people building it eat, wear out boots and use up iron, and there’s nothing to put back in the shops yet.</p>{b('How', 'plan', 'The way they do it', 'Everybody together')}{out('plan', 8)}
          {q('society must calculate beforehand how much labor, means of production, and means of subsistence it can utilize without injury')}<p>He doesn’t say it’ll be easy. He says it’s a sum, and that you do it first.</p>{q('in capitalist society, where social intelligence does not act until after the fact, great disturbances will and must occur')}"""),
    ]


def about(link):
    return f"""<p>These are chapters 7 to 17 of volume two, the longest and driest part of it. The English is Ernest Untermann’s, Chicago 1907, and every quotation on this page is checked against it word for word when the page is made. The rest of the notes are in <a href="{link}">the archive’s copy</a>.</p>
    <p>The £500 that goes round ten times, the £40,000 of rolling stock, the eighteen months and the eight months are the book’s. The £1,000 machine, how much of the time somebody’s working on corn or timber, how big the trees get and the wages slider are ours, and they’re only there to show the shape of it. So is the trip through Suez: the book gives no number.</p>
    <p>We’ve skipped two chapters where he argues with Adam Smith and Ricardo over what “fixed” means, and nearly all of the arithmetic in chapter 15. Engels himself wrote in a note that Marx had got into a muddle there and given it more weight than it deserves. The figures for today were looked up in December 2026.</p>
    <p>To go on: <a href="/capital/does-it-fit/">chapters 18 to 21, does it fit?</a>, or back to <a href="/capital/round-and-round/">round and round</a>. What it could look like with computers is on <a href="/plan/">the page about the plan</a>.</p>"""
