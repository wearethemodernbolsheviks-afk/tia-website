"""Capital in motion, chapters 23 and 24: profit turned into more capital (/capital/accumulation/). Scenes: tools/capital/23.js. Shared parts: capital_motion.py."""
import re
from capital_motion import R, I, D, M, buttons as b, slider as sl, out, cut
NUM, SLUG, TITLE = 23, 'accumulation', 'Accumulate!'
LABEL = 'Chapters 23 and 24'
E, GO = '#96764F', '#D9A93F'
NOWHEAD = 'Where it goes now'
ALT = 'Dots that turn into money, people, cottages and soup as you read. Each step describes what they show.'
LEDE = 'So he’s got a profit. He can eat it, or he can put it back in and get a bigger one next year. Marx follows the money round a few more times, and somewhere on the third lap you notice that it isn’t his any more, and hasn’t been for years.'
DESC = 'Chapters 23 and 24 of Marx’s Capital in moving pictures: whose money the wages are, how long an owner’s own money lasts, the invisible threads, Abraham and Isaac, the Manchester men and their wine, a soup for sixty-four, and the pot that wages are supposed to come out of. With the whole text in English and German.'
SECT = [('Going round again', 'Einfache Reproduktion'), ('Bigger every time', 'Kapitalistischer Produktionsprozeß auf erweiterter Stufenleiter'), ('Where Adam Smith went wrong', 'Irrige Auffassung der Reproduktion auf erweiterter Stufenleiter'), ('Eat it or save it', 'Teilung des Mehrwerts in Kapital und Revenue. Die Abstinenztheorie'), ('How to get more without paying more', 'Umstände, welche den Umfang der Akkumulation bestimmen'), ('The pot', 'Der sogenannte Arbeitsfonds')]
EN_HEADS = [r'^PART VII', r'^CHAPTER TWENTY-FOUR', r'^SECTION 2', r'^SECTION 3', r'^SECTION 4', r'^SECTION 5']
DE_HEADS = [r'Siebenter', r'1\. Kapitalistischer', r'2\. Irrige', r'3\. Teilung', r'4\. Umst', r'5\. Der sogenannte']

NOW = [
    ('$496.7 billion', 'is what Amazon, Google, Microsoft and Meta put into buildings and machines in the first nine months of 2026. A year earlier it was about half that.', [('International Business Times', 'https://www.ibtimes.com/big-tech-ai-spending-free-cash-flow-decline-3811203')]),
    ('$1.26 billion', 'is what those four had left over once they’d done it, out of almost $500 billion that came in. None of them can afford to be the first to stop.', [('International Business Times', 'https://www.ibtimes.com/big-tech-ai-spending-free-cash-flow-decline-3811203')]),
    ('$825.4 billion', 'went the other way. That’s what big American companies spent buying back their own shares in the same nine months, which puts it in the owners’ pockets and builds nothing. It’s a record too.', [('Bloomberg, in Financial Advisor magazine', 'https://www.fa-mag.com/news/stock-buybacks-soar-to-records-even-as-cash-heads-to-ai-spending-89434.html?section=152')]),
    ('3,302', 'people in the world are billionaires. There’d never been 3,000 before 2026.', [('UBS, reported by Al Jazeera', 'https://www.aljazeera.com/economy/2026/12/4/global-number-of-billionaires-passes-3000-for-first-time-swiss-bank-says')]),
    ('$19.7 trillion', 'is what they’ve got between them, and it grew by nearly a quarter in a year. Nobody saves that much out of their dinner.', [('UBS, reported by Investment News', 'https://investmentnews.com/practice-management/billionaire-wealth-surges-to-record-197-trillion-on-ai-fueled-moonshot-bets/269306')]),
    ('1,001', 'of them inherited it. The other 2,301 are down as self-made and hold two thirds of the money. Marx would have liked a word about “self-made”.', [('UBS, reported by Stock Analysis', 'https://stockanalysis.com/news/ubs-billionaire-wealth-record-2026/')]),
]

