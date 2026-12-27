"""Capital in motion, chapters 2 and 3: money (/capital/money/). Scenes: tools/capital/2.js. Shared parts: capital_motion.py."""
import re
from capital_motion import R, I, D, M, buttons as b, slider as sl, out, cut
NUM, SLUG, TITLE = 2, 'money', 'Money'
LABEL = 'Chapters 2 and 3'
GO, W_ = '#D9A93F', '#B9A98A'
NOWHEAD = 'Money now'
ALT = 'Dots that turn into coins, goods and people as you read. Each step describes what they show.'
LEDE = 'Nobody ever sat down and invented it. In these two chapters Marx follows a gold coin around: out of the ground, through a market, into a hole in the garden, and into a panic. It’s the driest part of the book if you just read it, and it’s where he works out how a crash is possible at all.'
DESC = 'Chapters 2 and 3 of Marx’s Capital in moving pictures: why swapping things doesn’t work, how gold got the job, what a price is, how a coin wears down to a symbol, hoarding, debt, and what happens on the day everybody wants cash. With the whole text in English and German.'
SECT = [('Going to market', 'Der Austauschprozeß'), ('What a price is', 'Maß der Werte'), ('Selling to buy', 'Die Metamorphose der Waren'), ('How money gets around', 'Der Umlauf des Geldes'), ('Coins and paper', 'Die Münze. Das Wertzeichen'), ('Hoarding', 'Schatzbildung'), ('Owing', 'Zahlungsmittel'), ('Money of the world', 'Weltgeld')]
EN_HEADS = [r'CHAPTER TWO', r'CHAPTER THREE', r'^SECTION 2', r'^B\. THE CURRENCY', r'^C\. COIN', r'^SECTION 3', r'^B\. MEANS', r'^C\. UNIVERSAL']
DE_HEADS = [r'ZWEITES', r'1\. Maß', r'2\. Zirkulationsmittel', r'b\) Der Umlauf', r'c\) Die Münze', r'3\. Geld', r'b\) Zahlungsmittel', r'c\) Weltgeld']

NOW = [
    ('$372 trillion', 'is what the world owed in September 2026, governments and firms and households and banks together. It’s a record. It went up by six trillion in three months.', [('Institute of International Finance, reported by Reuters', 'https://www.timeslive.co.za/news/world/2026-12-08-global-debt-hits-record-372-trillion-as-competition-for-capital-intensifies/')]),
    ('311%', 'is that debt set against everything the world makes in a year. So a bit over three years of everybody’s work has been promised to somebody already.', [('Institute of International Finance, reported by Hürriyet Daily News', 'https://www.hurriyetdailynews.com/global-debt-hits-372-trillion-as-funding-pressures-grow-230331')]),
    ('27%', 'of what central banks keep in reserve is gold. American government bonds are 22%, so the metal’s back in front. It’s mostly because the price went up.', [('European Central Bank, reported by Private Banker International', 'https://finance.yahoo.com/markets/commodities/articles/gold-overtakes-us-treasuries-top-100334717.html')]),
    ('36,000 tonnes', 'of gold are sitting in the strong rooms of central banks. That’s nearly as much as when every dollar could still be swapped for some of it.', [('European Central Bank, reported by Mining.com', 'https://www.mining.com/?p=1207502')]),
    ('3.69 cents', 'is what it cost to make an American one-cent coin by the end. The last one was struck in Philadelphia on 12 November 2025. The coins are still worth a cent.', [('United States Mint', 'https://www.usmint.gov/news/press-releases/united-states-mint-hosts-historic-ceremonial-strike-for-final-production-of-the-circulating-one-cent-coin')]),
    ('467.9%', 'is how much the IMF expects prices in Venezuela to be up on average over 2026. Nobody there needs the step about paper explained to them.', [('International Monetary Fund, reported by the Rio Times', 'https://riotimesonline.com/venezuela-imf-inflation-467-percent-2026')]),
]

