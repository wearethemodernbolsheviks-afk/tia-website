"""Capital in motion, chapters 16 to 22: wages (/capital/wages/). Scenes: tools/capital/16.js. Shared parts: capital_motion.py."""
import re
from capital_motion import R, I, D, M, buttons as b, slider as sl, out, cut
NUM, SLUG, TITLE = 16, 'wages', 'Wages'
LABEL = 'Chapters 16 to 22'
GO = '#D9A93F'
NOWHEAD = 'Your payslip now'
ALT = 'Dots that turn into hours, pence and people as you read. Each step describes what they show.'
LEDE = 'You worked so many hours and you got so much for them. It’s on the slip, it adds up, and nothing in the whole book annoys Marx as much. These chapters are about how a day that’s half unpaid gets to look like a day that’s paid.'
DESC = 'Chapters 16 to 22 of Marx’s Capital in moving pictures: the teacher in the sausage factory, what a payslip doesn’t say, pay by the hour, overtime, pay by the piece, the middlemen, and why the dearest workers can be the cheapest. With the whole text in English and German.'
SECT = [('Longer or harder', 'Absoluter und relativer Mehrwert'), ('Three things that can change', 'Größenwechsel von Preis der Arbeitskraft und Mehrwert'), ('How to hide a percentage', 'Verschiedne Formeln für die Rate des Mehrwerts'), ('How pay gets to look like pay for work', 'Verwandlung von Wert der Arbeitskraft in Arbeitslohn'), ('By the hour', 'Der Zeitlohn'), ('By the piece', 'Der Stücklohn'), ('In other countries', 'Nationale Verschiedenheit der Arbeitslöhne')]
EN_HEADS = [r'^PART V:', r'^CHAPTER SEVENTEEN', r'^CHAPTER EIGHTEEN', r'CHAPTER NINETEEN', r'^CHAPTER TWENTY:', r'^CHAPTER TWENTY-ONE', r'^CHAPTER TWENTY-TWO']
DE_HEADS = [r'VIERZEHNTES', r'F\w+ZEHNTES', r'SECHZEHNTES', r'SIEBZEHNTES', r'ACHTZEHNTES', r'NEUNZEHNTES', r'ZWANZIGSTES']

NOW = [
    ('1.25 million', 'people in Britain have a job that doesn’t promise them any hours at all. That was the count for July to September 2026 and it’s the most there have ever been. A law against the worst of it is supposed to start in 2027.', [('Work Foundation, from Office for National Statistics figures', 'https://www.lancaster.ac.uk/work-foundation/news/zero-hour-contracts-hit-new-high-as-workers-await-clarity-on-new-rights')]),
    ('£22.20 to £19.06', 'is what happened to an hour’s driving for Uber in London the year after the app started setting each fare separately. That’s after inflation, and before petrol.', [('University of Oxford study, reported by HRD', 'https://www.hcamag.com/au/specialisation/payroll/uber-knows-exactly-how-little-it-can-pay-its-drivers-that-is-the-point/582206')]),
    ('25% to 29%', 'is how Uber’s usual cut moved in the same study. On some trips it took more than half. The researchers worked with the drivers, on a million and a half trips.', [('University of Oxford', 'https://www.cs.ox.ac.uk/news/2455-full.html')]),
    ('One in three', 'rich countries still had lower real wages in 2026 than five years before. The number on the slip went up. What it buys didn’t.', [('OECD, July 2026', 'https://www.oecd.org/en/about/news/press-releases/2026/07/oecd-job-markets-remain-strong-but-real-wages-are-lagging.html?wcmmode=disabled')]),
    ('52.8%', 'of what American businesses make goes on paying people. When Marx says they divide it between them, this is the dividing.', [('MASEconomics, from Bureau of Labor Statistics figures', 'https://maseconomics.com/labor-share-of-income-record-low/')]),
    ('Over $50 billion', 'a year is taken out of low-paid workers’ wages in America against the law. That’s on top of everything on this page, which is all perfectly legal.', [('Economic Policy Institute', 'https://www.epi.org/publication/nearly-1-billion-in-stolen-wages-was-recovered-for-workers-in-2025/')]),
]

