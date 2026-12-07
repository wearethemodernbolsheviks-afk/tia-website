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
    <p class="dk-kick" style="color: {C}">{dm(C)}Experiments · Spectre{dm(C)}</p>
    <h1 class="dk-h1">Spectre</h1>
    <p class="dk-lede">Everyone, every party, every war, every uprising, every text and every idea on this site, wired together. Pick a thread and pull. Who argued with whom, who was in the room, which states rose and fell around them, and what the archive actually says about it.</p>
  </section>
  <div class="sp-wrap">
    {app('marx', layers)}
    <div class="sp-why">
      <div><b style="color: #F2C14E">The lines</b><p>Gold is influence, red is a polemic, teal is a partnership. Blue lines tie people to places and states. Thin grey lines are texts and who wrote them.</p></div>
      <div><b style="color: #B48CFF">The archive talks back</b><p>Open any file and ask what the archive says about it. Spectre searches every paragraph by meaning and brings back the closest passages, with a link straight to the page.</p></div>
      <div><b style="color: #FF6B3D">Connect the dots</b><p>Pin two files to your board and Spectre finds the shortest chain between them. It skips the big hubs, so you get a real path and not just "both used the word capital".</p></div>
      <div><b style="color: #4DA3FF">Capital is in here too</b><p>The 500 biggest US companies, their sectors and headquarters, are wired into the same graph. See <a href="/spectre/capital/">the map of capital</a>.</p></div>
      <div><b style="color: #FF4FA3">And the pressure points</b><p>Forty-four economies and their 120 biggest <a href="/spectre/chokepoints/">chokepoints</a>, linked to the countries that would feel a stoppage first.</p></div>
    </div>
    <p class="sp-n">Spectre only holds institutions, capital, historical figures and public figures in their public roles. It does not profile or track private people, and it never will. Your board lives in your browser and goes nowhere else.</p>
  </div>
</div>"""
    out = page('Spectre · link analysis of the archive · TIA', 'An investigation board over everything on the site: people, parties, wars, uprisings, states, texts, ideas and capital, all linked. Search, open a file, find the chain between two things.',
               '/spectre/', body, css=ABOUT_CSS + SP_CSS, script=False, active='Experiments', scripts=_script(_v))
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
@media (max-width: 860px) { .cp-two { grid-template-columns: 1fr } }
"""


def _bn(v): return '$%.1f trillion' % (v / 1e12) if abs(v) >= 1e12 else '$%.0f billion' % (v / 1e9)


def _esc(s): return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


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
    <p class="dk-kick" style="color: {C}">{dm(C)}Experiments · Spectre{dm(C)}</p>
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
    {app('co:789019', '/assets/spectre/capital.json')}
    <h2 class="dk-h2" style="margin-top: 28px">Where this comes from</h2>
    <p>The company list and financials are from the S&amp;P 500 datasets on GitHub (CC BY-SA 4.0), current as of November 2026; the financials themselves are each company's latest annual report to the SEC, and every file links to its filings. Sectors are the standard GICS ones. Headquarters are placed by city or, failing that, by state. Figures are one year of reported net profit, which companies have every reason to dress up or down, so read them as a floor for what's extracted, not a ceiling.</p>
    <p class="sp-n">No private individuals. Directors and executives, when they arrive, appear only in their public corporate roles.</p>
  </div>
</div>"""
    out = page('The map of capital · Spectre · TIA', 'The 500 biggest US companies: their profits, sectors and headquarters, how concentrated profit is, all wired into Spectre.',
               '/spectre/capital/', body, css=ABOUT_CSS + SP_CSS + CAP_CSS, script=False, active='Experiments', scripts=_script(_v))
    d = ROOT / 'spectre' / 'capital'; d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(out, encoding='utf-8')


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
    <p class="dk-kick" style="color: {C}">{dm(C)}Experiments · Spectre{dm(C)}</p>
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
    out = page('Chokepoints · where a stoppage ripples furthest · TIA', 'A map of the world economy\'s chokepoints: for every industry in 44 economies, how much output goes missing downstream if it stops for a week, and who feels it.',
               '/spectre/chokepoints/', body, css=ABOUT_CSS + SP_CSS + CK_CSS, script=False, active='Experiments',
               scripts=f'<script src="/assets/chokepoints.js?v={_v("assets/chokepoints.js")}" defer></script>\n')
    d = ROOT / 'spectre' / 'chokepoints'; d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(out, encoding='utf-8')


def esc_(s): return _esc(s)
