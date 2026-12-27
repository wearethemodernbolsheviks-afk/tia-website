"""Capital in motion, volume two, chapters 1 to 6: round and round (/capital/round-and-round/). Scenes: tools/capital/201.js. Shared parts: capital_motion.py."""
import re
from capital_motion import R, I, D, M, cut, buttons as b, slider as sl, out
VOL, NUM, SLUG, TITLE, LABEL = 2, 201, 'round-and-round', 'Round and round', 'Volume two, chapters 1 to 6'
GO, W = '#D9A93F', '#B9A98A'
ALT = 'Dots that travel round a circle of money, machines, work and goods. Each step describes what they show.'
LEDE = 'Volume one showed where profit comes from. Volume two asks what has to go right for it to keep coming. Marx never finished it. Shortly before he died he told his daughter that Engels should make something out of the notebooks, and in 1885 Engels did.'
DESC = 'Chapters 1 to 6 of Marx’s Capital, volume two, in moving pictures: money that turns into goods and back, ten thousand pounds of yarn, what happens when it gets stuck, and who pays for the shop. With the six chapters in English and German.'
SECT = [('The circuit of money-capital', 'Der Kreislauf des Geldkapitals'), ('The circuit of productive capital', 'Der Kreislauf des produktiven Kapitals'), ('The circuit of commodity-capital', 'Der Kreislauf des Warenkapitals'), ('The three circuits together', 'Die drei Figuren des Kreislaufsprozesses'), ('The time of circulation', 'Die Umlaufszeit'), ('The costs of circulation', 'Die Zirkulationskosten')]
EN_HEADS = [r'CHAPTER %s:' % n for n in ('I', 'II', 'III', 'IV', 'V', 'VI')]
DE_HEADS = [r'%s KAPITEL' % n for n in ('ERSTES', 'ZWEITES', 'DRITTES', 'VIERTES', 'FÜNFTES', 'SECHSTES')]
NOW = [
    ('$2.8 trillion', 'worth of goods was sitting in American warehouses, factories and shops at the end of August 2026. If nothing more had been made, it would have lasted about forty days.', [('US Census Bureau, 15 October 2026', 'https://www2.census.gov/mtis/historical/mtis2608.pdf')]),
    ('67 days', 'is how long the average big company waits between paying for things and getting paid. It’s been stuck about four days higher than it was before 2020.', [('Allianz Research, July 2026', 'https://www.allianz.com/en/economic_research/insights/publications/specials_fmo/260716-global-dso.html')]),
    ('41 days or 27', 'from Yantian to Rotterdam, depending on whether the ship goes round Africa or through Suez. Most went the long way after ships were attacked in the Red Sea at the end of 2023. They’re going back now, and everything on board gets paid for two weeks sooner.', [('Seatrade Maritime, 10 September 2026', 'https://seatrade-maritime.com/containers/suez-returns-raise-bunching-fears')]),
]
LOST = [
    ('Geld heckendes Geld', 'money generating more money', 'Hecken is what birds and rabbits do. It’s money that breeds. The English turned a nest into a machine.'),
    ('in der blinkenden Geldform', 'in the form of glittering money', 'This one he got. Blinkend is how something winks at you across a room.'),
    ('ein unvermeidliches Übel', 'an inevitable evil', 'He says it about goods going off on the way. A few chapters earlier it’s making things at all that’s the necessary evil, if what you want is money.'),
]


def english(L): return [(p, t) for p, t in cut(L, r'PART I: THE META', r'PART II: THE TURN', r'(PART|CHAPTER) |[IVX]+\. |\d\. ', 'en')]
def german(L): return [(p, t) for p, t in cut(L, r'^ERSTES KAPITEL Der Kreis', r'^Zweiter Abschnitt Der Um', r'([A-ZÄÖÜ]+ KAPITEL|[IVX]+\. |\d\. )', 'de')]


