"""Atlas: borders through time. For each tracked polity and each snapshot year: its territory (the state itself,
its colonies and dependencies, lands it occupied, client states), its area, and what it gained and lost since the
previous snapshot, and from or to whom.

Source: historical-basemaps by André Ourednik and contributors (GPL-3.0), https://github.com/aourednik/historical-basemaps
Its author describes it as approximate and a work in progress. A few well-known errors are corrected below (CORRECTIONS),
and the page lists them. The outputs in assets/borders/ are derived from it and are GPL-3.0 too.

Run:  python3 tools/build_borders.py /path/to/historical-basemaps/geojson
"""
import json, math, re, sys
from pathlib import Path
import numpy as np
from matplotlib.path import Path as MPath

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets' / 'borders'
YEARS = [1700, 1715, 1783, 1800, 1815, 1880, 1900, 1914, 1920, 1930, 1938, 1945, 1960, 1994, 2010]
CELL = 0.25   # degrees, for areas and gains

# fixes to the source, (year, NAME) -> new SUBJECTO (who really held it that year)
CORRECTIONS = {
    (1800, 'Austrian Netherlands'): ('France', 'Belgium was annexed by France in 1795; the source still shows it as Austrian in 1800.'),
    (1960, 'Tibet'): ('China', 'Tibet was taken into the People\'s Republic of China in 1950–51; the source shows it as separate in 1960.'),
    (1960, 'Algeria'): ('France', 'Algeria was still ruled by France in 1960 and won independence in 1962; the source shows it as independent.'),
    (1938, 'Cambodia'): ('France', 'Cambodia was French in 1938; Japan only occupied French Indochina in 1940–41.'),
    (1938, 'Cochin China'): ('France', 'Cochin China was French in 1938; Japan only occupied French Indochina in 1940–41.'),
}
CORRECTIONS.update({
    (1783, 'Quebec'): ('United Kingdom', 'Quebec was British from 1763; the source shows it as French in 1783 and 1800.'),
    (1800, 'Quebec'): ('United Kingdom', 'Quebec was British from 1763; the source shows it as French in 1783 and 1800.'),
})
# lands under French rule that the source shows as independent in some years (dates of French rule in brackets)
FRENCH = {'Algeria': (1830, 1962), 'Tunisia': (1881, 1956), 'Morocco': (1912, 1956), 'Annam': (1883, 1945), 'Cochin China': (1862, 1945), 'Laos': (1893, 1953),
          'Madagascar': (1896, 1960), 'Senegal': (1854, 1960), 'Ivory Coast': (1893, 1960), 'Dahomey': (1894, 1960), 'Gabon': (1886, 1960),
          'Burkina Faso': (1896, 1960), 'Central African Republic': (1903, 1960), 'Cameroon': (1916, 1960)}
FRENCH_FIX = {(1900, 'Algeria'), (1920, 'Algeria'), (1930, 'Algeria'), (1900, 'Tunisia'), (1914, 'Tunisia'), (1920, 'Tunisia'), (1930, 'Tunisia'), (1938, 'Tunisia'),
              (1914, 'Morocco'), (1920, 'Morocco'), (1930, 'Morocco'), (1920, 'Annam'), (1930, 'Annam'), (1920, 'Cochin China'), (1930, 'Cochin China'), (1938, 'Laos'),
              (1900, 'Madagascar'), (1900, 'Senegal'), (1900, 'Ivory Coast'), (1900, 'Dahomey'), (1900, 'Gabon'),
              (1945, 'Burkina Faso'), (1945, 'Central African Republic'), (1945, 'Gabon'), (1945, 'Cameroon')}
for (y, n) in FRENCH_FIX:
    a, b = FRENCH[n]; assert a <= y < b, (y, n)
    CORRECTIONS[(y, n)] = ('France', f'{n} was under French rule ({a}–{b}); the source shows it as independent in {y}.')
