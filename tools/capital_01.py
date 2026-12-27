"""Capital in motion, chapter 1: the commodity (/capital/the-commodity/). Scenes: tools/capital/1.js. Shared parts: capital_motion.py."""
import re
from capital_motion import R, I, D, M, esc, find
NUM, SLUG, TITLE = 1, 'the-commodity', 'The commodity'
NOWHEAD = 'Things and people now'
E, GO = '#96764F', '#D9A93F'
ALT = 'Dots that turn into coats, tables, diamonds and people as you read. Each step describes what they show.'
LEDE = 'It’s where most people give up on Capital, and Marx warned them it was the hardest bit. He spends the whole chapter staring at a coat and a roll of linen until they start to look strange. Scroll from a heap of things for sale to a table that stands on its head.'
DESC = 'Chapter 1 of Marx’s Capital in moving pictures: use and value, the coat and the linen, socially necessary labour, where money comes from, and the table that dances. With the whole chapter in English and German.'
SECT = [('Use-value and value', 'Gebrauchswert und Wert'), ('Two kinds of labour in one', 'Doppelcharakter der Arbeit'), ('The form of value', 'Die Wertform oder der Tauschwert'), ('A. One thing for another', 'Einfache, einzelne oder zufällige Wertform'), ('B. One thing for everything', 'Totale oder entfaltete Wertform'), ('C. Everything for one thing', 'Allgemeine Wertform'), ('D. Money', 'Geldform'), ('The fetishism of commodities', 'Der Fetischcharakter der Ware und sein Geheimnis')]
EN_HEADS = [r'SECTION 1', r'^SECTION 2', r'^SECTION 3', r'^A\. ELEMENTARY', r'^B\. TOTAL', r'^C\. THE GENERAL', r'^D\. THE MONEY', r'^SECTION 4']
DE_HEADS = [r'1\. Die zwei Faktoren', r'2\. Doppelcharakter', r'3\. Die Wertform', r'A\) Einfache', r'B\) Totale', r'C\) Allgemeine', r'D\) Geldform', r'4\. Der Fetisch']

NOW = [
    ('$26.26 trillion', 'worth of goods was sold across a border in 2025. That’s the heap Marx starts with, and it leaves out everything sold at home.', [('World Trade Organization, March 2026', 'https://www.wto.org/english/res_e/booksp_e/gtos0326_e.pdf')]),
    ('$3,410 to $680', 'is how far the wholesale price of a one-carat diamond grown in a lab fell between 2020 and 2026, by one estimate. Others have it falling further. It’s the same stone, chemically, as one out of the ground.', [('JFJ, using Edahn Golan’s figures, 2026', 'https://www.jfjco.com/diamond-price-chart/')]),
    ('16.4 billion hours', 'a day go on looking after people, unpaid. Women do three quarters of it. It’s useful, it’s work, and since nobody sells it, it has no price. The count is from 2018.', [('International Labour Organization', 'https://www.ilo.org/resource/news/ilo-calls-urgent-action-prevent-looming-global-care-crisis')]),
    ('1 to 3%', 'of what you pay for clothes made in Bangladesh goes to the people who made them. That’s all of them together.', [('TRT World, December 2026', 'https://www.trtworld.com/article/a3442a548be4')]),
    ('Under 6%', 'of the price of a chocolate bar gets to the farmer who grew the cocoa. On a €3 bar that’s less than 18 cents.', [('S. Agbemasiku, March 2026, using Oxfam and Make Chocolate Fair', 'https://www.researchgate.net/publication/410950538_Who_Really_Controls_the_Price_of_Cocoa')]),
    ('250,000 people', 'write and check Wikipedia for nothing. It has 65 million articles, and not one of them is for sale. It’s about the biggest useful thing in the world that isn’t a commodity.', [('Wikimedia Foundation, January 2026', 'https://wikimediafoundation.org/news/2026/01/15/wikipedia-celebrates-25years/')]),
]