def steps(x):
    q = x.quote
    x.has('a weekly wage of 50 pounds sterling to 50 laborers', '3,000 hours, 1,500 of which are surplus-labor', '422 pounds sterling, equal to 8,440 pounds of yarn', '78 pounds sterling, equal to 1,560 pounds of yarn', 'when he performs his functions for ten hours')
    return [
        ('loop', [('Money', GO), ('Things and people', I), ('Goods', W), ('Added on the way', R)], 'It’s never just money', f"""<p>He’s got money. He turns it into cotton, machines and people’s time. They turn that into yarn. The yarn turns back into money, and there’s more of it. Then off it goes again.</p>
          {q('money-capital is money generating more money')}<p>The money’s only capital because it keeps moving. Leave it in a drawer and it’s just money in a drawer.</p>"""),
        ('buy', [('Cotton, coal, wear on machines', M), ('Wages', GO), ('Hours they’re paid for', I), ('Hours they aren’t', R)], 'Four hundred and twenty-two pounds', f"""<p>It’s one week at a spinning mill, with £372 for cotton and machines and £50 for fifty people.</p>{b('Look at', 'buy', 'What he pays', 'What he gets')}{out('buy', 6.4)}
          <p>The two sums have to fit each other. If he hires fifty people and buys cotton for forty, ten of them stand about. So the extra hours are there in his shopping list, before anybody’s done any work.</p>"""),
        ('yarn', [('Pays for the cotton', M), ('Pays the wages', GO), ('His', R), ('Not sold yet', '#4A4740')], 'Ten thousand pounds of yarn', f"""<p>It’s all spun, and it’s worth £500. But it’s yarn, and he can’t pay anybody in yarn.</p>{sl('Pounds sold', 'yarn', 0, 10000, 8440, 40).replace('>8440<', '>8,440<')}{out('yarn', 6.4)}
          {q('he must sell the entire 10,000 pounds in order to get the entire surplus-value of 78 pounds sterling')}<p>The profit’s already in there, in every thread. He just hasn’t got it.</p>"""),
        ('stuck', [('Money', GO), ('Making', R), ('Goods', W), ('Stopped', '#4A4740')], 'It can stick in three places', f"""{b('What’s wrong', 'stuck', 'Nothing', 'Nobody’s buying', 'The mill’s shut', 'He won’t spend')}{out('stuck', 6.4)}
          {q('The circulation of capital proceeds normally only so long as its various phases flow uninterruptedly one into the other.')}<p>This is what a crisis is, seen from close up. The cotton’s there, the machines are there, so are the people. Nothing’s broken except that it’s stopped going round.</p>"""),
        ('three', [('Money', GO), ('Making', R), ('Goods', W)], 'Where you start', f"""<p>It’s one circle, and you can get on it anywhere.</p>{b('Start with', 'three', 'The money', 'The work', 'The goods')}{out('three', 8)}
          {q('in reality every individual industrial capital is contained simultaneously in all three cycles')}<p>A real firm’s in all three places at once, with some cash in the bank, some yarn on the spindles and some in a van.</p>"""),
        ('sellers', [('Making things', I), ('Selling them', GO)], 'The man at the counter', f"""<p>Somebody has to sell it all. He works as hard as anyone, and when he’s finished there isn’t any more yarn than there was before.</p>{sl('How many of a hundred are selling', 'sell', 0, 60, 10)}{out('sellers', 6.4)}
          {q('He performs a necessary function, because the process of reproduction itself includes an unproductive function.')}<p>That isn’t an insult. He’s robbed like the others: he’s paid for eight hours and works ten. It’s just that his two extra hours save the owner money and don’t make him any.</p>"""),
        ('books', [('Work', I), ('Keeping track of it', GO)], 'Somebody has to write it down', f"""<p>Then there’s the bookkeeper. You’d expect Marx to say that after the revolution we won’t need him. He says the opposite.</p>{b('Who’s working', 'books', 'Small farms', 'Capitalists', 'Everybody together')}{out('books', 4.8)}
          {q('It is, therefore, more necessary in capitalist production than in scattered handicraft and agricultural production, and still more necessary in co-operative than in capitalist production.')}<p>What goes is the haggling. The counting stays, and there’s less of it for each of us because it’s done once.</p>"""),
        ('ship', [('Yarn', W), ('What the crew adds', R)], 'Moving it does count', f"""<p>There’s one job after the factory that’s different. Yarn in Manchester is no use to somebody in Calcutta, so the sailors and the railway workers are still making it, in a way. They’re adding the part where it’s here.</p>
          {q('The product is not ready for consumption until it has completed these movements.')}<p>So a driver’s work goes into the price, and part of it isn’t paid for, the same as in the mill. How long it all takes is another matter. <a href="/capital/fast-and-slow/">That’s the next part.</a></p>"""),
    ]


def about(link):
    return f"""<p>These are the first six chapters of volume two. The English is Ernest Untermann’s, Chicago 1907, and every quotation on this page is checked against it word for word when the page is made. His notes and Marx’s are in <a href="{link}">the archive’s copy</a>.</p>
    <p>The mill’s numbers are the book’s: £422 in, 10,000 pounds of yarn, £500 out. The slider with the people selling and the picture of the three ways to keep books are ours. Untermann writes “rotation” and “cycle” where people now say circuit.</p>
    <p>Marx leaves out credit on purpose here, and most of the shopkeepers too. They come in volume three. The figures for today were looked up in December 2026.</p>
    <p>To go on: <a href="/capital/fast-and-slow/">chapters 7 to 17, fast and slow</a>, or back to <a href="/capital/the-trick/">where the profit comes from</a>.</p>"""