CORRECTIONS[(1945, 'Benin')] = ('France', 'Benin (then Dahomey) was under French rule (1894–1960); the source shows it as independent in 1945.')
# lands under British rule that the source leaves as independent: (first year, year it ended). The four big dominions count until the Statute of Westminster, 1931.
BRITISH = {'Canada': (1763, 1931), 'Australia': (1788, 1931), 'New Zealand': (1840, 1931), 'Māori': (1840, 1931), 'South Africa': (1910, 1931), 'Union of South Africa': (1910, 1931), 'Cape Colony': (1806, 1910), 'Natal': (1843, 1910),
           'Griqualand West': (1873, 1910), 'Zululand': (1887, 1910), 'Dominion of Newfoundland': (1713, 1949), "Rupert's Land": (1670, 1870), 'India': (1858, 1947), 'Pakistan': (1858, 1947), 'Bangladesh': (1858, 1947), 'Burma': (1886, 1948), 'Ceylon': (1815, 1948), 'Sri Lanka': (1815, 1948),
           'Malaya': (1874, 1957), 'Malaysia': (1874, 1957), 'Brunei': (1888, 1984), 'Hong Kong': (1842, 1997), 'Fiji': (1874, 1970), 'Tonga': (1900, 1970), 'Malta': (1814, 1964), 'Cyprus': (1878, 1960), 'Israel': (1920, 1948), 'Jordan': (1920, 1946),
           'Kuwait': (1899, 1961), 'Qatar': (1916, 1971), 'Trucial Oman': (1892, 1971), 'United Arab Emirates': (1892, 1971), 'Egypt': (1882, 1922), 'Sudan': (1899, 1956), 'Kenya': (1895, 1963), 'Uganda': (1894, 1962), 'Buganda': (1894, 1962),
           'Bunyoro': (1896, 1962), 'Tanzania, United Republic of': (1919, 1961), 'Sultanate of Zanzibar': (1890, 1961), 'Malawi': (1891, 1964), 'Zambia': (1890, 1964), 'Barotse': (1890, 1964), 'Lozi': (1890, 1964), 'Zimbabwe': (1890, 1965), 'Shona': (1890, 1965),
           'Ndebele': (1894, 1965), 'Botswana': (1885, 1966), 'Ngwato': (1885, 1966), 'Lesotho': (1868, 1966), 'Basutoland': (1868, 1966), 'Swaziland': (1903, 1968), 'Nigeria': (1900, 1960), 'Lagos': (1861, 1960), 'Calabar': (1884, 1960), 'Ibadan': (1893, 1960),
           'Oyo': (1893, 1960), 'Ghana': (1874, 1957), 'Accra': (1874, 1957), 'Sierra Leone': (1808, 1961), 'Gambia': (1821, 1965), 'Gambia, The': (1821, 1965), 'Guyana': (1814, 1966), 'Belize': (1862, 1981), 'Jamaica': (1655, 1962), 'Trinidad': (1802, 1962),
           'Bahamas': (1718, 1973), 'Barbados': (1627, 1966), 'Antigua and Barbuda': (1632, 1981), 'Dominica': (1763, 1978), 'Grenada': (1763, 1974), 'Saint Lucia': (1814, 1979), 'Saint Vincent and the Grenadines': (1763, 1979)}
for n, (a, b) in BRITISH.items():
    for y in YEARS:
        if a <= y < b: CORRECTIONS.setdefault((y, n), ('United Kingdom', f'{n} was under British rule ({a}–{b}); the source shows it as independent in {y}.'))
CORRECTIONS[(1945, 'Egypt')] = ('', 'Egypt was formally independent from 1922, though British troops stayed until 1956; the source shows it as British in 1945.')
# names the source gets wrong: (year, NAME) -> (new NAME, new SUBJECTO, note or None)
RENAMES = {
    (1930, 'White Russia'): ('USSR', 'USSR', 'The source labels the whole Soviet Union "White Russia" in 1930.'),
    (1930, 'Far Eastern SSR'): ('USSR', 'USSR', 'The Far Eastern Republic joined Soviet Russia in 1922; the source still shows it as separate in 1930.'),
    (1700, 'Tsardom of Muscovy'): ('Russian Empire', 'Russian Empire', None),
    (1715, 'Tsardom of Muscovy'): ('Russian Empire', 'Russian Empire', None),
}
SPLITS = {(1960, 'Vietnam'): (17.0, 'North Vietnam', 'South Vietnam', 'Vietnam was divided at the 17th parallel in 1954; the source shows one country in 1960.')}

CORE, DEP, OCC, CLIENT = 1, 2, 3, 4
ROLE_NAMES = {CORE: 'The state itself', DEP: 'Colonies and dependencies', OCC: 'Occupied', CLIENT: 'Client and allied states'}