LOST = [
    ('dieselbe gespenstige Gegenständlichkeit', 'the same unsubstantial reality', 'Gespenstig means ghostly. When you’ve taken away everything useful about a thing, a ghost is what’s left. The spectre from the Manifesto is back, and in English you’d never know.'),
    ('eine bloße Gallerte unterschiedsloser menschlicher Arbeit', 'a mere congelation of homogeneous human labour', 'Gallerte is something you could buy. It’s the jelly you get from boiling down bones and scraps of meat. People have been boiled down to that, he’s saying, and he’s being disgusting on purpose. “Congelation” sounds like chemistry.'),
    ('ein sinnlich übersinnliches Ding', 'something transcendent', 'Word for word it’s a sensuous thing that’s beyond the senses. You can knock on the table, and yet the most important thing about it can’t be touched. The English keeps only the second half.'),
    ('entwickelt aus seinem Holzkopf Grillen', 'evolves out of its wooden brain grotesque ideas', 'A Holzkopf is a blockhead, and Grillen are whims, and also crickets. The table’s a blockhead with crickets in it.'),
    ('Sie wissen das nicht, aber sie tun es.', 'We are not aware of this, nevertheless we do it.', 'In German it’s “they”. They don’t know it, but they do it. The translators put themselves in, which is rather nice of them.'),
]


def english(L):
    a = find(L, lambda t: 'CHAPTER ONE: COMMODITIES' in t[:120]); b = find(L, lambda t: re.match(r'\[1\] ', t), a); return L[a:b]


def german(L):
    a = find(L, lambda t: t.startswith('ERSTES KAPITEL')); b = find(L, lambda t: t.startswith('(1) Karl Marx'), a); return [(p, re.sub(r'\s?\((?:[1-9])\)', '', t)) for p, t in L[a + 1:b]]


