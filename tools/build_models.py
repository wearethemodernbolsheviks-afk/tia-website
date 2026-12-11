"""Models: Marx's theory and planning as live machines, at /models/. Uses the Futures page design (futures.css) and
assets/models.js. Data: assets/models/us-profit-rate.json (BEA, Fed Z.1) and wiod2014.bin (tools/build_models_data.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parent.parent

MODELS = [
    {
        'slug': 'reproduction', 'md': 'repro', 'bp': 'm-repro', 'title': 'The reproduction schemes', 'kick': 'Capital, volume II',
        'lede': 'How a whole economy renews itself year after year: one department making the means of production, the other the means of life, each needing exactly what the other makes.',
        'cap': 'The two departments as towers of constant capital (blue), wages (red) and surplus value (gold), trading across the middle. It opens on Marx’s own figures from chapter 21. Change how much Department I saves, the composition of either department or the rate of surplus value, and watch the balance hold or break.',
        'keys': ['Values in Marx’s units; the starting point is his own example', 'One year a step; I accumulates first, II adjusts to what I leaves it', 'When II cannot absorb I’s output the rest goes unsold and I shrinks', 'Workers’ and owners’ consumption is all inside Department II'],
        'facts': [('Department I', 'means of production'), ('Department II', 'means of consumption'), ('Balance', 'I(v + s) = IIc'), ('Marx’s growth rate', '10% a year')],
        'body': [
            ('What Marx was after', 'In the second volume of Capital Marx asks a question economists before him had mostly skipped: how does the whole social product find its way back into production and consumption, every year, in the right amounts? He splits production into two departments. One makes machines, materials and fuel; the other makes what workers and owners consume. Each department’s product has a value made of constant capital, wages and surplus value, c + v + s.'),
            ('The balance', 'Department I needs some of its own product to replace its machines; the rest it must sell to Department II. Department II keeps the consumer goods its own people buy and sells the rest to the workers and owners of Department I. For the economy just to stay the same size, I’s wages and surplus value must equal II’s constant capital. To grow, I must make more means of production than II needs to replace its own, and that surplus is what both departments expand with.'),
            ('Why it breaks', 'Nothing in a market economy sets these proportions. Each firm invests for its own profit; the balance between departments is only enforced after the event, by unsold stock, falling prices and bankruptcies. A plan keeps the same arithmetic and turns it round: decide first how much of the year’s work goes to growth and how much to consumption, then make the departments fit. That choice, the share of surplus put back into production, is the first dial on the machine above.'),
        ],
    },
    {
        'slug': 'profit-rate', 'md': 'profit', 'bp': 'm-profit', 'title': 'The falling rate of profit', 'kick': 'Capital, volume III',
        'lede': 'Machines replace workers, but only workers make surplus value. So the more capital is sunk in machines, the lower the profit on each dollar of it, unless something pushes back.',
        'cap': 'Left: one capital split into constant capital, wages and surplus value, drawn to scale as the years pass. Right: the model’s rate of profit (red) beside the real rate for US nonfinancial corporations since 1946 (white), with its trend line. Turn up mechanisation and the rate sinks; turn up exploitation or the cheapening of machines and it holds.',
        'keys': ['US rate: pre-tax profits with IVA and CCAdj (BEA) over the previous year’s fixed capital at current cost (Fed Z.1)', 'Model starts at c/v = 4 and s/v = 60%, near the US rate of 1946', 'The model shows the tendency; it is not fitted to the data', 'One year every third of a second, 1946 to 2025, then round again'],
        'facts': [('US rate, 1946–69', 'about 12.5% on average'), ('US rate, 1980–2019', 'about 7.3%'), ('Low', '4.7% in 2001'), ('Formula', 'r = s / (c + v)')],
        'body': [
            ('The law', 'The rate of profit is surplus value over the whole capital advanced, s / (c + v). Competition drives every capitalist to cut costs with machinery, so constant capital grows faster than wages: the organic composition c/v rises. Since only living labour produces surplus value, if the rate of exploitation s/v stays the same the rate of profit has to fall. Marx called it a law of tendency: it works through the same process that also works against it.'),
            ('What pushes back', 'Exploitation can be raised: longer days, faster lines, wages held down. The machines themselves get cheaper as productivity rises, so c grows less than the number of machines. Capital can move abroad or into labour-heavy trades where cheap workers keep the composition low. And crises push back hardest of all, by destroying and devaluing capital so the survivors can start again on a smaller base.'),
            ('The record', 'Measured on US nonfinancial corporations, the rate ran around 12 to 15 per cent in the 1950s and 60s, fell through the 1970s, and has spent most of the time since between 5 and 9 per cent, with lows in the early 1980s, in 2001 and in 2009. It has risen since 2021. Economists argue over how best to measure it, but the long fall from the post-war boom is in nearly every version. The data here are public: the code that draws the chart reads the same file.'),
        ],
    },
    {
        'slug': 'world-plan', 'md': 'plan', 'bp': 'm-plan', 'title': 'Planning the world economy', 'kick': 'Planning',
        'lede': 'The real economy of the whole world in 2014, industry by industry and country by country. Say what people need more or less of, and solve, on your own device, for what every industry on Earth would have to make.',
        'cap': '2,464 bars: 56 industries in each of 43 economies and the rest of the world, from the World Input-Output Database. Move a dial to change final demand for a group of products, worldwide or in one economy; the page solves x = Ax + y for every industry at once and raises or lowers each bar by its change in output. Point at a bar to see it.',
        'keys': ['WIOD 2016 release, year 2014; values in 2014 US dollars', 'Coefficients under 0.05% dropped, columns rescaled: changes within a few per cent of the full table', 'Fixed coefficients: same methods, same trade patterns, no prices adjusting', 'Bar height: change as a share of the industry’s 2014 output, capped'],
        'facts': [('Industries', '2,464'), ('Coefficients', '181,152'), ('World output, 2014', 'about $161 trillion'), ('Solved', 'in your browser')],
        'body': [
            ('What it does', 'Every industry buys from others to make what it sells. Steel goes into cars, electricity into steel, cars into delivery, delivery into food. An input-output table records all of these flows for one year; from it you can work out, for any list of final needs, exactly how much every industry must produce, including everything needed to make the things needed to make them. That is x = (I − A)⁻¹ y, and the page computes it in a few dozen rounds every time you move a dial.'),
            ('What to try', 'Double health care everywhere and see how much chemistry, electricity and construction it pulls in, and from where. Cut fossil fuels to nothing and see which economies’ mining and refining go with them, and what they were feeding. Cut finance and advertising and see how little else depends on them. Build housing in one country and watch the ripples cross borders.'),
            ('What it leaves out', 'A real plan would count labour time and physical quantities, not 2014 dollars, and would choose between methods rather than keep the old ones; it would ask what the planet can carry. This is the skeleton of the calculation, not a plan. But it answers the oldest objection to planning, that the sums are too big: the whole world’s are done here in under a second on a phone.'),
        ],
    },
{
        'slug': 'prices', 'md': 'prices', 'bp': 'm-prices', 'title': 'Values into prices', 'kick': 'Capital, volume III',
        'lede': 'Every capitalist expects the same return on each dollar, whether it pays for machines or for workers. Only workers make surplus value. So where does the profit of a factory with almost no workers come from?',
        'cap': 'Marx’s five capitals from chapter 9 of Capital III, each a tower of machines and materials used up (blue), wages (red) and the profit it takes (gold). With competition off, each sells at its value and the labour-heavy ones are the most profitable. Turn competition up and surplus value flows from them to the machine-heavy ones until every capital earns the same rate.',
        'keys': ['Marx’s own figures: five capitals of 100, s/v = 100%', 'Inputs counted at value, as Marx did; see the blueprint for the debate', 'Totals of value and price, surplus value and profit, stay equal', 'Green: gains in the averaging; red: losses'],
        'facts': [('Average rate', '22% in Marx’s table'), ('Biggest loser', 'the most labour-heavy capital'), ('Totals', 'unchanged'), ('From', 'Capital III, chapter 9')],
        'body': [
            ('The puzzle', 'If only living labour creates surplus value, a capital that employs many workers should make more profit than one of the same size that mostly owns machines. In reality the rate of profit tends to even out across industries: capital leaves low-profit lines and floods into high-profit ones until no line is much better than another. Marx had seen this problem in Ricardo, and he answered it in the third volume of Capital.'),
            ('The answer', 'Commodities do not sell at their values. They sell at prices of production: what they cost to make plus the average rate of profit on the whole capital advanced. Labour-heavy industries sell below value, machine-heavy ones above; the surplus value produced in the first is realised as profit in the second. Nothing is created in the transfer. Total surplus value equals total profit, and total value equals total price.'),
            ('Why it matters', 'It means capitalists exploit the working class as a class, not each their own workers. A software firm with a handful of staff takes its share of surplus value squeezed out of warehouses, farms and factories elsewhere. And it means the rate of profit is a social average: when machinery rises anywhere, it falls for everyone.'),
        ],
    },
    {
        'slug': 'working-day', 'md': 'day', 'bp': 'm-day', 'title': 'The working day', 'kick': 'Capital, volume I',
        'lede': 'Part of the day pays for your wage. The rest is unpaid. Capital can grow the unpaid part in two ways: make the day longer, or make what you live on cheaper.',
        'cap': 'The working day on a 24-hour dial: blue is the time it takes to produce the value of the wage, red the unpaid surplus. It opens on an 8-hour day split by the real US wage share of 2023. Lengthen the day for absolute surplus value; make wage goods cheaper for relative surplus value; the bars on the right compare the two.',
        'keys': ['Opening split: 8 hours × the US wage share of 2023 (56.8%) = 4.5 hours paid', 'The wage share includes managers’ pay, so most workers’ split is worse', 'Productivity here means cheaper wage goods, not faster work', 'Rate of surplus value = unpaid ÷ paid hours'],
        'facts': [('Paid, of 8 hours', 'about 4.5'), ('Unpaid', 'about 3.5'), ('Rate of surplus value', 'about 78%'), ('From', 'Capital I, parts 3 to 5')],
        'body': [
            ('What the wage buys', 'The worker sells not labour but labour power, the capacity to work for a day. Its price, the wage, is set by what it costs to keep a worker going: food, rent, clothes, children. If producing those takes four and a half hours of social labour, then after four and a half hours the worker has made the value of the wage. Every hour after that is surplus labour, and its product belongs to the employer.'),
            ('Two ways to more', 'The first is to stretch the day, or fill it more densely: absolute surplus value. It meets the limits of the body and of the working class’s resistance; the history of factory acts is a history of that fight. The second is to cut the hours needed to cover the wage by making wage goods more cheaply: relative surplus value. Machines, cheaper food, cheaper clothes. The day stays the same and the unpaid part grows anyway.'),
            ('Why productivity never set us free', 'Productivity has multiplied many times over since the eight-hour day was won, yet the working week has hardly moved since 1940. Under capital, rising productivity goes first into relative surplus value. A planned economy could turn the same gains into free time instead.'),
        ],
    },
    {
        'slug': 'goodwin', 'md': 'goodwin', 'bp': 'm-goodwin', 'title': 'The growth cycle', 'kick': 'Marxian dynamics',
        'lede': 'Booms raise wages; wages eat profit; profit is investment; investment is jobs. Richard Goodwin turned Marx’s account of the cycle into two equations. Here they run beside the US economy since 1950.',
        'cap': 'Employment rate across, wage share of output up. The red loop is Goodwin’s model: the economy circling its point of rest for ever. The white points are the United States, year by year from 1950 to 2023. Change how much capital each unit of output needs, how much profit is reinvested and how hard workers can bargain.',
        'keys': ['US wage share: Penn World Table 11.0; employment: 1 minus the BLS unemployment rate', 'Model calibrated to the US averages since 1950', 'Productivity growth 2% and labour-force growth 1% a year, fixed', 'The real data loops, and also drifts: the model has no drift'],
        'facts': [('US wage share, 1970', '64.9%'), ('US wage share, 2023', '56.8%'), ('Model cycle', 'about 29 years, as set'), ('Model', 'Goodwin, 1967')],
        'body': [
            ('Marx’s cycle', 'In the first volume of Capital Marx describes how accumulation draws the reserve army of the unemployed into work, wages rise, profit is squeezed, accumulation slows, the reserve army grows again and wages fall back. The rate of accumulation, he wrote, is the independent variable and wages the dependent one. In 1967 the economist Richard Goodwin wrote this down as a pair of equations borrowed from biology, where foxes and rabbits rise and fall in turn.'),
            ('Running it', 'At the point of rest, employment and the wage share hold steady. Push the economy away from it and it circles back round, never settling: high employment lifts wages, the profit share falls, investment slows, employment drops, wages weaken, profit recovers. The cycle is built into the class relation itself; it needs no outside shock.'),
            ('What the US shows', 'The real path loops in the way the model turns, through the late 1960s, the early 1980s, 2000 and 2009. But it also drifts downward: the wage share fell from about 65% in 1970 to under 57% in 2023. That drift is the record of defeats the model does not contain: broken strikes, moved factories, shrinking unions.'),
        ],
    },
]


def page(B, m):
    v = B._v
    import blueprints
    svg, calls = blueprints.SHEETS[m['bp']]()
    facts = ''.join(f'<div><span>{B.esc(k)}</span><b>{B.esc(x)}</b></div>' for k, x in m['facts'])
    body = ''.join(f'<section class="fx-sec-t"><h2 class="dk-h2">{B.esc(h)}</h2><p>{B.esc(t)}</p></section>' for h, t in m['body'])
    calls_html = ('<ol class="fx-bp-list">' + ''.join(f'<li>{B.esc(c)}</li>' for c in calls) + '</ol>') if calls else ''
    others = ''.join(f'<a href="/models/{q["slug"]}/"><img src="/assets/models/{q["slug"]}.webp" alt="" loading="lazy"><span><small>{B.esc(q["kick"])}</small>{B.esc(q["title"])}</span></a>' for q in MODELS if q is not m)
    html = f"""<div class="dk-main fx-page">
  <section class="dk-hero" style="padding-bottom: 28px">
    <p class="dk-kick">{B.dm()}Models · {B.esc(m['kick'])}{B.dm()}</p>
    <h1 class="dk-h1">{B.esc(m['title'])}</h1>
    <p class="dk-lede">{B.esc(m['lede'])}</p>
  </section>
  <figure class="fx md s-figx" data-md="{m['md']}"><div class="fx-wrap"><canvas class="md-cv" aria-label="{B.esc(m['title'])}, a live model"></canvas></div><figcaption><b>Model</b> {B.esc(m['cap'])}</figcaption><ul class="fx-key">{''.join(f'<li>{B.esc(k)}</li>' for k in m['keys'])}</ul></figure>
  <div class="fx-facts">{facts}</div>
  <section class="fx-bp"><h2 class="dk-h2">Blueprint: how it works</h2><div class="fx-bp-sheet">{svg}</div>{calls_html}</section>
  {body}
  <section class="fx-more"><h2 class="dk-h2">The other models</h2><div class="fx-cards">{others}<a href="/plan/"><img src="/assets/models/world-plan.webp" alt="" loading="lazy"><span><small>Planning</small>The US economy, in hours of labour</span></a></div></section>