LOST = [
    ('die ökonomischen Charaktermasken der Personen', 'the characters who appear on the economic stage', 'In German they’re wearing masks. You can be a perfectly nice man and still be wearing the landlord. The English has the theatre and leaves the masks backstage.'),
    ('die sozusagen nur in ihren Köpfen spukt', 'a relation that, so to say, exists only in their own heads', 'Spuken is what ghosts do. The price is haunting the iron. In English it just exists.'),
    ('das "gesellschaftliche Faustpfand"', 'the social pledge', 'A Faustpfand is security you hold in your fist. You’ve sold something, you don’t trust anyone yet, and your hand’s shut round it.'),
    ('Die Zirkulation schwitzt beständig Geld aus.', 'Circulation sweats money from every pore.', 'The German only says it’s always sweating money. The pores are the translators’ own, and I’d keep them.'),
    ('Wie der Hirsch schreit nach frischem Wasser, so schreit seine Seele nach Geld', 'As the hart pants after fresh water, so pants his soul after money', 'It’s the 42nd Psalm. In Luther’s Bible the deer screams for water. In the English one it pants. So a German banker in a panic is a good deal louder.'),
]


def english(L): return [(p, t) for p, t in cut(L, r'CHAPTER TWO: EXCHANGE', r'CHAPTER FOUR: THE GEN', r'(PART|CHAPTER) ', 'en') if not re.match(r'A\. HOARD|“Gold, yellow|Money! Nothing worse|Receipts\. ·', t)]
def german(L): return [(p, t) for p, t in cut(L, r'^ZWEITES KAPITEL', r'^VIERTES KAPITEL', r'(DRITTES) KAPITEL', 'de') if not re.match(r'DRITTES KAPITEL|a\) (Die Meta|Schatz)|Zweiter Abschnitt', t)]