LOST = [
    ('Die ökonomische Charaktermaske des Kapitalisten hängt nur dadurch an einem Menschen fest', 'the economic guise of a capitalist attaches to a man', 'It’s the mask again. In German it’s hanging on his face, and it stays on only as long as his money’s working.'),
    ('schwatzlederne', 'leather-tongued', 'The German for Bentham is one invented word, chatter-leathery. It’s meant to sound as if you’re chewing it. “Leather-tongued” is very good and still only half as rude.'),
    ('es bleibt immer das alte Verfahren des Eroberers', 'only the old dodge of every conqueror', 'The German says procedure, as if there were a form for it. “Dodge” is the translators having fun, and it’s the better line.'),
    ('durch unsichtbare Fäden an seinen Eigentümer gebunden', 'bound to his owner by invisible threads', 'It’s the same in both. I’ve put it here because people think that’s somebody’s exaggeration. Owner is the word he used.'),
    ('keinen Datum nicht hat', 'hasn’t got no date', 'A Prussian prince got his grammar in a knot in the Frankfurt parliament in 1848, and Marx’s newspaper made sure everyone knew. The translators got the joke across, double negative and all, forty years later and in another language.'),
]


def english(L): return [(p, t) for p, t in cut(L, r'PART VII: THE ACC', r'CHAPTER TWENTY-FIVE: THE GEN', r'(PART|CHAPTER) ', 'en') if not re.match(r'CHAPTER TWENTY-THREE|(CAPITALIST PRODUCTION ON A|ERRONEOUS CONCEPTION, BY|CIRCUMSTANCES THAT, INDEP)', t)]
def german(L): return [(p, t) for p, t in cut(L, r'^Siebenter Abschnitt', r'^DREIUNDZWANZIGSTES KAPITEL', r'(\w+ KAPITEL)', 'de') if not re.match('(EIN|ZWEI)UNDZWANZIGSTES', t)]