def rx(s): return re.compile(s)
# Each polity: who it is in each era, and how to recognise its land. match(name, subj, year) -> role or None
def m_russia(n, s, y):
    if n in ('White Russia', 'South Russia'): return None          # the White armies' territories in the civil war
    if n in ('Germany (Soviet)', 'Korea (USSR)'): return OCC
    if n in ('Russian Empire', 'USSR', 'Russia'): return CORE
    if s in ('Russian Empire', 'Russia', 'USSR'): return CORE if y >= 1920 else DEP
    return None
def m_china(n, s, y):
    if n in ('Manchu Empire', 'Qing Empire', 'China', 'Chinese Warlords', 'Chinese warlords') or s == 'China': return CORE
    return None
def m_france(n, s, y):
    if n == 'Germany (France)': return OCC
    if n == 'France': return CORE
    if s == 'France' and n == 'Austrian Netherlands': return CORE   # annexed (see CORRECTIONS)
    if y == 1800 and n in ('Batavian Republic', 'Helvetic Republic'): return CLIENT
    if s == 'France' or re.search(r'\(France\)|\(FR\)|^French ', n) or re.search(r'\(France\)|^French ', s): return DEP
    return None
def m_usa(n, s, y):
    if n in ('Germany (USA)', 'Japan (USA)', 'Korea (USA)'): return OCC
    if n in ('United States', 'United States of America'): return CORE
    if s in ('USA', 'United States', 'United States of America', 'United States Virgin Islands'): return DEP
    return None
UKS = {'United Kingdom', 'UK', 'United Kingdom of Great Britain and Ireland', 'Great Britain', 'England', 'British East India Company'}
def m_britain(n, s, y):
    if n == 'Germany (UK)': return OCC
    if n in ('United Kingdom', 'United Kingdom of Great Britain and Ireland', 'England', 'Great Britain'): return CORE
    if s in UKS or re.search(r'\((UK|GB)\)|^British ', n) or re.search(r'^British ', s): return DEP
    return None
def m_germany(n, s, y):
    if n in ('Germany (France)', 'Germany (USA)', 'Germany (UK)', 'Germany (Soviet)'): return OCC
    if n in ('Prussia', 'Brandenburg', 'Germany', 'German Empire', 'East Prussia', 'West Germany', 'East Germany'): return CORE
    if s in ('German Empire', 'Germany', 'Prussia'): return DEP
    return None
def m_japan(n, s, y):
    if n == 'Japan (USA)': return OCC
    if n in ('Japan', 'Imperial Japan', 'Empire of Japan'): return CORE
    if s in ('Empire of Japan', 'Imperial Japan'): return DEP
    return None
def m_ottoman(n, s, y):
    if n in ('Ottoman Empire', 'Ottoman Sultanate', 'Turkey', 'Republic of Turkey'): return CORE
    if s in ('Ottoman Empire', 'Ottoman Sultanate'): return DEP
    return None
def m_yugo(n, s, y): return CORE if n == 'Yugoslavia' else None

SOC = {1920: {'USSR'}, 1930: {'USSR', 'Mongolia'}, 1938: {'USSR', 'Mongolia'}, 1945: {'USSR', 'Mongolia', 'Yugoslavia', 'Albania'},
       1960: {'USSR', 'Mongolia', 'China', "Korea, Democratic People's Republic of", 'North Vietnam', 'East Germany', 'Poland', 'Czechoslovakia', 'Hungary', 'Romania', 'Bulgaria', 'Albania', 'Yugoslavia', 'Cuba'},
       1994: {'China', "Korea, Democratic People's Republic of", 'Vietnam', 'Laos', 'Cuba'}, 2010: {'China', "Korea, Democratic People's Republic of", 'Vietnam', 'Laos', 'Cuba'}}
def m_soc(n, s, y):
    mem = SOC.get(y, set())
    if not mem: return None
    if n in ('Germany (Soviet)', 'Korea (USSR)'): return OCC
    if n in mem or s in mem: return CORE
    return None

