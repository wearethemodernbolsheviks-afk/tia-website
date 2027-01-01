"""Atlas: borders through time (/atlas/borders/). Imported by build_archive.py."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

BD_CSS = """
.bd-pols { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 12px; }
.bd-pols button, .bd-tl button { padding: 7px 11px; border: 1px solid #333; background: #0B0B0C; color: #CFC6BD; font: 12px var(--mono); cursor: pointer; }
.bd-pols button[aria-pressed=true] { border-color: #FF2A2A; background: #1A0808; color: #FFFFFF; }
.bd { display: grid; grid-template-columns: 1fr 330px; border: 1px solid #262626; background: #05070A; }
@media (max-width: 940px) { .bd { grid-template-columns: 1fr; } }
.bd-stage { position: relative; height: min(68vh, 640px); min-height: 360px; touch-action: none; }
.bd-stage canvas { display: block; cursor: grab; }
.bd-zoom { position: absolute; top: 10px; left: 10px; display: flex; gap: 6px; }
.bd-zoom button { padding: 5px 9px; border: 1px solid #333; background: rgba(0,0,0,.7); color: #EDE6DC; font: 11px var(--mono); cursor: pointer; }
#bd-tip { position: absolute; z-index: 2; max-width: 230px; padding: 7px 9px; background: rgba(0,0,0,.88); border: 1px solid #3A3A3A; font: 12px/1.4 var(--mono); color: #CFC6BD; pointer-events: none; }
#bd-tip b { display: block; color: #FFFFFF; font-weight: 400; } #bd-tip span { display: block; } #bd-tip .up { color: #5CFFB0; } #bd-tip .dn { color: #F2C14E; }
.bd-side { border-left: 1px solid #262626; padding: 16px; max-height: min(68vh, 640px); overflow-y: auto; }
@media (max-width: 940px) { .bd-side { border-left: 0; border-top: 1px solid #262626; max-height: none; } }
.bd-y { margin: 0; font: 44px/1 var(--head); color: #FF2A2A; }
#bd-panel h2 { margin: 4px 0 6px; font: 600 20px/1.2 var(--serif); color: #FFFFFF; }
#bd-panel h3 { margin: 16px 0 6px; font: 11px var(--mono); letter-spacing: .1em; text-transform: uppercase; color: #A89C95; }
.bd-big { margin: 0 0 8px; font: 22px var(--mono); color: #EDE6DC; }
.bd-roles, .bd-l { list-style: none; margin: 0; padding: 0; }
.bd-roles li, .bd-l li { display: flex; justify-content: space-between; gap: 8px; padding: 4px 0; border-bottom: 1px solid #15181D; font: 13px var(--serif); color: #D9D2C9; }
.bd-roles b, .bd-l b { font: 12px var(--mono); font-weight: 400; color: #EDE6DC; white-space: nowrap; }
.bd-roles i { display: inline-block; width: 12px; height: 12px; margin-right: 8px; vertical-align: -1px; background: var(--c); }
.bd-roles i.r2, .bd-roles i.r3, .bd-roles i.r4 { background: repeating-linear-gradient(135deg, var(--c) 0 2px, transparent 2px 5px); outline: 1px solid var(--c); }
.bd-ch { margin: 0; font: 14px var(--mono); } .bd-ch .up { color: #5CFFB0; } .bd-ch .dn { color: #F2C14E; margin-left: 10px; }
.bd-k { margin: 10px 0 2px; font: 11px var(--mono); color: #8A7B75; }
.bd-n { font: 15px/1.5 var(--serif); color: #A89C95; }
.bd-chart { width: 100%; height: auto; } .bd-chart text { font: 8px var(--mono); fill: #6E6660; } .bd-chart text.on { fill: #FFFFFF; }
.bd-fix { margin-top: 14px; font: 13px/1.45 var(--serif); color: #A89C95; } .bd-fix summary { cursor: pointer; font: 11px var(--mono); color: #F2C14E; } .bd-fix ul { padding-left: 16px; }
.bd-tl { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin-top: 12px; }
.bd-tl #bd-play { border-color: #FF2A2A; color: #FFFFFF; }
.bd-tl [data-y] { opacity: .45; } .bd-tl [data-y].has { opacity: 1; }
.bd-tl [data-y][aria-current=true] { background: #FF2A2A; border-color: #FF2A2A; color: #000; }
.bd-key { display: flex; flex-wrap: wrap; gap: 6px 18px; margin-top: 10px; font: 12px var(--mono); color: #A89C95; }
.bd-key i { display: inline-block; width: 14px; height: 10px; margin-right: 6px; vertical-align: -1px; }
"""


def build_borders(page, dm, ABOUT_CSS, _v):
    body = f"""<div class="dk-main">
  <section class="dk-hero ab-wrap">
    <p class="dk-kick" style="color: #F2C14E">{dm('#F2C14E')}Atlas · Borders{dm('#F2C14E')}</p>
    <h1 class="dk-h1">Borders through time</h1>
    <p class="dk-lede">How far each state reached, snapshot by snapshot from 1700 to 2010: Russia and the USSR, China, France from the Revolution, the socialist states, the United States, the British Empire and more. Its own land, its colonies, what it occupied, and what it won and lost each time.</p>
    <p><a class="dk-btn" href="/atlas/#power-britain">See it on the globe</a></p>
  </section>
  <section class="dk-sec ab-wrap">
    <div class="bd-pols" id="bd-pols" role="group" aria-label="Choose a state"></div>
    <div class="bd">
      <div class="bd-stage"><canvas id="bd-cv" aria-label="World map of borders in the chosen year, with the chosen state highlighted"></canvas>
        <div class="bd-zoom"><button type="button" id="bd-fit">Fit to it</button><button type="button" id="bd-world">Whole world</button></div><div id="bd-tip" hidden></div></div>
      <div class="bd-side" id="bd-panel" aria-live="polite"></div>
    </div>
    <div class="bd-tl"><button type="button" id="bd-prev" aria-label="Earlier snapshot">←</button><button type="button" id="bd-play" aria-pressed="false">▶ Play</button><button type="button" id="bd-next" aria-label="Later snapshot">→</button><span id="bd-years" role="group" aria-label="Snapshot year"></span></div>
    <div class="bd-key"><span><i style="background:#FF2A2A"></i>The state itself</span><span><i style="background:repeating-linear-gradient(135deg,#B3261E 0 2px,transparent 2px 5px);outline:1px solid #B3261E"></i>Colonies and dependencies</span><span><i style="background:repeating-linear-gradient(135deg,#F2C14E 0 2px,transparent 2px 5px);outline:1px solid #F2C14E"></i>Occupied</span><span><i style="background:repeating-linear-gradient(135deg,#FF9F43 0 2px,transparent 2px 5px);outline:1px solid #FF9F43"></i>Client states</span><span><i style="border:2px solid #5CFFB0"></i>Gained since the last snapshot</span><span><i style="border:2px dashed #F2C14E"></i>Lost since</span></div>
    <p class="bd-warn" style="margin: 14px 0 0; font-family: var(--mono); font-size: 13px; line-height: 1.5; color: #F2C14E">Approximate. These are snapshots, not every year, from an open dataset its own author calls a work in progress: nothing survives between 1800 and 1815, so Napoleon's empire at its height is missing, and the Soviet annexations of 1939–40 first appear in 1945. <a href="#about-maps" style="color: inherit">More on the sources</a>.</p>
  </section>
  <section class="dk-sec ab-wrap" id="about-maps"><div class="ab-prose">
    <h2>About the maps</h2>
    <p>The borders come from historical-basemaps, an open dataset of world borders built by André Ourednik and volunteers. It has snapshots for particular years, not every year, so a lot can happen between two of them: the dataset has nothing between 1800 and 1815, for example, so Napoleon's empire at its height does not appear, and the Soviet annexations of 1939–40 first show up in 1945. Its author describes it as approximate and a work in progress.</p>
    <p>We follow each state through its changes of name and regime, and sort its land into the state itself, its colonies and dependencies, lands it occupied, and client states. Where the dataset is plainly wrong about who ruled a place, we have corrected it, and every correction is listed under that year. Areas are worked out on a grid of quarter-degree cells, so treat them as close estimates, and the gains and losses compare one snapshot with the one before, so a change may have happened in any year between the two. The dataset counts dominions such as Canada and Australia, and most colonies by 1960, as separate countries, which makes the British Empire look smaller than it was in those years.</p>
    <p class="pl-n">Borders: historical-basemaps, André Ourednik and contributors, licensed GPL-3.0; our simplified and corrected copy is under the same licence (<a href="/assets/borders/LICENSE.txt">licence note</a>). Map projection: Equal Earth.</p>
  </div></section>
</div>"""
    out = page('Borders through time · TIA Atlas', 'How far each state reached from 1700 to 2010: Russia and the USSR, China, revolutionary France, the socialist states, the United States, the British Empire and more, with what each gained and lost.',
               '/atlas/borders/', body, css=ABOUT_CSS + BD_CSS, script=False, active='Atlas', scripts=f'<script src="/assets/borders.js?v={_v("assets/borders.js")}" defer></script>\n')
    d = ROOT / 'atlas' / 'borders'
    d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(out, encoding='utf-8')
