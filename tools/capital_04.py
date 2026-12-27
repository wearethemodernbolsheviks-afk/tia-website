"""Capital in motion, chapters 4 to 9: where profit comes from (/capital/the-trick/). Scenes: tools/capital/4.js. Shared parts: capital_motion.py."""
import re
from capital_motion import R, I, D, M, esc, find
NUM, SLUG, TITLE = 4, 'the-trick', 'The trick'
LABEL = 'Chapters 4 to 9'
E, GO = '#96764F', '#D9A93F'
ALT = 'Dots that turn into money, yarn, hours and people as you read. Each step describes what they show.'
LEDE = 'Somebody buys everything at a fair price, sells everything at a fair price, and ends up with more money than he started with. Nobody’s been cheated. So where did it come from? This is the part everything else in the book stands on.'
DESC = 'Chapters 4 to 9 of Marx’s Capital in moving pictures: money that makes more money, why nobody gets rich just by trading, what an employer really buys, and the twenty pounds of yarn where the profit turns up. With the whole text in English and German.'
SECT = [('Money that makes money', 'Die allgemeine Formel des Kapitals'), ('Why that shouldn’t work', 'Widersprüche der allgemeinen Formel'), ('What’s for sale', 'Kauf und Verkauf der Arbeitskraft'), ('Work, anywhere and at any time', 'Arbeitsprozeß'), ('Where the extra comes from', 'Verwertungsprozeß'), ('Dead labour and living labour', 'Konstantes Kapital und variables Kapital'),
        ('How to measure it', 'Der Exploitationsgrad der Arbeitskraft'), ('Pounds of yarn, and the last hour', 'Produktenwert, Seniors „Letzte Stunde“, Mehrprodukt')]
EN_HEADS = [r'CHAPTER FOUR', r'^CHAPTER FIVE', r'^CHAPTER SIX', r'CHAPTER SEVEN', r'^SECTION 2\.THE PRODUCTION', r'^CHAPTER EIGHT', r'^CHAPTER NINE', r'^SECTION 2\.$']
DE_HEADS = [r'1\. Die allgemeine', r'2\. Widerspr', r'3\. Kauf', r'1\. Arbeitsproz', r'2\. Verwertungs', r'SECHSTES', r'SIEBENTES', r'2\. Darstellung']

NOW = [
    ('52.8%', 'of what American businesses produced in the spring of 2026 went to the people who worked there. That’s the lowest since they started counting in 1947. It was around 63% before 2001.', [('MASEconomics, from Bureau of Labor Statistics figures', 'https://maseconomics.com/labor-share-of-income-record-low/')]),
    ('$2.86 million', 'is what Nvidia made in profit last year for each person on its payroll. Most of the people who actually make the chips work for other companies and aren’t in that count.', [('International Business Times, December 2026', 'https://www.ibtimes.com/royalty-pharma-leads-profit-per-employee-ranking-3811258')]),
    ('312 years', 'is how long an average American worker would need to earn what the boss of a big company got in 2025. It’s an average for the 500 in the main share index, and it leaves Elon Musk out, because he breaks the chart.', [('AFL-CIO, Executive Paywatch 2026', 'https://aflcio.org/paywatch')]),
    ('Over $50 billion', 'a year is taken from low-paid workers in America by employers who don’t pay them what the law says. None of that is in Marx’s sum. He assumes everyone gets paid in full.', [('Economic Policy Institute', 'https://www.epi.org/publication/nearly-1-billion-in-stolen-wages-was-recovered-for-workers-in-2025/')]),
    ('92%', 'of the British companies that tried a four-day week on full pay decided to carry on with it. Professor Senior would have told them they’d be ruined by the Friday.', [('Euronews, February 2023', 'https://euronews.com/next/2023/02/21/uk-four-day-week-trial-hailed-as-a-major-breakthrough-as-92-of-companies-keep-the-shorter-')]),
    ('52.6%', 'of the world’s income in 2025 went to people for working. If their share were still what it was ten years earlier, each of them would have about $196 more a year.', [('ILOSTAT, 2026', 'https://ilostat.ilo.org/blog/the-world-of-work-and-the-2030-agenda-a-ten-year-review/')]),
]