POLITIES = [
    ('russia', 'Russia and the USSR', m_russia, {1700: 'Tsardom of Russia', 1783: 'Russian Empire', 1920: 'Soviet Russia', 1930: 'USSR', 1994: 'Russian Federation'}, [20, 30, 180, 78]),
    ('china', 'China', m_china, {1700: 'Qing Empire', 1914: 'Republic of China', 1920: 'Republic of China (warlord era)', 1945: 'Republic of China', 1960: 'People\'s Republic of China'}, [65, 10, 140, 56]),
    ('france', 'France, from the Revolution', m_france, {1700: 'Kingdom of France', 1800: 'French Republic (the Consulate)', 1815: 'Kingdom of France (restored)', 1880: 'Third Republic', 1945: 'Provisional Government', 1960: 'Fifth Republic'}, [-12, 35, 20, 58]),
    ('socialist', 'The socialist states', m_soc, {1920: 'Soviet Russia', 1930: 'USSR and Mongolia', 1945: 'The USSR and its allies', 1960: 'The socialist camp', 1994: 'The remaining socialist states'}, [-100, -10, 180, 78]),
    ('usa', 'The United States', m_usa, {1783: 'United States', 1945: 'United States and its occupation zones', 1960: 'United States'}, [-170, 10, -50, 72]),
    ('britain', 'The British Empire', m_britain, {1700: 'Kingdom of England', 1715: 'Great Britain', 1815: 'United Kingdom', 1960: 'United Kingdom'}, [-180, -50, 180, 75]),
    ('germany', 'Germany', m_germany, {1700: 'Kingdom of Prussia', 1880: 'German Empire', 1920: 'Weimar Republic', 1938: 'Nazi Germany', 1945: 'Germany under Allied occupation', 1960: 'East and West Germany', 1994: 'Federal Republic of Germany'}, [-5, 40, 30, 60]),
    ('japan', 'Japan', m_japan, {1783: 'Tokugawa Japan', 1880: 'Empire of Japan', 1945: 'Japan under US occupation', 1960: 'Japan'}, [110, 15, 160, 55]),
    ('ottoman', 'The Ottoman Empire and Turkey', m_ottoman, {1700: 'Ottoman Empire', 1930: 'Republic of Turkey'}, [-10, 10, 60, 50]),
    ('yugoslavia', 'Yugoslavia', m_yugo, {1920: 'Kingdom of Serbs, Croats and Slovenes', 1938: 'Kingdom of Yugoslavia', 1945: 'Yugoslavia', 1960: 'Socialist Federal Republic of Yugoslavia'}, [10, 38, 26, 48]),
]

def label_for(eras, y):
    best = None
    for k in sorted(eras):
        if k <= y: best = eras[k]
    return best

# ---------------------------------------------------------------- geometry helpers
def rings_of(geom):
    if not geom: return []
    if geom['type'] == 'Polygon': return [geom['coordinates']]
    if geom['type'] == 'MultiPolygon': return geom['coordinates']
    return []

def dp(pts, tol):   # Douglas-Peucker, iterative
    if len(pts) < 5: return pts
    keep = np.zeros(len(pts), bool); keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    P = np.asarray(pts, float)
    while stack:
        a, b = stack.pop()
        if b <= a + 1: continue
        seg = P[b] - P[a]; L = np.hypot(*seg)
        q = P[a + 1:b] - P[a]
        d = np.abs(seg[0] * q[:, 1] - seg[1] * q[:, 0]) / L if L > 0 else np.hypot(q[:, 0], q[:, 1])
        i = int(np.argmax(d))
        if d[i] > tol: keep[a + 1 + i] = True; stack += [(a, a + 1 + i), (a + 1 + i, b)]
    return [pts[i] for i in range(len(pts)) if keep[i]]

def ring_area_deg(r):
    a = np.asarray(r, float); return 0.5 * abs(np.sum(a[:, 0] * np.roll(a[:, 1], -1) - np.roll(a[:, 0], -1) * a[:, 1]))

def clip_half(ring, lat, keep_north):
    """Sutherland-Hodgman clip of one ring against a parallel."""
    out = []; n = len(ring)
    inside = (lambda p: p[1] >= lat) if keep_north else (lambda p: p[1] < lat)
    for i in range(n):
        cur, prev = ring[i], ring[i - 1]
        ci, pi = inside(cur), inside(prev)
        if ci != pi:
            t = (lat - prev[1]) / (cur[1] - prev[1]); out.append([prev[0] + t * (cur[0] - prev[0]), lat])
        if ci: out.append(cur)
    return out if len(out) >= 4 else None