def steps(x):
    q = x.quote
    x.has('reduced by one-half the labour required to weave a given quantity of yarn into cloth', 'in 8 bushels of corn, and in unfavourable, only in four', '5 beds = 1 house', '= 10 lbs tea or = 40 lbs. coffee or = 1 quarter corn or = 2 ounces gold or = ½ ton iron', 'labour is its father and the earth its mother', 'virgin soil')
    b = lambda label, attr, *o: f'<div class="wd-b" role="group" aria-label="{label}">' + ''.join(f'<button type="button" data-{attr}="{v}" aria-pressed="{"true" if k == 0 else "false"}">{t}</button>' for k, (v, t) in enumerate(o)) + '</div>'
    return [
        ('heap', [('Things for sale', I)], 'A heap of things', f"""<p>If you want to know what’s peculiar about this society, look in a shop window. Other societies had things. This one has things for sale, and hardly anything that isn’t.</p>{q('an immense accumulation of commodities')}
          <p>So he picks one up and starts there.</p>"""),
        ('two', [('The coat', I)], 'Turn it over', f"""<p>Take a coat. It keeps you warm, and you can see how. It’s also worth something, and that you can’t see. You can turn it inside out and you won’t find it.</p>{b('Look at', 'two', (0, 'Its use'), (1, 'Its value'))}
          {q('not an atom of matter enters into its composition')}"""),
        ('equal', [('Corn', GO), ('Iron', M), ('What they share', I)], 'How can corn equal iron?', f"""<p>People swap so much corn for so much iron and nobody faints. But they’ve got nothing in common. You can’t eat iron, and you can’t make a plough out of corn. If they’re equal, there must be some third thing in both of them.</p>{b('Look at', 'equal', (0, 'The things'), (1, 'The third thing'))}
          <p>It can’t be weight or colour. The one thing left, he says, is that somebody had to work to make each of them.</p>{q('there exists in equal quantities something common to both')}"""),
        ('jelly', [('Tailoring', R), ('Ploughing', GO), ('Mining', M), ('Weaving', E), ('Just work', I)], 'Boiled down', f"""<p>But a tailor and a miner don’t do the same thing all day. To set their work equal you have to forget what each of them does. Forget the needle and the coal. All that’s left is that human beings got tired.</p>
          <p>Nobody sits down and does this sum. The market does it, every time a coat goes for so many tons of coal.</p>{q('a mere congelation of homogeneous human labour')}"""),
        ('social', [('Counts', R), ('Doesn’t', D), ('A bonus', GO), ('Usual time', I)], 'Slow doesn’t make it dearer', f"""<p>So if I’m lazy, is my cloth worth more? No. What counts is the time it usually takes, with ordinary skill and the tools most people have.</p>{b('The usual tools', 'loom', (10, 'Hand-loom'), (5, 'Power-loom'))}<label>Hours it takes you <output data-o="mine">10</output><input type="range" id="wd-mine" min="2" max="20" step="1" value="10"></label><p class="wd-out" id="wd-social" aria-live="polite"></p>
          <p>When the power-loom came to England it cut the work in half. The hand-loom weavers were as quick as they’d ever been. Overnight, an hour of theirs was worth half an hour.</p><p class="n">Ten hours is our number. The half is his.</p>"""),
        ('harvest', [('A summer’s work', GO)], 'A good year and a bad year', f"""<p>Same field, same people, same hours. In a good year they get eight bushels. In a bad one they get four.</p>{b('The harvest', 'crop', (8, 'Good year'), (4, 'Bad year'))}<p class="wd-out" id="wd-crop" aria-live="polite"></p>
          <p>More things can mean less value in each one. It’s going to matter a lot later on.</p>{q('The value of a commodity, therefore, varies directly as the quantity, and inversely as the productiveness, of the labour incorporated in it.')}"""),
        ('diamond', [('Work it takes to get one', I)], 'If you could make diamonds', f"""<p>Diamonds cost a lot because you have to dig through a mountain to find one. Then he wonders what would happen if somebody learned to make them out of carbon.</p>{b('The diamond', 'gem', (0, 'Out of a mine'), (1, 'Out of a lab'))}
          {q('If we could succeed at a small expenditure of labour, in converting carbon into diamonds, their value might fall below that of bricks.')}<p>People can now. They’re not cheaper than bricks yet, but they’ve dropped by about four fifths since 2020.</p><p class="n">How many dots go is up to us.</p>"""),
        ('useless', [('What you’re looking at', I)], 'Three things that don’t fit', f"""<p>Being useful isn’t enough, and neither is being work.</p>{b('Look at', 'odd', (0, 'Air'), (1, 'Your dinner'), (2, 'Coats nobody wants'))}<p class="wd-out" id="wd-odd" aria-live="polite" style="min-height: 7.9em"></p>
          <p>He also says, and people forget this, that labour doesn’t make all the wealth there is. Nature does half the job. He quotes William Petty for it:</p>{q('labour is its father and the earth its mother')}"""),
        ('linen', [('What’s being valued', I), ('The mirror', R)], 'The linen looks in the mirror', f"""<p>You can’t see the value of linen by looking at linen. “20 yards of linen are worth 20 yards of linen” tells you nothing. It needs something else to look at itself in.</p>{b('Who’s asking', 'ask', (0, 'The linen'), (1, 'The coat'))}
          <p>So the linen says: I’m worth a coat. Now the coat is doing something odd. Never mind wearing it. For the linen, this is what value looks like.</p>{q('the body of commodity B acts as a mirror to the value of commodity A')}"""),
        ('scales', [('Sugar', I), ('Iron', M)], 'Like weighing sugar', f"""<p>It’s a bit like scales. You can’t see how heavy a sugar-loaf is, so you put iron on the other side. For a moment nobody wants to make a nail out of it. It’s heaviness you can count.</p>
          <p>Then he stops himself. Sugar and iron really are heavy, whether or not anybody’s looking. A coat is only worth something among people who buy and sell.</p>{q('a non-natural property of both, something purely social, namely, their value')}"""),
        ('twice', [('Work in the linen', I), ('Work in a coat', R)], 'Two ways to get the same price', f"""<p>If the linen’s price goes up, is it because linen got harder to make, or because coats got easier? You can’t tell from the price. Try it.</p>
          <label>Hours in 20 yards of linen <output data-o="hl">10</output><input type="range" id="wd-hl" min="2" max="20" step="1" value="10"></label><label>Hours in one coat <output data-o="hc">10</output><input type="range" id="wd-hc" min="2" max="20" step="1" value="10"></label><p class="wd-out" id="wd-twice" aria-live="polite"></p>
          {q('the same change of magnitude in relative value may arise from totally opposite causes')}"""),
        ('aristotle', [('Beds', I), ('A house', R)], 'Aristotle got this far', f"""<p>Two thousand years earlier Aristotle looked at “five beds = one house” and saw the problem. They can’t be equal unless there’s something the same in both. He couldn’t find it. So he decided it was only a trick to keep trade going.</p>
          <p>Why didn’t he see that it was work? Marx’s answer is that the work was done by slaves. Where some people count for nothing, nobody’s going to notice that all work is equal.</p>{q('Greek society was founded upon slavery, and had, therefore, for its natural basis, the inequality of men and of their labour powers.')}"""),
        ('seat', [('What’s being valued', I), ('The mirror', R), ('Gold', GO)], 'Where money comes from', f"""<p>First the linen compares itself with everything. Turn that round, and everything compares itself with linen. Now linen’s special. You can swap it for anything.</p>{b('Who’s in the middle', 'seat', (0, 'Linen asks everyone'), (1, 'Everyone asks linen'), (2, 'Gold takes the seat'))}<p class="wd-out" id="wd-seat" aria-live="polite" style="min-height: 6.4em"></p>
          {q('Gold is now money with reference to all other commodities only because it was previously, with reference to them, a simple commodity.')}"""),
        ('table', [('A table', '#C79A62'), ('Its ideas', R)], 'The table stands on its head', f"""<p>Now the famous bit. A table is wood. Someone sawed it and planed it, and there’s no mystery about it. Then somebody puts a price on it.</p>{b('The table', 'table', (0, 'At home'), (1, 'In the shop'))}
          {q('it stands on its head, and evolves out of its wooden brain grotesque ideas, far more wonderful than “table-turning” ever was')}<p>Table-turning was a craze in the 1850s. People sat round in the dark with their hands on a table and waited for the dead to move it.</p>"""),
        ('between', [('People', I), ('Things', M), ('Who’s dealing with whom', R)], 'Things that deal with each other', f"""<p>You’ve never met whoever made your shirt. You met the shirt, and a price. We’re all working for each other all day long, and it reaches us as news about things: coffee’s up, oil fell, the market’s nervous.</p>{b('Look at', 'veil', (0, 'What you see'), (1, 'What’s going on'))}
          {q('a definite social relation between men, that assumes, in their eyes, the fantastic form of a relation between things')}<p>He calls it fetishism, after people who carve a god out of wood and then ask it for rain. It isn’t that anyone’s stupid. In a society like this, that’s how you really meet each other.</p>"""),
        ('gravity', [('Prices', I), ('The work it takes', R)], 'Like a house falling down', f"""<p>Prices jump about. Nobody’s in charge of them, and nobody making anything knows how much of it is wanted until it’s made. The work a thing takes only shows up as a kind of drag on the price.</p>{q('The law of gravity thus asserts itself when a house falls about our ears.')}
          <p>You find out you made too many when you’re out of a job.</p><p class="n">An invented price and an invented line. He explains much later, in volume III, why prices don’t settle right on it.</p>"""),
        ('four', [('For the lord', R), ('Sleep', D), ('Other colours: their own work', I)], 'Where there’s no mystery', f"""<p>Go somewhere without a market and it all clears up. He takes us on a little tour.</p>{b('Visit', 'tour', (0, 'Robinson Crusoe'), (1, 'A serf'), (2, 'A peasant family'))}<p class="wd-out" id="wd-tour" aria-live="polite" style="min-height: 7.9em"></p>
          {q('No matter, then, what we may think of the parts played by the different classes of people themselves in this society, the social relations between individuals in the performance of their labour, appear at all events as their own mutual personal relations')}<p class="n">The hours are ours.</p>"""),
        ('plan', [('What each of them puts in', I), ('What each of them gets', GO)], 'A club of free people', f"""<p>The last stop doesn’t exist yet. People own the means of production together, and they decide together what to make. Part of it is kept back to make more. The rest gets shared.</p>{b('Shared', 'share', (0, 'By hours worked'), (1, 'By what people need'))}<p class="wd-out" id="wd-share" aria-live="polite" style="min-height: 6.4em"></p>
          {q('does not strip off its mystical veil until it is treated as production by freely associated men, and is consciously regulated by them in accordance with a settled plan')}<p class="n">Our own twenty people. We’ve left out the part that’s kept back.</p>"""),
        ('today', [('One coat', I)], 'Look at your coat again', f"""<p>That’s the chapter. It started with a coat and it hasn’t really left it.</p>{b('Look at', 'who', (0, 'The coat'), (1, 'Who’s in it'))}
          <p>Someone picked the cotton. Someone else spun it, and dyed it, and sewed the sleeves on, and drove the lorry. Somebody dug the zip out of the ground. You’ll never meet them, and you’re wearing their day.</p><p class="n">We’ve drawn 72 people. There were more.</p>"""),
    ]


def about(link):
    return f"""<p>The English is the 1887 translation by Samuel Moore and Edward Aveling. Every quotation on this page is checked against it word for word when the page is made. Marx’s notes are in <a href="{link}">the archive’s copy</a>, and some of the best jokes are down there.</p>
    <p>This page shows what Marx says. Most economists today don’t think work explains prices, and Marxists have argued for a hundred and fifty years about how exactly it does. The numbers on the sliders are ours. The figures for today were looked up in December 2026.</p>
    <p>To go on: <a href="/capital/the-working-day/">chapter 10, the working day</a>, <a href="/capital/machinery/">chapter 15, machinery</a>, <a href="/capital/the-reserve-army/">chapter 25, the reserve army</a>, and <a href="/capital/blood-and-fire/">chapters 26 to 33, how it all started</a>.</p>"""