LOST = [
    ('Seine Schmetterlingsentfaltung muß in der Zirkulationssphäre und muß nicht in der Zirkulationssphäre vorgehn.', 'His development into a full-grown capitalist must take place, both within the sphere of circulation and without it.', 'In German the man with the money is a caterpillar, and what we’re waiting for is the butterfly. The English has him growing up.'),
    ('zu erwarten hat als die - Gerberei', 'has nothing to expect but — a hiding', 'The worker’s carrying his own skin to market, and what’s waiting for him in German is the tannery. The translators made a pun out of it instead. For once I think the English is as good.'),
    ('ein beseeltes Ungeheuer, das zu "arbeiten" beginnt, als hätt\' es Lieb\' im Leibe', 'a live monster that is fruitful and multiplies', 'The German’s from Goethe’s Faust, from a drinking song about a rat that’s eaten poison and runs around as if it had love in its belly. The English swaps it for a line out of Genesis.'),
    ('verwandelt sich so in ein automatisches Subjekt', 'assumes an automatically active character', 'Marx says it turns into an automatic subject. Something that acts by itself, with nobody behind it. A great deal has been written in Germany about those two words, and they aren’t in the English.'),
    ('Mehrwert', 'surplus-value', 'Mehrwert just means “more value”, or added value. Every German sees it on their shopping receipt, because sales tax is called Mehrwertsteuer. “Surplus” makes it sound like something left over in a shed.'),
]


def english(L):
    a = find(L, lambda t: 'CHAPTER FOUR: THE GENERAL FORMULA' in t[:120]); b = find(L, lambda t: re.search(r'CHAPTER TEN\b', t[:140]), a); out = []; on = True
    for p, t in L[a:b]:                                                                                         # six chapters, each with its notes at the end
        if re.search(r'^(PART|CHAPTER) ', t): on = True
        if re.match(r'\[\d+\] ', t): on = False
        if on: out.append((p, t))
    return out


def german(L):
    a = find(L, lambda t: t.startswith('VIERTES KAPITEL')); b = find(L, lambda t: t.startswith('ACHTES KAPITEL'), a); out = []; on = True
    for p, t in L[a:b]:
        if re.match(r'(FÜNFTES|SECHSTES|SIEBENTES) KAPITEL', t): on = True
        elif re.match(r'\(\d{1,2}[a-z]?\) ', t): on = False
        if on and '| Inhalt |' not in t: out.append((p, re.sub(r'\s?\([1-9]\)', '', t).replace('Kapitalisten- raupe', 'Kapitalistenraupe')))
    return out