def load_year(src, y):
    g = json.loads((Path(src) / f'world_{y}.geojson').read_text())
    feats, notes = [], []
    for f in g['features']:
        p = f['properties']; n = (p.get('NAME') or '').strip(); s = (p.get('SUBJECTO') or '').strip()
        polys = rings_of(f.get('geometry'))
        if not polys: continue
        if (y, n) in RENAMES:
            n, s, why = RENAMES[(y, n)]
            if why: notes.append(why)
        if (y, n) in CORRECTIONS and not (CORRECTIONS[(y, n)][0] == 'United Kingdom' and (s in UKS or s.startswith('British '))): s = CORRECTIONS[(y, n)][0]; notes.append(CORRECTIONS[(y, n)][1])
        if (y, n) in SPLITS:
            lat, north, south, why = SPLITS[(y, n)]; notes.append(why)
            for nm, kn in ((north, True), (south, False)):
                pp = []
                for poly in polys:
                    c = clip_half(poly[0], lat, kn)
                    if c: pp.append([c])
                feats.append({'name': nm, 'subj': nm, 'polys': pp})
            continue
        feats.append({'name': n or s or '?', 'subj': s, 'polys': polys})
    return feats, notes

def raster(feats):
    """Which feature covers each 0.25° cell centre (-1 for none)."""
    W, H = int(360 / CELL), int(180 / CELL)
    xs = -180 + CELL / 2 + np.arange(W) * CELL; ys = 90 - CELL / 2 - np.arange(H) * CELL
    own = np.full((H, W), -1, np.int32)
    for fi, f in enumerate(feats):
        for poly in f['polys']:
            outer = np.asarray(poly[0], float)
            if len(outer) < 3: continue
            x0, y0 = outer.min(0); x1, y1 = outer.max(0)
            ci = np.where((xs >= x0) & (xs <= x1))[0]; ri = np.where((ys >= y0) & (ys <= y1))[0]
            if not len(ci) or not len(ri): continue
            X, Y = np.meshgrid(xs[ci], ys[ri]); pts = np.column_stack([X.ravel(), Y.ravel()])
            inside = MPath(outer).contains_points(pts)
            for hole in poly[1:]:
                if len(hole) >= 3: inside &= ~MPath(np.asarray(hole, float)).contains_points(pts)
            if not inside.any(): continue
            sub = own[np.ix_(ri, ci)].ravel(); sub[inside & (sub < 0)] = fi
            own[np.ix_(ri, ci)] = sub.reshape(len(ri), len(ci))
    cellkm2 = (111.32 * CELL) ** 2 * np.cos(np.radians(ys))[:, None] * np.ones((1, W))
    return own, cellkm2