LOST = [
    ('Die Form des Arbeitslohns löscht also jede Spur', 'The wage form thus extinguishes every trace', 'The German word is Arbeitslohn, pay for work. So the mistake he spends a whole chapter on is already in the word, every time a German picks up a payslip. “Wage” doesn’t give it away like that.'),
    ('wenn er nicht nur Kinderköpfe bearbeitet, sondern sich selbst abarbeitet', 'when, in addition to belabouring the heads of his scholars, he works like a horse', 'He works on the children’s heads and works himself into the ground, and in German it’s nearly the same verb. The translators found “belabouring” for the first half and had to fetch a horse for the second.'),
    ('alle apologetischen Flausen der Vulgärökonomie', 'all the apologetic shifts of the vulgar economists', 'Flausen are the silly ideas you tell a child to get out of its head. He isn’t accusing them of being cunning.'),
    ('handgreiflich sinnlich', 'in the clearest possible way', 'So plain you could put your hand on it, says the German. There was a ditch between the peasant’s field and the lord’s, and you could stand on one side of it.'),
    ('die Naturnotwendigkeit der Arbeit', 'the natural burden of labour', 'In German work’s a necessity, like eating. The English makes it a burden. That’s a bigger difference than it looks, because he isn’t promising anyone a world with no work in it.'),
]


def english(L):
    got = []
    for p, t in cut(L, r'PART V: THE PRODUCTION OF ABS', r'^PART VII', r'(PART|CHAPTER) ', 'en'):
        if t in ('NOTE', 'Andy Blunden (2002)') or got and len(t) < 160 and re.sub(r'\W', '', t)[:60] in re.sub(r'\W', '', got[-1][1]): continue        # formulas that the copy prints twice
        got.append((p, t))
    return got


def german(L): return cut(L, r'^VIERZEHNTES KAPITEL', r'^EINUNDZWANZIGSTES KAPITEL', r'(\w+ Abschnitt|\w+ KAPITEL)', 'de')