def steps(x):
    q = x.quote
    x.has('sells wine worth £40 to B, and obtains from him in exchange corn to the value of £50', 'ten shillings were paid for the cotton, two shillings for the substance of the spindle worn away, and three shillings for the labour-power', '27 shillings have been transformed into 30 shillings', '£410 const. + £90 var.', '18%', 'which = £52 var. + £80 surpl', 'necessary labour = 3 31/33 hours', 'from 5¾ hours to 4¾ hours', '82 14/23%', 'from 11½ to 10½')
    b = lambda label, attr, *o: f'<div class="wd-b" role="group" aria-label="{label}">' + ''.join(f'<button type="button" data-{attr}="{v}" aria-pressed="{"true" if k == 0 else "false"}">{t}</button>' for k, (v, t) in enumerate(o)) + '</div>'
    return [
        ('loop', [('Things', I), ('Money', GO)], 'Two ways round', f"""<p>A farmer sells some corn and buys a coat. The money’s only passing through. He wanted a coat, he’s got one, and that’s the end of it.</p>{b('Who', 'loop', (0, 'The farmer'), (1, 'The merchant'))}
          <p>A merchant does it the other way round. He starts with money, buys cotton and sells it again. He didn’t want the cotton. He wants his money back, and there’d be no sense in it unless it came back bigger.</p>{q('The money, therefore, is not spent, it is merely advanced.')}"""),
        ('grow', [('The first £100', I), ('What it’s grown', GO)], 'It never has enough', f"""<p>A coat wears out and you’ve got enough coats. Money’s different. £110 is only another sum of money, just like the £100 was, so off it goes again.</p><label>Times round, at 10% each time <output data-o="times">1</output><input type="range" id="wd-times" min="0" max="20" step="1" value="1"></label><p class="wd-out" id="wd-grow" aria-live="polite"></p>
          {q('while the miser is merely a capitalist gone mad, the capitalist is a rational miser')}<p>If you only look at the money, it seems to breed. Marx says it lays golden eggs.</p>"""),
        ('dearer', [('Goods going round', I)], 'Everyone charges 10% more', f"""<p>So where does the extra come from? The easy answer is that he sells for more than the thing is worth. All right, let him. Let everybody do it.</p>{b('Prices', 'dear', (0, 'Fair prices'), (1, '10% dearer'))}<p class="wd-out" id="wd-dear" aria-live="polite"></p>
          {q('Our friend gained 10 as a seller only to lose it again as a buyer.')}"""),
        ('cheat', [('A', I), ('B', GO), ('Swindled', R)], 'Or he cheats', f"""<p>What if he’s just clever? A has £40 worth of wine. B has £50 worth of corn, and isn’t paying attention. They swap.</p>{b('The swap', 'swap', (0, 'Before'), (1, 'After'))}
          <p>A’s £10 up and B’s £10 down. There was £90 on the table before and there’s £90 now. It explains one rich man. It can’t explain a whole class of them.</p>{q('The capitalist class, as a whole, in any country, cannot over-reach themselves.')}"""),
        ('riddle', [('The man with the money', GO)], 'The riddle', f"""<p>So it can’t come from trading. And if he sits at home and never trades, it won’t come from there either. Marx sets it out like a puzzle in a newspaper.</p>{q('must buy his commodities at their value, must sell them at their value, and yet at the end of the process must withdraw more value from circulation than he threw into it at starting')}
          {b('Mr. Moneybags', 'fly', (0, 'So far'), (1, 'What he wants to be'))}<p>In German he’s a caterpillar.</p>"""),
        ('special', [('Things for sale', M), ('This one', R)], 'He has to get lucky', f"""<p>There’s only one way out. Somewhere on the market there must be a thing that makes more value when you use it than you paid for it. Bread’s no good, you eat it and it’s gone.</p>{q('whose use-value possesses the peculiar property of being a source of value')}
          <p>And there is one. It’s standing over there with its hands in its pockets.</p><p>He isn’t buying a person, that would be slavery. He’s buying what a person can do, for a day at a time. Marx calls it labour-power.</p>"""),
        ('worth', [('What it takes to keep you going', I)], 'What does a day of you cost?', f"""<p>The same as anything else: whatever it takes to make another one. You’ve got to eat and sleep somewhere, and turn up tomorrow. You’ll die one day, so children come into it as well.</p>
          <p>How much that is depends on where you are and what people there have fought for. Nobody in Marx’s time put a phone on the list.</p>{q('there enters into the determination of the value of labour-power a historical and moral element')}<p class="n">In his example it all takes six hours’ work a day, which is three shillings. How we’ve split it up is our guess.</p>"""),
        ('door', [('The one with money', GO), ('The one without', I)], 'No admittance except on business', f"""<p>On the market they’re equals. One’s buying, the other’s selling, and either of them can walk off. Everybody gets a fair price.</p>{b('Where', 'gate', (0, 'On the market'), (1, 'Through the door'))}
          {q('There alone rule Freedom, Equality, Property and Bentham.')}<p>Then they go through a door with a sign on it, and something happens to their faces. One’s smirking. The other’s hanging back, he says, like someone who has brought his own skin to market and has nothing to expect but a hiding.</p>"""),
        ('bee', [('Built', GO), ('Planned', R)], 'The worst architect and the best bee', f"""<p>Before he goes on he stops to look at work itself, any work, in any century. A bee builds better than plenty of architects.</p>{b('Who’s building', 'bee', (0, 'The bee'), (1, 'The architect'))}
          {q('what distinguishes the worst architect from the best of bees is this, that the architect raises his structure in imagination before he erects it in reality')}<p>You can’t tell from the result who was giving the orders. He puts it like this:</p>{q('As the taste of the porridge does not tell you who grew the oats')}"""),
        ('excuse', [('Cotton', M), ('Spindle', E), ('Wages', I), ('Yarn', '#B9A98A')], 'Fifteen shillings in, fifteen out', f"""<p>Now to business. He buys ten pounds of cotton for ten shillings. Two shillings’ worth of spindle wears out. He pays a spinner three shillings, she works six hours, and he’s got ten pounds of yarn. It’s worth exactly fifteen shillings.</p><p>He can’t believe it. He tries everything.</p>
          {b('He says', 'say', (0, 'I meant to make money'), (1, 'I could have spent it'), (2, 'I gave her work'), (3, 'I worked too'))}<p class="wd-out" id="wd-say" aria-live="polite" style="min-height: 6.4em"></p>"""),
        ('trick', [('Cotton and spindle', M), ('Wages', I), ('Extra', R)], 'Then he laughs', f"""<p>Three shillings keeps her alive for a day, and it takes six hours to earn that much. But he’s bought the whole day.</p><label>Hours he keeps her <output data-o="day">6</output><input type="range" id="wd-day" min="2" max="14" step="1" value="6"></label><p class="wd-out" id="wd-trick" aria-live="polite" style="min-height: 4.8em"></p>
          <p>He paid the full price for everything. So did whoever bought the yarn. Nobody broke a rule, and there’s money on the table that wasn’t there this morning.</p>{q('The trick has at last succeeded; money has been converted into capital.')}"""),
        ('dead', [('Work done before', M), ('Work being done', R)], 'Dead work and living work', f"""<p>The cotton and the machine were made by somebody too. What they’re worth goes across into the yarn and not a farthing is added on the way. He calls it dead labour. It has to wait for somebody living to move it.</p>
          {q('It deserts the consumed body, to occupy the newly created one.')}<p>So he sorts capital into two. What’s spent on things he calls constant, because it comes out as it went in. What’s spent on people he calls variable, because more comes out.</p>"""),
        ('rate', [('Things', M), ('Wages', I), ('Extra', R)], '18% or 100%', f"""<p>Somebody puts in £500 and gets out £590. £410 went on machines and materials, £90 on wages.</p>{b('Who’s counting', 'rate', (0, 'The owner'), (1, 'Marx'))}<p class="wd-out" id="wd-rate" aria-live="polite" style="min-height: 6.4em"></p>
          {q('an exact expression for the degree of exploitation of labour-power by capital, or of the labourer by the capitalist')}<p class="n">Both percentages are right. They answer different questions, and only one of them gets put in the annual report.</p>"""),
        ('mill', [('For herself', I), ('For him', R), ('Not at work', D)], 'A real mill, April 1871', f"""<p>A manufacturer gave Marx his actual figures. Ten thousand spindles, £378 a week on cotton, coal and wear and tear, and £52 on wages. After all that there was £80 left over.</p>
          <p>Eighty over fifty-two is about 154%. In a ten-hour day it comes to not quite four hours for her wages and a bit over six for him.</p><p class="n">We’ve drawn the day from six till four. Nobody rings a bell when the first part ends. Every minute’s a bit of both.</p>"""),
        ('last', [('Cotton, coal, machines', M), ('Wages', I), ('Profit', R)], 'Senior’s last hour', f"""<p>In 1836 the mill owners wanted a professor to say that ten hours a day would ruin them. They sent for one from Oxford. Nassau Senior worked out that all the profit gets made in the last hour, so if you cut it, there’s none.</p>
          {b('Who’s explaining', 'last', (0, 'Senior'), (1, 'Marx'))}{b('The day', 'cut', (0, '11½ hours'), (1, 'An hour less'))}<p class="wd-out" id="wd-last" aria-live="polite" style="min-height: 7.9em"></p>
          {q('Whenever your “last hour” strikes in earnest, think of the Oxford Professor.')}<p class="n">One block for each half-hour. The ten-hour law came in, and the mills did fine.</p>"""),
        ('yours', [('For your pay', I), ('For somebody else', R), ('Off', D)], 'And your day?', """<p>Try it with your own job, nine to five. The second number’s the hard one, because nobody will tell you what it is. That’s worth noticing too.</p>
          <label>What you’re paid an hour <output data-o="pay">20</output><input type="range" id="wd-pay" min="5" max="100" step="1" value="20"></label><label>What an hour of your work adds <output data-o="add">50</output><input type="range" id="wd-add" min="10" max="150" step="1" value="50"></label><p class="wd-out" id="wd-yours" aria-live="polite" style="min-height: 4.8em"></p>
          <p>If you’d like to do it properly, <a href="/calculators/#unpaid">there’s a calculator</a>.</p><p class="n">Leave the cost of materials out of the second number. Any currency will do.</p>"""),
    ]


def about(link):
    return f"""<p>These are chapters 4 to 9 in English and 4 to 7 in German. The English is the 1887 translation by Samuel Moore and Edward Aveling, and every quotation on this page is checked against it word for word when the page is made. Marx’s notes are in <a href="{link}">the archive’s copy</a>.</p>
    <p>We’ve corrected two figures in our copy. In the part about Senior it said the day was cut to 10 hours, where the German has 10½ and only that gives Marx’s 82 per cent. And eight hours’ spinning makes 13⅓ pounds of yarn, where our copy had 13⅔.</p>
    <p>This is Marx’s account of profit. Most economists today explain it in other ways, by risk, waiting, or what capital itself contributes, and he argues with early versions of all three in here. The figures for today were looked up in December 2026.</p>
    <p>To go on: <a href="/capital/the-commodity/">chapter 1, the commodity</a>, <a href="/capital/the-working-day/">chapter 10, the working day</a>, <a href="/capital/machinery/">chapter 15, machinery</a>, and <a href="/calculators/">the calculators</a>.</p>"""