def main(src):
    OUT.mkdir(parents=True, exist_ok=True)
    years = {}
    allnotes = {}
    for y in YEARS:
        feats, notes = load_year(src, y)
        own, km2 = raster(feats)
        allnotes[y] = notes
        years[y] = (feats, own, km2)
    # which cells each polity controlled each year, to flag features newly gained or just lost
    ctrlmap = {}
    for key, _, match, _, _ in POLITIES:
        for y in YEARS:
            feats, own, km2 = years[y]
            fr = np.array([match(f['name'], f['subj'], y) or 0 for f in feats] + [0], np.int8)
            r = fr[own]; ctrlmap[(key, y)] = (r == CORE) | (r == DEP) | (r == OCC)
    for yi, y in enumerate(YEARS):
        feats, own, km2 = years[y]
        py = YEARS[yi - 1] if yi else None
        # the map file: every feature, simplified, with its role for each polity
        out = []
        for fi, f in enumerate(feats):
            roles, news = {}, {}
            cells = own == fi
            for key, _, match, _, _ in POLITIES:
                r = match(f['name'], f['subj'], y)
                if r: roles[key] = r
                if py is not None and cells.any():
                    now_, before = ctrlmap[(key, y)][cells].mean(), ctrlmap[(key, py)][cells].mean()
                    if r and before < 0.5 and now_ >= 0.5: news[key] = 1          # newly gained since the last snapshot
                    elif not r and before >= 0.5: news[key] = -1                   # held at the last snapshot, lost since
            polys = []
            for poly in f['polys']:
                rs = []
                for ri, ring in enumerate(poly):
                    if len(ring) < 4: continue
                    if ri == 0 and ring_area_deg(ring) < 0.02: break      # drop specks
                    if ri > 0 and ring_area_deg(ring) < 0.05: continue
                    r2 = dp([[float(a), float(b)] for a, b in [pt[:2] for pt in ring]], 0.04)
                    if len(r2) >= 4: rs.append([v for pt in r2 for v in (round(pt[0] * 100), round(pt[1] * 100))])
                if rs: polys.append(rs)
            if polys: out.append({'n': f['name'], 's': f['subj'] if f['subj'] != f['name'] else '', 'r': roles, 'g': news, 'p': polys})
        (OUT / f'world-{y}.json').write_text(json.dumps({'year': y, 'f': out}, separators=(',', ':'), ensure_ascii=False))
        print(y, len(out), 'features', round((OUT / f'world-{y}.json').stat().st_size / 1024), 'KB')
    # areas, gains and losses
    allnotes = {y: list(dict.fromkeys(n)) for y, n in allnotes.items()}
    summary = {'years': YEARS, 'roles': ROLE_NAMES, 'cell': CELL, 'polities': [], 'corrections': {str(y): n for y, n in allnotes.items() if n},
               'source': 'historical-basemaps by André Ourednik and contributors (GPL-3.0)'}
    for key, title, match, eras, view in POLITIES:
        rec = {'key': key, 'title': title, 'view': view, 'years': {}}
        prev = None
        for y in YEARS:
            feats, own, km2 = years[y]
            frole = np.array([match(f['name'], f['subj'], y) or 0 for f in feats] + [0], np.int8)
            role = frole[own]                                   # own == -1 picks the trailing 0
            ctrl = (role == CORE) | (role == DEP) | (role == OCC)
            a = {r: float(km2[role == r].sum()) for r in (CORE, DEP, OCC, CLIENT)}
            if not ctrl.any() and not (role == CLIENT).any():
                rec['years'][str(y)] = None; prev = None; continue
            e = {'label': label_for(eras, y), 'core': round(a[CORE]), 'dep': round(a[DEP]), 'occ': round(a[OCC]), 'client': round(a[CLIENT])}
            if prev is not None:
                py, pctrl, pfeats, pown = prev
                def grouped(mask, F, O):
                    d = {}
                    idx = O[mask]; ar = km2[mask]
                    for fi in np.unique(idx):
                        nm = 'unclaimed land or sea' if fi < 0 else (F[fi]['subj'] if F[fi]['subj'] and F[fi]['subj'] not in ('',) else F[fi]['name'])
                        if nm in ('?', '') or not nm.strip(): nm = 'land the source leaves unnamed'
                        d[nm] = d.get(nm, 0) + float(ar[idx == fi].sum())
                    return sorted([[k, round(v)] for k, v in d.items() if v >= 20000], key=lambda t: -t[1])[:8]
                # ignore cells that are sea or unmapped in either snapshot: they are coastline mismatch, not territory
                land = (own >= 0) & (pown >= 0)
                gained = ctrl & ~pctrl & land; lost = pctrl & ~ctrl & land
                e['since'] = py
                e['gained'] = round(float(km2[gained].sum())); e['lost'] = round(float(km2[lost].sum()))
                e['from'] = grouped(gained, pfeats, pown)           # who held the gains before
                e['to'] = grouped(lost, feats, own)                 # who holds the losses now
            rec['years'][str(y)] = e
            prev = (y, ctrl, feats, own)
        summary['polities'].append(rec)
        print(key, {y: (v['core'] + v['dep'] + v['occ']) // 1000 if v else None for y, v in rec['years'].items()})
    (OUT / 'polities.json').write_text(json.dumps(summary, separators=(',', ':'), ensure_ascii=False))
    (OUT / 'LICENSE.txt').write_text('The files in this folder are derived from historical-basemaps by André Ourednik and contributors,\n'
                                     'https://github.com/aourednik/historical-basemaps, licensed under the GNU General Public License v3.0.\n'
                                     'They are simplified, a few errors are corrected (see tools/build_borders.py), and they are released under the same licence.\n'
                                     'Full licence text: https://www.gnu.org/licenses/gpl-3.0.txt\n')

if __name__ == '__main__':
    main(sys.argv[1])