</div>
<script src="/assets/models.js?v={v('assets/models.js')}" defer></script>"""
    head = f'<link rel="stylesheet" href="/assets/sheet.css?v={v("assets/sheet.css")}"><link rel="stylesheet" href="/assets/futures.css?v={v("assets/futures.css")}">'
    out = B.page(f"{m['title']} · Models · Technical Invariance Authority", m['lede'], f"/models/{m['slug']}/", html, script=False, active='Lab', head=head, og=f"/assets/og/models-{m['slug']}.jpg")
    d = ROOT / 'models' / m['slug']; d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(out, encoding='utf-8')


def index(B):
    v = B._v
    cards = ''.join(f'<a class="fx-big" href="/models/{m["slug"]}/"><img src="/assets/models/{m["slug"]}.webp" alt="" loading="lazy">'
                    f'<span class="fx-n">{i:02d}</span><span class="fx-t"><small>{B.esc(m["kick"])}</small><b>{B.esc(m["title"])}</b><em>{B.esc(m["lede"])}</em></span></a>' for i, m in enumerate(MODELS, 1))
    html = f"""<div class="dk-main fx-page">
  <section class="dk-hero" style="padding-bottom: 28px">
    <p class="dk-kick">{B.dm()}Models{B.dm()}</p>
    <h1 class="dk-h1">Theory you can run</h1>
    <p class="dk-lede">The arguments of Capital, and the arithmetic of planning, as machines with dials. Each runs on real figures where real figures exist, with a blueprint that shows the working.</p>
  </section>
  <div class="fx-grid">{cards}</div>
  <p class="fx-note">Models simplify on purpose; each says on its own page what it leaves out. See also <a href="/futures/">Futures</a>, the megaprojects a planned humanity could build, and <a href="/plan/">the US economy planned in hours of labour</a>.</p>
</div>"""
    head = f'<link rel="stylesheet" href="/assets/sheet.css?v={v("assets/sheet.css")}"><link rel="stylesheet" href="/assets/futures.css?v={v("assets/futures.css")}">'
    out = B.page('Models · Technical Invariance Authority', 'Marx’s theory and the arithmetic of planning, as live models with real data.', '/models/', html, script=False, active='Lab', head=head, og='/assets/og/models-world-plan.jpg')
    (ROOT / 'models').mkdir(exist_ok=True)
    (ROOT / 'models' / 'index.html').write_text(out, encoding='utf-8')


def build():
    import build_archive as B
    for m in MODELS:
        page(B, m)
    index(B)


if __name__ == '__main__':
    build()