def steps(x):
    q = x.quote
    x.has('Man has often made man himself, under the form of slaves, serve as the primitive material of money, but has never used land for that purpose', 'the money-name given to an actual pound weight of silver', 'one quarter of wheat, 20 yards of linen, one Bible, and 4 gallons of brandy', 'it follows that £8 in money must go into circulation', 'If the market cannot stomach the whole quantity at the normal price of 2 shillings a yard',
          'If the quantity of paper money issued be double what it ought to be', 'From 1602 to 1734, he remarks, they buried 150 millions of pounds sterling of silver', 'Not even are the bones of saints', 'It is not before the day fixed for payment', 'The different national uniforms worn at home by gold and silver as coins', '1 ton of iron = 2 ounces of gold', 'Hard work, saving, and avarice', 'the price of uncultivated land')
    return [
        ('walk', [('Things', GO), ('The people carrying them', I)], 'They can’t walk', f"""<p>Things don’t take themselves to market. Somebody has to carry them, and that somebody has to stand opposite somebody else and say: this is mine, that’s yours, shall we?</p>{q('It is plain that commodities cannot go to market and make exchanges of their own account.')}
          <p>So in this chapter people turn up for the first time. They haven’t got much of a part yet. A man’s there because he’s got a coat to sell, and that’s all we’re told about him.</p>"""),
        ('swap', [('Goods', I), ('A price', R), ('Money', GO)], 'Everybody wants something else', f"""<p>The baker wants boots and the bootmaker doesn’t want bread. Even when it works out, every single thing has to have its price in every other thing.</p>{sl('Different things for sale', 'swap', 3, 12, 6)}{b('How they do it', 'cash', 'Swapping', 'One thing for all')}{out('swap', 6.4)}
          {q('They therefore acted and transacted before they thought.')}<p>Nobody decided it. They needed one thing that everybody would take, so there was one.</p>"""),
        ('edge', [('One village', I), ('Another', GO)], 'It starts at the edge', f"""<p>Inside a village nobody sells anybody anything. It starts where one village meets the next one, with whatever they’ve each got too much of.</p>{b('When', 'edge', 'At first', 'Later')}
          {q('The exchange of commodities, therefore, first begins on the boundaries of such communities')}<p>Then it comes home with them. Once you’ve sold your spare grain to strangers you start looking at your neighbour’s.</p>"""),
        ('cow', [('What was used', GO)], 'What’s been money', f"""<p>Cattle, because herders have them and they walk. People, he says, and he means slaves. But never land. That idea took a banker.</p>{b('Money', 'cow', 'Cattle', 'People', 'Gold')}{out('cow', 6.4)}
          {q('although gold and silver are not by Nature money, money is by Nature gold and silver')}"""),
        ('price', [('Iron', M), ('Gold', GO)], 'A price is made of nothing', f"""<p>A ton of iron is worth two ounces of gold. You can say so without having any gold. You can price a whole city before lunch and not own a penny.</p>{b('The iron', 'price', 'Put a price on it', 'Sell it')}{out('price', 4.8)}
          {q('it does not require the least bit of real gold, to estimate in that metal millions of pounds’ worth of goods')}{q('Under the ideal measure of values there lurks the hard cash.')}"""),
        ('honour', [('A price', R), ('Nothing underneath', D)], 'Things nobody made', f"""<p>And once there are prices you can hang one on anything. Somebody’s conscience, somebody’s honour. A field nobody’s ever dug.</p>{q('Hence an object may have a price without having value.')}
          <p>Nobody worked to make those, so by his reckoning there’s nothing there for the price to be the price of. People pay it anyway.</p>"""),
        ('leap', [('Linen', I), ('Gold', GO), ('Lost', R)], 'The jump', f"""<p>A weaver’s got twenty yards of linen and he wants two pounds for it. This is the worst moment in his week. He has to get from cloth to money, and the money’s in somebody else’s pocket.</p>{b('What happens', 'leap', 'It sells', 'Nobody wants it')}{out('leap', 6.4)}
          {q('If it falls short, then, although the commodity itself is not harmed, its owner decidedly is.')}<p>He calls it the salto mortale, the acrobat’s jump with no net.</p>"""),
        ('chain', [('Goods', I), ('The same £2', GO)], 'Two pounds go for a walk', f"""<p>A farmer sells wheat to the weaver. The weaver sells linen and buys a family Bible. The man who sold the Bible buys brandy. The wheat gets eaten, the Bible goes on a shelf and the brandy doesn’t last the evening. The two pounds are still out there.</p>
          {q('When one commodity replaces another, the money-commodity always sticks to the hands of some third person. Circulation sweats money from every pore.')}"""),
        ('speed', [('Money needed', GO)], 'How much money does a country need?', f"""<p>Four things at £2 each would need £8, if they were all sold at the same moment. If the same £2 does all four, one after the other, it only needs two.</p>{sl('Things sold today, at £2', 'sales', 4, 40, 40, 4)}{sl('How many times each coin gets spent', 'moves', 1, 10, 1)}{out('speed', 4.8)}
          <p>People think it’s the other way about, and prices go up because there’s a lot of money. With gold, he says, it’s the prices that decide how much of it is out of the drawer.</p>"""),
        ('stop', [('Money moving', GO), ('Keeping hold of it', R)], 'Nobody has to buy', f"""<p>Economists liked to say there can’t be too much of everything, because each sale is somebody else’s purchase. Well, yes. But look at one person. She’s sold. She’s got the money. Who says she has to spend it today?</p>{q('But no one is forthwith bound to purchase, because he has just sold.')}
          {sl('People who decide to wait', 'stop', 0, 12, 0)}{out('stop', 4.8)}<p class="n">He says that’s only what makes a crisis possible. Why one actually comes takes him a lot more book.</p>"""),
        ('wear', [('Gold that’s left', GO), ('Rubbed off', D)], 'It wears away', f"""<p>A coin goes through thousands of hands and every one takes a little. It still says one pound on it.</p>{sl('Years in people’s pockets', 'wear', 0, 100, 0, 5)}{out('wear', 4.8)}
          {q('The natural tendency of circulation to convert coins into a mere semblance of what they profess to be')}<p>If a light coin works as well as a heavy one, you can see where this is going. Paper’s very light.</p><p class="n">How fast it goes here is our guess. The law did set a weight below which a sovereign didn’t count any more.</p>"""),
        ('paper', [('Gold that’s needed', GO), ('A note', I)], 'Printing more of it', f"""<p>A state can print notes instead, and as long as there are as many as the gold they’re standing in for, nobody minds. Then there’s a war to pay for.</p>{sl('Notes printed, times what’s needed', 'paper', 1, 8, 1)}{out('paper', 4.8)}
          {q('Those values that were previously expressed by the price of £1 would now be expressed by the price of £2.')}"""),
        ('retort', [('Everything', I), ('Gold', GO)], 'Everything goes in', f"""<p>You can’t tell from a coin what it used to be. Boots, a horse, a vote. It doesn’t smell of anything.</p>{q('The circulation becomes the great social retort into which everything is thrown, to come out again as a gold-crystal.')}
          <p>Not even the bones of saints could hold out against it, he says. And then the other side of it: a power that belongs to everybody together ends up in one man’s pocket.</p>{q('Thus social power becomes the private power of private persons.')}"""),
        ('hoard', [('Buried', GO)], 'Bury it', f"""<p>So some people just keep it. Hard work, saving and avarice are the three virtues, says Marx, and you sell a lot and buy very little. According to one writer the people of India buried 150 million pounds’ worth of silver between 1602 and 1734.</p>{sl('Years of saving', 'hoard', 0, 40, 10)}
          {q('It is with him as it is with a conqueror who sees in every new country annexed, only a new boundary.')}"""),
        ('owe', [('Bills and cheques', M), ('Banknotes', I), ('Gold and silver', GO)], 'I’ll pay you in March', f"""<p>Grain comes once a year and shoes all year round, so people let each other pay later. Now it isn’t buyer and seller any more. It’s somebody who’s owed and somebody who owes, and he says that’s a lot less friendly.</p>
          <p>If A owes B and B owes C and C owes A, nobody needs any money at all. A big London trading house showed how it got paid in 1856, scaled down to a round million, and this is what it came in as. Less than three pounds in every hundred were metal.</p>{q('The debts due to A from B, to B from C, to C from A, and so on, have only to be confronted with each other, in order to annul each other to a certain extent')}"""),
        ('panic', [('Everything you own', I), ('Cash', GO)], 'The day everybody wants it', f"""<p>It works beautifully as long as nobody asks. Then one link in the chain can’t pay, so the next one can’t.</p>{b('When', 'panic', 'The day before', 'The day')}{out('panic', 7.9)}
          {q('As the hart pants after fresh water, so pants his soul after money, the only wealth.')}"""),
        ('world', [('Coins', M), ('Bullion', GO)], 'Take the uniform off', f"""<p>At home it’s a sovereign or a franc or a thaler, with a king on it. Those are uniforms, he says. When it crosses the border it has to take them off, and then it’s a lump of metal that gets weighed.</p>{b('Where', 'world', 'At home', 'Abroad')}
          {q('It is only in the markets of the world that money acquires to the full extent the character of the commodity whose bodily form is also the immediate social incarnation of human labour in the abstract.')}<p>So far it’s only ever been used to buy things. <a href="/capital/the-trick/">Next somebody tries using it to get more money.</a></p>"""),
    ]


def about(link):
    return f"""<p>The English is the 1887 translation by Samuel Moore and Edward Aveling, and every quotation on this page is checked against it word for word when the page is made. Marx’s notes, with the lines from Shakespeare and Sophocles, are in <a href="{link}">the archive’s copy</a>.</p>
    <p>The million pounds is in one of those notes. It’s one London firm’s receipts for 1856, scaled down to a million and printed in a report of Parliament in 1858. It comes to £28,089 in gold, £1,486 in silver and copper, £78,181 in banknotes and the rest in bills, cheques and a few postal orders.</p>
    <p>He assumes money is gold, and it isn’t any more. How well the argument stands up without the gold is something people who agree with Marx have been arguing about for fifty years. The figures for today were looked up in December 2026.</p>
    <p>To go on: <a href="/capital/the-commodity/">chapter 1, the commodity</a>, and <a href="/capital/the-trick/">chapters 4 to 9, where profit comes from</a>.</p>"""