def steps(x):
    q = x.quote
    x.has('If a capital of £1,000 beget yearly a surplus-value of £200', 'at the end of 5 years the surplus-value consumed will amount to 5 × £200', 'down to 1815, the emigration of mechanics', 'The new capital of £2,000 brings in a surplus-value of £400', 'a further surplus-value of £80', 'It was not till 1758', 'sixpence for a glass of punch, and a penny for a screw of tobacco', 'Suppose that 80 per cent. were capitalised and 20 per cent. eaten up, the accumulated capital will be £2,400',
          '5 lbs. of barleymeal, 7½d.; 5 lbs. of Indian corn, 6¼d.; 3d. worth of red herring, 1d. salt, 1d. vinegar, 2d. pepper and sweet herbs', 'make a soup for 64 men', 'In the same time as the Chinaman spins one pound of cotton, the Englishman spins several hundreds of pounds', 'letter from Edmund Potter, a former president of the Manchester Chamber of Commerce')
    return [
        ('round', [('Stock and tools', M), ('Food for everybody', I), ('For the owner', R)], 'And again next year', f"""<p>Nobody makes things once. What’s used up this year has to be there again next year, the seed and the coal and the bread. So he stops looking at one day’s work and watches it go round.</p>
          {q('A society can no more cease to produce than it can cease to consume.')}<p>To start with he lets the owner eat every penny of the profit, so that nothing grows. Even then some strange things happen.</p>"""),
        ('whose', [('Last week’s work', GO), ('This week’s', R)], 'Whose money is it?', f"""<p>He pays her on Saturday. It looks like he’s giving her something of his. But where did he get it? He sold what she made last week.</p>{b('Watch', 'whose', 'One Saturday', 'Every Saturday')}{out('whose', 6.4)}
          {q('it is the labourer’s own labour, realised in a product, which is advanced to him by the capitalist')}"""),
        ('five', [('His own money', I), ('Other people’s work', R)], 'Five years', f"""<p>Say he really did save up the first £1,000, by himself, going without. It brings in £200 a year and he lives on that.</p>{sl('Years', 'five', 0, 10, 0)}{out('five', 6.4)}
          {q('The capitalist thinks, that he is consuming the produce of the unpaid labour of others, i.e., the surplus-value, and is keeping intact his original capital; but what he thinks cannot alter facts.')}"""),
        ('threads', [('People', I), ('What’s holding them', R)], 'You can always leave', f"""<p>You’re not a slave. If you don’t like it here you can hand in your notice and go and work for one of the others.</p>{b('Who you work for', 'boss', 'This one', 'Leave', 'Leave again')}
          {q('The Roman slave was held by fetters: the wage labourer is bound to his owner by invisible threads.')}<p>You’ve eaten what you earned by Friday, so on Monday you’re back. He says that’s all it takes. The machine keeps you coming by making sure you never have anything over.</p>"""),
        ('cottages', [('Machines', M), ('The other machines', R)], 'The machinery that goes home', f"""<p>In 1863 there was no cotton, half a million people in Lancashire had no work, and some of them wanted to go to America. A mill owner called Edmund Potter wrote to the Times to say they mustn’t be helped to. He called them machinery, and you don’t give away your machinery.</p>{b('Time', 'night', 'Day', 'Night')}
          <p>So he had two kinds, says Marx. One stands in the mill. The other sleeps in cottages. The Times wrote back:</p>{q('Human machinery will rust under inaction, oil and rub it as you may.')}<p>They weren’t helped to go. Up to 1815 a skilled mechanic who left the country was breaking the law.</p>"""),
        ('isaac', [('What he started with', I), ('Its child, and that one’s', R)], 'Abraham begat Isaac', f"""<p>Now he doesn’t eat it. He puts in £10,000 and gets £2,000 on top. The £2,000 goes back in and has £400. The £400 has £80.</p>{q('It is the old story: Abraham begat Isaac, Isaac begat Jacob, and so on.')}
          <p>We don’t know where the £10,000 came from. Economists say hard work, his own or his grandfather’s, and Marx lets them have that for now. But he knows exactly where the £2,000 came from.</p>{q('There is not one single atom of its value that does not owe its existence to unpaid labour.')}"""),
        ('grow', [('The first £10,000', I), ('Unpaid work', R)], 'It adds up', f"""<p>It’s a fifth on top every year. You choose how much of that he puts back and how long he goes on.</p>{sl('Years', 'yrs', 0, 12, 6)}{sl('How much he puts back', 'back', 0, 100, 100, 10)}{out('grow', 4.8)}
          {q('The more the capitalist has accumulated, the more is he able to accumulate.')}<p>A circle that gets bigger every time round isn’t a circle, it’s a spiral. He got that from Sismondi.</p>"""),
        ('dodge', [('What they made', R), ('What they’re paid', GO)], 'The conqueror’s trick', f"""<p>So he hires more people with it and pays them properly, the full price. Fair enough? Look at where the money’s been.</p>{b('Look at', 'dodge', 'Him and her', 'All of them')}{out('dodge', 6.4)}
          {q('the old dodge of every conqueror who buys commodities from the conquered with the money he has robbed them of')}"""),
        ('souls', [('What he spends on himself', GO), ('What goes back in', R)], 'Two souls in his breast', f"""<p>He’s made £3,000. He’d like a house in the country. He’d also like another mill.</p>{sl('How much he lives on', 'eat', 0, 100, 20, 10)}{out('souls', 6.4)}{q('his own private consumption is a robbery perpetrated on accumulation')}
          <p>It isn’t about character, he says. The ones who don’t put it back get put out of business by the ones who do.</p>"""),
        ('manchester', [('Manchester', GO)], 'A pint of foreign wine', f"""<p>A doctor called Aikin wrote down how the Manchester mill owners had lived.</p>{b('When', 'when', 'Before 1690', 'About 1700', '1758', 'By 1795')}{out('manchester', 9.4)}
          {q('What would the good Dr. Aikin say if he could rise from his grave and see the Manchester of today?')}"""),
        ('moses', [('More', R)], 'That’s the whole religion', f"""{q('Accumulate, accumulate! That is Moses and the prophets!')}<p>Nobody says what for. It isn’t so that people can have things, because the people who make them are to have as few as possible. It isn’t even so that he can have them.</p>
          {q('Accumulation for accumulation’s sake, production for production’s sake')}<p>And he does give it this: nothing before it ever built so much, and without it there’d be nothing to build a better place out of.</p>"""),
        ('without', [('Things he hasn’t eaten', M)], 'He could have eaten the railway', f"""<p>An economist had to explain why the owner deserves his profit. Nassau Senior had the answer a year before he came up with the last hour. The word’s abstinence. He’s paid for going without.</p>{b('He’s going without', 'without', 'A steam engine', 'A bale of cotton', 'A railway', 'A field of manure')}{out('without', 4.8)}
          <p>The corn he didn’t eat and sowed instead, that was abstinence. When the wine got older in his cellar, that was too. The people who actually were going without don’t come into it.</p>"""),
        ('soup', [('Barley', W := '#B9A98A'), ('Maize', GO), ('Herring', M), ('The rest', R)], 'Soup for sixty-four', f"""<p>There’s one more way to have something to put back, and that’s to take it off their plates. Count Rumford, who was an American called Thompson, worked out how little you could feed a labourer on.</p>{sl('People at the table', 'soup', 1, 64, 64)}{out('soup', 4.8)}
          <p>It’s barley, maize, threepence worth of red herring, salt, vinegar and pepper, and water. He was very proud of it. It wasn’t needed in the end, says Marx, because by then the bread had so much else in it.</p>{q('if the labourers could live on air they could not be bought at any price')}"""),
        ('dead', [('New work', I), ('Old work, carried over', M)], 'Two spinners', f"""<p>One’s in China with a wheel and one’s in England with a machine. They work the same hours, just as hard, and they add the same.</p>{b('A week', 'spin', 'With a wheel', 'With a machine')}{out('dead', 6.4)}
          <p>All the work that went into the machine and the cotton and the building comes along for free, and it gets put down as something his money did. He wants paying for it, too.</p>{q('This gratuitous service of past labour, when seized and filled with a soul by living labour, increases with the advancing stages of accumulation.')}"""),
        ('pot', [('For wages', I), ('For him', R)], 'The pot', f"""<p>If you ask for more, somebody will tell you there’s only so much in the pot. Economists called it the wages fund. Professor Fawcett explained how to find your share: add up all the wages, and divide by the number of workers.</p>{sl('How much he keeps', 'keep', 20, 80, 50, 5)}{sl('People', 'pots', 20, 100, 50, 5)}{out('pot', 6.4)}
          {q('An uncommonly knowing dodge this.')}<p>So who decides what goes in it? And why are there always more people holding out a bowl? <a href="/capital/the-reserve-army/">That’s the next chapter.</a></p>"""),
    ]


def about(link):
    return f"""<p>These are chapters 23 and 24 in English and 21 and 22 in German. The English is the 1887 translation by Samuel Moore and Edward Aveling, and every quotation on this page is checked against it word for word when the page is made. Marx’s notes are in <a href="{link}">the archive’s copy</a>.</p>
    <p>The sums are the book’s. Rumford’s shopping comes to 20¾ pence for sixty-four, which is nearer a third of a penny each than the farthing he claimed. The pot, and the numbers on its two sliders, are ours.</p>
    <p>The translation says “Chinaman”, as people did then, and we’ve left the text alone. Most economists today would defend a version of what Senior said: that putting money in means waiting and taking a risk, and nobody does it for nothing. The figures for today were looked up in December 2026.</p>
    <p>To go on: <a href="/capital/the-reserve-army/">chapter 25, the reserve army</a>, <a href="/capital/blood-and-fire/">chapters 26 to 33, how it started</a>, and <a href="/capital/the-trick/">chapters 4 to 9, where profit comes from</a>.</p>"""
