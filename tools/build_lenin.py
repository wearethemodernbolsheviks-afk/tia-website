"""/archive/lenin/day-by-day/: everything Lenin dated, one line for each year and one column for each day of the year.
Data: content/lenin_days.json, written by tools/import_left.py. Script and style: assets/lenin-days.js and .css."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MON = 'January February March April May June July August September October November December'.split()


def build():
    import build_archive as B
    d = json.loads((ROOT / 'content/lenin_days.json').read_text(encoding='utf-8')); p = d['p']
    (ROOT / 'assets/lenin-days.json').write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    dated = sum(1 for x in p if x[2]); words = sum(x[4] for x in p); v = B._v
    months = ''.join(f'<option value="{i + 1}">{m}</option>' for i, m in enumerate(MON))
    body = f"""<div class="dk-main ld" data-lenin data-src="/assets/lenin-days.json?v={v('assets/lenin-days.json')}">
  <section class="dk-hero">
    <p class="crumbs"><a href="/archive/">Archive</a> / <a href="/archive/lenin/">Lenin</a></p>
    <h1 class="dk-h1">Lenin, day by day</h1>
    <p class="dk-lede">Pick a day and see what he was writing on it, in every year from 1893 to 1923. There are {len(p):,} pieces here and {dated:,} of them have an exact date. Not one day of the calendar is empty, and that includes 29 February.</p>
  </section>
  <div class="ld-pic"><canvas data-art tabindex="0" role="img" aria-label="Thirty-one lines, one for each year from 1893 to 1923. Every mark is something Lenin wrote, on the day he wrote it. Use the arrow keys to move the line, or the lists below."></canvas><div class="ld-tip" data-tip hidden></div></div>
  <form class="ld-ask" data-form><button type="button" data-step="-1" aria-label="The day before">←</button><select data-d aria-label="Day"></select><select data-m aria-label="Month">{months}</select><button type="button" data-step="1" aria-label="The day after">→</button><button type="button" data-today>Today</button>
    <label><input type="checkbox" data-l checked>Letters and telegrams too</label></form>
  <section class="ld-out"><h2 data-h aria-live="polite"></h2><div data-list></div></section>
  <section class="ld-notes">
    <h2>About the dates</h2>
    <p>They’re the ones the English Collected Works gives. Things written in Russia before February 1918 usually carry the old calendar, which ran 13 days behind (12 before 1900). Where the edition only knows the month, a piece isn’t on the picture. You’ll find it in <a href="/archive/lenin/">that year’s volume</a>.</p>
    <p>A longer mark means more words. 1896 is nearly blank because he spent it in prison in St. Petersburg. A few letters by Nadezhda Krupskaya are in here as well, since the edition prints them with his.</p>
  </section>
</div>
<script src="/assets/lenin-days.js?v={v('assets/lenin-days.js')}" defer></script>"""
    out = B.page('Lenin, day by day · Technical Invariance Authority', f'What Lenin wrote on any day of the year, from 1893 to 1923: {len(p):,} articles, speeches, letters and telegrams, each open in full.',
                 '/archive/lenin/day-by-day/', body, script=False, active='Archive', head=f'<link rel="stylesheet" href="/assets/lenin-days.css?v={v("assets/lenin-days.css")}">')
    f = ROOT / 'archive/lenin/day-by-day/index.html'; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(out, encoding='utf-8')
