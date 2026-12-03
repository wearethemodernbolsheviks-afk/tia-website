"""The Cybersyn page (/experiments/cybersyn/). Imported by build_archive.py."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

CY_CSS = """
#cy-app { min-height: 420px; }
#cy-app li { list-style: none; } #cy-app li::before, #cy-app li::marker { content: none !important; display: none !important; }
.cy-ops { align-items: start; }
.cy-alg { max-height: 760px; overflow-y: auto; }
@media (max-width: 960px) { .cy-alg { max-height: 420px; } }
.cy-two { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; align-items: start; }
@media (max-width: 860px) { .cy-two { grid-template-columns: 1fr; } }
.cy-card, .cy-panel { padding: 18px; border: 1px solid #262626; background: #0A0A0B; margin-bottom: 20px; }
.cy-card h2, .cy-head h2 { margin: 0 0 8px; font-family: var(--head); font-weight: 400; font-size: 26px; color: #FFFFFF; }
.cy-card p { font: 16px/1.55 var(--serif); color: #D9D2C9; }
.cy-card label, .cy-f label { display: block; margin: 10px 0 4px; font: 12px var(--mono); color: #ABA097; }
.cy-card label small, .cy-f label small { color: #6E6660; margin-left: 6px; }
.cy-card input, .cy-card textarea, .cy-f input, .cy-f select, .cy-cp input { width: 100%; padding: 9px 10px; background: #000; color: #EDE6DC; border: 1px solid #333; font: 15px var(--serif); }
.cy-f input[type=number] { width: 90px; } .cy-f .dk-btn { margin-top: 12px; }
.cy-card .dk-btn { margin-top: 12px; }
.cy-row { display: flex; gap: 8px; align-items: center; } .cy-row input { flex: 1; } .cy-row .dk-btn { margin: 0; }
.cy-ll { display: flex; gap: 8px; }
.cy-n { font: 14px/1.5 var(--serif); color: #8A7B75; }
.cy-err, .cy-flash { padding: 10px 14px; border-left: 3px solid #FF2A2A; background: #140707; font: 15px var(--serif); color: #F2D6D6; }
.cy-flash { border-color: #34CFB0; background: #06120F; color: #CDEFE6; }
.cy-list { list-style: none; margin: 10px 0 0; padding: 0; } .cy-list li { padding: 8px 0; border-bottom: 1px solid #1A1A1A; font: 15px var(--serif); color: #EDE6DC; }
.cy-list small { font: 12px var(--mono); color: #8A7B75; } .cy-list a { color: #FFFFFF; }
.cy-x { margin-left: 8px; padding: 3px 8px; border: 1px solid #333; background: #0D0D0D; color: #CFC6BD; font: 11px var(--mono); cursor: pointer; }
.cy-x:hover { border-color: #FF2A2A; color: #FFF; }
.cy-head { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: end; gap: 10px; margin-bottom: 10px; }
.cy-k { margin: 0; font: 12px var(--mono); letter-spacing: .08em; text-transform: uppercase; color: #FF6B3D; }
.cy-live { font: 12px var(--mono); color: #A89C95; display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.cy-live i { width: 8px; height: 8px; border-radius: 50%; background: #34CFB0; box-shadow: 0 0 8px #34CFB0; }
.cy-tabs { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; margin: 10px 0 16px; border-bottom: 1px solid #262626; }
.cy-tabs [role=tab] { padding: 9px 14px; border: 1px solid #262626; border-bottom: 0; background: #0A0A0A; color: #CFC6BD; font: 13px var(--mono); cursor: pointer; }
.cy-tabs [aria-selected=true] { background: #1A0B0B; color: #FFFFFF; border-color: #FF2A2A; }
.cy-as { margin-left: auto; font: 12px var(--mono); color: #A89C95; } .cy-as select { margin-left: 6px; padding: 5px; background: #000; color: #EDE6DC; border: 1px solid #333; font: 12px var(--mono); }
.cy-ops { display: grid; grid-template-columns: 300px 1fr; grid-template-areas: "alg nodes" "alg bal" "moves moves"; gap: 16px; }
@media (max-width: 960px) { .cy-ops { grid-template-columns: 1fr; grid-template-areas: "alg" "nodes" "bal" "moves"; } }
.cy-ops > * { min-width: 0; } .cy-bal { overflow-x: auto; }
.cy-alg { grid-area: alg; } .cy-nodes { grid-area: nodes; } .cy-bal { grid-area: bal; } .cy-moves { grid-area: moves; }
.cy-panel { margin: 0; } .cy-panel h3 { margin: 0 0 10px; font: 12px var(--mono); letter-spacing: .1em; text-transform: uppercase; color: #FFFFFF; }
.cy-panel h3 small { margin-left: 6px; color: #8A7B75; }
.cy-alg ul, .cy-moves ul, .cy-mine { list-style: none; margin: 0 0 12px; padding: 0; }
.cy-alg li, .cy-moves li, .cy-mine li { padding: 9px 10px; margin-bottom: 8px; border-left: 4px solid #444; background: #0F0F10; font: 15px/1.4 var(--serif); color: #EDE6DC; }
.cy-alg li span, .cy-moves li span { display: block; font: 12px var(--mono); color: #A89C95; margin-top: 2px; }
.cy-alg li em { display: block; font-size: 14px; color: #CFC6BD; margin-top: 3px; }
.lv1 { border-left-color: #F2C14E !important; } .lv2 { border-left-color: #FF2A2A !important; background: #1A0808 !important; }
.cy-alg li.lv2 span { color: #FF8A8A; }
.cy-ack { margin-top: 6px; padding: 4px 9px; border: 1px solid #F2C14E; background: transparent; color: #F2C14E; font: 11px var(--mono); cursor: pointer; }
.ok { display: block; color: #34CFB0; font: 11px var(--mono); margin-top: 4px; }
.cy-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 10px; }
.cy-node { padding: 10px 12px; border: 1px solid #262626; border-top: 4px solid #34CFB0; background: #0F0F10; }
.cy-node.lv1 { border-top-color: #F2C14E; border-left-color: #262626 !important; } .cy-node.lv2 { border-top-color: #FF2A2A; border-left-color: #262626 !important; }
.cy-node.me { outline: 1px solid #FF6B3D; }
.cy-node h4 { margin: 0; font: 600 15px var(--serif); color: #FFFFFF; } .cy-node p { margin: 2px 0 6px; font: 11px var(--mono); color: #8A7B75; }
.cy-node ul { list-style: none; margin: 0; padding: 0; } .cy-node li { display: flex; justify-content: space-between; font: 12px var(--mono); color: #CFC6BD; padding: 2px 0; }
.r { color: #FF5A5A !important; } .a { color: #F2C14E !important; }
.cy-bal table, .cy-rep { width: 100%; border-collapse: collapse; font: 13px var(--mono); color: #EDE6DC; }
.cy-bal th, .cy-bal td, .cy-rep th, .cy-rep td { padding: 7px 8px; border-bottom: 1px solid #1C1C1C; text-align: right; }
.cy-bal th:first-child, .cy-bal td:first-child, .cy-rep th:first-child, .cy-rep td:first-child { text-align: left; }
.cy-bal thead th, .cy-rep thead th { font-size: 10px; color: #8A7B75; text-transform: uppercase; letter-spacing: .06em; font-weight: 400; }
.cy-bal small, .cy-rep small { color: #6E6660; }
.cy-sp { color: #4DA3FF; vertical-align: middle; }
.cy-rep input { width: 100px; padding: 6px; background: #000; color: #FFF; border: 1px solid #333; font: 14px var(--mono); text-align: right; }
.cy-tw { overflow-x: auto; margin-bottom: 12px; }
.cy-gaps { margin-top: 14px; padding: 12px; border: 1px solid #5A1E22; background: #140707; } .cy-gaps h4 { margin: 0 0 6px; font: 12px var(--mono); text-transform: uppercase; letter-spacing: .08em; color: #FF8A8A; }
.cy-gaps ul { margin: 0; padding-left: 0; font: 14px/1.5 var(--serif); color: #F2D6D6; }
.cy-moves li { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 12px; border-left-color: #4DA3FF; }
.cy-moves li span { flex: 1 1 200px; } .cy-moves .dk-btn { margin: 0; padding: 6px 10px; font-size: 12px; }
.st-sent { border-left-color: #B48CFF !important; }
.cy-cp { display: flex; gap: 6px; margin: 6px 0 12px; } .cy-cp input { flex: 1; font: 12px var(--mono); } .cy-cp .dk-btn { margin: 0; }
.cy-key { margin: 14px 0; padding: 12px; border: 1px solid #34CFB0; background: #06120F; }
"""


def build_cybersyn(page, dm, sec_head, esc, ABOUT_CSS, _v):
    body = f"""<div class="dk-main">
  <section class="dk-hero ab-wrap">
    <p class="dk-kick" style="color: #B48CFF">{dm('#B48CFF')}Experiments · Cybersyn{dm('#B48CFF')}</p>
    <h1 class="dk-h1">Cybersyn</h1>
    <p class="dk-lede">A planning network for co-ops, community kitchens, food banks, union branches and mutual-aid groups. Each group reports what it has, makes and needs. The network warns before anything runs out, raises the alarm when nobody acts, and works out who should send what to whom.</p>
  </section>
  <section class="dk-sec ab-wrap"><div id="cy-app"><p class="cy-n">Loading…</p></div></section>
  <section class="dk-sec ab-wrap"><div class="ab-prose">
    <h2>How it works</h2>
    <p>Whoever starts a network adds the groups in it and the goods they want to track, and sends each group its own private link. There are no accounts and no email addresses: the link is the key. Once a week, or whenever things change, each group enters three numbers for each good: what it has, what it makes or receives in a week, and what it uses or gives out in a week.</p>
    <p>From those numbers the network works out how long everything will last. When a group will run out of something within the warning time, it gets an amber signal. If nobody acknowledges it within the set number of hours, or the good will run out within two days, the signal turns red for the whole network. For each good, a linear programme works out the transfers that move the most from groups with more than they need to groups that will run short, keeping a week's margin, preferring short trips. A group can promise a transfer, mark it sent and received, and the stocks follow the goods.</p>
    <h2>The original</h2>
    <p>Project Cybersyn was built in Chile from 1971 to 1973, under the Popular Unity government of Salvador Allende, by a team led by the Chilean engineer Fernando Flores and the British cybernetician Stafford Beer. Factories in the nationalised sector sent daily figures by telex, over a network of telex machines the previous government had bought and never used, to software that looked for trouble. Problems went first to the workers who could fix them; if one level did not remedy a problem in time, the next level up was told. Beer called these alarms algedonic signals, from the Greek words for pain and pleasure. During the bosses' truck strike of October 1972 the network helped route fuel, food and raw materials around the blockade. The coup of 11 September 1973 ended it.</p>
    <p>This version keeps the idea and drops the mainframe: it runs on the web, the arithmetic happens in your browser, and the escalation rule is the same one: act locally first, and if nobody acts, everyone hears about it.</p>
    <h2>Privacy and limits</h2>
    <p>The figures are stored on this site's server so that the groups can see each other's; nobody can read a network without one of its links, and the links are stored only in scrambled form. Don't put people's names, addresses or anything about individuals in it: it is built for stock levels, not people. It is new and experimental, so keep your own records too.</p>
  </div></section>
</div>"""
    out = page('Cybersyn · TIA Experiments', 'A planning network for co-ops, kitchens and mutual-aid groups: report stocks, get early warnings that escalate when nobody acts, and transfers worked out by linear programming. After Chile\'s Project Cybersyn.',
               '/experiments/cybersyn/', body, css=ABOUT_CSS + CY_CSS, script=False, active='Experiments',
               scripts=f'<script src="/assets/lp.js?v={_v("assets/lp.js")}" defer></script>\n<script type="module" src="/assets/cybersyn.js?v={_v("assets/cybersyn.js")}"></script>\n')
    d = ROOT / 'experiments' / 'cybersyn'
    d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(out, encoding='utf-8')
