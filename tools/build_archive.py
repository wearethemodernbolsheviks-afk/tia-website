#!/usr/bin/env python3
"""Build the TIA archive.

Reads  content/catalogue.json, content/texts/<id>.txt and the page templates
in tools/templates/, and writes the static archive into the site:

  archive/index.html                         index of Marxists, search, filters
  archive/<author>/index.html                one dossier page per thinker
  archive/<author>/<work>/index.html         reader page for each hosted text
  archive/<author>/<work>/<work>.txt         plain-text download
  archive/collections/<slug>/index.html      collection pages
  archive/catalogue.json                     search index (metadata)
  archive/text/<id>.json                     search index (full text, by paragraph)
  index.html                                 homepage, with archive links and search wired up
  sitemap.xml

Standard library only. Run from anywhere:  python3 tools/build_archive.py
"""
import html
import json
import re
import hashlib
import os
import math
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deco  # noqa: E402
import sheet  # noqa: E402
from deco import remap, sec_head, dm, TEND_C, GROUP_C, COL_C, GAME_C, RED, IVORY  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / 'content'
TPL = ROOT / 'tools' / 'templates'
SITE = 'https://invariancetech.info'

TENDENCY = {'PRECURSOR': 'precursor', 'FOUNDER': 'founders', 'SECOND INTERNATIONAL': 'second',
            'BOLSHEVIK': 'bolsheviks', 'SPARTACIST': 'spartacists', 'WESTERN MARXISM': 'western', 'COMMUNIST LEFT': 'left',
            'COUNCIL COMMUNISM': 'council', 'MARXISTISCHE GRUPPE': 'mg'}
CHIPS = [('all', 'ALL'), ('precursor', 'PRECURSOR'), ('founders', 'FOUNDERS'),
         ('second', 'SECOND INTERNATIONAL'), ('bolsheviks', 'BOLSHEVIKS'),
         ('spartacists', 'SPARTACISTS'), ('western', 'WESTERN MARXISM'), ('left', 'COMMUNIST LEFT'),
         ('council', 'COUNCIL COMMUNISM'), ('mg', 'MARXISTISCHE GRUPPE')]
DISPLAY = {'hegel': 'G. W. F. Hegel', 'marx': 'Karl Marx', 'engels': 'Friedrich Engels',
           'lassalle': 'Ferdinand Lassalle', 'lafargue': 'Paul Lafargue', 'kautsky': 'Karl Kautsky', 'plekhanov': 'G. V. Plekhanov', 'lenin': 'V. I. Lenin', 'trotsky': 'Leon Trotsky',
           'luxemburg': 'Rosa Luxemburg', 'liebknecht': 'Karl Liebknecht', 'bukharin': 'N. I. Bukharin', 'gramsci': 'Antonio Gramsci', 'bordiga': 'Amadeo Bordiga',
           'gegenstandpunkt': 'GegenStandpunkt', 'zetkin': 'Clara Zetkin', 'kollontai': 'Alexandra Kollontai',
           'gorter': 'Herman Gorter', 'pannekoek': 'Anton Pannekoek', 'mattick': 'Paul Mattick', 'hilferding': 'Rudolf Hilferding', 'damen': 'Onorato Damen', 'icp': 'Internationalist Communist Party'}


# Full-colour posters used as moving backgrounds (no duotone).
POSTER = {'hegel': 'p_hp_napoleon', 'marx': 'p_mon_marx_chemnitz', 'engels': 'p_mon_magnitogorsk',
          'lassalle': 'p_hp_marianne', 'lafargue': 'p_rom_romantics', 'kautsky': 'p_share_the_land', 'plekhanov': 'p_nine_days', 'lenin': 'p_mon_lenin_head', 'trotsky': 'p_raise_it_higher',
          'luxemburg': 'p_rom_romantics', 'liebknecht': 'p_rom_come_back', 'bukharin': 'p_mon_worker_kolkhoz', 'gramsci': 'p_mon_motherland_bw', 'bordiga': 'p_audit_no_country',
          'gegenstandpunkt': 'p_mon_towers', 'zetkin': 'p_hp_marianne', 'kollontai': 'p_mon_motherland_flags',
          'gorter': 'p_mon_moon', 'pannekoek': 'p_rom_five_year', 'mattick': 'p_mon_towers', 'hilferding': 'p_share_the_land', 'damen': 'p_raise_it_higher', 'icp': 'p_audit_no_country'}
AUTHOR_WALL = {
    'hegel': ['p_hp_marianne', 'p_hp_napoleon', 'p_mon_moon', 'p_mon_motherland_bw'],
    'marx': ['p_mon_magnitogorsk', 'p_mon_worker_kolkhoz', 'p_mon_motherland_bw', 'p_audit_no_country'],
    'engels': ['p_mon_marx_chemnitz', 'p_rom_five_year', 'p_mon_magnitogorsk', 'p_share_the_land'],
    'lassalle': ['p_hp_marianne', 'p_hp_napoleon', 'p_share_the_land', 'p_rom_romantics'],
    'kautsky': ['p_hp_marianne', 'p_share_the_land', 'p_rom_come_back', 'p_mon_worker_kolkhoz'],
    'lenin': ['p_nine_days', 'p_mon_motherland_flags', 'p_raise_it_higher', 'p_mon_moon'],
    'trotsky': ['p_mon_motherland_sunset', 'p_raise_it_higher', 'p_nine_days', 'p_mon_motherland_flags'],
    'luxemburg': ['p_rom_romantics', 'p_hp_marianne', 'p_rom_come_back', 'p_raise_it_higher'],
    'liebknecht': ['p_rom_come_back', 'p_raise_it_higher', 'p_hp_marianne', 'p_nine_days'],
    'bukharin': ['p_rom_five_year', 'p_mon_worker_kolkhoz', 'p_mon_towers', 'p_share_the_land'],
    'bordiga': ['p_audit_no_country', 'p_mon_towers', 'p_mon_motherland_sunset', 'p_mon_moon'],
}
COL_WALL = {
    'the-programme': ['p_audit_no_country', 'p_mon_marx_chemnitz', 'p_mon_lenin_head', 'p_raise_it_higher'],
    'marx-and-engels': ['p_mon_marx_chemnitz', 'p_mon_magnitogorsk', 'p_mon_worker_kolkhoz', 'p_hp_napoleon'],
    'second-international': ['p_share_the_land', 'p_hp_marianne', 'p_rom_come_back', 'p_mon_motherland_bw'],
    'lenin-and-october': ['p_mon_lenin_head', 'p_nine_days', 'p_raise_it_higher', 'p_mon_motherland_flags'],
    'the-german-left': ['p_rom_romantics', 'p_hp_marianne', 'p_raise_it_higher', 'p_rom_come_back'],
    'the-communist-left': ['p_audit_no_country', 'p_mon_towers', 'p_mon_moon', 'p_mon_motherland_sunset'],
}
# One poster per collection and one for the index; none is used twice.
COL_POSTER = {'the-programme': 'p_mon_motherland_bw', 'marx-and-engels': 'p_rom_five_year',
              'second-international': 'p_hp_marianne', 'lenin-and-october': 'p_nine_days',
              'the-german-left': 'p_mon_motherland_sunset', 'the-communist-left': 'p_mon_towers', 'collected-works': 'p_mon_magnitogorsk'}
INDEX_POSTER = 'p_mon_motherland_flags'


def wall(posters, opacity):
    """A slowly drifting wall of posters in four columns (two on phones)."""
    imgs = ', '.join(f"url('/assets/bgc/{p}.webp')" for p in posters)
    return (f'<div class="wall" aria-hidden="true" style="--o: {opacity}">'
            f'<div class="wall-in" style="background-image: {imgs}"></div></div>')


BGP_SIZES = json.loads((ROOT / 'assets' / 'bgp' / 'sizes.json').read_text(encoding='utf-8'))


def poster_ar(poster):
    w, h = BGP_SIZES.get(poster, (720, 900))
    return f'{w / h:.4f}'


def page_bg(poster):
    if not poster:
        return ''
    return (f'<div class="page-bg" aria-hidden="true" style="--ar: {poster_ar(poster)}; --p1: url(\'/assets/bgp/{poster}-1x.webp\'); '
            f'--p2: url(\'/assets/bgp/{poster}.webp\')"></div>\n')


def side_poster(poster):
    return f'<div class="side-poster" aria-hidden="true" style="background-image: url(\'/assets/bgp/{poster}.webp\')"></div>'


def esc(s):
    return html.escape(s, quote=False)


def attr(s):
    return html.escape(s, quote=True)


def year0(y):
    if re.search(r'\bBC\b', y):          # the Greeks and Romans: "c. 375 BC" sorts as -375
        m = re.search(r'\d{1,4}', y)
        return -int(m.group()) if m else 0
    m = re.search(r'\d{4}', y)
    return int(m.group()) if m else 0


def yfmt(y):
    return f'{-y} BC' if y < 0 else str(y)


def words(n):
    return f'{n:,}'


# ---------------------------------------------------------------- templates

ARCH_TPL = (TPL / 'archive_index.html').read_text(encoding='utf-8')
HOME_TPL = (TPL / 'home_index.html').read_text(encoding='utf-8')
NAV_EXTRA = '<a href="/dispatches/">DISPATCHES</a>'
ARCH_TPL = ARCH_TPL.replace('<a href="/#watch">WATCH</a>', NAV_EXTRA, 1)
SUBSTACK = 'https://technicalinvariance.substack.com'
DISPATCH_POSTER = 'p_rom_come_back'
DSP_CSS = """
.dsp-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 300px), 1fr)); gap: 22px; margin-top: 32px; }
.dsp-card { display: flex; flex-direction: column; background: #0F0A0B; border: 1px solid #3A2326; color: #F2ECE4; transition: border-color 200ms ease; }
.dsp-card:hover { border-color: #E8222A; color: #F2ECE4; }
.dsp-img { position: relative; aspect-ratio: 16 / 9; overflow: hidden; background-color: #090506; background-image: linear-gradient(rgba(242, 236, 228, 0.04) 1px, transparent 1px), linear-gradient(90deg, rgba(242, 236, 228, 0.04) 1px, transparent 1px); background-size: 24px 24px; border-bottom: 1px solid #3A2326; }
.dsp-img > img { width: 100%; height: 100%; object-fit: cover; }
.dsp-ph { display: flex; align-items: center; justify-content: center; width: 100%; height: 100%; }
.dsp-ph img { width: 76px; height: auto; opacity: 0.85; }
.dsp-no { position: absolute; left: 10px; top: 10px; padding: 3px 8px; background: rgba(9, 5, 6, 0.85); font-size: 11px; letter-spacing: 0.12em; color: #FF5A60; }
.dsp-bd { display: flex; flex-direction: column; gap: 8px; padding: 16px 18px 18px; flex: 1; }
.dsp-d { font-size: 12px; letter-spacing: 0.12em; color: #A89C95; }
.dsp-t { font-weight: 800; font-size: 20px; line-height: 1.25; }
.dsp-s { font-size: 15px; line-height: 1.5; color: #CFC4BC; }
.dsp-go { margin-top: auto; padding-top: 8px; font-size: 13px; letter-spacing: 0.12em; color: #FF5A60; }
.dsp-empty { grid-column: 1 / -1; padding: 26px; border: 1px dashed #3A2326; background: rgba(9, 5, 6, 0.75); }
.dsp-empty p { margin: 0 0 12px; color: #DCD2CA; }
.dsp-empty a { font-size: 14px; letter-spacing: 0.12em; color: #FF5A60; }
.dsp-wait { grid-column: 1 / -1; font-size: 13px; letter-spacing: 0.12em; color: #A89C95; }
.dsp-btn { display: inline-flex; align-items: center; gap: 10px; min-height: 48px; padding: 0 22px; background: #C81D25; color: #FFFFFF; font-family: Inter, sans-serif; font-weight: 800; }
.dsp-btn:hover { background: #E8222A; color: #FFFFFF; }
.dsp-btn.gh { background: transparent; border: 2px solid #F2ECE4; color: #F2ECE4; }
.dsp-btn.gh:hover { border-color: #FF5A60; color: #FF5A60; }
"""
ROOM_CSS = """
/* the household-terminal room: cream paper and red ink, as in Oppie's America and ALL POWER */
.room { --pi: #3A0A0D; --pd: #7A4A47; --pr: #CE121E; --pl: #E2C8C2; --pp: #FBF6F3; position: relative; color: var(--pi); background-color: #F4ECE6; background-image: linear-gradient(rgba(110, 8, 14, 0.055) 1px, transparent 1px), linear-gradient(90deg, rgba(110, 8, 14, 0.055) 1px, transparent 1px); background-size: 48px 48px; border-top: 3px solid #CE121E; border-bottom: 3px solid #CE121E; }
.room a { color: var(--pi); }
.room a:hover { color: var(--pr); }
.room .tag { border-color: var(--pr); color: var(--pr); background: var(--pp); }
.room .h2, .room h2 { color: var(--pi) !important; text-shadow: none !important; }
.room .src { color: var(--pd); }
.room .lede { color: #5A3431; }
.room .rbar { display: flex; justify-content: space-between; gap: 12px; margin: 0; padding: 7px 12px; background: var(--pr); color: #F6EEEA; font-size: 13px; letter-spacing: 0.14em; }
.room .dsp-card { background: var(--pp); border-color: var(--pl); color: var(--pi); box-shadow: 0 1px 0 rgba(58, 10, 13, 0.06); }
.room .dsp-card:hover { border-color: var(--pr); color: var(--pi); }
.room .dsp-img { background-color: #EADBD5; background-image: linear-gradient(rgba(110, 8, 14, 0.06) 1px, transparent 1px), linear-gradient(90deg, rgba(110, 8, 14, 0.06) 1px, transparent 1px); border-bottom-color: var(--pl); }
.room .dsp-no { background: var(--pr); color: #F6EEEA; }
.room .dsp-d { color: var(--pd); }
.room .dsp-s { color: #5A3431; }
.room .dsp-go { color: var(--pr); }
.room .dsp-empty { border-color: var(--pl); background: var(--pp); }
.room .dsp-empty p { color: var(--pi); }
.room .dsp-empty a, .room .dsp-wait { color: var(--pr); }
.room .dsp-btn { color: #FFFFFF; }
.room .dsp-btn:hover { background: #A80E18; color: #FFFFFF; }
.room .dsp-btn.gh { background: transparent; border-color: var(--pi); color: var(--pi); }
.room .dsp-btn.gh:hover { border-color: var(--pr); color: var(--pr); }
.room .btn-s { display: inline-flex; align-items: center; min-height: 48px; padding: 0 22px; border: 2px solid var(--pi); color: var(--pi); font-weight: 800; }
.room .btn-s:hover { border-color: var(--pr); color: var(--pr); }
.room .btn-p { display: inline-flex; align-items: center; min-height: 48px; padding: 0 22px; background: var(--pr); color: #FFFFFF; font-weight: 800; }
.room .btn-p:hover { background: #A80E18; color: #FFFFFF; }
"""

DSP_WAIT = deco.hex_loader('Loading dispatches from Substack')


# the archive script's address changes with its contents, so browsers never keep an old copy
ARCHIVE_JS_V = __import__('hashlib').sha1((ROOT / 'assets' / 'archive.js').read_bytes()).hexdigest()[:8]
(ROOT / 'assets' / 'deco.css').write_text(deco.CSS.lstrip(), encoding='utf-8')
(ROOT / 'assets' / 'pulsar.svg').write_text(deco.pulsar_static(), encoding='utf-8')


def _v(p):
    return hashlib.sha1((ROOT / p).read_bytes()).hexdigest()[:8]


DECO_CSS_V, READER_CSS_V, DECO_JS_V, READER_JS_V = _v('assets/deco.css'), _v('assets/reader.css'), _v('assets/deco.js'), _v('assets/tia-reader.js')
APP_JS_V = _v('assets/app.js')
STUDY_JS_V, STUDY_CSS_V = _v('assets/study.js'), _v('assets/study.css')
SUMMARIES = json.loads((ROOT / 'content' / 'summaries.json').read_text(encoding='utf-8'))
shutil.copy(ROOT / 'content' / 'glossary.json', ROOT / 'assets' / 'glossary.json')
shutil.copy(ROOT / 'content' / 'i18n.json', ROOT / 'assets' / 'i18n.json')
shutil.copy(ROOT / 'content' / 'journeys.json', ROOT / 'assets' / 'atlas_journeys.json')
BASE_CSS = re.search(r'<style>\n(.*?)</style>', ARCH_TPL, re.S).group(1)
OVERLAYS = re.search(r'(<div aria-hidden="true">\n  <div class="ov-lines">.*?\n</div>\n)', ARCH_TPL, re.S).group(1)
HEADER = re.search(r'(<header class="tbar">.*?</header>)', ARCH_TPL, re.S).group(1)
FOOTER = re.search(r'(<footer.*?</footer>)', ARCH_TPL, re.S).group(1)
TIMELINE = re.search(r'(<figure class="it-rv".*?</figure>)', ARCH_TPL, re.S).group(1)
FONTS = '<link rel="stylesheet" href="/assets/fonts/fonts.css?v=1">'

EXTRA_CSS = """
@media (max-width: 1500px) { .tbar .wrap > span.mn:last-child { display: none; } }
/* the whole poster, shown no bigger than the sharp 2x copy allows, set against the dark page on the right */
.page-bg { position: fixed; top: 0; right: 0; width: min(58vw, calc(100vh * var(--ar, 0.8)), 1440px); aspect-ratio: var(--ar, 0.8); max-height: 100vh; z-index: -1; pointer-events: none; background-image: var(--p1); background-image: image-set(var(--p1) 1x, var(--p2) 2x); background-size: cover; background-position: center top; -webkit-mask-image: linear-gradient(to right, transparent 0%, rgba(0, 0, 0, 0.55) 22%, #000 48%), linear-gradient(to bottom, #000 70%, transparent); mask-image: linear-gradient(to right, transparent 0%, rgba(0, 0, 0, 0.55) 22%, #000 48%), linear-gradient(to bottom, #000 70%, transparent); -webkit-mask-composite: source-in; mask-composite: intersect; }
.page-bg::after { content: ""; position: absolute; inset: 0; background: linear-gradient(to bottom, rgba(9, 5, 6, 0.25), rgba(9, 5, 6, 0.1) 40%, rgba(9, 5, 6, 0.55)); }
@media (max-width: 760px) { .page-bg { left: 0; width: 100%; max-height: none; -webkit-mask-image: linear-gradient(to bottom, #000 30%, transparent); mask-image: linear-gradient(to bottom, #000 30%, transparent); opacity: 0.5; } }
.wall { position: absolute; inset: 0; overflow: hidden; pointer-events: none; opacity: var(--o, 0.2); -webkit-mask-image: linear-gradient(to bottom, transparent, #000 10%, #000 90%, transparent); mask-image: linear-gradient(to bottom, transparent, #000 10%, #000 90%, transparent); }
.wall-in { position: absolute; left: 0; right: 0; top: -19.444vw; bottom: 0; background-repeat: repeat-y; background-size: 25% auto; background-position: 0 0, 33.333% 41%, 66.667% 17%, 100% 63%; animation: it-wall 150s linear infinite; }
@keyframes it-wall { from { transform: translateY(0); } to { transform: translateY(19.444vw); } }
@keyframes it-wall-m { from { transform: translateY(0); } to { transform: translateY(38.889vw); } }
.wall ~ .wrap, .side-poster ~ .wrap { position: relative; z-index: 1; }
.side-poster { position: absolute; top: 0; bottom: 0; right: 0; width: min(54%, 720px); background-size: cover; background-position: center top; opacity: 0.62; -webkit-mask-image: linear-gradient(to right, transparent, #000 62%); mask-image: linear-gradient(to right, transparent, #000 62%); pointer-events: none; }
.shade { text-shadow: 0 2px 18px rgba(9, 5, 6, 0.95), 0 0 2px rgba(9, 5, 6, 0.9); }
.dos-bg { position: absolute; inset: 0; background-size: cover; background-position: center; opacity: 0.22; transition: opacity 300ms ease; }
.dos:hover .dos-bg { opacity: 0.42; }
.dos-img img { position: relative; z-index: 1; }
@media (max-width: 760px) {
  .wall-in { top: -38.889vw; background-size: 50% auto; background-position: 0 0, 100% 45%, 0 0, 100% 45%; animation-name: it-wall-m; }
  .side-poster { width: 100%; opacity: 0.28; -webkit-mask-image: linear-gradient(to bottom, #000 30%, transparent); mask-image: linear-gradient(to bottom, #000 30%, transparent); }
}
@media (prefers-reduced-motion: reduce) { .wall-in, .side-poster { animation: none !important; } }
.dos[hidden] { display: none; }
.dos-body ul a { color: #DCD2CA; border-bottom: 1px dotted #4A2B2E; }
.dos-body ul a:hover { color: #FF5A60; border-bottom-color: #E8222A; }
.dos-body ul .h { color: #39D98A; font-size: 11px; letter-spacing: 0.12em; margin-left: 6px; }
.dos-body .cnt { margin: 6px 0 0; font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 12px; letter-spacing: 0.12em; color: #A89C95; }
.dos-body .cnt b { font-weight: 400; color: #39D98A; }
.dos h3 a { color: inherit; }
.crumbs { font-size: 13px; letter-spacing: 0.14em; color: #A89C95; }
.crumbs a { color: #A89C95; border-bottom: 1px solid #3A2326; }
.crumbs a:hover { color: #FF5A60; }
.sec-h { margin: 0; font-size: 18px; letter-spacing: 0.1em; border-bottom: 1px solid #3A2326; padding-bottom: 10px; }
.row.wk { align-items: flex-start; }
.row .y { flex: 0 0 auto; min-width: 92px; color: #FF5A60; }
.row .ti { min-width: 0; flex: 0 1 auto; color: #F2ECE4; }
.row .ti small { display: block; margin-top: 3px; font-family: Inter, system-ui, sans-serif; font-size: 14px; letter-spacing: 0; color: #A89C95; }
.row .by { flex: 0 0 auto; color: #A89C95; }
.row .st { flex: 0 0 auto; white-space: nowrap; }
.row .st.ok { color: #39D98A; }
.row .st.ln { color: #A89C95; }
.row .st.sn { color: #F5B83D; }
.soon-box { margin: 0 0 44px; padding: 18px 18px 8px; border: 1px solid #5A4520; background: rgba(40, 28, 8, 0.55); }
.soon-box .sec-h { color: #F5B83D; }
.soon-box .sec-h span { color: #CFC4BC; }
.soon-box > p.lede { margin: 0 0 10px; max-width: 760px; font-size: 16px; color: #ECE4DC; }
.soon-item { display: flex; gap: 16px; padding: 14px 0; border-top: 1px solid #5A4520; color: #F2ECE4; }
.soon-item .y { flex: 0 0 64px; font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 15px; color: #F5B83D; padding-top: 2px; }
.soon-item .t { min-width: 0; }
.soon-item b { display: block; font-family: 'JetBrains Mono', ui-monospace, monospace; font-weight: 400; font-size: 18px; line-height: 1.3; letter-spacing: 0.02em; }
.soon-item small { display: block; margin-top: 4px; font-size: 14px; line-height: 1.45; color: #B3A79F; }
.soon-item i { display: block; margin-top: 6px; font-style: normal; font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 12px; letter-spacing: 0.1em; color: #A89C95; }
.soon-item:hover b, .soon-item:hover i { color: #F5B83D; }
.row .st.wait { color: #E8A33A; }
.row.wk .ld { align-self: center; transform: none; }
a.row:hover .ti { color: #FF5A60; }
.note { margin: 0 0 32px; padding: 16px 18px; border: 1px solid #E8A33A; background: rgba(232, 163, 58, 0.07); font-size: 16px; color: #EADFCB; }
.note b { font-family: 'JetBrains Mono', ui-monospace, monospace; font-weight: 400; letter-spacing: 0.12em; color: #E8A33A; margin-right: 8px; }
.btn { display: inline-flex; align-items: center; min-height: 48px; padding: 0 18px; box-sizing: border-box; background: #C81D25; color: #FFFFFF; font-family: Inter, sans-serif; font-weight: 800; font-size: 16px; }
.btn:hover { background: #E8222A; color: #FFFFFF; }
.btn.gh { background: transparent; border: 1px solid #3A2326; color: #F2ECE4; font-family: 'JetBrains Mono', ui-monospace, monospace; font-weight: 400; font-size: 14px; letter-spacing: 0.1em; }
.btn.gh:hover { border-color: #E8222A; color: #FF5A60; }
.pn { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 12px; margin-top: 48px; padding-top: 18px; border-top: 1px solid #3A2326; font-size: 14px; letter-spacing: 0.12em; }
.pn a { color: #FF5A60; }
.stats { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 24px; }
.stats div { min-width: 120px; padding: 12px 14px; border: 1px solid #3A2326; background: rgba(9, 5, 6, 0.8); }
.stats b { display: block; font-family: Inter, sans-serif; font-weight: 900; font-size: 34px; line-height: 1; color: #F2ECE4; }
.stats span { display: block; margin-top: 6px; font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 12px; letter-spacing: 0.12em; color: #A89C95; }
.au-grid { display: grid; grid-template-columns: minmax(0, 380px) minmax(0, 1fr); gap: 40px; align-items: end; margin-top: 22px; }
.au-img { height: 440px; border: 1px solid #3A2326; }
@media (max-width: 860px) { .au-grid { grid-template-columns: 1fr; } .au-img { height: 340px; } }
#ar-results { scroll-margin-top: 90px; }
.res-box { padding: 18px; border: 1px solid #3A2326; background: rgba(9, 5, 6, 0.85); }
.res-head { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px; font-size: 14px; letter-spacing: 0.12em; color: #A89C95; }
.res-head b { font-weight: 400; color: #F2ECE4; }
.hit-list { list-style: none; margin: 0; padding: 0; }
.hit-list li { padding: 14px 0; border-bottom: 1px solid #241618; }
.hit-list .hw { font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 13px; letter-spacing: 0.1em; color: #A89C95; }
.hit-list .hw a { color: #FF5A60; }
.hit-list q { display: block; margin-top: 6px; quotes: none; font-family: Lora, Georgia, serif; font-size: 17px; line-height: 1.6; color: #DCD2CA; }
.hit-list q::before { content: "… "; color: #7A4246; }
.hit-list q::after { content: " …"; color: #7A4246; }
mark { background: rgba(232, 34, 42, 0.42); color: #FFFFFF; padding: 0 2px; }
.scan-bar { height: 2px; margin-top: 10px; background: #241618; overflow: hidden; }
.scan-bar i { display: block; height: 100%; width: 0; background: #E8222A; box-shadow: 0 0 8px rgba(232, 34, 42, 0.8); transition: width 160ms linear; }
"""

def page(title, desc, path, body, css='', ticker=None, current_label=None, foot_label=None, script=True, bg=None,
         active='Archive', reader=False, wrap=False, head='', scripts='', og=None):
    """Wrap body markup in the shared chrome: the frame, the header with its colour key, the footer."""
    body = sheet.with_more_plates(path, sheet.with_plate(path, sheet.with_figure(path, sheet.hero_meta(path, body))))
    canon = SITE + path
    links = f'<link rel="stylesheet" href="/assets/deco.css?v={DECO_CSS_V}">\n<link rel="stylesheet" href="/assets/study.css?v={STUDY_CSS_V}">\n<link rel="stylesheet" href="/assets/plx.css?v={_v('assets/plx.css')}">\n<link rel="stylesheet" href="/assets/cine.css?v={_v('assets/cine.css')}">\n<link rel="stylesheet" href="/assets/apoc.css?v={_v('assets/apoc.css')}">'
    if reader:
        links += f'\n<link rel="stylesheet" href="/assets/reader.css?v={READER_CSS_V}">'
    style = f'<style>\n{remap(css)}</style>\n' if css.strip() else ''
    js = f'<script src="/assets/archive.js?v={ARCHIVE_JS_V}" defer></script>\n' if script else ''
    js += f'<script src="/assets/music.js?v={_v("assets/music.js")}" defer></script>\n'
    js += f'<script src="/assets/cine.js?v={_v("assets/cine.js")}" defer></script>\n'
    js += f'<script src="/assets/apoc.js?v={_v("assets/apoc.js")}" defer></script>\n'
    js += f'<script src="/assets/deco.js?v={DECO_JS_V}" defer></script>\n<script src="/assets/app.js?v={APP_JS_V}" defer></script>\n' + scripts + f'<script src="/assets/study.js?v={STUDY_JS_V}" defer></script>\n<script src="/assets/extras.js?v={_v("assets/extras.js")}" defer></script>\n'
    main_cls = ' class="dk-main"' if wrap else ''
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{attr(desc)}">
<link rel="canonical" href="{canon}">
{f'<link rel="preload" as="image" href="{sheet._gr(sheet.HERO_MAP[path])}" fetchpriority="high">' if path in sheet.HERO_MAP else ''}
<meta name="theme-color" content="#000000">
<script>try{{var m=document.cookie.match(/(?:^|; )tia-ui=([^;]*)/),u=JSON.parse(localStorage.getItem('tia-ui')||(m?decodeURIComponent(m[1]):'{{}}')),qt=new URLSearchParams(location.search).get('theme');if(qt&&/^[a-z]{{2,12}}$/.test(qt)){{u.theme=qt;localStorage.setItem('tia-ui',JSON.stringify(u))}}var t=(!u.theme||u.theme==='dark')?'palantir':u.theme;if(t==='apocalypse'){{document.documentElement.setAttribute('data-apoc','');t='palantir'}}if(t!=='classic')document.documentElement.setAttribute('data-theme',t);if(u.font==='plain')document.documentElement.setAttribute('data-font','plain')}}catch(e){{}}try{{var qx=new URLSearchParams(location.search).get('plx');if(qx==='1'){{localStorage.setItem('tia-plx','1');localStorage.setItem('tia-plx-seen','1')}}else if(qx==='0')localStorage.setItem('tia-plx','0');if(localStorage.getItem('tia-plx')!=='0')document.documentElement.setAttribute('data-plx','');var ck=sessionStorage.getItem('tia-cut');if(ck&&!matchMedia('(prefers-reduced-motion: reduce)').matches){{sessionStorage.removeItem('tia-cut');var cj=JSON.parse(ck);document.documentElement.setAttribute('data-cut','');document.documentElement.style.setProperty('--cut','url('+cj.u+')');document.documentElement.style.setProperty('--cut-l',JSON.stringify(cj.l||''))}}}}catch(e){{}}</script>
<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon_32.png?v=3">
<link rel="icon" type="image/png" sizes="512x512" href="/assets/favicon_512.png?v=3">
<link rel="apple-touch-icon" href="/assets/favicon_180.png?v=3">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="alternate" type="application/rss+xml" title="TIA Archive: new texts" href="/feed.xml">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="TIA">
<meta name="apple-mobile-web-app-status-bar-style" content="black">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Technical Invariance Authority">
<meta property="og:title" content="{attr(title)}">
<meta property="og:description" content="{attr(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{SITE}{og or '/assets/og_tia_v2.png'}">
<link rel="alternate" type="application/rss+xml" title="TIA Dispatches" href="{SUBSTACK}/feed">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@Invariance_Tech">
{deco.FONTS}
{links}
{style}{head}</head>
<body>
<div class="cine-cut" aria-hidden="true"><b></b></div>
<a class="skip" href="#main">Skip to the content</a>
<div class="dk-page">
{NEWS[0]}{deco.header(active)}
<main id="main"{main_cls}>
{remap(body)}
</main>
{deco.footer()}
</div>
{js}</body>
</html>
"""


# ---------------------------------------------------------------- data

def load():
    cat = json.loads((CONTENT / 'catalogue.json').read_text(encoding='utf-8'))
    # author facts come from the dossier cards on the archive template
    facts = {}
    for i, m in enumerate(re.finditer(r'<article class="dos it-rv">(.*?)</article>', ARCH_TPL, re.S)):
        a = m.group(1)
        num, tg = re.search(r'<span>SUBJECT (\d+)</span><span class="tg">([^<]+)</span>', a).groups()
        img, alt = re.search(r'<img src="([^"]+)" alt="([^"]+)"', a).groups()
        slug = re.search(r'hex_(\w+)\.png', img).group(1)
        facts[slug] = {
            'num': num, 'tg': tg, 'tendency': TENDENCY[tg], 'img': img, 'alt': alt,
            'hex': re.search(r'<b>(HEX [\d,]+)</b>', a).group(1),
            'name': re.search(r'<h3>([^<]+)</h3>', a).group(1),
            'yr': re.search(r'<p class="yr">([^<]+)</p>', a).group(1),
            'role': re.search(r'<p class="role">([^<]+)</p>', a).group(1),
            'order': i,
        }
    authors = []
    works = {}
    for a in cat['authors']:
        f = facts[a['slug']]
        a.update(f)
        if not (ROOT / a['img'].lstrip('/')).exists():
            a['img'] = ''               # the portrait has not arrived yet
        a['img'] = lossless(a['img'])
        a['display'] = DISPLAY[a['slug']]
        a['short'] = 'ICP' if a['slug'] == 'icp' else DISPLAY.get(a['slug'], a['slug']).split()[-1].upper()
        a['nm'] = bool(a.get('filed'))     # a dossier filed among the non-Marxists (others.json group code)
        a['url'] = f"/archive/{a['slug']}/"
        a['works'].sort(key=lambda w: (year0(w['year']), w['title']))
        for w in a['works']:
            w['author'] = a['slug']
            w['authors'] = [a['slug']] + w.get('with', [])
            w.setdefault('cols', [])
            if w['kind'] == 'hosted':
                w['path'] = f"/archive/{a['slug']}/{w['slug']}/"
            works[w['id']] = w
        authors.append(a)
    authors.sort(key=lambda a: a['order'])
    byslug = {a['slug']: a for a in authors}
    cols = cat['collections']
    for c in cols:
        c['works'] = sorted([w for w in works.values() if c['slug'] in w['cols']],
                            key=lambda w: (year0(w['year']), w['title']))
        if not c.get('url') and c.get('status') != 'compiling':
            c['url'] = f"/archive/collections/{c['slug']}/"
    return authors, byslug, works, cols


def byline(w, byslug):
    names = [byslug[s]['display'] for s in w['authors']]
    return ' and '.join(names)


def work_href(w):
    return w['path'] if w['kind'] == 'hosted' else w['url']


def work_link_attrs(w):
    if w['kind'] == 'hosted':
        return f'href="{w["path"]}"'
    return f'href="{attr(w["url"])}" target="_blank" rel="noopener"'


# ---------------------------------------------------------------- text parsing

CHAP = re.compile(r'^(CHAPTER|PART|BOOK|SECTION|APPENDIX|LECTURE|LETTER|KAPITEL|TEIL)\b|^[IVXLC]+\.?(\s|$)|^\d{1,2}\.\s+[A-Z]|^§', re.I)
TOCLINE = re.compile(r'\S\s{3,}(\d+|[ivxlc]+)\s*$', re.I)
BOXLINE = re.compile(r'^\s*\+-+\+\s*$')
CONTENTS_RE = re.compile(r'^(TABLE OF )?CONTENTS\.?$|^INHALT', re.I)
SUBHEAD = re.compile(r'^[A-H]\.\s+[A-Z][A-Za-z ,\'-]{2,44}$')
SIGWORDS = re.compile(r'\b(THE|OF|AND|IN|ON|TO|A|AN|FOR|BY|AT|DIE|DER|DAS|UND)\b')


def norm_cap(s):
    return re.sub(r'[^A-Z0-9 ]', '', s.upper().replace('_', '')).strip()


def is_caps(s):
    letters = [c for c in s if c.isalpha()]
    return len(letters) >= 1 and not any(c.islower() for c in letters)


def inline(s, lang):
    s = esc(s)
    s = re.sub(r'(?<![\w])_(?=\S)(.+?)(?<=\S)_(?![\w])', r'<em>\1</em>', s, flags=re.S)
    if lang == 'en':
        s = s.replace('--', '—')
    else:
        s = s.replace(' -- ', ' – ').replace('--', '–')
    s = re.sub(r'(https://www\.marxists\.org/[\w./%-]+[\w/])', r'<a href="\1" rel="noopener">\1</a>', s)
    # pictures of formulas and tables that a text keeps in content/texts/img/<id>/
    s = re.sub(r'\[\[IMG:([\w.-]+)(?:\|([^\]]*))?\]\]',
               lambda m: f'<a class="tx-img" href="img/{m.group(1)}" target="_blank" rel="noopener"><img src="img/{m.group(1)}" '
                         f'alt="{(m.group(2) or "").replace(chr(34), "&quot;")}" loading="lazy"></a>', s)
    # a pair of symbols set one above the other after a brace, as in M—C{L over Pm}
    s = re.sub(r'\{\{([^|{}]{1,12})\|([^|{}]{1,12})\}\}', r'<span class="stk"><span>\1</span><span>\2</span></span>', s)
    return s


def plain(s, lang):
    s = re.sub(r'\[\[IMG:[^\]]*\]\]', ' ', s)
    s = re.sub(r'\{\{([^|{}]{1,12})\|([^|{}]{1,12})\}\}', r'{\1/\2}', s)
    s = re.sub(r'(?<![\w])_(?=\S)(.+?)(?<=\S)_(?![\w])', r'\1', s, flags=re.S)
    s = s.replace('--', '—' if lang == 'en' else '–')
    return re.sub(r'\s+', ' ', s).strip()


def prep(text, lang):
    """Small per-text fixes before parsing."""
    blocks = re.split(r'\n[ \t]*\n', text.strip('\n'))
    if blocks and blocks[0].startswith('Anmerkungen zur Transkription'):
        blocks.pop(0)
        while blocks and re.search(r'Druckfehler|Fraktur|gesperrt|Antiqua|Rechtschreib|Schreibvarianten', blocks[0]):
            blocks.pop(0)
    text = '\n\n'.join(blocks)
    if lang == 'de':
        text = re.sub(r'#([^#\n]{1,60})#', r'\1', text)
    return text


def parse(text, lang):
    items = []
    front = True          # title page and front matter, before the first real paragraph
    for b in re.split(r'\n[ \t]*\n', text):
        if items and items[-1][0] in ('p', 'q') and len(items[-1][1]) >= 200:
            front = False
        if not b.strip():
            continue
        lines = b.rstrip().split('\n')
        while lines and not lines[0].strip():
            lines.pop(0)
        st = [l.strip() for l in lines]
        one = ' '.join(x for x in st if x)
        if re.fullmatch(r'[\s*.·]+', b):
            items.append(('hr', None))
            continue
        if BOXLINE.match(lines[0]):
            inner = [l.strip().strip('|').strip() for l in lines if not BOXLINE.match(l)]
            paras = [p for p in re.split(r'\n{2,}', '\n'.join(inner)) if p.strip()]
            items.append(('tn', [' '.join(p.split()) for p in paras]))
            continue
        if len(lines) == 1:
            if TOCLINE.search(lines[0]):
                items.append(('pre', lines[0].rstrip()))
            elif re.fullmatch(r'\s{20,}[A-Z]\.(?: [A-Z]\.)+', lines[0]):
                items.append(('sig', one))     # a signature of initials, set to the right
            elif re.match(r'\[\d+\] ', one):
                items.append(('p', one))       # a note, even when it is short and in capitals
            elif (len(one) <= 80 or (len(one) <= 170 and CHAP.match(one.replace('_', '')))) and is_caps(one.replace('_', '')):
                items.append(('cand', one))
            elif len(lines[0]) - len(lines[0].lstrip()) >= 20 and len(one) < 60:
                items.append(('sig', one))
            elif front and len(one) < 100:
                items.append(('ctr', one))
            else:
                items.append(('p', one))
            continue
        if all(x.startswith('| ') or x == '|' for x in st if x):
            # lines marked "| " keep their breaks (formulas, schemes, lists set line by line)
            ind = [len(l) - len(l.lstrip()) for l in lines if l.strip()]
            items.append(('qlines' if min(ind) >= 2 else 'lines', '\n'.join(x[2:] for x in st if x)))
            continue
        tabular = sum(1 for l in lines if TOCLINE.search(l) or re.search(r'\S {3,}\S', l.strip()))
        if tabular >= max(2, len(lines) // 2):
            items.append(('pre', '\n'.join(l.rstrip() for l in lines)))
            continue
        ind = [len(l) - len(l.lstrip()) for l in lines if l.strip()]
        maxlen = max(len(x) for x in st)
        if min(ind) >= 6 and maxlen < 64:
            items.append(('ctr', '\n'.join(st)))
            continue
        quoted = min(ind) >= 2
        if front and maxlen < 64:
            items.append(('ctr', '\n'.join(st)))
            continue
        if maxlen < 52:
            items.append(('qlines' if quoted else 'lines', '\n'.join(st)))
            continue
        items.append(('q' if quoted else 'p', one))

    out = []
    i = 0
    prev_prose = False
    contents = False      # inside the book's own table of contents
    seen_prose = False
    title_page = set()    # caps lines from the title page, repeated later above chapter one
    while i < len(items):
        k, v = items[i]
        if k != 'cand':
            if k == 'p' and len(v) >= 200:
                contents = False
            if k in ('p', 'q') and len(v) >= 200:
                seen_prose = True
            if k == 'p' and SUBHEAD.match(v) and i + 1 < len(items) and items[i + 1][0] in ('p', 'q') and not contents:
                out.append(('h3', v))
            else:
                out.append(items[i])
            prev_prose = k in ('p', 'q')
            i += 1
            continue
        run = []
        while i < len(items) and items[i][0] == 'cand':
            run.append(items[i][1])
            i += 1
        nxt = items[i] if i < len(items) else None
        prose_next = nxt is not None and nxt[0] in ('p', 'q') and len(nxt[1]) >= 60
        if not seen_prose and not prose_next:
            title_page.update(norm_cap(x) for x in run)
        if CONTENTS_RE.match(run[0].replace('_', '')):
            contents = True
        # a short name ending in a full stop right after prose is a signature, not a heading
        while prev_prose and len(run) > 1 and len(run[0]) <= 30 and run[0].endswith('.') \
                and not CHAP.match(run[0]) and not SIGWORDS.search(run[0]):
            out.append(('sig', run.pop(0)))
        lead = []
        while len(run) > 1 and (run[0].startswith(('BY ', '"', '\u201c')) or (seen_prose and norm_cap(run[0]) in title_page)):
            lead.append(run.pop(0))
        for x in lead:
            out.append(('cap', x))
        chap = any(CHAP.match(x.replace('_', '')) for x in run)
        heading = (prose_next or (chap and not contents)) and not all(x.endswith(':') for x in run) \
            and len(run) <= 4 and not run[0].startswith(('"', '\u201c'))
        if (contents and not prose_next) or CONTENTS_RE.match(run[0].replace('_', '')):
            heading = False
        if heading:
            contents = False
            out.append(('h', run))
        else:
            for x in run:
                out.append(('cap', x))
        prev_prose = False
    return out


NOTE_RE = re.compile(r'^\[(\d{1,3})\] ')
REF_RE = re.compile(r'\[(\d{1,3})\]')


def link_notes(items, lang):
    """Pair each note marker [n] in the text with the next note block that starts "[n] ", as Wikipedia does:
    the marker becomes a superscript link to the note, and the note's own [n] links back to the first marker.
    Numbering may restart chapter by chapter, so a marker always goes to the nearest note of that number after it."""
    notes = {}                      # number -> item indices of note blocks, in order
    for i, (k, v) in enumerate(items):
        if k == 'p' and NOTE_RE.match(v):
            notes.setdefault(NOTE_RE.match(v).group(1), []).append(i)
    refs = {}                       # item index -> list of (number, target item index)
    back = {}                       # note item index -> id of the first marker that points to it
    for i, (k, v) in enumerate(items):
        if k in ('pre', 'hr', 'tn') or not isinstance(v, (str, list)):
            continue
        text = ' '.join(v) if isinstance(v, list) else v
        if k == 'p' and NOTE_RE.match(text):
            continue                # inside a note, leave other numbers alone
        found = []
        for m in REF_RE.finditer(text):
            t = next((j for j in notes.get(m.group(1), []) if j > i), None)
            found.append((m.group(1), t))
        if any(t is not None for _, t in found):
            refs[i] = found
    return notes, refs, back


def render_text(items, lang):
    parts, toc, index = [], [], []
    notes, refs, back = link_notes(items, lang)
    pid_of, n = {}, 0
    for i, (k, v) in enumerate(items):
        if k != 'hr':
            n += 1
            pid_of[i] = f'p{n}'
    note_tip = {i: plain(items[i][1], lang)[len(NOTE_RE.match(items[i][1]).group(0)):] for js in notes.values() for i in js}

    def sup(i, html_):
        """Turn this item's markers into superscript links, in order."""
        if i not in refs:
            return html_
        it = iter(refs[i])
        count = [0]

        def one(m):
            try:
                num, t = next(it)
            except StopIteration:
                return m.group(0)
            if t is None or num != m.group(1):
                return m.group(0)
            count[0] += 1
            rid = f'r{pid_of[i][1:]}-{count[0]}'
            back.setdefault(t, rid)
            tip = note_tip[t]
            tip = tip if len(tip) <= 300 else tip[:297].rsplit(' ', 1)[0] + '…'
            return f'<sup class="fr" id="{rid}"><a href="#{pid_of[t]}" title="{attr(tip)}">[{num}]</a></sup>'
        return REF_RE.sub(one, html_)

    rendered = {}
    for i, (k, v) in enumerate(items):
        if k == 'h':
            rendered[i] = sup(i, '<br>'.join(inline(x, lang) for x in v))
        elif k in ('pre', 'hr', 'tn'):
            continue
        else:
            rendered[i] = sup(i, inline(v, lang))
    roman = False                    # once chapters are numbered I, II, III, headings numbered 1., 2. are their sections
    for i, (k, v) in enumerate(items):
        if k == 'hr':
            parts.append('<hr>')
            continue
        pid = pid_of[i]
        n = int(pid[1:])
        if k == 'h' and re.match(r'[IVXLC]+\.\s', plain(v[0], lang)):
            roman = True
        elif k == 'h' and roman and len(v) == 1 and re.match(r'\d{1,2}\.\s', plain(v[0], lang)):
            k = 'h3'
            v = v[0]
        if k == 'h':
            label = ' · '.join(plain(x, lang).rstrip('.') for x in v)
            parts.append(f'<h2 id="{pid}">{rendered[i]}</h2>')
            toc.append((pid, re.sub(r'\s*\[\d{1,3}\]', '', label)))
            index.append([n, label])
        elif k == 'h3':
            parts.append(f'<h3 id="{pid}">{rendered[i]}</h3>')
            toc.append((pid, '  ' + plain(v, lang)))
            index.append([n, plain(v, lang)])
        elif k == 'tn':
            parts.append(f'<div id="{pid}" class="tn">' + ''.join(f'<p style="margin: 0 0 6px">{inline(p, lang)}</p>' for p in v) + '</div>')
            index.append([n, plain(' '.join(v), lang)])
        elif k == 'pre':
            parts.append(f'<pre id="{pid}">{esc(v)}</pre>')
            index.append([n, plain(v, lang)])
        else:
            cls = {'cap': 'cap', 'sig': 'sig', 'lines': 'lb', 'qlines': 'lb q', 'ctr': 'ctr', 'q': 'q'}.get(k, '')
            body = rendered[i]
            if k == 'p' and re.match(r'^(\[\d+\]|\[[A-Z]\]|FOOTNOTE|Footnote|\d+\.\s*\()', v):
                cls = 'fn'
                if i in back:
                    # the note's own number links back to the place in the text that cites it
                    body = re.sub(r'^\[(\d{1,3})\]', lambda m: f'<a class="fb" href="#{back[i]}" title="Back to the text">[{m.group(1)}]</a>', body, count=1)
            c = f' class="{cls}"' if cls else ''
            parts.append(f'<p id="{pid}"{c}>{body}</p>')
            index.append([n, plain(v, lang)])
    return '\n'.join(parts), toc, index, parts

# ---------------------------------------------------------------- page parts

def lossless(img):
    """The same portrait, pixel for pixel, as lossless WebP (about half the size of the PNG)."""
    m = re.fullmatch(r'/assets/hex_([\w-]+)\.png', img or '')
    return f'/assets/hexl/{m.group(1)}.webp' if m and (ROOT / 'assets' / 'hexl' / f'{m.group(1)}.webp').exists() else img


def bust_img(a, alt='', big=False):
    if a.get('img'):
        src = a['img']
        m = re.fullmatch(r'/assets/hexl/([\w-]+)\.webp', src)
        if m and not big and (ROOT / 'assets' / 'hexl' / 'sm' / f'{m.group(1)}.webp').exists():
            src = f'/assets/hexl/sm/{m.group(1)}.webp'   # lists show the portrait small; the full size is for the writer's own page
        return f'<img src="{src}" alt="{attr(alt)}" loading="lazy" decoding="async">'
    return ('<span class="mn" style="align-self: center; padding: 0 10px; text-align: center; font-size: 12px; '
            'letter-spacing: 0.14em; color: #6E5A55">NO PORTRAIT ON FILE</span>')


COVER_V = 3
OG_V = 2
_AF = {}


def archivo(size, wght=700, wdth=100):
    """Archivo, the site's heading face, at a given weight and width (it is a variable font)."""
    k = (size, wght, wdth)
    if k not in _AF:
        from PIL import ImageFont
        f = ImageFont.truetype(str(Path(__file__).resolve().parent / 'fonts' / 'Archivo-VF.ttf'), size)
        f.set_variation_by_axes([wght, wdth])
        _AF[k] = f
    return _AF[k]


def fit_lines(d, text, sizes, width, maxl, font):
    """Break text into lines at the largest size that fits in maxl lines of the given width."""
    for size in sizes:
        f = font(size)
        lines, cur = [], ''
        for word in text.split():
            tt = (cur + ' ' + word).strip()
            if d.textlength(tt, font=f) > width and cur:
                lines.append(cur); cur = word
            else:
                cur = tt
        lines.append(cur)
        if len(lines) <= maxl and all(d.textlength(l, font=f) <= width for l in lines):
            break
    return size, f, lines[:maxl]


def cover_url(wid, title, who, year, c, bust=''):
    """A book cover for a work, drawn once into assets/covers/<id>.webp: the title, the author, the year,
    the tendency colour, the pulsar map and the author's hexagon bust. Delete the file (or raise COVER_V) to redraw."""
    key = hashlib.md5(f'{title}|{who}|{year}|{c}|{bust}|{COVER_V}'.encode()).hexdigest()[:8]
    out = ROOT / 'assets' / 'covers' / f'{wid}.webp'
    stamp = out.with_suffix('.v')
    if not out.exists() or not stamp.exists() or stamp.read_text() != key:
        from PIL import Image, ImageDraw
        W, H = 480, 720
        col = tuple(int(c.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)) if re.match(r'^#[0-9A-Fa-f]{6}$', c) else (255, 42, 42)
        im = Image.new('RGB', (W, H), (0, 0, 0))
        # a soft glow of the tendency colour behind the bust
        glow = Image.new('L', (W, H), 0)
        gd = ImageDraw.Draw(glow)
        cx, cy = W / 2, H * 0.70
        for r in range(220, 0, -4):
            gd.ellipse((cx - r, cy - r, cx + r, cy + r), fill=int(46 * (1 - r / 220) ** 1.6))
        im.paste(Image.new('RGB', (W, H), col), (0, 0), glow)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        for ang, ln, bits in deco.PULSAR_LINES:
            ln = 90 + ln * 0.62
            a_ = math.radians(ang)
            x1, y1 = cx + math.cos(a_) * ln, cy - math.sin(a_) * ln
            d.line((cx, cy, x1, y1), fill=col + (80,), width=1)
            d.ellipse((x1 - 2.5, y1 - 2.5, x1 + 2.5, y1 + 2.5), fill=col + (170,))
        im.paste(lay, (0, 0), lay)
        if bust and (ROOT / bust.lstrip('/')).exists():
            b = Image.open(ROOT / bust.lstrip('/')).convert('RGBA')
            bh = 300
            b = b.resize((int(b.width * bh / b.height), bh), Image.LANCZOS)
            if b.width > 360:
                b = b.resize((360, int(b.height * 360 / b.width)), Image.LANCZOS)
            im.paste(b, (int((W - b.width) / 2), H - 62 - b.height), b)
        d = ImageDraw.Draw(im)
        for w_, y_ in ((170, H - 56), (240, H - 46)):
            d.rectangle((W / 2 - w_ / 2, y_, W / 2 + w_ / 2, y_ + 4), fill=col)
        d.rectangle((0, 0, W, 6), fill=col)
        lab = archivo(16, 600, 100)
        d.text((36, 34), 'TIA Archive', font=lab, fill=col)
        yr = str(year)
        d.text((W - 36 - d.textlength(yr, font=lab), 34), yr, font=lab, fill=(170, 160, 152))
        d.line((36, 64, W - 36, 64), fill=(48, 48, 48), width=1)
        size, f, lines = fit_lines(d, title, (64, 58, 52, 46, 41, 36, 32, 28), W - 72, 5, lambda n: archivo(n, 800, 72))
        y = 80
        for l in lines:
            d.text((34, y), l, font=f, fill=(255, 255, 255)); y += int(size * 0.98)
        d.text((36, y + 12), who, font=archivo(22, 500, 100), fill=(200, 190, 182))
        out.parent.mkdir(exist_ok=True)
        im.save(out, 'WEBP', quality=80, method=6)
        stamp.write_text(key)
    return f'/assets/covers/{wid}.webp?v={key}'


def work_cover(w, byslug):
    a = byslug.get(w['author'], {})
    who = ' and '.join(byslug[s]['display'] for s in w.get('authors', [w['author']]) if s in byslug) or a.get('display', '')
    return cover_url(w['id'], w['title'], who, str(w['year']).split('–')[0][:4], colour_of(w['author'], byslug), a.get('img', ''))


def dossier_card(a, i):
    hosted = [w for w in a['works'] if w['kind'] == 'hosted']
    key = [w for w in a['works'] if w.get('key')][:4]
    lis = []
    for w in key:
        mark = '<span class="h">TXT</span>' if w['kind'] == 'hosted' else ''
        lis.append(f'<li><a {work_link_attrs(w)}>{esc(w["title"])}</a> ({esc(w["year"])}){mark}</li>')
    c = TEND_C.get(a['tendency'], RED)
    return f"""      <article class="dos" id="{a['slug']}" data-t="{a['tendency']}" style="--c: {c}">
        <div class="dos-top"><span>No. {a['num']}</span><span class="tg">{a['tg']}</span></div>
        <a href="{a['url']}" class="dos-img" tabindex="-1" aria-hidden="true">{bust_img(a)}<span class="dk-plinth"></span></a>
        <div class="dos-body">
          <h3><a href="{a['url']}">{a['name']}</a></h3>
          <p class="yr">{a['yr']}</p>
          <p class="role">{a['role']}</p>
          <ul>{''.join(lis)}</ul>
          <p class="cnt">{f'<b>{len(hosted)} FULL TEXT{"S" if len(hosted) != 1 else ""}</b>' if hosted else ('LINKED WORKS' if a.get('links_only') else 'NO FULL TEXTS YET')} {f' · <a href="{a["url"]}works/" style="color: inherit">{len(a["bib"]):,} ITEMS FILED</a>' if a.get('bib') else ''}</p>
          <a href="{a['url']}" class="open">Open the dossier →</a>
        </div>
      </article>"""


MONTH_NAMES = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
               'November', 'December']
# what readers are told about works whose full texts open on a set day
SOON_NOTE = {'2027-01-01': "Ernest Untermann's English translations pass into the public domain on New Year's Day 2027, "
                           "seventy years after his death. The full texts open here that morning; until then each link "
                           "opens the Marxists Internet Archive's edition."}


def soon_label(d, short=False):
    y, m, day = (int(x) for x in d.split('-'))
    return f'{day} {MONTH_NAMES[m - 1][:3].upper()} {y}' if short else f'{day} {MONTH_NAMES[m - 1]} {y}'


def soon_item(w, byslug, me):
    bits = [esc(w['subtitle'])] if w.get('subtitle') else []
    others = [s for s in w['authors'] if s != me]
    if others:
        bits.append('With ' + ' and '.join(byslug[s]['display'] for s in others))
    if w.get('soon_ed'):
        bits.append(esc(w['soon_ed']))
    return (f'<a class="soon-item" {work_link_attrs(w)}><span class="y">{esc(w["year"])}</span>'
            f'<span class="t"><b>{esc(w["title"])}</b><small>{" · ".join(bits)}</small>'
            f'<i>READ IT AT MIA UNTIL THEN ↗</i></span></a>')


def work_row(w, byslug, show_author=False, me=None):
    title = esc(w['title'])
    small = []
    if w.get('subtitle'):
        small.append(esc(w['subtitle']))
    others = [s for s in w['authors'] if s != me]
    if me and me not in w['authors']:
        # filed under someone else and listed here because it answers this author (Marx's Critique on Lassalle's page)
        small.append('By ' + ' and '.join(byslug[s]['display'] for s in w['authors']))
    elif me and others:
        small.append('With ' + ' and '.join(byslug[s]['display'] for s in others))
    sm = f'<small>{" · ".join(small)}</small>' if small else ''
    by = f'<span class="by">{" + ".join(byslug[s]["short"] for s in w["authors"])}</span>' if show_author else ''
    if w.get('soon') and w['kind'] != 'hosted':
        small.append(f'Full text here from {soon_label(w["soon"])}')
        sm = f'<small>{" · ".join(small)}</small>'
    st = ('<span class="st sn">[SOON]</span>' if w.get('soon') and w['kind'] != 'hosted' else
          '<span class="st ok">[READ →]</span>' if w['kind'] == 'hosted' else
          '<span class="st ln">[MIA ↗]</span>' if 'marxists.org' in w.get('url', '') else '<span class="st ln">[LINK ↗]</span>')
    c = colour_of(w['authors'][0], byslug)
    return (f'<a {work_link_attrs(w)} class="row wk" style="--c: {c}"><img class="cv" src="{work_cover(w, byslug)}" alt="" width="36" height="54" loading="lazy" decoding="async"><span class="y">{esc(w["year"])}</span>'
            f'<span class="ti">{title}{sm}</span><span class="ld"></span>{by}{st}</a>')


def collection_row(c):
    n = len(c['works'])
    cc = COL_C.get(c['slug'], RED)
    sw = f'<span class="sw" aria-hidden="true" style="background: {deco.col_swatch(c["slug"])}"></span>'
    rn = deco.ROMAN[int(c['code'].split('-')[1]) - 1]
    lead = f'{sw}<span class="y" style="min-width: 44px">{rn}</span><span class="ti">{c["title"]}</span><span class="ld"></span><span>{c["span"]}</span>'
    if c.get('status') == 'compiling':
        return f'<div class="row col" style="--c: {cc}">{lead}<span class="st wait">[IN PREPARATION]</span></div>'
    ext = c['url'].startswith('http')
    tgt = ' target="_blank" rel="noopener"' if ext else ''
    label = '[YOUTUBE ↗]' if ext else f'[{n} WORKS]'
    return f'<a href="{c["url"]}"{tgt} class="row col" style="--c: {cc}">{lead}<span class="st" style="color: {cc}">{label}</span></a>'


def crumbs(*items):
    out = []
    for label, href in items:
        out.append(f'<a href="{href}">{esc(label)}</a>' if href else f'<span style="color: #F2ECE4">{esc(label)}</span>')
    return '<nav class="crumbs mn" aria-label="Breadcrumb">' + ' / '.join(out) + '</nav>'


# ---------------------------------------------------------------- builders

CC_BY_SA = 'https://creativecommons.org/licenses/by-sa/4.0/'


def rights_html(w):
    if w.get('rights') == 'cc-by-sa':
        many = 'short-writings' in w['id']
        return (f'{"The originals are" if many else "The original is"} in the public domain. '
                f'{"The translations were" if many else "The translation was"} made for the Marxists Internet Archive, '
                'which publishes its volunteers\' work under a Creative Commons Attribution-ShareAlike licence. '
                f'This edition (reformatted, a few slips corrected) is shared under <a href="{CC_BY_SA}" rel="license noopener">CC BY-SA 4.0</a>. '
                f'Source: <a href="{attr(w["source"])}" rel="noopener">marxists.org</a>.')
    return 'Public domain.'


def rights_txt(w):
    if w.get('rights') == 'cc-by-sa':
        return ('Original in the public domain. Translation made for the Marxists Internet Archive (marxists.org), '
                'CC BY-SA. This edition (reformatted, a few slips corrected): CC BY-SA 4.0, ' + CC_BY_SA + '\n'
                'Source: ' + w['source'] + '\nPrepared for the TIA archive: ' + SITE + w['path'])
    return 'Public domain. Prepared for the TIA archive: ' + SITE + w['path']


IMPRINT_RE = re.compile(r'TAUSEND|THOUSAND|\bCENTS\b|\bPRICE\b|VERLAG|PRINTED|COPYRIGHT|LIBRARY,? VOL', re.I)
PUBNOTE_RE = re.compile(r"^(publishers?['’]?s?|editor['’]?s and publishers?['’]?)\s+(note|preface|announcement)\b|^advertisement\b", re.I)
FRONT_KEEP = re.compile(r'^(preface|introduction|foreword|contents|table of contents|author|to the reader|dedication)', re.I)


def trim_front(items, wid=''):
    """Cut the publisher's front matter from the start of a book: price, title page, imprint, printer, transcriber's box,
    and a publisher's note, so the reader opens on the book itself (its preface, introduction or first chapter)."""
    def txt(v):
        return ' '.join(v) if isinstance(v, list) else str(v)
    start = 0
    for j, (k, v) in enumerate(items):
        if k == 'h' and IMPRINT_RE.search(txt(v)):
            continue
        if k == 'h' or (k in ('p', 'q') and len(txt(v)) >= 140):
            start = j
            break
    else:
        return items
    # the author's own dedication, and a dated place line ("Moscow, August 20, 1918."), are part of the book
    keep = [('ctr', txt(v)) for k, v in items[:start] if k in ('cap', 'ctr', 'sig') and
            (re.match(r'^_?(TO|DEDICATED|IN MEMORY)\b', txt(v).replace('_', '').strip(), re.I) and not re.search(r'CONTENTS', txt(v))
             or (k == 'sig' and re.search(r'[A-Za-z]', txt(v)) and re.search(r'\d{4}', txt(v)) and ',' in txt(v)))]
    # keep a short epigraph or dedication set as prose just before the opening, but not title-page lines
    out = items[start:]
    # a lost heading for the opening section ("Introduction" set as a centred line)
    if start and items[start - 1][0] in ('cap', 'ctr') and out and out[0][0] != 'h' and FRONT_KEEP.match(txt(items[start - 1][1]).replace('_', '').strip()) \
            and len(txt(items[start - 1][1])) < 40:
        out = [('h', [txt(items[start - 1][1])])] + out
    # a publisher's note at the start runs to the next heading; drop it
    if out and out[0][0] == 'h' and PUBNOTE_RE.match(txt(out[0][1]).replace('_', '').strip()):
        nxt = next((j for j in range(1, len(out)) if out[j][0] == 'h'), None)
        if nxt:
            out = out[nxt:]
    if keep:
        # a dedication runs over consecutive caps lines: rejoin them
        j = next(i for i, (k, v) in enumerate(items) if k in ('cap', 'ctr') and txt(v) == keep[0][1]) if keep[0][1].upper().startswith(('TO', '_TO')) else None
        if j is not None:
            run = [txt(items[j][1])]
            for k, v in items[j + 1:start]:
                if k == 'cap' and is_caps(txt(v)) and not re.search(r'CONTENTS', txt(v)) and len(run) < 4:
                    run.append(txt(v))
                else:
                    break
            keep[0] = ('ctr', '\n'.join(run))
        out = keep + out
    dropped = len(items) - len(out)
    if dropped and VERBOSE_TRIM:
        print(f'  trim {wid}: {dropped} items, opens on ' + txt(out[0][1])[:60].replace(chr(10), ' '))
    return out


VERBOSE_TRIM = '--trim' in sys.argv


def build_reader(a, w, byslug, others):
    lang = w.get('lang', 'en')
    raw = (CONTENT / 'texts' / f'{w["id"]}.txt').read_text(encoding='utf-8')
    text = prep(raw, lang)
    items = trim_front(parse(text, lang), w['id'])
    body_html, toc, index, parts = render_text(items, lang)
    nwords = len(re.findall(r'\w+', text))
    folder = ROOT / w['path'].strip('/')
    folder.mkdir(parents=True, exist_ok=True)

    by = byline(w, byslug)
    txt_head = '\n'.join(filter(None, [
        w['title'].upper(), w.get('subtitle', ''), '', by, w['year'], '', w['edition'],
        rights_txt(w), '-' * 60])) + '\n\n'
    txt = re.sub(r'\[\[IMG:[^|\]]*\|?([^\]]*)\]\]', lambda m: f'[{m.group(1) or "Picture"}: see the web page]', text)
    txt = re.sub(r'\{\{([^|{}]{1,12})\|([^|{}]{1,12})\}\}', r'{\1/\2}', txt)
    (folder / f'{w["slug"]}.txt').write_text(txt_head + txt.strip() + '\n', encoding='utf-8')
    imgs = CONTENT / 'texts' / 'img' / w['id']
    if imgs.is_dir():
        (folder / 'img').mkdir(exist_ok=True)
        for f in imgs.iterdir():
            shutil.copy(f, folder / 'img' / f.name)

    (ROOT / 'archive' / 'text').mkdir(parents=True, exist_ok=True)
    (ROOT / 'archive' / 'text' / f'{w["id"]}.json').write_text(
        json.dumps({'id': w['id'], 'p': index}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    epub = build_epub(w, by, [byslug[s]['display'] for s in w['authors']], lang, parts, toc, folder)

    hosted = [x for x in a['works'] if x['kind'] == 'hosted']
    k = hosted.index(w)
    prv = hosted[k - 1] if k > 0 else None
    nxt = hosted[k + 1] if k + 1 < len(hosted) else None
    pn = '<div class="pn">'
    pn += f'<a href="{prv["path"]}">← {esc(prv["title"])}</a>' if prv else f'<a href="{a["url"]}">← {esc(a["display"])}</a>'
    pn += (f'<a href="{nxt["path"]}">{esc(nxt["title"])} →</a>' if nxt else
           f'<a href="{NM_HOME}">Other thinkers →</a>' if a.get('nm') else '<a href="/archive/">Index of Marxists →</a>')
    pn += '</div>'
    c = colour_of(a['slug'], byslug)
    kick = (esc(a['grp']['title']) if a.get('grp') else esc(a['tg'].title())) + ' · Full text'
    nnotes = sum(1 for kk, v in items if kk == 'p' and NOTE_RE.match(v))
    nh2 = sum(1 for _, l in toc if not l[:1] in ' \xa0')
    facts = [f'{nwords:,} words', f'{nh2} chapters' if nh2 > 1 else '', f'{rd_minutes(round(nwords / 230))} reading',
             f'{rd_minutes(round(nwords / 160))} listening', f'{nnotes:,} notes' if nnotes else '', {'en': 'English', 'de': 'Deutsch', 'fr': 'Français'}.get(lang, lang)]
    de = (f'<a class="dk-btn alt" href="{WK_URL}{w["de"]}/">German original</a><a class="dk-btn alt" href="/archive/compare/{w["id"]}/">Compare with the German</a>') if w.get('de') else ''
    actions = (f'<a class="dk-btn" href="#p1" data-rd-start>Start reading</a><button type="button" class="dk-btn alt" data-rd-listen>▶ Listen</button>'
               f'<a class="dk-btn alt" href="{epub}" download>EPUB</a><button type="button" class="dk-btn alt" data-rd-print>PDF</button>'
               f'<a class="dk-btn alt" href="{w["slug"]}.txt" download>Text file</a>{de}')
    bust = (f'<a class="rd-bust rd-cover" href="{a["url"]}" aria-label="{attr(a["display"])}"><img src="{cover_url(w["id"], w["title"], by, str(w["year"]).split("–")[0][:4], c, a.get("img", ""))}" alt="" width="480" height="720"></a>')
    body = reader_page(
        crumbs_html=crumbs(*([('Archive', '/archive/')] + ([('Other thinkers', NM_HOME)] if a.get('nm') else []) + [(a['display'], a['url']), (w['title'], None)])),
        colour=c, kick=kick, title=w['title'], sub=f'<p class="rd-sub">{esc(w["subtitle"])}</p>' if w.get('subtitle') else '',
        by_line=f'{esc(by)} · {esc(w["year"])}', ed_html=f'{esc(w["edition"])} {rights_html(w)}', facts=facts, actions=actions,
        toc=toc, body_html=body_html, lang=lang, tid=w['id'],
        meta={'id': w['id'], 'title': w['title'], 'by': by, 'url': w['path'], 'c': c, 'year': w['year'], 'passages': find_passages(w['id'], index)},
        pn=pn, end=f'End of text · {esc(w["title"])} · {esc(by)}', bust=bust)
    title = f'{w["title"]} · {by} · TIA Archive'
    desc = f'Full text of {w["title"]} ({w["year"]}) by {by}. {w["edition"]} Free to read, listen to and download.'
    ent_side, ent_mob = entity_panel(body_html)
    if ent_side:
        body = body.replace('</aside>', ent_side + '</aside>', 1) if '<aside class="rd-side">' in body else body
        body = body.replace('<details class="toc-m">', ent_mob + '<details class="toc-m">', 1) if '<details class="toc-m">' in body else body
    out = page(title, desc, w['path'], body, reader=True, head=READ_PREFS,
               scripts=f'<script src="/assets/neural.js?v={_v("assets/neural.js")}" defer></script>\n<script src="/assets/tia-reader.js?v={READER_JS_V}" defer></script>\n<script src="/assets/galaxy-near.js?v={_v("assets/galaxy-near.js")}" defer></script>\n')
    (folder / 'index.html').write_text(out, encoding='utf-8')
    return nwords


def make_og(a):
    """A 1200x630 sharing card for a biography, cut from its A3 dossier poster. Made once; delete the PNG to remake it."""
    src = ROOT / 'assets' / 'posters' / f'tia_dossier_{a["slug"]}.jpg'
    if not src.exists():
        return None
    out = ROOT / 'assets' / 'og' / f'{a["slug"]}.png'
    stamp = out.with_suffix('.v')
    key = f'{OG_V}|{a["display"]}|{a["yr"]}|{hashlib.sha1(src.read_bytes()).hexdigest()[:10]}'   # content, not mtime: a fresh clone has new mtimes
    if not out.exists() or not stamp.exists() or stamp.read_text() != key:
        from PIL import Image, ImageDraw
        W, H = 1200, 630
        im = Image.new('RGB', (W, H), (0, 0, 0))
        po = Image.open(src).convert('RGB')
        bust = po.crop((420, 640, 2060, 2600))
        bust = bust.resize((int(bust.width * 600 / bust.height), 600), Image.LANCZOS)
        im.paste(bust, (W - bust.width - 30, 15))
        d = ImageDraw.Draw(im)
        red, mute, ivory = (255, 42, 42), (171, 160, 151), (243, 237, 229)
        d.rectangle((0, 0, W, 8), fill=red)
        tg = (a.get('grp') or {}).get('title') or a.get('tg', '').title()
        d.text((70, 84), f'TIA Archive  ·  {tg}', font=archivo(28, 600, 100), fill=red)
        size, f, lines = fit_lines(d, a['display'], range(132, 56, -6), 620, 3, lambda n: archivo(n, 800, 72))
        y = 136
        for ln in lines:
            d.text((66, y), ln, font=f, fill=ivory); y += int(size * 0.96)
        yrs = re.split(r'\s*·\s*', a['yr'])[0].replace(' — ', '–')
        d.text((70, y + 18), yrs, font=archivo(52, 700, 100), fill=red)
        d.line((70, H - 110, 640, H - 110), fill=(48, 48, 48), width=2)
        d.text((70, H - 92), 'Complete works by date  ·  invariancetech.info', font=archivo(26, 500, 100), fill=mute)
        out.parent.mkdir(exist_ok=True)
        im.save(out, optimize=True)
        stamp.write_text(key)
    return f'/assets/og/{a["slug"]}.png?v={hashlib.md5(out.read_bytes()).hexdigest()[:8]}'


def build_author(a, prev_a, next_a, byslug, cols):
    hosted = [w for w in a['works'] if w['kind'] == 'hosted']
    linked = [w for w in a['works'] if w['kind'] == 'link']
    # works co-written with someone else and filed under them (the Manifesto under Engels)
    shared = [w for o in byslug.values() if o['slug'] != a['slug'] for w in o['works'] if a['slug'] in w.get('with', []) + w.get('see', [])]
    allw = sorted(a['works'] + shared, key=lambda w: (year0(w['year']), w['title']))
    nh = len(hosted) + sum(1 for w in shared if w['kind'] == 'hosted')
    years = [year0(w['year']) for w in allw]
    mycols = [c for c in cols if any(a['slug'] in w['authors'] for w in c['works'])]
    note = f'<p class="note"><b>COPYRIGHT</b>{esc(a["note"])}</p>' if a.get('note') else ''
    rows = '\n      '.join(work_row(w, byslug, me=a['slug']) for w in allw)
    soon = [w for w in allw if w.get('soon') and w['kind'] != 'hosted']
    soon_box = ''
    for d in sorted({w['soon'] for w in soon}):
        mine = [w for w in soon if w['soon'] == d]
        soon_box += (f'<div class="soon-box"><p class="sec-h">Arriving {soon_label(d)} <span data-until="{d}"></span></p>'
                     + (f'<p class="lede">{esc(SOON_NOTE[d])}</p>' if d in SOON_NOTE else '')
                     + ''.join(soon_item(w, byslug, a['slug']) for w in mine) + '</div>')
    colrows = '\n      '.join(collection_row(c) for c in mycols)
    bib_years = [i['y'] for i in a['bib']] or years
    bib_y0, bib_y1 = min(bib_years + years), max(bib_years + years)
    cw_link = (f'<a class="au-cw" href="{a["url"]}works/">Complete works <small>{len(a["bib"]):,} items →</small></a>' if a['bib'] else '')
    if a.get('wk'):
        cw_link += f'<a class="au-cw au-wk" href="{WK_URL}">In German <small>{a["wk"]:,} original texts →</small></a>'
    cw_more = (f'<a class="row" href="{a["url"]}works/"><span>All {len(a["bib"]):,} {"works and letters" if any(i["k"] == "letter" for i in a["bib"]) else "items"}, by date</span><span class="ld"></span><span>[COMPLETE WORKS →]</span></a>' if a['bib'] else '')
    c = colour_of(a['slug'], byslug)
    tag = f"{a['group']} · {esc(a['grp']['title'])}" if a.get('nm') else f"No. {a['num']} · {a['tg'].title()}"
    mia = f"{a['display']} on marxists.org" if 'marxists.org' in a['mia'] else re.sub(r'^https?://(www[.])?', '', a['mia']).strip('/')
    legend = ' · '.join(x for x in [
        '<span style="color: #34CFB0">[READ →]</span> full text on this site' if any(w['kind'] == 'hosted' for w in allw) else '',
        '[MIA ↗] opens the Marxists Internet Archive' if any('marxists.org' in w.get('url', '') for w in allw if w['kind'] == 'link') else '',
        '[LINK ↗] opens another site' if any('marxists.org' not in w.get('url', 'marxists.org') for w in allw if w['kind'] == 'link') else ''] if x)
    if soon:
        legend += ' · <span style="color: #F2C14E">[SOON]</span> full text here from ' + soon_label(soon[0]['soon'])
    pn = (f'<div class="pn"><a href="{prev_a["url"]}">← {esc(prev_a["display"])}</a><a href="{NM_HOME}">All other thinkers</a><a href="{next_a["url"]}">{esc(next_a["display"])} →</a></div>' if a.get('nm') else
          f'<div class="pn"><a href="{prev_a["url"]}">← No. {prev_a["num"]} · {esc(prev_a["display"])}</a><a href="/archive/">Index</a><a href="{next_a["url"]}">No. {next_a["num"]} · {esc(next_a["display"])} →</a></div>')
    poster_dl = (f'<a class="au-cw au-wk" href="/assets/posters/tia_dossier_{a["slug"]}.jpg" download>Poster <small>A3 · 300 dpi ↓</small></a>'
                 if (ROOT / 'assets' / 'posters' / f'tia_dossier_{a["slug"]}.jpg').exists() else '')
    cw_link += poster_dl
    keys = [w for w in allw if w.get('key')]
    pick = sorted((sorted(keys, key=lambda w: (w['kind'] != 'hosted', year0(w['year'])))[:3] if len(keys) >= 3 else
                   keys + [w for w in allw if w['kind'] == 'hosted' and w not in keys][:3 - len(keys)]), key=lambda w: year0(w['year']))
    def three(w):
        here = w['kind'] == 'hosted'
        href = w['path'] if here else w.get('url', '#')
        lab = 'Read here →' if here else ('At marxists.org ↗' if 'marxists.org' in href else 'Linked ↗')
        ext = '' if here else ' target="_blank" rel="noopener"'
        sub = w.get('subtitle') or (w.get('edition') if here else '')
        return (f'<a class="au-3" href="{attr(href)}"{ext}><img class="cv3" src="{work_cover(w, byslug)}" alt="" width="480" height="720" loading="lazy"><span class="y">{esc(str(w["year"]))}</span><b>{esc(w["title"])}</b>'
                + (f'<span class="s">{esc(sub)}</span>' if sub else '') + f'<span class="go{" here" if here else ""}">{lab}</span></a>')
    start3 = (f'<section class="dk-sec">{sec_head("I", "Start with these", "The best ways in, in the order they were written.", c)}'
              f'<div class="au-3s">{"".join(three(w) for w in pick)}</div></section>') if pick else ''
    body = f"""<div class="dk-main au" style="--c: {c}">
  <div class="au-hero" style="--bg: url('/assets/bgp/{POSTER[a['slug']]}.webp')">
  <div style="padding-top: 30px">{crumbs(*([('Archive', '/archive/')] + ([('Other thinkers', NM_HOME)] if a.get('nm') else []) + [(a['display'], None)]))}</div>
  <section class="au-grid">
    <div class="au-img">{bust_img(a, a['alt'], big=True)}<span class="dk-plinth"></span></div>
    <div style="min-width: 0">
      <span class="tag">{tag}</span>
      <h1 class="dh au-h1"{' style="font-size: clamp(28px, 4.6vw, 66px) !important"' if max(len(x) for x in a['name'].split()) > 14 else ''}>{a['name']}</h1>
      <p class="src">{a['yr']}</p>
      <p class="au-role">{a['role']}</p>
      <div class="stats"><div><b>{len(a['bib']):,}</b><span>Items filed</span></div><div><b>{nh}</b><span>Full texts here</span></div><div><b>{bib_y0}</b><span>First item</span></div><div><b>{bib_y1}</b><span>Last item</span></div></div>
      <div class="au-links">{cw_link}</div>
      <p class="au-mia"><a href="{attr(a['mia'])}" target="_blank" rel="noopener">{esc(mia)} ↗</a></p>
    </div>
  </section>
  </div>
  {start3}
  <section class="dk-sec">
    {note}
    {soon_box}
    {sec_head('II' if pick else 'I', 'Key works', 'In order of writing.', c)}
    <div>
      {rows}
      {cw_more}
      <p class="au-legend">{legend}</p>
    </div>
  </section>
  {f'<section class="dk-sec">{sec_head("III" if pick else "II", "Collections", "Where these works are filed.", "#F2C14E")}<div>{colrows}</div></section>' if colrows.strip() else ''}
  {pn}
</div>"""
    # the sheet version of the page, shown instead of the classic one under the Communist Palantir theme
    hosted_here = [w for w in allw if w['kind'] == 'hosted']
    plate = a['num'] if not a.get('nm') else a.get('group', '–')
    subject = a['tg'].title() if not a.get('nm') else a['grp']['title']
    crumb = crumbs(*([('Archive', '/archive/')] + ([('Other thinkers', NM_HOME)] if a.get('nm') else []) + [(a['display'], None)]))
    mia_html = f'<p class="au-mia" style="margin: 16px 0 0"><a href="{attr(a["mia"])}" target="_blank" rel="noopener">{esc(mia)} ↗</a></p>'
    nfig = 2 + (1 if sheet.life(a['yr']) else 0) + (1 if hosted_here else 0)
    alt = (f'<div class="sh-wrap au" style="--c: {c}">' + sheet.author_top(a, hosted_here, len(a['bib']), nh, cw_link, mia_html, crumb, c, plate, subject, f'{plate}', [i.get('y') for i in a['bib']])
           + f'<section class="dk-sec">{note}{soon_box}{sec_head(nfig, "Key works", "In order of writing.", c)}<div>{rows}{cw_more}<p class="au-legend">{legend}</p></div></section>'
           + (f'<section class="dk-sec">{sec_head(nfig + 1, "Collections", "Where these works are filed.", "#F2C14E")}<div>{colrows}</div></section>' if colrows.strip() else '')
           + f'{pn}</div>')
    body = body.replace('<div class="dk-main au"', '<div class="dk-main au cl-only"', 1) + alt
    title = f'{a["display"]} · TIA Archive'
    desc = f'{html.unescape(a["role"])} Works by {a["display"]} in order, with full texts and sources.'
    out = page(title, desc, a['url'], body, css=AU_CSS, og=make_og(a), scripts=sheet.assets())
    d = ROOT / 'archive' / a['slug']
    d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(out, encoding='utf-8')


def build_collection(c, byslug, cols):
    rows = '\n      '.join(work_row(w, byslug, show_author=True) for w in c['works'])
    nh = sum(1 for w in c['works'] if w['kind'] == 'hosted')
    others = [x for x in cols if x is not c]
    body = f"""<section style="position: relative; overflow: hidden; border-bottom: 1px solid #2B1B1D">
  <div class="wrap" style="padding-top: 26px; padding-bottom: clamp(40px, 5vw, 64px)">
    {crumbs(('ARCHIVE', '/archive/'), ('COLLECTIONS', '/archive/#collections'), (c['title'], None))}
    <span class="tag" style="margin-top: 24px">{c['code']} · COLLECTION</span>
    <h1 class="dh it-glitch shade" style="margin: 18px 0 0; font-size: clamp(36px, 5vw, 78px); line-height: 0.98; color: #F2ECE4">{c['title']}</h1>
    <p class="src shade">{c['span']} · {len(c['works'])} WORKS · {nh} FULL TEXTS</p>
    <p class="shade" style="margin: 20px 0 0; max-width: 700px; padding: 14px 16px; background: rgba(9, 5, 6, 0.72); border-left: 2px solid #E8222A; font-size: 19px; color: #ECE4DC">{esc(c['desc'])}</p>
  </div>
</section>

<section class="grid-bg" style="position: relative; overflow: hidden; background-color: rgba(12, 7, 8, 0.84)">
  <div class="wrap" style="padding-top: 44px; padding-bottom: clamp(56px, 7vw, 96px)">
    <div class="it-rv">
      <p class="mn sec-h">CONTENTS · IN ORDER</p>
      {rows}
    </div>
    <div class="it-rv" style="margin-top: 48px">
      <p class="mn sec-h">OTHER COLLECTIONS</p>
      {''.join(collection_row(x) for x in others)}
    </div>
  </div>
</section>"""
    ticker = f"{c['code']} /// {c['title']} /// {c['span']} /// {len(c['works'])} WORKS /// {nh} FULL TEXTS ///"
    out = page(f'{c["title"].title()} · TIA Archive', c['desc'], c['url'], body, ticker=ticker,
               current_label='/ARCHIVE/COLLECTIONS', bg=COL_POSTER[c['slug']])
    d = ROOT / 'archive' / 'collections' / c['slug']
    d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(out, encoding='utf-8')


INDEX_CSS = """
.ar-form { display: flex; flex-wrap: wrap; gap: 12px; width: 100%; max-width: 780px; margin-top: 4px; }
.ar-note { margin: -6px 0 0; color: var(--dim); font-size: 12px; }
.ar-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 280px), 1fr)); gap: 20px; }
.ar-block[hidden] { display: none; }
.nm-g { --c: var(--red); display: flex; flex-direction: column; gap: 18px; margin-top: 30px; }
.nm-g > h3 { display: flex; align-items: center; gap: 14px; margin: 0; color: var(--c); font-weight: 700; font-size: 22px; letter-spacing: 0.14em; text-transform: uppercase; }
.nm-g > h3 .n { font-size: 14px; letter-spacing: 0.16em; opacity: 0.8; }
.nm-g > h3::after { content: ""; flex: 1; height: 9px; background: linear-gradient(var(--c), var(--c)) 0 0/100% 1px no-repeat, linear-gradient(var(--c), var(--c)) 0 4px/100% 1px no-repeat, linear-gradient(var(--c), var(--c)) 0 8px/100% 1px no-repeat; }
.nm-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 240px), 1fr)); gap: 18px; }
.nm-dos .dos-img { height: 220px; }
.nm-dos .dos-body h3 { font-size: 21px; }
.tl-fig { margin: 0; padding: 18px 18px 10px; background: var(--panel); border: 1px solid var(--line); overflow-x: auto; }
.tl-p a:hover text, .tl-p a:focus text { fill: #FFFFFF; }
#ar-results { padding-top: 40px; scroll-margin-top: 30px; }
#ar-results[hidden] { display: none; }
"""


def build_index(authors, byslug, works, cols, nm=None):
    every = authors
    authors = [a for a in every if not a.get('nm')]            # the Index of Marxists proper
    nm_people = nm['people'] if nm else []                      # with the dossiers filed among them
    own_nm = [w for p in nm_people if not p.get('author') for w in p['works']]
    hosted = sorted([w for w in list(works.values()) + own_nm if w['kind'] == 'hosted'], key=lambda w: (year0(w['year']), w['title']))
    nh = len(hosted)
    ntend = len({a['tendency'] for a in authors})
    groups = [g for g in (nm['groups'] if nm else []) if g['people']]
    counts = {k: sum(1 for a in authors if a['tendency'] == k) for k, _ in CHIPS}

    def chip(k, label, n, c):
        on = k == 'all'
        return (f'<button type="button" class="chip{" on" if on else ""}" data-f="{k}" aria-pressed="{"true" if on else "false"}" style="--c: {c}">'
                f'{dm() if k != "all" else ""}{label}<span>{n}</span></button>')
    chips = [chip('all', 'All', len(authors) + len(nm_people), RED)]
    chips += [chip(k, label, counts[k], TEND_C.get(k, RED)) for k, label in CHIPS if k != 'all' and counts.get(k)]
    if nm:
        chips += ['<span class="chip-br" aria-hidden="true"></span>', chip('nm', 'Other thinkers', len(nm_people), IVORY)]
        chips += [chip(g['slug'], g['title'].replace('The ', ''), len(g['people']), GROUP_C.get(g['slug'], IVORY)) for g in groups]
    cards = '\n'.join(dossier_card(a, i) for i, a in enumerate(authors))
    gsec = '\n'.join(f"""      <div class="ar-block nm-g" id="g-{g['slug']}" style="--c: {GROUP_C.get(g['slug'], IVORY)}">
        <h3>{esc(g['title'])} <span class="n">· {len(g['people'])}</span></h3>
        <div class="nm-grid">
{chr(10).join(nm_card(p, i) for i, p in enumerate(g['people']))}
        </div>
      </div>""" for g in groups)
    text_rows = '\n      '.join(work_row(w, byslug, show_author=True) for w in hosted)
    col_rows = '\n      '.join(collection_row(c) for c in cols)
    ntitles = sum(len(a['bib']) for a in every)
    body = f"""<div class="dk-main">
  <section class="dk-hero">
    <p class="dk-kick">{dm()}I · Archive{dm()}</p>
    <h1 class="dk-h1">Archive</h1>
    <p class="dk-lede">Every writer's works listed by date, and the full text of 185 of them to read, hear and download.</p>
    <div style="margin: 18px 0 6px">{deco.thread(0)}</div>
    <div class="ar-tabs" role="tablist" aria-label="Search"><button type="button" role="tab" aria-selected="true" data-pane="find">Search</button><button type="button" role="tab" aria-selected="false" data-pane="trends">Word trends</button></div>
    <div class="ar-pane" data-pane="find">
    <form role="search" id="ar-form" class="ar-form" action="/archive/" method="get">
      <label for="ar-q" class="sr">Search the archive</label>
      <input id="ar-q" name="q" type="search" class="dk-input" autocomplete="off" placeholder="Name, work, year or phrase">
      <button type="submit" class="dk-btn">Search</button>
    </form>
    <p class="lb ar-note">Searches {ntitles:,} titles and the full text of {nh} works</p>
    </div>
    <div class="ar-pane" data-pane="trends" id="trends" hidden>
    <p class="ar-tr-l">Type a word to see how often the Marxists in the archive used it, by decade and by writer, with a link to its first use in each English full text.</p>
    <form class="tr-f" id="tr-f" role="search"><label for="tr-q" class="sr">Word</label><input id="tr-q" class="dk-input" type="search" autocomplete="off" placeholder="dictatorship, party, value…" maxlength="40"><button class="dk-btn" type="submit">Show</button></form>
    <p class="tr-try">Try: <button type="button" data-w="dictatorship">dictatorship</button><button type="button" data-w="party">party</button><button type="button" data-w="imperialism">imperialism</button><button type="button" data-w="democracy">democracy</button><button type="button" data-w="socialism">socialism</button><button type="button" data-w="value">value</button></p>
    </div>
    <div class="dk-chips" role="group" aria-label="Filter by tendency">{''.join(chips)}</div>
  </section>

  <section class="dk-sec" id="tr-out" aria-live="polite" hidden></section>

  <section id="ar-results" hidden>
    <div class="res-box" aria-live="polite">
      <div class="res-head"><span id="ar-status">SEARCHING</span><button type="button" id="ar-clear" class="chip">Clear ×</button></div>
      <div class="scan-bar" aria-hidden="true"><i id="ar-bar"></i></div>
      <div id="ar-cat"></div>
      <div id="ar-bib"></div>
      <div id="ar-de"></div>
      <div id="ar-full"></div>
      <div id="ar-defull"></div>
    </div>
  </section>

  <section class="dk-sec ar-block" id="marxists">
    {sec_head('II', 'Index of Marxists', f'{len(authors)} Marxists in {ntend} tendencies; the colour of each card is its tendency.')}
    <div id="ar-grid" class="ar-grid">
{cards}
    </div>
  </section>

  <section class="dk-sec" id="lifespans">
    {sec_head('III', 'Lifespans', 'Everyone in the archive, grouped by current. The Marxists carry their tendency colours.', '#B48CFF')}
    {build_timeline(authors, nm)}
  </section>

  <section class="dk-sec ar-block" id="non-marxists">
    {sec_head('IV', 'Other thinkers', f'{len(nm_people)} writers and leaders filed outside the Index of Marxists, in {len(groups)} groups.', '#FF8C42')}
{gsec}
  </section>

  <section class="dk-sec" id="texts">
    {sec_head('V', 'Reading room', f'{nh} full texts, free to read, listen to and download.', '#34CFB0')}
    <div>
      {text_rows}
    </div>
  </section>

  <section class="dk-sec" id="collections">
    {sec_head('VI', 'Collections', 'Works grouped by period and current.', '#F2C14E')}
    <div>
      {col_rows}
    </div>
  </section>
</div>"""
    ar_scripts = '<script src="/assets/trends.js?v=' + _v('assets/trends.js') + '" defer></script>\n<script src="/assets/ar-tabs.js?v=' + _v('assets/ar-tabs.js') + '" defer></script>\n'
    ar_desc = 'The major Marxists by tendency, with their works by date and 185 full texts to read, listen to and download.'
    out = page('Index of Marxists · TIA Archive', ar_desc, '/archive/all/', body, css=INDEX_CSS + TRENDS_CSS + AR_TABS_CSS, scripts=ar_scripts)
    (ROOT / 'archive' / 'all').mkdir(parents=True, exist_ok=True)
    (ROOT / 'archive' / 'all' / 'index.html').write_text(out.replace('<link rel="canonical"', '<meta name="robots" content="noindex">\n<link rel="canonical"', 1), encoding='utf-8')
    alt = sheet.archive_body(every, hosted, deco.TEND_C, dict(CHIPS), len(hosted), [x for x in every if x.get('nm')] + nm_people, GROUP_C)
    body = body.replace('<div class="dk-main', '<div class="cl-only dk-main', 1) + alt
    out = page('Index of Marxists · TIA Archive', ar_desc, '/archive/', body, css=INDEX_CSS + TRENDS_CSS + AR_TABS_CSS, scripts=ar_scripts + sheet.assets())
    (ROOT / 'archive' / 'index.html').write_text(out, encoding='utf-8')


HOME_DESC = ('An open archive of world Marxism with the classics in full, maps and models of capitalism today, '
             'and writing and films from the Technical Invariance Authority.')


def home_head(t, title, desc, path):
    old_desc = 'An open archive of world Marxism and a workshop that builds communist technology. Essays, edits, the USSR 2089 serial, games and the TIA Supply Depot.'
    t = t.replace(f'<meta name="description" content="{old_desc}">', f'<meta name="description" content="{attr(desc)}">')
    t = t.replace(f'<meta property="og:description" content="{old_desc}">', f'<meta property="og:description" content="{attr(desc)}">')
    t = t.replace('<link rel="canonical" href="https://invariancetech.info/">', f'<link rel="canonical" href="{SITE}{path}">')
    t = t.replace('<meta property="og:url" content="https://invariancetech.info/">', f'<meta property="og:url" content="{SITE}{path}">')
    t = t.replace('<title>Technical Invariance Authority</title>', f'<title>{esc(title)}</title>')
    t = t.replace('<meta property="og:title" content="Technical Invariance Authority">', f'<meta property="og:title" content="{attr(title)}">')
    # the films have their own page; every menu points there
    t = t.replace('<a href="#watch">WATCH</a>', '<a href="/dispatches/">DISPATCHES</a>', 1)
    # no technology in the ticker
    t = t.replace('/// COMMUNIST TECHNOLOGY /// SIM-01 PLAN/1 ///', '///')
    return t


HOME_CSS = """
.hm-now { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 14px; }
.hm-now-i { border: 1px solid #262626; border-top: 4px solid var(--c); background: #0B0606; display: flex; flex-direction: column; }
.hm-now-a { display: block; padding: 0 0 14px; color: #EDE6DC; }
.hm-now-a img { width: 100%; aspect-ratio: 16 / 9; object-fit: cover; }
.hm-now-a b { display: block; margin: 14px 16px 0; font-family: var(--head); font-weight: 400; font-size: 22px; color: #FFFFFF; }
.hm-now-a span { display: block; margin: 4px 16px 0; font-family: var(--mono, monospace); font-size: 13px; letter-spacing: 0.08em; color: var(--c); }
.hm-now-i p { margin: auto 0 0; padding: 10px 16px; border-top: 1px solid #241718; font-family: var(--serif); font-size: 15px; color: #A89C95; }
.hm-now-i p a { color: #EDE6DC; text-decoration: underline; text-decoration-color: #5A2226; text-underline-offset: 3px; }
.hm-act2 { display: grid; grid-template-columns: minmax(0, 1.2fr) minmax(0, 1fr); gap: 32px; align-items: center; }
.hm-act2-f { display: block; padding: 8px; border: 1px solid #34CFB0; }
.hm-act2-f img { width: 100%; aspect-ratio: 16 / 9; object-fit: cover; }
.hm-act2 p { margin: 0; font-family: var(--serif); font-size: 20px; line-height: 1.55; color: var(--ivory); }
.hm-act2-b { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 22px !important; }
@media (max-width: 760px) { .hm-act2 { grid-template-columns: 1fr; } }

.hm-tele { display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); margin: 26px 0 0; border: 1px solid var(--line); background: rgba(11, 4, 4, 0.7); }
.hm-tele div { display: flex; flex-direction: column; gap: 4px; padding: 14px 18px; border-left: 1px solid var(--line); }
.hm-tele div:first-child { border-left: 0; }
.hm-tele span { font-family: var(--mono); font-size: 11px; letter-spacing: 0.16em; text-transform: uppercase; color: var(--mute); }
.hm-tele b { font-weight: 700; font-size: 34px; line-height: 1; color: var(--c); text-shadow: 0 0 18px color-mix(in srgb, var(--c) 50%, transparent); }
@media (max-width: 600px) { .hm-tele b { font-size: 24px; } .hm-tele div { padding: 12px; } }
@media (max-width: 900px) { .hm-tele { grid-template-columns: repeat(3, minmax(0, 1fr)); } .hm-tele div:nth-child(4) { border-left: 0; } .hm-tele div:nth-child(n+4) { border-top: 1px solid var(--line); } }
.hm-paths { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 18px; }
.hm-path { display: flex; flex-direction: column; gap: 12px; padding: 22px 20px 18px; background: rgba(11, 4, 4, 0.82); border: 1px solid var(--line); border-top: 3px solid var(--c); box-shadow: 0 -12px 30px -18px var(--c); }
.hm-path h3 { margin: 0; font-weight: 700; font-size: 26px; line-height: 1.05; letter-spacing: 0.04em; color: #FFFFFF; }
.hm-path > p { margin: 0; font-family: var(--serif); font-size: 16px; line-height: 1.5; color: var(--mute); }
.hm-path ol { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; }
.hm-path li a { display: flex; gap: 12px; padding: 9px 0; border-top: 1px solid var(--line); color: var(--ink); }
.hm-path li a:hover { color: #FFFFFF; }
.hm-path .cv { flex: none; width: 30px; height: 45px; margin-top: 2px; box-shadow: 0 0 0 1px var(--line); }
.hm-path .y { flex: none; width: 40px; font-family: var(--mono); font-size: 13px; padding-top: 3px; color: var(--c); }
.hm-path .t { font-family: var(--serif); font-size: 16px; line-height: 1.35; }
.hm-path .t small { display: block; font-family: var(--font); font-weight: 600; font-size: 13px; letter-spacing: 0.06em; color: var(--mute); }
.hm-path li.done .y::before { content: "✓ "; }
.hm-path li.done .t { color: var(--mute); text-decoration: line-through; text-decoration-color: var(--c); }
.hm-path li.going .y::before { content: "▸ "; }
.hm-path-f { display: flex; justify-content: space-between; gap: 10px; margin: auto 0 0; padding-top: 10px; font-family: var(--mono); font-size: 12px; letter-spacing: 0.1em; text-transform: uppercase; color: var(--mute); }
.hm-path-f a { color: var(--c); }
@media (max-width: 1100px) { .hm-paths { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (max-width: 640px) { .hm-paths { grid-template-columns: 1fr; } }
.hm-more { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 18px; }
.hm-more a { position: relative; display: flex; flex-direction: column; gap: 6px; min-height: 170px; padding: 22px; background: rgba(11, 4, 4, 0.82); border: 1px solid var(--line); border-top: 3px solid var(--c); color: var(--ink); transition: transform 0.2s, box-shadow 0.2s; }
.hm-more a:hover { transform: translateY(-4px); box-shadow: 0 0 30px -8px var(--c); }
.hm-more a.has-img img { margin: -22px -22px 6px; width: calc(100% + 44px); max-width: none; aspect-ratio: 16 / 9; object-fit: cover; border-bottom: 1px solid var(--line); }
.hm-more .k { font-family: var(--mono); font-size: 12px; letter-spacing: 0.16em; text-transform: uppercase; color: var(--c); }
.hm-more b { font-weight: 700; font-size: 26px; line-height: 1.05; color: #FFFFFF; }
.hm-more a > span:last-child { margin-top: auto; font-family: var(--serif); font-size: 16px; color: var(--mute); }
@media (max-width: 900px) { .hm-more { grid-template-columns: repeat(2, minmax(0, 1fr)); } }

.hm-hero { position: relative; margin: 0 calc(50% - 50vw); padding: 30px max(20px, calc(50vw - 780px)) 30px; overflow: hidden; }
.hm-cols { position: relative; display: grid; grid-template-columns: minmax(0, 1.2fr) minmax(0, 1.4fr) minmax(0, 1.2fr); align-items: center; gap: 16px; min-height: min(90vh, 880px); }
.hm-g { position: relative; aspect-ratio: 1; width: 108%; justify-self: center; }
.hm-g::before { content: ""; position: absolute; inset: 1%; z-index: 1; border-radius: 50%; background: #000; box-shadow: 0 0 60px 8px rgba(255, 42, 42, 0.55), 0 0 140px 30px rgba(255, 42, 42, 0.22); pointer-events: none; animation: hm-glow 4s ease-in-out infinite; }
@keyframes hm-glow { 50% { box-shadow: 0 0 80px 14px rgba(255, 60, 50, 0.75), 0 0 180px 40px rgba(255, 42, 42, 0.3); } }
.hm-g .dk-field { z-index: 0; position: absolute; left: 50%; top: 50%; width: 520%; transform: translate(-50%, -50%); overflow: visible; opacity: 0.9; pointer-events: none; filter: drop-shadow(0 0 5px rgba(255, 42, 42, 0.9)); }
.hm-g .at-globe.hm-rev { position: absolute; inset: 0; z-index: 2; max-width: none; margin: 0; }
.hm-rev .at-cv { display: block; cursor: grab; touch-action: pan-y; }
.at-rev-dummy { display: none; }
.hm-globe { z-index: 2; position: absolute; inset: 0; width: 100%; height: 100%; border-radius: 50%; object-fit: cover; mix-blend-mode: screen; pointer-events: none; filter: saturate(1.6) brightness(1.4) contrast(1.15); }
.hm-t { container-type: inline-size; }
.hm-t .hm-h1 { font-size: clamp(28px, 9cqw, 72px); letter-spacing: 0.04em; }
.hm-h1 span { display: block; white-space: nowrap; }
.hm-t { position: relative; z-index: 1; display: flex; flex-direction: column; align-items: center; gap: 22px; text-align: center; }
.hm-t::before { content: ""; position: absolute; inset: -50px -40px; z-index: -1; background: radial-gradient(closest-side, #000, #000 72%, rgba(0, 0, 0, 0.7) 88%, transparent); }
.hm-m { position: relative; z-index: 2; width: 94%; justify-self: center; display: flex; flex-direction: column; align-items: center; }
.hm-m::before { content: ""; position: absolute; left: -2%; right: -8%; top: -4%; bottom: -2%; z-index: -1; background: radial-gradient(closest-side, #000 72%, rgba(0, 0, 0, 0.85) 86%, transparent); pointer-events: none; }
.hm-build { position: relative; width: 100%; aspect-ratio: 533 / 678; transform: scaleX(-1); background: url('/assets/marx_hex_build.webp') 0 100% / 100% 1400% no-repeat; animation: hm-build 1.6s steps(13) 0.35s both; }
.hm-build img { width: 100%; height: 100%; animation: pl-in 0.4s ease 2s both; opacity: 0; }
@keyframes hm-build { from { background-position: 0 0%; } to { background-position: 0 100%; } }
.hm-plinth { display: block; width: 118%; height: 26px; margin-top: 8px;
  background: linear-gradient(var(--red), var(--red)) center 0/60% 6px no-repeat, linear-gradient(var(--red), var(--red)) center 10px/80% 6px no-repeat, linear-gradient(var(--red), var(--red)) center 20px/100% 6px no-repeat; }
.dk-field .pl-l { animation: pl-draw 1.8s cubic-bezier(.2, .7, .2, 1) var(--d) forwards; }
.dk-field .pl-t { opacity: 0; animation: pl-in 0.6s ease var(--d) forwards; }
.dk-field .pl-p { opacity: 0; animation: pl-in 0.3s ease var(--d) forwards, pl-pulse var(--r) steps(1) calc(var(--d) + 0.3s) infinite; }
@keyframes pl-draw { to { stroke-dashoffset: 0; } }
@keyframes pl-in { to { opacity: 1; } }
@keyframes pl-pulse { 0% { opacity: 1; r: 15px; } 18% { opacity: 0.3; r: 8px; } 100% { opacity: 0.3; r: 8px; } }
.hm-tick { margin: 0 calc(50% - 50vw); overflow: hidden; border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); background: #050000; }
.hm-tick > div { display: flex; width: max-content; animation: hm-pw 160s linear infinite; }
.hm-tick span { padding: 12px 34px; white-space: nowrap; font-weight: 600; font-size: 14px; letter-spacing: 0.16em; text-transform: uppercase; border-right: 1px solid var(--faint); }
.hm-tick b { color: #F2C14E; margin-right: 8px; }
@media (max-width: 980px) {
  .hm-cols { grid-template-columns: 1fr 1fr; min-height: 0; }
  .hm-t { grid-column: 1 / -1; order: 3; }
  .hm-g { width: 100%; justify-self: center; }
  .hm-m { width: 88%; justify-self: center; }
}
@media (prefers-reduced-motion: reduce) { .dk-field .pl-l { stroke-dashoffset: 0; animation: none; } .dk-field .pl-t, .dk-field .pl-p, .hm-build img { opacity: 1; animation: none; } .hm-build { animation: none; } .hm-tick > div { animation: none; } }
.hm-h1 { margin: 6px 0 0; font-weight: 700; font-size: clamp(44px, 7.4vw, 96px); line-height: 0.9; letter-spacing: 0.06em; text-transform: uppercase; }
.hm-act { display: flex; flex-wrap: wrap; justify-content: center; gap: 12px; }
.hm-q { display: flex; gap: 10px; width: 100%; max-width: 560px; }
.hm-q .dk-input { min-height: 46px; font-size: 17px; }
.hm-q .dk-btn { min-height: 46px; padding: 0 20px; font-size: 14px; }
.hm-stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 18px; padding-top: 40px; }
.hm-stats > div { text-align: center; }
.hm-stats .in { padding: 20px 22px 24px; }
.hm-stats b { display: block; font-weight: 700; font-size: 56px; line-height: 0.9; color: var(--c); }
.hm-stats span { display: block; margin-top: 10px; font-weight: 600; font-size: 14px; letter-spacing: 0.22em; text-transform: uppercase; }
.hm-today { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 420px), 1fr)); gap: 18px; padding-top: 18px; }
.hm-in { padding: 20px 24px 24px; }
.hm-in > .lb { margin: 0 0 12px; display: flex; align-items: center; gap: 10px; color: var(--c); }
.hm-list, .hm-otd-l { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 10px; }
.dk-cr { display: flex; flex-direction: column; gap: 6px; padding: 10px 14px; border-left: 3px solid var(--c); }
.dk-cr:hover { background: var(--slab); }
.dk-cr b { font-weight: 700; font-size: 18px; line-height: 1.15; letter-spacing: 0.04em; text-transform: uppercase; }
.dk-cr small { font-size: 15px; color: var(--dim); }
.dk-cr em { font-style: normal; font-weight: 600; font-size: 12px; letter-spacing: 0.16em; text-transform: uppercase; color: var(--c); }
.mini-bar { position: relative; display: block; height: 9px; background: repeating-linear-gradient(90deg, var(--c) 0 2px, transparent 2px 6px); }
.mini-bar i { position: absolute; left: 0; top: 0; bottom: 0; background: var(--c); }
.mini-bar u { position: absolute; top: -2px; bottom: -2px; width: 2px; background: #000000; }
.hm-note { margin: 12px 0 0; font-size: 15px; color: var(--dim); }
.hm-note[hidden] { display: none; }
.hm-otd-l li { display: flex; gap: 14px; padding: 8px 0; border-bottom: 1px solid var(--faint); }
.hm-otd-l li.none { color: var(--dim); border: 0; }
.hm-otd-l .y { flex: none; width: 46px; font-weight: 700; color: var(--c, var(--red)); }
.hm-otd-l .t { min-width: 0; display: flex; flex-direction: column; gap: 2px; }
.hm-otd-l .t a { font-size: 17px; line-height: 1.3; }
.hm-otd-l small { display: inline-flex; align-items: center; gap: 8px; font-weight: 600; font-size: 12px; letter-spacing: 0.16em; text-transform: uppercase; color: var(--c, var(--dim)); }
.hm-otd-l small .dm { --s: 7px; }
.hm-legend { list-style: none; margin: 0; padding: 0; display: flex; flex-wrap: wrap; justify-content: center; gap: 10px 26px; font-weight: 600; font-size: 13px; letter-spacing: 0.18em; text-transform: uppercase; }
.hm-legend li { display: inline-flex; align-items: center; gap: 9px; color: var(--c); }
.hm-busts { display: grid; grid-template-columns: repeat(auto-fill, minmax(108px, 1fr)); gap: 40px 18px; }
.hm-otd-l .t a, .dk-cr b { color: var(--ink); }
.hm-otd-l .t a { font-family: var(--serif); }
.hm-busts a { --c: var(--red); display: flex; flex-direction: column; align-items: center; gap: 8px; text-align: center; }
.hm-busts img { width: 100%; aspect-ratio: 3 / 4; object-fit: contain; object-position: bottom; }
.hm-busts .n { margin-top: 4px; font-weight: 600; font-size: 14px; letter-spacing: 0.2em; text-transform: uppercase; }
.hm-busts .tg { font-weight: 600; font-size: 11px; letter-spacing: 0.14em; text-transform: uppercase; color: var(--c); }
.hm-busts a:hover .n { color: #FFFFFF; }
.hm-wall { margin: 0 -24px; overflow: hidden; display: flex; flex-direction: column; gap: 20px; }
@keyframes hm-pw { from { transform: translateX(0); } to { transform: translateX(-50%); } }
.hm-pw { display: flex; width: max-content; animation: hm-pw 90s linear infinite; }
.hm-pw.rev { animation-duration: 105s; animation-direction: reverse; }
.hm-wall:hover .hm-pw, .hm-wall:focus-within .hm-pw { animation-play-state: paused; }
.hm-pw .hm-art { flex: none; display: block; } .hm-pw .hm-art:hover img { border-color: #FFFFFF; }
.hm-pw img { flex: none; width: 210px; height: 263px; object-fit: cover; margin-right: 20px; padding: 6px; background: #000000; border: 1px solid var(--c); box-sizing: content-box; }
.hm-pw.a3 img { height: 297px; }
.hm-pw.a3 { animation-duration: 75s; }
.hm-dl { margin: 0; text-align: center; font-weight: 600; font-size: 15px; letter-spacing: 0.08em; line-height: 1.8; }
.hm-dl b { color: #B48CFF; letter-spacing: 0.14em; text-transform: uppercase; font-size: 13px; }
.hm-dl a { border-bottom: 1px dotted var(--line); }
.hm-series { display: flex; flex-wrap: wrap; justify-content: center; gap: 10px 26px; font-weight: 600; font-size: 13px; letter-spacing: 0.18em; text-transform: uppercase; }
.hm-series span { display: inline-flex; align-items: center; gap: 9px; color: var(--c); }
.hm-games { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 18px; }
.hm-games a { display: flex; flex-direction: column; }
.hm-games .in { flex: 1; display: flex; flex-direction: column; gap: 8px; padding: 20px 22px 24px; }
.hm-games .rn { font-weight: 700; font-size: 44px; line-height: 0.85; color: transparent; -webkit-text-stroke: 1.5px var(--c); }
.hm-games b { font-weight: 700; font-size: 23px; line-height: 1.05; letter-spacing: 0.06em; text-transform: uppercase; }
.hm-games p { margin: 0; font-size: 17px; line-height: 1.4; }
.hm-games em { margin-top: auto; padding-top: 10px; font-style: normal; font-weight: 600; font-size: 12px; letter-spacing: 0.18em; text-transform: uppercase; color: var(--c); }
.hm-games a:hover b { color: #FFFFFF; }
@media (max-width: 700px) { .hm-wall { margin: 0 -6px; } .hm-pw img { width: 150px; height: 188px; margin-right: 14px; } .hm-stats b { font-size: 46px; } }
@media (prefers-reduced-motion: reduce) { .hm-pw { animation: none; } .hm-wall { overflow-x: auto; } }
.hm-hero { padding: 40px max(24px, calc(50vw - 660px)) 20px !important; border-bottom: 1px solid var(--line); }
.hm-cols { grid-template-columns: minmax(0, 1.05fr) minmax(0, 1fr) !important; gap: 30px !important; min-height: min(84vh, 820px) !important; position: relative; }
.hm-t { order: -1; align-items: flex-start !important; text-align: left !important; gap: 26px !important; container-type: normal !important; }
.hm-t::before { content: none !important; }
.hm-t .hm-h1, .hm-h1 { font-size: clamp(52px, 6.6vw, 112px) !important; line-height: 0.84 !important; font-stretch: 68%; font-weight: 800; letter-spacing: -0.03em !important; }
.hm-h1 span { display: block; white-space: normal !important; }
.hm-h1 .r { color: var(--red); }
.hm-t .dk-lede { max-width: 30em; font-size: 21px; text-align: left; }
.hm-act { justify-content: flex-start !important; }
.hm-q { max-width: 520px; }
.hm-g { width: 78% !important; justify-self: start; align-self: start; }
.hm-g::before { box-shadow: none !important; animation: none !important; background: #000000 !important; }
.hm-g .dk-field { opacity: 0.55 !important; filter: none !important; }
.hm-m { position: absolute !important; right: -4%; bottom: 0; width: 40% !important; z-index: 3 !important; }
.hm-g { margin-top: -6%; }
.hm-m::before { content: none !important; }
.hm-build { filter: drop-shadow(-18px 0 30px #000000); }
.hm-plinth { display: none !important; }
@media (max-width: 980px) {
  .hm-cols { grid-template-columns: 1fr !important; min-height: 0 !important; }
  .hm-t { order: 2; } .hm-g { order: 1; width: 86% !important; justify-self: start; }
  .hm-m { width: 44% !important; right: 0; top: 18%; bottom: auto; }
}
@media (max-width: 600px) { .hm-t .hm-h1, .hm-h1 { font-size: 58px !important; } .hm-h1 span { white-space: normal !important; } }
"""
SERIES = {'mon': ('Monumental', '#FF2A2A'), 'hp': ('Historically progressive', '#F2C14E'), 'rom': ('Romantic', '#FF4FA3'),
          'audit': ('The Audit', '#4DA3FF'), 's3': ('Series 03', '#34CFB0'), 'min': ('Dossiers', IVORY), 'deco': ('Deco', '#B48CFF')}
WALL = [[('p_mon_lenin_head', 'mon', 'Monumental, giant Lenin head'), ('p_hp_napoleon', 'hp', 'Historically progressive, Napoleon at Arcole'),
         ('p_rom_come_back', 'rom', 'Come back to me'), ('p_mon_worker_kolkhoz', 'mon', 'Monumental, Worker and Kolkhoz Woman'),
         ('p_nine_days', 's3', 'Nine days'), ('p_share_the_land', 's3', 'Share the land'), ('p_mon_tiananmen', 'mon', 'Monumental, Tiananmen fireworks'),
         ('p_rom_romantics', 'rom', 'Make more Romantics'), ('p_audit_no_country', 'audit', 'The Audit, 195 borders, 1 class'),
         ('p_mon_motherland_flags', 'mon', 'Monumental, the Motherland Calls between red flags'), ('p_min_marx', 'min', 'Karl Marx, a red bust on black'),
         ('p_min_luxemburg', 'min', 'Rosa Luxemburg, a red bust on black'), ('p_min_bukharin', 'min', 'Nikolai Bukharin, a red bust on black')],
        [('p_mon_marx_chemnitz', 'mon', 'Monumental, the Marx head in Chemnitz'), ('p_hp_marianne', 'hp', 'Historically progressive, Marianne'),
         ('p_rom_five_year', 'rom', 'Our five-year plan'), ('p_mon_moon', 'mon', 'Monumental, Lenin moon over the city'),
         ('p_mon_magnitogorsk', 'mon', 'Monumental, Magnitogorsk monument'), ('p_raise_it_higher', 's3', 'Raise it higher'),
         ('p_mon_towers', 'mon', 'Monumental, towers lit with the hammer and sickle'), ('p_mon_motherland_sunset', 'mon', 'Monumental, the Motherland Calls at sunset'),
         ('p_mon_motherland_bw', 'mon', 'Monumental, Mamayev Kurgan in black and white')]]
DECO_POSTERS = [('lenin', 'Lenin'), ('motherland', 'The Motherland Calls'), ('romantics', 'Make More Romantics'),
                ('raise', 'Raise It Higher'), ('kolkhoz', 'Worker and Kolkhoz Woman'), ('rear', 'Rear to Front')]
GAMES_LIST = [('plan1', 'I', 'Plan/1', 'Run an economy without money for five years.', 'Three minutes'),
              ('behind-jupiter', 'II', 'Behind Jupiter', 'An arcade shooter set in the world of USSR 2089.', 'Four minutes'),
              ('wither', 'III', 'Wither', 'Make the state wither away in twelve terms.', 'One decree a term')]


ART_WALL = [   # the experimental posters (assets/art/), 4:5, each linking to a page that goes further
    [('01-icarus', 'Storm heaven. Marx on the Paris Communards, 1871', '/uprisings/paris-commune-1871/'),
     ('02-read', 'Wages. Abolition of the wages system: Marx, Value, Price and Profit, 1865', '/archive/marx/'),
     ('03-plan', 'Produce for need, not for profit', '/models/world-plan/'), ('04-wedge', 'Escape velocity', '/futures/'),
     ('05-halftone', 'Wrestle the serpent', '/about/'), ('06-numbers', 'The rate of profit tends to fall: 15.2% in 1966, 4.7% in 2001', '/models/profit-rate/'),
     ('07-eye', 'The working men have no country. Workers of all countries, unite!', '/archive/marx/'), ('08-kaleido', 'Invariance', '/about/'),
     ('09-ask', 'Work. Consume. Stop.', '/calculators/'), ('10-grid', 'The history of all hitherto existing society is the history of class struggles', '/archive/')],
    [('11-strike', 'Strike. When we stop, it all stops', '/spectre/strikes/'), ('12-dead-labour', 'Dead labour. Capital is dead labour that only lives by sucking living labour', '/models/reproduction/'),
     ('13-warp', 'All that is solid melts', '/archive/marx/'), ('14-cybersyn', 'Planning is possible: Chile, 1971 to 1973', '/experiments/cybersyn/'),
     ('15-block', 'Build for people, not rent', '/plan/'), ('16-empires', 'Empires end. Paris, 18 March to 28 May 1871', '/uprisings/paris-commune-1871/'),
     ('17-earth', 'Repair the Earth', '/futures/repairing-the-earth/'), ('18-history', 'Make history. Men make their own history, but they do not make it as they please', '/uprisings/'),
     ('19-grave-diggers', 'Grave-diggers. The Communist Manifesto, 1848', '/archive/marx/'), ('20-launch', 'What a planned humanity could build', '/futures/')]]


def poster_wall(full=True):
    def row(items, rev):
        imgs = ''.join(f'<img src="/assets/{k}.webp" alt="Poster: {attr(a)}" style="--c: {SERIES[s][1]}" loading="lazy" decoding="async" width="210" height="263">' for k, s, a in items)
        dup = ''.join(f'<img src="/assets/{k}.webp" alt="" aria-hidden="true" style="--c: {SERIES[s][1]}" loading="lazy" decoding="async" width="210" height="263">' for k, s, a in items)
        return f'<div class="hm-pw{" rev" if rev else ""}">{imgs}{dup}</div>'
    leg = ''.join(f'<span style="--c: {c}">{dm()}{n}</span>' for n, c in SERIES.values())
    deco_imgs = ''.join(f'<img class="a3" src="/assets/p_deco_{k}.webp" alt="Poster, Deco series: {attr(t)}" style="--c: #B48CFF" loading="lazy" decoding="async" width="210" height="297">' for k, t in DECO_POSTERS)
    deco_row = f'<div class="hm-pw a3">{deco_imgs * 2}{deco_imgs.replace(" alt=", " alt=\"\" aria-hidden=\"true\" data-t=") * 2}</div>'
    dos = [p.name[len('tia_dossier_'):-4] for p in sorted((ROOT / 'assets' / 'posters').glob('tia_dossier_*.jpg'))]
    dos_imgs = ''.join(f'<img class="a3" src="/assets/p_dos_{k}.webp" alt="Poster, Dossiers: {attr(DISPLAY.get(k, k.title()))}" style="--c: #F3EDE5" loading="lazy" decoding="async" width="210" height="297">' for k in dos)
    dos_row = f'<div class="hm-pw a3 rev">{dos_imgs}{dos_imgs.replace(" alt=", " alt=\"\" aria-hidden=\"true\" data-t=")}</div>'
    dl = ' · '.join(f'<a href="/assets/posters/tia_deco_{k}.jpg" download>{esc(t)}</a>' for k, t in DECO_POSTERS)
    dl2 = ' · '.join(f'<a href="/assets/posters/tia_dossier_{k}.jpg" download>{esc(DISPLAY.get(k, k.title()))}</a>' for k in dos)
    if not full:   # the front page: the experimental posters, each a door into the page it advertises
        def arow(items, rev):
            one = lambda hide: ''.join(f'<a href="{h}" class="hm-art"{" tabindex=\"-1\" aria-hidden=\"true\"" if hide else ""}><img src="/assets/art/{k}.webp?v={_v("assets/art/" + k + ".webp")}" alt="{"" if hide else "Poster: " + attr(a)}" style="--c: #FF2A2A" loading="lazy" decoding="async" width="210" height="263"></a>' for k, a, h in items)
            return f'<div class="hm-pw{" rev" if rev else ""}">{one(False)}{one(True)}</div>'
        return f'<div class="hm-wall">{arow(ART_WALL[0], False)}{arow(ART_WALL[1], True)}</div>'
    return (f'<div class="hm-wall">{row(WALL[0], False)}{row(WALL[1], True)}{deco_row}{dos_row}</div>\n      <div class="hm-series">{leg}</div>\n'
            f'      <p class="hm-dl"><b>The Deco series, A3 at 300 dpi:</b> {dl}</p>\n      <p class="hm-dl"><b>The Dossiers, one for every Marxist:</b> {dl2}</p>')


def game_tiles(tag='div'):
    return ''.join(f'<a class="dk-panel" href="/arcade/{s}/" style="--c: {GAME_C[s]}"><div class="dk-flute"></div><div class="in"><span class="rn" aria-hidden="true">{rn}</span>'
                   f'<b>{n}</b><p>{line}</p><em>{meta} · Play →</em></div></a>' for s, rn, n, line, meta in GAMES_LIST)


def build_home(authors, works, cols, nm=None):
    marx = [a for a in authors if not a.get('nm')]
    atl = json.loads((ROOT / 'archive' / 'atlas.json').read_text(encoding='utf-8'))
    ticker = ''.join(f'<span><b>{i["y"]}</b> {esc(i["t"])} · {esc(i["p"])}</span>' for i in sorted((x for x in atl if x['k'] == 'event'), key=lambda x: x['y']))
    n_wa, n_te = sum(1 for i in atl if i['k'] == 'war'), len(json.loads((ROOT / 'assets' / 'atlas_regions.json').read_text(encoding='utf-8')))
    n_atlas, n_ev, n_pa, n_pe = len(atl), sum(1 for i in atl if i['k'] == 'event'), sum(1 for i in atl if i['k'] == 'party'), sum(1 for i in atl if i['k'] == 'person')
    own_nm = [w for p in (nm['people'] if nm else []) if not p.get('author') for w in p['works']]
    nh = sum(1 for w in list(works.values()) + own_nm if w['kind'] == 'hosted')
    n_other = len(nm['people']) if nm else 0
    nbib = sum(len(a.get('bib', [])) for a in authors)
    ntend = len({a['tendency'] for a in marx})
    legend = ''.join(f'<li style="--c: {TEND_C[k]}">{dm()}{n} · {sum(1 for a in marx if a["tendency"] == k)}</li>'
                     for k, n in deco.TEND_ORDER if any(a['tendency'] == k for a in marx))
    busts = '\n'.join(f'        <a href="{a["url"]}" style="--c: {TEND_C.get(a["tendency"], RED)}">{bust_img(a, a["alt"])}<span class="dk-plinth"></span>'
                      f'<span class="n">{esc(a["display"].split()[-1])}</span><span class="tg">{a["tg"]}</span></a>' for a in marx)
    col_rows = '\n      '.join(collection_row(c) for c in cols)
    start = [w for w in works.values() if w['kind'] == 'hosted' and w['id'] in ('marx-engels-1848-manifesto', 'engels-1880-socialism-utopian-scientific', 'luxemburg-1915-junius-pamphlet')]
    start.sort(key=lambda w: ['marx-engels-1848-manifesto', 'engels-1880-socialism-utopian-scientific', 'luxemburg-1915-junius-pamphlet'].index(w['id']))
    from_ = {a['slug']: a for a in authors}
    first = ''.join(f'<li><a class="dk-cr" href="{w["path"]}" style="--c: {TEND_C.get(from_[w["author"]]["tendency"], RED)}"><b>{esc(w["title"])}</b>'
                    f'<small>{esc(" and ".join(from_[s]["display"] for s in w["authors"]))} · {esc(w["year"])}</small><em>Read or listen →</em></a></li>' for w in start)
    manifesto = next((w['path'] for w in start if w['id'] == 'marx-engels-1848-manifesto'), '/archive/#texts')
    stats = ''.join(f'<div style="--c: {c}"><span>{t}</span><b>{n}</b></div>'
                    for n, t, c in [(len(marx), 'Marxists', RED), (n_other, 'Other thinkers', '#B48CFF'), (nh, 'Full texts', '#34CFB0'), (f'{nbib:,}', 'Works listed', '#F2C14E'),
                                    (n_ev + n_wa, 'Events and wars', '#F2C14E'), (n_te, 'Territories', '#FF9F43')])
    PATHS = [('Before Marx', '#B48CFF', 'The philosophy and early socialism that Marx inherited and fought with, from Plato to Proudhon.',
              ['plato-republic', 'aristotle-politics', 'spinoza-1677-ethics', 'kant-1785-groundwork', 'hegel-1817-logic', 'proudhon-1840-property', 'feuerbach-1841-essence-christianity']),
             ('The basics', RED, 'What Marxism says about history, classes and the state, in its founders\u2019 own words.',
              ['marx-engels-1848-manifesto', 'engels-1880-socialism-utopian-scientific', 'marx-1852-eighteenth-brumaire', 'engels-1886-feuerbach', 'marx-1875-gotha']),
             ('Political economy', '#F2C14E', 'How capital works, from the mills of Manchester to the world market.',
              ['engels-1845-condition-working-class', 'marx-1867-capital-1', 'engels-1878-landmarks-anti-duhring', 'kautsky-1912-gold-paper-currency', 'bukharin-1915-imperialism-world-economy']),
             ('War and revolution', '#FF6B3D', 'The collapse of the Second International and the revolutionary wave after 1917.',
              ['trotsky-1914-bolsheviki-world-peace', 'liebknecht-1915-main-enemy', 'luxemburg-1915-junius-pamphlet', 'lenin-1918-letter-american-workingmen', 'trotsky-1920-terrorism-communism']),
             ('Against the current', '#4DA3FF', 'Communists who broke with the official line from the left.',
              ['gorter-1903-articles', 'hilferding-1905-parliamentarianism-general-strike', 'liebknecht-1905-party-and-unions', 'gorter-1920-open-letter', 'kollontai-1921-workers-opposition'])]
    allw = dict(works)
    for p_ in (nm['people'] if nm else []):
        from_.setdefault(p_['slug'], p_)
        for w_ in p_['works']:
            allw.setdefault(w_['id'], w_)
    def short_year(y):
        m = re.match(r'c\. (\d+)(?:–\d+)? BC', str(y))
        return f'{m.group(1)} BC' if m else str(y)[:4]
    def path_card(title, c, blurb, ids):
        ws = [allw[i] for i in ids if i in allw and allw[i]['kind'] == 'hosted']
        li = ''.join(f'<li data-u="{w["path"]}"><a href="{w["path"]}"><img class="cv" src="{work_cover(w, from_)}" alt="" width="30" height="45" loading="lazy"><span class="y">{esc(short_year(w["year"]))}</span><span class="t">{esc(w["title"])}<small>{esc(from_[w["author"]]["display"])}</small></span></a></li>' for w in ws)
        return (f'<article class="hm-path" data-path style="--c: {c}"><h3>{esc(title)}</h3><p>{esc(blurb)}</p><ol>{li}</ol>'
                f'<p class="hm-path-f"><span data-count>{len(ws)} texts</span><a class="go" data-go href="{ws[0]["path"]}">Begin →</a></p></article>')
    paths = ''.join(path_card(*p) for p in PATHS)
    body = f"""<div class="dk-main">
  <section class="hm-hero">
    <div class="hm-cols">
      <div class="hm-g" data-atlas data-hero>{deco.pulsar_field()}<div class="at-globe hm-rev" role="img" aria-label="A globe on which the workers of the world rise city by city until the whole Earth is red: the imagined world revolution"></div></div>
      <div class="hm-t">
        <h1 class="hm-h1"><span>An Organization</span><span>for</span><span class="r">World Revolution</span></h1>
        <p class="dk-lede">Marx, Engels, Lenin and the communist left in full, in the order they were written. Next to them, maps and models of capitalism as it stands today, and our own writing and films on what to make of it.</p>
        <div class="hm-act"><a class="dk-btn" href="#start">Start reading</a><a class="dk-btn alt" href="/analysis/">See capital now</a></div>
        <form class="hm-q" role="search" action="/archive/" method="get"><label for="hm-q" class="sr">Search the archive</label><input id="hm-q" class="dk-input" name="q" type="search" autocomplete="off" placeholder="Search the archive"><button class="dk-btn alt" type="submit">Search</button></form>
        <div style="margin-top: 24px">{deco.thread()}</div>
        <p class="hm-links"><a href="/about/">What we stand for →</a><a href="/app/" data-app-link>Get the app: read offline →</a></p>
      </div>
      <div class="hm-m"><div class="hm-build" role="img" aria-label="Bust of Karl Marx assembling out of red hexagons"><img src="/assets/marx_hex.webp" alt="" width="1067" height="1357" loading="lazy" decoding="async"></div><span class="hm-plinth" aria-hidden="true"></span></div>
    </div>
  </section>
  <div class="dk-sec dly-wrap">{DAILY_BLOCK}</div>

  <section class="dk-sec" id="start">
    {sec_head('I', 'Start here', 'Five short reading lists, if you don\'t know where to begin. Whatever you\'ve read gets ticked off, on this device only.', RED)}
    <div class="hm-paths">{paths}</div>
  </section>

  <section class="dk-sec" id="index">
    {sec_head('II', 'The Marxists', f'{len(marx)} Marxists from {ntend} tendencies. Everything each of them is known to have written, by date.', RED, ('Full index', '/archive/'))}
    <ul class="hm-legend" aria-label="Tendencies">{legend}</ul>
    <div class="hm-busts">
{busts}
    </div>
  </section>

  <section class="dk-sec" id="now">
    {sec_head('III', 'Capital, now', 'What the texts describe, measured now. Each tool points to the reading behind it.', '#FF6B3D', ('All analysis', '/analysis/'))}
    <div class="hm-now">{''.join(f'<div class="hm-now-i" style="--c: {cc}"><a class="hm-now-a" href="{u}"><img src="/assets/games/hex/thumb_{th}.webp" alt="" width="800" height="450" loading="lazy"><b>{esc(n)}</b><span>{esc(m)}</span></a><p>Theory: <a href="{THEORY[u][0][0]}">{esc(THEORY[u][0][1])}</a></p></div>' for _, _, _, items in ANALYSIS for u, th, _, cc, n, _, m in items if u in THEORY and u != '/spectre/')}</div>
  </section>

  <section class="dk-sec" id="act">
    {sec_head('IV', 'What we make of it', 'Dispatches on Substack and films on YouTube.', '#34CFB0', ('Dispatches and films', '/dispatches/'))}
    <div class="hm-act2"><a class="hm-act2-f" href="/dispatches/#video"><img src="/assets/hex/thumb_fear_delight.webp" alt="Fear and Delight, film still" width="1280" height="720" loading="lazy"></a>
      <div><p>We write about the crisis, the war and the programme. We also make films, among them a serial about a Soviet Union where Bukharin was never shot. The writing goes out on Substack and the films on YouTube.</p>
      <p class="hm-act2-b"><a class="dk-btn" href="/dispatches/">Read the dispatches</a><a class="dk-btn alt" href="/dispatches/#video">Watch the films</a></p></div></div>
  </section>

  <section class="dk-sec" id="posters">
    {sec_head('V', 'Posters', 'Free to share. The Bolshevik cap is in the shop.', '#FF4FA3', ('Shop', '/shop/'))}
      {poster_wall(full=False)}
  </section>

</div>"""
    an_p = ROOT / 'analysis' / 'index.html'
    sheet_paths = [(t, c, bl, [allw[i] for i in ids if i in allw and allw[i]['kind'] == 'hosted']) for t, c, bl, ids in PATHS]
    body = body.replace('<div class="dk-main">', '<div class="dk-main cl-only">', 1) + sheet.home_body(
        authors, [x for x in works.values() if x['kind'] == 'hosted'], len(authors), deco.TEND_C, an_p.read_text(encoding='utf-8') if an_p.exists() else '',
        sheet_paths, poster_wall(full=False))
    out = page('Technical Invariance Authority', HOME_DESC, '/', body, css=HOME_CSS, script=False, active=None,
               scripts='<script src="/assets/atlas.js?v=' + _v('assets/atlas.js') + '" defer></script>\n' + sheet.assets())
    (ROOT / 'index.html').write_text(out, encoding='utf-8')


WATCH_CSS = """
.wt-feat { display: grid; grid-template-columns: minmax(0, 1.4fr) minmax(0, 1fr); gap: 36px; align-items: center; }
.wt-feat img, .wt-grid img { width: 100%; aspect-ratio: 16 / 9; object-fit: cover; }
.wt-feat h3, .wt-serial h3 { margin: 0; font-weight: 700; font-size: clamp(32px, 4vw, 52px); line-height: 0.95; letter-spacing: 0.06em; text-transform: uppercase; }
.wt-feat p, .wt-serial p { margin: 14px 0 0; font-size: 19px; }
.wt-frame { display: block; padding: 8px; border: 1px solid var(--c, var(--red)); }
.wt-serial { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 36px; }
.wt-serial .in { padding: 24px 26px 28px; }
.wt-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 26px 20px; }
.wt-grid a { display: flex; flex-direction: column; gap: 10px; }
.wt-grid .k { font-weight: 600; font-size: 12px; letter-spacing: 0.18em; text-transform: uppercase; color: var(--c); }
.wt-grid b { font-weight: 700; font-size: 20px; line-height: 1.2; letter-spacing: 0.04em; }
@media (max-width: 860px) { .wt-feat, .wt-serial { grid-template-columns: 1fr; } }
"""


def watch_sections():
    """The films: now a part of the Dispatches page."""
    yt = 'https://www.youtube.com/@Invariance_Tech'
    eps = [('I', 'The divergence'), ('II', 'The party of forty'), ('III', 'Administration of things'), ('IV', 'Behind Jupiter'), ('·', "Oppie's America, 1985")]
    ep_rows = ''.join(f'<a class="row" href="{yt}" style="--c: #4DA3FF"><span class="y" style="min-width: 44px">{n}</span><span class="ti">{t}</span><span class="ld"></span><span class="st" style="color: #4DA3FF">[PLAY ↗]</span></a>' for n, t in eps)
    more = [('thumb_audit_crisis.jpg', 'File', 'The Audit: Crisis', '#4DA3FF'), ('thumb_mamdani.jpg', 'Essay', 'The Three Betrayals of Zohran Mamdani', '#F2C14E'),
            ('thumb_remember.jpg', 'Edit', 'Remember, Remember', '#FF4FA3'), ('thumb_hearing.jpg', 'File', 'The Hearing', '#4DA3FF')]
    grid = ''.join(f'<a href="{yt}" style="--c: {c}"><span class="wt-frame"><img loading="lazy" decoding="async" src="/assets/hex/{img.replace('.jpg', '.webp')}" alt=""></span><span class="k">{k}</span><b>{t}</b></a>' for img, k, t, c in more)
    return f"""<section class="dk-sec" id="video">
    {sec_head('II', 'Films', 'Edits, essays and a serial, published on YouTube.', '#4DA3FF', ('Subscribe on YouTube', yt))}
    <div class="wt-feat" style="--c: #FF4FA3"><a class="wt-frame" href="{yt}"><img loading="lazy" decoding="async" src="/assets/hex/thumb_fear_delight.webp" alt="Fear and Delight, video thumbnail"></a>
      <div><h3>Fear &amp; Delight</h3><p>The revolution told as a love story and cut to music, from the barricades to spaceflight. Three minutes sixteen.</p><p><a class="dk-btn" href="{yt}" style="background: #FF4FA3">Watch now</a></p></div></div>
  </section>
  <section class="dk-sec">
    {sec_head('III', "Bukharin's USSR 2089", 'A serial set in a Soviet Union where Bukharin survived 1938.', '#4DA3FF')}
    <div class="wt-serial">
      <div class="dk-panel" style="--c: #4DA3FF"><div class="dk-flute"></div><div class="in"><h3>USSR 2089</h3><p>In our world, Stalin won and Bukharin was shot in 1938. In another world, he lived. In 2119, a physicist in Pasadena opened a channel between the worlds and received their history.</p><p><a class="dk-btn" href="{yt}" style="background: #4DA3FF">Watch the serial</a></p></div></div>
      <div><a class="wt-frame" href="{yt}" style="--c: #4DA3FF"><img loading="lazy" decoding="async" src="/assets/hex/thumb_ussr_trailer.webp" alt="USSR 2089 trailer thumbnail" style="width: 100%; aspect-ratio: 16 / 9; object-fit: cover"></a><div style="margin-top: 14px">{ep_rows}</div></div>
    </div>
  </section>
  <section class="dk-sec">
    {sec_head('IV', 'More films', 'Files, essays and edits.', '#F2C14E')}
    <div class="wt-grid">{grid}</div>
  </section>"""


def build_catalogue_json(authors, byslug, works, cols, nm=None):
    data = {
        'authors': [{'slug': a['slug'], 'name': a['display'], 'short': a['short'], 'years': html.unescape(a['yr']),
                     'tg': ('NON-MARXISTS · ' + a['grp']['title'].upper()) if a.get('grp') else a['tg'],
                     'role': html.unescape(a['role']), 'img': a['img'], 'url': a['url']} for a in authors],
        'works': [{'id': w['id'], 'title': w['title'], 'sub': w.get('subtitle', ''), 'year': w['year'],
                   'authors': w['authors'], 'kind': w['kind'], 'url': work_href(w), 'lang': w.get('lang', 'en'),
                   'soon': soon_label(w['soon'], short=True) if w.get('soon') and w['kind'] != 'hosted' else ''}
                  for w in sorted(works.values(), key=lambda w: (year0(w['year']), w['title']))],
        'collections': [{'code': c['code'], 'title': c['title'], 'url': c.get('url', '')} for c in cols],
    }
    if nm:
        data['authors'] += [{'slug': p['slug'], 'name': p['name'], 'short': p['short'], 'years': p['years'],
                             'tg': 'NON-MARXISTS · ' + p['grp']['title'].upper(), 'role': p['role'], 'img': p['img'], 'url': p['url']}
                            for p in nm['people'] if not p.get('author')]
        data['works'] += [{'id': w['id'], 'title': w['title'], 'sub': w.get('subtitle', ''), 'year': w['year'],
                           'authors': w['authors'], 'kind': w['kind'], 'url': work_href(w), 'lang': w.get('lang', 'en'), 'soon': ''}
                          for p in nm['people'] if not p.get('author') for w in p['works']]
    (ROOT / 'archive' / 'catalogue.json').write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')


def build_search_index(authors, works, nm=None):
    """assets/search.json for the search box in the header: people, works, collections, atlas marks, territories and pages."""
    out = []
    marx = [a for a in authors if not a.get('nm')]
    for a in marx:
        out.append({'t': a['display'], 's': a['tg'], 'y': re.split(r'\D', a['yr'])[0], 'u': a['url'], 'c': TEND_C.get(a['tendency'], RED), 'g': 'Marxists'})
    for p in (nm['people'] if nm else []):
        out.append({'t': p['name'], 's': p['grp']['title'], 'y': (p.get('years') or '')[:4], 'u': p['url'], 'c': GROUP_C.get(p['grp']['slug'], IVORY), 'g': 'Other thinkers'})
    by = {a['slug']: a for a in authors}
    for w in sorted(works.values(), key=lambda w: w['id']):
        a = by.get(w['author'])
        if not a:
            continue
        who = ' and '.join(by[s]['display'] for s in w.get('authors', [w['author']]) if s in by)
        if w['kind'] == 'hosted':
            out.append({'t': w['title'], 's': who, 'y': str(w['year'])[:4], 'u': w['path'], 'c': TEND_C.get(a.get('tendency'), RED), 'g': 'Texts here'})
        elif w.get('url'):
            out.append({'t': w['title'], 's': who + ' · linked', 'y': str(w['year'])[:4], 'u': w['url'], 'c': '#ABA097', 'g': 'Linked works'})
    for p in (nm['people'] if nm else []):
        for w in p['works']:
            if w['kind'] == 'hosted':
                out.append({'t': w['title'], 's': p['name'], 'y': str(w['year'])[:4], 'u': w['path'], 'c': GROUP_C.get(p['grp']['slug'], IVORY), 'g': 'Texts here'})
    atl = json.loads((ROOT / 'archive' / 'atlas.json').read_text(encoding='utf-8'))
    kc = {'event': '#F2C14E', 'war': IVORY, 'party': '#34CFB0'}
    for i in atl:
        if i['k'] in kc:
            out.append({'t': i['t'], 's': i['p'], 'y': str(i['y']), 'u': '/atlas/#' + i['id'], 'c': kc[i['k']], 'g': 'Atlas'})
    for r in json.loads((ROOT / 'assets' / 'atlas_regions.json').read_text(encoding='utf-8')):
        out.append({'t': r['n'], 's': f"{r['y0']}–{'today' if r['y1'] >= 2026 else r['y1']}", 'y': str(r['y0']), 'u': '/atlas/#t-' + r['id'], 'c': r['c'], 'g': 'Territories'})
    for t, u in [('Archive · Index of Marxists', '/archive/'), ('Atlas', '/atlas/'), ('Dispatches and films', '/dispatches/'), ('Films', '/dispatches/#video'), ('Analysis: capital now', '/analysis/'), ('The map of capital', '/spectre/capital/'), ('Chokepoints', '/spectre/chokepoints/'), ('Class struggle monitor: strikes worldwide', '/spectre/strikes/'), ('Planning engine', '/plan/'), ('Spectre', '/spectre/'), ('The galaxy', '/archive/galaxy/'),
                 ('Shop', '/shop/'), ('About', '/about/'), ('The app', '/app/'), ('Timeline', '/timeline/'), ('Make history: a poster or wallpaper', '/make/'), ('Influence map: who shaped whom (in Spectre)', '/spectre/'), ('Word trends', '/archive/#trends'), ('How much of your day is unpaid? Calculator', '/calculators/#unpaid'), ('Labour-time pricer', '/calculators/#labour'), ('Strike fund calculator', '/calculators/#strike'), ('Protest safety', '/safety/'), ('Receive a text shared offline', '/share/'), ('Anatomy of an uprising', '/uprisings/'), ('The Paris Commune, day by day', '/uprisings/paris-commune-1871/'), ('October 1917, hour by hour', '/uprisings/october-1917/'), ('The German Revolution, 1918–19', '/uprisings/german-revolution-1918/'), ('The occupation of the factories, 1920', '/uprisings/turin-1920/'), ('The Hungarian Republic of Councils, 1919', '/uprisings/hungary-1919/'), ('The Shanghai uprising, 1927', '/uprisings/shanghai-1927/'), ('The May Days in Barcelona, 1937', '/uprisings/barcelona-1937/'), ('The Hungarian workers\' councils, 1956', '/uprisings/hungary-1956/'), ('Planning engine: plan the economy', '/plan/'), ('Build a drone: TIA-3 camera drone', '/experiments/drone/'), ('Cybersyn: a planning network for co-ops', '/experiments/cybersyn/'), ('Borders through time: the USSR, China, France and more', '/atlas/borders/'), ('Spectre: link analysis of the archive', '/spectre/'), ('The map of capital: the 500 biggest US companies', '/spectre/capital/'), ('Chokepoints: where a strike ripples furthest', '/spectre/chokepoints/'), ('The class struggle monitor: strikes, unions, wages', '/spectre/strikes/'), ('Find the best plan: Kantorovich optimiser', '/plan/#best'), ('The galaxy: every paragraph by meaning', '/archive/galaxy/'), ('Posters', '/#posters'), ('The world revolution, imagined', '/atlas/#revolution'), ('German originals of Marx and Engels', WK_URL)]:
        out.append({'t': t, 's': '', 'y': '', 'u': u, 'c': RED, 'g': 'Pages'})
    for t, s, u in [('Dark theme', 'Setting', '#do-theme-dark'), ('Light theme', 'Setting', '#do-theme-light'), ('Paper theme', 'Setting', '#do-theme-paper'),
                    ('High contrast', 'Setting', '#do-theme-contrast'), ('Display and language', 'Setting', '#do-settings')] + \
                   [(f'Language: {n}', 'Setting', f'#do-lang-{k}') for k, n in [('en', 'English'), ('es', 'Español'), ('fr', 'Français'), ('de', 'Deutsch'), ('pt', 'Português'), ('hi', 'हिन्दी')]]:
        out.append({'t': t, 's': s, 'y': '', 'u': u, 'c': IVORY, 'g': 'Actions'})
    (ROOT / 'assets' / 'search.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    return len(out)


def build_sitemap(authors, works, cols, ws=(), nm=None):
    urls = ['/', '/archive/', '/atlas/', '/dispatches/', '/analysis/', '/shop/', '/about/', '/app/', '/timeline/', '/make/', '/calculators/', '/safety/', '/uprisings/', '/uprisings/paris-commune-1871/', '/uprisings/october-1917/', '/uprisings/german-revolution-1918/', '/uprisings/turin-1920/', '/uprisings/hungary-1919/', '/uprisings/shanghai-1927/', '/uprisings/barcelona-1937/', '/uprisings/hungary-1956/', '/plan/', '/archive/galaxy/', '/atlas/borders/', '/spectre/', '/spectre/capital/', '/spectre/chokepoints/', '/spectre/strikes/']
    urls += [a['url'] for a in authors]
    urls += [a['url'] + 'works/' for a in authors if a.get('bib')]
    urls += [w['path'] for w in sorted(works.values(), key=lambda w: w['id']) if w['kind'] == 'hosted']
    urls += [c['url'] for c in cols if c.get('url', '').startswith('/')]
    if nm:
        own = [p for p in nm['people'] if not p.get('author')]
        urls += [p['url'] for p in own] + [w['path'] for p in own for w in p['works'] if w['kind'] == 'hosted']
    if ws:
        urls += [WK_URL] + [w['path'] for w in ws]
    body = '\n'.join(f'  <url><loc>{SITE}{u}</loc></url>' for u in urls)
    (ROOT / 'sitemap.xml').write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}\n</urlset>\n',
        encoding='utf-8')
    return len(urls)


# ---------------------------------------------------------------- complete works (bibliographies)

BIB_BASE = {
    'gegenstandpunkt': 'https://de.gegenstandpunkt.com/',
    'hegel': 'https://www.marxists.org/reference/archive/hegel/',
    'lenin': 'https://www.marxists.org/archive/lenin/works/',
    'trotsky': 'https://www.marxists.org/archive/trotsky/',
    'liebknecht': 'https://www.marxists.org/archive/liebknecht-k/',
    'lassalle': 'https://www.marxists.org/archive/lassalle/',
    'plekhanov': 'https://www.marxists.org/archive/plekhanov/',
    'pannekoek': 'https://www.marxists.org/archive/pannekoe/',
    'mattick': 'https://www.marxists.org/archive/mattick-paul/',
    'kollontai': 'https://www.marxists.org/archive/kollonta/',
}
BIB_SOURCE = {
    'gramsci': 'Gramsci\'s writings in English on the Marxists Internet Archive, from his articles of 1916 to the letters from prison, with selections from the Prison Notebooks. Links open the Marxists Internet Archive.',
    'gegenstandpunkt': 'GegenStandpunkt\'s books in German and English, its first issue of March 1992 and the issues since 2024 with every article in them. Links open the publisher\'s own site, where the journal archive lists every issue since 1992 and the article archive can be searched; the Marxistische Gruppe\'s paper MSZ has its own archive there.',
    'hegel': 'Hegel\'s principal writings and lecture courses. Links open the Hegel section of the Marxists Internet Archive.',
    'marx': 'Every item in the 50 volumes of the Marx-Engels Collected Works: books, articles, manuscripts, speeches and letters, by date. Links open the Marxists Internet Archive\'s index for that year; texts in the public domain open here.',
    'engels': 'Every item in the 50 volumes of the Marx-Engels Collected Works: books, articles, manuscripts, speeches and letters, by date. Links open the Marxists Internet Archive\'s index for that year; texts in the public domain open here.',
    'lafargue': 'Every work in the Lafargue section of the Marxists Internet Archive. The Right to Be Lazy and the essays printed with it in 1907 are here in full.',
    'kautsky': 'Every work in the Kautsky section of the Marxists Internet Archive.',
    'plekhanov': 'Every work in the Plekhanov section of the Marxists Internet Archive.',
    'lenin': 'Every entry in the date index of the Lenin Internet Archive, which follows the Collected Works. Works in several parts are listed once.',
    'trotsky': 'Every work in the Trotsky index of the Marxists Internet Archive.',
    'luxemburg': 'Every work in the Luxemburg section of the Marxists Internet Archive.',
    'liebknecht': 'Every work in the Liebknecht section of the Marxists Internet Archive.',
    'lassalle': 'Every work in the Lassalle section of the Marxists Internet Archive, English and German.',
    'bukharin': 'Every work in the Bukharin library of the Marxists Internet Archive.',
    'zetkin': 'Every work in the Zetkin section of the Marxists Internet Archive. Those printed in English in her lifetime are here in full, most of them in her Articles and Speeches.',
    'kollontai': 'Every work in the Kollontai section of the Marxists Internet Archive.',
    'gorter': 'Every work in the Gorter section of the Marxists Internet Archive. Those printed in English in his lifetime are here in full.',
    'pannekoek': 'Every work in the Pannekoek section of the Marxists Internet Archive.',
    'mattick': 'Every work in the Mattick section of the Marxists Internet Archive.',
    'hilferding': 'Every work in the Hilferding section of the Marxists Internet Archive.',
    'damen': 'Every work in the Damen section of the Marxists Internet Archive.',
    'bordiga': 'Every English translation in the Bordiga section of the Marxists Internet Archive, the major post-war texts translated on the International Communist Party\'s site and on libcom, and the Italian originals on the Marxists Internet Archive that have no English version yet. His writings run to thousands of articles; more will be filed here as they are translated.',
}
MONTHS = {m: i for i, m in enumerate(['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'], 1)}
MON_NAME = ['', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


def tnorm(t):
    return ''.join(c for c in t.lower() if c.isalnum())


def load_bibliography(a, byslug):
    f = CONTENT / 'bibliography' / f'{a["slug"]}.tsv'
    if not f.exists():
        return []
    base = BIB_BASE.get(a['slug'], f'https://www.marxists.org/archive/{a["slug"]}/')
    hosted = [w for o in byslug.values() for w in o['works'] if w['kind'] == 'hosted' and a['slug'] in w['authors']]
    hn = [(tnorm(w['title']), w) for w in hosted]
    items = []
    for line in f.read_text(encoding='utf-8').splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        cols = line.split('\t')
        y, t, u = cols[0], cols[1], cols[2]
        kind = cols[3] if len(cols) > 3 and cols[3] else ('letter' if re.match(r'(A )?Letters? (to|from)', t) else 'work')
        if u.startswith('~'):
            u = base + u[1:]
        elif u.startswith('/'):
            u = 'https://www.marxists.org' + u
        d = ''
        m = re.search(r'/works/\d{4}/([a-z]{3})/(\d\d)', u) if a['slug'] == 'lenin' else None
        if m and m.group(1) in MONTHS:
            day = int(m.group(2))
            d = (f'{day} ' if day else '') + MON_NAME[MONTHS[m.group(1)]]
        item = {'y': int(re.search(r'\d{4}', y).group()), 't': t, 'u': u, 'k': kind, 'd': d, 'h': None}
        n = tnorm(t)
        for hk, w in hn:
            if len(hk) >= 10 and (n == hk or n.startswith(hk)) and kind == 'work':
                item['h'] = w
                item['u'] = w['path']
                break
        items.append(item)
    items.sort(key=lambda i: i['y'])
    return items


AU_CSS = """
.au-3s { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 18px; }
.au-3 { display: flex; flex-direction: column; gap: 10px; min-height: 220px; padding: 24px 22px; background: rgba(11, 4, 4, 0.82); border: 1px solid var(--line); border-top: 3px solid var(--c); color: var(--ink); transition: transform 0.2s, box-shadow 0.2s; }
.au-3:hover { transform: translateY(-4px); box-shadow: 0 0 30px -8px var(--c); color: var(--ink); }
.au-3 { position: relative; padding-left: 150px !important; }
.au-3 .cv3 { position: absolute; left: 20px; top: 24px; width: 110px; height: auto; box-shadow: 0 10px 30px rgba(0, 0, 0, 0.7), 0 0 0 1px var(--line); }
@media (max-width: 500px) { .au-3 { min-height: 0; padding-left: 112px !important; } .au-3 .cv3 { left: 16px; top: 20px; width: 80px; } .au-3 b { font-size: 21px; } }
.au-3 .y { font-family: var(--mono); font-size: 13px; letter-spacing: 0.1em; color: var(--c); }
.au-3 b { font-weight: 700; font-size: 26px; line-height: 1.08; letter-spacing: 0.02em; color: #FFFFFF; }
.au-3 .s { font-family: var(--serif); font-size: 16px; line-height: 1.5; color: var(--mute); }
.au-3 .go { margin-top: auto; font-family: var(--mono); font-size: 12px; letter-spacing: 0.12em; text-transform: uppercase; color: var(--mute); }
.au-3 .go.here { color: var(--c); }
@media (max-width: 900px) { .au-3s { grid-template-columns: 1fr; } }
.au-role { font-family: var(--serif); font-weight: 400; color: var(--mute); }

.au-h1 { margin: 18px 0 0; font-size: clamp(36px, 5vw, 76px); line-height: 0.95; }
.au-role { margin: 20px 0 0; max-width: 640px; font-size: 20px; }
.au-links { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 22px; }
.au-links .au-wk { margin-left: 0; }
.au-mia { margin: 16px 0 0; font-weight: 600; font-size: 14px; letter-spacing: 0.16em; text-transform: uppercase; }
.au-legend { margin: 14px 0 0; font-weight: 600; font-size: 13px; letter-spacing: 0.12em; text-transform: uppercase; color: var(--dim); }
.au .sec-h { --c: inherit; }
.au-hero { position: relative; margin: 0 calc(50% - 50vw); padding: 0 calc(50vw - 50%) 56px; isolation: isolate; }
.au-hero::before { content: ""; position: absolute; inset: 0 0 0 30%; z-index: -2; background: var(--bg) 70% 30% / cover no-repeat; filter: saturate(1.05) contrast(1.05); }
.au-hero::after { content: ""; position: absolute; inset: 0; z-index: -1;
  background: linear-gradient(90deg, #000 0%, #000 30%, rgba(0, 0, 0, 0.9) 50%, rgba(0, 0, 0, 0.72) 74%, rgba(0, 0, 0, 0.42) 100%),
              linear-gradient(0deg, #000 0%, rgba(0, 0, 0, 0) 32%), linear-gradient(180deg, #000 0%, rgba(0, 0, 0, 0) 22%); }
.au-hero .au-grid { align-items: center; }
.au-hero .au-img { isolation: isolate; }
.au-hero .au-img::before { content: ""; position: absolute; inset: 6% 4% 26px; z-index: -1; border-radius: 999px 999px 0 0; border: 2px solid var(--c); box-shadow: 0 0 0 10px #000, 0 0 0 12px var(--c); opacity: 0.55; }
@media (max-width: 860px) { .au-hero::before { inset: 0; opacity: 0.5; } .au-hero::after { background: linear-gradient(0deg, #000 10%, rgba(0, 0, 0, 0.7) 60%, rgba(0, 0, 0, 0.55) 100%); } }
"""
CW_OLD_CSS = """
.cw-bar { position: sticky; top: 68px; z-index: 5; display: flex; flex-wrap: wrap; gap: 10px; align-items: center; padding: 14px 0; background: rgba(12, 7, 8, 0.96); border-bottom: 1px solid #3A2326; }
.cw-bar input { flex: 1 1 280px; min-width: 0; min-height: 48px; box-sizing: border-box; padding: 0 14px; background: #090506; border: 2px solid #3A2326; color: #F2ECE4; font-family: Inter, sans-serif; font-size: 17px; }
.cw-bar .cnt { font-size: 13px; letter-spacing: 0.12em; color: #A89C95; }
.cw-jump { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 18px; }
.cw-jump a { padding: 5px 9px; border: 1px solid #3A2326; background: rgba(9, 5, 6, 0.7); font-size: 12px; letter-spacing: 0.1em; color: #CFC4BC; }
.cw-jump a:hover { border-color: #E8222A; color: #FF5A60; }
.cw-y { margin-top: 36px; scroll-margin-top: 150px; }
.cw-y h2 { margin: 0; display: flex; justify-content: space-between; align-items: baseline; gap: 12px; border-bottom: 1px solid #3A2326; padding-bottom: 8px; font-family: 'JetBrains Mono', ui-monospace, monospace; font-weight: 400; font-size: 28px; color: #FF5A60; }
.cw-y h2 span { font-size: 12px; letter-spacing: 0.12em; color: #A89C95; }
.cw { list-style: none; margin: 0; padding: 0; columns: 2 440px; column-gap: 44px; }
.cw li { break-inside: avoid; display: flex; gap: 12px; padding: 7px 0; border-bottom: 1px solid #1E1214; font-size: 15.5px; line-height: 1.4; }
.cw li .d { flex: 0 0 56px; padding-top: 3px; font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 12px; letter-spacing: 0.04em; color: #8A7B75; }
.cw li a { color: #E6DDD3; }
.cw li a:hover { color: #FF5A60; }
.cw li.l a { color: #B3A79F; }
.cw li b { margin-left: 8px; font-family: 'JetBrains Mono', ui-monospace, monospace; font-weight: 400; font-size: 11px; letter-spacing: 0.12em; color: #39D98A; }
.no-letters .cw li.l { display: none; }
.cw-y[hidden], .cw li[hidden] { display: none; }
.au-cw { display: inline-flex; align-items: center; gap: 12px; margin-top: 22px; min-height: 52px; padding: 0 20px; background: #C81D25; color: #FFFFFF; font-family: Inter, sans-serif; font-weight: 800; font-size: 17px; }
.au-cw:hover { background: #E8222A; color: #FFFFFF; }
.au-wk { margin-left: 10px; background: transparent; border: 2px solid #C81D25; }
.au-wk:hover { background: rgba(200, 29, 37, 0.18); }
@media (max-width: 560px) { .au-wk { margin-left: 0; } }
.au-cw small { font-family: 'JetBrains Mono', ui-monospace, monospace; font-weight: 400; font-size: 13px; letter-spacing: 0.1em; opacity: 0.85; }
"""


def build_complete_works(a, byslug):
    items = a['bib']
    if not items:
        return
    nl = sum(1 for i in items if i['k'] == 'letter')
    years = sorted({i['y'] for i in items})
    groups = {}
    for i in items:
        groups.setdefault(i['y'], []).append(i)
    secs = []
    for y in years:
        rows = []
        for i in groups[y]:
            cls = ' class="l"' if i['k'] == 'letter' else ''
            tag = '<b>READ</b>' if i['h'] else ''
            rows.append(f'<li{cls}><span class="d">{esc(i["d"])}</span><a href="{attr(i["u"])}">{esc(i["t"])}</a>{tag}</li>')
        secs.append(f'<section class="cw-y" id="y{y}"><h2>{y}<span>{len(groups[y])} ITEM{"S" if len(groups[y]) != 1 else ""}</span></h2><ul class="cw">{"".join(rows)}</ul></section>')
    decades = sorted({y // 10 * 10 for y in years})
    jump = ''.join(f'<a href="#y{next(y for y in years if y // 10 * 10 == d)}">{d}s</a>' for d in decades)
    letters_btn = (f'<button type="button" class="chip on" id="cw-letters" aria-pressed="true">LETTERS<span>{nl:,}</span></button>' if nl else '')
    body = f"""<section style="position: relative; border-bottom: 1px solid #2B1B1D">
  <div class="wrap" style="position: relative; z-index: 1; padding-top: 26px; padding-bottom: clamp(36px, 4vw, 56px)">
    {crumbs(*([('ARCHIVE', '/archive/')] + ([('NON-MARXISTS', NM_HOME)] if a.get('nm') else []) + [(a['short'], a['url']), ('COMPLETE WORKS', None)]))}
    <span class="tag" style="margin-top: 22px">SUBJECT {a['num']} · COMPLETE WORKS</span>
    <h1 class="dh it-glitch shade" style="margin: 18px 0 0; font-size: clamp(34px, 4.6vw, 72px); line-height: 0.98; color: #F2ECE4">{a['name']}</h1>
    <p class="src shade">{len(items):,} ITEMS · {len(items) - nl:,} WORKS{f' · {nl:,} LETTERS' if nl else ''} · {years[0]} — {years[-1]}</p>
    <p class="shade" style="margin: 20px 0 0; max-width: 760px; padding: 14px 16px; background: rgba(9, 5, 6, 0.72); border-left: 2px solid #E8222A; font-size: 17px; color: #ECE4DC">{esc(BIB_SOURCE.get(a['slug'], ''))}</p>
    {f'<p class="mn shade" style="margin: 14px 0 0; font-size: 14px; letter-spacing: 0.1em"><a href="{WK_URL}" style="color: #FF5A60">THE GERMAN ORIGINALS · {a["wk"]:,} TEXTS →</a></p>' if a.get('wk') else ''}
    <nav class="cw-jump mn" aria-label="Jump to decade">{jump}</nav>
  </div>
</section>

<section class="grid-bg" style="position: relative; background-color: rgba(12, 7, 8, 0.9)">
  <div class="wrap" style="padding-bottom: clamp(56px, 7vw, 96px)">
    <div class="cw-bar mn" role="search">
      <label for="cw-q" class="sr" style="position: absolute; left: -9999px">Filter titles</label>
      <input id="cw-q" type="search" placeholder="Filter {len(items):,} titles" autocomplete="off">
      {letters_btn}
      <span class="cnt" id="cw-count" aria-live="polite">{len(items):,} SHOWN</span>
    </div>
    {''.join(secs)}
    <div class="pn mn"><a href="{a['url']}">← {a['short']} DOSSIER</a><a href="/archive/">INDEX OF MARXISTS →</a></div>
  </div>
</section>"""
    title = f'{a["display"]}: Complete Works · TIA Archive'
    desc = f'All {len(items):,} works and letters by {a["display"]}, {years[0]}–{years[-1]}, listed by date with links to every text.'
    out = page(title, desc, a['url'] + 'works/', body, current_label=f'/ARCHIVE/{a["short"]}/WORKS',
               bg=POSTER[a['slug']])
    d = ROOT / 'archive' / a['slug'] / 'works'
    d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(out, encoding='utf-8')


def build_bibliography_json(authors):
    slugs = [a['slug'] for a in authors]
    rows = []
    for ai, a in enumerate(authors):
        for i in a['bib']:
            u = i['u']
            if u.startswith('https://www.marxists.org/'):
                u = '~' + u[len('https://www.marxists.org/'):]
            rows.append([ai, i['y'], i['t'], u, 1 if i['k'] == 'letter' else 0])
    (ROOT / 'archive' / 'bibliography.json').write_text(
        json.dumps({'a': slugs, 'i': rows}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    return len(rows)


def build_dispatches():
    body = f"""<div class="dk-main">
  <section class="dk-hero">
    <p class="dk-kick" style="color: #34CFB0">{dm('#34CFB0')}V · Dispatches{dm('#34CFB0')}</p>
    <h1 class="dk-h1">Dispatches</h1>
    <p class="dk-lede">Our writing, newest first, then our films.</p>
    <div style="margin: 18px 0 0">{deco.thread(2)}</div>
    <p class="src" data-dispatches-count style="margin: 0">Technical Invariance Authority on Substack</p>
    <div class="hm-act" style="display: flex; flex-wrap: wrap; justify-content: center; gap: 12px"><a class="dk-btn" href="{SUBSTACK}/subscribe" target="_blank" rel="noopener" style="background: #34CFB0">Subscribe by email</a><a class="dk-btn alt" href="{SUBSTACK}/" target="_blank" rel="noopener">Open on Substack ↗</a></div>
  </section>
  <section class="dk-sec">
    {sec_head('I', 'The file', 'Every post, newest first.', '#34CFB0')}
    <div class="dsp-grid" data-dispatches aria-busy="true">{DSP_WAIT}</div>
  </section>
  {watch_sections()}
</div>"""
    out = page('Dispatches · Technical Invariance Authority',
               'Writing and films from the Technical Invariance Authority. Essays on the crisis, the war and the programme, and the USSR 2089 serial.',
               '/dispatches/', body, css=DSP_CSS + WATCH_CSS, script=False, active='Dispatches',
               scripts='<script src="/assets/dispatches.js" defer></script>\n')
    d = ROOT / 'dispatches'
    d.mkdir(exist_ok=True)
    (d / 'index.html').write_text(out, encoding='utf-8')


ABOUT_CSS = """
.ab-who { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; align-items: start; margin-bottom: 28px; }
.ab-who figure { margin: 0; border: 1px solid rgba(241,238,234,.25); }
.ab-who img { display: block; width: 100%; height: auto; filter: grayscale(.15) contrast(1.04); }
@media (max-width: 640px) { .ab-who { grid-template-columns: 1fr; } }
.ab-wrap { max-width: 1100px; margin: 0 auto; }
.ab-grid { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 18px; margin-top: 26px; }
.ab-card { background: #0D0D0D; border: 1px solid #262626; padding: 26px 26px 28px; background-image: linear-gradient(135deg, var(--c, var(--red)) 0 10px, transparent 10px); background-repeat: no-repeat; }
.ab-card h3 { margin: 0 0 10px; font-size: 26px; line-height: 1.1; color: #FFFFFF; }
.ab-card .k { display: block; margin-bottom: 14px; font-family: var(--mono); font-size: 12px; color: var(--c, var(--red)); }
.ab-card p, .ab-prose p { margin: 0 0 12px; font-family: var(--serif); font-weight: 400; font-size: 18px; line-height: 1.6; color: #D9D2C9; }
.ab-card p:last-child, .ab-prose p:last-child { margin-bottom: 0; }
.ab-prose { max-width: 44em; margin-top: 22px; }
.ab-prose a, .ab-card a { color: #FFFFFF; border-bottom: 1px solid #4A403C; }
.ab-prose a:hover, .ab-card a:hover { border-color: #FFFFFF; }
.ab-look { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 18px; margin-top: 26px; }
.ab-look figure { margin: 0; background: #0D0D0D; border: 1px solid #262626; }
.ab-look .sw { position: relative; height: 150px; overflow: hidden; border-bottom: 1px solid #262626; background: #000000; }
.ab-look figcaption { padding: 20px 22px 24px; }
.ab-look figcaption b { display: block; margin-bottom: 8px; font-family: var(--head); font-weight: 400; font-size: 22px; color: #FFFFFF; }
.ab-look figcaption span { display: block; font-family: var(--serif); font-weight: 400; font-size: 17px; line-height: 1.55; color: #D9D2C9; }
.sw-poster { background: #FF2A2A !important; }
.sw-poster i { position: absolute; background: #000000; }
.sw-poster i:nth-child(1) { left: -10%; top: 58%; width: 120%; height: 26px; transform: rotate(-14deg); }
.sw-poster i:nth-child(2) { left: 18%; top: 14%; width: 70px; height: 70px; border-radius: 50%; background: #F2ECE4; }
.sw-poster i:nth-child(3) { right: 12%; top: 0; width: 18px; height: 100%; transform: skewX(-18deg); }
.sw-pulsar img { position: absolute; left: 50%; top: 50%; width: 230px; max-width: none; transform: translate(-50%, -50%); opacity: 0.95; }
.sw-cut img { position: absolute; left: 50%; top: 50%; width: 120px; transform: translate(-50%, -50%); }
.ab-links { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 22px; }
@media (max-width: 900px) { .ab-grid, .ab-look { grid-template-columns: minmax(0, 1fr); } }
"""

ABOUT_POSITIONS = [
    ('#FF2A2A', 'Invariance', 'Marxism has been one theory since 1848', [
        'The theory came into the world complete, with the Communist Manifesto. We don\'t think each generation gets to revise it or bring it up to date. The world keeps changing, and the theory is there to explain how; it doesn\'t change along with it.',
        'That\'s where our name comes from. It\'s also why the archive runs in date order: read it straight through and you can see for yourself who kept to the theory and where people let it go.']),
    ('#F2C14E', 'Russia', 'October was defeated, and what came after was capitalism', [
        'October 1917 was a workers\' revolution. Once the German revolution was beaten it was left on its own, and by the middle of the 1920s it had been undone from the inside, under the slogan of socialism in one country.',
        "What the USSR built after that was capitalism: wage labour, commodities and accumulation, mostly run by the state. We say the same of the other states that have ruled in the movement\'s name. They\'re in the atlas because their history is part of ours, defeats included, not because we think they were socialist."]),
    ('#34CFB0', 'Elections', 'We don\'t vote and we don\'t stand candidates', [
        'Parliament is one of the ways the bourgeoisie rules. We don\'t run for it, we don\'t tell anyone how to vote, and we don\'t believe socialism can be voted in. This goes back to the Italian left, which organised in 1919 as the abstentionist fraction of the Socialist Party and founded the Communist Party of Italy at Livorno two years later.',
        'The working class takes power through its own struggle, led by its party, in a revolution. Not at the ballot box.']),
    ('#FF6B3D', 'Popular fronts', 'No blocs with bourgeois parties, anti-fascist ones included', [
        'Democracy and fascism are both ways for capital to run things. In the 1930s the popular fronts tied workers to their own bosses in the name of saving democracy, and marched them into the Second World War.',
        'So we won\'t join a bloc with any bourgeois party, whatever it says it\'s fighting for. The working class has to act as a class, on its own programme.']),
]


def build_about(byslug=None):
    cards = ''
    for c, k, h, ps in ABOUT_POSITIONS:
        paras = ''.join(f'<p>{esc(x)}</p>' for x in ps)
        cards += f'<article class="ab-card" style="--c: {c}"><span class="k">{esc(k)}</span><h3>{esc(h)}</h3>{paras}</article>'
    body = f"""<div class="dk-main">
  <section class="dk-hero">
    <p class="dk-kick">{dm()}About{dm()}</p>
    <h1 class="dk-h1">About the Authority</h1>
    <p class="dk-lede">We run an open archive of Marxist writing from every current, put real numbers on how capitalism works today, and publish our own writing and films. Politically we come from the communist left: the tradition of the Italian left and Amadeo Bordiga.</p>
  </section>
  <section class="dk-sec ab-wrap" id="who">
    {sec_head('I', 'Who we are', 'Two of us in Beijing, and the people we don’t name.', RED)}
    <div class="ab-who">
      <figure><img src="/assets/about/founders-1.webp?v={_v('assets/about/founders-1.webp')}" alt="The two founders of the Authority, faces hidden, one lighting the other’s cigarette by a concrete building" width="679" height="626" loading="lazy"></figure>
      <figure><img src="/assets/about/founders-2.webp?v={_v('assets/about/founders-2.webp')}" alt="The two founders, faces hidden, smoking against a concrete wall" width="687" height="633" loading="lazy"></figure>
    </div>
    <div class="ab-prose">
      <p>That’s us. We started the Authority together and we live in Beijing, which is where most of this site gets written, built and edited. We’re happy for you to know the city. We’d rather you didn’t know our faces or our names, so that’s where we stop.</p>
      <p>Being in Beijing doesn’t make this a Chinese project, and it isn’t aimed at any one country. The archive covers writers from every continent, the numbers we chart come from all over the world, and the people who read us and write to us are spread across it. Marxism was international from the start. The class it was written for doesn’t stop at borders, so neither do we.</p>
      <p>We aren’t the only ones doing the work. Other people translate texts, type up old scans, check our figures, fix our code, help with the films and tell us when a draft is bad. None of them is named anywhere on the site, and they won’t be. Part of the reason is safety: in plenty of places, being known as a communist can cost you a job, a visa or worse. Part of it is how the communist left has always worked. Its papers went out unsigned, because the ideas were meant to belong to the movement, not to whoever happened to write them down. We like that rule, and it applies to us too.</p>
      <p>If you’d like to help, get in touch through any of the links at the bottom of this page. We won’t ask who you are.</p>
    </div>
  </section>
  <section class="dk-sec ab-wrap">
    {sec_head('II', 'What we stand for', 'Where we stand.', RED)}
    <div class="ab-grid">{cards}</div>
    <div class="ab-prose">
      <p>By communism we mean a world society without classes or a state. You can’t build it in one country, and you can’t get there one reform at a time. It comes out of an international revolution of the working class, led by its party, on a programme that stays the same. The International Proletarian Republic at the end of the atlas is our attempt to picture it.</p>
    </div>
  </section>
  <section class="dk-sec ab-wrap">
    {sec_head('III', 'Why the archive has everyone in it', 'Including the people we disagree with.', '#4DA3FF')}
    <div class="ab-prose">
      <p>Next to the communist left you’ll find Lenin, Trotsky, Luxemburg, Gramsci, the council communists, the anarchists, and the philosophers Marx read before he wrote anything. There’s no way to understand the movement from half of it, and no fair way to argue with someone without reading what they actually said.</p>
      <p>So a text being here doesn’t mean we agree with it. Everything is given whole, in date order, without notes from us telling you what to think. If a work is still in copyright, we either have permission to host it or we link to wherever it’s published.</p>
    </div>
  </section>
  <section class="dk-sec ab-wrap">
    {sec_head('IV', 'How it looks', 'Where the design comes from.', '#F2C14E')}
    <div class="ab-look">
      <figure><div class="sw sw-poster" aria-hidden="true"><i></i><i></i><i></i></div><figcaption><b>Soviet constructivism</b><span>Flat red, black and white, huge type, posters as agitation: the ROSTA windows, Lissitzky, Klutsis. It was made to be printed cheaply and read from the other side of the street.</span></figcaption></figure>
      <figure><div class="sw sw-pulsar" aria-hidden="true"><img src="/assets/pulsar.svg" alt=""></div><figcaption><b>The space age</b><span>The pulsar map comes from the plaques sent out on Pioneer 10 and 11 in 1972 and 1973, addressed to anyone out there who reads physics. The globe and the emblems borrow from 1960s internationalist broadcasting. We liked the idea of a message for the whole planet.</span></figcaption></figure>
      <figure><div class="sw sw-cut" aria-hidden="true"><img src="/assets/emblem_globe.webp" alt=""></div><figcaption><b>Cut geometry</b><span>The T, I and A in the logo are flat shapes split by thin channels. You’ll see the same cuts on the corners, buttons and progress lines, and our font, Monogrid, is drawn one square at a time on a grid.</span></figcaption></figure>
    </div>
    <div class="ab-prose"><p>The background is as black as a screen will go, so the red jumps out.</p></div>
  </section>
  <section class="dk-sec ab-wrap" id="reading-list">
    {sec_head('V', 'A communist-left reading list', 'Where we’d start with Bordiga and the Italian left, in the order we’d read them.', RED)}
    {left_list_html(byslug or dict())}
    <div class="ab-prose"><p>Once you’ve done those, try <a href="/archive/damen/">Onorato Damen</a>, one of the founders of the Internationalist Communist Party in 1943, and Herman Gorter’s <a href="/archive/gorter/">Open Letter to Comrade Lenin</a> from 1920.</p></div>
  </section>
  <section class="dk-sec ab-wrap">
    {sec_head('VI', 'Elsewhere', 'Videos, posts and longer writing.', RED)}
    <div class="ab-links"><a class="dk-btn" href="/archive/">Open the archive</a><a class="dk-btn alt" href="{SUBSTACK}/" target="_blank" rel="noopener">Substack ↗</a><a class="dk-btn alt" href="https://www.youtube.com/@Invariance_Tech" target="_blank" rel="noopener">YouTube ↗</a><a class="dk-btn alt" href="https://x.com/Invariance_Tech" target="_blank" rel="noopener">X ↗</a></div>
  </section>
</div>"""
    out = page('About · Technical Invariance Authority',
               'Who the Technical Invariance Authority are and what we stand for, from the communist left and the invariance of Marxism to the look of the site.',
               '/about/', body, css=ABOUT_CSS + LEFT_CSS, script=False, active='About')
    d = ROOT / 'about'
    d.mkdir(exist_ok=True)
    (d / 'index.html').write_text(out, encoding='utf-8')


SW_JS = r"""/* TIA app: keeps the site working offline. Pages are fetched fresh when there is a connection and
   kept for later; styles, scripts, fonts and images are served from the cache and refreshed in the
   background; texts the reader saves stay until they remove them. */
var VERSION = '__VERSION__';
var SHELL = 'tia-shell-' + VERSION, PAGES = 'tia-pages-v1', ASSETS = 'tia-assets-v1', SAVED = 'tia-saved-v1';
var PRECACHE = __PRECACHE__;
var MEDIA = /\.(mp4|webm|mov|mp3|m4a|ogg|wav|zip|epub|pdf)$/i;

self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(SHELL).then(function (c) { return c.addAll(PRECACHE); }).then(function () { return self.skipWaiting(); }));
});
self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (ks) {
    return Promise.all(ks.filter(function (k) { return k.indexOf('tia-shell-') === 0 && k !== SHELL; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});

function trim(name, max) {
  caches.open(name).then(function (c) { c.keys().then(function (ks) { if (ks.length > max) c.delete(ks[0]).then(function () { trim(name, max); }); }); });
}
function fromCache(req) { return caches.match(req, { ignoreSearch: req.mode === 'navigate' }); }

self.addEventListener('fetch', function (e) {
  var req = e.request, url = new URL(req.url);
  if (req.method !== 'GET' || url.origin !== location.origin) return;
  if (url.pathname.indexOf('/api/') === 0 || url.pathname === '/stats' || url.pathname === '/sw.js') return;
  if (req.mode === 'navigate') {
    e.respondWith(fetch(req).then(function (res) {
      if (res.ok) { var copy = res.clone(); caches.open(PAGES).then(function (c) { c.put(req, copy); trim(PAGES, 80); }); }
      return res;
    }).catch(function () {
      return fromCache(req).then(function (hit) { return hit || caches.match('/offline/'); });
    }));
    return;
  }
  if (MEDIA.test(url.pathname)) {
    e.respondWith(caches.match(req).then(function (hit) { return hit || fetch(req); }));
    return;
  }
  e.respondWith(caches.match(req).then(function (hit) {
    var net = fetch(req).then(function (res) {
      if (res.ok && res.type === 'basic') { var copy = res.clone(); caches.open(ASSETS).then(function (c) { c.put(req, copy); trim(ASSETS, 400); }); }
      return res;
    }).catch(function () { return hit; });
    return hit || net;
  }));
});
"""

APP_CSS = """
.ap-wrap { max-width: 1100px; margin: 0 auto; }
.ap-hero .dk-h1 { font-size: clamp(40px, 5.2vw, 76px) !important; line-height: 1 !important; }
.ap-hero { display: grid; grid-template-columns: minmax(0, 1.2fr) minmax(0, 0.8fr); gap: 40px; align-items: center; }
.ap-phone { justify-self: center; width: min(300px, 100%); aspect-ratio: 9 / 15; border: 1px solid #262626; background: #000000; padding: 14px; display: flex; flex-direction: column; gap: 14px; background-image: linear-gradient(135deg, var(--red) 0 12px, transparent 12px); background-repeat: no-repeat; }
.ap-phone .bar { display: flex; justify-content: space-between; font-family: var(--mono); font-size: 11px; color: #ABA097; }
.ap-phone .grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-top: 8px; }
.ap-phone .grid i { aspect-ratio: 1; border-radius: 22%; background: #141414; }
.ap-phone .grid i.me { background: #000000 url(/assets/app/icon-192.png) center / cover; box-shadow: 0 0 0 1px #3A3A3A, 0 0 30px rgba(255, 42, 42, 0.35); }
.ap-phone .dock { margin-top: auto; display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; padding: 12px; background: #0D0D0D; border-radius: 18px; }
.ap-phone .dock i { aspect-ratio: 1; border-radius: 22%; background: #1C1C1C; }
.ap-phone .grid i.me { position: relative; }
.ap-phone .grid i.me::after { content: "TIA"; position: absolute; left: -6px; right: -6px; top: 100%; margin-top: 4px; text-align: center; font-family: var(--mono); font-size: 10px; color: #EDE6DC; }
.ap-steps { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 18px; margin-top: 26px; }
.ap-code { width: 100%; box-sizing: border-box; padding: 10px; background: #000000; color: #EDE6DC; border: 1px solid #262626; font-family: var(--mono); font-size: 12px; resize: vertical; }
.ap-step { background: #0D0D0D; border: 1px solid #262626; padding: 22px; background-image: linear-gradient(135deg, var(--c, var(--red)) 0 10px, transparent 10px); background-repeat: no-repeat; }
.ap-step b { display: block; margin-bottom: 10px; font-family: var(--head); font-weight: 400; font-size: 22px; color: #FFFFFF; }
.ap-step p, .ap-prose p, .ap-step li { margin: 0 0 10px; font-family: var(--serif); font-weight: 400; font-size: 17px; line-height: 1.55; color: #D9D2C9; }
.ap-step ol { margin: 0; padding-left: 20px; }
.ap-step p:last-child { margin-bottom: 0; }
.ap-acts { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 22px; }
.ap-note { margin-top: 14px; font-family: var(--mono); font-size: 13px; color: #34CFB0; }
#app-saved ul { list-style: none; margin: 18px 0 0; padding: 0; max-width: 44em; }
#app-saved li { display: flex; align-items: center; gap: 14px; padding: 12px 0; border-bottom: 1px solid #1A1A1A; }
#app-saved li a { flex: 1; font-family: var(--serif); font-weight: 400; font-size: 18px; color: #EDE6DC; }
#app-saved li a:hover { color: #FFFFFF; }
#app-saved .x { background: none; border: 1px solid #262626; color: #ABA097; font-family: var(--mono); font-size: 12px; padding: 6px 10px; cursor: pointer; }
#app-saved .x:hover { color: #FFFFFF; border-color: #FFFFFF; }
#app-saved [data-empty] { margin-top: 14px; font-family: var(--serif); font-size: 17px; color: #ABA097; }
@media (max-width: 900px) { .ap-hero, .ap-steps { grid-template-columns: minmax(0, 1fr); } .ap-phone { width: 240px; } }
"""


def make_app_icons():
    """App icons from the hexagon Marx favicon: a full-bleed square and a maskable one with room to crop."""
    from PIL import Image
    out = ROOT / 'assets' / 'app'
    out.mkdir(exist_ok=True)
    src = Image.open(ROOT / 'assets' / 'favicon_512.png').convert('RGBA')
    for name, size, scale in (('icon-192.png', 192, 0.92), ('icon-512.png', 512, 0.92), ('maskable-512.png', 512, 0.72)):
        p = out / name
        if p.exists():
            continue
        im = Image.new('RGB', (size, size), (0, 0, 0))
        s = int(size * scale)
        head = src.resize((s, s), Image.LANCZOS)
        im.paste(head, ((size - s) // 2, (size - s) // 2), head)
        im.save(p, optimize=True)


def build_app():
    make_app_icons()
    manifest = {
        'name': 'Technical Invariance Authority', 'short_name': 'TIA', 'id': '/',
        'description': 'An open archive of world Marxism: read, listen to and download the texts of the movement.',
        'start_url': '/?source=app', 'scope': '/', 'display': 'standalone', 'orientation': 'any',
        'background_color': '#000000', 'theme_color': '#000000', 'lang': 'en', 'categories': ['books', 'education'],
        'icons': [{'src': '/assets/app/icon-192.png', 'sizes': '192x192', 'type': 'image/png', 'purpose': 'any'},
                  {'src': '/assets/app/icon-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'any'},
                  {'src': '/assets/app/maskable-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}],
        'shortcuts': [{'name': 'Archive', 'url': '/archive/', 'icons': [{'src': '/assets/app/icon-192.png', 'sizes': '192x192'}]},
                      {'name': 'Atlas', 'url': '/atlas/', 'icons': [{'src': '/assets/app/icon-192.png', 'sizes': '192x192'}]},
                      {'name': 'Saved texts', 'url': '/app/#saved', 'icons': [{'src': '/assets/app/icon-192.png', 'sizes': '192x192'}]}],
    }
    (ROOT / 'manifest.webmanifest').write_text(json.dumps(manifest, indent=1), encoding='utf-8')
    pre = ['/', '/archive/', '/about/', '/app/', '/offline/', '/manifest.webmanifest',
           f'/assets/deco.css?v={DECO_CSS_V}', f'/assets/deco.js?v={DECO_JS_V}', f'/assets/reader.css?v={READER_CSS_V}', f'/assets/tia-reader.js?v={READER_JS_V}',
           f'/assets/app.js?v={APP_JS_V}', '/assets/fonts/Monogrid.woff?v=2', '/share/', '/assets/vendor/qrcodegen.js?v=1', '/assets/vendor/jsQR.js?v=1', '/assets/share.js?v=' + _v('assets/share.js'), '/assets/texts.json', '/assets/emblem_globe.webp', '/assets/app/icon-192.png', '/assets/favicon_32.png?v=3']
    version = hashlib.md5(('|'.join(pre)).encode()).hexdigest()[:10]
    (ROOT / 'sw.js').write_text(SW_JS.replace('__VERSION__', version).replace('__PRECACHE__', json.dumps(pre)), encoding='utf-8')

    body = f"""<div class="dk-main">
  <section class="dk-hero ap-wrap">
    <div class="ap-hero">
      <div>
        <p class="dk-kick">{dm()}The app{dm()}</p>
        <h1 class="dk-h1">TIA on your home screen</h1>
        <p class="dk-lede">Install the archive as an app on your phone, tablet or computer. It opens full screen with no browser bars, and the texts you save stay readable without a connection.</p>
        <div class="ap-acts">
          <button type="button" class="dk-btn" data-install hidden>Install the app</button>
          <a class="dk-btn alt" href="#saved">Your saved texts</a>
        </div>
        <p class="ap-note" data-installed-only hidden>You are using the installed app.</p>
        <p class="ap-note" id="app-note" role="status" hidden></p>
      </div>
      <div class="ap-phone" aria-hidden="true"><div class="bar"><span>09:17</span><span>●●●</span></div><div class="grid"><i></i><i></i><i></i><i></i><i class="me"></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div><div class="dock"><i></i><i></i><i></i><i></i></div></div>
    </div>
  </section>
  <section class="dk-sec ap-wrap">
    {sec_head('I', 'Install it', 'Two taps on most devices.', RED)}
    <div class="ap-steps">
      <div class="ap-step" style="--c: #34CFB0"><b>Android</b><ol><li>Open this page in Chrome.</li><li>Tap <strong>Install the app</strong> above, or open the ⋮ menu and choose <strong>Install app</strong>.</li></ol></div>
      <div class="ap-step" style="--c: #4DA3FF"><b>iPhone and iPad</b><ol><li>Open this page in Safari.</li><li>Tap the Share button, then <strong>Add to Home Screen</strong>.</li></ol></div>
      <div class="ap-step" style="--c: #F2C14E"><b>Computer</b><ol><li>Open this page in Chrome or Edge.</li><li>Click <strong>Install the app</strong> above, or the install icon at the right of the address bar.</li></ol></div>
    </div>
  </section>
  <section class="dk-sec ap-wrap">
    {sec_head('II', 'What the app does', 'The whole site, plus reading without a connection.', '#F2C14E')}
    <div class="ap-steps">
      <div class="ap-step"><b>Save texts offline</b><p>Every text has a <strong>Save offline</strong> button next to Listen and EPUB. Saved texts open with no connection, on a train or a plane.</p></div>
      <div class="ap-step" style="--c: #4DA3FF"><b>Pages you visit stay</b><p>The pages you open are kept on your device, so the archive, the biographies and the texts you were reading still open when the signal drops.</p></div>
      <div class="ap-step" style="--c: #34CFB0"><b>Always up to date</b><p>With a connection the app loads the current site, new texts and all. There is nothing to update by hand and no account to make.</p></div>
    </div>
  </section>
  <section class="dk-sec ap-wrap" id="today">
    {sec_head('III', "Today's reading", 'A new passage from the archive every day.', '#FF2A2A')}
    {DAILY_BLOCK}
  </section>
  <section class="dk-sec ap-wrap" id="reading">
    {sec_head('IV', 'Your reading', 'Time spent reading this week, and the texts you have started and finished. Kept on this device.', '#4DA3FF')}
    <div class="st-week" data-week></div>
    <div id="app-shelf"></div>
  </section>
  <section class="dk-sec ap-wrap" id="highlights">
    {sec_head('V', 'Your highlights', 'Select any passage in a text to highlight it, add a note or make a quote card.', '#F2C14E')}
    <div id="app-hl"><div data-acts hidden><button type="button" class="dk-btn alt" data-export="md">Export as Markdown</button><button type="button" class="dk-btn alt" data-export="txt">Export as text</button></div><div data-list></div><p data-empty>No highlights yet. Select a passage in any text and pick a colour.</p></div>
  </section>
  <section class="dk-sec ap-wrap" id="together">
    {sec_head('VI', 'Pass it on, keep up', 'Texts from phone to phone, and new texts by email, feed or calendar.', '#34CFB0')}
    <div class="ap-steps">
      <div class="ap-step" style="--c: #34CFB0"><b>Phone to phone, no internet</b><p>Open any text and press Share offline: your screen plays a stream of codes. On the other phone, receive it here with the camera.</p><p><a class="dk-btn alt" href="/share/#receive">Receive a text</a></p></div>
      <div class="ap-step" style="--c: #B48CFF"><b>New texts by email</b><p>Our Substack sends dispatches and news of texts added to the archive.</p><p><a class="dk-btn alt" href="{SUBSTACK}/subscribe" target="_blank" rel="noopener">Subscribe ↗</a></p></div>
      <div class="ap-step" style="--c: #F2C14E"><b>Feed</b><p>Follow new full texts in any feed reader.</p><p><a class="dk-btn alt" href="/feed.xml">RSS feed</a></p></div>
      <div class="ap-step" style="--c: #FF2A2A"><b>Anniversaries calendar</b><p>One date a day from the works and letters of the Marxists, in Google, Apple or Outlook Calendar.</p><p><a class="dk-btn alt" href="webcal://invariancetech.info/calendar.ics">Subscribe</a> <a class="dk-btn alt" href="https://calendar.google.com/calendar/r?cid=webcal%3A%2F%2Finvariancetech.info%2Fcalendar.ics" target="_blank" rel="noopener">Google Calendar ↗</a></p></div>
      <div class="ap-step" style="--c: #4DA3FF"><b>Today's reading on your site</b><p>Paste this into any web page to show the daily passage with a link back to the archive.</p><textarea class="ap-code" readonly rows="3" id="ap-embed">&lt;iframe src="https://invariancetech.info/embed/daily/" width="100%" height="280" style="border:0" title="Today's reading from the TIA archive" loading="lazy"&gt;&lt;/iframe&gt;</textarea><p><button type="button" class="dk-btn alt" data-copy="#ap-embed">Copy the code</button></p></div>
    </div>
  </section>
  <section class="dk-sec ap-wrap" id="saved">
    {sec_head('VII', 'Your saved texts', 'Kept on this device for reading without a connection.', '#34CFB0')}
    <div id="app-saved"><ul></ul><p data-empty>Nothing saved yet. Open a text and press <strong>Save offline</strong>.</p></div>
  </section>
</div>"""
    out = page('The app · Technical Invariance Authority',
               'Install the Technical Invariance Authority archive as an app on your phone or computer, and save texts to read offline.',
               '/app/', body, css=APP_CSS, script=False, active='App')
    d = ROOT / 'app'
    d.mkdir(exist_ok=True)
    (d / 'index.html').write_text(out, encoding='utf-8')

    off = f"""<div class="dk-main"><section class="dk-hero ap-wrap">
    <p class="dk-kick">{dm()}Offline{dm()}</p>
    <h1 class="dk-h1">No connection</h1>
    <p class="dk-lede">This page has not been saved on this device. The texts you saved, and the pages you opened before, still work without a connection.</p>
    <div class="ap-acts"><a class="dk-btn" href="/app/#saved">Your saved texts</a><a class="dk-btn alt" href="/archive/">The archive</a></div>
  </section></div>"""
    out = page('Offline · Technical Invariance Authority', 'You are offline.', '/offline/', off, css=APP_CSS, script=False, active='App')
    d = ROOT / 'offline'
    d.mkdir(exist_ok=True)
    (d / 'index.html').write_text(out.replace('<link rel="canonical"', '<meta name="robots" content="noindex">\n<link rel="canonical"'), encoding='utf-8')


P_RE = re.compile(r'<p id="(p\d+)"[^>]*>(.*?)</p>', re.S)


def strip_tags(h):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h))).strip()


def built_html(path):
    f = ROOT / path.strip('/') / 'index.html'
    return f.read_text(encoding='utf-8') if f.exists() else ''


def build_daily(works, byslug):
    """A passage for each day of the year, taken from the hosted texts, one file per month."""
    import random
    rng = random.Random(1848)
    pool = []
    for w in sorted(works.values(), key=lambda w: w['id']):
        if w['kind'] != 'hosted' or w.get('lang', 'en') != 'en':
            continue
        h = built_html(w['path'])
        paras = [(pid, strip_tags(t)) for pid, t in P_RE.findall(h)]
        good = [(pid, t) for i, (pid, t) in enumerate(paras) if i > 3 and 320 <= len(t) <= 820 and t[0].isupper() and t.endswith('.')
                and '[' not in t and not re.search(r'\b(Transcriber|Gutenberg|copyright|chapter [ivx]+)\b', t, re.I) and sum(c.isupper() for c in t) < len(t) * 0.12]
        if len(good) >= 3:
            a = byslug.get(w['author'], {})
            pool.append((w, a, good))
    rng.shuffle(pool)
    out = {}
    import datetime
    d0 = datetime.date(2024, 1, 1)
    for k in range(366):
        d = d0 + datetime.timedelta(days=k)
        w, a, good = pool[k % len(pool)]
        pid, t = rng.choice(good)
        out.setdefault(f'{d.month:02d}', {})[f'{d.day:02d}'] = [t, w['title'], a.get('display', ''), f"{w['path']}#{pid}", str(w.get('year', '')).split('–')[0][:4], colour_of(w['author'], byslug)]
    dd = ROOT / 'archive' / 'daily'
    dd.mkdir(parents=True, exist_ok=True)
    for m, v in out.items():
        (dd / f'{m}.json').write_text(json.dumps(v, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    return len(pool)


DAILY_BLOCK = """<aside class="dly" data-daily hidden aria-label="Today's reading">
  <span class="lab">Today's reading</span>
  <blockquote data-q></blockquote>
  <p class="src" data-src></p>
  <a class="go" data-go href="/archive/">Continue in the full text →</a>
</aside>"""


H2_RE = re.compile(r'<h2[^>]*id="(p\d+)"[^>]*>(.*?)</h2>', re.S)


def build_timeline_page(works, byslug, nm):
    """Every text in the archive on one timeline, beside the atlas's events."""
    items = {}
    def year_of(w):
        m = re.match(r'(\d{4})', str(w.get('year', '')))
        return int(m.group(1)) if m else None
    rows = [(w, byslug.get(w['author'], {})) for w in works.values() if w['kind'] == 'hosted' or w.get('url')]
    if nm:
        for p in nm['people']:
            for w in p['works']:
                if w['kind'] == 'hosted' and w.get('path'):
                    rows.append((w, p))
    seen = set()
    for w, a in rows:
        if w['id'] in seen:
            continue
        seen.add(w['id'])
        y = year_of(w)
        if not y or y < 1640:
            continue
        hosted = w['kind'] == 'hosted'
        href = w.get('path') if hosted else w.get('url', '')
        c = colour_of(w['author'], byslug) if w.get('author') in byslug else GROUP_C.get((a.get('grp') or {}).get('slug', ''), '#B48CFF')
        items.setdefault(y, {'t': [], 'e': []})['t'].append(
            f'<li class="tl-t{" h" if hosted else ""}" style="--c: {c}"><a href="{attr(href)}"{"" if hosted else " target=\"_blank\" rel=\"noopener\""}>{esc(w["title"])}{"" if hosted else " ↗"}</a><small>{esc(a.get("display", ""))}{" · full text" if hosted else ""}</small></li>')
    atlas = json.loads((CONTENT / 'atlas.json').read_text(encoding='utf-8'))
    for ev in atlas.get('events', []):
        y = ev[0]
        if 1640 <= y <= 2000:
            items.setdefault(y, {'t': [], 'e': []})['e'].append(f'<li class="tl-e"><b>{esc(ev[1])}</b><small>{esc(ev[2])}</small></li>' if len(ev) > 2 else '')
    out, dec = [], None
    for y in sorted(items):
        d = y // 10 * 10
        if d != dec:
            if dec is not None:
                out.append('</section>')
            out.append(f'<section class="tl-dec" id="d{d}"><h2>{d}s</h2>')
            dec = d
        it = items[y]
        out.append(f'<div class="tl-row"><span class="tl-y">{y}</span><ul class="tl-col tl-texts">{"".join(it["t"])}</ul><ul class="tl-col tl-events">{"".join(it["e"])}</ul></div>')
    out.append('</section>')
    decs = sorted({y // 10 * 10 for y in items})
    jump = ''.join(f'<a href="#d{d}">{d}</a>' for d in decs if d % 20 == 0 or d == decs[0])
    body = f"""<div class="dk-main">
  <section class="dk-hero ab-wrap">
    <p class="dk-kick">{dm()}Timeline{dm()}</p>
    <h1 class="dk-h1">The archive in time</h1>
    <p class="dk-lede">Each text in the archive under the year it was written, next to what was going on at the time.</p>
    <div class="tl-ctl" role="group" aria-label="Show"><button type="button" data-show="all" aria-pressed="true">Texts and events</button><button type="button" data-show="texts" aria-pressed="false">Texts only</button><button type="button" data-show="hosted" aria-pressed="false">Full texts only</button><button type="button" data-show="events" aria-pressed="false">Events only</button></div>
    <nav class="tl-jump" aria-label="Jump to decade">{jump}</nav>
  </section>
  <div class="tl-wrap ab-wrap" id="tl">{''.join(out)}</div>
</div>"""
    js = """<script>(function(){var w=document.getElementById('tl'),c=document.querySelector('.tl-ctl');if(!c)return;c.addEventListener('click',function(e){var b=e.target.closest('[data-show]');if(!b)return;c.querySelectorAll('button').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});w.setAttribute('data-show',b.dataset.show);});})();</script>\n"""
    pg = page('Timeline · Technical Invariance Authority', 'Every text in the archive by year, beside the events of the atlas.', '/timeline/', body,
              css=ABOUT_CSS + TIMELINE_CSS, script=False, active='Archive', scripts=js)
    d = ROOT / 'timeline'
    d.mkdir(exist_ok=True)
    (d / 'index.html').write_text(pg, encoding='utf-8')
    return len(items)


TIMELINE_CSS = """
.tl-ctl { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 22px; }
.tl-ctl button { height: 36px; padding: 0 14px; border: 1px solid #262626; background: none; color: #EDE6DC; font-family: var(--font); font-size: 14px; cursor: pointer; }
.tl-ctl button[aria-pressed="true"] { background: #EDE6DC; color: #000000; }
.tl-jump { display: flex; flex-wrap: wrap; gap: 14px; margin-top: 16px; font-family: var(--mono); font-size: 13px; }
.tl-jump a { color: #ABA097; } .tl-jump a:hover { color: #FFFFFF; }
.tl-dec h2 { position: sticky; top: 0; z-index: 2; margin: 34px 0 6px; padding: 10px 0; background: #000000; font-size: 32px; color: #FFFFFF; border-bottom: 2px solid #FFFFFF; }
.tl-row { display: grid; grid-template-columns: 70px minmax(0, 1.3fr) minmax(0, 1fr); gap: 18px; padding: 12px 0; border-bottom: 1px solid #1A1A1A; }
.tl-y { font-family: var(--mono); font-size: 16px; color: var(--red); }
.tl-col { list-style: none; margin: 0; padding: 0; display: grid; gap: 8px; align-content: start; }
.tl-t { padding-left: 12px; border-left: 3px solid var(--c, #FF2A2A); }
html .tl-t a { font-family: var(--serif); font-size: 17px; line-height: 1.35; color: #EDE6DC; } .tl-t a:hover { color: #FFFFFF; }
html .tl-t:not(.h) a { color: #ABA097; }
.tl-t small, .tl-e small { display: block; margin-top: 2px; font-family: var(--mono); font-size: 11px; color: #6E6660; }
.tl-e b { font-family: var(--font); font-weight: 400; font-size: 15px; color: #F2C14E; }
.tl-wrap[data-show="texts"] .tl-events, .tl-wrap[data-show="hosted"] .tl-events { display: none; }
.tl-wrap[data-show="hosted"] .tl-t:not(.h) { display: none; }
.tl-wrap[data-show="events"] .tl-texts { display: none; }
@media (max-width: 700px) { .tl-row { grid-template-columns: 1fr; gap: 8px; } }
"""


def build_compare(works, byslug):
    """English and German side by side for the texts that have both."""
    n = 0
    ART = re.compile(r'<article class="text"[^>]*>(.*?)</article>', re.S)
    for w in works.values():
        if w['kind'] != 'hosted' or not w.get('de'):
            continue
        en, de = built_html(w['path']), built_html(f"{WK_URL}{w['de']}/")
        me, md = ART.search(en), ART.search(de)
        if not me or not md:
            continue
        a = byslug.get(w['author'], {})
        def fix(s, pre):
            s = re.sub(r'\sid="(p\d+)"', lambda m: f' id="{pre}{m.group(1)}"', s)
            s = re.sub(r'<a class="pl"[^>]*>.*?</a>', '', s, flags=re.S)
            return s
        url = f"/archive/compare/{w['id']}/"
        body = f"""<div class="dk-main cmp">
  <header class="cmp-top"><p class="dk-kick">{dm()}Compare editions{dm()}</p><h1 class="cmp-h">{esc(w['title'])}</h1>
    <p class="cmp-by">{esc(a.get('display', ''))} · English and the German original side by side</p>
    <div class="cmp-acts"><label class="cmp-sync"><input type="checkbox" id="cmp-sync" checked> Scroll together</label><a class="dk-btn alt" href="{w['path']}">English reader</a><a class="dk-btn alt" href="{WK_URL}{w['de']}/">German reader</a></div></header>
  <div class="cmp-cols"><section class="cmp-col" id="cmp-en" lang="en" aria-label="English"><h2 class="cmp-l">English</h2><div class="text">{fix(me.group(1), 'en-')}</div></section>
  <section class="cmp-col" id="cmp-de" lang="de" aria-label="German"><h2 class="cmp-l">Deutsch</h2><div class="text">{fix(md.group(1), 'de-')}</div></section></div>
</div>"""
        out = page(f"{w['title']}: English and German · TIA", f"{w['title']} by {a.get('display', '')}: the English translation and the German original side by side.",
                   url, body, css=COMPARE_CSS, script=False, active='Archive', reader=True, scripts='<script src="/assets/compare.js?v=' + _v('assets/compare.js') + '" defer></script>\n')
        d = ROOT / url.strip('/')
        d.mkdir(parents=True, exist_ok=True)
        (d / 'index.html').write_text(out.replace('<link rel="canonical"', '<meta name="robots" content="noindex">\n<link rel="canonical"'), encoding='utf-8')
        n += 1
    return n


COMPARE_CSS = """
.cmp-top { max-width: 1400px; margin: 0 auto; padding: 28px 0 10px; }
.cmp-h { margin: 6px 0 0; font-size: clamp(28px, 4vw, 52px); color: #FFFFFF; }
.cmp-by { margin: 8px 0 0; font-family: var(--serif); font-size: 18px; color: #ABA097; }
.cmp-acts { display: flex; flex-wrap: wrap; align-items: center; gap: 12px; margin-top: 16px; }
.cmp-sync { display: flex; align-items: center; gap: 8px; font-family: var(--mono); font-size: 13px; color: #EDE6DC; margin-right: 8px; }
.cmp-sync input { accent-color: #FF2A2A; }
.cmp-cols { display: grid; grid-template-columns: 1fr 1fr; gap: 0; max-width: 1400px; margin: 10px auto 40px; border: 1px solid #262626; }
.cmp-col { height: calc(100vh - 150px); overflow-y: auto; padding: 0 28px 40vh; scrollbar-width: thin; scrollbar-color: #262626 transparent; }
.cmp-col + .cmp-col { border-left: 1px solid #262626; }
.cmp-l { position: sticky; top: 0; z-index: 2; margin: 0 -28px 10px; padding: 10px 28px; background: #000000; border-bottom: 1px solid #262626; font-size: 14px; color: var(--red); }
.cmp-col .text { font-size: 17px; }
.cmp-col .text p { margin: 0 0 1em; }
@media (max-width: 800px) { .cmp-cols { grid-template-columns: 1fr; } .cmp-col { height: 60vh; } .cmp-col + .cmp-col { border-left: 0; border-top: 1px solid #262626; } }
"""


def build_feed(works, byslug, nm):
    """An RSS feed of the texts as they are added to the archive (first commit of each text file)."""
    import subprocess
    # when each text was added, from git; kept in content/added.json too, since the build on Cloudflare may run on a shallow clone
    cache = CONTENT / 'added.json'
    try:
        added = json.loads(cache.read_text(encoding='utf-8'))
    except Exception:
        added = {}
    known = dict(added)
    try:
        log = subprocess.run(['git', 'log', '--diff-filter=A', '--name-only', '--format=@%aI', '--', 'content/texts'], cwd=ROOT, capture_output=True, text=True, timeout=60).stdout
        when = None
        for line in log.splitlines():
            if line.startswith('@'):
                when = line[1:]
            elif line.startswith('content/texts/') and line.endswith('.txt'):
                k = line[len('content/texts/'):-4]
                if k not in known:
                    added.setdefault(k, when)
        if not os.environ.get('WORKERS_CI'):
            cache.write_text(json.dumps(dict(sorted(added.items())), indent=0), encoding='utf-8')
    except Exception:
        pass
    rows = [(w, byslug.get(w['author'], {})) for w in works.values() if w['kind'] == 'hosted']
    if nm:
        for p in nm['people']:
            for w in p['works']:
                if w['kind'] == 'hosted' and w.get('path'):
                    rows.append((w, p))
    import email.utils, datetime
    items, seen = [], set()
    for w, a in rows:
        if w['id'] in seen:
            continue
        seen.add(w['id'])
        t = added.get(w['id'])
        if not t:
            continue
        dt = datetime.datetime.fromisoformat(t)
        items.append((dt, w, a))
    items.sort(key=lambda x: x[0], reverse=True)
    xml = ''.join(f"""<item><title>{esc(w['title'])}, by {esc(a.get('display', ''))}</title><link>{SITE}{w['path']}</link><guid>{SITE}{w['path']}</guid><pubDate>{email.utils.format_datetime(dt)}</pubDate><description>{esc(w.get('edition', ''))}</description></item>""" for dt, w, a in items[:60])
    (ROOT / 'feed.xml').write_text(f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>TIA Archive: new texts</title><link>{SITE}/archive/</link><description>New full texts in the open archive of world Marxism.</description><language>en</language>{xml}</channel></rss>
""", encoding='utf-8')
    return len(items)


LEFT_LIST = [
    ('The party is founded, 1920–1926', [
        ('Theses of the Abstentionist Communist Fraction of the Italian Socialist Party', 'The faction\'s case for leaving parliament and breaking with the reformists.'),
        ('Party and Class', 'Why the working class acts as a class only through its party.'),
        ('The Democratic Principle', 'Against majority vote and democracy as principles, inside the party as well as outside it.'),
        ('The Rome Theses', 'The tactics of the Communist Party of Italy, adopted at its second congress in 1922.'),
        ('The Lyon Theses', 'The Left\'s platform at the party\'s third congress, held in exile in Lyon in 1926.')]),
    ('After the counter-revolution, 1951–1965', [
        ('Lessons of the Counter-Revolutions', 'What the defeats of the movement teach the party.'),
        ('Characteristic Theses of the Party', 'The basic positions of the post-war party on theory, tasks and tactics.'),
        ('Dialogue with Stalin', 'A reply to Stalin\'s Economic Problems of Socialism in the USSR, showing that the Russian economy was capitalist.'),
        ('The Fundamentals of Revolutionary Communism', 'The principles of revolutionary communism, set out as the party\'s doctrine.'),
        ('The Original Content of the Communist Programme', 'The communist programme as the end of property, the market and the individual as an economic unit.'),
        ('The Naples Theses', 'On the party\'s organic centralism and its work in the post-war period.'),
        ('Considerations on the Party’s General Activity When the General Situation is Historically Unfavorable', 'How the party works when the tide of history runs against it.')]),
]


def left_list_html(byslug):
    a = byslug.get('bordiga')
    if not a:
        return ''
    by_title = {w['title']: dict(w, _au='bordiga') for w in a['works']}
    icp = byslug.get('icp')
    for w in (icp or {}).get('works', []):   # the post-1943 texts are filed under the ICP
        by_title.setdefault(w['title'], dict(w, _au='icp'))
    out, k = [], 0
    for head, items in LEFT_LIST:
        lis = ''
        for t, why in items:
            w = by_title.get(t)
            if not w:
                continue
            k += 1
            inner = w.get('kind') == 'hosted' and w.get('slug') and (ROOT / 'archive' / w['_au'] / w['slug'] / 'index.html').exists()
            link = (f'<a href="/archive/{w["_au"]}/{w["slug"]}/">{esc(t)}</a>' if inner
                    else f'<a href="{attr(w.get("url", ""))}" target="_blank" rel="noopener">{esc(t)} ↗</a>')
            lis += f'<li><span class="n">{k:02d}</span><span class="t">{link}<small>{esc(str(w.get("year", "")))} · {esc(why)}</small></span></li>'
        out.append(f'<h3 class="ll-h">{esc(head)}</h3><ol class="ll">{lis}</ol>')
    return ''.join(out)


LEFT_CSS = """
.ll-h { margin: 26px 0 8px; font-size: 20px; color: #FFFFFF; }
.ll { list-style: none; margin: 0; padding: 0; max-width: 52em; }
.ll li { display: grid; grid-template-columns: 44px minmax(0, 1fr); gap: 10px; padding: 12px 0; border-bottom: 1px solid #1A1A1A; }
.ll .n { font-family: var(--mono); font-size: 14px; color: var(--red); }
.ll a { font-family: var(--serif); font-size: 18px; color: #EDE6DC; } .ll a:hover { color: #FFFFFF; }
.ll small { display: block; margin-top: 4px; font-family: var(--serif); font-size: 15px; line-height: 1.5; color: #ABA097; }
"""


# ---------------------------------------------------------------- make: posters and wallpapers

WALLS = [('flag', 'The Flag', 'The Flag of the International Proletarian Republic: the pulsar map in black on red'),
         ('pulsar', 'Pulsar', 'The pulsar map in red on black'),
         ('marx', 'Karl Marx', 'The red hex bust of Marx on black'),
         ('emblem', 'Emblem', 'The globe emblem and the name of the Authority')]
WALL_SIZES = [('phone', 1179, 2556), ('desktop', 2560, 1440)]


def make_wallpapers():
    """Wallpapers for phones and computers, drawn once (delete assets/wall/ to redraw)."""
    import subprocess
    from PIL import Image, ImageDraw, ImageFont
    out = ROOT / 'assets' / 'wall'
    out.mkdir(exist_ok=True)
    sys.path.insert(0, str(ROOT / 'tools' / 'flag'))
    import make_flag
    mg = lambda s: ImageFont.truetype(str(ROOT / 'assets' / 'fonts' / 'Monogrid.ttf'), s)
    tmp = out / '_t.svg'
    for key, _, _ in WALLS:
        for size, W, H in WALL_SIZES:
            f = out / f'{key}_{size}.{"jpg" if key == "marx" else "png"}'
            th = out / f'{key}_{size}_s.webp'
            if f.exists() and th.exists():
                continue
            if key == 'flag':
                if W > H:
                    tmp.write_text(make_flag.svg(W, H))
                else:   # on a phone the flag stands upright: the long line runs down the screen
                    s = make_flag.svg(H, W)
                    s = s.replace(f'viewBox="0 0 {H} {W}" width="{H}" height="{W}">', f'viewBox="0 0 {W} {H}" width="{W}" height="{H}"><g transform="translate({W} 0) rotate(90)">').replace('</svg>', '</g></svg>')
                    tmp.write_text(s)
                subprocess.run(['rsvg-convert', '-o', str(f), str(tmp)], check=True)
                im = Image.open(f).convert('RGB')
            elif key == 'pulsar':
                src = (ROOT / 'assets' / 'pulsar.svg').read_text()
                side = int(min(W, H) * (1.25 if W > H else 1.6))
                tmp.write_text(src.replace('<svg ', f'<svg width="{side * 2}" height="{side}" ', 1))
                subprocess.run(['rsvg-convert', '-o', str(out / '_p.png'), str(tmp)], check=True)
                p = Image.open(out / '_p.png').convert('RGBA')
                im = Image.new('RGB', (W, H), (0, 0, 0))
                im.paste(p, ((W - p.width) // 2, (H - p.height) // 2), p)
                (out / '_p.png').unlink()
            elif key == 'marx':
                b = Image.open(ROOT / 'assets' / 'marx_hex.webp').convert('RGBA')
                bh = int(H * (0.62 if H > W else 0.86))
                b = b.resize((round(b.width * bh / b.height), bh), Image.LANCZOS)
                im = Image.new('RGB', (W, H), (0, 0, 0))
                im.paste(b, ((W - b.width) // 2 if H > W else W - b.width - W // 12, H - bh), b)
                d = ImageDraw.Draw(im)
                fs = W // 14 if H > W else H // 12
                d.text((W // 2 if H > W else W // 12, H // 6 if H > W else H // 3), 'WORKERS OF ALL\nCOUNTRIES, UNITE!', font=mg(fs), fill=(237, 230, 220),
                       anchor='ma' if H > W else 'la', align='center' if H > W else 'left', spacing=fs // 3, stroke_width=max(1, fs // 30), stroke_fill=(237, 230, 220))
            else:
                g = Image.open(ROOT / 'assets' / 'emblem_globe.webp').convert('RGBA')
                gw = int(min(W, H) * 0.62)
                g = g.resize((gw, round(g.height * gw / g.width)), Image.LANCZOS)
                im = Image.new('RGB', (W, H), (0, 0, 0))
                im.paste(g, ((W - g.width) // 2, (H - g.height) // 2 - H // 20), g)
                d = ImageDraw.Draw(im)
                fs = int(min(W, H) * 0.042)
                d.text((W // 2, (H + g.height) // 2), 'TECHNICAL INVARIANCE AUTHORITY', font=mg(fs), fill=(237, 230, 220), anchor='ma')
            if key == 'marx':
                im.save(f, quality=90)
            elif key != 'flag':
                im.save(f, optimize=True)
            t = im.copy()
            t.thumbnail((420, 420))
            t.save(th, quality=82)
    if tmp.exists():
        tmp.unlink()


def build_make():
    make_wallpapers()
    walls = ''.join(f"""<figure class="mk-w"><img src="/assets/wall/{k}_phone_s.webp" alt="{attr(alt)}, phone wallpaper" loading="lazy" width="194" height="420"><figcaption><b>{esc(n)}</b>
      <a href="/assets/wall/{k}_phone.{"jpg" if k == "marx" else "png"}" download>Phone</a><a href="/assets/wall/{k}_desktop.{"jpg" if k == "marx" else "png"}" download>Computer</a></figcaption></figure>""" for k, n, alt in WALLS)
    body = f"""<div class="dk-main">
  <section class="dk-hero ab-wrap">
    <p class="dk-kick">{dm()}Make{dm()}</p>
    <h1 class="dk-h1">Make history</h1>
    <p class="dk-lede">Put a line from the archive, or your own words and pictures, into a poster or a wallpaper in the style of the site, and download it. Everything is drawn in your browser; your pictures never leave your device.</p>
  </section>
  <section class="dk-sec ab-wrap" id="poster">
    {sec_head('I', 'Poster maker', 'Pick a layout and a size; the preview updates as you type. Drop a picture onto the preview, or paste one.', RED)}
    <div class="mk">
      <form class="mk-f" id="mk-f" onsubmit="return false">
        <label for="mk-q">Words</label><textarea id="mk-q" rows="5" maxlength="800">Workers of all countries, unite!</textarea>
        <div class="mk-row"><button type="button" class="dk-btn alt" id="mk-rand">Random passage</button><label class="dk-btn alt mk-file">Load a text file<input type="file" id="mk-tf" accept=".txt,.md,text/plain"></label></div>
        <label for="mk-a">Under it</label><input id="mk-a" type="text" maxlength="120" value="Karl Marx and Friedrich Engels, 1848">
        <label for="mk-sp">Small print <small>dates, places, a website; new lines are kept</small></label><textarea id="mk-sp" rows="2" maxlength="240" placeholder="Saturday 12 December, 2 pm · Town Hall steps"></textarea>
        <label>Your picture <small>stays on your device</small></label>
        <div class="mk-row"><label class="dk-btn alt mk-file">Choose a picture<input type="file" id="mk-pf" accept="image/*"></label><span class="mk-pn" id="mk-pn" aria-live="polite"></span></div>
        <div class="mk-pctl" id="mk-pctl" hidden>
          <label for="mk-pm">Place it</label><select id="mk-pm"><option value="behind">Behind the words</option><option value="top">As a photo above the words</option></select>
          <label for="mk-px">Look</label><select id="mk-px"><option value="duo">Duotone, in the poster's colours</option><option value="bw">Black and white</option><option value="orig">Original colours</option></select>
          <label for="mk-pz">Zoom <small>drag the picture on the preview to move it</small></label><input type="range" id="mk-pz" min="1" max="3" step="0.05" value="1">
          <button type="button" class="dk-btn alt" id="mk-pr">Remove the picture</button>
        </div>
        <label for="mk-l">Layout</label><select id="mk-l"><option value="mono">Monumental: red on black</option><option value="banner">Banner: black on red</option><option value="paper">Paper: black on ivory</option><option value="flag">The Flag</option><option value="pulsar">Pulsar: the map behind the words</option></select>
        <label for="mk-s">Size</label><select id="mk-s"><option value="a3">Poster, A3 (2480 × 3508)</option><option value="phone">Phone wallpaper (1179 × 2556)</option><option value="desktop">Computer wallpaper (2560 × 1440)</option><option value="square">Square post (2160 × 2160)</option><option value="story">Story (1080 × 1920)</option></select>
        <label class="mk-c"><input type="checkbox" id="mk-u" checked> Words in capitals</label>
        <label class="mk-c"><input type="checkbox" id="mk-mk" checked> Show the TIA mark at the foot</label>
        <button type="button" class="dk-btn" id="mk-dl">Download</button>
        <p class="mk-n">Only use words and pictures you have the right to use.</p>
      </form>
      <div class="mk-pv"><canvas id="mk-cv" aria-label="Preview of the poster" role="img"></canvas></div>
    </div>
  </section>
  <section class="dk-sec ab-wrap" id="wallpapers">
    {sec_head('II', 'Wallpapers', 'For phones and computers. Free to use.', '#F2C14E')}
    <div class="mk-ws">{walls}</div>
  </section>
</div>"""
    out = page('Make history · Technical Invariance Authority', 'Make a poster or wallpaper from a line of Marx, Lenin or your own words, in the style of the site, and download wallpapers.',
               '/make/', body, css=ABOUT_CSS + MAKE_CSS, script=False, active=None, scripts='<script src="/assets/make.js?v=' + _v('assets/make.js') + '" defer></script>\n')
    d = ROOT / 'make'
    d.mkdir(exist_ok=True)
    (d / 'index.html').write_text(out, encoding='utf-8')


MAKE_CSS = """
.mk { display: grid; grid-template-columns: minmax(0, 380px) minmax(0, 1fr); gap: 32px; align-items: start; }
.mk-f { display: grid; gap: 8px; }
.mk-f label { margin-top: 8px; font-family: var(--mono); font-size: 12px; color: #ABA097; }
.mk-f textarea, .mk-f input[type=text], .mk-f select { padding: 10px 12px; background: #000000; color: #EDE6DC; border: 1px solid #262626; font-family: var(--serif); font-size: 17px; }
.mk-f select, .mk-f input[type=text] { height: 44px; padding: 0 12px; }
.mk-f .dk-btn { justify-self: start; margin-top: 8px; }
.mk-f .mk-c { display: flex; align-items: center; gap: 8px; color: #EDE6DC; }
.mk-f .mk-c input { accent-color: #FF2A2A; }
.mk-f label small { color: #6E6660; margin-left: 6px; }
.mk-row { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; }
.mk-row .dk-btn { margin-top: 0; }
.mk-file { position: relative; cursor: pointer; }
.mk-file input { position: absolute; inset: 0; opacity: 0; cursor: pointer; width: 100%; }
.mk-file:focus-within { outline: 2px solid #FF2A2A; outline-offset: 2px; }
.mk-pn { font-family: var(--mono); font-size: 12px; color: #ABA097; overflow-wrap: anywhere; }
.mk-pctl { display: grid; gap: 8px; padding: 4px 0 4px 12px; border-left: 2px solid #262626; }
.mk-pctl[hidden] { display: none; }
.mk-pctl input[type=range] { accent-color: #FF2A2A; }
.mk-pv.drop { outline: 2px dashed #FF2A2A; outline-offset: -8px; }
.mk-pv canvas.pan { touch-action: none; cursor: grab; }
.mk-n { margin: 8px 0 0; font-family: var(--serif); font-size: 14px; color: #6E6660; }
.mk-pv { position: sticky; top: 20px; display: grid; place-items: center; min-height: 420px; padding: 20px; background: #0D0D0D; border: 1px solid #262626; background-image: repeating-linear-gradient(45deg, #111 0 10px, #0D0D0D 10px 20px); }
.mk-pv canvas { display: block; max-width: 100%; max-height: 72vh; box-shadow: 0 16px 40px #000000; }
.mk-ws { display: grid; grid-template-columns: repeat(auto-fill, minmax(170px, 1fr)); gap: 22px; }
.mk-w { margin: 0; }
.mk-w img { display: block; width: 100%; height: auto; aspect-ratio: 1179 / 2556; object-fit: cover; border: 1px solid #262626; }
.mk-w figcaption { display: flex; flex-wrap: wrap; align-items: baseline; gap: 6px 14px; margin-top: 10px; font-family: var(--mono); font-size: 13px; }
.mk-w figcaption b { flex-basis: 100%; font-weight: 400; color: #FFFFFF; }
.mk-w a { color: #FF2A2A; } .mk-w a:hover { color: #FFFFFF; }
@media (max-width: 860px) { .mk { grid-template-columns: 1fr; } .mk-pv { position: static; order: -1; min-height: 0; } }
"""


# ---------------------------------------------------------------- whose line?

def build_whoseline(works, byslug):
    """The daily quote game: 366 passages from the full texts, one a day; guess who wrote it."""
    import random
    rng = random.Random(1917)
    authors, pool = [], []
    for w in sorted(works.values(), key=lambda w: w['id']):
        if w['kind'] != 'hosted' or w.get('lang', 'en') != 'en' or len(w.get('authors', [w['author']])) > 1:
            continue
        a = byslug.get(w['author'])
        if not a or a.get('nm'):
            continue
        h = built_html(w['path'])
        last = a['display'].split()[-1].lower()
        paras = [(pid, strip_tags(t)) for pid, t in P_RE.findall(h)]
        good = [(pid, t) for i, (pid, t) in enumerate(paras) if i > 3 and 180 <= len(t) <= 420 and t[0].isupper() and t.endswith('.') and '[' not in t
                and last not in t.lower() and not re.search(r'\b(Transcriber|Gutenberg|copyright|footnote|chapter)\b', t, re.I) and sum(c.isupper() for c in t) < len(t) * 0.1]
        if len(good) < 4:
            continue
        if a['slug'] not in [x[1] for x in authors]:
            m = re.match(r'(\d{4})\D+(\d{4})?\s*·\s*([^→]+)', a.get('yr', ''))
            authors.append([a['display'], a['slug'], a['tg'].title(), colour_of(a['slug'], byslug), m.group(3).strip().title() if m else ''])
        pool.append((a['slug'], w, good))
    idx = {x[1]: i for i, x in enumerate(authors)}
    by_author = {}
    for s, w, good in pool:
        by_author.setdefault(s, []).append((w, good))
    order = list(by_author)
    puzzles = []
    for k in range(366):
        s = order[k % len(order)] if k % 3 else rng.choice(order)   # every writer comes round, with some surprise
        w, good = rng.choice(by_author[s])
        pid, t = rng.choice(good)
        puzzles.append([t, idx[s], str(w.get('year', ''))[:4], w['title'], f"{w['path']}#{pid}"])
    rng.shuffle(puzzles)
    (ROOT / 'assets' / 'whose.json').write_text(json.dumps({'a': authors, 'p': puzzles}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    body = f"""<div class="dk-main">
  <section class="dk-hero ab-wrap">
    <p class="dk-kick" style="color: #B48CFF">{dm('#B48CFF')}Lab · Daily{dm('#B48CFF')}</p>
    <h1 class="dk-h1">Whose line?</h1>
    <p class="dk-lede">A new passage from the archive every day. Guess who wrote it in five tries; every wrong guess gives you a clue.</p>
  </section>
  <section class="dk-sec ab-wrap"><div class="wl" id="wl"><p class="wl-load">Loading today's line…</p></div></section>
</div>"""
    out = page("Whose line? · TIA Lab", 'A daily game: guess which Marxist wrote the passage, in five tries.', '/arcade/whose-line/', body,
               css=ABOUT_CSS + WL_CSS, script=False, active=None, scripts='<script src="/assets/whose.js?v=' + _v('assets/whose.js') + '" defer></script>\n')
    d = ROOT / 'arcade' / 'whose-line'
    d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(out, encoding='utf-8')
    th = ROOT / 'assets' / 'games' / 'thumb_whose-line.webp'
    if not th.exists():
        from PIL import Image, ImageDraw, ImageFont
        mg = lambda s: ImageFont.truetype(str(ROOT / 'assets' / 'fonts' / 'Monogrid.ttf'), s)
        im = Image.new('RGB', (800, 450), (0, 0, 0))
        dr = ImageDraw.Draw(im)
        for x in range(0, 800, 25):
            dr.line([(x, 0), (x, 450)], fill=(16, 10, 22))
        dr.text((48, 60), '“', font=mg(150), fill=(180, 140, 255))
        dr.text((48, 210), 'WHOSE', font=mg(84), fill=(237, 230, 220), stroke_width=2, stroke_fill=(237, 230, 220))
        dr.text((48, 300), 'LINE?', font=mg(84), fill=(180, 140, 255), stroke_width=2, stroke_fill=(180, 140, 255))
        for i, c in enumerate([(255, 42, 42), (255, 42, 42), (242, 193, 78), (52, 207, 176)]):
            dr.rectangle([520 + i * 60, 330, 566 + i * 60, 376], fill=c)
        im.save(th, quality=86)
    return len(authors)


WL_CSS = """
.wl { max-width: 760px; }
.wl-q { margin: 0; padding: 26px 28px; background: #0D0D0D; border: 1px solid #262626; font-family: var(--serif); font-size: clamp(19px, 2.2vw, 24px); line-height: 1.6; color: #EDE6DC; background-image: linear-gradient(135deg, #B48CFF 0 14px, transparent 14px); background-repeat: no-repeat; }
.wl-meta { display: flex; justify-content: space-between; margin: 12px 0 0; font-family: var(--mono); font-size: 12px; color: #6E6660; }
.wl-tries { display: flex; gap: 8px; margin: 22px 0 6px; }
.wl-tries i { width: 34px; height: 34px; border: 1px solid #3A3A3A; }
.wl-tries i.x { background: #FF2A2A; border-color: #FF2A2A; } .wl-tries i.ok { background: #34CFB0; border-color: #34CFB0; }
.wl-clues { list-style: none; margin: 10px 0 0; padding: 0; display: grid; gap: 6px; }
.wl-clues li { font-family: var(--mono); font-size: 14px; color: #F2C14E; }
.wl-clues li span { color: #ABA097; }
.wl-pick { display: grid; grid-template-columns: repeat(auto-fill, minmax(170px, 1fr)); gap: 8px; margin-top: 18px; }
.wl-pick button { min-height: 46px; padding: 6px 12px; border: 1px solid #262626; border-left: 3px solid var(--c); background: #0D0D0D; color: #EDE6DC; font-family: var(--font); font-size: 14px; text-align: left; cursor: pointer; }
.wl-pick button:hover:not(:disabled) { border-color: var(--c); color: #FFFFFF; }
.wl-pick button:disabled { opacity: 0.3; cursor: default; text-decoration: line-through; }
.wl-end { margin-top: 22px; padding: 20px 22px; border: 1px solid #262626; }
.wl-end h2 { margin: 0 0 8px; font-size: 26px; color: #FFFFFF; }
.wl-end p { margin: 0 0 12px; font-family: var(--serif); font-size: 18px; color: #EDE6DC; }
.wl-end .acts { display: flex; flex-wrap: wrap; gap: 12px; }
.wl-stats { display: flex; gap: 26px; margin-top: 16px; font-family: var(--mono); font-size: 12px; color: #ABA097; }
.wl-stats b { display: block; font-weight: 400; font-size: 26px; color: #FFFFFF; }
"""


# ---------------------------------------------------------------- quizzes

def build_quizzes(works, byslug, nm):
    """Five questions for each English full text: which chapter a passage comes from, and which line belongs to the text."""
    import random
    rng = random.Random(7)
    texts = []
    rows = [(w, byslug.get(w['author'], {})) for w in works.values() if w['kind'] == 'hosted' and w.get('lang', 'en') == 'en']
    if nm:
        rows += [(w, p) for p in nm['people'] for w in p['works'] if w['kind'] == 'hosted' and w.get('lang', 'en') == 'en' and w.get('path')]
    seen = set()
    for w, a in rows:
        if w['id'] in seen:
            continue
        seen.add(w['id'])
        h = built_html(w['path'])
        if not h:
            continue
        chs, cur, paras = [], None, []
        for m in re.finditer(r'<h2[^>]*id="(p\d+)"[^>]*>(.*?)</h2>|<p id="(p\d+)"[^>]*>(.*?)</p>', h, re.S):
            if m.group(1):
                cur = strip_tags(m.group(2))[:90]
                chs.append(cur)
            else:
                t = strip_tags(m.group(4))
                if 110 <= len(t) <= 300 and t[0].isupper() and t.endswith('.') and '[' not in t:
                    paras.append((cur, t))
        if len(paras) >= 8:
            texts.append((w, a, chs, paras))
    qd = ROOT / 'assets' / 'quiz'
    shutil.rmtree(qd, ignore_errors=True)
    qd.mkdir()
    for w, a, chs, paras in texts:
        qs = []
        uniq = [c for c in dict.fromkeys(chs) if c]
        if len(uniq) >= 3:
            for cur, t in rng.sample([p for p in paras if p[0]], min(3, len([p for p in paras if p[0]]))):
                opts = [cur] + rng.sample([c for c in uniq if c != cur], min(3, len(uniq) - 1))
                rng.shuffle(opts)
                qs.append({'q': 'Which part of the text is this passage from?', 'x': t, 'o': opts, 'a': opts.index(cur)})
        others = [x for x in texts if x[0]['id'] != w['id']]
        while len(qs) < 5 and others:
            mine = rng.choice(paras)[1]
            opts = [mine] + [rng.choice(rng.choice(others)[3])[1] for _ in range(3)]
            rng.shuffle(opts)
            qs.append({'q': f"Which of these passages is from {w['title']}?", 'o': opts, 'a': opts.index(mine)})
        (qd / f"{w['id']}.json").write_text(json.dumps({'t': w['title'], 'q': qs}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    return len(texts)


# ---------------------------------------------------------------- influence map



# ---------------------------------------------------------------- word trends

def build_trends(works, byslug):
    """A word index of the English full texts of the Marxists, split into small files by the first two letters."""
    texts, post = [], {}
    WORD = re.compile(r"[a-zà-öø-ÿ]+(?:['’-][a-z]+)*")
    for w in sorted(works.values(), key=lambda w: w['id']):
        if w['kind'] != 'hosted' or w.get('lang', 'en') != 'en':
            continue
        a = byslug.get(w['author'])
        if not a or a.get('nm'):
            continue
        h = built_html(w['path'])
        if not h:
            continue
        m = re.match(r'(\d{4})', str(w.get('year', '')))
        counts, first, total = {}, {}, 0
        for pid, t in P_RE.findall(h):
            for tok in WORD.findall(strip_tags(t).lower().replace('’', "'")):
                total += 1
                counts[tok] = counts.get(tok, 0) + 1
                first.setdefault(tok, pid)
        ti = len(texts)
        texts.append([w['title'], a['display'], int(m.group(1)) if m else 0, total, w['path'], colour_of(a['slug'], byslug), a['slug']])
        for tok, n in counts.items():
            if len(tok) > 1 and len(tok) < 30:
                post.setdefault(tok, []).append([ti, n, int(first[tok][1:])])
    td = ROOT / 'assets' / 'trends'
    shutil.rmtree(td, ignore_errors=True)
    td.mkdir()
    shards = {}
    for tok, ps in post.items():
        k = re.sub(r'[^a-z]', '_', tok[:2].ljust(2, '_'))
        shards.setdefault(k, {})[tok] = ps
    for k, d in shards.items():
        (td / f'{k}.json').write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    (td / 'texts.json').write_text(json.dumps(texts, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    redirect_stub('/archive/trends/', '/archive/#trends', 'Word trends', keep_query=True)
    for _p in ('/proto/', '/proto/archive/', '/proto/lenin/', '/proto/reader/'):
        redirect_stub(_p, '/', 'Technical Invariance Authority')
    return len(texts), len(post)


AR_TABS_CSS = """
.ar-tabs { display: flex; gap: 6px; margin: 22px 0 0; }
.ar-tabs button { min-height: 40px; padding: 0 16px; border: 1px solid #3A2326; background: none; color: #EDE6DC; font-family: var(--font); font-size: 14px; letter-spacing: 0.06em; cursor: pointer; }
.ar-tabs button[aria-selected="true"] { background: #EDE6DC; color: #000000; border-color: #EDE6DC; }
.ar-pane[hidden], #tr-out[hidden] { display: none; }
.ar-tr-l { margin: 18px 0 0; max-width: 640px; font-family: var(--serif); font-size: 18px; line-height: 1.55; color: var(--mute); }
#tr-out { max-width: 1180px; margin: 0 auto; }
"""


TRENDS_CSS = """
.tr-f { display: flex; gap: 10px; max-width: 620px; margin-top: 22px; }
.tr-f input { flex: 1; min-width: 0; }
.tr-try { margin: 14px 0 0; font-family: var(--mono); font-size: 13px; color: #6E6660; }
.tr-try button { margin: 0 0 0 10px; padding: 0; border: 0; background: none; color: #ABA097; font: inherit; text-decoration: underline; text-underline-offset: 3px; cursor: pointer; }
.tr-try button:hover { color: #FFFFFF; }
.tr-sum { margin: 0 0 22px; font-family: var(--serif); font-size: 20px; color: #EDE6DC; }
.tr-sum b { color: #FFFFFF; }
.tr-grid { display: grid; grid-template-columns: minmax(0, 1.2fr) minmax(0, 1fr); gap: 28px; }
.tr-box { padding: 18px 20px; background: #0D0D0D; border: 1px solid #262626; }
.tr-box h2 { margin: 0 0 14px; font-size: 16px; color: #FF2A2A; }
.tr-dec { display: flex; align-items: flex-end; gap: 6px; height: 200px; padding-bottom: 22px; position: relative; }
.tr-dec span { position: relative; flex: 1; min-width: 0; background: #FF2A2A; min-height: 1px; }
.tr-dec span.z { background: #262626; }
.tr-dec span small { position: absolute; left: 50%; bottom: -20px; transform: translateX(-50%); font-family: var(--mono); font-size: 10px; color: #6E6660; white-space: nowrap; }
.tr-dec span:nth-child(even) small { display: none; }
.tr-bars { list-style: none; margin: 0; padding: 0; display: grid; gap: 8px; }
.tr-bars li { display: grid; grid-template-columns: 130px minmax(0, 1fr) 54px; gap: 10px; align-items: center; font-family: var(--mono); font-size: 12px; color: #EDE6DC; }
.tr-bars i { display: block; height: 12px; background: var(--c); }
.tr-bars em { font-style: normal; color: #ABA097; text-align: right; }
.tr-list { list-style: none; margin: 26px 0 0; padding: 0; }
.tr-list li { display: grid; grid-template-columns: 60px minmax(0, 1fr) auto; gap: 14px; align-items: baseline; padding: 10px 0; border-bottom: 1px solid #1A1A1A; }
.tr-list .y { font-family: var(--mono); font-size: 13px; color: #FF2A2A; }
.tr-list a { font-family: var(--serif); font-size: 17px; color: #EDE6DC; } .tr-list a:hover { color: #FFFFFF; }
.tr-list small { display: block; font-family: var(--mono); font-size: 11px; color: #6E6660; }
.tr-list .n { font-family: var(--mono); font-size: 13px; color: #ABA097; }
@media (max-width: 800px) { .tr-grid { grid-template-columns: 1fr; } .tr-bars li { grid-template-columns: 96px minmax(0, 1fr) 48px; } }
"""


# ---------------------------------------------------------------- calendar and embed

def build_calendar():
    """A calendar feed with one anniversary a day, from the dated works and letters."""
    import datetime
    lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Technical Invariance Authority//On this day//EN', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH',
             'X-WR-CALNAME:TIA: on this day', 'X-WR-CALDESC:One anniversary a day from the works and letters of the Marxists in the archive.', 'REFRESH-INTERVAL;VALUE=DURATION:P7D']
    def fold(s):
        s = s.replace('\\', '\\\\').replace(';', '\\;').replace(',', '\\,').replace('\n', '\\n')
        out, b = [], s.encode('utf-8')
        while len(b) > 70:
            cut = 70
            while (b[cut] & 0xC0) == 0x80:
                cut -= 1
            out.append(b[:cut].decode('utf-8')); b = b[cut:]
        out.append(b.decode('utf-8'))
        return '\r\n '.join(out)
    n = 0
    stamp = '20261201T000000Z'
    for m in range(1, 13):
        f = ROOT / 'archive' / 'onthisday' / f'{m:02d}.json'
        if not f.exists():
            continue
        d = json.loads(f.read_text(encoding='utf-8'))
        names = d['a']
        for dd, rows in sorted(d['d'].items()):
            if m == 2 and int(dd) == 29:
                continue
            rows = sorted(rows, key=lambda r: r[4])
            y, t, ai, u, _ = rows[0]
            start = datetime.date(2000, m, int(dd))
            lines += ['BEGIN:VEVENT', f'UID:otd-{m:02d}{dd}@invariancetech.info', f'DTSTAMP:{stamp}', f'DTSTART;VALUE=DATE:{start:%Y%m%d}',
                      f'DTEND;VALUE=DATE:{start + datetime.timedelta(days=1):%Y%m%d}', 'RRULE:FREQ=YEARLY', 'TRANSP:TRANSPARENT',
                      'SUMMARY:' + fold(f'{y}: {t} ({names[ai][0]})'), 'URL:' + u, 'DESCRIPTION:' + fold(f'{t}, {names[ai][0]}, {y}. {u}'), 'END:VEVENT']
            n += 1
    lines.append('END:VCALENDAR')
    (ROOT / 'calendar.ics').write_text('\r\n'.join(lines) + '\r\n', encoding='utf-8')
    return n


EMBED_HTML = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Today's reading · TIA</title><meta name="robots" content="noindex">
<style>
@font-face { font-family: 'Monogrid'; src: url('/assets/fonts/Monogrid.woff?v=2') format('woff'); font-display: swap; }
html, body { margin: 0; background: #000000; color: #EDE6DC; }
body.light { background: #FFFFFF; color: #111111; }
a { color: inherit; }
.e { box-sizing: border-box; min-height: 100vh; padding: 18px 20px; border: 1px solid #262626; background-image: linear-gradient(135deg, var(--c, #FF2A2A) 0 12px, transparent 12px); background-repeat: no-repeat; display: flex; flex-direction: column; gap: 10px; }
.light .e { border-color: #DDDDDD; }
.l { font-family: 'Monogrid', ui-monospace, monospace; font-size: 11px; color: var(--c, #FF2A2A); display: flex; justify-content: space-between; }
.l a { text-decoration: none; }
q { quotes: none; font-family: 'Source Serif 4', Georgia, serif; font-size: 17px; line-height: 1.55; display: -webkit-box; -webkit-line-clamp: 7; -webkit-box-orient: vertical; overflow: hidden; }
.s { margin: 0; font-family: Georgia, serif; font-size: 14px; opacity: 0.7; }
</style></head>
<body><div class="e"><div class="l"><span>Today's reading</span><a href="https://invariancetech.info/" target="_blank" rel="noopener">TIA ↗</a></div><q id="q">Loading…</q><p class="s"><a id="s" target="_blank" rel="noopener" href="https://invariancetech.info/archive/"></a></p></div>
<script>
(function () {
  var p = new URLSearchParams(location.search); if (p.get('theme') === 'light') document.body.className = 'light';
  var d = new Date(), mm = String(d.getMonth() + 1).padStart(2, '0'), dd = String(d.getDate()).padStart(2, '0');
  fetch('/archive/daily/' + mm + '.json').then(function (r) { return r.json(); }).then(function (m) {
    var x = m[dd] || m[Object.keys(m)[0]];
    document.getElementById('q').textContent = x[0];
    var s = document.getElementById('s'); s.textContent = x[2] + ', ' + x[1] + (x[4] ? ' (' + x[4] + ')' : '') + ' →'; s.href = 'https://invariancetech.info' + x[3];
    document.documentElement.style.setProperty('--c', x[5]);
  }).catch(function () { document.getElementById('q').textContent = 'Read the open archive of world Marxism.'; });
})();
</script></body></html>
"""


def build_embed():
    d = ROOT / 'embed' / 'daily'
    d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(EMBED_HTML, encoding='utf-8')


# ---------------------------------------------------------------- where would you have stood? / unpaid hours

def build_stand(works, byslug):
    d = json.loads((CONTENT / 'stand.json').read_text(encoding='utf-8'))
    titles = {}
    for w in works.values():
        titles.setdefault(w['title'], w['path'] if w['kind'] == 'hosted' else w.get('url', ''))
    for a in byslug.values():
        for w in a.get('works', []):
            titles.setdefault(w['title'], w.get('path') or w.get('url', ''))
    cur = [{'id': c[0], 'n': c[1], 'c': c[2], 'd': c[3], 'a': [[byslug[s]['display'], byslug[s]['url']] for s in c[4] if s in byslug]} for c in d['currents']]
    qs = []
    for y, place, q, opts in d['questions']:
        qs.append({'y': y, 'p': place, 'q': q, 'o': [{'t': t, 'c': cs, 'r': [[x, titles[x]] for x in reads if titles.get(x)]} for t, cs, reads in opts]})
    data = json.dumps({'cur': cur, 'q': qs}, ensure_ascii=False).replace('<', '\\u003c')
    body = f"""<div class="dk-main">
  <section class="dk-hero ab-wrap">
    <p class="dk-kick" style="color: #B48CFF">{dm('#B48CFF')}Lab · Test{dm('#B48CFF')}</p>
    <h1 class="dk-h1">Where would you have stood?</h1>
    <p class="dk-lede">Fifteen turning points in the history of the movement, from the Hague in 1872 to the Second World War. Choose what you would have done, and see which current of Marxism (or anarchism) you are closest to. Every answer links to the texts in which it was argued.</p>
  </section>
  <section class="dk-sec ab-wrap"><div class="sd" id="sd"><p>Loading…</p></div></section>
</div>
<script id="sd-data" type="application/json">{data}</script>"""
    out = page('Where would you have stood? · TIA', 'Fifteen turning points in the history of Marxism: choose your side and find the current you are closest to.',
               '/arcade/where-would-you-stand/', body, css=ABOUT_CSS + STAND_CSS, script=False, active=None, scripts='<script src="/assets/stand.js?v=' + _v('assets/stand.js') + '" defer></script>\n')
    p = ROOT / 'arcade' / 'where-would-you-stand'
    p.mkdir(parents=True, exist_ok=True)
    (p / 'index.html').write_text(out, encoding='utf-8')
    return len(qs)


STAND_CSS = """
.sd { max-width: 780px; }
.sd-prog { display: flex; gap: 4px; margin-bottom: 22px; }
.sd-prog i { flex: 1; height: 4px; background: #262626; }
.sd-prog i.on { background: #B48CFF; }
.sd-y { margin: 0; font-family: var(--mono); font-size: 13px; color: #B48CFF; }
.sd-q { margin: 8px 0 22px; font-family: var(--serif); font-size: clamp(21px, 2.6vw, 28px); line-height: 1.4; color: #FFFFFF; }
.sd-o { display: grid; gap: 10px; }
.sd-o button { padding: 16px 18px; border: 1px solid #262626; background: #0D0D0D; color: #EDE6DC; font-family: var(--serif); font-size: 18px; line-height: 1.45; text-align: left; cursor: pointer; }
.sd-o button:hover { border-color: #B48CFF; color: #FFFFFF; }
.sd-nav { display: flex; justify-content: space-between; margin-top: 18px; font-family: var(--mono); font-size: 13px; }
.sd-nav button { padding: 0; border: 0; background: none; color: #ABA097; font: inherit; cursor: pointer; text-decoration: underline; text-underline-offset: 3px; }
.sd-top { padding: 24px 26px; border: 1px solid #262626; background: #0D0D0D; border-left: 6px solid var(--c); }
.sd-top p { margin: 0; font-family: var(--mono); font-size: 13px; color: #ABA097; }
.sd-top h2 { margin: 6px 0 10px; font-size: clamp(30px, 4vw, 46px); color: var(--c); }
.sd-top .d { font-family: var(--serif); font-size: 18px; line-height: 1.55; color: #EDE6DC; }
.sd-top .a { margin-top: 12px; font-family: var(--mono); font-size: 13px; }
.sd-top .a a { color: #FFFFFF; margin-right: 14px; }
.sd-bars { list-style: none; margin: 24px 0 0; padding: 0; display: grid; gap: 8px; }
.sd-bars li { display: grid; grid-template-columns: 190px minmax(0, 1fr) 46px; gap: 12px; align-items: center; font-family: var(--mono); font-size: 13px; color: #EDE6DC; }
.sd-bars i { display: block; height: 12px; background: var(--c); }
.sd-bars em { font-style: normal; text-align: right; color: #ABA097; }
.sd-acts { display: flex; flex-wrap: wrap; gap: 12px; margin: 22px 0; }
.sd-rev { list-style: none; margin: 26px 0 0; padding: 0; }
.sd-rev li { padding: 14px 0; border-bottom: 1px solid #1A1A1A; }
.sd-rev b { display: block; font-family: var(--mono); font-weight: 400; font-size: 12px; color: #B48CFF; }
.sd-rev span { display: block; margin: 4px 0; font-family: var(--serif); font-size: 17px; color: #EDE6DC; }
.sd-rev small { font-family: var(--mono); font-size: 12px; color: #6E6660; }
.sd-rev small a { color: #ABA097; margin-right: 10px; }
.sd-note { margin-top: 18px; font-family: var(--serif); font-size: 15px; color: #6E6660; }
@media (max-width: 600px) { .sd-bars li { grid-template-columns: 120px minmax(0, 1fr) 40px; } }
"""


def build_unpaid():
    capital = '/archive/marx/capital-volume-one/'
    body = f"""<div class="dk-main">
  <section class="dk-hero ab-wrap">
    <p class="dk-kick">{dm()}Calculator{dm()}</p>
    <h1 class="dk-h1">How much of your day is unpaid?</h1>
    <p class="dk-lede">Marx's answer to where profit comes from is that for part of the day you produce the value of your wage, and for the rest you work for nothing. Put in your own numbers to see the split, using the method of Capital, Volume I.</p>
  </section>
  <section class="dk-sec ab-wrap">
    <div class="up">
      <form class="up-f" id="up-f" onsubmit="return false">
        <label for="up-w">Your wage, per hour, before tax</label><input id="up-w" type="number" min="0" step="0.01" value="20" inputmode="decimal">
        <label for="up-h">Hours you work in a day</label><input id="up-h" type="number" min="1" max="24" step="0.5" value="8" inputmode="decimal">
        <label for="up-d">Days you work in a year</label><input id="up-d" type="number" min="1" max="366" step="1" value="230" inputmode="numeric">
        <fieldset class="up-m"><legend>How much value does an hour of your work add?</legend>
          <label><input type="radio" name="up-m" value="share" checked> Estimate it from the wage share</label>
          <label><input type="radio" name="up-m" value="firm"> Work it out from your employer's accounts</label>
        </fieldset>
        <div class="up-share" id="up-share"><label for="up-s">Wages as a share of the value added: <b id="up-sv">55%</b></label><input id="up-s" type="range" min="20" max="90" step="1" value="55">
          <p class="up-n">Across rich countries the wage share of national income has mostly been between about 50 and 65 per cent in recent decades, lower in many poorer ones and in capital-heavy industries. Set your own if you know your sector.</p></div>
        <div class="up-firm" id="up-firm" hidden>
          <label for="up-r">Revenue in a year</label><input id="up-r" type="number" min="0" step="1000" value="50000000" inputmode="numeric">
          <label for="up-c">Spent on materials, energy, rent and other purchases (not wages)</label><input id="up-c" type="number" min="0" step="1000" value="25000000" inputmode="numeric">
          <label for="up-e">Number of employees</label><input id="up-e" type="number" min="1" step="1" value="300" inputmode="numeric">
          <p class="up-n">Value added = revenue minus purchases. Spread over every employee's hours, it gives the value added per hour of work.</p></div>
      </form>
      <div class="up-out" id="up-out" aria-live="polite"></div>
    </div>
    <div class="ab-prose up-how">
      <h2>How it is worked out</h2>
      <p>Value added per hour (v) is what an hour of work adds to the materials it uses up. Your wage per hour (w) is the part paid back to you. The paid share of the day is w ÷ v; the rest of the day is unpaid. Marx calls the ratio of unpaid to paid labour the rate of surplus value (chapter 9 of <a href="{capital}">Capital, Volume I</a>).</p>
      <p>It is an illustration, not an audit. Prices are not the same as Marx's values, value added includes work done by managers and others whose pay is counted differently, and part of the surplus goes to tax, interest and rent as well as profit. Nothing you type leaves your device.</p>
    </div>
  </section>
</div>"""
    return body


UNPAID_CSS = """
.up { display: grid; grid-template-columns: minmax(0, 400px) minmax(0, 1fr); gap: 34px; align-items: start; }
.up-f { display: grid; gap: 8px; }
.up-f label { font-family: var(--mono); font-size: 12px; color: #ABA097; margin-top: 8px; }
.up-f input[type=number] { height: 44px; padding: 0 12px; background: #000000; color: #EDE6DC; border: 1px solid #262626; font-family: var(--serif); font-size: 18px; }
.up-f input[type=range] { width: 100%; accent-color: #FF2A2A; }
.up-m { margin: 14px 0 0; padding: 12px 14px; border: 1px solid #262626; display: grid; gap: 8px; }
.up-m legend { padding: 0 6px; font-family: var(--mono); font-size: 12px; color: #FF2A2A; }
.up-m label { display: flex; gap: 8px; align-items: center; margin: 0; color: #EDE6DC; font-family: var(--serif); font-size: 16px; }
.up-m input { accent-color: #FF2A2A; }
.up-share, .up-firm { display: grid; gap: 8px; }
.up-share[hidden], .up-firm[hidden] { display: none; }
.up-n { margin: 4px 0 0; font-family: var(--serif); font-size: 14px; line-height: 1.5; color: #6E6660; }
.up-out { position: sticky; top: 20px; padding: 24px 26px; background: #0D0D0D; border: 1px solid #262626; background-image: linear-gradient(135deg, #FF2A2A 0 14px, transparent 14px); background-repeat: no-repeat; }
.up-big { margin: 0; font-family: var(--serif); font-size: clamp(22px, 2.6vw, 30px); line-height: 1.35; color: #FFFFFF; }
.up-big b { color: #FF2A2A; font-weight: 600; }
.up-day { position: relative; display: flex; height: 54px; margin: 22px 0 8px; border: 1px solid #3A3A3A; }
.up-day .p { background: #EDE6DC; }
.up-day .u { background: repeating-linear-gradient(135deg, #FF2A2A 0 8px, #C81E1E 8px 16px); }
.up-day span { display: flex; align-items: center; justify-content: center; overflow: hidden; font-family: var(--mono); font-size: 12px; white-space: nowrap; }
.up-day .p { color: #000000; } .up-day .u { color: #FFFFFF; }
.up-clock { display: flex; justify-content: space-between; font-family: var(--mono); font-size: 11px; color: #6E6660; }
.up-stats { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; margin-top: 20px; }
.up-stats div { padding: 12px 14px; border: 1px solid #262626; }
.up-stats b { display: block; font-family: var(--mono); font-weight: 400; font-size: 22px; color: #FFFFFF; }
.up-stats small { font-family: var(--mono); font-size: 11px; color: #ABA097; }
.up-acts { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 20px; }
.up-how { margin-top: 40px; }
.up-how h2 { font-size: 22px; color: #FFFFFF; }
@media (max-width: 860px) { .up { grid-template-columns: 1fr; } .up-out { position: static; } }
"""


# ---------------------------------------------------------------- tools: labour-time, strike fund, safety, press, share, uprisings

TITLE_HREF = {}


def title_href(title):
    return TITLE_HREF.get(title, '')


def build_title_index(works, byslug):
    for a in byslug.values():
        for w in a.get('works', []):
            TITLE_HREF.setdefault(w['title'], w.get('path') if w.get('kind') == 'hosted' else w.get('url', ''))
    for w in works.values():
        if w['kind'] == 'hosted':
            TITLE_HREF[w['title']] = w['path']


TOOL_CSS = """
.tl2 { display: grid; grid-template-columns: minmax(0, 400px) minmax(0, 1fr); gap: 34px; align-items: start; }
.tl2-f { display: grid; gap: 8px; }
.tl2-f label { font-family: var(--mono); font-size: 12px; color: #ABA097; margin-top: 8px; }
.tl2-f input, .tl2-f select { height: 44px; padding: 0 12px; background: #000000; color: #EDE6DC; border: 1px solid #262626; font-family: var(--serif); font-size: 18px; }
.tl2-f .chips { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 4px; }
.tl2-f .chips button { padding: 6px 10px; border: 1px solid #262626; background: none; color: #ABA097; font-family: var(--mono); font-size: 12px; cursor: pointer; }
.tl2-f .chips button:hover { color: #FFFFFF; border-color: #FF2A2A; }
.tl2-n { margin: 4px 0 0; font-family: var(--serif); font-size: 14px; line-height: 1.5; color: #6E6660; }
.tl2-out { position: sticky; top: 20px; padding: 24px 26px; background: #0D0D0D; border: 1px solid #262626; background-image: linear-gradient(135deg, #FF2A2A 0 14px, transparent 14px); background-repeat: no-repeat; }
.tl2-big { margin: 0; font-family: var(--serif); font-size: clamp(22px, 2.6vw, 30px); line-height: 1.35; color: #FFFFFF; }
.tl2-big b { color: #FF2A2A; font-weight: 600; }
.tl2-bars { list-style: none; margin: 20px 0 0; padding: 0; display: grid; gap: 7px; }
.tl2-bars li { display: grid; grid-template-columns: 120px minmax(0, 1fr) 84px; gap: 10px; align-items: center; font-family: var(--mono); font-size: 12px; color: #EDE6DC; }
.tl2-bars li.me { color: #FFFFFF; } .tl2-bars li.me span:first-child { color: #FF2A2A; }
.tl2-bars i { display: block; height: 10px; background: #FF2A2A; min-width: 1px; }
.tl2-bars em { font-style: normal; text-align: right; color: #ABA097; }
.tl2-stats { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; margin-top: 20px; }
.tl2-stats div { padding: 12px 14px; border: 1px solid #262626; }
.tl2-stats b { display: block; font-family: var(--mono); font-weight: 400; font-size: 22px; color: #FFFFFF; }
.tl2-stats small { font-family: var(--mono); font-size: 11px; color: #ABA097; }
.tl2-acts { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 20px; }
.tl2-how { margin-top: 40px; }
.tl2-how h2 { font-size: 22px; color: #FFFFFF; }
@media (max-width: 860px) { .tl2 { grid-template-columns: 1fr; } .tl2-out { position: static; } .tl2-bars li { grid-template-columns: 96px minmax(0, 1fr) 70px; } }
"""

# ILOSTAT modelled estimates for 2025, GDP per hour worked in 2021 international (PPP) dollars
LABOUR_PROD = [('United States', 81.8), ('Germany', 80.5), ('France', 80.2), ('Italy', 74.1), ('Australia', 71.8), ('Canada', 69.8), ('Spain', 68.1),
               ('United Kingdom', 67.3), ('Japan', 52.7), ('Russia', 43.2), ('Turkey', 40.9), ('Argentina', 33.8), ('Egypt', 26.4), ('South Africa', 22.8),
               ('Mexico', 22.7), ('Brazil', 21.2), ('China', 20.6), ('Indonesia', 15.5), ('Vietnam', 12.7), ('Philippines', 12.0), ('India', 10.8),
               ('Bangladesh', 8.8), ('Kenya', 7.3), ('Pakistan', 7.2), ('Nigeria', 6.8), ('Ethiopia', 4.7)]
CPI_2024_OVER_2021 = 313.689 / 270.970   # US CPI-U annual averages, BLS


def build_labour():
    data = json.dumps({'c': LABOUR_PROD, 'cpi': round(CPI_2024_OVER_2021, 4)})
    opts = ''.join(f'<option value="{i}"{" selected" if n == "India" else ""}>{esc(n)}</option>' for i, (n, _) in enumerate(LABOUR_PROD))
    body = f"""<div class="dk-main">
  <section class="dk-hero ab-wrap">
    <p class="dk-kick">{dm()}Labour-time pricer{dm()}</p>
    <h1 class="dk-h1">What does it cost in hours?</h1>
    <p class="dk-lede">Under capitalism things are priced in money. Underneath the money is time: the hours of work it took to make them. Type a price and see how many hours of average work it stands for, in your country and around the world.</p>
  </section>
  <section class="dk-sec ab-wrap">
    <div class="tl2">
      <form class="tl2-f" id="lt-f" onsubmit="return false">
        <label for="lt-p">Price, in US dollars</label><input id="lt-p" type="number" min="0" step="0.01" value="800" inputmode="decimal">
        <div class="chips" aria-label="Examples"><button type="button" data-p="3">A loaf · 3</button><button type="button" data-p="15">A T-shirt · 15</button><button type="button" data-p="800">A phone · 800</button><button type="button" data-p="1500">A laptop · 1,500</button><button type="button" data-p="48000">A new car · 48,000</button></div>
        <label for="lt-c">Your country</label><select id="lt-c">{opts}</select>
        <p class="tl2-n">Example prices are only starting points: put in your own. Prices are in today's US dollars, at purchasing-power parity: what a dollar buys in the United States.</p>
      </form>
      <div class="tl2-out" id="lt-out" aria-live="polite"></div>
    </div>
    <div class="ab-prose tl2-how">
      <h2>How it is worked out</h2>
      <p>For each country we take the value an average hour of work adds to the economy (GDP per hour worked, the International Labour Organization's modelled estimate for 2025, in 2021 international dollars). A price divided by that figure gives the number of hours of average work it corresponds to. Today's dollars are first brought back to 2021 dollars using US consumer prices (CPI-U, 2024 against 2021).</p>
      <p>The bars show the same price measured against each country's average hour. That gap is what matters. The same sum commands many times more hours of work in Nigeria or India than in Germany or the United States. Exchanging goods at their prices across that gap is what writers on unequal exchange call the transfer of value from poorer to richer countries.</p>
      <p>What it cannot show: these are economy-wide averages, not the hours that went into one particular product, which depend on the industry and on everything bought from other industries along the way. Working that out needs input-output tables, the method of Cockshott and Cottrell's <i>Towards a New Socialism</i>. Prices are also not the same thing as Marx's values. Treat the result as an order of magnitude.</p>
      <p>Source: ILOSTAT, statistics on labour productivity; US Bureau of Labor Statistics, Consumer Price Index.</p>
    </div>
  </section>
</div>
<script id="lt-data" type="application/json">{data}</script>"""
    return body


def build_strike():
    body = f"""<div class="dk-main">
  <section class="dk-hero ab-wrap">
    <p class="dk-kick">{dm()}Strike fund calculator{dm()}</p>
    <h1 class="dk-h1">What a strike costs, and who it costs</h1>
    <p class="dk-lede">Put in the size of the workplace, the pay and the length of the strike. See what the strikers lose, how big a fund it takes to pay strike pay, how long it takes to build, and what the stoppage costs the employer each day.</p>
  </section>
  <section class="dk-sec ab-wrap">
    <div class="tl2">
      <form class="tl2-f" id="sf-f" onsubmit="return false">
        <label for="sf-n">Workers on strike</label><input id="sf-n" type="number" min="1" step="1" value="200" inputmode="numeric">
        <label for="sf-w">Average pay for a working day, after tax</label><input id="sf-w" type="number" min="0" step="1" value="120" inputmode="decimal">
        <label for="sf-d">Working days on strike</label><input id="sf-d" type="number" min="1" step="1" value="10" inputmode="numeric">
        <label for="sf-p">Strike pay to aim for, share of a day's pay: <b id="sf-pv">50%</b></label><input id="sf-p" type="range" min="0" max="100" step="5" value="50">
        <label for="sf-s">Already in the fund</label><input id="sf-s" type="number" min="0" step="100" value="20000" inputmode="numeric">
        <label for="sf-m">Members paying in</label><input id="sf-m" type="number" min="0" step="1" value="200" inputmode="numeric">
        <label for="sf-c">Each pays in, per week</label><input id="sf-c" type="number" min="0" step="0.5" value="5" inputmode="decimal">
        <label for="sf-v">Value the employer loses per worker per day (output not made, orders missed)</label><input id="sf-v" type="number" min="0" step="1" value="400" inputmode="decimal">
        <p class="tl2-n">The last figure is the hardest to know: value added per worker, from the company's accounts, is a fair start (revenue minus purchases, divided by employees and working days).</p>
      </form>
      <div class="tl2-out" id="sf-out" aria-live="polite"></div>
    </div>
    <div class="ab-prose tl2-how">
      <h2>Reading the numbers</h2>
      <p>A strike is a contest of who can hold out longer. The workers lose their wages from the first day; the employer loses the value their work would have added, usually several times the wage, and often orders and customers as well. A fund that pays strike pay narrows the workers' side of the gap, and support from other workplaces widens it further.</p>
      <p>Rules on strikes, ballots, notice and strike pay differ from country to country and union to union. Check yours.</p>
      <p>Read: Rosa Luxemburg's <a href="{title_href('The Mass Strike (English translation)') or title_href('Massenstreik, Partei und Gewerkschaften')}">The Mass Strike</a>.</p>
    </div>
  </section>
</div>"""
    return body



CALC_CSS = """
.cx-tabs { display: flex; flex-wrap: wrap; gap: 10px; margin: 26px 0 0; }
.cx-tabs a { display: inline-flex; align-items: center; min-height: 44px; padding: 0 18px; border: 1px solid #5A2226; color: #EDE6DC; font-weight: 600; letter-spacing: 0.08em; text-decoration: none; }
.cx-tabs a[aria-selected="true"] { background: var(--red, #E8222A); border-color: var(--red, #E8222A); color: #000; }
.cx-p > .cx-head { padding-top: 34px; }
.cx-p > .cx-head h2 { margin: 0; font-size: clamp(28px, 3.4vw, 44px); line-height: 1.05; }
.cx-p > .cx-head p { margin: 14px 0 0; max-width: 760px; font-family: var(--serif); font-size: 19px; line-height: 1.55; letter-spacing: 0; text-transform: none; color: var(--mute) !important; }
html.js .cx-p[hidden] { display: none; }
"""

CALC_JS = """(function () {
  var tabs = [].slice.call(document.querySelectorAll('.cx-tabs a')), ps = [].slice.call(document.querySelectorAll('.cx-p'));
  function show(id) {
    if (!ps.some(function (p) { return p.id === id; })) id = ps[0].id;
    ps.forEach(function (p) { p.hidden = p.id !== id; });
    tabs.forEach(function (t) { t.setAttribute('aria-selected', t.hash === '#' + id ? 'true' : 'false'); });
  }
  tabs.forEach(function (t) { t.addEventListener('click', function (e) { e.preventDefault(); history.replaceState(null, '', t.hash); show(t.hash.slice(1)); }); });
  window.addEventListener('hashchange', function () { show(location.hash.slice(1)); });
  show(location.hash.slice(1));
})();
"""


PLAN_CSS = """
.pl { display: grid; grid-template-columns: minmax(260px, 340px) 1fr; gap: 28px; align-items: start; }
@media (max-width: 860px) { .pl { grid-template-columns: 1fr; } }
.pl-pre { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 18px; }
.pl-share { margin: 18px 0 0; }
.pl-o-ctl label { display: block; margin-bottom: 14px; font: 13px/1.3 var(--mono, ui-monospace, monospace); color: #EDE6DC; }
.pl-o-ctl label b { float: right; color: #FF2A2A; font-weight: 400; }
.pl-o-ctl input[type=range] { display: block; width: 100%; accent-color: #FF2A2A; }
.pl-o-ctl small { display: block; font-size: 12px; color: #8A7B75; }
.pl-o-tbl { display: grid; grid-template-columns: 1fr 90px 74px; gap: 6px 10px; align-items: center; margin-top: 6px; font: 12px var(--mono, ui-monospace, monospace); color: #EDE6DC; }
.pl-o-tbl .h { font-size: 11px; color: #8A7B75; text-transform: uppercase; letter-spacing: .06em; }
.pl-o-tbl .nm { padding-left: 8px; border-left: 3px solid var(--c); }
.pl-o-tbl input { width: 100%; accent-color: #FF2A2A; }
.pl-o-tbl select { padding: 4px; background: #0D0D0D; color: #EDE6DC; border: 1px solid #3A3A3A; font: 12px var(--mono, ui-monospace, monospace); }
.pl-o-b { margin: 0; padding-left: 20px; font: 15px/1.5 var(--serif); color: #EDE6DC; }
.pl-o-b b { font-weight: 600; } .pl-o-b em { font-style: normal; font-family: var(--mono, ui-monospace, monospace); font-size: 13px; color: #34CFB0; }
.pl-h { width: 100%; border-collapse: collapse; margin: 12px 0; font: 13px var(--mono, ui-monospace, monospace); color: #EDE6DC; }
.pl-h th, .pl-h td { padding: 6px 8px; border-bottom: 1px solid #1F1F1F; text-align: right; white-space: nowrap; }
.pl-h thead th { font-size: 11px; font-weight: 400; color: #8A7B75; text-transform: uppercase; letter-spacing: 0.06em; }
.pl-h tbody th { text-align: left; font-weight: 400; border-left: 3px solid var(--c); }
.pl-h td button { width: 34px; height: 30px; margin: 0 1px; border: 1px solid #3A3A3A; background: #0D0D0D; color: #EDE6DC; font: 12px var(--mono, ui-monospace, monospace); cursor: pointer; }
.pl-h input { width: 58px; height: 30px; margin: 0 2px; text-align: center; background: #000; color: #FFFFFF; border: 1px solid #3A3A3A; font: 14px var(--mono, ui-monospace, monospace); }
.pl-h .b.ok { color: #34CFB0; } .pl-h .b.short { color: #FF2A2A; } .pl-h .b.over { color: #8A7B75; }
@media (max-width: 700px) { .pl-h { display: block; overflow-x: auto; } .pl-h td button[data-d="-10"], .pl-h td button[data-d="10"] { display: none; } }
.pl-hs { font: 16px/1.5 var(--serif); color: #CFC6BD; } .pl-hs b { color: #FFFFFF; font-weight: 600; }
.pl-solve { padding: 9px 14px; border: 1px solid #FF2A2A; background: #FF2A2A; color: #000; font: 13px var(--mono, ui-monospace, monospace); cursor: pointer; }
.pl-pre button[aria-pressed=true] { border-color: #FF2A2A; color: #FFFFFF; }
.pl-unit { align-items: center; margin: 18px 0 0; }
.pl-unit span { font: 12px var(--mono, ui-monospace, monospace); color: #A89C95; margin-right: 4px; }
.pl-unit button[aria-pressed=true] { border-color: #FF2A2A; color: #FFFFFF; }
#pl-copied { font: 12px var(--mono, ui-monospace, monospace); color: #34CFB0; }
.pl-pre button, .pl-scale button, #pl-copy { padding: 7px 11px; border: 1px solid #3A3A3A; background: #0D0D0D; color: #EDE6DC; font: 12px/1.2 var(--mono, ui-monospace, monospace); letter-spacing: 0.04em; cursor: pointer; }
.pl-pre button:hover, .pl-scale button:hover, #pl-copy:hover { border-color: #FF2A2A; color: #FFFFFF; }
.pl-s { margin-bottom: 14px; padding-left: 10px; border-left: 3px solid var(--c); }
.pl-s label { display: flex; justify-content: space-between; font: 13px/1.3 var(--mono, ui-monospace, monospace); color: #EDE6DC; }
.pl-s label b { color: var(--c); font-weight: 400; }
.pl-s input { width: 100%; accent-color: var(--c); }
.pl-s small { display: block; font-size: 12px; color: #8A7B75; }
.pl-out, .pl-scale-box { padding: 20px; border: 1px solid #262626; background: #0A0A0A; }
.pl-big { margin: 0 0 6px; font-family: var(--head); font-size: clamp(24px, 4vw, 36px); line-height: 1.15; color: #FFFFFF; }
.pl-big b { color: #FF2A2A; font-weight: 400; }
.pl-sub { margin: 0 0 18px; font-family: var(--serif); font-size: 16px; line-height: 1.5; color: #CFC6BD; }
.pl-out h3, .pl-emb h3 { margin: 18px 0 8px; font: 12px/1.3 var(--mono, ui-monospace, monospace); letter-spacing: 0.08em; text-transform: uppercase; color: #A89C95; }
.pl-bars { list-style: none; margin: 0; padding: 0; }
.pl-bars li { display: grid; grid-template-columns: 150px 1fr 48px; gap: 10px; align-items: center; margin: 4px 0; font: 13px/1.3 var(--mono, ui-monospace, monospace); color: #EDE6DC; }
.pl-bars .tr { position: relative; height: 16px; }
.pl-bars i { position: absolute; left: 0; display: block; height: 7px; }
.pl-bars i.t { top: 0; background: #4A4A4A; }
.pl-bars i.p { top: 8px; background: var(--c); transition: width .2s; }
.pl-bars em { font-style: normal; text-align: right; color: #A89C95; }
@media (max-width: 520px) { .pl-bars li { grid-template-columns: 96px 1fr 42px; font-size: 12px; } }
.pl-key { font: 12px/1 var(--mono, ui-monospace, monospace); color: #8A7B75; }
.pl-key i { display: inline-block; width: 14px; height: 7px; margin: 0 4px 0 10px; background: #4A4A4A; }
.pl-key i.p { background: #FF2A2A; }
.pl-two, .pl-emb { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
@media (max-width: 620px) { .pl-two, .pl-emb { grid-template-columns: 1fr; } }
.pl-two ol, .pl-emb ol { margin: 0; padding-left: 20px; font-family: var(--serif); font-size: 15px; line-height: 1.45; color: #EDE6DC; }
.pl-two b { font: 13px var(--mono, ui-monospace, monospace); color: #34CFB0; }
.pl-two div:last-child b { color: #FF6B3D; }
.pl-emb li { display: flex; justify-content: space-between; gap: 10px; }
.pl-emb li b { font: 14px var(--mono, ui-monospace, monospace); color: #F2C14E; }
.pl-n { font-family: var(--serif); font-size: 14px; line-height: 1.5; color: #8A7B75; }
.pl-scale { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin-bottom: 12px; }
.pl-scale select { padding: 7px; background: #0D0D0D; color: #EDE6DC; border: 1px solid #3A3A3A; font: 13px var(--mono, ui-monospace, monospace); }
#pl-scale-out { font-family: var(--serif); font-size: 17px; line-height: 1.5; color: #EDE6DC; min-height: 1.5em; }
#pl-scale-out b { color: #FFFFFF; }
"""


def build_calculators():
    """Three small calculators on one page, one tab each: the unpaid part of the day, labour time in a price, and a strike fund."""
    parts = [('unpaid', 'Unpaid hours', build_unpaid()), ('labour', 'Labour time', build_labour()), ('strike', 'Strike fund', build_strike())]
    panels, tabs = [], []
    for pid, label, body in parts:
        h1 = re.search(r'<h1 class="dk-h1">(.*?)</h1>', body, re.S).group(1)
        lede = re.search(r'<p class="dk-lede">(.*?)</p>', body, re.S).group(1)
        rest = body[body.index('</section>') + len('</section>'):]
        tail = ''
        if '<script id=' in rest:
            i = rest.index('<script id=')
            rest, tail = rest[:i], rest[i:]
        rest = rest.rstrip()
        assert rest.endswith('</div>')
        rest = rest[:-len('</div>')]
        panels.append(f'<div class="cx-p" id="{pid}" role="tabpanel"><div class="cx-head ab-wrap"><h2>{h1}</h2><p class="dk-lede" style="font-size: 19px">{lede}</p></div>{rest}</div>{tail}')
        tabs.append(f'<a href="#{pid}" role="tab" aria-controls="{pid}">{label}</a>')
    body = f"""<div class="dk-main">
  <section class="dk-hero ab-wrap">
    <p class="dk-kick">{dm()}Analysis{dm()}</p>
    <h1 class="dk-h1">Calculators</h1>
    <p class="dk-lede">Three calculators that run on your own numbers. One shows how much of your working day you're actually paid for, one turns a price into hours of work, and one shows what a strike costs both sides. Nothing you type leaves your browser.</p>
    <nav class="cx-tabs" role="tablist" aria-label="Calculators">{''.join(tabs)}</nav>
  </section>
  {''.join(panels)}
</div>"""
    (ROOT / 'assets' / 'calc.js').write_text(CALC_JS, encoding='utf-8')
    js = ''.join(f'<script src="/assets/{n}.js?v={_v(f"assets/{n}.js")}" defer></script>\n' for n in ('unpaid', 'labour', 'strike', 'calc'))
    out = page('Calculators · TIA', 'Three calculators: the unpaid part of your working day, the hours of work behind a price, and what a strike costs each side.',
               '/calculators/', body, css=ABOUT_CSS + UNPAID_CSS + TOOL_CSS + CALC_CSS, script=False, active='Analysis', scripts=js)
    p = ROOT / 'calculators'
    p.mkdir(exist_ok=True)
    (p / 'index.html').write_text(out, encoding='utf-8')
    for pid, label, _ in parts:
        redirect_stub(f'/{pid}/', f'/calculators/#{pid}', label)


SAFETY = [
    ('Before you go', '#FF2A2A', [
        'Find out where and when it is, who is organising it, and what to expect. Go with people you know and agree a place to meet if you get separated.',
        'Arrange a check-in: a friend who is not going, who will expect a call afterwards and knows what to do if it does not come.',
        'Write one emergency phone number on your skin in permanent marker, in case you lose your phone.',
        'Find out what the law allows where you are: on the route, face coverings, what you must carry. Rules differ widely from country to country and from day to day.']),
    ('Your phone', '#4DA3FF', [
        'Lock it with a strong passcode and turn on encryption. Turn off fingerprint and face unlock for the day: a passcode is harder to force out of you than a face or a finger.',
        'Back it up before you go, somewhere safe and encrypted.',
        'Use Signal for messages and calls, with disappearing messages where it makes sense. Log out of accounts you do not need.',
        'Think about leaving it at home, or bringing a spare phone with little on it.',
        'Airplane mode, with Wi-Fi, Bluetooth and location off, stops most tracking. Only switching it off stops all of it.',
        'Learn how to open the camera without unlocking the phone.']),
    ('What to bring and wear', '#F2C14E', [
        'Water, for drinking and for rinsing eyes and skin. Snacks, any medication you need, a small first-aid kit.',
        'Comfortable shoes, clothes that cover your skin, a change of clothes.',
        'Some cash, for transport home without a card that tracks you. Identification if the law requires it.',
        'Shatter-resistant eye protection, such as sunglasses or swim goggles.',
        'A pen and paper, and a watch, for noting what you see.']),
    ('During', '#34CFB0', [
        'Stay with your group and keep your meeting place in mind. Know your ways out of the area.',
        'Assume that what you send and where you are can be watched. Encryption hides what you say, not who you talk to or where you are.',
        'Before you post photos or video, get consent from the people in them, or cover their faces and tattoos, and strip the location data. Our photo cleaner does both in your browser, at /safety/photos/; or send the photo to yourself in Signal and save the copy.',
        'If someone is hurt, get them medical help. Being injured gives you a right to care.']),
    ('If you are stopped or detained', '#B48CFF', [
        'Stay calm. In many countries you can say that you choose to remain silent and want a lawyer, but the rules are not the same everywhere: find out yours before you go.',
        'Do not lie. You can say that you do not consent to a search of your phone.',
        'Send the message you arranged, if you can.']),
    ('After', '#EDE6DC', [
        'Make your check-in call.',
        'Write down what you saw while it is fresh: times, places, badge numbers, injuries. Keep photos of injuries.',
        'If your phone was taken, talk to a lawyer before doing anything to the accounts on it.',
        'Look after each other. Talk about what happened.']),
]


def build_safety():
    secs = ''.join(f"""<section class="sg-s" style="--c: {c}"><h2>{esc(h)}</h2><ul>{''.join(f'<li>{esc(x)}</li>' for x in items)}</ul></section>""" for h, c, items in SAFETY)
    body = f"""<div class="dk-main">
  <section class="dk-hero ab-wrap">
    <p class="dk-kick">{dm()}Protest safety{dm()}</p>
    <h1 class="dk-h1">Going to a protest</h1>
    <p class="dk-lede">How to look after yourself, your phone and the people around you. General guidance gathered from the Electronic Frontier Foundation and Amnesty International. It is not legal advice, and laws differ: check the rules where you live.</p>
  </section>
  <div class="ab-wrap sg">{secs}</div>
  <section class="dk-sec ab-wrap"><div class="ab-prose">
    <h2>Read more</h2>
    <p><a href="https://ssd.eff.org/module/attending-protest" target="_blank" rel="noopener">Attending a protest ↗</a>, EFF Surveillance Self-Defense, with phone settings step by step. <a href="https://ssd.eff.org/module/attending-protests-international" target="_blank" rel="noopener">The international version ↗</a>.</p>
    <p><a href="https://www.amnesty.org.au/?p=669075" target="_blank" rel="noopener">How to stay safe at a protest ↗</a>, Amnesty International Australia.</p>
    <p><a href="/calculators/#strike">Strike fund calculator</a> · <a href="{title_href('The Mass Strike (English translation)') or title_href('Massenstreik, Partei und Gewerkschaften')}">The Mass Strike</a>, by Rosa Luxemburg</p>
    <p class="sg-print"><button type="button" class="dk-btn alt" onclick="window.print()">Print this page</button></p>
  </div></section>
</div>"""
    css = ABOUT_CSS + """
.sg { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 18px; }
.sg-s { padding: 20px 22px; border: 1px solid #262626; border-top: 4px solid var(--c); background: #0D0D0D; }
.sg-s h2 { margin: 0 0 10px; font-size: 22px; color: #FFFFFF; }
.sg-s ul { margin: 0; padding-left: 18px; display: grid; gap: 8px; }
.sg-s li { font-family: var(--serif); font-size: 16px; line-height: 1.55; color: #EDE6DC; }
@media print { .dk-head, .dk-foot, .sg-print, .rd-mini { display: none !important; } body, .sg-s { background: #FFFFFF !important; color: #000000 !important; } .sg-s * { color: #000000 !important; } .sg-s { break-inside: avoid; border-color: #000000; } }
"""
    out = page('Going to a protest · TIA', 'Protest safety: how to look after yourself, your phone and the people around you. Gathered from EFF and Amnesty International.',
               '/safety/', body, css=css, script=False, active=None)
    p = ROOT / 'safety'
    p.mkdir(exist_ok=True)
    (p / 'index.html').write_text(out, encoding='utf-8')


def build_press_share():
    common = """<label for="ps-c">Which part</label><select id="ps-c"><option value="all">The whole text</option></select>"""
    body = f"""<div class="dk-main">
  <section class="dk-hero ab-wrap ps-hide">
    <p class="dk-kick">{dm()}Samizdat press{dm()}</p>
    <h1 class="dk-h1">Print it as a booklet</h1>
    <p class="dk-lede">Any text in the archive as a folded A5 pamphlet: the pages are put in the right order for printing on both sides of A4 and folding down the middle, with a cover and a code that leads back to the full text.</p>
  </section>
  <section class="dk-sec ab-wrap">
    <div class="ps-ctl ps-hide" id="ps-ctl">
      <p class="ps-t" id="ps-title">Loading…</p>
      <div class="tl2-f">
        {common}
        <label for="ps-l">Layout</label><select id="ps-l"><option value="booklet">Folded booklet: two A5 pages on each side of A4</option><option value="plain">Single A5 pages, in order</option></select>
        <label for="ps-s">Type size</label><select id="ps-s"><option value="9.5">Small</option><option value="10.5" selected>Medium</option><option value="12">Large</option></select>
        <button type="button" class="dk-btn" id="ps-go">Lay out the pages</button>
        <button type="button" class="dk-btn alt" id="ps-print" hidden>Print</button>
        <p class="tl2-n" id="ps-help">For the booklet: print on both sides, flipping on the short edge, then fold the stack in half and staple along the fold.</p>
      </div>
    </div>
    <div class="ps-out" id="ps-out"></div>
  </section>
</div>"""
    css = ABOUT_CSS + TOOL_CSS + """
.ps-ctl { max-width: 560px; margin-bottom: 26px; }
.ps-t { margin: 0 0 6px; font-family: var(--serif); font-size: 22px; color: #FFFFFF; }
.ps-out { display: grid; gap: 22px; justify-items: center; }
.ps-sheet { display: flex; background: #FFFFFF; box-shadow: 0 10px 30px #000000; }
.ps-sheet.landscape { width: 297mm; height: 210mm; } .ps-sheet.single { width: 148mm; height: 210mm; }
.ps-pg { position: relative; width: 148mm; height: 210mm; padding: 15mm 13mm 16mm; box-sizing: border-box; overflow: hidden; color: #111111; font-family: 'Source Serif 4', Georgia, serif; font-size: var(--fs, 10.5pt); line-height: 1.42; hyphens: auto; text-align: justify; }
.ps-pg + .ps-pg { border-left: 1px dashed #DDDDDD; }
.ps-pg p { margin: 0 0 0.55em; text-indent: 1.2em; } .ps-pg p.first, .ps-pg h2 + p, .ps-pg h3 + p { text-indent: 0; }
.ps-pg h2 { margin: 0.6em 0 0.5em; font-family: 'Monogrid', Archivo, sans-serif; font-weight: 400; font-size: 1.35em; line-height: 1.15; text-align: left; color: #B00000; }
.ps-pg h3 { margin: 0.6em 0 0.4em; font-size: 1.05em; text-align: left; }
.ps-pg blockquote { margin: 0 0 0.6em 1em; font-size: 0.95em; }
.ps-pg .num { position: absolute; bottom: 8mm; left: 0; right: 0; text-align: center; font-family: 'Monogrid', monospace; font-size: 8pt; color: #666666; }
.ps-cover { display: flex; flex-direction: column; justify-content: space-between; background: #0A0A0A; color: #FFFFFF; text-align: left; }
.ps-cover .k { font-family: 'Monogrid', monospace; font-size: 8pt; color: #FF2A2A; letter-spacing: 0.04em; }
.ps-cover h1 { margin: 10mm 0 4mm; font-family: 'Monogrid', Archivo, sans-serif; font-weight: 400; font-size: 24pt; line-height: 1.08; color: #FFFFFF; }
.ps-cover .by { font-size: 12pt; color: #EDE6DC; }
.ps-cover .foot { display: flex; align-items: flex-end; justify-content: space-between; gap: 8mm; font-family: 'Monogrid', monospace; font-size: 7pt; color: #ABA097; }
.ps-cover svg { width: 26mm; height: 26mm; background: #FFFFFF; padding: 2mm; }
.ps-cover .bar { height: 3mm; background: #FF2A2A; margin-top: 4mm; }
.ps-back { display: flex; flex-direction: column; justify-content: flex-end; font-family: 'Monogrid', monospace; font-size: 7.5pt; color: #444444; text-align: left; }
@media print {
  @page { size: A4 landscape; margin: 0; }
  html.ps-plain-print { }
  body * { visibility: hidden; } .ps-out, .ps-out * { visibility: visible; }
  .ps-out { position: absolute; left: 0; top: 0; display: block; gap: 0; }
  .ps-sheet { box-shadow: none; break-after: page; page-break-after: always; margin: 0; }
  .ps-pg + .ps-pg { border-left: 0; }
  .ex-toast, .ex-cookie { display: none !important; }
}
"""
    scripts = ('<script src="/assets/vendor/qrcodegen.js?v=1" defer></script>\n'
               '<script src="/assets/press.js?v=' + _v('assets/press.js') + '" defer></script>\n')
    out = page('Samizdat press · TIA', 'Print any text in the archive as a folded A5 booklet, with a cover and a code back to the full text.',
               '/press/', body, css=css, script=False, active=None, scripts=scripts)
    p = ROOT / 'press'
    p.mkdir(exist_ok=True)
    (p / 'index.html').write_text(out.replace('<link rel="canonical"', '<meta name="robots" content="noindex">\n<link rel="canonical"'), encoding='utf-8')

    body = f"""<div class="dk-main">
  <section class="dk-hero ab-wrap">
    <p class="dk-kick">{dm()}Pass it on{dm()}</p>
    <h1 class="dk-h1">Share a text without the internet</h1>
    <p class="dk-lede">Pass a text from one phone to another with no connection at all. One screen plays a stream of codes; the other phone's camera reads them, puts the text back together and keeps it.</p>
  </section>
  <section class="dk-sec ab-wrap">
    <div class="sh2-tabs" role="tablist"><button type="button" role="tab" aria-selected="true" data-tab="send">Send</button><button type="button" role="tab" aria-selected="false" data-tab="get">Receive</button><button type="button" role="tab" aria-selected="false" data-tab="kept">Received texts</button></div>
    <div class="sh2-p" data-p="send">
      <div class="tl2-f" style="max-width:560px">
        <p class="ps-t" id="sh-title">Open a text and press Share offline, or pick one:</p>
        <label for="sh-t">Text</label><select id="sh-t"></select>
        {common.replace('ps-c', 'sh-c')}
        <button type="button" class="dk-btn" id="sh-go">Start sending</button>
        <p class="tl2-n" id="sh-info"></p>
      </div>
      <div class="sh2-qr" id="sh-qr" hidden><canvas id="sh-cv" width="600" height="600" aria-label="Code being sent"></canvas><p id="sh-n"></p><button type="button" class="dk-btn alt" id="sh-stop">Stop</button></div>
    </div>
    <div class="sh2-p" data-p="get" hidden>
      <p class="tl2-n">Point the camera at the codes on the other screen and hold still. Codes are collected in any order; the text appears when every one has been read.</p>
      <button type="button" class="dk-btn" id="rc-go">Turn on the camera</button>
      <div class="sh2-cam" id="rc-cam" hidden><video id="rc-v" playsinline muted></video><div class="sh2-grid" id="rc-grid"></div><p id="rc-n"></p><button type="button" class="dk-btn alt" id="rc-stop">Stop</button></div>
      <p class="tl2-n" id="rc-msg"></p>
    </div>
    <div class="sh2-p" data-p="kept" hidden><div id="kp-list"></div><article class="sh2-read" id="kp-read" hidden></article></div>
  </section>
</div>"""
    css2 = ABOUT_CSS + TOOL_CSS + """
.ps-t { margin: 0 0 6px; font-family: var(--serif); font-size: 20px; color: #FFFFFF; }
.sh2-tabs { display: flex; gap: 6px; margin-bottom: 22px; }
.sh2-tabs button { min-height: 42px; padding: 0 16px; border: 1px solid #262626; background: none; color: #EDE6DC; font-family: var(--font); font-size: 14px; cursor: pointer; }
.sh2-tabs button[aria-selected="true"] { background: #EDE6DC; color: #000000; }
.sh2-p[hidden] { display: none; }
.sh2-qr { margin-top: 22px; display: grid; justify-items: center; gap: 12px; }
.sh2-qr canvas { width: min(92vw, 520px); height: auto; aspect-ratio: 1; background: #FFFFFF; image-rendering: pixelated; }
.sh2-qr p, .sh2-cam p { margin: 0; font-family: var(--mono); font-size: 13px; color: #ABA097; }
.sh2-cam { margin-top: 18px; display: grid; gap: 12px; justify-items: start; }
.sh2-cam video { width: min(92vw, 520px); background: #000000; border: 1px solid #262626; }
.sh2-grid { display: flex; flex-wrap: wrap; gap: 3px; max-width: 520px; }
.sh2-grid i { width: 10px; height: 10px; background: #262626; } .sh2-grid i.on { background: #34CFB0; }
#kp-list ul { list-style: none; margin: 0; padding: 0; }
#kp-list li { display: flex; justify-content: space-between; gap: 14px; padding: 12px 0; border-bottom: 1px solid #1A1A1A; }
#kp-list button { border: 0; background: none; padding: 0; color: #EDE6DC; font-family: var(--serif); font-size: 18px; text-align: left; cursor: pointer; }
#kp-list small { font-family: var(--mono); font-size: 12px; color: #6E6660; }
.sh2-read { max-width: 40em; margin-top: 24px; font-family: var(--serif); font-size: 19px; line-height: 1.7; color: #EDE6DC; }
.sh2-read h1 { font-size: 30px; color: #FFFFFF; } .sh2-read h2 { font-size: 22px; color: #FF2A2A; margin-top: 1.4em; }
"""
    scripts = ('<script src="/assets/vendor/qrcodegen.js?v=1" defer></script>\n<script src="/assets/vendor/jsQR.js?v=1" defer></script>\n'
               '<script src="/assets/share.js?v=' + _v('assets/share.js') + '" defer></script>\n')
    out = page('Share a text offline · TIA', 'Pass a text from one phone to another with no internet: a stream of codes read by the camera.',
               '/share/', body, css=css2, script=False, active=None, scripts=scripts)
    p = ROOT / 'share'
    p.mkdir(exist_ok=True)
    (p / 'index.html').write_text(out.replace('<link rel="canonical"', '<meta name="robots" content="noindex">\n<link rel="canonical"'), encoding='utf-8')


def build_share_list(works, nm):
    rows = [(w['title'], w['path']) for w in works.values() if w['kind'] == 'hosted' and w.get('lang', 'en') == 'en']
    if nm:
        rows += [(w['title'], w['path']) for p in nm['people'] for w in p['works'] if w['kind'] == 'hosted' and w.get('path') and w.get('lang', 'en') == 'en']
    rows = sorted(set(rows))
    (ROOT / 'assets' / 'texts.json').write_text(json.dumps(rows, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    return len(rows)


def build_uprisings():
    global UPRISING_MAPS
    ups = json.loads((CONTENT / 'uprisings.json').read_text(encoding='utf-8'))
    p_ = CONTENT / 'uprising_maps.json'
    UPRISING_MAPS = json.loads(p_.read_text(encoding='utf-8')) if p_.exists() else {}
    css = ABOUT_CSS + """
.up2 { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 420px); gap: 36px; align-items: start; }
.up2-tl { list-style: none; margin: 0; padding: 0; border-left: 2px solid #262626; }
.up2-tl li { position: relative; padding: 0 0 34px 26px; opacity: 0.45; transition: opacity 0.3s; }
.up2-tl li.on { opacity: 1; }
.up2-tl li::before { content: ""; position: absolute; left: -7px; top: 6px; width: 12px; height: 12px; background: #262626; transform: rotate(45deg); }
.up2-tl li.on::before { background: var(--c); }
.up2-tl .d { font-family: var(--mono); font-size: 13px; color: var(--c); }
.up2-tl h3 { margin: 4px 0 6px; font-size: 22px; color: #FFFFFF; }
.up2-tl .pl { font-family: var(--mono); font-size: 11px; color: #6E6660; }
.up2-tl p { margin: 6px 0 0; font-family: var(--serif); font-size: 18px; line-height: 1.6; color: #EDE6DC; }
.up2-map { position: sticky; top: 24px; padding: 14px; border: 1px solid #262626; background: #050505; }
.up2-map svg { display: block; width: 100%; height: auto; }
.up2-map text { font-family: var(--mono); font-size: 11px; fill: #A39A92; paint-order: stroke; stroke: #000; stroke-width: 3px; stroke-linejoin: round; }
.up2-map .pt circle { fill: #4A4440; stroke: #000; stroke-width: 1.5px; transition: r 0.3s, fill 0.3s; }
.up2-map .pt.on circle { fill: var(--c); }
.up2-map .pt.on text { fill: #FFFFFF; }
.up2-map .pt.was circle { fill: #8A807A; }
.up2-cap { margin: 10px 0 0; font-family: var(--mono); font-size: 11px; color: #6E6660; }
.up2-lesson { margin-top: 30px; padding: 22px 24px; border: 1px solid #262626; border-left: 5px solid var(--c); background: #0D0D0D; }
.up2-lesson p { margin: 0; font-family: var(--serif); font-size: 18px; line-height: 1.6; color: #EDE6DC; }
.up2-lesson .r { margin-top: 12px; font-family: var(--mono); font-size: 13px; }
.up2-lesson .r a { color: #FFFFFF; margin-right: 16px; }
.up2-src { margin: 16px 0 0; max-width: 52em; font-family: var(--serif); font-size: 14px; line-height: 1.55; color: #6E6660; }
.up2-src a { color: #ABA097; }
.up2-idx { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 18px; }
.up2-card { display: block; padding: 22px; border: 1px solid #262626; border-top: 4px solid var(--c); background: #0D0D0D; color: #EDE6DC; }
.up2-card:hover { border-color: var(--c); }
.up2-card b { display: block; font-family: var(--head); font-weight: 400; font-size: 26px; color: #FFFFFF; }
.up2-card small { display: block; margin: 6px 0 10px; font-family: var(--mono); font-size: 12px; color: var(--c); }
.up2-card span { font-family: var(--serif); font-size: 16px; line-height: 1.55; }
@media (max-width: 900px) { .up2 { grid-template-columns: 1fr; } .up2-map { position: sticky; top: 0; z-index: 3; order: -1; } .up2-map svg { max-height: 32vh; } }
"""
    cards = ''
    for u in ups:
        pl = u['places']
        lats = [v[1] for v in pl.values()]; lons = [v[2] for v in pl.values()]
        la0, la1, lo0, lo1 = min(lats), max(lats), min(lons), max(lons)
        k = math.cos(math.radians((la0 + la1) / 2))
        w_ = (lo1 - lo0) * k or 1; h_ = (la1 - la0) or 1
        Wm, Hm, pad = 400, max(220, min(420, 400 * h_ / w_)), 46
        def xy(la, lo):
            return pad + (lo - lo0) * k / w_ * (Wm - 2 * pad), pad + (la1 - la) / h_ * (Hm - 2 * pad)
        pts, boxes = '', []
        for key, (name, la, lo) in sorted(pl.items(), key=lambda kv: -kv[1][1]):
            x, y = xy(la, lo)
            anchor = 'end' if x > Wm * 0.6 else 'start'
            tw = len(name) * 6.6
            x0 = x - 10 - tw if anchor == 'end' else x + 10
            ly = y + 4
            for _ in range(8):   # push a label down until it clears the others
                if any(abs(ly - by) < 13 and x0 < bx + bw and bx < x0 + tw for bx, by, bw in boxes):
                    ly += 13
                else:
                    break
            boxes.append((x0, ly, tw))
            lead = f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x0 + (tw if anchor == "end" else 0):.1f}" y2="{ly - 4:.1f}" stroke="#5A5250"/>' if abs(ly - y - 4) > 1 else ''
            pts += f'<g class="pt" data-k="{key}">{lead}<circle cx="{x:.1f}" cy="{y:.1f}" r="6"/><text x="{x + (-10 if anchor == "end" else 10):.1f}" y="{ly:.1f}" text-anchor="{anchor}">{esc(name)}</text></g>'
        grid = ''.join(f'<line x1="0" x2="{Wm}" y1="{y}" y2="{y}" stroke="#ffffff" stroke-opacity="0.04"/>' for y in range(0, int(Hm), 40)) + ''.join(f'<line y1="0" y2="{Hm:.0f}" x1="{x}" x2="{x}" stroke="#ffffff" stroke-opacity="0.04"/>' for x in range(0, Wm, 40))
        base = ''
        bm = UPRISING_MAPS.get(u['slug'])
        if bm:   # land and sea, built-up areas and rivers (Natural Earth; no borders, since today's would be wrong for the period)
            def pth(pts_, close):
                return 'M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in (xy(la, lo) for lo, la in pts_)) + ('Z' if close else '')
            city = (lo1 - lo0) < 1
            base = (f'<rect width="{Wm}" height="{Hm:.0f}" fill="#0B1E2E"/>'
                    + f'<path d="{"".join(pth(r, True) for r in bm["land"])}" fill="#1B1B1B" fill-rule="nonzero"/>'
                    + (f'<path d="{"".join(pth(r, True) for r in bm["lakes"])}" fill="#0B1E2E"/>' if bm['lakes'] else '')
                    + (f'<path d="{"".join(pth(r, True) for r in bm["urban"])}" fill="#262020"/>' if bm['urban'] else '')
                    + f'<path d="{"".join(pth(r["p"], False) for r in bm["rivers"])}" fill="none" stroke="#2B5C86" stroke-width="{4 if city else 1.3}" stroke-linejoin="round" stroke-linecap="round"/>')
        svg = f'<svg viewBox="0 0 {Wm} {Hm:.0f}" role="img" aria-label="Map of the places in this story">{base}{grid}{pts}</svg>'
        evs = ''.join(f'<li data-k="{e[1]}"><span class="d">{esc(e[0])}</span><h3>{esc(e[2])}</h3><span class="pl">{esc(pl[e[1]][0])}</span><p>{esc(e[3])}</p></li>' for e in u['events'])
        reads = ''
        for t, _ in u['read']:
            h = title_href(t)
            if h:
                ext = h.startswith('http')
                reads += f'<a href="{attr(h)}"{" target=\"_blank\" rel=\"noopener\"" if ext else ""}>{esc(t)}{" ↗" if ext else " →"}</a>'
        body = f"""<div class="dk-main" style="--c: {u['colour']}">
  <section class="dk-hero ab-wrap">
    <p class="dk-kick"><a href="/uprisings/" style="color:inherit">{dm()}Anatomy of an uprising</a>{dm()}</p>
    <h1 class="dk-h1">{esc(u['title'])}</h1>
    <p class="dk-lede"><b style="color:{u['colour']};font-weight:400;font-family:var(--mono);font-size:15px;display:block;margin-bottom:8px">{esc(u['dates'])}</b>{esc(u['lede'])}</p>
  </section>
  <div class="ab-wrap up2">
    <ol class="up2-tl" id="up-tl">{evs}</ol>
    <aside class="up2-map" id="up-map">{svg}<p class="up2-cap">Scroll the timeline and the places light up. Rivers, coast and towns are drawn as they are today, roughly.</p></aside>
  </div>
  <section class="dk-sec ab-wrap"><div class="up2-lesson"><p>{esc(u['lesson'])}</p><div class="r">{reads}</div></div>
    <p class="up2-src">A summary written by TIA from standard histories; dates are New Style everywhere except Russia in 1917, which used the Old Style calendar. Read the texts and check the sources: {' · '.join(f'<a href="{attr(s[1])}" target="_blank" rel="noopener">{esc(s[0])} ↗</a>' for s in u.get('sources', []))}</p></section>
</div>"""
        out = page(f"{u['title']} · Anatomy of an uprising · TIA", f"{u['title']}, {u['dates']}: the events, place by place and day by day, and what the movement concluded from them.",
                   f"/uprisings/{u['slug']}/", body, css=css, script=False, active='Archive', scripts='<script src="/assets/uprisings.js?v=' + _v('assets/uprisings.js') + '" defer></script>\n')
        d = ROOT / 'uprisings' / u['slug']
        d.mkdir(parents=True, exist_ok=True)
        (d / 'index.html').write_text(out, encoding='utf-8')
        cards += f'<a class="up2-card" href="/uprisings/{u["slug"]}/" style="--c: {u["colour"]}"><b>{esc(u["title"])}</b><small>{esc(u["dates"])}</small><span>{esc(u["lede"])}</span></a>'
    body = f"""<div class="dk-main">
  <section class="dk-hero ab-wrap">
    <p class="dk-kick">{dm()}Anatomy of an uprising{dm()}</p>
    <h1 class="dk-h1">Day by day, place by place</h1>
    <p class="dk-lede">Eight moments when the working class came close to power, from Paris in 1871 to Budapest in 1956, told event by event with the places on a map, and what the movement concluded from each.</p>
  </section>
  <section class="dk-sec ab-wrap"><div class="up2-idx">{cards}</div></section>
</div>"""
    out = page('Anatomy of an uprising · TIA', 'The Paris Commune, October 1917, Germany, Turin, Hungary 1919, Shanghai 1927, Barcelona 1937 and Hungary 1956, day by day and place by place.',
               '/uprisings/', body, css=css, script=False, active='Archive')
    (ROOT / 'uprisings' / 'index.html').write_text(out, encoding='utf-8')
    return len(ups)




def build_plan():
    body = f"""<div class="dk-main">
  <section class="dk-hero ab-wrap">
    <p class="dk-kick">{dm()}Planning engine{dm()}</p>
    <h1 class="dk-h1">Plan the economy</h1>
    <p class="dk-lede">This is the US economy as 71 industries and what each one sells to the others. Decide what society should produce and the engine works out what each industry has to make, and how many hours of labour it all takes.</p>
  </section>
  <section class="dk-sec ab-wrap" id="pl-app">
    <div class="pl">
      <div id="pl-ctl"><p class="pl-n">Loading the economy…</p></div>
      <div class="pl-out" id="pl-out" aria-live="polite"></div>
    </div>
  </section>
  <section class="dk-sec ab-wrap">
    <h2 class="dk-h2">Where the work goes</h2>
    <p class="pl-n" id="pl-emb-note"></p>
    <div class="pl-emb" id="pl-emb"></div>
  </section>
  <section class="dk-sec ab-wrap" id="best">
    <h2 class="dk-h2">Find the best plan</h2>
    <p class="pl-n">Above, you choose the plan and the engine counts what it costs. Here the engine chooses: set the limits and what matters most, and it finds the plan that gives the most of it. This is the problem Leonid Kantorovich solved for Soviet industry in 1939, and later won the Nobel prize for: linear programming.</p>
    <div class="pl" id="pl-opt"><div class="pl-o-ctl"></div><div class="pl-out pl-o-out" aria-live="polite"></div></div>
  </section>
  <section class="dk-sec ab-wrap">
    <h2 class="dk-h2">Try it by hand</h2>
    <p class="pl-n">A small economy where every good is made from the others. Balance it yourself so nothing runs short and nothing is wasted, then let the solver do it.</p>
    <div class="pl-scale-box" id="pl-hand"></div>
  </section>
  <section class="dk-sec ab-wrap">
    <h2 class="dk-h2">Can it scale?</h2>
    <p class="pl-n">The old objection to planning is that no one could ever solve the equations for a whole economy. Here is a made-up economy, far bigger than the one above, each industry drawing on 12 others, solved in your browser.</p>
    <div class="pl-scale-box">
      <div class="pl-scale"><label for="pl-scale-n">Industries</label><select id="pl-scale-n"><option value="1000">1,000</option><option value="10000" selected>10,000</option><option value="100000">100,000</option><option value="250000">250,000</option></select><button type="button" id="pl-scale-go">Solve it</button></div>
      <p id="pl-scale-out" aria-live="polite"></p>
    </div>
  </section>
  <section class="dk-sec ab-wrap"><div class="ab-prose">
    <h2>How it works</h2>
    <p>Every industry uses up the products of other industries. The input-output table records, for each dollar of output, how much each industry buys from each of the others: the steel in a car, the electricity in the steel, the coal in the electricity. Wassily Leontief built the first of these tables for the United States in the 1930s, and Soviet planners worked with the same mathematics under the name of material balances.</p>
    <p>If <i>A</i> is that table and <i>y</i> is what society wants for its own use (food on tables, housing, hospitals, buses), then the total each industry must produce, <i>x</i>, has to cover <i>y</i> and also everything the industries use up making each other's inputs: <i>x</i> = <i>A</i><i>x</i> + <i>y</i>, so <i>x</i> = (<i>I</i> − <i>A</i>)<sup>−1</sup><i>y</i>. Labour is counted in hours actually worked: each industry's wage bill per dollar of output, turned into hours using the government's figures for hours worked in its sector. You can switch to counting wages instead.</p>
    <p>The scale test works the same equation by repetition: start from what is wanted, add what is needed to make it, then what is needed to make that, until the totals stop changing. Paul Cockshott and Allin Cottrell argued in <i>Towards a New Socialism</i> (1993) that methods like this put the plan for a whole economy within reach of ordinary computers.</p>
    <h2>What it leaves out</h2>
    <p>This is a demonstration, not a plan. Hours are known for 18 broad sectors, not for each of the 71 industries, so industries in the same sector share an hourly rate. An hour of a surgeon's work counts the same as an hour of a cleaner's; Marx treated skilled labour as a multiple of simple labour, and this leaves that out. The table is in money at 2019 prices, and at this level a whole industry is treated as one product. It assumes each industry keeps today's methods and that more output always takes the same inputs per unit, with no limits on machines, land or resources, and no growth or investment beyond what is in final use. Imports are counted as if they were made at home. The source table leaves the trade margins of wholesalers and some shops blank, so here those are counted as final use.</p>
    <p class="pl-n">Data: US Bureau of Economic Analysis, 2019 Use table at summary level (public domain), as gathered in Umer Farooq's open input-output repository on GitHub. Hours worked: BEA NIPA Table 6.9D, 2019, through FRED.</p>
  </div></section>
</div>"""
    out = page('Planning engine · TIA', 'Plan the US economy in 71 industries. Choose what to produce and see what each industry has to make and how many hours of work it takes.',
               '/plan/', body, css=ABOUT_CSS + PLAN_CSS, script=False, active='Analysis', scripts='<script src="/assets/lp.js?v=' + _v('assets/lp.js') + '" defer></script>\n<script src="/assets/plan.js?v=' + _v('assets/plan.js') + '" defer></script>\n')
    p = ROOT / 'plan'
    p.mkdir(exist_ok=True)
    (p / 'index.html').write_text(out, encoding='utf-8')


GALAXY_CSS = """
.gx { display: grid; grid-template-columns: 1fr 360px; gap: 0; border: 1px solid #262626; background: #030203; }
@media (max-width: 900px) { .gx { grid-template-columns: 1fr; } }
.gx-stage { position: relative; height: min(78vh, 760px); min-height: 420px; touch-action: none; }
.gx-stage canvas { display: block; cursor: grab; }
#gx-load[hidden] { display: none; }
#gx-load { position: absolute; inset: 0; display: grid; place-items: center; font: 13px var(--mono, ui-monospace, monospace); color: #A89C95; }
#gx-tip { position: absolute; z-index: 2; max-width: 220px; padding: 6px 8px; background: rgba(0,0,0,.85); border: 1px solid #3A3A3A; font: 12px/1.35 var(--mono, ui-monospace, monospace); color: #EDE6DC; pointer-events: none; }
#gx-tip b { display: block; color: #FFFFFF; font-weight: 400; }
#gx-count { position: absolute; left: 12px; bottom: 10px; font: 11px var(--mono, ui-monospace, monospace); color: #8A7B75; pointer-events: none; }
.gx-side-wrap { border-left: 1px solid #262626; padding: 16px; max-height: min(78vh, 760px); overflow-y: auto; }
@media (max-width: 900px) { .gx-side-wrap { border-left: 0; border-top: 1px solid #262626; max-height: none; } }
#gx-f { display: flex; gap: 6px; }
#gx-q { flex: 1; min-width: 0; padding: 9px; background: #0D0D0D; color: #FFFFFF; border: 1px solid #3A3A3A; font: 15px var(--serif); }
#gx-f button, .gx-clear, .gx-modes button, .gx-try button { padding: 8px 10px; border: 1px solid #3A3A3A; background: #0D0D0D; color: #EDE6DC; font: 12px var(--mono, ui-monospace, monospace); cursor: pointer; }
.gx-modes button[aria-pressed=true] { border-color: #FF2A2A; color: #FFFFFF; }
.gx-try { display: flex; flex-wrap: wrap; gap: 5px; margin: 8px 0 12px; }
.gx-try button { padding: 4px 7px; font-size: 11px; color: #A89C95; }
.gx-modes { display: flex; gap: 6px; margin: 0 0 12px; }
.gx-n { font: 12px var(--mono, ui-monospace, monospace); color: #8A7B75; }
.gx-near { list-style: none; margin: 0 0 10px; padding: 0; }
.gx-near button { width: 100%; text-align: left; padding: 6px 0; border: 0; border-bottom: 1px solid #1A1A1A; background: none; color: #CFC6BD; font: 14px/1.35 var(--serif); cursor: pointer; }
.gx-near button:hover { color: #FFFFFF; }
.gx-near b { font: 11px var(--mono, ui-monospace, monospace); font-weight: 400; margin-right: 4px; }
#gx-side h2 { margin: 2px 0 4px; font-family: var(--head); font-weight: 400; font-size: 22px; line-height: 1.15; color: #FFFFFF; }
#gx-side h3 { margin: 14px 0 4px; font: 11px var(--mono, ui-monospace, monospace); letter-spacing: 0.08em; text-transform: uppercase; color: #A89C95; }
.gx-k { margin: 0; font: 12px var(--mono, ui-monospace, monospace); letter-spacing: 0.06em; text-transform: uppercase; }
.gx-topic { margin: 0 0 8px; font: 11px var(--mono, ui-monospace, monospace); color: #8A7B75; }
#gx-side blockquote { margin: 0 0 12px; padding: 0 0 0 12px; border-left: 2px solid #FF2A2A; font: 16px/1.55 var(--serif); color: #EDE6DC; max-height: 340px; overflow-y: auto; }
#gx-legend { display: flex; flex-wrap: wrap; gap: 6px 16px; margin-top: 14px; font: 12px/1.4 var(--mono, ui-monospace, monospace); color: #A89C95; }
#gx-legend i { display: inline-block; width: 9px; height: 9px; margin-right: 6px; background: var(--c); }
"""


def build_galaxy_page():
    try:
        _gm = json.loads((ROOT / 'assets' / 'galaxy' / 'meta.json').read_text(encoding='utf-8'))
        gn, gt = _gm['n'], len(_gm['texts'])
    except Exception:
        gn, gt = 30000, 231
    gwords = {30000: 'Thirty thousand', 18000: 'Eighteen thousand'}.get(gn, f'{gn:,}')
    tries = ['the working day and overtime', 'the soul and the body', 'what money is', 'war and the nation', 'the state withering away', 'women and the family']
    body = f"""<div class="dk-main">
  <section class="dk-hero ab-wrap">
    <p class="dk-kick">{dm()}Every idea in the archive, as a star{dm()}</p>
    <h1 class="dk-h1">The galaxy</h1>
    <p class="dk-lede">{gwords} paragraphs from {gt} texts, placed in space by what they are about. Passages on the same subject cluster together, whoever wrote them and whenever. Drag to turn it, scroll or pinch to zoom, click a star to read it.</p>
  </section>
  <section class="dk-sec ab-wrap">
    <div class="gx">
      <div class="gx-stage"><canvas id="gx-cv" aria-label="A 3D map of paragraphs from the archive, grouped by subject"></canvas><div id="gx-load">Charting the galaxy…</div><div id="gx-tip" hidden></div><span id="gx-count"></span></div>
      <div class="gx-side-wrap">
        <form id="gx-f" role="search"><input id="gx-q" type="search" aria-label="Search by meaning" placeholder="Search by meaning" autocomplete="off"><button type="submit">Find</button></form>
        <div class="gx-try">{''.join(f'<button type="button" data-q="{attr(t)}">{esc(t)}</button>' for t in tries)}</div>
        <div id="gx-res"></div>
        <div class="gx-modes" role="group" aria-label="Colour the stars by"><button type="button" data-mode="author" aria-pressed="true">Colour by writer</button><button type="button" data-mode="topic" aria-pressed="false">Colour by subject</button></div>
        <div id="gx-side"><p class="gx-n">Click any star.</p></div>
      </div>
    </div>
    <div id="gx-legend"></div>
  </section>
  <section class="dk-sec ab-wrap"><div class="ab-prose">
    <h2>How the map was made</h2>
    <p>Each paragraph is turned into a list of how strongly it uses each of 16,000 words, weighted so that rare, telling words count for more than common ones. A method called latent semantic analysis then squeezes those lists down to 64 underlying themes: words that tend to turn up together, like <i>wages</i>, <i>labour</i> and <i>hours</i>, end up pulling in the same direction. Paragraphs with similar mixtures of themes sit close together. A second method, t-SNE, lays the result out in three dimensions so that neighbours stay neighbours. The subjects labelled in the map are groups found by the computer, named by their most typical words; nobody sorted them by hand.</p>
    <p>Search works the same way. Your words go through the same steps, and the paragraphs whose themes are closest light up, even when they don't use your exact words. It all runs on your device. The method only knows which words appear together, not grammar or argument, so it is a guide to where to look, not a judgement about what a passage says.</p>
    <p>The archive takes in Aristotle and Kant as well as Marx and Lenin, so the map shows how far Marxism's subjects reach back into older philosophy, and where they are new.</p>
  </div></section>
</div>"""
    out = page('The galaxy · TIA', gwords + ' paragraphs from the archive laid out in 3D by subject. Fly through it, or search it by meaning.',
               '/archive/galaxy/', body, css=ABOUT_CSS + GALAXY_CSS, script=False, active='Archive', scripts='<script src="/assets/galaxy.js?v=' + _v('assets/galaxy.js') + '" defer></script>\n')
    p = ROOT / 'archive' / 'galaxy'
    p.mkdir(parents=True, exist_ok=True)
    (p / 'index.html').write_text(out, encoding='utf-8')


# ---------------------------------------------------------------- German originals (Marx-Engels-Werke)

WERKE = CONTENT / 'werke'
WK_URL = '/archive/werke/'
WK_TAGS = {'i', 'b', 'sup', 'sub', 'br', 'span', 'a', 'img'}
# two images the mirror lacks, set as text: a formula in Anti-Dühring, Nero Caesar in Hebrew letters
WK_IMG_TEXT = {'term_1.gif': 'A<sup>½</sup> = √A', 'me22_468.gif': '<span lang="he" dir="rtl">נרון קסר</span>'}
WK_JUNK = re.compile(r'^\s*(Pfad:|Zurück zum Gesamtverzeichnis)')
WK_CSS = """
.rd-h1 { hyphens: auto; overflow-wrap: break-word; }
.text > p { overflow-wrap: break-word; }
.text .pg::before { content: attr(data-p); display: inline-block; margin: 0 4px; padding: 0 4px; border: 1px solid #3A2326; font-family: 'JetBrains Mono', ui-monospace, monospace; font-style: normal; font-weight: 400; font-size: 11px; line-height: 1.5; letter-spacing: 0.04em; color: #8A7B75; vertical-align: 2px; }
.text .wk-src { font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 13px; line-height: 1.5; letter-spacing: 0.04em; color: #A89C95; }
.text .wk-tab { overflow-x: auto; }
.text .wk-tab table { border-collapse: collapse; font-size: 16px; line-height: 1.45; }
.text .wk-tab td { padding: 4px 12px 4px 0; vertical-align: top; border-bottom: 1px solid #2B1B1D; }
.text img { max-width: 100%; height: auto; vertical-align: middle; background: #F2ECE4; }
.text sup { font-size: 0.7em; line-height: 0; }
.text a[href^="#t"], .text a[href^="#Anm"], .text a[href^="#Z"] { border-bottom: 0; }
html.paper .rd-body .text .pg::before { color: #8A6A64; border-color: #D8C3BB; }
html.paper .rd-body .text .wk-src { color: #7A4A47; }
html.paper .rd-body .text .wk-tab td { border-bottom-color: #E2D2CB; }
"""
WK_INTRO = ('What Marx and Engels wrote in German, from the Marx-Engels-Werke (MEW, Dietz Verlag, Berlin). '
            'Writings they composed in English, French or another language appear in the MEW only in its editors\' '
            'translation, so they are left out here, and so are the editors\' introductions and notes. '
            'The page numbers of the MEW are kept in the text so that passages can be cited.')


def wk_text(h):
    return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', ' ', h))).strip()


def wk_plain(h):
    h = re.sub(r'<span class="pg" data-p="([^"]+)"></span>', r'|\1|', h)
    h = re.sub(r'<[^>]*>', '', re.sub(r'<br\s*/?>', '\n', h))
    return '\n'.join(re.sub(r'\s+', ' ', x).strip() for x in html.unescape(h).split('\n')).strip()


def wk_clean(h, pre):
    """Keep the markup a reader needs; drop what the mirror's broken angle brackets left behind."""
    def tag(m):
        close, name, rest = m.group(1), m.group(2).lower(), m.group(3)
        if name not in WK_TAGS:
            return ''
        if close:
            return '' if name in ('br', 'img') else f'</{name}>'
        if name == 'span':
            pg = re.search(r'data-p="([^"]+)"', rest)
            if pg:
                return f'<span class="pg" data-p="{attr(pg.group(1))}">'
            i = re.search(r'id="([^"]+)"', rest)
            return f'<span id="{pre}{attr(i.group(1))}">' if i else '<span>'
        if name == 'a':
            href = re.search(r'href="#([^"]+)"', rest)
            return f'<a href="#{pre}{attr(href.group(1))}">' if href else '<a>'
        if name == 'img':
            src = re.search(r'src="([^"]+)"', rest)
            f = src.group(1).split('/')[-1] if src else ''
            if f in WK_IMG_TEXT:
                return WK_IMG_TEXT[f]
            return f'<img src="{WK_URL}img/{attr(f)}" alt="">' if f and (WERKE / 'img' / f).exists() else ''
        return f'<{name}>'
    h = re.sub(r'<(/?)([^\s<>/]+)([^<>]*)>', tag, h)
    # a bare < in the text (a table's "<=", a quotation mark the mirror mangled)
    return re.sub(r'<(?!/?(?:i|b|sup|sub|br|span|a|img)[\s>])', '&lt;', h)


def wk_load():
    if not (WERKE / 'index.json').exists():
        return []
    ws = json.loads((WERKE / 'index.json').read_text(encoding='utf-8'))['works']
    for w in ws:
        w['path'] = f'{WK_URL}{w["id"]}/'
    return ws


def wk_body(w):
    out, toc, plain_parts, index = [], [], [], []
    n = 0
    multi = len(w['parts']) > 1
    for pi, pt in enumerate(w['parts']):
        body = json.loads((WERKE / f'{w["band"]:02d}' / f'{pt["id"]}.json').read_text(encoding='utf-8'))['body']
        # a contents page of links in front of a book's chapters
        if multi and pi == 0 and pt['words'] <= 60 and 'class="pg"' not in json.dumps(body):
            continue
        pre = f't{pi}-' if multi else 't-'
        if multi and pi == 0:
            # the MEW's own contents tables in front of the first page of a book
            first = next((i for i, (k, h) in enumerate(body) if k != 'table' and 'class="pg"' in h), len(body))
            body = [x for i, x in enumerate(body) if not (x[0] == 'table' and i < first)]
        for k, h in body:
            if k in ('hr', 'fnh'):
                if out and out[-1] != '<hr>':
                    out.append('<hr>')
                continue
            if k == 'table':
                n += 1
                rows = ''.join('<tr>' + ''.join(f'<td>{wk_clean(c, pre)}</td>' for c in r) + '</tr>' for r in h)
                out.append(f'<div id="p{n}" class="wk-tab"><table>{rows}</table></div>')
                plain_parts.append('\n'.join('\t'.join(wk_text(c) for c in r) for r in h))
                index.append([n, ' '.join(' '.join(wk_text(c) for c in r) for r in h)])
                continue
            t = wk_text(h)
            if WK_JUNK.match(t) or (not t and '<img' not in h):
                continue
            n += 1
            x = wk_clean(h, pre).strip()
            index.append([n, t])
            if k == 'h':
                out.append(f'<h2 id="p{n}">{x}</h2>')
                toc.append((f'p{n}', t))
                plain_parts.append(t.upper())
                continue
            cls = {'q': 'q', 'fn': 'fn', 'src': 'wk-src', 'ctr': 'ctr', 'lt': 'ctr'}.get(k, '')
            c = f' class="{cls}"' if cls else ''
            out.append(f'<p id="p{n}"{c}>{x}</p>')
            plain_parts.append(wk_plain(h))
    while out and out[-1] == '<hr>':
        out.pop()
    plain_txt = '\n\n'.join(plain_parts)
    return wk_links('\n'.join(out)), toc, plain_txt, index


def wk_links(h):
    """Page markers become targets; links to the editors' notes, which are left out, become plain text."""
    seen = set()

    def pg(m):
        if m.group(1) in seen:      # the mirror repeats some markers
            return '<span>'
        seen.add(m.group(1))
        return f'<span class="pg" data-p="{m.group(1)}" id="s{m.group(1)}">'
    h = re.sub(r'<span class="pg" data-p="(\d+)">', pg, h)
    ids = set(re.findall(r' id="([^"]+)"', h))

    def link(m):
        t = m.group(1)
        if t in ids:
            return m.group(0)
        page = re.match(r't\d*-S(\d+)$', t)
        if page and f's{page.group(1)}' in ids:
            return f'<a href="#s{page.group(1)}">'
        return '<a data-x>'
    h = re.sub(r'<a href="#([^"]+)">', link, h)
    return re.sub(r'<a data-x>(.*?)</a>', r'\1', h, flags=re.S)


def wk_by(w, byslug):
    return ' and '.join(byslug[s]['display'] for s in w['authors'])


def build_werk(w, prv, nxt, byslug, english):
    body_html, toc, plain_txt, index = wk_body(w)
    nwords = w['words']
    a = byslug[w['authors'][0]]
    by = wk_by(w, byslug)
    pages = f', S. {w["pages"][0]}–{w["pages"][1]}' if w.get('pages') else ''
    ed_bits = list(w.get('facts', []))
    if w.get('note'):
        ed_bits.append(w['note'])
    if w.get('brackets'):
        ed_bits.append(w['brackets'])
    ed_bits.append(f'Text: Marx-Engels-Werke, Band {w["band"]}{pages}. Page numbers of the MEW are shown in the text.')
    edition = ' '.join(ed_bits)
    folder = ROOT / 'archive' / 'werke' / w['id']
    folder.mkdir(parents=True, exist_ok=True)
    txt_name = f'mew-{w["id"]}.txt'
    head = '\n'.join([w['title'].upper(), '', by, str(w['year']), '', edition,
                      'Public domain. Prepared for the TIA archive: ' + SITE + w['path'], '-' * 60])
    (folder / txt_name).write_text(head + '\n\n' + plain_txt.strip() + '\n', encoding='utf-8')
    pn = '<div class="pn">'
    pn += f'<a href="{prv["path"]}" lang="de">← {esc(prv["title"])}</a>' if prv else f'<a href="{WK_URL}">← All German texts</a>'
    pn += f'<a href="{nxt["path"]}" lang="de">{esc(nxt["title"])} →</a>' if nxt else f'<a href="{WK_URL}">All German texts →</a>'
    pn += '</div>'
    en = english.get(w['id'])
    if en and en['kind'] == 'hosted':
        en_btn = f'<a class="dk-btn alt" href="{en["path"]}">English translation</a>'
    elif en:
        en_btn = f'<a class="dk-btn alt" href="{byslug[en["author"]]["url"]}">English here {soon_label(en["soon"], short=True)}</a>'
    else:
        en_btn = ''
    c = colour_of(a['slug'], byslug)
    toc = toc if len(toc) >= 2 else []
    facts = [f'{nwords:,} Wörter', f'MEW {w["band"]}', f'{rd_minutes(round(nwords / 230))} reading', f'{rd_minutes(round(nwords / 160))} listening', 'Deutsch']
    actions = (f'<a class="dk-btn" href="#p1" data-rd-start>Start reading</a><button type="button" class="dk-btn alt" data-rd-listen>▶ Listen</button>'
               f'{en_btn}<button type="button" class="dk-btn alt" data-rd-print>PDF</button><a class="dk-btn alt" href="{txt_name}" download>Text file</a>')
    bust = f'<a class="rd-bust" href="{a["url"]}" aria-label="{attr(a["display"])}">{bust_img(a)}<span class="dk-plinth"></span></a>' if a.get('img') else ''
    body = reader_page(
        crumbs_html=crumbs(('Archive', '/archive/'), ('In German', WK_URL), (w['title'], None)),
        colour=c, kick=f'Original · MEW {w["band"]} · {w["year"]}', title=w['title'], sub='',
        by_line=f'{esc(by)} · {w["year"]}', ed_html=f'<span lang="de">{esc(edition)}</span> Public domain.', facts=facts, actions=actions,
        toc=toc, body_html=body_html, lang='de', tid=f'mew-{w["id"]}',
        meta={'id': f'mew-{w["id"]}', 'title': w['title'], 'by': by, 'url': w['path'], 'c': c, 'year': str(w['year']), 'passages': []},
        pn=pn, end=f'Ende · {esc(w["title"])} · {esc(by)}', bust=bust)
    title = f'{w["title"]} · {by} · TIA Archive'
    desc = f'{w["title"]} ({w["year"]}) by {by}, the German original from the Marx-Engels-Werke, Band {w["band"]}. Free to read and download.'
    out = page(title, desc, w['path'], body, css=WK_CSS, reader=True, head=READ_PREFS,
               scripts=f'<script src="/assets/tia-reader.js?v={READER_JS_V}" defer></script>\n')
    (folder / 'index.html').write_text(out, encoding='utf-8')
    return index


def build_werke_search(ws, indexes):
    """Titles for the archive search, and the full text split by MEW volume so a search loads it piece by piece."""
    d = ROOT / 'archive' / 'werke' / 'text'
    d.mkdir(parents=True, exist_ok=True)
    bands = sorted({w['band'] for w in ws})
    for b in bands:
        mine = [w for w in ws if w['band'] == b]
        rows = [[i, n, t] for i, w in enumerate(mine) for n, t in indexes[w['id']]]
        (d / f'{b:02d}.json').write_text(json.dumps({'w': [w['id'] for w in mine], 'p': rows}, ensure_ascii=False,
                                                    separators=(',', ':')), encoding='utf-8')
    titles = {'bands': bands, 'w': [[w['id'], w['year'], w['band'], w['title'], w['authors']] for w in ws]}
    (ROOT / 'archive' / 'werke' / 'titles.json').write_text(json.dumps(titles, ensure_ascii=False, separators=(',', ':')),
                                                            encoding='utf-8')


def build_werke_index(ws, byslug):
    years = sorted({w['year'] for w in ws})
    groups = {}
    for w in ws:
        groups.setdefault(w['year'], []).append(w)
    secs = []
    for y in years:
        rows = []
        for w in groups[y]:
            who = ' & '.join(byslug[s]['short'] for s in w['authors'])
            rows.append(f'<li><span class="d">MEW {w["band"]}</span><a href="{w["path"]}" lang="de">{esc(w["title"])}</a>'
                        f'<b class="wk-who">{esc(who)}</b></li>')
        secs.append(f'<section class="cw-y" id="y{y}"><h2>{y}<span>{len(groups[y])} TEXT{"S" if len(groups[y]) != 1 else ""}</span></h2><ul class="cw">{"".join(rows)}</ul></section>')
    decades = sorted({y // 10 * 10 for y in years})
    jump = ''.join(f'<a href="#y{next(y for y in years if y // 10 * 10 == d)}">{d}s</a>' for d in decades)
    total = sum(w['words'] for w in ws)
    nm = sum(1 for w in ws if 'marx' in w['authors'])
    ne = sum(1 for w in ws if 'engels' in w['authors'])
    css = ('.wk-ft { margin-top: 22px; max-width: 760px; padding: 16px; background: rgba(9, 5, 6, 0.82); border: 1px solid #3A2326; }\n'
                    '.wk-ft label { display: block; font-size: 13px; letter-spacing: 0.14em; color: #A89C95; }\n'
                    '.wk-ft div { display: flex; gap: 10px; margin-top: 10px; }\n'
                    '.wk-ft input { flex: 1; min-width: 0; min-height: 50px; box-sizing: border-box; padding: 0 14px; background: #090506; border: 2px solid #3A2326; color: #F2ECE4; font-family: Inter, sans-serif; font-size: 17px; }\n'
                    '.wk-ft button { min-height: 50px; padding: 0 18px; border: 0; background: #C81D25; color: #FFFFFF; font-family: Inter, sans-serif; font-weight: 800; font-size: 16px; cursor: pointer; }\n'
                    '.cw li a { min-width: 0; overflow-wrap: break-word; hyphens: auto; }\n'
                    '.cw li b.wk-who { flex: 0 0 auto; margin-left: auto; padding-left: 8px; color: #A89C95; white-space: nowrap; }\n')
    body = f"""<section style="position: relative; border-bottom: 1px solid #2B1B1D">
  <div class="wrap" style="position: relative; z-index: 1; padding-top: 26px; padding-bottom: clamp(36px, 4vw, 56px)">
    {crumbs(('ARCHIVE', '/archive/'), ('IN GERMAN', None))}
    <span class="tag" style="margin-top: 22px">MARX · ENGELS · DEUTSCH</span>
    <h1 class="dh it-glitch shade" style="margin: 18px 0 0; font-size: clamp(34px, 4.6vw, 72px); line-height: 0.98; color: #F2ECE4">Marx and Engels in German</h1>
    <p class="src shade">{len(ws):,} TEXTS · {total:,} WORDS · MARX {nm} · ENGELS {ne} · {years[0]} — {years[-1]}</p>
    <p class="shade" style="margin: 20px 0 0; max-width: 760px; padding: 14px 16px; background: rgba(9, 5, 6, 0.72); border-left: 2px solid #E8222A; font-size: 17px; color: #ECE4DC">{esc(WK_INTRO)}</p>
    <form action="/archive/" method="get" role="search" class="wk-ft">
      <input type="hidden" name="de" value="1">
      <label for="wk-ft" class="mn">SEARCH INSIDE THE TEXTS</label>
      <div><input id="wk-ft" name="q" type="search" lang="de" autocomplete="off" placeholder="e.g. Mehrwert"><button type="submit">Search</button></div>
    </form>
    <nav class="cw-jump mn" aria-label="Jump to decade">{jump}</nav>
  </div>
</section>

<section class="grid-bg" style="position: relative; background-color: rgba(12, 7, 8, 0.9)">
  <div class="wrap" style="padding-bottom: clamp(56px, 7vw, 96px)">
    <div class="cw-bar mn" role="search">
      <label for="cw-q" class="sr" style="position: absolute; left: -9999px">Filter titles</label>
      <input id="cw-q" type="search" placeholder="Filter {len(ws):,} titles, or type Marx or Engels" autocomplete="off">
      <span class="cnt" id="cw-count" aria-live="polite">{len(ws):,} SHOWN</span>
    </div>
    {''.join(secs)}
    <div class="pn mn"><a href="{byslug['marx']['url']}">← MARX DOSSIER</a><a href="{byslug['engels']['url']}">ENGELS DOSSIER →</a></div>
  </div>
</section>"""
    title = 'Marx and Engels in German · TIA Archive'
    desc = f'{len(ws):,} texts that Marx and Engels wrote in German, {years[0]}–{years[-1]}, from the Marx-Engels-Werke, free to read.'
    out = page(title, desc, WK_URL, body, css=css, current_label='/ARCHIVE/WERKE', bg=POSTER['marx'])
    d = ROOT / 'archive' / 'werke'
    d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(out, encoding='utf-8')


def build_werke(ws, byslug, works):
    shutil.rmtree(ROOT / 'archive' / 'werke', ignore_errors=True)
    if not ws:
        return 0
    english = {w['de']: w for w in works.values() if w.get('de') and w['kind'] == 'hosted'}
    english.update({w['de']: w for w in works.values() if w.get('de') and w.get('soon') and w['kind'] != 'hosted'})
    indexes = {}
    for i, w in enumerate(ws):
        indexes[w['id']] = build_werk(w, ws[i - 1] if i else None, ws[i + 1] if i + 1 < len(ws) else None, byslug, english)
    build_werke_index(ws, byslug)
    build_werke_search(ws, indexes)
    img = ROOT / 'archive' / 'werke' / 'img'
    img.mkdir(parents=True, exist_ok=True)
    for f in (WERKE / 'img').glob('*'):
        shutil.copy(f, img / f.name)
    return len(ws)


# ---------------------------------------------------------------- the timeline of everyone in the archive

TL_EVENTS = [(1789, 'FRENCH REVOLUTION'), (1848, 'MANIFESTO'), (1871, 'PARIS COMMUNE'), (1917, 'OCTOBER REVOLUTION'),
             (1991, 'USSR DISSOLVED')]
TL_MAJOR = {y for y, _ in TL_EVENTS}
TL_RED, TL_WHITE = '#FF2A2A', '#F3EDE5'
# one colour per band of the timeline; black lines get a grey edge so they show on the dark ground
TL_COLOUR = {'marxists': TL_RED, 'philosophers': '#B48CFF', 'economists': '#4DA3FF', 'utopians': '#34CFB0',
             'anarchists': '#000000', 'revisionists': '#F2C14E', 'stalinist-line': '#C9824A', 'chinese-line': '#FF6FB5',
             'national-liberation': '#4CC96B', 'orthodox-centre': TL_WHITE, 'bourgeois-revolutions': '#FF8C42'}
TL_EDGE = '#B5ADA8'


def life(s):
    if re.search(r'\bBC\b', s):
        ys = [-int(y) for y in re.findall(r'\b(\d{1,4})\b', s)]
    else:
        ys = [int(y) for y in re.findall(r'\b(1[6-9]\d\d|20\d\d)\b', s)]
    return ys[0], (ys[1] if len(ys) > 1 else None)


def build_timeline(authors, nm):
    """Everyone in the archive on one time axis, in bands of people who stood close to each other."""
    def person(name, yrs, red, url, c=None):
        b, d = life(yrs)
        return {'n': name, 'b': b, 'd': d, 'm': red, 'url': url, 'c': c}
    marxists = {'title': 'THE MARXISTS', 'm': True, 'slug': 'marxists',
                'people': [person(a['short'], a['yr'], True, a['url'], TEND_C.get(a['tendency'])) for a in authors]}
    bands = []
    for g in (nm['groups'] if nm else []):
        ps = [person(p['short'], p['years'], False, p['url']) for p in nm['people'] if p['group'] == g['code']]
        if ps:
            bands.append({'title': g['title'].upper(), 'm': False, 'people': ps, 'slug': g['slug']})
    # the Marxists sit between what Marxism came out of and what came after or against it
    at = next((k + 1 for k, b in enumerate(bands) if b['slug'] == 'utopians'), 0)
    bands.insert(at, marxists)
    people = sorted((pp for b in bands for pp in b['people']), key=lambda x: (x['b'], x['n']))
    now = 2026
    y0, y1 = min(x['b'] for x in people) // 20 * 20, 2030
    X0, X1 = 60, 1165
    # a stretch of decades in which nobody in the archive was alive is cut short and marked as a break in the axis
    ga = gb = None
    reach = None
    for pp in people:
        if reach is not None and pp['b'] - reach >= 40:
            a, b = -(-(reach + 1) // 20) * 20, (pp['b'] - 1) // 20 * 20
            if b - a >= 20:
                ga, gb = a, b
                break
        reach = max(reach or 0, pp['d'] or now)
    BRK = 28 if ga else 0
    k = (X1 - X0 - BRK) / ((y1 - y0) - ((gb - ga) if ga else 0))
    kA = k
    if ga is not None and ga - y0 > 200:
        # the ancient world before the break gets a narrow strip of its own scale, so the centuries
        # of the Greeks do not squeeze the modern half of the chart
        kA = 200 / (ga - y0)
        k = (X1 - X0 - BRK - 200) / (y1 - gb)
    def X(y):
        if not ga or y <= ga:
            return X0 + (y - y0) * kA
        if y < gb:
            return X0 + (ga - y0) * kA + BRK * (y - ga) / (gb - ga)
        return X0 + (ga - y0) * kA + BRK + (y - gb) * k
    CH = 7.0                     # width of one character of the 10px label, with its letter-spacing
    for band in bands:
        rows = [X0 + len(band['title']) * CH + 22]     # the band's name takes the left of its first row
        for pp in sorted(band['people'], key=lambda x: (x['b'], x['n'])):
            d = pp['d'] or now
            pp['label'] = (f"{pp['n']} {-pp['b']}–{-pp['d']} BC" if pp['b'] < 0 else f"{pp['n']} {pp['b']}–{pp['d'] or ''}")
            x0, x1 = X(pp['b']), X(d)
            w = len(pp['label']) * CH
            pp['lx'] = x0 if x0 + w <= 1192 else 1192 - w      # a label that would run off the right edge ends there
            right = max(x1, pp['lx'] + w) + 14
            for r, free in enumerate(rows):
                if min(x0, pp['lx']) >= free:
                    rows[r] = right; pp['row'] = r; break
            else:
                rows.append(right); pp['row'] = len(rows) - 1
        band['rows'] = len(rows)
    # event labels sit in as many staggered rows as they need not to overlap
    erows, eplace = [], []
    for y, t in TL_EVENTS:
        w = len(f'{y} {t}') * CH
        a, b = X(y) - w / 2, X(y) + w / 2
        for r, free in enumerate(erows):
            if a >= free:
                erows[r] = b + 8; eplace.append(r); break
        else:
            erows.append(b + 8); eplace.append(len(erows) - 1)
    top, step, pad = 14 + 12 * len(erows) + 14, 22, 14
    y = top
    for band in bands:
        band['top'] = y
        y += 16 + step * (band['rows'] - 1) + pad
    bottom = y + 4
    H = bottom + 40
    ev = ''.join(f'<path d="M{X(y):.1f} {14 + 12 * r + 4}V{bottom - 6}"{" stroke-dasharray=\"2 5\" opacity=\"0.55\"" if y not in TL_MAJOR else ""}></path>'
                 for (y, _), r in zip(TL_EVENTS, eplace))
    evt = ''.join(f'<text x="{X(y):.1f}" y="{14 + 12 * r}"{" fill=\"#C98A87\"" if y not in TL_MAJOR else ""}>{y} {t}</text>'
                  for (y, t), r in zip(TL_EVENTS, eplace))
    seps, names, lines, dots = [], [], [], []
    for n, band in enumerate(bands):
        c = TL_COLOUR.get(band['slug'], TL_WHITE)
        dark = c == '#000000'
        edge = f' stroke="{TL_EDGE}" stroke-width="1.2"' if dark else ''
        tc = '#BDB4AE' if dark else c       # black type would vanish: the anarchists' names are grey, their lines black
        if n:
            seps.append(f'M{X0} {band["top"] - pad / 2:.0f}H{X1}')
        names.append(f'<text x="{X0}" y="{band["top"] + 10}" fill="{tc}">{esc(band["title"])}</text>')
        band_c, band_tc = c, tc
        for pp in band['people']:
            c = pp.get('c') or band_c
            tc = c if pp.get('c') else band_tc
            yy = band['top'] + 16 + step * pp['row']
            x0, x1 = X(pp['b']), X(pp['d'] or now)
            under = f'<path d="M{x0:.1f} {yy}H{x1:.1f}" stroke="{TL_EDGE}" stroke-width="4.4"></path>' if dark else ''
            lines.append(f'<a href="{pp["url"]}"><title>{esc(pp["label"])}</title>{under}<path d="M{x0:.1f} {yy}H{x1:.1f}" stroke="{c}" stroke-width="2"></path>'
                         f'<text x="{pp["lx"]:.1f}" y="{yy - 6}" fill="{tc}">{esc(pp["label"])}</text></a>')
            dots.append(f'<circle cx="{x0:.1f}" cy="{yy}" r="3" fill="{c}"{edge}></circle>')
            dots.append(f'<circle cx="{x1:.1f}" cy="{yy}" r="3" fill="{c}"{edge}></circle>' if pp['d'] else
                        f'<path d="M{x1:.1f} {yy - 4}L{x1 + 7:.1f} {yy}L{x1:.1f} {yy + 4}Z" fill="{c}"{edge}></path>')
    ticks = [t for t in range(y0, 2031, 20) if not ga or not ga < t < gb]
    if kA != k:
        ticks = [t for t in range(-(-y0 // 100) * 100, ga, 200)] + [t for t in ticks if t >= gb]
    tk = ''.join(f'M{X(t):.1f} {bottom}V{bottom + 6}' for t in ticks)
    if ga:
        bx = X(ga) + BRK / 2
        axis = (f'<path d="M{X0} {bottom}H{bx - 7:.1f}M{bx + 7:.1f} {bottom}H{X1}" stroke="#A89C95" stroke-width="1"></path>'
                f'<path d="M{bx - 11:.1f} {bottom + 6}L{bx - 3:.1f} {bottom - 6}M{bx + 3:.1f} {bottom + 6}L{bx + 11:.1f} {bottom - 6}" stroke="#A89C95" stroke-width="1.5"></path>')
    else:
        axis = f'<path d="M{X0} {bottom}H{X1}" stroke="#A89C95" stroke-width="1"></path>'
    tkt = ''.join(f'<text x="{X(t):.1f}" y="{bottom + 22}">{yfmt(t)}</text>' for t in ticks if t != ga)
    aria = (f'Timeline of lifespans from {yfmt(people[0]["b"])} to today, in groups. ' +
            ' '.join(f"{b['title'].title()}{' (Marxists, in red)' if b['m'] else ''}: " +
                     ', '.join(f"{x['n'].title()} {yfmt(x['b'])} to {yfmt(x['d']) if x['d'] else 'now'}" for x in sorted(b['people'], key=lambda x: x['b'])) + '.'
                     for b in bands) +
            ' Markers at ' + ', '.join(f'{y} ({t.lower()})' for y, t in TL_EVENTS) + '.')
    nn = sum(1 for x in people if not x['m'])
    return f"""<figure class="tl-fig">
      <svg viewBox="0 0 1200 {H}" width="100%" role="img" aria-label="{attr(aria)}" style="display: block; min-width: 980px">
        <g stroke="#E8222A" stroke-width="1" stroke-dasharray="4 4" opacity="0.8">{ev}</g>
        <g font-family="'JetBrains Mono', ui-monospace, monospace" font-size="11.5" font-weight="600" letter-spacing="0.6" fill="#FF5A60" text-anchor="middle">{evt}</g>
        <path d="{''.join(seps)}" stroke="#3A2326" stroke-width="1"></path>
        <g font-family="'JetBrains Mono', ui-monospace, monospace" font-size="11.5" font-weight="700" letter-spacing="1.4">{''.join(names)}</g>
        <g class="tl-p" font-family="'JetBrains Mono', ui-monospace, monospace" font-size="11.5" font-weight="600" letter-spacing="0.6">{''.join(lines)}</g>
        <g>{''.join(dots)}</g>
        {axis}
        <g stroke="#A89C95" stroke-width="1"><path d="{tk}"></path></g>
        <g font-family="'JetBrains Mono', ui-monospace, monospace" font-size="11.5" font-weight="600" fill="#A89C95" text-anchor="middle">{tkt}</g>
      </svg>
      <figcaption class="lb" style="display: flex; flex-wrap: wrap; gap: 6px 22px; margin-top: 10px; font-size: 12px; color: #D9605A"><span>{yfmt(people[0]['b'])} — today</span><span>{len(authors)} Marxists in their tendency colours</span><span>{nn} others, one colour per group</span></figcaption>
    </figure>"""



# ---------------------------------------------------------------- the Non-Marxists section

NM_URL = '/archive/non-marxists/'          # the old address of the section, now a pointer
NM_HOME = '/archive/#non-marxists'
# names that are not "first name, surname"
NM_SHORT = {'xi': 'XI', 'mao': 'MAO', 'deng': 'DENG', 'ho-chi-minh': 'HO CHI MINH', 'kim-il-sung': 'KIM IL-SUNG'}
AR_CSS = """
.chip-br { flex-basis: 100%; height: 0; }
.chip.nmc { border-color: #4A4442; }
.chip.nmc.on { background: #F2ECE4; border-color: #F2ECE4; color: #120B0C; }
.chip.nmc.on span { color: #5A4F4C; }
.ar-block { margin-top: 44px; scroll-margin-top: 90px; }
.ar-bh { display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 6px 20px; border-bottom: 1px solid #3A2326; padding-bottom: 10px; }
.ar-bh h2 { margin: 0; font-weight: 400; font-size: 18px; letter-spacing: 0.1em; color: #FF5A60; }
.nm-hero { padding-top: 40px; border-top: 1px solid #3A2326; }
.nm-hero .nm-tag { border-color: #6E6461; color: #F2ECE4; }
.nm-hero h2 { margin: 18px 0 0; font-size: clamp(34px, 5vw, 80px); line-height: 1; color: #F2ECE4; }
.nm-hero .nm-lede { margin: 22px 0 26px; max-width: 760px; padding: 14px 16px; background: rgba(9, 5, 6, 0.72); border-left: 2px solid #F2ECE4; font-size: 19px; color: #ECE4DC; }
.ar-bh p { margin: 0; max-width: 680px; font-size: 15px; color: #B3A79F; }
.ar-block[hidden] { display: none; }
.nm-dos { border-color: #3A3533; }
.nm-dos .dos-top .tg { color: #F2ECE4; }
.nm-dos .dos-body .yr { color: #CFC4BC; }
.tl-p a:hover text, .tl-p a:focus text { fill: #FF5A60; }
"""
NM_POSTER = {'NM-01': 'p_mon_moon', 'NM-02': 'p_hp_napoleon', 'NM-03': 'p_mon_towers', 'NM-04': 'p_rom_five_year',
             'NM-05': 'p_hp_marianne', 'NM-06': 'p_share_the_land', 'NM-07': 'p_mon_motherland_bw',
             'NM-08': 'p_mon_worker_kolkhoz', 'NM-09': 'p_mon_tiananmen', 'NM-10': 'p_raise_it_higher'}
NM_INDEX_POSTER = 'p_mon_motherland_sunset'
NM_CSS = """
.nm-grp { margin-top: 52px; scroll-margin-top: 90px; }
.nm-grp > header { display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 6px 18px; border-bottom: 1px solid #3A2326; padding-bottom: 10px; }
.nm-grp > header h2 { margin: 0; font-family: 'JetBrains Mono', ui-monospace, monospace; font-weight: 400; font-size: 22px; letter-spacing: 0.08em; color: #F2ECE4; }
.nm-grp > header h2 span { color: #FF5A60; margin-right: 10px; }
.nm-grp > header p { margin: 0; max-width: 620px; font-size: 15px; color: #B3A79F; }
.nm-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 300px), 1fr)); gap: 20px; margin-top: 22px; }
.nm-jump { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 18px; }
.nm-jump a { padding: 5px 9px; border: 1px solid #3A2326; background: rgba(9, 5, 6, 0.7); font-size: 12px; letter-spacing: 0.1em; color: #CFC4BC; }
.nm-jump a:hover { border-color: #E8222A; color: #FF5A60; }
.nm-strip { display: flex; gap: 6px; overflow: hidden; margin-top: 18px; -webkit-mask-image: linear-gradient(to right, #000 80%, transparent); mask-image: linear-gradient(to right, #000 80%, transparent); }
.nm-strip img { flex: 0 0 auto; height: 92px; width: auto; }
.nm-panel { display: block; margin-top: 56px; padding: 20px; border: 1px solid #3A2326; background: rgba(9, 5, 6, 0.82); color: #F2ECE4; }
.nm-panel:hover { border-color: #E8222A; }
.nm-panel p { margin: 8px 0 0; max-width: 760px; color: #CFC4BC; }
.nm-panel .go { display: inline-block; margin-top: 14px; font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 14px; letter-spacing: 0.12em; color: #FF5A60; }
"""


def nm_load(byslug):
    f = CONTENT / 'others.json'
    if not f.exists():
        return None
    d = json.loads(f.read_text(encoding='utf-8'))
    groups = {g['code']: g for g in d['groups']}
    for g in d['groups']:
        g['people'] = []
    for i, p in enumerate(d['people']):
        p['n'] = i + 1
        g = groups[p['group']]
        g['people'].append(p)
        p['nm'] = True
        p['grp'] = g
        p['display'] = p['name']
        p['short'] = NM_SHORT.get(p['slug']) or p['name'].split()[-1].upper()
        p['url'] = f"/archive/{p['slug']}/"
        img = ROOT / 'assets' / f"hex_{p['slug']}.png"
        p['img'] = lossless(f"/assets/hex_{p['slug']}.png") if img.exists() else ''
        p['poster'] = NM_POSTER.get(p['group'], NM_INDEX_POSTER)
        p['works'].sort(key=lambda w: (year0(w['year']), w['title']))
        for w in p['works']:
            w['author'] = p['slug']
            w['authors'] = [p['slug']]
            w.setdefault('cols', [])
            if w['kind'] == 'hosted':
                w['path'] = f"{p['url']}{w['slug']}/"
        byslug[p['slug']] = p
    return d


def nm_card(p, i):
    hosted = [w for w in p['works'] if w['kind'] == 'hosted']
    txt = '<span class="h">TXT</span>'
    lis = ''.join(f'<li><a {work_link_attrs(w)}>{esc(w["title"])}</a> ({esc(w["year"])})'
                  f'{txt if w["kind"] == "hosted" else ""}</li>' for w in ([w for w in p['works'] if w.get('key')] or p['works'])[:3])
    c = GROUP_C.get(p['grp']['slug'], IVORY)
    count = (f'<a href="{p["url"]}works/" style="color: inherit">{len(p["author"]["bib"]):,} ITEMS FILED</a>' if p.get('author') and p['author'].get('bib')
             else f'{len(p["works"])} WORK{"S" if len(p["works"]) != 1 else ""}')
    return f"""        <article class="dos nm-dos" id="{p['slug']}" data-t="nm {p['grp']['slug']}" style="--c: {c}">
          <a href="{p['url']}" class="dos-img" tabindex="-1" aria-hidden="true">{bust_img(p)}<span class="dk-plinth"></span></a>
          <div class="dos-body">
            <h3><a href="{p['url']}">{esc(p['name'])}</a></h3>
            <p class="yr">{esc(p['years'])} · {esc(p['place'].upper())}</p>
            <p class="role">{esc(p['role'])}</p>
            <ul>{lis}</ul>
            <p class="cnt">{f'<b>{len(hosted)} FULL TEXT{"S" if len(hosted) != 1 else ""}</b>' if hosted else 'LINKED WORKS'} · {count}</p>
            <a href="{p['url']}" class="open">Open the file →</a>
          </div>
        </article>"""


def redirect_stub(old, new, title, keep_query=False):
    """A page left at an old address that sends readers to the new one."""
    d = ROOT / old.strip('/')
    d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · TIA Archive</title><link rel="canonical" href="{SITE}{new}"><meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={new}"><style>body {{ margin: 0; background: #000000; color: #FF2A2A; font: 500 19px/1.5 Rajdhani, 'Arial Narrow', sans-serif; }} a {{ color: #FF2A2A; }} p {{ margin: 40px 24px; }}</style></head>
<body><p>{esc(title)} has moved: <a href="{new}">{SITE}{new}</a></p><script>{(f"location.replace({json.dumps(new.split('#')[0])} + location.search + {json.dumps('#' + new.split('#')[1] if '#' in new else '')});") if keep_query else f"location.replace({json.dumps(new)} + location.hash.replace(/^#$/, ''));"}</script></body></html>
""", encoding='utf-8')


def build_nm_redirects(d):
    """The section first opened at /archive/non-marxists/; its pages now sit beside the Marxists."""
    redirect_stub(NM_URL, NM_HOME, 'Non-Marxists')
    for p in d['people']:
        if p.get('author'):
            continue
        redirect_stub(f"{NM_URL}{p['slug']}/", p['url'], p['name'])
        for w in p['works']:
            if w['kind'] == 'hosted':
                redirect_stub(f"{NM_URL}{p['slug']}/{w['slug']}/", w['path'], w['title'])


def build_nm_person(p, prev_p, next_p, byslug):
    hosted = [w for w in p['works'] if w['kind'] == 'hosted']
    rows = '\n      '.join(work_row(w, byslug, me=p['slug']) for w in p['works'])
    note = f'<p class="note"><b>COPYRIGHT</b>{esc(p["note"])}</p>' if p.get('note') else ''
    mia = (f'<p class="au-mia"><a href="{attr(p["mia"])}" target="_blank" rel="noopener">{esc(p["name"])} on marxists.org ↗</a></p>' if p.get('mia') else '')
    years = [year0(w['year']) for w in p['works']]
    links = [w for w in p['works'] if w['kind'] == 'link']
    legend = ' · '.join(x for x in [
        '<span style="color: #34CFB0">[READ →]</span> full text on this site' if hosted else '',
        '[MIA ↗] opens the Marxists Internet Archive' if any('marxists.org' in w['url'] for w in links) else '',
        '[LINK ↗] opens the published text on another site' if any('marxists.org' not in w['url'] for w in links) else ''] if x)
    c = GROUP_C.get(p['grp']['slug'], IVORY)
    img = bust_img(p, f'Statue portrait of {p["name"]} in red hexagons', big=True) if p['img'] else bust_img(p)
    body = f"""<div class="dk-main au" style="--c: {c}">
  <div class="au-hero" style="--bg: url('/assets/bgp/{p['poster']}.webp')">
  <div style="padding-top: 30px">{crumbs(('Archive', '/archive/'), ('Other thinkers', NM_HOME), (p['name'], None))}</div>
  <section class="au-grid">
    <div class="au-img">{img}<span class="dk-plinth"></span></div>
    <div style="min-width: 0">
      <span class="tag">{p['group']} · {esc(p['grp']['title'])}</span>
      <h1 class="dh au-h1">{esc(p['name'].upper())}</h1>
      <p class="src">{esc(p['years'])} · {esc(p['place'].upper())}</p>
      <p class="au-role">{esc(p['role'])}</p>
      <div class="stats"><div><b>{len(p['works'])}</b><span>Works filed</span></div><div><b>{len(hosted)}</b><span>Full texts here</span></div><div><b>{yfmt(min(years)) if years else '—'}</b><span>First work</span></div><div><b>{yfmt(max(years)) if years else '—'}</b><span>Last work</span></div></div>
      {mia}
    </div>
  </section>
  </div>
  <section class="dk-sec">
    {note}
    {sec_head('I', 'Works', 'In order of writing.', c)}
    <div>
      {rows}
      <p class="au-legend">{legend}</p>
    </div>
  </section>
  <div class="pn"><a href="{prev_p['url']}">← {esc(prev_p['name'])}</a><a href="{NM_HOME}">All other thinkers</a><a href="{next_p['url']}">{esc(next_p['name'])} →</a></div>
</div>"""
    out = page(f'{p["name"]} · Other thinkers · TIA Archive', f'{p["role"]} Works by {p["name"]}, with full texts and sources.',
               p['url'], body, css=AU_CSS)
    dd = ROOT / p['url'].strip('/')
    dd.mkdir(parents=True, exist_ok=True)
    (dd / 'index.html').write_text(out, encoding='utf-8')


def nm_file_dossiers(d, authors):
    """Put the full dossiers marked "filed" (Hegel, Lassalle, Kautsky and others) among the non-Marxists of their group."""
    groups = {g['code']: g for g in d['groups']}
    order = {g['code']: i for i, g in enumerate(d['groups'])}
    for a in authors:
        if not a.get('filed'):
            continue
        g = groups[a['filed']]
        a['group'], a['grp'] = g['code'], g
        yr = html.unescape(a['yr'])
        years, _, place = yr.partition(' · ')
        d['people'].append({'slug': a['slug'], 'name': a['display'],
                            'display': a['display'], 'short': a['short'], 'years': years, 'place': place.title(),
                            'role': html.unescape(a['role']), 'img': a['img'], 'url': a['url'], 'group': g['code'], 'grp': g,
                            'works': a['works'], 'author': a, 'nm': True, 'poster': POSTER[a['slug']]})
    d['people'].sort(key=lambda p: (order[p['group']], life(p['years'])[0]))
    for g in d['groups']:
        g['people'] = [p for p in d['people'] if p['group'] == g['code']]
    for i, p in enumerate(d['people']):
        p['n'] = i + 1


def build_nm(d, byslug):
    if not d:
        return 0, 0
    people = d['people']
    total = 0
    for i, p in enumerate(people):
        if p.get('author'):
            continue                   # a full dossier, built with the Marxists' pages
        for w in p['works']:
            if w['kind'] == 'hosted':
                n = build_reader(p, w, byslug, None)
                total += n
                print(f'  text  {w["path"]:<58} {n:>8,} words')
        build_nm_person(p, people[i - 1], people[(i + 1) % len(people)], byslug)
    build_nm_redirects(d)
    return sum(1 for p in people if not p.get('author')), total


def colour_of(slug, byslug):
    """The colour of a writer: their tendency's, or their group's for those filed outside the Index of Marxists."""
    a = byslug.get(slug) or {}
    if a.get('grp'):
        return GROUP_C.get(a['grp']['slug'], RED)
    return TEND_C.get(a.get('tendency'), RED)


# well-known lines, marked on a text's timeline; each is looked for in the text itself
PASSAGES = {
    'marx-engels-1848-manifesto': [('A spectre is haunting Europe', 'A spectre is haunting Europe'),
                                   ('history of all hitherto existing societ', 'The history of all hitherto existing societies'),
                                   ('All that is solid melts into air', 'All that is solid melts into air'),
                                   ('abolition of private property', 'Abolition of private property'),
                                   ('working men have no country', 'The working men have no country'),
                                   ('WORKING MEN OF ALL COUNTRIES, UNITE', 'Working men of all countries, unite!')],
    'marx-1852-eighteenth-brumaire': [('Man makes his own history', 'Man makes his own history'),
                                      ('Once as tragedy, and again as farce', 'Once as tragedy, and again as farce')],
    'marx-1875-gotha': [('narrow horizon of bourgeois right', 'The narrow horizon of bourgeois right'),
                        ('to each according to his needs', 'From each according to his abilities'),
                        ('revolutionary dictatorship of the proletariat', 'The revolutionary dictatorship of the proletariat')],
    'marx-1867-capital-1': [('THE FETISHISM OF COMMODITIES AND THE SECRET THEREOF', 'The fetishism of commodities'),
                            ('Capital is dead labour, that, vampire-like', 'Capital is dead labour'),
                            ('Accumulate, accumulate!', 'Accumulate, accumulate!'),
                            ('dripping from head to foot', 'Dripping from head to foot'),
                            ('The expropriators are expropriated', 'The expropriators are expropriated')],
    'engels-1880-socialism-utopian-scientific': [('government of persons is replaced by the administration of things', 'The administration of things'),
                                                 ('It dies out', 'The State is not abolished. It dies out'),
                                                 ('kingdom of necessity to the kingdom of freedom', 'From the kingdom of necessity to freedom')],
    'engels-1886-feuerbach': [('Philosophers have only interpreted the world', 'Philosophers have only interpreted the world')],
    'engels-1845-condition-working-class': [('social murder', 'Social murder')],
    'luxemburg-1915-junius-pamphlet': [('Shamed, dishonored, wading in blood', 'Shamed, dishonored, wading in blood'),
                                       ('reversion to barbarism', 'Socialism or barbarism')],
    'paine-1776-common-sense': [('Society in every state is a blessing', 'Society in every state is a blessing')],
    'jefferson-1776-declaration': [('We hold these truths to be self-evident', 'We hold these truths to be self-evident'),
                                   ('our sacred Honor', 'Our sacred Honor')],
    'plato-republic': [('Until philosophers are kings', 'Until philosophers are kings'),
                       ('human beings living in a underground den', 'The cave')],
    'madison-1788-federalist': [('mischiefs of faction', 'The mischiefs of faction'),
                                ('Ambition must be made to counteract ambition', 'Ambition must counteract ambition'),
                                ('If men were angels', 'If men were angels')],
    'locke-1690-second-treatise': [('mixed his labour with', 'He hath mixed his labour with it')],
    'voltaire-1759-candide': [('we must cultivate our garden', 'We must cultivate our garden')],
    'aristotle-politics': [('naturally a political animal', 'Man is naturally a political animal')],
}


def find_passages(wid, index):
    out = []
    for needle, label in PASSAGES.get(wid, []):
        n = ' '.join(needle.split()).lower()
        hits = [i for i, t in index if n in ' '.join(t.split()).lower()]
        body = [i for i in hits if i > 5] or hits          # the first few paragraphs are the title and the editor's note
        if body:
            out.append([f'p{body[-1] if "cultivate" in n else body[0]}', label])
        else:
            print(f'  warning: {wid}: passage not found: {needle}')
    return out


EPUB_TIME = '2026-12-01T00:00:00Z'
EPUB_CSS = """body { margin: 0 4%; font-family: Georgia, 'Times New Roman', serif; line-height: 1.5; }
h1, h2, h3 { font-family: 'Helvetica Neue', Arial, sans-serif; color: #B3121B; letter-spacing: 0.04em; line-height: 1.25; }
h1 { font-size: 1.8em; } h2 { font-size: 1.25em; margin: 2em 0 1em; } h3 { font-size: 1.05em; }
p { margin: 0 0 0.9em; text-align: left; }
.tp { margin-top: 18%; text-align: center; } .tp .by { font-size: 1.2em; } .tp .ed { font-size: 0.85em; color: #555; }
.cap, .ctr { text-align: center; } .ctr, .lb { white-space: pre-line; } .sig { text-align: right; }
.q { margin-left: 1.6em; } .fn { font-size: 0.88em; } .tn { font-size: 0.85em; border: 1px dashed #999; padding: 0.5em; }
pre { white-space: pre-wrap; font-size: 0.8em; } img { max-width: 100%; } sup.fr { font-size: 0.7em; }
.stk { display: inline-block; font-size: 0.7em; line-height: 1; vertical-align: middle; }
nav ol { list-style: none; padding-left: 0; } nav li.sub { padding-left: 1.2em; }
"""
IMG_TYPES = {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.gif': 'image/gif', '.svg': 'image/svg+xml', '.webp': 'image/webp'}


def xhtml(s):
    s = s.replace(' loading="lazy"', '')
    return re.sub(r'<(br|hr|img)\b([^>]*?)\s*/?>', r'<\1\2/>', s)


def build_epub(w, by, names, lang, parts, toc, folder):
    """An EPUB 3 of a hosted text, split at its chapters, written the same way on every build."""
    import uuid
    import zipfile
    chunks, cur, size = [], [], 0
    for p in parts:
        if p.startswith('<h2') and cur and size > 24000:
            chunks.append(cur)
            cur, size = [], 0
        cur.append(p)
        size += len(p)
    if cur:
        chunks.append(cur)
    where = {}
    for k, ch in enumerate(chunks):
        for p in ch:
            for m in re.finditer(r'\bid="([^"]+)"', p):
                where[m.group(1)] = k
    fix = lambda p: re.sub(r'href="#([^"]+)"', lambda m: f'href="c{where.get(m.group(1), 0):03d}.xhtml#{m.group(1)}"', p)

    def doc(title, body):
        return ('<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n'
                f'<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="{lang}" xml:lang="{lang}">'
                f'<head><meta charset="utf-8"/><title>{esc(title)}</title><link rel="stylesheet" type="text/css" href="style.css"/></head>'
                f'<body>{body}</body></html>')
    files = {}
    tp = (f'<section class="tp" epub:type="titlepage"><h1>{esc(w["title"])}</h1>' +
          (f'<p class="sub">{esc(w["subtitle"])}</p>' if w.get('subtitle') else '') +
          f'<p class="by">{esc(by)}</p><p>{esc(w["year"])}</p><p class="ed">{esc(w["edition"])}</p><p class="ed">{rights_html(w)}</p>'
          f'<p class="ed">Technical Invariance Authority · {SITE}{w["path"]}</p></section>')
    files['title.xhtml'] = doc(w['title'], xhtml(tp))
    for k, ch in enumerate(chunks):
        files[f'c{k:03d}.xhtml'] = doc(w['title'], '<section>' + xhtml('\n'.join(fix(p) for p in ch)) + '</section>')
    lis = ''.join(f'<li{" class=\"sub\"" if label[:1] in " \xa0" else ""}><a href="c{where.get(pid, 0):03d}.xhtml#{pid}">{esc(label.strip())}</a></li>'
                  for pid, label in toc) or '<li><a href="c000.xhtml">Text</a></li>'
    files['nav.xhtml'] = doc('Contents', f'<nav epub:type="toc" id="toc"><h1>Contents</h1><ol><li><a href="title.xhtml">{esc(w["title"])}</a></li>{lis}</ol></nav>')
    imgs = sorted((folder / 'img').iterdir()) if (folder / 'img').is_dir() else []
    uid = 'urn:uuid:' + str(uuid.uuid5(uuid.NAMESPACE_URL, SITE + w['path']))
    yr = re.search(r'\d{4}', w['year'])
    man = ['<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
           '<item id="css" href="style.css" media-type="text/css"/>',
           '<item id="title" href="title.xhtml" media-type="application/xhtml+xml"/>']
    man += [f'<item id="c{k:03d}" href="c{k:03d}.xhtml" media-type="application/xhtml+xml"/>' for k in range(len(chunks))]
    man += [f'<item id="i{k}" href="img/{attr(f.name)}" media-type="{IMG_TYPES.get(f.suffix.lower(), "image/png")}"/>' for k, f in enumerate(imgs)]
    spine = '<itemref idref="title"/>' + ''.join(f'<itemref idref="c{k:03d}"/>' for k in range(len(chunks)))
    opf = ('<?xml version="1.0" encoding="utf-8"?>\n'
           f'<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid" xml:lang="{lang}">'
           '<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">'
           f'<dc:identifier id="uid">{uid}</dc:identifier><dc:title>{esc(w["title"])}</dc:title>'
           + ''.join(f'<dc:creator>{esc(n)}</dc:creator>' for n in names) +
           f'<dc:language>{lang}</dc:language>' + (f'<dc:date>{yr.group()}</dc:date>' if yr else '') +
           f'<dc:publisher>Technical Invariance Authority</dc:publisher><dc:rights>{esc(rights_txt(w))}</dc:rights>'
           f'<dc:source>{SITE}{w["path"]}</dc:source><meta property="dcterms:modified">{EPUB_TIME}</meta></metadata>'
           f'<manifest>{"".join(man)}</manifest><spine>{spine}</spine></package>')
    container = ('<?xml version="1.0" encoding="utf-8"?>\n<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
                 '<rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
    name = f'{w["slug"]}.epub'
    stamp = (2026, 12, 1, 0, 0, 0)

    def put(z, path, data, store=False):
        zi = zipfile.ZipInfo(path, stamp)
        zi.compress_type = zipfile.ZIP_STORED if store else zipfile.ZIP_DEFLATED
        zi.external_attr = 0o644 << 16
        z.writestr(zi, data)
    with zipfile.ZipFile(folder / name, 'w') as z:
        put(z, 'mimetype', 'application/epub+zip', store=True)
        put(z, 'META-INF/container.xml', container)
        put(z, 'OEBPS/content.opf', opf)
        put(z, 'OEBPS/style.css', EPUB_CSS)
        for fn in ['nav.xhtml', 'title.xhtml'] + [f'c{k:03d}.xhtml' for k in range(len(chunks))]:
            put(z, f'OEBPS/{fn}', files[fn])
        for f in imgs:
            put(z, f'OEBPS/img/{f.name}', f.read_bytes())
    return name


RD_ICON = {'pch': 'M5 4h2.5v16H5zM20 4v16L9 12z', 'prev': 'M18 5v14L8 12zM6 5h2v14H6z', 'play': 'M7 4v16l13-8z',
           'next': 'M6 5v14l10-7zM16 5h2v14h-2z', 'nch': 'M4 4v16l11-8zM16.5 4H19v16h-2.5z', 'bm': 'M6 3h12v18l-6-4.5L6 21z',
           'up': 'M12 6l7 8H5z', 'down': 'M12 18l-7-8h14z'}
READ_PREFS = ("<script>try{var r=localStorage.getItem('tia-read');if(r==='paper'||r==='ivory')document.documentElement.setAttribute('data-read',r);"
              "var z=parseInt(localStorage.getItem('tia-size'),10);if(z>=15&&z<=29)document.documentElement.style.setProperty('--rd-size',z+'px')}catch(e){}</script>\n")


def rd_icon(k):
    return f'<svg aria-hidden="true" viewBox="0 0 24 24"><path d="{RD_ICON[k]}"/></svg>'


def rd_minutes(m):
    return f'{m // 60} h {m % 60:02d} min' if m >= 60 else f'{max(1, m)} min'


def reader_page(*, crumbs_html, colour, kick, title, sub, by_line, ed_html, facts, actions, toc, body_html, lang, tid, meta, pn, end, bust):
    """The reading room page shared by the hosted texts and the German originals."""
    quiz = f'<button type="button" class="dk-btn alt" data-quiz="{attr(meta.get("id", ""))}">Test yourself</button>' if lang == 'en' and meta.get('id') and (ROOT / 'assets' / 'quiz' / f"{meta.get('id')}.json").exists() else ''   # only where a quiz exists
    nh2 = sum(1 for _, l in toc if not l[:1] in ' \xa0')
    toc_items = ''.join(f'<li{" class=\"sub\"" if label[:1] in " \xa0" else ""}><a href="#{pid}"><i class="k" aria-hidden="true"></i>'
                        f'<span class="x">{esc(label.strip())}</span><span class="t"></span></a></li>' for pid, label in toc)
    panel = f"""  <section id="rd-panel" class="rd-panel dk-panel" style="--c: {colour}" aria-label="Progress, search and read aloud" hidden>
    <div class="dk-flute"></div>
    <div class="rd-pi">
      <div class="rd-status"><span id="rd-here"></span><span id="rd-pct"></span></div>
      <div class="rd-tl" id="rd-tl"></div>
      <div class="rd-tools">
        <div class="rd-find" role="search"><label for="rd-q" class="sr">Search this text</label><input id="rd-q" type="search" placeholder="Search this text" autocomplete="off" enterkeyhint="search"><span class="n" id="rd-n" aria-live="polite"></span><button type="button" class="rd-ib" data-a="fprev" aria-label="Previous match">{rd_icon('up')}</button><button type="button" class="rd-ib" data-a="fnext" aria-label="Next match">{rd_icon('down')}</button></div>
        <ol class="rd-hits" id="rd-hits" aria-label="Search results" hidden></ol>
        <div class="rd-grp" role="group" aria-label="Text size"><button type="button" data-a="smaller" aria-label="Smaller text">A−</button><button type="button" data-a="bigger" aria-label="Larger text">A+</button></div>
        <div class="rd-grp" id="rd-mode" role="group" aria-label="Reading colours"><button type="button" data-m="red" aria-pressed="true">Red</button><button type="button" data-m="ivory" aria-pressed="false">Ivory</button><button type="button" data-m="paper" aria-pressed="false">Paper</button></div>
        <div class="rd-grp rd-view" id="rd-view" role="group" aria-label="Reading view"><button type="button" data-v="focus" aria-pressed="false" title="Focus mode (F)">Focus</button><button type="button" data-v="pages" aria-pressed="false" title="Turn pages instead of scrolling">Pages</button><button type="button" data-v="justify" aria-pressed="false" title="Justified text with hyphenation">Justify</button></div>
      </div>
      <div class="st-week" data-week aria-label="Your reading this week"></div>
      <div class="rd-legend" id="rd-legend"></div>
    </div>
  </section>"""
    player = f"""  <div class="rd-mini" id="rd-mini" role="region" aria-label="Read aloud">
    <div class="rd-mini-bar" aria-hidden="true"></div>
    <div class="rd-mini-row">
      <button type="button" class="rd-ib" data-a="prev" aria-label="Previous paragraph">{rd_icon('prev')}</button>
      <button type="button" class="rd-ib big tts-only" data-a="play" aria-label="Read aloud">{rd_icon('play')}</button>
      <button type="button" class="rd-ib" data-a="next" aria-label="Next paragraph">{rd_icon('next')}</button>
      <span class="rd-mini-l"></span>
      <span class="rd-time" id="rd-time"></span>
      <span id="rd-rate" class="tts-only"></span>
      <button type="button" class="rd-chip tts-only" data-sleep aria-pressed="false" title="Sleep timer">Sleep</button>
      <span class="rd-vw tts-only"><button type="button" class="rd-chip" data-a="voice" aria-expanded="false" aria-controls="rd-vpop">Voice</button><span class="rd-vpop" id="rd-vpop" hidden><label for="rd-voice">Voice</label><select id="rd-voice"></select><label class="rd-auto"><input type="checkbox" id="rd-auto"> Go on to the next text at the end</label></span></span>
      <button type="button" class="rd-ib" data-a="bm" aria-pressed="false" aria-label="Bookmark this paragraph">{rd_icon('bm')}</button>
    </div>
  </div>"""
    mine = f'<nav class="rd-mine" id="rd-mine" aria-label="Your texts" hidden><p class="lb">{dm()}Your texts</p><ul></ul></nav>'
    if toc:
        aside = f'<aside class="rd-side">{panel}<nav class="toc" aria-label="Contents"><p class="lb">{dm()}Contents · {nh2 or len(toc)}</p><ol>{toc_items}</ol></nav>{mine}</aside>'
        mobile = f'<details class="toc-m"><summary>Contents · {len(toc)}</summary><ol>{toc_items}</ol></details>'
        layout = 'rd-layout'
    else:
        aside, mobile, layout = f'<aside class="rd-side">{panel}{mine}</aside>', '', 'rd-layout'
    def _fact(f):
        # '37,230 words' -> the number and its label in their own spans, so a title block can show them as cells
        m = re.match(r'^([\d,.]+(?: h(?: \d+ min)?| min)?)\s+(.+)$', f)
        if m:
            return f'<li><span class="rf-v">{m.group(1)}</span> <span class="rf-l">{m.group(2)}</span></li>'
        return f'<li><span class="rf-v">{f}</span> <span class="rf-l s-hide">Language</span></li>'
    lis = ''.join(_fact(f) for f in facts if f)
    meta_json = json.dumps(meta, ensure_ascii=False).replace('</', '<\\/')
    sm = SUMMARIES.get(meta.get('id', ''))
    sum_json = f'\n<script type="application/json" id="rd-sum">{json.dumps(sm, ensure_ascii=False).replace("</", "<\\/")}</script>' if sm else ''
    return f"""<div class="dk-main rd">
  {crumbs_html}
  <header class="rd-top" style="--c: {colour}">
    {bust}
    <p class="dk-kick rd-kick">{dm()}{kick}{dm()}</p>
    <h1 class="rd-h1{' long' if len(title) > 64 else ''}"{f' lang="{lang}"' if lang != 'en' else ''}>{esc(title)}</h1>
    {sub}
    <p class="rd-by">{by_line}</p>
    <p class="rd-ed">{ed_html}</p>
    <ul class="rd-facts">{lis}</ul>
    <div class="rd-act">{actions}<button type="button" class="dk-btn alt" data-save-offline data-title="{attr(title)}" hidden>Save offline</button>{quiz}<a class="dk-btn alt" href="/press/?t={attr(meta.get('url', ''))}" rel="nofollow">Print as booklet</a><a class="dk-btn alt" href="/share/?t={attr(meta.get('url', ''))}" rel="nofollow">Share offline</a></div>
  </header>
{player}
  <div class="{layout}">
    {aside}
    <div class="rd-col">
      {mobile}
      <article class="text" lang="{lang}" data-id="{attr(tid)}">
{body_html}
      </article>
      <p class="rd-end">{end}</p>
      {see_now(meta.get('url', ''))}
      <nav class="rd-keep" id="rd-keep" aria-label="Keep reading" hidden><p class="lb">{dm()}Keep reading</p><ul></ul></nav>
      <aside class="rd-gx" id="rd-gx" aria-label="Near this text in the galaxy" hidden></aside>
      {pn}
    </div>
  </div>
</div>
<script type="application/json" id="rd-meta">{meta_json}</script>{sum_json}"""


ARCADE_CSS = """
.ac-list { display: grid !important; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 22px; border-top: 0 !important; }
.ac-card { display: flex; flex-direction: column; background: rgba(11, 4, 4, 0.82); border: 1px solid var(--line); border-top: 3px solid var(--c); color: var(--ink); transition: transform 0.2s, box-shadow 0.2s; }
.ac-card:first-child { grid-column: 1 / -1; flex-direction: row; }
.ac-card:first-child .ac-shot { flex: 1.4; } .ac-card:first-child .in { flex: 1; }
.ac-card:hover { transform: translateY(-4px); box-shadow: 0 0 34px -8px var(--c); color: var(--ink); }
.ac-shot { position: relative; display: block; overflow: hidden; border-bottom: 1px solid var(--line); }
.ac-shot img { width: 100%; height: auto; aspect-ratio: 16 / 9; object-fit: cover; transition: transform 0.4s; }
.ac-card:hover .ac-shot img { transform: scale(1.03); }
.ac-shot .ac-rn { position: absolute; left: 14px; top: 14px; width: 48px; height: 48px; font-size: 20px; }
.ac-card .in { display: flex; flex-direction: column; gap: 10px; padding: 22px 24px 24px; }
.ac-card b { font-weight: 700; font-size: 30px; line-height: 1; letter-spacing: 0.04em; text-transform: uppercase; color: #FFFFFF; }
.ac-card .d { font-family: var(--serif); font-size: 17px; line-height: 1.5; color: var(--mute); }
.ac-card .m { font-family: var(--mono); font-size: 12px; letter-spacing: 0.1em; text-transform: uppercase; color: var(--c); }
.ac-card .go { margin-top: auto; padding-top: 6px; font-family: var(--mono); font-size: 13px; letter-spacing: 0.12em; text-transform: uppercase; color: var(--c); }
@media (max-width: 860px) { .ac-list { grid-template-columns: 1fr; } .ac-card:first-child { flex-direction: column; } }
.ac-list { border-top: 1px solid var(--line); }
.ac-row { display: flex; flex-wrap: wrap; align-items: center; gap: 14px 30px; padding: 26px 0; border-bottom: 1px solid var(--line); }
.ac-rn { flex: none; width: 64px; height: 64px; display: flex; align-items: center; justify-content: center; background: var(--c); color: #000000; font-weight: 700; font-size: 26px; clip-path: var(--step); }
.ac-row .in { flex: 999 1 420px; min-width: 0; display: flex; flex-direction: column; gap: 4px; }
.ac-row h2 { margin: 0; font-weight: 700; font-size: 32px; line-height: 1; letter-spacing: 0.06em; text-transform: uppercase; }
.ac-row p { margin: 0; }
.ac-row .m { font-weight: 600; font-size: 13px; letter-spacing: 0.18em; text-transform: uppercase; color: var(--c); }
.ac-row .dk-btn { color: var(--c) !important; }
"""
ARCADE_LONG = {
    'plan1': ("Run an economy with no money. Every sector eats the output of the others; move workers where they're needed and keep every stockpile above zero for five years.", 'Mouse, keys 1–6 or touch · three minutes a run'),
    'behind-jupiter': ('A 3D tube shooter from the world of USSR 2089. Ride the rim of the transit tube through six sectors, each with a different number of sides, past Helios-Orbital to the fleet.', 'Keyboard, mouse or touch · about six minutes'),
    'wither': ('Chair a planning committee and make the state wither away in twelve terms, one decree at a time.', 'Mouse or touch · one decree a term'),
}


def build_borders_page():
    import borders_page
    borders_page.build_borders(page, dm, ABOUT_CSS, _v)


def build_cybersyn_page():
    import cybersyn_page
    cybersyn_page.build_cybersyn(page, dm, sec_head, esc, ABOUT_CSS, _v)


def build_drone_page():
    sys.path.insert(0, str(ROOT / 'tools' / 'drone'))
    import page as drone_page
    drone_page.build_drone(page, dm, sec_head, esc, attr, ABOUT_CSS, _v)


def build_spectre_pages():
    import spectre_page
    cap = ROOT / 'assets' / 'spectre' / 'capital.json'
    spectre_page.build_spectre_pages(page, dm, ABOUT_CSS, _v, ' '.join('/assets/spectre/' + f for f in ('capital.json', 'chokepoints.json', 'strikes.json') if (ROOT / 'assets' / 'spectre' / f).exists()))
    st = ROOT / 'assets' / 'spectre' / 'capital-stats.json'
    if cap.exists() and st.exists():
        spectre_page.build_capital_page(page, dm, ABOUT_CSS, _v, json.loads(st.read_text()))
    ck = ROOT / 'assets' / 'chokepoints' / 'data.json'
    if ck.exists():
        spectre_page.build_chokepoints_page(page, dm, ABOUT_CSS, _v, json.loads(ck.read_text()))
    sk, sw = ROOT / 'assets' / 'strikes' / 'data.json', ROOT / 'assets' / 'strikes' / 'world.json'
    if sk.exists() and sw.exists():
        spectre_page.build_strikes_page(page, dm, ABOUT_CSS, _v, json.loads(sk.read_text()), json.loads(sw.read_text()))


# The analysis tools and the texts that explain what they show. Used by /analysis/, by the "Read the theory" box
# on each tool, and in reverse by the "See it now" line on each of those texts.
THEORY = {
    '/spectre/capital/': [('/archive/lenin/imperialism-the-highest-stage-of-capitalism/', 'Lenin, Imperialism, the Highest Stage of Capitalism', 'concentration, monopoly and finance capital'),
                          ('/archive/marx/capital-volume-three/', 'Marx, Capital, Volume III', 'how surplus value is shared out as profit, interest and rent')],
    '/spectre/chokepoints/': [('/archive/bukharin/imperialism-and-world-economy/', 'Bukharin, Imperialism and World Economy', 'one world economy, divided among rival states'),
                              ('/archive/lenin/imperialism-the-highest-stage-of-capitalism/', 'Lenin, Imperialism, the Highest Stage of Capitalism', 'the export of capital and the division of the world')],
    '/spectre/strikes/': [('/archive/luxemburg/massenstreik/', 'Luxemburg, The Mass Strike', 'why strike waves spread and what they teach'),
                          ('/archive/engels/condition-of-the-working-class/', 'Engels, The Condition of the Working Class in England', 'the first unions and strikes, seen up close')],
    '/plan/': [('/archive/marx/critique-of-the-gotha-programme/', 'Marx, Critique of the Gotha Programme', 'labour time as the measure in the first phase of communism'),
               ('/archive/bukharin/the-politics-and-economics-of-the-transition-period/', 'Bukharin, The Politics and Economics of the Transition Period', 'planning after the revolution')],
    '/calculators/': [('/archive/marx/capital-volume-one/', 'Marx, Capital, Volume I', 'value, wages and the unpaid part of the working day'),
                      ('/archive/engels/socialism-utopian-and-scientific/', 'Engels, Socialism: Utopian and Scientific', 'the short version')],
    '/spectre/': [('/archive/', 'The archive', 'every writer and text the graph is built from')],
}
ANALYSIS = [
    ('Capital, now', 'Ownership, and the weak points in production.', '#F2C14E', [
        ('/spectre/capital/', 'capital', '$', '#F2C14E', 'The map of capital', 'The 500 biggest US companies and what they earned in their last year. Ten of them took more than a third of the profit.', 'Map · S&P 500'),
        ('/spectre/chokepoints/', 'chokepoints', 'X', '#FF4FA3', 'Chokepoints', 'If one industry in one country stopped for a week, how much output would be lost down the line, and where? Worked out for 44 economies.', 'Model · 44 economies')]),
    ('The class struggle', 'Strikes, and what they cost.', '#FF2A2A', [
        ('/spectre/strikes/', 'strikes', '!', '#FF2A2A', 'The class struggle monitor', 'Strike figures for 127 countries back to 1969, on a map you can play year by year, plus about two thousand labour protests and how governments responded.', 'Monitor · 127 countries'),
        ('/calculators/', 'unpaid', '%', '#FF2A2A', 'Calculators', 'Work out how much of your day goes unpaid, how many hours of labour sit behind a price, and how long a strike can hold out.', 'Three calculators')]),
    ('After capital', 'Production for use, tried on a real economy.', '#4CC96B', [
        ('/plan/', 'plan', 'P', '#4CC96B', 'The planning engine', 'The US economy in 71 industries, with what each one buys from the rest. Say what you want produced and it tells you what each industry has to make and how many hours of work that comes to.', 'Engine · 71 industries')]),
    ('The movement', 'The movement as one network.', '#4DA3FF', [
        ('/spectre/', 'spectre', 'S', '#4DA3FF', 'Spectre', 'The people, parties, states, texts and events on this site, joined up. Follow who influenced whom and who split from whom.', 'Graph · the whole site')]),
]


def see_now(text_url):
    """On a text that one of the analysis tools rests on: where to see what it describes, today."""
    names = {u: n for _, _, _, items in ANALYSIS for u, _, _, _, n, _, _ in items}
    tools = [(u, names.get(u, u)) for u, items in THEORY.items() if u in names and any(t[0] == text_url for t in items)]
    if not tools:
        return ''
    links = ' · '.join(f'<a href="{u}">{esc(n)}</a>' for u, n in tools)
    return (f'<p class="rd-now" style="margin: 26px 0 0; padding: 16px 18px; border: 1px solid #3A2326; border-left: 4px solid #FF6B3D; '
            f'font-family: var(--serif); font-size: 18px; line-height: 1.5">See it now: {links}. '
            f'<span style="opacity: 0.75">What this text describes, measured in today\'s economy.</span></p>')


def theory_box(url, colour='#FF2A2A'):
    """The "Read the theory" panel at the foot of an analysis tool."""
    items = THEORY.get(url)
    if not items:
        return ''
    li = ''.join(f'<li><a href="{u}">{esc(t)}</a><span>{esc(w)}</span></li>' for u, t, w in items)
    return f"""<section class="dk-sec ab-wrap th-box" style="--c: {colour}"><div class="th-in">
    <p class="th-k">Read the theory</p><ul>{li}</ul>
    <p class="th-more"><a href="/analysis/">More analysis</a> · <a href="/dispatches/">What we make of it: Dispatches</a></p>
  </div></section>"""


THEORY_CSS = """
.th-box { margin-top: 10px; }
.th-in { border: 1px solid #3A2326; border-left: 4px solid var(--c); background: #0B0606; padding: 22px 24px; max-width: 900px; }
.th-k { margin: 0 0 10px; font-family: var(--mono, monospace); font-size: 13px; letter-spacing: 0.16em; text-transform: uppercase; color: var(--c); }
.th-in ul { list-style: none; margin: 0; padding: 0; }
.th-in li { padding: 8px 0; border-top: 1px solid #241718; }
.th-in li:first-child { border-top: 0; }
.th-in li a { font-family: var(--serif); font-size: 20px; color: #F2ECE4; text-decoration: underline; text-decoration-color: #5A2226; text-underline-offset: 4px; }
.th-in li span { display: block; margin-top: 2px; font-family: var(--serif); font-size: 16px; color: #A89C95; }
.th-more { margin: 14px 0 0; font-family: var(--mono, monospace); font-size: 13px; letter-spacing: 0.08em; color: #A89C95; }
.th-more a { color: #EDE6DC; }
.ac-item { display: flex; flex-direction: column; }
.ac-item > .ac-card { flex: 1; }
.ac-th { margin: 0; padding: 10px 16px; border: 1px solid #262626; border-top: 0; background: #0B0606; font-family: var(--serif); font-size: 15px; color: #A89C95; }
.ac-th a { color: #EDE6DC; text-decoration: underline; text-decoration-color: #5A2226; text-underline-offset: 3px; }
"""


def _ac_card(u, th, rn, c, n, d, m, go):
    return f"""<a class="ac-card" href="{u}" style="--c: {c}">
        <span class="ac-shot"><img src="{th if th.startswith('/') else '/assets/games/hex/thumb_' + th + '.webp'}" alt="" width="800" height="450" loading="lazy"><span class="ac-rn" aria-hidden="true">{rn}</span></span>
        <span class="in"><b>{esc(n)}</b><span class="d">{esc(d)}</span><span class="m">{esc(m)}</span><span class="go">{esc(go)}</span></span>
      </a>"""


def build_analysis():
    """III · Analysis: capital as it is now, each tool paired with the texts that explain it."""
    secs = []
    for i, (h, sub, c, items) in enumerate(ANALYSIS):
        cards = ''
        for u, th, rn, cc, n, d, m in items:
            t = THEORY.get(u, [])
            read = (f'<p class="ac-th">Theory: <a href="{t[0][0]}">{esc(t[0][1])}</a></p>') if t and t[0][0] != '/archive/' else ''
            cards += f'\n      <div class="ac-item">{_ac_card(u, th, rn, cc, n, d, m, "Open " + n + " →")}{read}</div>'
        secs.append(f"""  <section class="dk-sec">
    {sec_head(['I', 'II', 'III', 'IV', 'V', 'VI'][i], h, sub, c)}
    <div class="ac-list">{cards}
    </div>
  </section>""")
    body = f"""<div class="dk-main">
  <section class="dk-hero">
    <p class="dk-kick" style="color: #FF6B3D">{dm('#FF6B3D')}III · Analysis{dm('#FF6B3D')}</p>
    <h1 class="dk-h1">Capital, now</h1>
    <div style="margin: 18px 0 0">{deco.thread(1)}</div>
    <p class="dk-lede">The archive holds the theory. This page holds the numbers: who owns what, where production can be choked off, where workers are striking, and what planning would actually take. Each tool points you to the texts it rests on.</p>
  </section>
{chr(10).join(secs)}
</div>"""
    out = page('Analysis · Technical Invariance Authority',
               'Maps and models of capitalism today, each tied to the texts that explain it. Who owns what, where world production can be stopped, where workers strike, and how a planned economy would work.',
               '/analysis/', body, css=ARCADE_CSS + THEORY_CSS, script=False, active='Analysis')
    (ROOT / 'analysis').mkdir(exist_ok=True)
    (ROOT / 'analysis' / 'index.html').write_text(out, encoding='utf-8')
    redirect_stub('/experiments/', '/analysis/', 'Experiments')
    redirect_stub('/toolkit/', '/analysis/', 'Tools')
    redirect_stub('/arcade/', '/lab/', 'Games')


def add_theory_boxes():
    """Put the "Read the theory" panel on each analysis tool, after its own content."""
    css = '<style>' + THEORY_CSS + '</style>'
    for url in THEORY:
        f = ROOT / url.strip('/') / 'index.html'
        if not f.exists():
            continue
        t = f.read_text(encoding='utf-8')
        if 'class="dk-sec ab-wrap th-box"' in t or '</main>' not in t:
            continue
        i = t.rindex('</main>')
        j = t.rindex('</div>', 0, i)   # the end of .dk-main
        f.write_text(t[:j] + theory_box(url) + css + t[j:], encoding='utf-8')


def build_lab():
    """The Lab: side projects kept online but out of the menus, the search and the sitemap."""
    games = ''.join('\n      ' + _ac_card(f'/arcade/{s}/', s, rn, GAME_C[s], n, ARCADE_LONG[s][0], ARCADE_LONG[s][1], 'Play ' + n + ' →') for s, rn, n, _, _ in GAMES_LIST)
    models = ''.join('\n      ' + _ac_card(*x) for x in [
        ('/models/world-plan/', '/assets/models/world-plan.webp', 'P', '#B48CFF', 'Plan the world economy', 'The real input-output table of the world in 2014, 2,464 industries: change what is wanted and solve for what must be made, in your browser.', 'Model · real data', 'Open →'),
        ('/models/reproduction/', '/assets/models/reproduction.webp', 'II', '#B48CFF', 'The reproduction schemes', 'Capital volume II as a machine: two departments trading year after year, from Marx’s own figures.', 'Model', 'Open →'),
        ('/models/profit-rate/', '/assets/models/profit-rate.webp', 'III', '#B48CFF', 'The falling rate of profit', 'Capital volume III: the tendency and what works against it, beside the real US rate since 1946.', 'Model · real data', 'Open →'),
        ('/models/prices/', '/assets/models/prices.webp', 'III', '#B48CFF', 'Values into prices', 'Capital volume III, part 2: how surplus value made by labour-heavy capitals becomes profit for machine-heavy ones.', 'Model', 'Open →'),
        ('/models/working-day/', '/assets/models/working-day.webp', 'I', '#B48CFF', 'The working day', 'Capital volume I: the paid and unpaid parts of the day, and the two ways capital grows the second.', 'Model · real data', 'Open →'),
        ('/models/goodwin/', '/assets/models/goodwin.webp', 'G', '#B48CFF', 'The growth cycle', 'Goodwin’s Marxian cycle of wages and jobs, beside the US economy since 1950.', 'Model · real data', 'Open →'),
        ('/futures/', '/assets/futures/dyson-swarm.webp', 'F', '#7FE3FF', 'Futures', 'Fourteen megaprojects for a planned humanity, from Dyson swarms to cities on Venus and a world railway, as simulations with blueprints.', 'Simulations', 'Open →')])
    other = ''.join('\n      ' + _ac_card(*x) for x in [
        ('/arcade/whose-line/', 'whose-line', 'D', '#B48CFF', 'Whose line?', 'A passage from the archive: guess who wrote it in five tries, with a clue after every miss.', 'Daily · one minute', 'Play →'),
        ('/arcade/where-would-you-stand/', 'stand', '?', '#B48CFF', 'Where would you have stood?', 'Fifteen turning points from 1872 to 1945. Pick your side and find the current you are closest to.', 'Test · five minutes', 'Start →'),
        ('/experiments/cybersyn/', 'cybersyn', 'C', '#34CFB0', 'Cybersyn', "A planning network for co-ops, kitchens and mutual-aid groups, after Chile's 1970s Project Cybersyn.", 'Prototype', 'Open →'),
        ('/experiments/drone/', 'drone', 'D', '#FF6B3D', 'Build a drone', 'TIA-3: a small GPS camera drone under 250 g, from bought parts and flat-printed plates. Not yet flight-tested.', 'Experimental', 'Open →')])
    body = f"""<div class="dk-main">
  <section class="dk-hero">
    <p class="dk-kick" style="color: #B48CFF">{dm('#B48CFF')}Lab{dm('#B48CFF')}</p>
    <h1 class="dk-h1">Lab</h1>
    <p class="dk-lede">Games, quizzes and half-finished prototypes. We've kept them up, but they're side projects. The real work is in the <a href="/archive/">archive</a>, the <a href="/analysis/">analysis</a> and the <a href="/dispatches/">dispatches</a>.</p>
  </section>
  <section class="dk-sec">
    {sec_head('I', 'Models and simulations', 'Theory and planning you can run.', '#B48CFF')}
    <div class="ac-list">{models}
    </div>
  </section>
  <section class="dk-sec">
    {sec_head('II', 'Prototypes and quizzes', 'Unfinished, or just for fun.', '#B48CFF')}
    <div class="ac-list">{other}
    </div>
  </section>
  <section class="dk-sec" id="games">
    {sec_head('III', 'Games', 'Each opens in this window.', '#B48CFF')}
    <div class="ac-list">{games}
    </div>
  </section>
</div>"""
    out = page('Lab · Technical Invariance Authority', 'Games, quizzes and prototypes from the Technical Invariance Authority.', '/lab/', body, css=ARCADE_CSS, script=False, active=None)
    out = out.replace('<link rel="canonical"', '<meta name="robots" content="noindex">\n<link rel="canonical"', 1)
    (ROOT / 'lab').mkdir(exist_ok=True)
    (ROOT / 'lab' / 'index.html').write_text(out, encoding='utf-8')


def build_plates():
    body = f"""<div class="dk-main">
  <section class="dk-hero" style="padding-bottom: 32px">
    <p class="dk-kick">{dm()}Plates{dm()}</p>
    <h1 class="dk-h1">Plates</h1>
    <p class="dk-lede">Every picture on the site, {len(sheet.PLATE_CAT)} of them, through one grade: ink on black, and only what was red stays red. Pick one from the sheet to see it large. Every plate here was made by the Technical Invariance Authority.</p>
  </section>
  {sheet.plates_page()}
</div>"""
    out = page('Plates · Technical Invariance Authority', 'Every picture on the site, through one grade.', '/plates/', body, script=False, active=None)
    (ROOT / 'plates').mkdir(exist_ok=True)
    (ROOT / 'plates' / 'index.html').write_text(out, encoding='utf-8')


def build_404():
    body = f"""<div class="dk-main">
  <section class="dk-hero" style="padding-bottom: 40px">
    <p class="dk-kick">{dm()}Error 404{dm()}</p>
    <h1 class="dk-h1">Not in<br>the archive</h1>
    <p class="dk-lede">The page you asked for doesn't exist, or it has moved.</p>
    <div class="hm-act" style="display: flex; flex-wrap: wrap; justify-content: center; gap: 12px"><a class="dk-btn" href="/">Home</a><a class="dk-btn alt" href="/archive/">The archive</a></div>
  </section>
</div>"""
    out = page('Not found · Technical Invariance Authority', 'This page is not in the archive.', '/404', body, script=False, active=None)
    out = out.replace('<meta name="description"', '<meta name="robots" content="noindex">\n<meta name="description"', 1)
    (ROOT / '404.html').write_text(out, encoding='utf-8')


OTD_A = re.compile(r'\b(January|February|March|April|May|June|July|August|September|October|November|December) (\d{1,2}), (\d{4})\b')
OTD_B = re.compile(r'\b(\d{1,2}) (January|February|March|April|May|June|July|August|September|October|November|December) (\d{4})\b')


def build_onthisday(authors, byslug):
    """For each day of the year, a handful of works and letters from the complete works dated to it; one small file a month."""
    have = [a for a in authors if a.get('bib')]
    ai = {a['slug']: i for i, a in enumerate(have)}
    days = {}
    for a in have:
        for it in a['bib']:
            t = it['t']
            if re.search(r'\bbetween\b|\bnot later than\b|\bafter\b|\bbefore\b', t, re.I):
                continue
            m, d, y = None, None, None
            ma, mb = OTD_A.search(t), OTD_B.search(t)
            if ma:
                m, d, y = MONTH_NAMES.index(ma.group(1)) + 1, int(ma.group(2)), int(ma.group(3))
            elif mb:
                d, m, y = int(mb.group(1)), MONTH_NAMES.index(mb.group(2)) + 1, int(mb.group(3))
            elif it.get('d') and len(it['d'].split()) == 2:
                dd, mn = it['d'].split()
                if dd.isdigit() and mn in MON_NAME:
                    d, m, y = int(dd), MON_NAME.index(mn), it['y']
            if not m or not d or d > 31 or abs(y - it['y']) > 1:
                continue
            letter = 1 if it['k'] == 'letter' else 0
            days.setdefault((m, d), []).append(((0 if it['h'] else 1, letter, y), [y, t, ai[a['slug']], it['u'], letter]))
    out = ROOT / 'archive' / 'onthisday'
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    alist = [[a['display'], colour_of(a['slug'], byslug)] for a in have]
    total = 0
    for month in range(1, 13):
        dd = {}
        for (m, d), rows in sorted(days.items()):
            if m != month:
                continue
            rows.sort(key=lambda r: r[0])
            pick, seen = [], set()
            for r in rows:                     # one per writer first, works before letters
                if r[1][2] not in seen:
                    pick.append(r); seen.add(r[1][2])
            for r in rows:
                if len(pick) >= 6:
                    break
                if r not in pick:
                    pick.append(r)
            dd[f'{d:02d}'] = [r[1] for r in sorted(pick[:6], key=lambda r: r[1][0])]
            total += len(dd[f'{d:02d}'])
        (out / f'{month:02d}.json').write_text(json.dumps({'a': alist, 'd': dd}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    return total


# (sku, type, image, alt, name, from-price, size prices) — tee prices and sizes as on the Fourthwall shop
SHOP_TEES = [('tee-02', 'tee_storm_serpent.webp', 'Storm Heaven tee: a statue wrestling a serpent under the emblem', 'Storm Heaven!', 24.40, '{"S":24.4,"M":24.4,"L":24.4,"XL":24.4,"2XL":26.4,"3XL":28.4,"4XL":30.4}'),
             ('tee-03', 'tee_forge.webp', 'Builder of the Future tee: a statue carving itself with a hammer under the emblem', 'Builder of the Future.', 24.40, '{"S":24.4,"M":24.4,"L":24.4,"XL":24.4,"2XL":26.4,"3XL":28.4,"4XL":30.4}'),
             ('tee-04', 'tee_red_earth.webp', 'The Spectre of Communism tee: a stone head rising behind a red planet', 'The Spectre of Communism', 28.45, '{"S":28.45,"M":28.45,"L":28.45,"XL":28.45,"2XL":30.45,"3XL":32.45,"4XL":34.45}'),
             ('tee-05', 'tee_lenin_moon.webp', 'Lenin, the red Moon in the Sky tee: a Lenin head rising like the moon over apartment blocks', 'Lenin, the red Moon in the Sky', 24.40, '{"S":24.4,"M":24.4,"L":24.4,"XL":24.4,"2XL":26.4,"3XL":28.4,"4XL":30.4}')]
SHOP_CAP = ('cap', 'cap_bolshevik.webp', 'The Bolshevik: a black cap with the hammer and sickle embroidered in red inside a wheat wreath, black ornament all over, and THE BOLSHEVIK on the side', 'The Bolshevik')
SHOP_CAP_TEXT = ('A black cap built like a banner. The front carries the hammer and sickle in raised red embroidery, rising out of a sunburst inside a wreath of wheat. Around it, black-on-black embroidery covers the crown and brim in ornament you only see up close: diamonds, scrolls and borders, like the carved stone of a workers’ palace. A twisted black rope crosses the front above the brim, and “THE BOLSHEVIK” runs in red down the side.', 'Quiet from across the street, unmistakable up close.')
SHOP_ONLY = {'cap'}
SHOP_LINKS = {'cap': 'https://amadeus-mir-shop.fourthwall.com/products/the-bolshevik'}   # sold straight from its Fourthwall page until it has variant IDs here   # what the shop shows for now: the Bolshevik cap alone
SHOP_PRINTS = [('print-05', 'p_mon_lenin_head.webp', 'Monumental: a giant red Lenin head with a father and children', 'The Head'),
               ('print-03', 'p_mon_motherland_flags.webp', 'Monumental: the Motherland Calls between rows of red flags', 'The Motherland Calls'),
               ('print-01', 'p_mon_moon.webp', 'Monumental: a Lenin moon over the city', 'Lenin Moon'),
               ('print-07', 'p_mon_worker_kolkhoz.webp', 'Monumental: Worker and Kolkhoz Woman', 'Worker and Kolkhoz Woman'),
               ('print-15', 'p_rom_romantics.webp', 'Make more Romantics: a red flag among bougainvillea', 'Make More Romantics'),
               ('print-16', 'p_audit_no_country.webp', 'The Audit: 195 borders, 1 class, over a red world map', '195 Borders. 1 Class.'),
               ('print-18', 'p_raise_it_higher.webp', 'Raise it higher: two workers raising a red flag', 'Raise It Higher'),
               ('print-11', 'p_hp_napoleon.webp', 'Historically progressive: Napoleon at Arcole', 'Arcole'),
               ('print-20', 'p_min_marx.webp', 'Karl Marx, a red bust on black', 'Karl Marx'),
               ('print-21', 'p_min_luxemburg.webp', 'Rosa Luxemburg, a red bust on black', 'Rosa Luxemburg')]
SHOP_PRICE = 15
SHOP_FLAG = ('flag', 'flag_ipr.webp', 'A red flag with the pulsar map in black', 'The Flag of the International Proletarian Republic')
SHOP_CSS = """
.sh-desc { max-width: 40em; margin-top: 8px; } .sh-desc p { font-family: var(--serif) !important; font-size: 19px; line-height: 1.6; text-transform: none; letter-spacing: 0; } .prod .add[disabled] { opacity: 0.55; cursor: default; }
.sh-all { display: flex; flex-direction: column; gap: 18px; }
@media (max-width: 640px) { .sh-all .sh-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; } .prod.fw .nm { font-size: 16px; } .prod.fw .pr { font-size: 13px; } .prod.fw .add { min-height: 40px; font-size: 12px; letter-spacing: 0.1em; } }
.sh-h { margin: 26px 0 0; font-family: var(--mono); font-weight: 500; font-size: 13px; letter-spacing: 0.16em; text-transform: uppercase; color: var(--mute); }
.prod.fw { background: none; border: 0; gap: 0; }
.prod.fw .ph { margin: 0; aspect-ratio: 1; border: 0; border-radius: 4px; background: #F2F2F2; }
.prod.fw .ph img { object-fit: cover; }
.prod.fw.fit .ph img { object-fit: contain; padding: 6%; box-sizing: border-box; background: none; }
.prod.fw[data-sku="cap"] .ph { background: #050505; }
.prod.fw[data-type="print"] .ph { aspect-ratio: 4 / 5; }
.prod.fw[data-type="print"] .ph img { object-fit: contain; padding: 7%; box-sizing: border-box; filter: drop-shadow(0 6px 10px rgba(0, 0, 0, 0.35)); }
.prod.fw .bd { padding: 14px 2px 6px; gap: 2px; }
.prod.fw .nm { font-family: var(--font); font-weight: 600; font-size: 19px; letter-spacing: 0.01em; text-transform: none; color: #FFFFFF; }
.prod.fw .pr { margin-top: 2px; padding-top: 0; font-family: var(--mono); font-weight: 500; font-size: 15px; color: var(--mute); }
.prod.fw .add { clip-path: none; border-radius: 3px; }
.sh-bar { display: flex; flex-wrap: wrap; justify-content: center; align-items: center; gap: 12px 22px; }
#shop-status { display: inline-flex; align-items: center; gap: 10px; font-weight: 600; font-size: 13px; letter-spacing: 0.18em; text-transform: uppercase; color: #F2C14E; }
#shop-status .dot { display: inline-block; width: 8px; height: 8px; background: currentColor; transform: rotate(45deg); }
#cart-btn { display: inline-flex; align-items: center; gap: 10px; min-height: 46px; padding: 0 20px; border: 1px solid var(--red); font-weight: 600; font-size: 14px; letter-spacing: 0.18em; text-transform: uppercase; }
.sh-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 250px), 1fr)); gap: 20px; }
.prod { display: flex; flex-direction: column; }
.prod[hidden] { display: none; }
.prod .ph { position: relative; aspect-ratio: 4 / 5; overflow: hidden; margin: 18px 18px 0; border: 1px solid var(--c); }
.prod .ph img { width: 100%; height: 100%; object-fit: cover; transition: transform 300ms ease; }
.prod.capi .ph img { object-fit: contain; padding: 8%; box-sizing: border-box; background: #120404; }
.prod:hover .ph img { transform: scale(1.03); }
.pid { position: absolute; top: 8px; left: 8px; padding: 2px 8px; background: #000000; font-weight: 600; font-size: 11px; letter-spacing: 0.14em; color: var(--c); }
.bd { padding: 14px 18px 20px; display: flex; flex-direction: column; gap: 4px; flex: 1; }
.cat { font-weight: 600; font-size: 12px; letter-spacing: 0.16em; text-transform: uppercase; color: var(--c); }
.nm { font-weight: 700; font-size: 21px; line-height: 1.15; letter-spacing: 0.04em; text-transform: uppercase; }
.pr { margin-top: auto; padding-top: 6px; font-weight: 700; font-size: 22px; }
.add { margin-top: 10px; min-height: 46px; border: 0; background: var(--red); color: #000000; font-family: var(--font); font-weight: 700; font-size: 14px; letter-spacing: 0.18em; text-transform: uppercase; cursor: pointer; clip-path: var(--step); }
.add:hover { background: #FFFFFF; }
.add.ok { background: #34CFB0; }
.add.soon, .add:disabled { background: var(--slab); color: var(--dim); cursor: default; }
.sizes { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; }
.sizes[hidden] { display: none; }
.sz { flex: 1 0 auto; min-height: 40px; padding: 0 10px; border: 1px solid var(--line); background: #000000; color: var(--red); font-family: var(--font); font-weight: 600; font-size: 13px; letter-spacing: 0.1em; cursor: pointer; }
.cart-count { color: #FFFFFF; }
.cart-ov { position: fixed; inset: 0; z-index: 96; background: rgba(0, 0, 0, 0.7); opacity: 0; transition: opacity 200ms ease; }
.cart-ov.in { opacity: 1; }
.cart-dr { position: fixed; top: 0; right: 0; bottom: 0; z-index: 97; width: min(440px, 100vw); box-sizing: border-box; display: flex; flex-direction: column; background: var(--panel); color: var(--red); border-left: 2px solid var(--red); box-shadow: -20px 0 60px #000000; transform: translateX(100%); transition: transform 220ms ease; font-family: var(--font); }
.cart-dr.in { transform: none; }
.cart-dr[hidden], .cart-ov[hidden] { display: none; }
.cart-h { display: flex; justify-content: space-between; align-items: center; padding: 16px 20px; border-bottom: 1px solid var(--line); font-weight: 700; font-size: 16px; letter-spacing: 0.18em; }
.cart-h b { color: #FFFFFF; }
.cart-x { width: 44px; height: 44px; border: 1px solid var(--line); background: transparent; color: var(--red); font-size: 24px; line-height: 1; cursor: pointer; }
.cart-l { list-style: none; margin: 0; padding: 0 20px; overflow-y: auto; flex: 1; }
.cart-l li { display: flex; gap: 12px; align-items: flex-start; padding: 14px 0; border-bottom: 1px solid var(--faint); }
.cart-l img { flex: 0 0 64px; width: 64px; height: 64px; object-fit: cover; }
.cart-l li > b { font-size: 16px; }
.cart-l li.cart-empty { display: block; padding: 28px 0; color: var(--dim); border: 0; }
.ci { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 4px; }
.cn { font-weight: 700; font-size: 16px; line-height: 1.25; text-transform: uppercase; letter-spacing: 0.04em; }
.cs { font-size: 13px; letter-spacing: 0.1em; color: var(--dim); }
.cq { display: flex; align-items: center; gap: 8px; margin-top: 4px; font-size: 15px; }
.cq button { min-width: 34px; height: 34px; border: 1px solid var(--line); background: #000000; color: var(--red); font-size: 16px; cursor: pointer; }
.cq .rm { margin-left: auto; min-width: 0; border: 0; background: none; color: var(--dim); font-size: 12px; letter-spacing: 0.14em; }
.cart-f { padding: 18px 20px 22px; border-top: 1px solid var(--line); }
.cart-t { display: flex; justify-content: space-between; align-items: baseline; font-weight: 600; font-size: 15px; letter-spacing: 0.16em; }
.cart-t b { font-size: 24px; }
.cart-note { margin: 8px 0 0; font-size: 14px; color: var(--dim); }
.cart-go { width: 100%; margin-top: 14px; min-height: 52px; border: 0; background: var(--red); color: #000000; font-family: var(--font); font-weight: 700; font-size: 16px; letter-spacing: 0.2em; text-transform: uppercase; cursor: pointer; clip-path: var(--step); }
.cart-go:hover { background: #FFFFFF; }
.cart-go:disabled { opacity: 0.45; cursor: default; }
.cart-msg { margin: 10px 0 0; min-height: 1em; font-size: 15px; line-height: 1.5; color: #F2C14E; }
.cart-msg a { color: var(--red); }
.cart-toast { position: fixed; left: 50%; bottom: 28px; z-index: 98; max-width: calc(100vw - 40px); box-sizing: border-box; display: flex; gap: 14px; align-items: center; padding: 12px 18px; background: var(--panel); border: 1px solid #34CFB0; font-weight: 600; font-size: 14px; letter-spacing: 0.12em; color: var(--red); transform: translate(-50%, 180%); transition: transform 250ms ease; }
.cart-toast.in { transform: translate(-50%, 0); }
.cart-toast button { border: 0; background: none; color: #34CFB0; font: inherit; letter-spacing: 0.14em; white-space: nowrap; cursor: pointer; }
@media (prefers-reduced-motion: reduce) { .cart-dr, .cart-ov, .cart-toast { transition: none; } }
"""


def shop_card(sku, typ, img, alt, name, price, prices=None, contain=False, soon=False):
    pr = f'From ${price:.2f}' if prices else f'${price:.0f}'
    dp = f" data-prices='{prices}'" if prices else ''
    btn = 'Choose size' if typ == 'tee' else 'Add to cart'
    link = SHOP_LINKS.get(sku)
    act = (f'<a class="add" href="{link}" target="_blank" rel="noopener">Buy on Fourthwall ↗</a>' if soon and link else
           '<button type="button" class="add" disabled aria-disabled="true">Coming soon</button>' if soon else f'<button type="button" class="add">{btn}</button>')
    return (f'<div class="prod fw{" fit" if contain else ""}"{" data-ext" if soon and link else ""}{"" if soon else f" data-sku={chr(34)}{sku}{chr(34)} data-type={chr(34)}{typ}{chr(34)}"}{dp}>'
            f'<div class="ph"><img loading="lazy" decoding="async" src="/assets/{img}?v={_v("assets/" + img)}" alt="{attr(alt)}"></div>'
            f'<div class="bd"><span class="nm">{esc(name)}</span><span class="pr">{pr}</span>{act}</div></div>')


def shop_ready():
    """The SKUs that can actually be bought: those with Fourthwall variant IDs, or a slug once the storefront token is set.
    Items without them stay off the page until they are added to the Fourthwall shop."""
    try:
        cfg = json.loads((ROOT / 'shop' / 'fourthwall.json').read_text(encoding='utf-8'))
    except Exception:
        return set()
    tok = bool(cfg.get('storefrontToken'))
    return {k for k, v in (cfg.get('products') or {}).items() if any((v.get('variants') or {}).values()) or (tok and v.get('slug'))}


def shop_cards(home=False):
    ok = shop_ready()
    show = lambda k: k in ok and k in SHOP_ONLY
    groups = [('T-shirts', [shop_card(k, 'tee', i, a, n, p, ps, True) for k, i, a, n, p, ps in SHOP_TEES if show(k)]),
              ('Prints · A3', [shop_card(k, 'print', i, a, n, SHOP_PRICE) for k, i, a, n in SHOP_PRINTS if show(k)]),
              ('Headwear', [shop_card(SHOP_CAP[0], 'cap', SHOP_CAP[1], SHOP_CAP[2], SHOP_CAP[3], SHOP_PRICE, contain=True, soon=SHOP_CAP[0] not in ok)] if SHOP_CAP[0] in SHOP_ONLY else []),
              ('Flags · 3 × 5 ft', [shop_card(SHOP_FLAG[0], 'flag', SHOP_FLAG[1], SHOP_FLAG[2], SHOP_FLAG[3], SHOP_PRICE)] if show(SHOP_FLAG[0]) else [])]
    return ''.join(f'<h3 class="sh-h">{h}</h3><div class="sh-grid">{"".join(c)}</div>' for h, c in groups if c)


def shop_line():
    """What is on sale, in words, from what can actually be bought."""
    ok = shop_ready()
    if SHOP_ONLY == {'cap'}:
        return f'The Bolshevik, a black embroidered cap, ${SHOP_PRICE}, ' + 'made to order by Fourthwall.'
    nw = {1: 'One', 2: 'Two', 3: 'Three', 4: 'Four', 5: 'Five', 6: 'Six', 7: 'Seven', 8: 'Eight', 9: 'Nine', 10: 'Ten'}
    n = lambda k, one, many: (f'{nw.get(k, k)} {one if k == 1 else many}') if k else ''
    parts = [n(sum(t[0] in ok for t in SHOP_TEES), 'T-shirt', 'T-shirts'), n(sum(t[0] in ok for t in SHOP_PRINTS), 'poster as an A3 print', 'posters as A3 prints'),
             'the emblem cap' if SHOP_CAP[0] in ok else '', 'the Flag of the International Proletarian Republic' if SHOP_FLAG[0] in ok else '']
    parts = [p for p in parts if p]
    if not parts:
        return 'The store is opening soon.'
    words = parts[0] if len(parts) == 1 else ', '.join(parts[:-1]) + ' and ' + parts[-1]
    return words[0].upper() + words[1:] + ', made to order by Fourthwall. More is on the way.'


def build_shop():
    body = f"""<div class="dk-main">
  <section class="dk-hero">
    <p class="dk-kick" style="color: #FF8C42">{dm('#FF8C42')}VI · Shop{dm('#FF8C42')}</p>
    <h1 class="dk-h1">Shop</h1>
    <p class="dk-lede">{shop_line()}</p>
    {'<div class="sh-bar"><span style="color: #34CFB0"><span class="dot"></span>Open · sold on Fourthwall</span></div>' if SHOP_ONLY == {'cap'} else '<div class="sh-bar"><span id="shop-status"><span class="dot"></span>Store opening soon</span><a href="#cart" id="cart-btn" aria-haspopup="dialog">Cart · <span class="cart-count">0</span></a></div>'}
  </section>
  <section class="dk-sec">
    {sec_head('I', 'The Bolshevik', 'Checkout, shipping and tax are handled by Fourthwall.', '#FF8C42')}
    <div class="sh-all">
{shop_cards()}
    </div>
    <div class="ab-prose sh-desc"><p>{esc(SHOP_CAP_TEXT[0])}</p><p><b>{esc(SHOP_CAP_TEXT[1])}</b></p></div>
  </section>
</div>"""
    out = page('Shop · Technical Invariance Authority',
               shop_line().replace(' More is on the way.', ''),
               '/shop/', body, css=SHOP_CSS, script=False, active='Shop',
               scripts=f'<script src="/assets/shop.js?v={_v("assets/shop.js")}" defer></script>\n')
    (ROOT / 'shop' / 'index.html').write_text(out, encoding='utf-8')


ATLAS_CSS = """
.at-home { display: grid; grid-template-columns: minmax(0, 1.1fr) minmax(0, 0.9fr); gap: 40px; align-items: center; }
.at-globe { position: relative; width: 100%; max-width: 640px; margin: 0 auto; aspect-ratio: 1; }
.at-cv { display: block; touch-action: none; cursor: grab; }
[data-atlas][data-failed] .at-globe::after { content: "The globe could not be loaded just now."; position: absolute; inset: 0; display: grid; place-items: center; color: var(--dim); }
.at-side { display: flex; flex-direction: column; gap: 18px; }
.at-side p { margin: 0; font-size: 19px; }
.at-side .dk-btn { align-self: flex-start; }
.at-home-btns { display: flex; flex-wrap: wrap; gap: 12px; margin: 0; }
.at-keys { list-style: none; margin: 0; padding: 0; display: flex; flex-wrap: wrap; gap: 10px 24px; font-weight: 600; font-size: 14px; letter-spacing: 0.18em; text-transform: uppercase; }
.at-keys li { display: inline-flex; align-items: center; gap: 10px; color: var(--c); }
.k.ev { width: 10px; height: 10px; background: var(--c); transform: rotate(45deg); }
.k.pa { width: 9px; height: 9px; border: 2px solid var(--c); }
.k.pe { width: 9px; height: 9px; border-radius: 50%; background: var(--c); }
.at-page { display: grid; grid-template-columns: minmax(0, 1.15fr) minmax(0, 0.85fr); gap: 36px; align-items: start; }
.at-tools { display: flex; flex-wrap: wrap; align-items: center; gap: 12px 22px; margin-bottom: 14px; }
.at-tools .chip { --c: var(--k); }
.at-tools .chip:not(.on) { opacity: 0.6; }
.at-panel { padding: 22px 24px; min-height: 280px; max-height: 70vh; overflow: auto; }
.at-ph { margin: 0 0 12px; color: #F2C14E; }
.at-list { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; }
.at-list li { display: flex; gap: 14px; padding: 12px 0; border-bottom: 1px solid var(--faint); }
.at-y { flex: none; width: 48px; font-weight: 700; color: var(--c); }
.at-list b { display: block; font-weight: 700; font-size: 19px; line-height: 1.2; letter-spacing: 0.03em; }
.at-list small { display: block; margin-top: 2px; font-weight: 600; font-size: 12px; letter-spacing: 0.16em; text-transform: uppercase; color: var(--c); }
.at-list p { margin: 6px 0 0; font-size: 16px; line-height: 1.45; }
.at-all { list-style: none; margin: 0; padding: 0; columns: 2 380px; column-gap: 40px; }
.at-all li { break-inside: avoid; border-bottom: 1px solid var(--faint); }
.at-all button { display: flex; align-items: baseline; gap: 12px; width: 100%; padding: 10px 0; border: 0; background: none; color: var(--red); font-family: var(--font); font-weight: 600; font-size: 17px; text-align: left; cursor: pointer; }
.at-all button:hover { color: #FFFFFF; }
.at-all button span:nth-child(2) { flex: 1; }
.at-all small { font-size: 12px; letter-spacing: 0.14em; text-transform: uppercase; color: var(--dim); }
.k.wa { width: 11px; height: 11px; background: linear-gradient(45deg, transparent 42%, var(--c) 42% 58%, transparent 58%), linear-gradient(-45deg, transparent 42%, var(--c) 42% 58%, transparent 58%); }
.k.jo { width: 14px; height: 2px; background: var(--c); box-shadow: 0 0 0 1px var(--c); }
.k.te { width: 12px; height: 10px; background: var(--c); clip-path: polygon(25% 0, 75% 0, 100% 50%, 75% 100%, 25% 100%, 0 50%); }
.at-tl { --g: 9px; position: relative; display: grid; grid-template-columns: auto minmax(0, 1fr) auto; align-items: center; gap: 26px; margin: 6px 0 20px; padding: 18px 24px 16px; background: linear-gradient(180deg, rgba(255, 42, 42, 0.07), rgba(10, 0, 0, 0.9)); border: 1px solid var(--line); clip-path: polygon(16px 0, calc(100% - 16px) 0, 100% 16px, 100% calc(100% - 16px), calc(100% - 16px) 100%, 16px 100%, 0 calc(100% - 16px), 0 16px); }
.at-tl::before { content: ""; position: absolute; inset: 0; pointer-events: none; background: repeating-linear-gradient(0deg, rgba(255, 42, 42, 0.05) 0 1px, transparent 1px 4px); }
.at-tl::after { content: ""; position: absolute; left: 24px; right: 24px; top: 0; height: 1px; background: linear-gradient(90deg, transparent, #FF2A2A 20%, #F2C14E 80%, transparent); opacity: 0.7; }
.at-tl-play { position: relative; z-index: 1; display: inline-flex; align-items: center; gap: 12px; padding: 0 16px 0 0; border: 0; background: none; color: var(--red); font-family: var(--font); font-weight: 700; font-size: 12px; letter-spacing: 0.2em; text-transform: uppercase; cursor: pointer; }
.at-tl-play i { flex: none; display: grid; place-items: center; width: 48px; height: 48px; font-style: normal; font-size: 16px; color: #000; background: #FF2A2A; clip-path: polygon(25% 0, 75% 0, 100% 50%, 75% 100%, 25% 100%, 0 50%); box-shadow: 0 0 18px rgba(255, 42, 42, 0.6); transition: background 0.2s; }
.at-tl-play:hover i { background: #FFFFFF; }
.at-tl-play[aria-pressed="true"] i { background: #F2C14E; animation: tl-beat 1s ease-in-out infinite; }
@keyframes tl-beat { 50% { filter: brightness(1.4); } }
.at-tl-play span { min-width: 10.5em; text-align: left; white-space: nowrap; }
.at-tl-rail { position: relative; z-index: 1; height: 64px; }
.at-tl-bar { position: absolute; left: var(--g); right: var(--g); top: 22px; height: 8px; }
.at-tl-bar b { position: absolute; top: 0; bottom: 0; }
.at-tl-bar .past { left: 0; width: calc(var(--f) * 100%); background: rgba(255, 42, 42, 0.12); box-shadow: inset 0 0 0 1px var(--line); }
.at-tl-bar .fill { left: 0; width: calc(var(--p) * 100%); background: linear-gradient(90deg, #3A0808, #FF2A2A); box-shadow: 0 0 14px rgba(255, 42, 42, 0.7); }
.at-tl-bar .fut { left: calc(var(--f) * 100%); right: 0; background: repeating-linear-gradient(-45deg, rgba(242, 193, 78, 0.55) 0 3px, transparent 3px 8px); background-size: 22px 22px; box-shadow: inset 0 0 0 1px rgba(242, 193, 78, 0.6), 0 0 14px rgba(242, 193, 78, 0.25); animation: tl-flow 1.6s linear infinite; }
@keyframes tl-flow { to { background-position: 22px 0; } }
.at-tl-scale i { position: absolute; left: calc(var(--g) + (100% - 2 * var(--g)) * var(--x)); top: 34px; width: 1px; height: 5px; background: var(--dim); opacity: 0.6; }
.at-tl-scale i.mj { height: 10px; opacity: 1; }
.at-tl-scale em { position: absolute; top: 12px; left: 0; transform: translateX(-50%); font-style: normal; font-weight: 600; font-size: 11px; letter-spacing: 0.12em; color: var(--dim); white-space: nowrap; }
.at-tl-scale i.now { top: 12px; height: 28px; width: 2px; margin-left: -1px; background: #F3EDE5; box-shadow: 0 0 8px #F3EDE5; }
.at-tl-scale i.now em, .at-tl-scale i.yi em { top: auto; bottom: 100%; margin-bottom: 2px; transform: translateX(-100%); padding-right: 6px; font-weight: 700; font-size: 10px; letter-spacing: 0.22em; text-transform: uppercase; color: #F3EDE5; }
.at-tl-scale i.yi { top: 12px; height: 28px; width: 2px; margin-left: -1px; background: #F2C14E; }
.at-tl-scale i.yi em { color: #F2C14E; transform: none; padding: 0 0 0 0; right: 0; left: auto; }
.at-tl-head { position: absolute; left: calc(var(--g) + (100% - 2 * var(--g)) * var(--p)); top: 8px; width: 2px; height: 36px; margin-left: -1px; background: #FFF4E6; box-shadow: 0 0 10px #FF2A2A, 0 0 2px #FFF; pointer-events: none; }
.at-tl-head::before { content: ""; position: absolute; left: 50%; top: -6px; width: 12px; height: 12px; background: #FFF4E6; transform: translateX(-50%) rotate(45deg); box-shadow: 0 0 12px #FF2A2A; }
.at-revving .at-tl-head, .at-revving .at-tl-head::before { background: #F2C14E; box-shadow: 0 0 12px #F2C14E; }
.at-tl input { position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; background: transparent; -webkit-appearance: none; appearance: none; cursor: pointer; }
.at-tl input::-webkit-slider-runnable-track { height: 100%; background: transparent; }
.at-tl input::-webkit-slider-thumb { -webkit-appearance: none; width: calc(var(--g) * 2); height: 64px; background: transparent; border: 0; }
.at-tl input::-moz-range-track { background: transparent; }
.at-tl input::-moz-range-thumb { width: calc(var(--g) * 2); height: 64px; background: transparent; border: 0; }
.at-tl input:focus-visible { outline: 1px dashed #F3EDE5; outline-offset: 2px; }
.at-tl-read { position: relative; z-index: 1; min-width: 150px; padding: 6px 14px; text-align: right; border-left: 1px solid var(--line); }
.at-tl-read small { display: block; font-weight: 600; font-size: 10px; letter-spacing: 0.3em; text-transform: uppercase; color: var(--dim); }
.at-tl-read output { display: block; font-weight: 700; font-size: 36px; line-height: 1; letter-spacing: 0.06em; font-variant-numeric: tabular-nums; color: #FFFFFF; text-shadow: 0 0 14px rgba(255, 42, 42, 0.8); text-transform: uppercase; }
.at-revving .at-tl-read output { color: #F2C14E; text-shadow: 0 0 14px rgba(242, 193, 78, 0.8); }
@media (max-width: 760px) { .at-tl-scale i.yi em { display: none; }
  .at-tl { grid-template-columns: auto 1fr; gap: 10px 16px; padding: 14px 16px; } .at-tl-rail { grid-column: 1 / -1; grid-row: 2; } .at-tl-read { border: 0; } .at-tl-read output { font-size: 28px; }
  .at-tl-scale i.mj:not(.c) em { display: none; } .at-tl-play span { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); } .at-tl-read { min-width: 0; } .at-tl-read output { font-size: 26px; } }
.sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
.at-tours { margin-bottom: 16px; }
.at-tours .lb { margin: 0 0 8px; font-family: var(--mono); font-size: 12px; }
.at-tours ul { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 6px; }
.at-tours button { display: flex; justify-content: space-between; gap: 10px; width: 100%; padding: 10px 14px; border: 1px solid var(--line); background: rgba(11, 4, 4, 0.82); color: var(--ink); font-family: var(--font); font-weight: 600; font-size: 16px; text-align: left; cursor: pointer; }
.at-tours button:hover, .at-tours button[aria-pressed="true"] { border-color: #F2C14E; color: #FFFFFF; }
.at-tours button span { font-family: var(--mono); font-size: 12px; color: var(--mute); }
.at-tour-h { margin: 0 0 4px; font-weight: 700; font-size: 24px; line-height: 1.1; color: #FFFFFF; }
.at-tour-i { margin: 0 0 12px; font-family: var(--serif); color: var(--mute); }
.at-tour-dots { display: flex; gap: 5px; margin: 14px 0; } .at-tour-dots i { flex: 1; height: 4px; background: var(--line); } .at-tour-dots i.on { background: #F2C14E; }
.at-tour-nav { display: flex; flex-wrap: wrap; gap: 8px; }
.at-tour-nav button { min-height: 42px; padding: 0 14px; border: 1px solid var(--line); background: none; color: var(--ink); font-family: var(--font); font-weight: 600; font-size: 15px; cursor: pointer; }
.at-tour-nav button.next { background: #F2C14E; border-color: #F2C14E; color: #000; }
.at-tour-nav button:disabled { opacity: 0.4; cursor: default; }
.at-view { display: inline-flex; border: 1px solid var(--line); }
.at-view button { min-height: 42px; padding: 0 16px; border: 0; background: none; color: var(--mute); font-family: var(--mono); font-size: 12px; letter-spacing: 0.14em; text-transform: uppercase; cursor: pointer; }
.at-view button[aria-pressed="true"] { background: var(--ink); color: #070404; }
.at-globe.flat { max-width: none; aspect-ratio: 5 / 3; }
.at-page:has(.at-globe.flat) { grid-template-columns: minmax(0, 1.7fr) minmax(0, 0.75fr); }
.at-search { position: relative; flex: 1 1 240px; max-width: 360px; margin-left: auto; }
.at-search input { width: 100%; box-sizing: border-box; padding: 12px 14px; background: #050000; border: 1px solid var(--line); color: #FFFFFF; font-family: var(--font); font-weight: 600; font-size: 15px; letter-spacing: 0.06em; }
.at-search input:focus { outline: none; border-color: var(--red); box-shadow: 0 0 12px rgba(255, 42, 42, 0.4); }
.at-res { position: absolute; z-index: 20; left: 0; right: 0; top: 100%; margin: 4px 0 0; padding: 0; list-style: none; max-height: 340px; overflow: auto; background: #070000; border: 1px solid var(--red); box-shadow: 0 10px 30px rgba(0, 0, 0, 0.8); }
.at-res button { display: flex; gap: 10px; align-items: baseline; width: 100%; padding: 10px 12px; border: 0; border-bottom: 1px solid var(--faint); background: none; color: var(--red); font-family: var(--font); font-weight: 600; font-size: 15px; text-align: left; cursor: pointer; }
.at-res button:hover, .at-res button:focus { background: #1C0303; color: #FFFFFF; outline: none; }
.at-res .at-y { width: 40px; }
.at-res small { margin-left: auto; font-size: 11px; letter-spacing: 0.14em; text-transform: uppercase; color: var(--c); white-space: nowrap; }
.at-res .none { padding: 10px 12px; color: var(--dim); }
.at-fam { list-style: none; margin: 0 0 18px; padding: 0; display: flex; flex-wrap: wrap; gap: 6px 20px; font-weight: 600; font-size: 12px; letter-spacing: 0.14em; text-transform: uppercase; color: var(--dim); }
.at-fam li { display: inline-flex; align-items: center; gap: 8px; }
.at-fam i { width: 10px; height: 9px; background: var(--c); clip-path: polygon(25% 0, 75% 0, 100% 50%, 75% 100%, 25% 100%, 0 50%); }
.at-side2 { display: flex; flex-direction: column; gap: 18px; }
.at-rev[hidden] { display: none; }
.at-rev { position: absolute; inset: 0; z-index: 2; pointer-events: none; display: flex; flex-direction: column; align-items: center; justify-content: space-between; padding: 4% 6%; text-align: center; }
.at-rev-k { margin: 0; font-weight: 700; font-size: 12px; letter-spacing: 0.3em; text-transform: uppercase; color: #F2C14E; background: rgba(0, 0, 0, 0.7); padding: 4px 10px; }
.at-rev-cap { margin: 0; max-width: 30ch; font-weight: 700; font-size: clamp(18px, 2.2vw, 26px); line-height: 1.25; letter-spacing: 0.04em; color: #FFF4E6; text-shadow: 0 0 12px #000, 0 0 4px #000; animation: at-cap 0.9s ease both; }
@keyframes at-cap { from { opacity: 0; transform: translateY(10px); letter-spacing: 0.2em; } to { opacity: 1; transform: none; } }
.at-rev-end { display: none; position: absolute; inset: 0; flex-direction: column; align-items: center; justify-content: center; gap: 10px; background: radial-gradient(closest-side, rgba(0, 0, 0, 0.82), rgba(0, 0, 0, 0.45) 70%, transparent); pointer-events: auto; }
.at-rev.done .at-rev-end { display: flex; animation: at-end 1.4s ease both; }
.at-rev.done .at-rev-cap { display: none; }
@keyframes at-end { from { opacity: 0; transform: scale(0.92); } to { opacity: 1; transform: none; } }
.at-rev-end h2 { margin: 0; font-weight: 700; font-size: clamp(22px, 3.2vw, 44px); line-height: 1.04; letter-spacing: 0.06em; text-transform: uppercase; color: #FFFFFF; text-shadow: 0 0 24px rgba(255, 42, 42, 0.9), 0 0 2px #FF2A2A; }
.at-rev-pre { margin: 0; font-weight: 700; font-size: 13px; letter-spacing: 0.4em; text-transform: uppercase; color: #F2C14E; }
.at-rev-sub { margin: 4px 0 8px; font-weight: 600; font-size: clamp(14px, 1.6vw, 19px); letter-spacing: 0.18em; text-transform: uppercase; color: #FF2A2A; }
.at-rev-btns { display: flex; flex-wrap: wrap; justify-content: center; gap: 12px; margin: 0; }
.at-rev.done .at-rev-k { display: none; }
@media (max-width: 600px) { .at-rev-end { gap: 6px; } .at-rev-end h2 { font-size: 21px; } .at-rev-sub { font-size: 11px; letter-spacing: 0.12em; } .at-rev-pre { font-size: 10px; }
  .at-rev-btns .dk-btn { padding: 8px 14px; font-size: 11px; } .at-rev-k { font-size: 10px; letter-spacing: 0.2em; } .at-rev-cap { font-size: 16px; } }
.at-revving [data-k], .at-revving .at-fam { opacity: 0.3; pointer-events: none; }
.at-zoom { position: absolute; right: 2%; bottom: 4%; z-index: 3; display: flex; flex-direction: column; align-items: center; gap: 4px; }
.at-zoom button { width: 38px; height: 38px; border: 1px solid var(--red); background: rgba(0, 0, 0, 0.8); color: var(--red); font-family: var(--font); font-weight: 700; font-size: 22px; line-height: 1; cursor: pointer; }
.at-zoom button:hover { background: var(--red); color: #000; }
.at-zoom button:disabled { opacity: 0.35; cursor: default; background: rgba(0, 0, 0, 0.8); color: var(--red); }
.at-zoom span { font-weight: 700; font-size: 11px; letter-spacing: 0.1em; color: var(--dim); }
@media (max-width: 900px) { .at-home, .at-page { grid-template-columns: 1fr; } }
"""


def build_atlas_json(authors, byslug, nm):
    d = json.loads((CONTENT / 'atlas.json').read_text(encoding='utf-8'))
    pl = d['places']
    items = []
    for k, rows in (('event', d['events']), ('party', d['parties']), ('war', d.get('wars', []))):
        for y, t, place, lat, lon, desc in rows:
            items.append({'id': f'{k[0]}-{y}-' + re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-')[:40], 'k': k, 'y': y, 't': t, 'p': place, 'lat': lat, 'lon': lon, 'd': desc})
    def strip(h):
        return html.unescape(re.sub(r'<[^>]+>', '', h))
    seen = set()
    for a in authors:
        m = re.search(r'·\s*(.+)$', a['yr'])
        place = m.group(1).split('→')[0].strip() if m else ''
        if place not in pl:
            print(f'  atlas: no place for {a["slug"]} ({place})'); continue
        b = re.search(r'\d{4}', a['yr'])
        tg = a['grp']['title'] if a.get('grp') else a['tg'].title()
        items.append({'id': a['slug'], 'k': 'person', 'y': int(b.group()), 't': a['display'], 'p': m.group(1).strip().title().replace('→', 'to'),
                      'lat': pl[place][0], 'lon': pl[place][1], 'c': colour_of(a['slug'], byslug), 'u': a['url'], 'tg': tg, 'd': strip(a['role'])})
        seen.add(a['slug'])
    for p in (nm['people'] if nm else []):
        if p['slug'] in seen:
            continue
        place = p['place'].split('→')[0].strip()
        if place not in pl:
            print(f'  atlas: no place for {p["slug"]} ({place})'); continue
        y = year0(p['years'].split('—')[0].split('–')[0].strip()) if p.get('years') else 0
        items.append({'id': p['slug'], 'k': 'person', 'y': y, 't': p['name'], 'p': p['place'].replace('→', 'to'),
                      'lat': pl[place][0], 'lon': pl[place][1], 'c': GROUP_C.get(p['grp']['slug'], IVORY), 'u': p['url'], 'tg': p['grp']['title'], 'd': p['role']})
    for name, y, place, lat, lon, tg, c, desc in d.get('people', []):
        items.append({'id': 'x-' + re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-'), 'k': 'person', 'y': y, 't': name, 'p': place,
                      'lat': lat, 'lon': lon, 'c': c, 'tg': tg, 'd': desc})
    (ROOT / 'archive' / 'atlas.json').write_text(json.dumps(items, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    ids = {i['id'] for i in items}
    tours = [dict(t, stops=[x for x in t['stops'] if x in ids]) for t in d.get('tours', [])]
    for t in d.get('tours', []):
        miss = [x for x in t['stops'] if x not in ids]
        if miss:
            print('  atlas tour', t['id'], 'missing', miss)
    (ROOT / 'assets' / 'atlas_tours.json').write_text(json.dumps(tours, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    return items


def build_atlas(items):
    n = {k: sum(1 for i in items if i['k'] == k) for k in ('event', 'war', 'party', 'person')}
    regs = json.loads((ROOT / 'assets' / 'atlas_regions.json').read_text(encoding='utf-8'))
    n['terr'] = len(regs)
    y0 = min(i['y'] for i in items if i['y'] and i['k'] != 'person')
    ymin = max(y0, 1770)
    ymax = 2026 + 44
    fx = lambda y: (y - ymin) / (ymax - ymin)
    fnow = fx(2026)
    ticks = ''.join(f'<i class="{"mj" if y % 50 == 0 else "mn"}{" c" if y % 100 == 0 else ""}" style="--x: {fx(y):.4f}">' + (f'<em>{y}</em>' if y % 50 == 0 else '') + '</i>'
                    for y in range((ymin + 9) // 10 * 10, 2026, 10))
    ticks += f'<i class="now" style="--x: {fnow:.4f}"><em>Today</em></i><i class="yi" style="--x: 1"><em>Year I</em></i>'
    fam = [('#9AD0EC', 'The bourgeois revolutions'), ('#F2C14E', 'USSR and Mongolia'), ('#FF9F43', 'Eastern Bloc'), ('#B48CFF', 'Yugoslavia and Albania'), ('#FF5FA2', 'East Asia'),
           ('#4DA3FF', 'The Americas'), ('#34CFB0', 'Africa, Arabia and South Asia'), ('#F3EDE5', 'Short-lived soviet republics')]
    body = f"""<div class="dk-main">
  <section class="dk-hero">
    <p class="dk-kick" style="color: #F2C14E">{dm('#F2C14E')}II · Atlas{dm('#F2C14E')}</p>
    <h1 class="dk-h1">Atlas</h1>
    <p class="dk-lede">The movement on a globe, from the revolutions of 1776 and 1789 to the states that ruled in its name. There are {n['event']} events on it, {n['party']} parties, {n['person']} people, {n['war']} wars and {n['terr']} territories.</p>
    <p><a class="dk-btn alt" href="/atlas/borders/">New: borders through time →</a></p>
  </section>
  <section class="dk-sec" data-atlas>
    <div class="at-tools">
      <button type="button" class="chip on" data-k="event" aria-pressed="true" style="--k: #F2C14E"><i class="k ev" aria-hidden="true"></i>Events <span>{n['event']}</span></button>
      <button type="button" class="chip on" data-k="war" aria-pressed="true" style="--k: #F3EDE5"><i class="k wa" aria-hidden="true"></i>Wars <span>{n['war']}</span></button>
      <button type="button" class="chip on" data-k="party" aria-pressed="true" style="--k: #34CFB0"><i class="k pa" aria-hidden="true"></i>Parties <span>{n['party']}</span></button>
      <button type="button" class="chip on" data-k="person" aria-pressed="true" style="--k: #FF2A2A"><i class="k pe" aria-hidden="true"></i>People <span>{n['person']}</span></button>
      <button type="button" class="chip on" data-k="terr" aria-pressed="true" style="--k: #FF9F43"><i class="k te" aria-hidden="true"></i>Territories <span>{n['terr']}</span></button>
      <button type="button" class="chip on" data-k="trav" aria-pressed="true" style="--k: #4DA3FF" title="The main places where fourteen of the writers lived (years approximate)"><i class="k jo" aria-hidden="true"></i>Journeys <span>14</span></button>
      <div class="at-view" role="group" aria-label="View"><button type="button" data-view="globe" aria-pressed="true">Globe</button><button type="button" data-view="map" aria-pressed="false">Map</button></div>
      <div class="at-search"><label for="at-q" class="sr">Search the atlas</label><input id="at-q" type="search" placeholder="Search the atlas" autocomplete="off" data-at-search aria-controls="at-res"><ul id="at-res" class="at-res" data-at-results hidden></ul></div>
    </div>
    <div class="at-tl at-year" style="--p: {fnow:.4f}; --f: {fnow:.4f}">
      <button type="button" class="at-tl-play" data-play aria-pressed="false"><i aria-hidden="true">▶</i><span>Play the years</span></button>
      <div class="at-tl-rail">
        <div class="at-tl-bar" aria-hidden="true"><b class="past"></b><b class="fill"></b><b class="fut"></b></div>
        <div class="at-tl-scale" aria-hidden="true">{ticks}</div>
        <div class="at-tl-head" aria-hidden="true"></div>
        <input type="range" min="{ymin}" max="{ymax}" value="2026" step="1" aria-label="Show the movement as it stood in this year, or play on past today">
      </div>
      <div class="at-tl-read"><small>Year</small><output>Today</output></div>
    </div>
    <ul class="at-fam" aria-label="Territory colours">{''.join(f'<li style="--c: {c}"><i aria-hidden="true"></i>{esc(t)}</li>' for c, t in fam)}</ul>
    <div class="at-page">
      <div class="at-globe">
        <div class="at-zoom"><button type="button" data-zoom-in aria-label="Zoom in">+</button><span data-zoom-level aria-live="polite">1.0×</span><button type="button" data-zoom-out aria-label="Zoom out">−</button></div>
        <div class="at-rev" hidden aria-live="polite">
          <div class="at-rev-end">
            <p class="at-rev-pre">Year one</p>
            <h2>The International<br>Proletarian Republic</h2>
            <p class="at-rev-sub">Workers of all countries, unite!</p>
            <p class="at-rev-btns"><button type="button" class="dk-btn" data-rev-again>Watch again</button><button type="button" class="dk-btn alt" data-rev-close>Back to history</button></p>
          </div>
        </div>
      </div>
      <div class="at-side2">
        <div class="at-tours" data-tours><p class="lb">Guided tours</p><ul></ul></div>
        <div class="dk-panel at-panel" style="--c: #F2C14E" aria-live="polite"><p class="lb at-ph">Tap a mark or a territory</p><p>Or choose from the lists below. Drag the globe to turn it; scroll, pinch or use the buttons to zoom. Slide the year, or play it, to watch the territories rise and fall, and keep going past today.</p></div>
      </div>
    </div>
    <div style="margin-top: 56px">
      {sec_head('I', 'Territories', 'The bourgeois republics of 1776 and 1789, then the states and short-lived republics ruled in the movement\'s name. Choose one to see it.', '#FF9F43')}
      <ul class="at-all" data-at-terr style="margin-top: 26px"></ul>
    </div>
    <div style="margin-top: 56px">
      {sec_head('II', 'Events, wars and parties', 'In order of date. Choose one to find it on the globe.', '#F2C14E')}
      <ul class="at-all" data-at-list style="margin-top: 26px"></ul>
    </div>
  </section>
</div>"""
    out = page('Atlas · Technical Invariance Authority',
               'A turning globe of the movement on every continent: events, wars, parties, people and the territories of the revolutions, year by year from 1776, with an imagined world revolution at the end.',
               '/atlas/', body, css=ATLAS_CSS, script=False, active='Atlas', og='/assets/og/atlas.png',
               scripts='<script src="/assets/atlas.js?v=' + _v('assets/atlas.js') + '" defer></script>\\n')
    d = ROOT / 'atlas'
    d.mkdir(exist_ok=True)
    (d / 'index.html').write_text(out, encoding='utf-8')


ENTS = []     # (regex, name, url, kind, colour) for the "In this text" panel, set in main()
ENT_SKIP = {'Smith', 'Owen', 'Madison', 'Bauer', 'Paine', 'Hess', 'Tito', 'Deng', 'Goldman', 'Arras', 'Ales', 'Surrey', 'Rosario', 'Newtown', 'Samos'}


def load_entities(authors, nm):
    """Names to look for in the texts: the people in the archive (by surname, with a few full names),
    and the places on the atlas (each linked to its first mark there)."""
    ents, seen = [], set()
    def add(pat, name, url, kind, c):
        if pat in seen:
            return
        seen.add(pat)
        ents.append((re.compile(r'(?<![\w-])' + pat + r'(?![\w-])'), name, url, kind, c))
    for a in authors:
        last = a['display'].split()[-1]
        c = TEND_C.get(a.get('tendency'), RED) if not a.get('nm') else IVORY
        add(re.escape(last) + ("(?:'s)?" if True else ''), a['display'], a['url'], 'Person', c)
    for p_ in (nm['people'] if nm else []):
        last = p_['name'].split()[-1]
        if last in ENT_SKIP or len(last) < 4:
            add(re.escape(p_['name']), p_['name'], p_['url'], 'Person', GROUP_C.get(p_['grp']['slug'], IVORY))
        else:
            add(re.escape(last), p_['name'], p_['url'], 'Person', GROUP_C.get(p_['grp']['slug'], IVORY))
    atl = json.loads((ROOT / 'archive' / 'atlas.json').read_text(encoding='utf-8'))
    places = {}
    for i in sorted(atl, key=lambda x: x['y']):
        if i['k'] == 'person':
            continue
        for pl in re.split(r'\s+and\s+|,\s*', i['p']):
            pl = pl.strip()
            if re.fullmatch(r"[A-ZÀ-Ž][\w'À-ž.-]+(?: [A-ZÀ-Ž][\w'À-ž.-]+)?", pl) and len(pl) >= 4 and pl not in ENT_SKIP and pl not in places:
                places[pl] = '/atlas/#' + i['id']
    for pl, u in places.items():
        add(re.escape(pl), pl, u, 'Place', '#F2C14E')
    return ents


def entity_panel(body_html):
    """Count the people and places a text names, paragraph by paragraph, and list them with links and a jump button."""
    if not ENTS:
        return '', ''
    hits = {}
    for m in re.finditer(r'<(p|h2|h3|blockquote|div|li)\b[^>]*\bid="(p\d+)"[^>]*>(.*?)</\1>', body_html, re.S):
        t = html.unescape(re.sub(r'<[^>]+>', ' ', m.group(3)))
        for i, (rx, name, url, kind, c) in enumerate(ENTS):
            n = len(rx.findall(t))
            if n:
                h = hits.setdefault(i, [0, []])
                h[0] += n
                if len(h[1]) < 200:
                    h[1].append(m.group(2))
    if not hits:
        return '', ''
    def block(kind, k):
        rows = sorted((i for i in hits if ENTS[i][3] == kind), key=lambda i: -hits[i][0])[:k]
        if not rows:
            return ''
        li = ''.join(f'<li style="--c: {ENTS[i][4]}"><a href="{ENTS[i][2]}">{esc(ENTS[i][1])}</a><button type="button" class="ent-j" data-at="{" ".join(hits[i][1])}" '
                     f'aria-label="Find {attr(ENTS[i][1])} in the text">{hits[i][0]}</button></li>' for i in rows)
        return f'<p class="ent-k">{"People" if kind == "Person" else "Places"}</p><ul>{li}</ul>'
    inner = block('Person', 14) + block('Place', 10)
    side = f'<nav class="ent" aria-label="In this text"><p class="lb">{dm()}In this text</p>{inner}<p class="ent-n">Tap a number to step through the passages.</p></nav>'
    mob = f'<details class="toc-m ent-m"><summary>In this text</summary><div class="ent">{inner}</div></details>'
    return side, mob


NEWS = ['']   # a banner across the top of every page, set in main()


def news_banner(works):
    """From New Year's Day 2027, once the scheduled task has published them, a banner for Capital II and III and the Origin.
    It hides itself after 15 February 2027, and a reader can close it."""
    ids = ['marx-1885-capital-2', 'marx-1894-capital-3', 'engels-1884-origin-family']
    up = [works[i] for i in ids if i in works and works[i]['kind'] == 'hosted']
    if not up:
        return ''
    links = ' · '.join(f'<a href="{w["path"]}">{esc(w["title"])}</a>' for w in up)
    if any(i.startswith('marx-engels-mecw-') and w['kind'] == 'hosted' for i, w in works.items()):
        links += ' · <a href="/archive/collections/collected-works/">the Collected Works of Marx and Engels, all fifty volumes</a>'
    links += '. And every theme is open now, from Sputnik to Full Communism: <a href="#do-settings" data-settings>try them under Display</a>'
    lead = 'Capital is now complete here' if any('capital' in w['id'] for w in up) else 'New in the archive'
    return (f'<aside class="dk-news" data-news-until="2027-02-15" hidden><span class="k">New in the archive</span>'
            f'<b>{lead}.</b> <span>Free to read, hear and download: {links}.</span>'
            '<button type="button" aria-label="Close">×</button></aside>')


def main():
    authors, byslug, works, cols = load()
    NEWS[0] = news_banner(works)
    # clear old generated output so removed works disappear
    for a in authors:
        shutil.rmtree(ROOT / 'archive' / a['slug'], ignore_errors=True)
    shutil.rmtree(ROOT / 'archive' / 'collections', ignore_errors=True)
    shutil.rmtree(ROOT / 'archive' / 'non-marxists', ignore_errors=True)
    shutil.rmtree(ROOT / 'archive' / 'text', ignore_errors=True)
    for a in authors:
        a['bib'] = load_bibliography(a, byslug)
    ws = wk_load()
    wk_ids = {w['id'] for w in ws}
    for w in works.values():
        if w.get('de') and w['de'] not in wk_ids:
            print(f'  warning: {w["id"]}: no German text {w["de"]}')
            del w['de']
    for a in authors:
        a['wk'] = sum(1 for w in ws if a['slug'] in w['authors']) if a['slug'] in ('marx', 'engels') else 0
    marxist_slugs = set(byslug)
    nm = nm_load(byslug)
    (ROOT / 'archive').mkdir(exist_ok=True)
    build_atlas_json(authors, byslug, nm)   # written first: the entity list, the home page and search all read it
    ENTS[:] = load_entities(authors, nm)
    if nm:
        taken = marxist_slugs | {'werke', 'text', 'collections', 'non-marxists', 'img', 'onthisday'}
        clash = [p['slug'] for p in nm['people'] if p['slug'] in taken]
        assert not clash, f'non-Marxist slugs clash with archive folders: {clash}'
        for p in nm['people']:
            shutil.rmtree(ROOT / 'archive' / p['slug'], ignore_errors=True)
        nm_file_dossiers(nm, authors)
    total = 0
    for a in authors:
        for w in a['works']:
            if w['kind'] == 'hosted':
                n = build_reader(a, w, byslug, authors)
                total += n
                print(f'  text  {w["path"]:<58} {n:>8,} words')
    n_nm, nm_words = build_nm(nm, byslug)
    print(f'  non-marxists: {n_nm} files, {nm_words:,} words of full text')
    marx = [a for a in authors if not a.get('nm')]
    for i, a in enumerate(marx):
        a['num'] = f'{i + 1:02d}'      # the Index of Marxists is numbered without the dossiers filed elsewhere
    for i, a in enumerate(marx):
        build_author(a, marx[i - 1], marx[(i + 1) % len(marx)], byslug, cols)
    ring = nm['people'] if nm else []
    for a in authors:
        if a.get('nm'):
            k = next(i for i, p in enumerate(ring) if p.get('author') is a)
            build_author(a, ring[k - 1], ring[(k + 1) % len(ring)], byslug, cols)
    for a in authors:
        build_complete_works(a, byslug)
    for c in cols:
        if c.get('url', '').startswith('/'):
            build_collection(c, byslug, cols)
    build_index(authors, byslug, works, cols, nm)
    _atlas_items = build_atlas_json(authors, byslug, nm)
    import datetime
    (ROOT / 'archive' / '_build.js').write_text('export const BUILT = ' + json.dumps({
        'at': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'commit': os.environ.get('WORKERS_CI_COMMIT_SHA', ''), 'by': 'cloudflare' if os.environ.get('WORKERS_CI') else 'local'}) + ';\n', encoding='utf-8')
    build_atlas(_atlas_items)
    import spectre
    spectre.build(_atlas_items, authors, byslug, nm)
    build_home(authors, works, cols, nm)
    redirect_stub('/watch/', '/dispatches/#video', 'Watch')
    build_dispatches()
    build_about(byslug)
    build_app()
    build_analysis(); build_lab()
    build_404()
    build_plates()
    (ROOT / 'assets' / 'plates' / 'map.json').write_text(json.dumps({'paths': sheet.HERO_MAP, 'plates': {k: [n, t] for k, (n, t, _) in sheet._PC.items()}},
                                                                 ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    build_shop()
    print(f'  on this day: {build_onthisday(authors, byslug):,} dated items')
    build_catalogue_json(authors, byslug, works, cols, nm)
    nb = build_bibliography_json(authors)
    print(f'  complete works: {nb:,} items ' + ', '.join(f"{a['slug']} {len(a['bib']):,}" for a in authors))
    nw = build_werke(ws, byslug, works)
    print(f'  german originals: {nw:,} texts')
    print(f'  daily readings from {build_daily(works, byslug)} texts')
    print(f'  timeline: {build_timeline_page(works, byslug, nm)} years')
    print(f'  compare pages: {build_compare(works, byslug)}')
    print(f'  feed: {build_feed(works, byslug, nm)} items')
    build_make()
    print(f'  whose line: {build_whoseline(works, byslug)} writers')
    print(f'  quizzes: {build_quizzes(works, byslug, nm)} texts')
    redirect_stub('/archive/network/', '/spectre/', 'Influence map')
    for g, t in [('red-moon', 'Red Moon Terminal'), ('all-power', 'All Power')]:   # retired games
        redirect_stub(f'/arcade/{g}/', '/lab/', t)   # Spectre holds every link the old map had
    print('  word trends: %d texts, %d words' % build_trends(works, byslug))
    print(f'  calendar: {build_calendar()} days')
    build_embed()
    print(f'  where would you stand: {build_stand(works, byslug)} questions')
    build_title_index(works, byslug)
    build_calculators(); build_safety(); build_press_share(); build_plan(); build_galaxy_page(); build_drone_page(); build_cybersyn_page(); build_borders_page(); build_spectre_pages(); add_theory_boxes()
    print(f'  share list: {build_share_list(works, nm)} texts; uprisings: {build_uprisings()}')
    print(f'  search index: {build_search_index(authors, works, nm)} entries')
    n = build_sitemap(authors, works, cols, ws, nm)
    nh = sum(1 for w in works.values() if w['kind'] == 'hosted')
    print(f'{len(authors)} authors, {len(works)} works ({nh} full texts, {total:,} words), '
          f'{sum(1 for c in cols if c.get("url", "").startswith("/"))} collection pages, {n} sitemap URLs')


if __name__ == '__main__':
    main()
    import build_futures
    build_futures.build()
    import build_models
    build_models.build()
    import build_circle
    build_circle.build()
    import build_privacy
    build_privacy.build(sys.modules['__main__'])
    build_privacy.build_drift(sys.modules['__main__'])
    build_privacy.build_prints(sys.modules['__main__'])
    import scrub_page
    scrub_page.build(sys.modules['__main__'])
    import og_cards   # every page that still has the generic preview gets its own card
    og_cards.build()
    # the sitemap again, now that every page exists: add the pages built outside the archive (Futures, Models, tools)
    sm = ROOT / 'sitemap.xml'; have = set(re.findall(r'<loc>[^<]*?(/[^<]*)</loc>', sm.read_text(encoding='utf-8').replace(SITE, '')))
    skip = ('/proto/', '/embed/', '/arcade/', '/archive/', '/toolkit/', '/experiments/', '/strike/', '/unpaid/', '/labour/', '/watch/')
    extra = sorted('/' + str(p.parent.relative_to(ROOT)).replace(chr(92), '/') + '/' for p in ROOT.glob('*/**/index.html')
                   if not p.relative_to(ROOT).parts[0].startswith(('.', 'node_modules', 'tools', 'assets', 'content', 'librarian/data')))
    extra = [u for u in extra if u not in have and not u.startswith(skip)] + [u for u in ('/experiments/cybersyn/', '/experiments/drone/', '/archive/network/', '/archive/trends/', '/archive/all/', '/archive/non-marxists/') if u not in have]
    if extra:
        sm.write_text(sm.read_text(encoding='utf-8').replace('</urlset>', ''.join(f'  <url><loc>{SITE}{u}</loc></url>\n' for u in extra) + '</urlset>'), encoding='utf-8')
        print('sitemap: added', len(extra), 'pages')
    import build_librarian   # the librarian reads the finished reader pages, so it comes last
    build_librarian.main()
    build_librarian.build_page()
