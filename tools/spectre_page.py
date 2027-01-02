"""Pages for Spectre (/spectre/) and the map of capital (/spectre/capital/). Data: tools/spectre.py, tools/build_capital.py."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SP_CSS = """
.sp-wrap { max-width: 1320px; margin: 0 auto; padding: 0 20px 40px }
.sp-top { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin: 0 0 10px }
.sp-search { position: relative; flex: 1 1 320px }
#sp-q { width: 100%; box-sizing: border-box; background: #050505; color: #EDE6DC; border: 1px solid #333; padding: 12px 14px 12px 38px; font: 500 16px/1.2 'JetBrains Mono', ui-monospace, monospace; border-radius: 2px }
#sp-q:focus { outline: none; border-color: #FF2A2A; box-shadow: 0 0 0 1px #FF2A2A, 0 0 24px rgba(255,42,42,.25) }
.sp-search::before { content: '⌕'; position: absolute; left: 13px; top: 50%; transform: translateY(-50%); color: #FF2A2A; font-size: 18px }
#sp-res { position: absolute; z-index: 30; left: 0; right: 0; top: calc(100% + 4px); background: #0A0A0A; border: 1px solid #333; max-height: 360px; overflow: auto; margin: 0; padding: 4px 0; list-style: none; box-shadow: 0 18px 40px rgba(0,0,0,.6) }
#sp-res li { padding: 0 !important; margin: 0 }
#sp-res li::before, .sp-dos li::before, #sp-board li::before { display: none !important }
#sp-res button { all: unset; box-sizing: border-box; width: 100%; display: flex; gap: 10px; align-items: center; padding: 9px 12px; color: #EDE6DC; cursor: pointer; font: 500 15px Inter, sans-serif }
#sp-res button:hover, #sp-res button:focus-visible { background: #1A0A0A }
#sp-res small { margin-left: auto; font: 11px 'JetBrains Mono', monospace; color: #8A7B75; letter-spacing: .04em; white-space: nowrap }
#sp-res i, .sp-dos li i, #sp-board i { flex: none; width: 8px; height: 8px; border-radius: 50%; display: inline-block }
.sp-count { font: 12px 'JetBrains Mono', monospace; color: #8A7B75; letter-spacing: .06em; text-transform: uppercase }
#sp-bt { background: #FF6B3D; color: #000; border: 0; font: 700 13px 'JetBrains Mono', monospace; padding: 12px 14px; cursor: pointer; letter-spacing: .06em; text-transform: uppercase }
#sp-bt b { background: #000; color: #FF6B3D; padding: 1px 6px; margin-left: 6px }
.sp-types { display: flex; flex-wrap: wrap; gap: 6px; margin: 0 0 12px }
.sp-types button { background: transparent; border: 1px solid #2A2A2A; color: #B8ADA6; font: 12px 'JetBrains Mono', monospace; padding: 5px 9px; cursor: pointer; display: inline-flex; gap: 6px; align-items: center }
.sp-types button[aria-pressed="true"] { border-color: #EDE6DC; color: #EDE6DC; background: #151515 }
.sp-types i { width: 8px; height: 8px; border-radius: 50%; display: inline-block }
.sp { display: grid; grid-template-columns: 1fr 380px; gap: 12px; align-items: stretch }
.sp-stage { position: relative; height: 70vh; min-height: 460px; background: radial-gradient(ellipse at 50% 45%, #140707 0%, #050505 60%, #000 100%); border: 1px solid #222; overflow: hidden; touch-action: none }
.sp-stage::before { content: ''; position: absolute; inset: 0; pointer-events: none; background-image: linear-gradient(rgba(255,255,255,.035) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.035) 1px, transparent 1px); background-size: 48px 48px }
.sp-stage::after { content: ''; position: absolute; inset: 0; pointer-events: none; background: repeating-linear-gradient(0deg, rgba(0,0,0,.18) 0 1px, transparent 1px 3px); mix-blend-mode: multiply }
#sp-cv { position: absolute; inset: 0; width: 100%; height: 100%; display: block; cursor: grab }
.sp-hud { position: absolute; z-index: 2; left: 12px; right: 12px; top: 10px; display: flex; justify-content: space-between; align-items: center; font: 11px 'JetBrains Mono', monospace; color: #8A7B75; letter-spacing: .1em; text-transform: uppercase; pointer-events: none }
.sp-hud b { color: #FF2A2A; font-weight: 500 }
.sp-hud b::before { content: '●'; margin-right: 6px; animation: sp-blink 1.6s steps(2) infinite }
@keyframes sp-blink { 50% { opacity: .2 } }
.sp-hud button { pointer-events: auto; background: rgba(0,0,0,.6); color: #EDE6DC; border: 1px solid #333; font: inherit; padding: 5px 9px; cursor: pointer; letter-spacing: .1em; text-transform: uppercase }
.sp-help { position: absolute; z-index: 2; left: 12px; bottom: 10px; font: 11px 'JetBrains Mono', monospace; color: #5E5450; pointer-events: none }
.sp-dos { background: #070707; border: 1px solid #222; border-top: 2px solid #FF2A2A; padding: 16px 18px; height: 70vh; min-height: 460px; overflow: auto; box-sizing: border-box }
.sp-dos h2 { font: 800 26px/1.1 Inter, sans-serif; margin: 6px 0 8px; color: #F5EFE6 }
.sp-t { font: 11px 'JetBrains Mono', monospace; letter-spacing: .12em; text-transform: uppercase; display: inline-flex; gap: 6px; align-items: center }
.sp-meta { font: 12px 'JetBrains Mono', monospace; color: #8A7B75; margin: 0 0 10px }
.sp-d { color: #D6CEC6; line-height: 1.55; margin: 0 0 12px }
.sp-facts { list-style: none; margin: 0 0 14px !important; padding: 0; display: grid; gap: 0 }
.sp-facts li { display: flex; justify-content: space-between; gap: 12px; padding: 5px 0 !important; border-bottom: 1px solid #161616; font-size: 14px }
.sp-facts span { font: 11px 'JetBrains Mono', monospace; color: #8A7B75; text-transform: uppercase; letter-spacing: .06em; padding-top: 2px }
.sp-facts b { color: #EDE6DC; font-weight: 600; text-align: right; font-variant-numeric: tabular-nums }
.sp-acts { display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 12px }
.sp-acts .dk-btn { padding: 8px 12px; font-size: 13px }
.sp-dos details { border-top: 1px solid #1E1E1E; padding: 8px 0 }
.sp-dos summary { cursor: pointer; font: 12px 'JetBrains Mono', monospace; color: #B8ADA6; text-transform: uppercase; letter-spacing: .08em }
.sp-dos ul { list-style: none; margin: 6px 0 0; padding: 0 }
.sp-dos li { padding: 0 !important; font-size: 14px }
.sp-dos li button { all: unset; box-sizing: border-box; width: 100%; cursor: pointer; display: grid; grid-template-columns: 8px auto 1fr; column-gap: 8px; align-items: baseline; padding: 5px 4px; color: #EDE6DC; border-bottom: 1px solid #141414; line-height: 1.4 }
.sp-dos li button:hover, .sp-dos li button:focus-visible { background: #140808; color: #fff }
.sp-dos li button i { align-self: center }
.sp-dos li button small { font: 11px 'JetBrains Mono', monospace; color: #8A7B75 }
.sp-dos li button em { grid-column: 2 / -1; font-style: normal; color: #8A7B75; font-size: 13px }
.sp-dos li.none { color: #5E5450; padding: 5px 4px !important }
.sp-pass li a { color: #EDE6DC; text-decoration: none; display: block }
.sp-pass { margin-top: 12px }
.sp-pass h3 { font: 700 15px Inter, sans-serif; margin: 6px 0 }
.sp-pass li { border-left: 2px solid #B48CFF; padding: 6px 0 6px 10px !important; margin: 0 0 8px; color: #CFC6BE; line-height: 1.5 }
.sp-x { background: transparent; border: 1px dashed #B48CFF; color: #B48CFF; font: 12px 'JetBrains Mono', monospace; padding: 8px 10px; cursor: pointer; width: 100%; text-align: left }
.sp-x:hover { background: rgba(180,140,255,.08) }
.sp-n { color: #8A7B75; font-size: 13px; line-height: 1.5 }
.sp-under { display: grid; grid-template-columns: 1.4fr 1fr; gap: 12px; margin-top: 12px }
.sp-under > div { background: #070707; border: 1px solid #222; padding: 12px 14px; min-width: 0 }
.sp-under h3 { margin: 0 0 8px; font: 11px 'JetBrains Mono', monospace; color: #8A7B75; letter-spacing: .12em; text-transform: uppercase }
#sp-tl { overflow-x: auto }
#sp-map { width: 100%; height: 200px; display: block }
.sp-bw { background: #0B0603; border: 1px solid #3A1D10; border-left: 3px solid #FF6B3D; padding: 14px 16px; margin: 0 0 12px }
.sp-bw h3 { margin: 0 0 6px; font: 800 18px Inter, sans-serif }
#sp-board ul { list-style: none; padding: 0; margin: 8px 0; display: flex; flex-wrap: wrap; gap: 8px }
#sp-board li { background: #140A05; border: 1px solid #3A1D10; padding: 4px 6px !important; display: flex; gap: 6px; align-items: center; font-size: 14px }
#sp-board li button { all: unset; cursor: pointer; display: inline-flex; gap: 6px; align-items: center; color: #EDE6DC }
#sp-board li button[data-unpin] { color: #8A7B75; padding: 0 4px }
#sp-board li button:hover { color: #FF6B3D }
.sp-why { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 12px; margin: 18px 0 }
.sp-why div { border: 1px solid #1E1E1E; padding: 14px; background: #060606 }
.sp-why b { display: block; font: 11px 'JetBrains Mono', monospace; letter-spacing: .12em; text-transform: uppercase; margin-bottom: 6px }
.sp-why p { margin: 0; color: #CFC6BE; line-height: 1.5; font-size: 15px }
@media (max-width: 900px) { .sp { grid-template-columns: 1fr } .sp-stage { height: 56vh; min-height: 340px } .sp-dos { height: auto; max-height: none } .sp-under { grid-template-columns: 1fr } }
"""


def app(start, layers=''):
    return f"""<div id="sp-app" data-start="{start}" data-layers="{layers}">
  <div class="sp-top">
    <div class="sp-search"><input id="sp-q" type="search" placeholder="Name anyone, any party, any war, any company…" autocomplete="off" aria-label="Search Spectre" aria-controls="sp-res"><ul id="sp-res" hidden></ul></div>
    <button type="button" id="sp-bt" aria-expanded="false" aria-controls="sp-boardwrap">Board <b id="sp-bn">0</b></button>
    <span class="sp-count" id="sp-count">Loading the graph…</span>
  </div>
  <div class="sp-types" id="sp-types" aria-label="Show only these kinds"></div>
  <div class="sp-bw" id="sp-boardwrap" hidden><h3>Your board</h3><p class="sp-n">Pin anything you open. Tick two and ask for the chain that connects them. It stays in this browser.</p><div id="sp-board"></div></div>
  <div class="sp">
    <div class="sp-stage">
      <canvas id="sp-cv" aria-label="Link graph. Click a node to open its file."></canvas>
      <div class="sp-hud"><b>Spectre · link analysis</b><button type="button" id="sp-reset">Re-centre</button></div>
      <p class="sp-help">Click to open · drag to move · scroll to zoom</p>
    </div>
    <aside class="sp-dos" id="sp-dos" aria-live="polite"><p class="sp-n">Opening the first file…</p></aside>
  </div>
  <div class="sp-under">
    <div><h3>Timeline · what's in view</h3><div id="sp-tl"></div></div>
    <div><h3>Map · what's in view</h3><canvas id="sp-map" aria-hidden="true"></canvas></div>
  </div>
</div>"""


def _script(_v):
    return f'<script src="/assets/spectre.js?v={_v("assets/spectre.js")}" defer></script>\n'


def build_spectre_pages(page, dm, ABOUT_CSS, _v, layers):
    C = '#FF2A2A'
    body = f"""<div class="dk-main">
  <section class="dk-hero" style="padding-bottom: 18px">
    <p class="dk-kick" style="color: {C}">{dm(C)}Analysis{dm(C)}</p>
    <h1 class="dk-h1">Spectre</h1>
    <p class="dk-lede">Every person, party, war and text on this site is in here, tied to the others. Pick one and follow the threads: who they argued with, who was in the room, and what the archive actually says.</p>
  </section>
  <div class="sp-wrap">
    {app('marx', layers)}
    <div class="sp-why">
      <div><b style="color: #F2C14E">The lines</b><p>Gold is influence, red is a polemic, teal is a partnership. Blue lines tie people to places and states. Thin grey lines are texts and who wrote them.</p></div>
      <div><b style="color: #B48CFF">The archive talks back</b><p>Open any file and ask what the archive says about it. Spectre searches every paragraph by meaning and brings back the closest passages, with a link straight to the page.</p></div>
      <div><b style="color: #FF6B3D">Connect the dots</b><p>Pin two files to your board and Spectre finds the shortest chain between them. It skips the big hubs, so you get a real path and not just "both used the word capital".</p></div>
      <div><b style="color: #4DA3FF">Capital is in here too</b><p>500 of the biggest US companies, their sectors and headquarters, are wired into the same graph. See <a href="/spectre/capital/">the map of capital</a>.</p></div>
      <div><b style="color: #FF2A2A">And the picket lines</b><p>The big US strikes of 2020 to 2023 and the unions that led them, tied to the companies they struck. More in <a href="/spectre/strikes/">the class struggle monitor</a>.</p></div>
      <div><b style="color: #FF4FA3">And the pressure points</b><p>Forty-four economies and their 120 biggest <a href="/spectre/chokepoints/">chokepoints</a>, linked to the countries that would feel a stoppage first.</p></div>
    </div>
    <p class="sp-n">Spectre only holds institutions, capital, historical figures and public figures in their public roles. It does not profile or track private people, and it never will. Your board lives in your browser and goes nowhere else.</p>
  </div>
</div>"""
    out = page('Spectre · link analysis of the archive · TIA', 'One graph of the people, parties, wars, states, texts and companies on this site. Open any of them, or find the chain that links two.',
               '/spectre/', body, css=ABOUT_CSS + SP_CSS, script=False, active='Analysis', scripts=_script(_v))
    d = ROOT / 'spectre'; d.mkdir(exist_ok=True)
    (d / 'index.html').write_text(out, encoding='utf-8')


CAP_CSS = """
.cp-k { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 10px; margin: 0 0 20px }
.cp-k div { background: #060606; border: 1px solid #1E1E1E; border-top: 2px solid var(--c, #F2C14E); padding: 14px 16px }
.cp-k b { display: block; font: 900 clamp(28px, 4vw, 44px)/1 Inter, sans-serif; color: #F5EFE6; font-variant-numeric: tabular-nums }
.cp-k span { display: block; font: 11px 'JetBrains Mono', monospace; color: #8A7B75; letter-spacing: .1em; text-transform: uppercase; margin-top: 8px }
.cp-two { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin: 0 0 20px }
.cp-two > div { background: #060606; border: 1px solid #1E1E1E; padding: 14px 16px; min-width: 0 }
.cp-two h3 { margin: 0 0 4px; font: 800 18px Inter, sans-serif }
.cp-two p { margin: 0 0 10px; color: #8A7B75; font-size: 14px; line-height: 1.5 }
.cp-two svg { width: 100%; height: auto; display: block }
.cp-two svg text { font-family: 'JetBrains Mono', monospace }
.cp-il { list-style: none; padding: 0; margin: 0; font-size: 14px }
.cp-il li { padding: 5px 0; border-bottom: 1px solid #161616 }
.cp-hex { max-width: 900px; margin-top: 18px }
.cp-hex svg { width: 100%; height: auto; display: block }
.cp-hex svg text { font-family: 'JetBrains Mono', monospace; pointer-events: none }
.cp-hex rect:hover { stroke: #F2ECE4; stroke-width: 1.5 }
@media (max-width: 860px) { .cp-two { grid-template-columns: 1fr } }
"""


def _bn(v): return '$%.1f trillion' % (v / 1e12) if abs(v) >= 1e12 else '$%.0f billion' % (v / 1e9)


def _esc(s): return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

# a tile map of the US: one square per state (the grid positions below)
US_HEX = {'AK': (0, 0), 'ME': (0, 11), 'VT': (1, 9), 'NH': (1, 10),
          'WA': (2, 1), 'ID': (2, 2), 'MT': (2, 3), 'ND': (2, 4), 'MN': (2, 5), 'WI': (2, 6), 'MI': (2, 7), 'NY': (2, 9), 'MA': (2, 10), 'RI': (2, 11),
          'OR': (3, 1), 'NV': (3, 2), 'WY': (3, 3), 'SD': (3, 4), 'IA': (3, 5), 'IL': (3, 6), 'IN': (3, 7), 'OH': (3, 8), 'PA': (3, 9), 'NJ': (3, 10), 'CT': (3, 11),
          'CA': (4, 1), 'UT': (4, 2), 'CO': (4, 3), 'NE': (4, 4), 'MO': (4, 5), 'KY': (4, 6), 'WV': (4, 7), 'VA': (4, 8), 'MD': (4, 9), 'DE': (4, 10),
          'AZ': (5, 2), 'NM': (5, 3), 'KS': (5, 4), 'AR': (5, 5), 'TN': (5, 6), 'NC': (5, 7), 'SC': (5, 8), 'DC': (5, 9),
          'TX': (6, 3), 'OK': (6, 4), 'LA': (6, 5), 'MS': (6, 6), 'AL': (6, 7), 'GA': (6, 8), 'HI': (7, 0), 'FL': (7, 8)}
US_NAMES = {'Alabama': 'AL', 'Alaska': 'AK', 'Arizona': 'AZ', 'Arkansas': 'AR', 'California': 'CA', 'Colorado': 'CO', 'Connecticut': 'CT', 'Delaware': 'DE', 'District of Columbia': 'DC',
            'Florida': 'FL', 'Georgia': 'GA', 'Hawaii': 'HI', 'Idaho': 'ID', 'Illinois': 'IL', 'Indiana': 'IN', 'Iowa': 'IA', 'Kansas': 'KS', 'Kentucky': 'KY', 'Louisiana': 'LA',
            'Maine': 'ME', 'Maryland': 'MD', 'Massachusetts': 'MA', 'Michigan': 'MI', 'Minnesota': 'MN', 'Mississippi': 'MS', 'Missouri': 'MO', 'Montana': 'MT', 'Nebraska': 'NE',
            'Nevada': 'NV', 'New Hampshire': 'NH', 'New Jersey': 'NJ', 'New Mexico': 'NM', 'New York': 'NY', 'North Carolina': 'NC', 'North Dakota': 'ND', 'Ohio': 'OH', 'Oklahoma': 'OK',
            'Oregon': 'OR', 'Pennsylvania': 'PA', 'Rhode Island': 'RI', 'South Carolina': 'SC', 'South Dakota': 'SD', 'Tennessee': 'TN', 'Texas': 'TX', 'Utah': 'UT', 'Vermont': 'VT',
            'Virginia': 'VA', 'Washington': 'WA', 'West Virginia': 'WV', 'Wisconsin': 'WI', 'Wyoming': 'WY', 'Washington, D.C.': 'DC', 'D.C.': 'DC'}


def _money(v):
    import re
    m = re.match(r'(-?)\$([\d.,]+)\s*(trillion|billion|million|thousand)?', (v or '').replace('−', '-'))
    if not m:
        return None
    x = float(m.group(2).replace(',', '')) * {'trillion': 1e12, 'billion': 1e9, 'million': 1e6, 'thousand': 1e3}.get(m.group(3), 1)
    return -x if m.group(1) else x


def capital_hexmap():
    """Net profit of the S&P 500 by the state of each company's head office, as a square tile map (SVG)."""
    import json, math, re
    from pathlib import Path
    d = json.loads((Path(__file__).resolve().parents[1] / 'assets' / 'spectre' / 'capital.json').read_text(encoding='utf-8'))
    agg, abroad = {}, 0
    for n in d['nodes']:
        if n.get('t') != 'company':
            continue
        m = re.search(r'headquartered in (.+?)\.?$', n.get('d', ''))
        place = m.group(1) if m else ''
        st = next((c for nm, c in sorted(US_NAMES.items(), key=lambda x: -len(x[0])) if place.endswith(nm)), None)
        prof = _money(dict(n.get('facts', [])).get('Net profit'))
        if not st:
            abroad += place.lower() not in ('', 'none')
            continue
        a = agg.setdefault(st, [0, 0.0, None, 0.0])
        a[0] += 1
        if prof is not None:
            a[1] += prof
            if prof > a[3]:
                a[2], a[3] = n['n'], prof
    if not agg:
        return ''
    S_ = 48; G_ = 4; mx = max(max(v[1], 1) for v in agg.values())   # a square tile map: one square per state
    cells = []
    for st, (r, c) in US_HEX.items():
        cx = 20 + c * (S_ + G_) + S_ / 2; cy = 20 + r * (S_ + G_) + S_ / 2
        v = agg.get(st)
        if v and v[1] > 0:
            f = math.log(1 + v[1] / 1e9) / math.log(1 + mx / 1e9)
            fill = f'rgba(242,193,78,{0.18 + 0.82 * f:.2f})'; tc = '#000000' if f > 0.55 else '#FFFFFF'
            tip = f'{st}: {v[0]} compan{"y" if v[0] == 1 else "ies"}, {_bn(v[1])} net profit' + (f'; biggest: {v[2]}' if v[2] else '')
        else:
            fill = '#161210'; tc = '#5E5450'; tip = f'{st}: no S&amp;P 500 head office' if not v else f'{st}: {v[0]} compan{"y" if v[0] == 1 else "ies"}, losses overall'
        cells.append(f'<g><title>{_esc(tip)}</title><rect x="{cx - S_ / 2:.1f}" y="{cy - S_ / 2:.1f}" width="{S_}" height="{S_}" fill="{fill}"/>'
                     f'<text x="{cx:.1f}" y="{cy + 4:.1f}" fill="{tc}" font-size="12" text-anchor="middle">{st}</text></g>')
    Wd = 20 + 12 * (S_ + G_) + 20; Hd = 20 + 8 * (S_ + G_) + 20
    top = sorted(agg.items(), key=lambda kv: -kv[1][1])[:5]
    tot = sum(v[1] for v in agg.values() if v[1] > 0)
    lead = ', '.join(f'{st} {_bn(v[1])}' for st, v in top)
    svg = (f'<svg viewBox="0 0 {Wd:.0f} {Hd:.0f}" role="img" aria-label="Tile map of the United States: net profit of S&amp;P 500 companies by head-office state">'
           + ''.join(cells) + '</svg>')
    return (f'<section class="dk-sec ab-wrap"><h2>Where the profit is booked</h2>'
            f'<p class="sp-n">Each square is a state. The brighter it is, the more profit the S&amp;P 500 companies based there reported in their last year (on a log scale). '
            f'The top five are {_esc(lead)}. This counts profit where the head office is, not where the work happens. A Texas oil major\'s wells and a California '
            f'phone maker\'s factories are mostly somewhere else, and that is rather the point. {abroad} of the companies are run from outside the US. Hover over a state for its figures.</p>'
            f'<div class="cp-hex">{svg}</div></section>')


def build_capital_page(page, dm, ABOUT_CSS, _v, stats):
    C = '#F2C14E'
    top10 = next((p for k, p in stats['curve'] if k == 10), 0)
    # concentration curve: share of all profit taken by the top k companies (square-root x so the top end is readable)
    n = stats['profitable']; W, H, L, B = 520, 260, 44, 28
    import math
    X = lambda k: L + (W - L - 10) * math.sqrt(k / n)
    Y = lambda p: H - B - (H - B - 10) * p / 100
    pts = [(0, 0)] + [(k, p) for k, p in stats['curve']]
    path = ' '.join(('M' if i == 0 else 'L') + '%.1f,%.1f' % (X(k), Y(p)) for i, (k, p) in enumerate(pts))
    area = path + ' L%.1f,%.1f L%.1f,%.1f Z' % (X(n), Y(0), X(0), Y(0))
    eq = 'M%.1f,%.1f ' % (X(0), Y(0)) + ' '.join('L%.1f,%.1f' % (X(k), Y(k / n * 100)) for k in range(1, n + 1, max(1, n // 60))) + ' L%.1f,%.1f' % (X(n), Y(100))
    ticks = ''.join(f'<g><circle cx="{X(k):.1f}" cy="{Y(p):.1f}" r="3.5" fill="{C}"/><text x="{X(k) + 6:.1f}" y="{Y(p) + 14:.1f}" fill="#EDE6DC" font-size="11">top {k}: {p:.0f}%</text></g>' for k, p in stats['curve'] if k in (1, 10, 50))
    grid = ''.join(f'<line x1="{L}" x2="{W - 10}" y1="{Y(p):.1f}" y2="{Y(p):.1f}" stroke="#1E1E1E"/><text x="{L - 6}" y="{Y(p) + 4:.1f}" fill="#5E5450" font-size="10" text-anchor="end">{p}%</text>' for p in (0, 25, 50, 75, 100))
    curve = f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Share of all profit by the most profitable companies">{grid}<path d="{eq}" fill="none" stroke="#5E5450" stroke-dasharray="3 4"/><path d="{area}" fill="{C}" opacity=".12"/><path d="{path}" fill="none" stroke="{C}" stroke-width="2.5"/>{ticks}<text x="{X(n):.1f}" y="{H - 8}" fill="#5E5450" font-size="10" text-anchor="end">{n} profitable companies →</text><text x="{X(n) - 4:.1f}" y="{Y(n * .55 / n * 100) + 20:.1f}" fill="#5E5450" font-size="10" text-anchor="end">if profit were spread evenly</text></svg>'
    # profit by sector
    secs = stats['sectors']; mx = max(s[4] for s in secs); bh = 22
    bars = ''.join(f'<g transform="translate(0,{i * bh})"><text x="160" y="15" fill="#CFC6BE" font-size="11" text-anchor="end">{_esc(s[0])}</text><rect x="168" y="4" width="{max(1, 290 * max(0, s[4]) / mx):.1f}" height="14" fill="{s[1]}"/><text x="{172 + 290 * max(0, s[4]) / mx:.1f}" y="15" fill="#8A7B75" font-size="10">{_bn(s[4])}</text></g>' for i, s in enumerate(secs))
    sector = f'<svg viewBox="0 0 560 {len(secs) * bh + 6}" role="img" aria-label="Net profit by sector">{bars}</svg>'
    # top 15
    top = stats['top'][:15]; tm = top[0][2]
    tb = ''.join(f'<g transform="translate(0,{i * bh})"><a href="#" data-open="{_esc(c[0])}"><text x="170" y="15" fill="#EDE6DC" font-size="11" text-anchor="end">{_esc(c[1][:26])}</text></a><rect x="178" y="4" width="{300 * c[2] / tm:.1f}" height="14" fill="#FF2A2A" opacity="{1 - i * .04:.2f}"/><text x="{182 + 300 * c[2] / tm:.1f}" y="15" fill="#8A7B75" font-size="10">{_bn(c[2])}</text></g>' for i, c in enumerate(top))
    topsvg = f'<svg viewBox="0 0 560 {len(top) * bh + 6}" role="img" aria-label="The fifteen most profitable companies">{tb}</svg>'
    if stats.get('interlocks'):
        inter = '<h3>Shared directors</h3><p>Pairs of companies that sit around the same table: the same person on both boards.</p><ul class="cp-il">' + ''.join(f'<li>{_esc(a)} ↔ {_esc(b)} <span class="sp-n">· {k} shared</span></li>' for a, b, k in stats['interlocks'][:14]) + '</ul>'
    else:
        inter = ('<h3>Boards and owners: next</h3><p>Who sits on whose board, and which funds own whom, comes from Wikidata. Our build machine cannot reach it, so this panel waits for an export. '
                 'Once it lands, every director and every big shareholder joins the graph and this panel shows the companies that share directors.</p>'
                 f'<p>Meanwhile: {stats["losses"]} of the 500 lost money in their last reported year, and together the 500 took in {_bn(stats["total_revenue"])} in sales.</p>')
    k = [(_bn(stats['total_profit']), 'net profit, one year, 500 companies', C), (f'{top10:.0f}%', 'of it taken by just ten of them', '#FF2A2A'),
         (_bn(stats['total_revenue']), 'in sales', '#4DA3FF'), (f"{stats['total_profit'] / stats['total_revenue'] * 100:.0f}¢", 'kept as profit from every dollar', '#34CFB0')]
    tiles = ''.join(f'<div style="--c: {c}"><b>{v}</b><span>{l}</span></div>' for v, l, c in k)
    body = f"""<div class="dk-main">
  <section class="dk-hero" style="padding-bottom: 18px">
    <p class="dk-kick" style="color: {C}">{dm(C)}Analysis{dm(C)}</p>
    <h1 class="dk-h1">The map of capital</h1>
    <p class="dk-lede">The five hundred biggest companies in the United States, what they made last year, what they kept, and where they sit. Profit doesn't spread out. It piles up, in a few sectors and a handful of names.</p>
  </section>
  <div class="sp-wrap">
    <div class="cp-k">{tiles}</div>
    <div class="cp-two">
      <div><h3>How concentrated is it?</h3><p>Line the profitable companies up from biggest earner to smallest and add up as you go. If profit were shared evenly you'd get the dotted line. You don't.</p>{curve}</div>
      <div><h3>Where the profit sits</h3><p>Net profit by sector, last reported year.</p>{sector}</div>
      <div><h3>The fifteen biggest earners</h3><p>Click a name to open its file below.</p>{topsvg}</div>
      <div>{inter}</div>
    </div>
    {capital_hexmap().replace('<section class="dk-sec ab-wrap"><h2>', '<div class="cp-map"><h3 class="dk-h2" style="margin-top: 34px">').replace('</div></section>', '</div></div>')}
    {app('co:789019', '/assets/spectre/capital.json')}
    <h2 class="dk-h2" style="margin-top: 28px">Where this comes from</h2>
    <p>The company list and financials are from the S&amp;P 500 datasets on GitHub (CC BY-SA 4.0), current as of November 2026; the financials themselves are each company's latest annual report to the SEC, and every file links to its filings. Sectors are the standard GICS ones. Headquarters are placed by city or, failing that, by state. Figures are one year of reported net profit, which companies have every reason to dress up or down, so read them as a floor for what's extracted, not a ceiling.</p>
    <p>On <a href="/spectre/capital/">what do they make off you?</a> we divide a company’s net profit by how many people work for it, and then by 1,654, the hours the average person in the US worked in 2019, full and part time together. Headcounts come from the companies’ own reports by way of public lists, from 2024 to 2026, so some are a year or two older than the profit. It doesn’t count people who work for the company through a contractor or a franchise, and it doesn’t count what went on interest, rent and tax, which your work paid for too.</p>
    <h2 class="dk-h2" style="margin-top: 28px" id="how-much-of-your-day-is-unpaid">How much of your day is unpaid?</h2>
    <p>If you’ve got the accounts, <a href="/spectre/capital/#own">put them in here</a>. Take what the place sells in a year, leave out what it spends on things it buys in, and what’s left is what the people who work there added. Divide that by the number of people and by 1,654 hours, and you’ve got what an hour of work adds. Your pay covers part of the hour, and the rest of it you work for nothing. Marx calls the unpaid part next to the paid part the rate of surplus value (chapter 9 of <a href="/archive/marx/capital-volume-one/">Capital, Volume I</a>).</p>
    <p>It’s an illustration. Prices aren’t the same as Marx’s values, managers are in there with everybody else, and part of what’s left goes on tax, interest and rent as well as profit. Use your own currency, as long as it’s the same one all through.</p>
    <h2 class="dk-h2" style="margin-top: 28px" id="what-does-it-cost-in-hours">What does it cost in hours?</h2>
    <p><a href="/spectre/capital/#price">Turn a price into hours</a> takes what an average hour of work adds in each country: GDP for every hour worked, the International Labour Organization’s estimate for 2025, in 2021 dollars that have been adjusted for what they’ll buy. Today’s price is brought back to 2021 with US consumer prices first, and then divided by that.</p>
    <p>What to look at is the gap. The same money stands for many times more hours in Nigeria or India than it does in Germany, and when goods get swapped at their prices across that gap, people who write about unequal exchange call it a transfer from poor countries to rich ones. These are averages for a whole country, so they can’t tell you the hours in one particular thing. For that you need input-output tables, which is how <a href="/plan/engine/">the plan</a> does it.</p>
    <p class="sp-n">Sources: ILOSTAT, statistics on labour productivity; US Bureau of Labor Statistics, Consumer Price Index.</p>
    <p class="sp-n">No private individuals. Directors and executives, when they arrive, appear only in their public corporate roles.</p>
  </div>
</div>"""
    out = page('The map of capital · Spectre · TIA', '500 of the biggest US companies, what they earned, and how much of the profit ends up with a handful of them.',
               '/spectre/capital/files/', body, css=ABOUT_CSS + SP_CSS + CAP_CSS, script=False, active='Analysis', scripts=_script(_v))
    d = ROOT / 'spectre' / 'capital' / 'files'; d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(out, encoding='utf-8')
    import money_page; money_page.build()


CK_CSS = """
#ck-app { display: grid; grid-template-columns: 1fr 400px; gap: 12px; align-items: stretch; scroll-margin-top: 80px }
.ck-left { position: relative; display: flex; flex-direction: column; min-width: 0 }
.ck-stage { flex: 1; position: relative; background: radial-gradient(ellipse at 50% 40%, #120814 0%, #050307 65%, #000 100%); border: 1px solid #221A26; min-height: 520px; overflow: hidden }
.ck-stage::after { content: ''; position: absolute; inset: 0; pointer-events: none; background: repeating-linear-gradient(0deg, rgba(0,0,0,.2) 0 1px, transparent 1px 3px) }
#ck-map { position: absolute; inset: 0; width: 100%; height: 100%; display: block }
.ck-hud { position: absolute; z-index: 2; top: 10px; left: 12px; right: 12px; display: flex; justify-content: space-between; font: 11px 'JetBrains Mono', monospace; letter-spacing: .1em; text-transform: uppercase; color: #8A7B75; pointer-events: none }
.ck-hud b { color: #FF4FA3; font-weight: 500 }
.ck-hud b::before { content: '◉ '; }
.ck-pick { position: absolute; z-index: 3; left: 12px; bottom: 12px; display: flex; flex-wrap: wrap; gap: 6px }
.ck-pick select { background: rgba(0,0,0,.75); color: #EDE6DC; border: 1px solid #3A2A40; font: 13px 'JetBrains Mono', monospace; padding: 8px 10px; max-width: 46vw }
.ck-pick select:focus { outline: none; border-color: #FF4FA3 }
#ck-read { background: #07040A; border: 1px solid #221A26; border-top: 2px solid #FF4FA3; padding: 16px 18px; max-height: 720px; overflow: auto }
.ck-kick { font: 11px 'JetBrains Mono', monospace; letter-spacing: .12em; text-transform: uppercase; color: #FF4FA3; margin: 0 }
#ck-read h2 { font: 800 26px/1.1 Inter, sans-serif; margin: 6px 0 10px; color: #F5EFE6 }
#ck-read h2 span { display: block; font-size: 15px; font-weight: 500; color: #7FE3FF; margin-top: 4px }
.ck-big { color: #CFC6BE; margin: 0 0 12px; line-height: 1.45 }
.ck-big b { display: block; font: 900 clamp(38px, 5vw, 56px)/1 Inter, sans-serif; color: #FF4FA3; text-shadow: 0 0 28px rgba(255,79,163,.35); font-variant-numeric: tabular-nums; margin-bottom: 4px }
.ck-chips { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; margin: 0 0 14px }
.ck-chips div { border: 1px solid #221A26; padding: 8px; background: #0B0710 }
.ck-chips b { display: block; font: 800 20px Inter, sans-serif; color: #F5EFE6 }
.ck-chips span { display: block; font: 10px/1.3 'JetBrains Mono', monospace; color: #8A7B75; margin-top: 3px }
#ck-read h3, .ck-sec h3 { font: 11px 'JetBrains Mono', monospace; letter-spacing: .12em; text-transform: uppercase; color: #8A7B75; margin: 12px 0 6px }
.ck-bars { list-style: none; padding: 0; margin: 0 }
.ck-bars li { display: grid; grid-template-columns: 130px 1fr 66px; gap: 8px; align-items: center; padding: 3px 0 !important; font-size: 13px }
.ck-bars li::before, #ck-board li::before { display: none !important }
.ck-bars span { color: #CFC6BE; white-space: nowrap; overflow: hidden; text-overflow: ellipsis }
.ck-bars i { display: block; height: 8px; background: #140E18 }
.ck-bars i b { display: block; height: 100% }
.ck-bars em { font: normal 11px 'JetBrains Mono', monospace; color: #8A7B75; text-align: right }
.ck-wide li { grid-template-columns: 220px 1fr 60px }
.ck-n { color: #A59A93; font-size: 14px; line-height: 1.55 }
.ck-n a { color: #7FE3FF }
.ck-sec { margin: 28px 0 }
#ck-tabs { display: flex; flex-wrap: wrap; gap: 6px; margin: 0 0 10px }
#ck-tabs button { background: transparent; border: 1px solid #2A2030; color: #B8ADA6; font: 12px 'JetBrains Mono', monospace; padding: 7px 10px; cursor: pointer; text-transform: uppercase; letter-spacing: .06em }
#ck-tabs button[aria-pressed="true"] { border-color: #FF4FA3; color: #FF4FA3; background: rgba(255,79,163,.07) }
#ck-board { list-style: none; padding: 0; margin: 0; columns: 2; column-gap: 16px }
#ck-board li { break-inside: avoid; padding: 0 !important }
#ck-board button { all: unset; box-sizing: border-box; width: 100%; cursor: pointer; display: grid; grid-template-columns: 26px 1fr 90px 64px; gap: 8px; align-items: center; padding: 7px 6px; border-bottom: 1px solid #16101A }
#ck-board button:hover, #ck-board button[aria-current="true"] { background: #120A14 }
#ck-board button[aria-current="true"] .ck-i { color: #FF4FA3 }
.ck-i { font: 11px 'JetBrains Mono', monospace; color: #5E5450 }
.ck-nm { font-size: 14px; color: #EDE6DC; line-height: 1.25 } .ck-nm small { display: block; color: #7FE3FF; font-size: 12px }
#ck-board i { display: block; height: 6px; background: #140E18 } #ck-board i b { display: block; height: 100%; background: linear-gradient(90deg, #7FE3FF, #FF4FA3) }
#ck-board em { font: normal 12px 'JetBrains Mono', monospace; color: #CFC6BE; text-align: right }
.ck-two { display: grid; grid-template-columns: 1fr 1fr; gap: 12px }
.ck-two > div { background: #060408; border: 1px solid #1E1622; padding: 14px 16px; min-width: 0 }
.ck-two h3 { font: 800 18px Inter, sans-serif !important; color: #F5EFE6 !important; text-transform: none !important; letter-spacing: 0 !important; margin: 0 0 4px !important }
.ck-two svg { width: 100%; height: auto; display: block } .ck-two svg text { font-family: 'JetBrains Mono', monospace }
@media (max-width: 960px) { #ck-app { grid-template-columns: minmax(0, 1fr) } .ck-stage { min-height: 0; aspect-ratio: 1.6; flex: none } .ck-pick { position: static; margin-top: 8px } .ck-pick select { flex: 1; max-width: none } .ck-hud span { display: none } #ck-read { max-height: none } #ck-board { columns: 1 } .ck-two { grid-template-columns: 1fr } .ck-wide li { grid-template-columns: 150px 1fr 54px } }
@media (max-width: 480px) { .dk-hero .dk-h1 { font-size: 15vw } }
"""


def build_chokepoints_page(page, dm, ABOUT_CSS, _v, data):
    C = '#FF4FA3'
    S = data['sectors']; rows = data['rows']; cc = {c['c']: c for c in data['cc']}
    tw = next((r for r in rows if r['k'] == 'TWN-16'), None)
    top = rows[0]
    chn, usa = cc['CHN'], cc['USA']
    tw_line = (f"Stop the electronics plants in Taiwan for a week and about ${tw['r']:.1f} billion of output disappears downstream, {tw['a']:.0f}% of it outside Taiwan, most of it in China. " if tw else '')
    body = f"""<div class="dk-main">
  <section class="dk-hero" style="padding-bottom: 18px">
    <p class="dk-kick" style="color: {C}">{dm(C)}Analysis{dm(C)}</p>
    <h1 class="dk-h1">Chokepoints</h1>
    <p class="dk-lede">Every economy runs on a few things that everything else needs. When the people who make them stop, the stoppage doesn't stay put. It runs down the supply chain, across borders, into factories that have never heard of the place it started. This map shows where that ripple is biggest, and so where workers hold the most cards.</p>
  </section>
  <div class="sp-wrap">
    <div id="ck-app">
      <div class="ck-left">
        <div class="ck-stage">
          <canvas id="ck-map" aria-label="World map: arcs show where the lost output lands"></canvas>
          <div class="ck-hud"><b>Ripple map · one-week stoppage</b><span>WIOD · 2014 · USD</span></div>
        </div>
        <div class="ck-pick"><select id="ck-c" aria-label="Country"></select><select id="ck-s" aria-label="Industry"></select></div>
      </div>
      <aside id="ck-read" aria-live="polite"><p class="ck-n">Loading the world economy…</p></aside>
    </div>

    <section class="ck-sec">
      <h2 class="dk-h2">The leaderboard</h2>
      <p class="ck-n">All <span id="ck-total">1,400-odd</span> industry-and-country pairs we can measure, ranked four ways. Click one to put it on the map.</p>
      <div id="ck-tabs"><button type="button" data-m="r" aria-pressed="true">Biggest ripple</button><button type="button" data-m="m" aria-pressed="false">Most leverage per dollar</button><button type="button" data-m="a" aria-pressed="false">Hits abroad hardest</button><button type="button" data-m="g" aria-pressed="false">Grew fastest since 2000</button></div>
      <ol id="ck-board"></ol>
    </section>

    <section class="ck-sec ck-two">
      <div><h3>The centre of gravity moved</h3><p class="ck-n">Add up every industry's weekly ripple, country by country. In 2000 the United States was far out in front. By 2014 China had gone from ${chn['r0']:,.0f} billion to ${chn['r']:,.0f} billion, past the US at ${usa['r']:,.0f} billion. The factory of the world is also the place where a strike would be felt most widely.</p><div id="ck-slope"></div></div>
      <div><h3>Where a dollar of work reaches furthest</h3><p class="ck-n">Worldwide, how much output each dollar of value added in an industry holds up downstream. Mining, steel, chemicals and energy sit at the top, which is why miners, dockers and power workers have so often been the ones that governments feared.</p><div id="ck-ind"></div></div>
    </section>

    <section class="ck-sec">
      <h2 class="dk-h2">How it's worked out</h2>
      <p>The data is the World Input-Output Database (2016 release): 43 countries plus a "rest of the world", 56 industries each, and every sale from each one to every other, in dollars, for 2014. It is the most detailed free picture of the world economy there is. It's also from 2014, so newer things (the post-2020 chip build-out, the war in Ukraine, the rerouting of Red Sea shipping) aren't in it.</p>
      <p>For each industry we take the value it adds in an average week and push it downstream through the table using what economists call the Ghosh model: if the steel stops, the car plants that buy that steel lose it, and so do the people who buy the cars' parts, and so on. Which gives the ripple. It assumes nobody has stockpiles and nobody can switch supplier, which is roughly true for the first week or two of a stoppage and less true after that. So read the numbers as the size of the first punch, not the whole fight.</p>
      <p>{esc_(tw_line)}The biggest single ripple in the table is {S[top['s']].lower()} in {'the rest of the world' if top['c'] == 'RoW' else data['countries'][top['c']][0]}, at about ${top['r']:.0f} billion a week.</p>
      <p class="sp-n">Source: Timmer, Dietzenbacher, Los, Stehrer and de Vries, "An Illustrated User Guide to the World Input-Output Database", Review of International Economics, 2015. WIOD data are CC BY 4.0. Ports sit inside "ports and warehousing" (WIOD doesn't split them out), and shipping is its own industry. Every economy here is also a file in <a href="/spectre/">Spectre</a>.</p>
    </section>
  </div>
</div>"""
    out = page('Chokepoints · where a stoppage ripples furthest · TIA', 'Where world production can be stopped. For each industry in 44 economies, how much output goes missing down the line if it stops for a week, and in which countries.',
               '/spectre/chokepoints/figures/', body, css=ABOUT_CSS + SP_CSS + CK_CSS, script=False, active='Analysis',
               scripts=f'<script src="/assets/blobs.js?v={_v("assets/blobs.js")}" defer></script><script src="/assets/chokepoints.js?v={_v("assets/chokepoints.js")}" defer></script>\n')
    d = ROOT / 'spectre' / 'chokepoints' / 'figures'; d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(out, encoding='utf-8')


def esc_(s): return _esc(s)


CS_CSS = """
.cs-mon { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 10px; margin: 0 0 12px }
.cs-mon div { background: #070505; border: 1px solid #221616; border-left: 3px solid var(--c, #FF2A2A); padding: 12px 14px; position: relative; overflow: hidden }
.cs-mon div::after { content: ''; position: absolute; top: 10px; right: 10px; width: 7px; height: 7px; border-radius: 50%; background: var(--c, #FF2A2A); box-shadow: 0 0 10px var(--c, #FF2A2A); animation: sp-blink 2s steps(2) infinite }
.cs-mon b { display: block; font: 900 clamp(26px, 3.6vw, 40px)/1 Inter, sans-serif; color: #F5EFE6; font-variant-numeric: tabular-nums }
.cs-mon span { display: block; font: 11px/1.4 'JetBrains Mono', monospace; color: #8A7B75; letter-spacing: .06em; text-transform: uppercase; margin-top: 8px }
#cs-tick { overflow: hidden; border-top: 1px solid #2A1414; border-bottom: 1px solid #2A1414; background: #0A0404; padding: 8px 0; margin: 0 0 24px; font: 12px 'JetBrains Mono', monospace; color: #CFC6BE; white-space: nowrap; mask-image: linear-gradient(90deg, transparent, #000 6%, #000 94%, transparent) }
#cs-tick > div { display: inline-block; animation: cs-scroll 160s linear infinite }
#cs-tick:hover > div { animation-play-state: paused }
#cs-tick span { margin-right: 34px } #cs-tick b { color: #FF2A2A; font-weight: 500 } #cs-tick em { color: #F2C14E; font-style: normal }
@keyframes cs-scroll { to { transform: translateX(-50%) } }
@media (prefers-reduced-motion: reduce) { #cs-tick > div { animation: none } }
.cs-box { background: #060404; border: 1px solid #1E1414; padding: 16px 18px; margin: 0 0 18px; position: relative }
.cs-box h2 { margin: 0 0 4px } .cs-box > p { color: #A59A93; max-width: 820px; line-height: 1.55 }
.cs-waves svg { width: 100%; height: auto; display: block } .cs-waves svg text { font-family: 'JetBrains Mono', monospace }
.cs-waves rect.b:hover { fill: #FFF }
#cs-stage, #ws-stage { position: relative; aspect-ratio: 1.75; background: radial-gradient(ellipse at 50% 45%, #170909, #050202 70%); border: 1px solid #2A1414; overflow: hidden }
#cs-stage::after, #ws-stage::after { content: ''; position: absolute; inset: 0; pointer-events: none; background: repeating-linear-gradient(0deg, rgba(0,0,0,.18) 0 1px, transparent 1px 3px) }
#cs-map { position: absolute; inset: 0; width: 100%; height: 100%; display: block }
.cs-clock { position: absolute; z-index: 2; left: 14px; top: 10px; pointer-events: none; font-family: 'JetBrains Mono', monospace }
.cs-clock b { display: block; font: 900 clamp(34px, 6vw, 72px)/1 Inter, sans-serif; color: #F5EFE6; letter-spacing: -.02em; font-variant-numeric: tabular-nums }
.cs-clock span { font-size: 12px; color: #FF2A2A; letter-spacing: .12em; text-transform: uppercase }
.cs-count { position: absolute; z-index: 2; right: 14px; top: 12px; text-align: right; font: 11px 'JetBrains Mono', monospace; color: #8A7B75; text-transform: uppercase; letter-spacing: .08em; pointer-events: none }
.cs-count b { display: block; font: 800 22px Inter, sans-serif; color: #F5EFE6; letter-spacing: 0 }
#cs-tip { position: absolute; z-index: 4; background: #0B0505; border: 1px solid #FF2A2A; padding: 8px 10px; max-width: 250px; font-size: 13px; pointer-events: none }
#cs-tip b { display: block; color: #F5EFE6 } #cs-tip span { display: block; font: 11px 'JetBrains Mono', monospace; color: #A59A93; margin-top: 2px }
.cs-ctl { display: flex; gap: 10px; align-items: center; margin: 10px 0 }
#cs-play { background: #FF2A2A; color: #000; border: 0; font: 700 13px 'JetBrains Mono', monospace; padding: 9px 16px; text-transform: uppercase; letter-spacing: .08em; cursor: pointer; min-width: 110px }
#cs-slider { flex: 1; accent-color: #FF2A2A }
.cs-chips { display: flex; flex-wrap: wrap; gap: 6px }
.cs-chips button { background: transparent; border: 1px solid #2A2020; color: #CFC6BE; font: 12px 'JetBrains Mono', monospace; padding: 5px 9px; cursor: pointer; display: inline-flex; gap: 6px; align-items: center }
.cs-chips button i { width: 8px; height: 8px; border-radius: 50%; background: var(--c) }
.cs-chips button[aria-pressed="false"] { opacity: .35 }
.cs-two { display: grid; grid-template-columns: 1fr 1.35fr; gap: 18px; margin: 0 0 18px }
.cs-two > div { background: #060404; border: 1px solid #1E1414; padding: 16px 18px; min-width: 0 }
.cs-two svg { width: 100%; height: auto; display: block } .cs-two svg text { font-family: 'JetBrains Mono', monospace }
#cs-tiles g { cursor: default } #cs-tiles g:focus rect, #cs-tiles g:hover rect { stroke: #fff; stroke-width: 2 }
.cs-tbl { width: 100%; border-collapse: collapse; font-size: 14px }
.cs-tbl th { text-align: left; font: 11px 'JetBrains Mono', monospace; color: #8A7B75; text-transform: uppercase; letter-spacing: .06em; padding: 6px 8px; border-bottom: 1px solid #2A1414 }
.cs-tbl td { padding: 7px 8px; border-bottom: 1px solid #151010; vertical-align: top } .cs-tbl td.n { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap }
.cs-tbl small { display: block; color: #8A7B75; font-size: 12px } .cs-tbl a { color: #FF6B3D }
#ws-tip { position: absolute; z-index: 4; background: #0B0505; border: 1px solid #FF2A2A; padding: 8px 10px; max-width: 240px; font-size: 13px; pointer-events: none }
#ws-tip b { display: block; color: #F5EFE6 } #ws-tip span { display: block; font: 11px 'JetBrains Mono', monospace; color: #A59A93; margin-top: 2px }
.ws-stage { aspect-ratio: 2 !important }
#ws-map { position: absolute; inset: 0; width: 100%; height: 100%; display: block }
#ws-play { background: #FF2A2A; color: #000; border: 0; font: 700 13px 'JetBrains Mono', monospace; padding: 9px 16px; text-transform: uppercase; letter-spacing: .08em; cursor: pointer; min-width: 110px }
#ws-slider { flex: 1; accent-color: #FF2A2A }
.cs-heat { overflow-x: auto } .cs-heat svg { min-width: 640px; width: 100%; height: auto; display: block } .cs-heat svg text { font-family: 'JetBrains Mono', monospace }
.cs-heat rect:hover { stroke: #fff; stroke-width: 1 }
.ws-u em small { font-size: 10px }
.ws-u li { grid-template-columns: 150px 1fr 70px !important }
#ws-union details { margin-top: 8px } #ws-union summary { cursor: pointer; font: 12px 'JetBrains Mono', monospace; color: #8A7B75 }
.cs-wagebox svg { width: 100%; height: auto; display: block; max-height: 460px } .cs-wagebox svg text { font-family: 'JetBrains Mono', monospace }
@media (max-width: 900px) { .ws-stage { aspect-ratio: 1.6 !important } .cs-two { grid-template-columns: 1fr } #cs-stage { aspect-ratio: 1.3 } .cs-count { top: auto; bottom: 10px } .cs-tbl .h { display: none } }
"""

WAVES = {1952: 'Steel strike: Truman seizes the mills', 1959: '116 days: half a million steelworkers out', 1970: 'GM strike and the postal wildcat', 1981: 'PATCO: Reagan fires the air traffic controllers',
         1997: 'UPS: 185,000 Teamsters', 2018: 'Teachers walk out in West Virginia, Oklahoma, Arizona', 2023: 'UAW stand-up strike; Hollywood shuts down'}


def _waves(annual):
    W, H, L, B, T = 1100, 360, 46, 30, 88
    yrs = [a[0] for a in annual]; y0, y1 = yrs[0], yrs[-1]; bw = (W - L - 10) / (y1 - y0 + 1)
    mx = max(a[1] for a in annual); mw = max(a[2] for a in annual)
    X = lambda y: L + (y - y0) * bw
    Y = lambda v: H - B - (H - B - T) * v / mx
    YW = lambda v: H - B - (H - B - T) * v / mw
    peak = max(annual, key=lambda a: a[1])
    s = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Major US work stoppages each year, {y0} to {y1}">',
         '<defs><linearGradient id="cs-g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FF2A2A"/><stop offset="1" stop-color="#5A0A0A"/></linearGradient></defs>']
    for v in range(0, mx + 1, 100):
        s.append(f'<line x1="{L}" x2="{W - 10}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#1C1414"/><text x="{L - 6}" y="{Y(v) + 4:.1f}" fill="#5E5450" font-size="10" text-anchor="end">{v}</text>')
    for a in annual:
        y, n, w = a[0], a[1], a[2]
        s.append(f'<rect class="b" x="{X(y) + 1:.1f}" y="{Y(n):.1f}" width="{bw - 2:.1f}" height="{H - B - Y(n):.1f}" fill="url(#cs-g)"><title>{y}: {n} major strikes and lockouts, {w:,.0f} thousand workers</title></rect>')
        if y % 10 == 0: s.append(f'<text x="{X(y) + bw / 2:.1f}" y="{H - 10}" fill="#8A7B75" font-size="11" text-anchor="middle">{y}</text>')
    s.append('<path d="' + ' '.join(('M' if i == 0 else 'L') + f'{X(a[0]) + bw / 2:.1f},{YW(a[2]):.1f}' for i, a in enumerate(annual)) + '" fill="none" stroke="#F2C14E" stroke-width="1.6" opacity=".9"/>')
    lab = dict(WAVES); lab.setdefault(peak[0], f'The high-water mark: {peak[1]} major strikes')
    rows_end = [-1e9] * 4
    for y, txt in sorted(lab.items()):
        a = next((a for a in annual if a[0] == y), None)
        if not a: continue
        top = min(Y(a[1]), YW(a[2])) - 6
        anchor = 'end' if y > y1 - 14 else 'start'
        wpx = 6.7 * len(f'{y} · {txt}') + 10; cx = X(y) + bw / 2
        x0 = cx - wpx if anchor == 'end' else cx
        row = next((r for r in range(4) if rows_end[r] < x0), 3); rows_end[row] = x0 + wpx
        ly = 16 + row * 17
        s.append(f'<line x1="{X(y) + bw / 2:.1f}" x2="{X(y) + bw / 2:.1f}" y1="{ly + 4}" y2="{top:.1f}" stroke="#FF2A2A" stroke-dasharray="2 3" opacity=".7"/><circle cx="{X(y) + bw / 2:.1f}" cy="{top:.1f}" r="2.5" fill="#FF2A2A"/>'
                 f'<text x="{X(y) + bw / 2 + (-4 if anchor == "end" else 4):.1f}" y="{ly:.1f}" fill="#EDE6DC" font-size="11" text-anchor="{anchor}">{y} · {_esc(txt)}</text>')
    s.append('</svg>')
    return ''.join(s)


def build_strikes_page(page, dm, ABOUT_CSS, _v, d, w):
    C = '#FF2A2A'
    an = d['annual']; peak = max(an, key=lambda a: a[1]); last = an[-1]; prev = an[-2]
    low = min((a for a in an if a[0] < 2020), key=lambda a: a[1])
    decade = lambda a, b: sum(x[1] for x in an if a <= x[0] <= b) / len([x for x in an if a <= x[0] <= b])
    ws = d['labsh'].get('USA'); ws_peak = max(ws, key=lambda p: p[1])
    den = d['us_density']
    # the world
    big = max(((v['s'][y][0], v['n'], y) for v in w['countries'].values() for y in v['s'] if v['s'][y][0]))
    force = sum(1 for m in w['mm'] if m[4] & 110); conc = sum(1 for m in w['mm'] if m[4] & 1)
    nmm = w['mm_total']; nmmc = len({m[5] for m in w['mm']})
    u = w['union']; nc = len(w['countries'])
    mon = [(f"{nc}", 'countries with strike counts, 1969 to 2024', '#FF2A2A'),
           (f"{big[0] / 1000:.1f}m", f'workers on strike in {big[1]} in {big[2]}, the biggest year in the data', '#F2C14E'),
           (f"{round(100 * force / nmm)}%", f'of {nmm:,} labour protests against governments were met with force', '#FF6B3D'),
           (f"{u[0][2]:.0f}%", f'of workers in a union in {u[0][0]}, the most organised country', '#34CFB0'),
           (f"{last[1]}", f'major US strikes began in {last[0]}, up from {prev[1]}', '#B48CFF')]
    tiles = ''.join(f'<div style="--c: {c}"><b>{v}</b><span>{_esc(l)}</span></div>' for v, l, c in mon)
    bigs = ''.join(f'<tr><td>{_esc(b[0])}<small>{_esc(b[2])}</small></td><td class="h">{_esc(b[1])}</td><td class="n">{b[3]:,}</td><td class="n h">{_esc(b[4][:7])}</td></tr>' for b in d['bigs'][:12])
    recent = sorted(d['majors'], key=lambda m: -m['w'])[:14]
    def corow(m):
        link = ''.join(f' <a href="/spectre/#e={c}">on the map of capital →</a>' for c in m.get('co', [])[:1])
        return f'<tr><td>{_esc(m["e"])}{link}<small>{_esc(m["a"] or m["st"])}</small></td><td class="h">{_esc(m["u"])}</td><td class="n">{m["w"]:,}</td><td class="n h">{_esc(m["b"][:7])}</td></tr>'
    rec = ''.join(corow(m) for m in recent)
    nfm = len(d['fmcs'])
    top_mm = ', '.join(f'{n} ({k})' for n, k in w['mm_top'][:5])
    body = f"""<div class="dk-main">
  <section class="dk-hero" style="padding-bottom: 18px">
    <p class="dk-kick" style="color: {C}">{dm(C)}Analysis{dm(C)}</p>
    <h1 class="dk-h1">The class struggle monitor</h1>
    <p class="dk-lede">Every strike is somebody deciding they've had enough. Put enough of them on one screen, from São Paulo to Seoul, and you can see the tide: where it came in, when it went out, and where it's turning again.</p>
  </section>
  <div class="sp-wrap" id="cs-app">
    <div class="cs-mon">{tiles}</div>
    <div id="cs-tick" aria-label="Recent strikes and labour protests"></div>

    <section class="cs-box">
      <h2 class="dk-h2">The world on strike, 1969–2024</h2>
      <p>Red is strikes: every country that reports them to the International Labour Organization, brighter the more workers walked out that year. Gold sparks are labour protests aimed at governments, from 1990 to 2020: {nmm:,} of them in {nmmc} countries. Watch Italy's long seventies, Brazil and Spain at the end of their dictatorships, South Korea in 1987, Argentina that never really stops.</p>
      <div id="ws-stage" class="ws-stage">
        <canvas id="ws-map" aria-label="World map of strikes and labour protests by year"></canvas>
        <div class="cs-clock"><span>Year</span><b id="ws-yr">1969</b></div>
        <div class="cs-count">Countries reporting<b id="ws-c">0</b>Workers on strike<b id="ws-w">0</b>Labour protests, last 12 months<b id="ws-p">—</b></div>
        <div id="ws-tip" class="cs-tipw" hidden></div>
      </div>
      <div class="cs-ctl"><button type="button" id="ws-play" class="cs-playb">Play</button><input type="range" id="ws-slider" aria-label="Month"></div>
      <p class="sp-n">Countries don't all report every year, and fewer report now than in the 1980s, so a quiet map can mean a missing count rather than calm. Hover a country for its numbers. The brightness is on a log scale.</p>
    </section>

    <section class="cs-box">
      <h2 class="dk-h2">Waves, country by country</h2>
      <p>Each row is a country, each square a year. The brighter the square, the closer that year came to the country's own biggest strike year. Rows are ordered by when that peak came, so you can read the history of the world's labour movements from top to bottom: the post-1968 explosions, the debt-crisis strikes, the struggles against austerity. Dark squares are years with no figure.</p>
      <div id="ws-heat" class="cs-heat"></div>
    </section>

    <div class="cs-two">
      <div>
        <h2 class="dk-h2">How states answer</h2>
        <p class="ck-n">When workers take a wage dispute to the government's door, this is what the government did, across {nmm:,} protests from 1990 to 2020. Most were ignored. About one in {round(nmm / max(force, 1))} was met with force. Only {round(100 * conc / nmm)}% won any kind of concession on the day. The most active: {_esc(top_mm)}.</p>
        <div id="ws-resp"></div>
      </div>
      <div>
        <h2 class="dk-h2">Who's organised</h2>
        <p class="ck-n">The share of workers who belong to a union, latest year for each country, with the change since the earliest figure. Denmark, Sweden, Finland and Belgium pay unemployment benefit through the unions (the Ghent system), which goes a long way to explain their numbers. In China, Vietnam and Cuba, membership means the official party-led federations, which is not the same thing as a union workers built for themselves.</p>
        <div id="ws-union"></div>
      </div>
    </div>

    <section class="cs-box">
      <h2 class="dk-h2">The wage share</h2>
      <p>Out of everything a country produces in a year, the part that goes to the people who work for a living, as wages and benefits. The rest goes to profit, interest and rent. In almost every country here it's lower now than at its peak. In the US it topped out at {ws_peak[1]:.0f}% in {ws_peak[0]}. Tap a country to add it.</p>
      <div id="cs-wage" class="cs-wagebox"></div>
      <div class="cs-chips" id="cs-wtoggles" style="margin-top: 10px"></div>
    </section>

    <h2 class="dk-h2" style="margin: 36px 0 12px">Close-up: the United States</h2>
    <p class="ck-n" style="max-width: 820px">The US keeps the longest and most detailed strike records, down to individual picket lines, so it gets a closer look.</p>

    <section class="cs-box cs-waves">
      <h2 class="dk-h2">Strike waves, {an[0][0]}–{an[-1][0]}</h2>
      <p>Every year's major strikes and lockouts, meaning those with a thousand or more workers. The 1950s and 1970s averaged {decade(1950, 1959):.0f} and {decade(1970, 1979):.0f} a year. By the 2010s it was {decade(2010, 2019):.0f}. The floor came in {low[0]}, with {low[1]}. Then teachers, nurses, car workers and actors started walking out again. Red bars count the strikes; the gold line is how many people were on them.</p>
      {_waves(an)}
    </section>

    <section class="cs-box">
      <h2 class="dk-h2">Every strike the mediators heard about</h2>
      <p>US law says that when a contract runs out and a strike is coming, the federal mediation service has to be told. Those notices cover strikes of every size, not just the big ones. Here are all {nfm:,} of them from 1984 to 2020, month by month. The bigger the dot, the more people on the line. Watch the Rust Belt light up in the eighties and go dark.</p>
      <div id="cs-stage">
        <canvas id="cs-map" aria-label="Map of US work stoppages, 1984 to 2020"></canvas>
        <div class="cs-clock"><span id="cs-mo">January</span><b id="cs-yr">1984</b></div>
        <div class="cs-count">Strikes this year<b id="cs-n">0</b>Workers out<b id="cs-w">0</b></div>
        <div id="cs-tip" hidden></div>
      </div>
      <div class="cs-ctl"><button type="button" id="cs-play" aria-pressed="false">Play</button><input type="range" id="cs-slider" aria-label="Month"></div>
      <div class="cs-chips" id="cs-legend"></div>
      <p class="sp-n" style="margin-top: 10px">Dots are placed by city where we know it and by state where we don't. Hover a big one for the employer and union. Alaska and Hawaii are left off the map but not the counts.</p>
    </section>

    <div class="cs-two">
      <div>
        <h2 class="dk-h2">Union members by state</h2>
        <p class="ck-n">2020. Nationally it was {den['2020']}%. Highest: <span id="cs-dens-top"></span>. Lowest: <span id="cs-dens-low"></span>. The map of the strikes and the map of the unions are, roughly, the same map.</p>
        <div id="cs-tiles"></div>
      </div>
      <div id="majors">
        <h2 class="dk-h2">The biggest recent strikes</h2>
        <p class="ck-n">From the government's list of major stoppages, 2020 to 2023. Where the employer is on the map of capital, the strike is wired into Spectre too.</p>
        <table class="cs-tbl"><thead><tr><th>Employer</th><th class="h">Union</th><th style="text-align: right">Workers</th><th class="h" style="text-align: right">Began</th></tr></thead><tbody>{rec}</tbody></table>
      </div>
    </div>

    <section class="cs-box">
      <h2 class="dk-h2">The biggest US strikes since 1984</h2>
      <table class="cs-tbl"><thead><tr><th>Employer</th><th class="h">Union</th><th style="text-align: right">Workers</th><th class="h" style="text-align: right">Began</th></tr></thead><tbody>{bigs}</tbody></table>
    </section>

    <section class="cs-box">
      <h2 class="dk-h2">The strike fund</h2>
      <p><a href="/spectre/strikes/#fund">How long could you last?</a> is simple sums. Strike pay for a day is the number of you, times a day’s pay, times the share you’d pay out. Divide the fund by that and you’ve got the days it covers. What they lose in a day is the number of you times what each of you adds.</p>
      <p>That last number’s the hard one. Take what the firm sells in a year, minus what it buys in, and divide by the number of people and then by the working days in a year, which is about 220 in a lot of places. It’ll be out if they’ve got stock to sell, or another site that can cover.</p>
      <p>The rules on ballots, notice and strike pay are different in every country and every union. Check yours before you do anything. Then read Luxemburg on <a href="/archive/luxemburg/massenstreik/">the mass strike</a>.</p>
    </section>

    <section class="cs-box">
      <h2 class="dk-h2">Where the numbers come from, and what's missing</h2>
      <p>The world strike figures and union membership are from ILOSTAT, the International Labour Organization's database (CC BY 4.0): workers involved, days not worked and number of strikes, as each country reports them. Countries count differently, some stopped reporting, and a handful of figures that couldn't be right (more strikers than a third of the population) are left out. The labour protests are from the Mass Mobilization project (David Clark and Patrick Regan, Harvard Dataverse), which records protests aimed at governments, 1990 to 2020; we keep those with a labour or wage demand. It doesn't cover ordinary strikes against a private employer.</p>
      <p>The wage share is the Penn World Table's labour share of GDP (version 10.01, CC BY 4.0), which stops in 2019; each line starts where the real numbers do, not the flat early estimates. For the US: the Bureau of Labor Statistics' major work stoppages, the Federal Mediation and Conciliation Service's strike notices (put online by a public-records project), and union membership from the Current Population Survey.</p>
      <p>What's still missing: most of 2025 and 2026, China (which publishes no strike statistics; independent trackers have counted thousands of disputes a year), and the small, fast actions that no official count includes. Cornell's <a href="https://striketracker.ilr.cornell.edu/" rel="noopener">Labor Action Tracker</a> follows those in the US.</p>
      <p class="sp-n">Employers, unions and countries only. Nobody's name is shown unless it's the name of a company, a public body or a union.</p>
    </section>
  </div>
</div>"""
    out = page('The class struggle monitor · Spectre · TIA', 'Strike figures for 127 countries since 1969 on a map you can play year by year, with labour protests, union membership, the wage share and a closer look at the US.',
               '/spectre/strikes/figures/', body, css=ABOUT_CSS + SP_CSS + CK_CSS + CS_CSS, script=False, active='Analysis',
               scripts=f'<script src="/assets/blobs.js?v={_v("assets/blobs.js")}" defer></script><script src="/assets/strikes.js?v={_v("assets/strikes.js")}" defer></script>\n')
    dd = ROOT / 'spectre' / 'strikes' / 'figures'; dd.mkdir(parents=True, exist_ok=True)
    (dd / 'index.html').write_text(out, encoding='utf-8')
    import stop_pages; stop_pages.build()   # the two full-screen pages above these
