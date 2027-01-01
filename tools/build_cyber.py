"""The cybernetic plan: /plan/ (the engine) and /plan/theory/ (the field of study it is built on).
Also writes assets/cyber/us2019.json, the real US table prepared for the engine. Called from build_archive.py."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SHORT = ['Farms', 'Forestry and fishing', 'Oil and gas', 'Mining', 'Mining support', 'Utilities', 'Construction', 'Wood products',
         'Glass and cement', 'Primary metals', 'Metal products', 'Machinery', 'Computers and chips', 'Electrical equipment', 'Cars and trucks',
         'Planes, ships, trains', 'Furniture', 'Other manufacturing', 'Food and drink', 'Textiles', 'Clothing and shoes', 'Paper', 'Printing',
         'Fuel refining', 'Chemicals', 'Plastics and rubber', 'Wholesale', 'Car dealers', 'Food shops', 'General stores', 'Other shops',
         'Air transport', 'Rail', 'Shipping', 'Trucking', 'Buses and transit', 'Pipelines', 'Transport support', 'Warehousing',
         'Publishing and software', 'Film and music', 'Telecoms and broadcasting', 'Data and internet', 'Banking', 'Securities',
         'Insurance', 'Funds and trusts', 'Housing', 'Other real estate', 'Rental and leasing', 'Legal services', 'Computer services',
         'Science and engineering', 'Head offices', 'Admin and support', 'Waste and cleanup', 'Education', 'Clinics and doctors',
         'Hospitals', 'Nursing and care homes', 'Social assistance', 'Arts and sport', 'Recreation', 'Hotels', 'Restaurants and cafés',
         'Repair and personal services', 'Defence', 'Federal services', 'Federal enterprises', 'State and local services', 'Local enterprises']

# Where each industry's final output goes in a planned economy, as shares of (households through vouchers, investment, common needs, administration).
# A rough rule, stated on the page: health and education become common needs, as in Marx's list of deductions; government is common
# needs and administration; capital goods are mostly investment; everything else is bought with vouchers.
def split(i, grp):
    if i == 66: return (0, 0, 0, 1)                       # defence: counted as administration
    if i in (67, 68, 69, 70): return (0, 0, 0.6, 0.4)    # government: services in common, and administration
    if i in (56, 57, 58, 59, 60): return (0, 0, 1, 0)    # education, health, care: the common satisfaction of needs
    if i == 6: return (0, 0.85, 0.15, 0)                 # construction: mostly new buildings and works
    if i in (10, 11, 12, 13, 15): return (0.4, 0.6, 0, 0)
    if i == 14: return (0.7, 0.3, 0, 0)
    if i in (39, 51, 52): return (0.5, 0.5, 0, 0)
    if i == 53: return (0, 1, 0, 0)
    if i == 48: return (0.5, 0.5, 0, 0)
    return (1, 0, 0, 0)


def prep_data():
    D = json.loads((ROOT / 'assets' / 'plan' / 'us2019.json').read_text())
    n = len(D['codes']); A, x, fd = D['A'], D['x'], D['fd']
    # remove imports: each product's domestic share of supply = its output / (all uses of it)
    use = [fd[i] + sum(A[i][j] * x[j] for j in range(n)) for i in range(n)]
    d = [min(1.0, x[i] / use[i]) if use[i] > 0 else 1.0 for i in range(n)]
    Ad = [[round(A[i][j] * d[i], 7) for j in range(n)] for i in range(n)]
    fdd = [fd[i] * d[i] for i in range(n)]
    sp = [split(i, D['group'][i]) for i in range(n)]
    out = {'names': SHORT, 'long': D['names'], 'group': D['group'], 'groups': D['groups'], 'A': Ad, 'h': D['h'], 'x': x,
           'dom': [round(v, 4) for v in d], 'fd': [round(v, 2) for v in fdd], 'split': sp,
           'hours': D['hours_total'], 'people': 328.2e6, 'workers': 157.5e6,
           'source': D['source'] + '; imports removed using each product\'s domestic share of supply. ' + D['hsource'] + '.'}
    p = ROOT / 'assets' / 'cyber' / 'us2019.json'; p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(out, separators=(',', ':')), encoding='utf-8')
    return out


CSS = """
.cy-wrap { max-width: 1480px; margin: 0 auto; padding: 0 clamp(14px, 3vw, 40px); }
.cy-hero h1 { font-size: clamp(42px, 6vw, 92px) !important; line-height: 0.95; margin: 0 0 18px; }
.cy-hero .dk-lede { max-width: 820px; }
.cy-sec { margin: clamp(40px, 7vw, 96px) 0; }
.cy-sec > h2 { font: 700 clamp(26px, 3vw, 44px)/1.05 var(--display, inherit); margin: 0 0 10px; }
.cy-sec > .cy-sub { max-width: 860px; font: 400 18px/1.55 var(--serif); color: #CFC6BD; margin: 0 0 22px; }
.cy-n { font: 12px var(--mono); letter-spacing: 0.16em; color: #FF6B5E; display: block; margin-bottom: 8px; }
#cy-ops { display: grid; grid-template-columns: minmax(0, 1fr) 360px; gap: 14px; }
@media (max-width: 1100px) { #cy-ops { grid-template-columns: 1fr; } }
.cy-bar { grid-column: 1 / -1; display: flex; flex-wrap: wrap; gap: 8px; align-items: center; font: 12px var(--mono); color: #CFC6BD; }
.cy-bar button, .cy-tabs button, .cy-btn { padding: 8px 12px; border: 1px solid #3A3A3A; background: #0B0B0B; color: #F1EEEA; font: 12px var(--mono); letter-spacing: 0.06em; cursor: pointer; }
.cy-bar button:hover, .cy-btn:hover { border-color: #FF2A2A; }
.cy-bar button.on, .cy-tabs button.on { background: #FF2A2A; border-color: #FF2A2A; color: #000; }
.cy-bar .cy-clock { font: 700 15px var(--mono); color: #FFFFFF; margin-right: 8px; min-width: 150px; }
.cy-bar .cy-sp { flex: 1; }
.cy-shock { border-color: #5A2A2A !important; color: #FFB3AC !important; }
#cy-room { width: 100%; height: min(70vh, 720px); min-height: 460px; display: block; background: #050505; border: 1px solid #222; cursor: crosshair; }
.cy-side { border: 1px solid #222; background: #070707; display: flex; flex-direction: column; min-height: 0; max-height: min(70vh, 720px); }
@media (max-width: 1100px) { .cy-side { max-height: none; } }
.cy-tabs { display: flex; } .cy-tabs button { flex: 1; border-width: 0 0 1px 0; padding: 10px 6px; }
.cy-pane { padding: 14px 16px; overflow: auto; font: 14px/1.45 var(--serif); color: #DED6CD; }
.cy-pane[hidden] { display: none; }
.cy-pane h3 { font: 600 12px var(--mono); letter-spacing: 0.14em; color: #FF6B5E; margin: 16px 0 8px; text-transform: uppercase; }
.cy-pane h3:first-child { margin-top: 0; }
.cy-ctl { margin: 0 0 12px; } .cy-ctl label { display: flex; justify-content: space-between; gap: 10px; font: 12px var(--mono); color: #EDE6DC; }
.cy-ctl label b { color: #FFFFFF; font-weight: 600; } .cy-ctl input[type=range] { width: 100%; accent-color: #FF2A2A; margin: 6px 0 0; }
.cy-ctl small { display: block; font: 12px/1.4 var(--serif); color: #9A9089; margin-top: 2px; }
.cy-ctl select { width: 100%; margin-top: 6px; background: #0B0B0B; color: #F1EEEA; border: 1px solid #3A3A3A; padding: 6px; font: 12px var(--mono); }
.cy-kv { display: grid; grid-template-columns: 1fr auto; gap: 4px 12px; font: 12px var(--mono); color: #CFC6BD; margin: 0 0 10px; }
.cy-kv b { color: #FFFFFF; font-weight: 600; text-align: right; }
.cy-charts { grid-column: 1 / -1; display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; }
@media (max-width: 1000px) { .cy-charts { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (max-width: 560px) { .cy-charts { grid-template-columns: 1fr; } }
.cy-ch { border: 1px solid #222; background: #070707; padding: 10px 12px; }
.cy-ch b { display: block; font: 600 11px var(--mono); letter-spacing: 0.12em; color: #FF6B5E; text-transform: uppercase; }
.cy-ch span { display: block; font: 12px var(--serif); color: #9A9089; min-height: 18px; }
.cy-ch canvas { width: 100%; height: 120px; display: block; margin-top: 6px; }
#cy-log { grid-column: 1 / -1; border: 1px solid #222; background: #070707; padding: 10px 14px; max-height: 170px; overflow: auto; font: 12px/1.6 var(--mono); color: #CFC6BD; }
#cy-log p { margin: 0; } #cy-log .l3 { color: #FF4A3D; } #cy-log .l2 { color: #FF9F43; } #cy-log .l1 { color: #F2C14E; } #cy-log .ok { color: #7FD88A; }
.cy-law { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 12px; margin: 20px 0 0; }
.cy-law div { border-left: 2px solid #FF2A2A; padding: 6px 0 6px 14px; font: 15px/1.5 var(--serif); color: #DED6CD; }
.cy-law b { display: block; font: 600 12px var(--mono); letter-spacing: 0.1em; color: #FFFFFF; text-transform: uppercase; margin-bottom: 4px; }
#cy-world { width: 100%; height: min(62vh, 620px); min-height: 420px; display: block; background: #050505; border: 1px solid #222; }
.cy-two { display: grid; grid-template-columns: minmax(0, 1.4fr) minmax(0, 1fr); gap: 18px; align-items: start; }
@media (max-width: 1000px) { .cy-two { grid-template-columns: 1fr; } }
.cy-out { font: 13px/1.7 var(--mono); color: #CFC6BD; border: 1px solid #222; background: #070707; padding: 14px 16px; white-space: pre-wrap; }
.cy-out b { color: #FFFFFF; } .cy-out em { color: #FF6B5E; font-style: normal; }
.cy-big { font: 700 clamp(28px, 3.2vw, 46px)/1.05 var(--mono); color: #FFFFFF; display: block; margin: 6px 0 2px; }
.cy-tiles { display: grid; grid-template-columns: repeat(auto-fill, minmax(210px, 1fr)); gap: 12px; margin: 16px 0; }
.cy-tiles div { border: 1px solid #222; background: #070707; padding: 12px 14px; font: 12px var(--mono); color: #9A9089; }
.cy-tiles div b { display: block; font: 700 24px var(--mono); color: #FFFFFF; margin: 4px 0; }
#cy-scale-bar { height: 4px; background: #1A1A1A; margin: 10px 0; } #cy-scale-bar i { display: block; height: 100%; width: 0; background: #FF2A2A; transition: width 0.2s; }
.cy-prose { max-width: 820px; font: 18px/1.65 var(--serif); color: #DED6CD; }
.cy-prose p { margin: 0 0 1em; } .cy-prose a { color: #FF6B5E; }
.cy-prose blockquote { margin: 1.2em 0; padding: 4px 0 4px 18px; border-left: 2px solid #FF2A2A; color: #FFFFFF; font-style: italic; }
.cy-prose blockquote cite { display: block; margin-top: 6px; font: normal 12px var(--mono); color: #9A9089; }
.dk-main .cy-prose h2, .cy-prose h2 { font: 700 clamp(26px, 2.8vw, 40px)/1.1 var(--display, inherit) !important; color: #FFFFFF; margin: 2em 0 0.6em; letter-spacing: 0; }
.cy-prose h3 { font: 600 13px var(--mono); letter-spacing: 0.14em; text-transform: uppercase; color: #FF6B5E; margin: 1.8em 0 0.6em; }
.cy-prose ol, .cy-prose ul { padding-left: 1.2em; } .cy-prose li { margin: 0 0 0.55em; }
.cy-ax { counter-reset: ax; list-style: none; padding: 0 !important; }
.cy-ax li { counter-increment: ax; position: relative; padding: 12px 0 12px 64px; border-top: 1px solid #222; }
.cy-ax li::before { content: counter(ax, upper-roman); position: absolute; left: 0; top: 12px; font: 700 20px var(--mono); color: #FF2A2A; }
.cy-ax li b { color: #FFFFFF; } .cy-ax li code { font: 12px var(--mono); color: #9CE37D; }
.cy-map { width: 100%; border-collapse: collapse; font: 13px/1.45 var(--serif); margin: 1em 0; }
.cy-map th, .cy-map td { text-align: left; vertical-align: top; padding: 8px 10px; border-top: 1px solid #262626; }
.cy-map th { font: 600 11px var(--mono); letter-spacing: 0.1em; color: #FF6B5E; text-transform: uppercase; }
.cy-src { font: 13px/1.6 var(--serif); color: #A89C95; } .cy-src li, .cy-prose .cy-src li { margin-bottom: 0.4em; color: #CFC6BD; } .cy-src li b { color: #FFFFFF; }
.cy-prose li { color: #DED6CD; }
.cy-noscript { border: 1px solid #5A2A2A; padding: 14px; color: #FFB3AC; }
@media (min-width: 1000px) { html .nt-has .cy-law { max-width: 51vw; grid-template-columns: repeat(3, minmax(0, 1fr)); } }
"""


def ops_html():
    return """
<section class="cy-sec" id="ops">
  <span class="cy-n">I · THE OPERATIONS ROOM</span>
  <h2>A planned economy, running</h2>
  <p class="cy-sub">The 71 industries of the United States as they really were in 2019, with what each buys from every other and how many hours of work it takes. 3,000 simulated people, each standing for about 110,000 real ones, work, are credited in labour vouchers and spend them. The plan is redrawn every four weeks from what they took. Each hexagon is a production unit; it turns amber, orange and red as an alarm climbs from the unit to the planners to you. Press <b>Run</b>, then break something.</p>
  <div id="cy-ops">
    <div class="cy-bar">
      <span class="cy-clock" id="cy-clock">Loading…</span>
      <button type="button" id="cy-run">Run</button><button type="button" id="cy-step">One week</button>
      <button type="button" data-speed="1">1×</button><button type="button" data-speed="4" class="on">4×</button><button type="button" data-speed="16">16×</button>
      <button type="button" id="cy-reset">Reset</button>
      <span class="cy-sp"></span>
      <button type="button" class="cy-shock" data-shock="drought">Drought</button>
      <button type="button" class="cy-shock" data-shock="fire">Chip plant fire</button>
      <button type="button" class="cy-shock" data-shock="pandemic">Epidemic</button>
      <button type="button" class="cy-shock" data-shock="taste">Change of taste</button>
      <button type="button" class="cy-shock" data-shock="lies">Units lie</button>
    </div>
    <canvas id="cy-room" aria-label="The operations room: the viable system model of the economy, with every industry as a hexagon coloured by its alarm state"></canvas>
    <aside class="cy-side">
      <div class="cy-tabs" role="tablist"><button type="button" class="on" data-tab="pol">Policy</button><button type="button" data-tab="unit">Unit</button><button type="button" data-tab="hh">A person</button><button type="button" data-tab="eye">Systems</button></div>
      <div class="cy-pane" data-pane="pol" id="cy-pol"></div>
      <div class="cy-pane" data-pane="unit" id="cy-unit" hidden><p>Click a hexagon.</p></div>
      <div class="cy-pane" data-pane="hh" id="cy-hh" hidden></div>
      <div class="cy-pane" data-pane="eye" id="cy-eye" hidden></div>
    </aside>
    <div class="cy-charts">
      <div class="cy-ch"><b>Algedonic meter</b><span id="cy-c1t"></span><canvas id="cy-c1"></canvas></div>
      <div class="cy-ch"><b>Social labour, hours a week</b><span id="cy-c2t"></span><canvas id="cy-c2"></canvas></div>
      <div class="cy-ch"><b>Voucher price ÷ labour value</b><span id="cy-c3t"></span><canvas id="cy-c3"></canvas></div>
      <div class="cy-ch"><b id="cy-c4h">Selected good</b><span id="cy-c4t"></span><canvas id="cy-c4"></canvas></div>
    </div>
    <div id="cy-log" aria-live="polite"><p class="ok">The operations room is quiet.</p></div>
  </div>
  <noscript><p class="cy-noscript">The operations room runs in your browser and needs JavaScript.</p></noscript>
</section>"""


def page_engine(B):
    dm = B.dm
    body = f"""<div class="dk-main" style="max-width: none; padding: 0">
<div class="cy-wrap">
  <section class="cy-hero ab-wrap" style="padding-top: clamp(28px, 5vw, 64px)">
    <p class="dk-kick">{dm()}Analysis · The cybernetic plan{dm()}</p>
    <h1 class="dk-h1">The cybernetic plan</h1>
    <p class="dk-lede">One engine for a planned economy, built law by law from the science of control. Labour is counted in hours and paid in vouchers that cannot circulate. The plan answers to what people actually take, through feedback rather than profit. The same structure nests from a workshop to the world, and the arithmetic stays light enough for billions of people and hundreds of millions of products.</p>
    <p class="cy-sub" style="margin-top: 14px"><a href="/plan/">Run it for a year yourself</a>, or read on for how it works. The theory comes first, and it has <a href="/plan/theory/">its own page: cybernetics as one field of study</a>. Every part of the engine below is one of its laws, put to work.</p>
    <div class="cy-law">
      <div><b>Feedback</b>Prices in vouchers that clear the shelves tell the plan what to make more of, and less of.</div>
      <div><b>Requisite variety</b>No centre can see everything. Units handle their own trouble; only what they cannot absorb climbs.</div>
      <div><b>A model inside</b>The planners forecast every series with a Kalman filter, as Cybersyn's Cyberstride did.</div>
      <div><b>Recursion</b>Every unit is a whole viable system, so the world can be planned as nested parts that only exchange what crosses between them.</div>
      <div><b>Valuation</b>Hours are the budget. Shadow prices on bottlenecks are Kantorovich's objectively determined valuations.</div>
      <div><b>Complexity</b>Everything is solved by iteration over real input links: cost grows with the links, not with the square of the products.</div>
    </div>
  </section>
  {ops_html()}
  <section class="cy-sec" id="world">
    <span class="cy-n">II · RECURSION</span>
    <h2>The world, planned by its parts</h2>
    <p class="cy-sub">The real input-output table of the whole world in 2014: 56 industries in each of 43 economies and the rest of the world, 2,464 in all, 181,152 links. Beer's viable system model says each economy can plan itself and talk to the others only about what crosses its borders. Here that is tested, not assumed: the same world plan is solved twice, once by one central computer and once by 44 regional ones that never see each other's insides.</p>
    <div class="cy-two">
      <canvas id="cy-world" aria-label="44 economies in a ring; lines are the flows of inputs between them; the rings fill as each regional planner converges"></canvas>
      <div>
        <div class="cy-ctl"><label>Change world demand for <select aria-label="Group of products" id="cy-wg" style="width: auto; margin: 0"></select></label></div>
        <div class="cy-ctl"><label>By <b id="cy-wpv">+20%</b></label><input type="range" aria-label="Change in demand, per cent" id="cy-wp" min="-50" max="100" value="20" step="5"></div>
        <button type="button" class="cy-btn" id="cy-wrun">Solve it both ways</button>
        <div class="cy-out" id="cy-wout" style="margin-top: 14px">Loading the world table…</div>
      </div>
    </div>
  </section>
  <section class="cy-sec" id="scale">
    <span class="cy-n">III · SCALE</span>
    <h2>Billions of people, hundreds of millions of products</h2>
    <p class="cy-sub">The question Mises and Hayek put a century ago, and Engelhardt put again in 2013 with a number attached: is a whole economy too big to compute? Here your own device builds an economy of up to a million products, each made from about ten others, finds every labour value, balances a full plan against labour and capacity, and runs a ledger of voucher accounts. Then it scales what it measured up to the world.</p>
    <div class="cy-two">
      <div>
        <div class="cy-ctl"><label>Products <b id="cy-snv">100,000</b></label><input type="range" aria-label="Products" id="cy-sn" min="0" max="2" value="1" step="1"></div>
        <div class="cy-ctl"><label>Inputs per product <b id="cy-smv">10</b></label><input type="range" aria-label="Inputs per product" id="cy-sm" min="4" max="40" value="10" step="2"></div>
        <button type="button" class="cy-btn" id="cy-srun">Run the test on this device</button>
        <div id="cy-scale-bar"><i></i></div>
        <div class="cy-out" id="cy-sout">Nothing measured yet. The test runs in a background thread; the page stays usable.</div>
      </div>
      <div>
        <div class="cy-ctl"><label>World products to plan <b id="cy-wnv">100 million</b></label><input type="range" aria-label="World products to plan" id="cy-wn" min="6" max="10" value="8" step="0.5"><small>Nove counted about 12 million distinct products in the Soviet economy. A world catalogue of every size and colour of everything may run to billions.</small></div>
        <div class="cy-ctl"><label>People <b id="cy-wpopv">8.2 billion</b></label><input type="range" aria-label="People" id="cy-wpop" min="1" max="10" value="8.2" step="0.1"></div>
        <div class="cy-ctl"><label>Voucher purchases per person per day <b id="cy-wtxv">10</b></label><input type="range" aria-label="Voucher purchases per person per day" id="cy-wtx" min="1" max="50" value="10" step="1"></div>
        <div class="cy-tiles" id="cy-wtiles"><div>Run the test first<b>—</b>to measure this device</div></div>
      </div>
    </div>
  </section>
  <section class="cy-sec" id="limits">
    <span class="cy-n">IV · WHAT IT LEAVES OUT</span>
    <h2>Honest about the model</h2>
    <div class="cy-prose">
      <p><b>The data.</b> The operations room runs on the US Bureau of Economic Analysis table for 2019 (71 industries) and its count of hours worked. Imports are taken out using each product's domestic share of supply, so the plan covers what the country made itself. Units are 2019 dollars' worth of each industry's output, because that is how the table counts; a real plan would count tonnes, kilowatt-hours and beds, and millions of products, not 71 industries.</p>
      <p><b>The year you run.</b> <a href="/plan/">The year</a> uses this same engine and the same table. Each answer you give changes a number in it, and the whole year is worked out again from week one. Everything is compared with the same year left alone. “The money work” is nine tenths of banking, securities, insurance, funds, law firms, head offices and car dealers, along with whatever those needed from everybody else. The dry summer halves what farms can grow for twelve weeks. In the epidemic one hour in ten is lost and health care needs two fifths more. The new machines halve the labour in trucking, warehousing, wholesale and two kinds of shop. Dana, Yusuf, Tomás and Ada are made up, and what’s said about them follows the numbers.</p>
      <p><b>Who gets what.</b> Which final output goes to people's vouchers and which to common funds follows a rough rule: health, care and education are provided in common, as Marx's own list of deductions has it; government work is common needs and administration; capital goods are mostly investment; everything else is bought with vouchers.</p>
      <p><b>People.</b> Each simulated person has their own hours and their own tastes, which drift. Nobody saves to get rich: vouchers do not circulate, cannot be lent and earn nothing. Children, retired people and anyone unable to work draw an allowance from the common fund.</p>
      <p><b>What a real system needs that this does not have.</b> Physical units; choices between methods of production, not one fixed recipe per industry; new products and new techniques; foreign trade; the work of collecting honest data from millions of workplaces; and, above all, the democratic bodies that decide the policy settings you are moving with a slider. The model shows that the arithmetic and the control loops work. It does not show that the politics will.</p>
      <p>The world section uses the World Input-Output Database (2016 release, year 2014), with very small coefficients dropped. The scale test uses an invented economy with the shape of a real one: most products made from a handful of others, and a few, like electricity, going into almost everything.</p>
    </div>
  </section>
</div>
</div>"""
    scripts = (f'<script src="/assets/cyber/core.js?v={B._v("assets/cyber/core.js")}" defer></script>\n'
               f'<script src="/assets/cyber/ops.js?v={B._v("assets/cyber/ops.js")}" defer></script>\n'
               f'<script src="/assets/cyber/world.js?v={B._v("assets/cyber/world.js")}" defer></script>\n'
               f'<script>window.CY_SCALE="/assets/cyber/scale.js?v={B._v("assets/cyber/scale.js")}";window.CY_CORE="/assets/cyber/core.js?v={B._v("assets/cyber/core.js")}";</script>\n'
               f'<script src="/assets/cyber/scaleui.js?v={B._v("assets/cyber/scaleui.js")}" defer></script>')
    out = B.page('The cybernetic plan · TIA', 'A planned economy built from cybernetics: labour vouchers, feedback from what people take, the viable system model, and arithmetic that scales to billions.',
                 '/plan/engine/', body, css=B.ABOUT_CSS + CSS, script=False, active='Analysis', scripts=scripts)
    d = ROOT / 'plan' / 'engine'; d.mkdir(parents=True, exist_ok=True); (d / 'index.html').write_text(out, encoding='utf-8')
    import plan_page; plan_page.build()


def build(B):
    prep_data()
    page_engine(B)
    import cyber_theory
    cyber_theory.build(B, CSS)