def steps(x):
    q = x.quote
    x.has('Suppose now such an eastern bread-cutter requires 12 working hours a week', 'furnish 5 days of surplus-labour', 'the English agricultural labourer gets only 1/4', 'which gives a rate of exploitation of 300%', 'It falls to 3d. as soon as the working-day rises to 12 hours, to 2 2/5d as soon as it rises to 15 hours', 'the price of one hour of the 12 hours’ working-day is 3d., say the value-product of half a working-hour, whilst the price of the over-time working-hour is 4d.',
          'rational revolt in 1860 of the London labourers, employed in the building trades', 'The labourer receives 1 ½d. per piece, and thus earns in 12 hours 3 shillings', '48 by 3/4d. = 3s.', 'France · one person to 14 spindles', 'Great Britain · one person to 74 spindles', '“sweating system.”', 'the labourer advances his labour gratuitously to the capitalist during, say one week')
    return [
        ('school', [('The school, or the other thing', M), ('What comes out', I), ('For the owner', R)], 'The teacher and the sausage', f"""<p>What’s productive work? Teaching children is useful, but that isn’t what counts here. Suppose somebody owns the school and it’s there to make him money.</p>{b('He owns', 'school', 'A school', 'A sausage factory')}
          {q('That the latter has laid out his capital in a teaching factory, instead of in a sausage factory, does not alter the relation.')}<p>If there’s something left over for the owner, you’re productive. He says it’s no privilege, it’s bad luck.</p>"""),
        ('bread', [('Earning his keep', I), ('His own time', GO), ('For somebody else', R)], 'Bread that grows on trees', f"""<p>In the islands east of Java, he’s read, there’s a palm tree full of flour. You cut it down, wash the inside, and there’s your bread. Say a man there needs twelve hours a week for everything.</p>{b('His week', 'bread', 'As it is', 'With an employer')}{out('bread', 6.4)}
          {q('Nature’s direct gift to him is plenty of leisure time.')}<p class="n">Each block is two hours of a six-day week.</p>"""),
        ('three', [('Her pay', I), ('His', R)], 'Three things to pull', f"""<p>How long she works, how hard, and how cheaply she can be kept going. Everything an employer does about pay comes down to one of these.</p>{sl('Hours in the day', 'day', 6, 16, 12)}{sl('How hard, compared with normal', 'pace', 1, 2, 1, .25)}{sl('Hours it takes to make what she lives on', 'need', 3, 10, 6)}{out('three', 6.4)}<p class="n">A block is an hour’s ordinary work.</p>"""),
        ('all', [('Work', I), ('Your own', GO)], 'If everybody did some', f"""<p>There’s a page in the middle of the arithmetic where he stops and says something else. A certain amount has to be done. The more of us do it, the less each of us has to.</p>{sl('How many of us are working', 'all', 25, 100, 50, 5)}{out('all', 4.8)}
          {q('the time at its disposal for the free development, intellectual and social, of the individual is greater, in proportion as the work is more and more evenly divided among all the able-bodied members of society')}<p class="n">We’ve said three hours a day a head is what’s needed. That’s our number, to make the clock move.</p>"""),
        ('half', [('Paid', I), ('Unpaid', R)], 'Half, or all of it again', f"""<p>Six hours for her, six for him. How much is he getting? It depends what you put it over.</p>{b('Whose day', 'job', 'The spinner', 'The farm worker')}{b('Compared with', 'over', 'The whole day', 'What she’s paid')}{out('half', 6.4)}
          {q('Capital, therefore, is not only, as Adam Smith says, the command over labour. It is essentially the command over unpaid labour.')}"""),
        ('slip', [('Paid', I), ('Unpaid', R), ('Not at work', D)], 'What it says on the slip', f"""<p>Twelve hours, three shillings. That’s threepence an hour. Every hour’s on it, and every hour’s got its threepence.</p>{b('The day', 'slip', 'On the slip', 'In the workshop')}{out('slip', 6.4)}
          {q('The wage form thus extinguishes every trace of the division of the working-day into necessary labour and surplus-labour, into paid and unpaid labour. All labour appears as paid labour.')}"""),
        ('kinds', [('Looks paid', I), ('Looks unpaid', R)], 'The serf, the slave and you', f"""<p>All three of them work half the week for themselves and half for somebody else. Look at how it looks.</p>{b('Who', 'kind', 'The serf', 'The slave', 'You')}{out('kinds', 7.9)}
          {q('There the property-relation conceals the labour of the slave for himself; here the money-relation conceals the unrequited labour of the wage labourer.')}"""),
        ('lend', [('Days you’ve done', R), ('Days to go', D)], 'You’re lending him money', f"""<p>People say the boss takes the risk and pays you up front. Does he? You work first. He pays you afterwards.</p>{sl('Payday comes after this many days', 'lend', 1, 31, 7)}{out('lend', 4.8)}<p>John Stuart Mill noticed this too, and decided it made the worker a kind of capitalist. Marx had some respect for Mill, but he couldn’t let that go.</p>
          {q('On the level plain, simple mounds look like hills; and the imbecile flatness of the present bourgeoisie is to be measured by the altitude of its great intellects.')}"""),
        ('hour', [('Three shillings', I)], 'By the hour', f"""<p>It takes three shillings to live. If you’re paid three shillings a day, then what an hour’s worth depends on how many of them he can fit in.</p>{sl('Hours in the day', 'hour', 8, 16, 10)}{out('hour', 4.8)}
          {q('the longer the working-days, in any branch of industry, the lower are the wages')}<p>It goes round in a circle. The less an hour pays, the more hours you need, and the more hours there are about, the less they pay.</p>"""),
        ('zero', [('What you got', I), ('What he got', R), ('What you’re short', D)], 'He’ll text you', f"""<p>Now he doesn’t promise you a day at all. He pays threepence for each hour he happens to want you, which is the proper rate, nobody can complain.</p>{sl('Hours he wants you today', 'zero', 0, 14, 5)}{out('zero', 6.4)}
          {q('He can annihilate all regularity of employment, and according to his own convenience, caprice, and the interest of the moment, make the most enormous overwork alternate with relative or absolute cessation of work.')}<p>That’s from 1867. The London builders had come out against it in 1860.</p>"""),
        ('extra', [('Paid', I), ('Unpaid', R)], 'Time and a third', f"""<p>Overtime’s better paid. An ordinary hour makes sixpence and she gets three of them. For overtime she gets four.</p>{sl('Hours of overtime', 'extra', 0, 4, 2)}{out('extra', 4.8)}
          <p>He thinks he’s being generous, and he charges the customer for it. It hasn’t crossed his mind that there’s unpaid work in the ordinary hours too. He just thinks of that as the day.</p>"""),
        ('cheap', [('Flour, coal', M), ('Wages', I), ('Unpaid', R)], 'Why it’s so cheap', f"""<p>A baker who works his men sixteen hours has got something up his sleeve. Part of what they make cost him nothing, so he can leave it off the price.</p>{b('The loaf', 'cheap', 'He keeps it', 'He gives you some', 'They all do')}{out('cheap', 7.9)}
          {q('The unpaid part of the labour-price need not be reckoned in the price of the commodity. It may be presented to the buyer.')}"""),
        ('piece', [('Paid', I), ('Unpaid', R)], 'By the piece', f"""<p>Then pay for what gets made and never mind the clock. Three-halfpence a piece, and an average worker makes twenty-four in a day. Nobody has to stand over her now. She does that herself.</p>{sl('Pieces she makes', 'pieces', 12, 48, 24)}{b('What a piece pays', 'rate', '1½d.', 'They cut it to ¾d.')}{out('piece', 6.4)}
          {q('Piece wages become, from this point of view, the most fruitful source of reductions of wages and capitalistic cheating.')}"""),
        ('sweat', [('What the customer’s shop pays', GO), ('What gets to her', I), ('Middlemen', R)], 'And somebody in between', f"""<p>If the work’s paid by the piece, it can be handed on. One man takes the order, gives it to another a bit cheaper, who gives it to another. She’s at the bottom with the needle.</p>{sl('People in between', 'sweat', 0, 4, 2)}{out('sweat', 3.2)}
          {q('The exploitation of the labourer by capital is here effected through the exploitation of the labourer by the labourer.')}<p>In England, he says, they had a good name for it. They called it sweating.</p>"""),
        ('spindles', [('One person', I), ('Spindles they look after', M)], 'The dearest are the cheapest', f"""<p>English wages were the highest in Europe, and English owners complained about that a good deal. A factory inspector counted how many spindles one person was looking after.</p>
          {q('in England wages are virtually lower to the capitalist, though higher to the operative than on the Continent of Europe.')}<p>She’s paid more than the woman in France and she’s giving away more as well. So next time you hear that wages here are too high to compete, ask what an hour makes.</p>
          <p>If you’d like to work out your own, <a href="/calculators/#unpaid">there’s a calculator</a>.</p>"""),
    ]


def about(link):
    return f"""<p>These are chapters 16 to 22 in English and 14 to 20 in German. The English is the 1887 translation by Samuel Moore and Edward Aveling, and every quotation on this page is checked against it word for word when the page is made. Marx’s notes are in <a href="{link}">the archive’s copy</a>.</p>
    <p>The sums are the book’s, with sixpence for what an hour makes and three shillings for what it costs to live a day. The middlemen’s cut, the three hours a head and the loaf are ours.</p>
    <p>Most economists would say a wage is the price of what the last worker adds, and that there’s no unpaid part to find. That’s the argument these chapters were written against, and it’s still going. The figures for today were looked up in December 2026.</p>
    <p>To go on: <a href="/capital/the-working-day/">chapter 10, the working day</a>, <a href="/capital/the-trick/">chapters 4 to 9, where profit comes from</a>, and Marx’s own short version, <a href="/archive/marx/collected-works-20/#p497">Value, Price and Profit</a>, in the archive.</p>"""
