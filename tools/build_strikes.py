"""The class struggle monitor: strikes, union density and the wage share.

Sources (all fetched from public GitHub mirrors; see the page for credits):
  BLS annual series of major work stoppages, 1947-2021: newfi3slob/work-stoppages (data-analysis/annual-listing.xlsx), US government data
  BLS monthly listing of major work stoppages, 2020-2023: jeremiak/us-work-stoppages, US government data
  FMCS work stoppage notices, 1984-2020 (every size): labordata/fmcs-work-stoppage (MIT), US government records
  Union membership and coverage by state, 2016-2020, from the CPS: labordata/detailed_cps_union_stats
  Labour share of GDP, 1950-2019: Penn World Table 10.01 (Feenstra, Inklaar and Timmer, 2015; CC BY 4.0), via cran/pwt10

Run:  python3 tools/build_strikes.py <folder with the five repos, named owner_repo>
"""
import csv, glob, hashlib, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rda

ROOT = Path(__file__).resolve().parent.parent
ST = {'AL': ('Alabama', 32.8, -86.8), 'AK': ('Alaska', 61.4, -150.0), 'AZ': ('Arizona', 34.2, -111.7), 'AR': ('Arkansas', 34.9, -92.4), 'CA': ('California', 36.8, -119.6), 'CO': ('Colorado', 39.0, -105.5),
      'CT': ('Connecticut', 41.6, -72.7), 'DE': ('Delaware', 39.0, -75.5), 'DC': ('District of Columbia', 38.9, -77.03), 'FL': ('Florida', 28.6, -82.4), 'GA': ('Georgia', 32.7, -83.4), 'HI': ('Hawaii', 20.8, -156.3),
      'ID': ('Idaho', 44.4, -114.6), 'IL': ('Illinois', 40.0, -89.2), 'IN': ('Indiana', 39.9, -86.3), 'IA': ('Iowa', 42.1, -93.5), 'KS': ('Kansas', 38.5, -98.4), 'KY': ('Kentucky', 37.5, -85.3),
      'LA': ('Louisiana', 31.0, -92.0), 'ME': ('Maine', 45.4, -69.2), 'MD': ('Maryland', 39.0, -76.8), 'MA': ('Massachusetts', 42.3, -71.8), 'MI': ('Michigan', 43.3, -84.6), 'MN': ('Minnesota', 46.3, -94.3),
      'MS': ('Mississippi', 32.7, -89.7), 'MO': ('Missouri', 38.4, -92.5), 'MT': ('Montana', 47.0, -109.6), 'NE': ('Nebraska', 41.5, -99.8), 'NV': ('Nevada', 39.3, -116.6), 'NH': ('New Hampshire', 43.7, -71.6),
      'NJ': ('New Jersey', 40.2, -74.6), 'NM': ('New Mexico', 34.4, -106.1), 'NY': ('New York', 42.9, -75.5), 'NC': ('North Carolina', 35.6, -79.4), 'ND': ('North Dakota', 47.5, -100.5), 'OH': ('Ohio', 40.3, -82.8),
      'OK': ('Oklahoma', 35.6, -97.5), 'OR': ('Oregon', 43.9, -120.6), 'PA': ('Pennsylvania', 40.9, -77.8), 'RI': ('Rhode Island', 41.7, -71.5), 'SC': ('South Carolina', 33.9, -80.9), 'SD': ('South Dakota', 44.4, -100.2),
      'TN': ('Tennessee', 35.9, -86.4), 'TX': ('Texas', 31.5, -99.3), 'UT': ('Utah', 39.3, -111.7), 'VT': ('Vermont', 44.1, -72.7), 'VA': ('Virginia', 37.5, -78.9), 'WA': ('Washington', 47.4, -120.5),
      'WV': ('West Virginia', 38.6, -80.6), 'WI': ('Wisconsin', 44.6, -89.9), 'WY': ('Wyoming', 43.0, -107.5)}
CITY = {'New York': (40.71, -74.0), 'Los Angeles': (34.05, -118.24), 'Chicago': (41.88, -87.63), 'Detroit': (42.33, -83.05), 'Philadelphia': (39.95, -75.17), 'Pittsburgh': (40.44, -80.0), 'Cleveland': (41.5, -81.69),
        'San Francisco': (37.77, -122.42), 'Oakland': (37.8, -122.27), 'Seattle': (47.61, -122.33), 'Boston': (42.36, -71.06), 'Washington': (38.9, -77.04), 'St. Louis': (38.63, -90.2), 'St Louis': (38.63, -90.2),
        'Milwaukee': (43.04, -87.91), 'Minneapolis': (44.98, -93.27), 'St. Paul': (44.95, -93.09), 'Baltimore': (39.29, -76.61), 'Cincinnati': (39.1, -84.51), 'Columbus': (39.96, -83.0), 'Toledo': (41.65, -83.54),
        'Akron': (41.08, -81.52), 'Dayton': (39.76, -84.19), 'Youngstown': (41.1, -80.65), 'Buffalo': (42.89, -78.88), 'Rochester': (43.16, -77.61), 'Newark': (40.74, -74.17), 'Jersey City': (40.73, -74.08),
        'Indianapolis': (39.77, -86.16), 'Louisville': (38.25, -85.76), 'Kansas City': (39.1, -94.58), 'Houston': (29.76, -95.37), 'Dallas': (32.78, -96.8), 'Denver': (39.74, -104.99), 'Portland': (45.52, -122.68),
        'San Diego': (32.72, -117.16), 'San Jose': (37.34, -121.89), 'Sacramento': (38.58, -121.49), 'Atlanta': (33.75, -84.39), 'Miami': (25.76, -80.19), 'Honolulu': (21.31, -157.86), 'Anchorage': (61.22, -149.9),
        'Hartford': (41.76, -72.68), 'Providence': (41.82, -71.41), 'Memphis': (35.15, -90.05), 'Nashville': (36.16, -86.78), 'Birmingham': (33.52, -86.8), 'New Orleans': (29.95, -90.07), 'Las Vegas': (36.17, -115.14),
        'Phoenix': (33.45, -112.07), 'Charleston': (38.35, -81.63), 'Peoria': (40.69, -89.59), 'Rockford': (42.27, -89.09), 'Moline': (41.51, -90.52), 'Flint': (43.01, -83.69), 'Lansing': (42.73, -84.56),
        'Grand Rapids': (42.96, -85.67), 'Erie': (42.13, -80.09), 'Allentown': (40.6, -75.49), 'Albany': (42.65, -73.76), 'Syracuse': (43.05, -76.15), 'Springfield': (39.8, -89.64), 'Omaha': (41.26, -95.94),
        'Des Moines': (41.59, -93.62), 'Wichita': (37.69, -97.34), 'Tulsa': (36.15, -95.99), 'Salt Lake City': (40.76, -111.89), 'Spokane': (47.66, -117.43), 'Tacoma': (47.25, -122.44), 'Everett': (47.98, -122.2)}
IND = [('Manufacturing', '#FF2A2A'), ('Retail and food', '#F2C14E'), ('Construction', '#C9824A'), ('Health and care', '#34CFB0'), ('Transport and warehousing', '#4DA3FF'),
       ('Public sector and schools', '#B48CFF'), ('Mines and utilities', '#FF6B3D'), ('Media and entertainment', '#FF4FA3'), ('Everything else', '#8A93B8')]


def ind(s):
    s = s.lower()
    if 'manufact' in s: return 0
    if 'retail' in s or 'food' in s or 'wholesale' in s: return 1
    if 'construct' in s: return 2
    if 'health' in s: return 3
    if 'transport' in s: return 4
    if 'government' in s or 'education' in s: return 5
    if 'mining' in s or 'utilit' in s: return 6
    if 'information' in s or 'arts' in s: return 7
    return 8


WORDS = set('cos inc co the of and for new los san st air gas oil box car bus bay sea one two ten all art big red sun way usa via at in on to by la las el de du ii iii et al or lab fox may'.split())


def title(s):
    s = re.sub(r'\s+', ' ', s or '').strip(' ,').replace(' / UAW', '')
    if s.isupper() or s.islower(): s = s.title()
    def fix(m):
        w = m.group(0)
        if '&' in w: return w.upper()
        if len(w) <= 3 and w.lower() not in WORDS and w[:1].isalpha(): return w.upper()
        return w
    return re.sub(r"[A-Za-z&]+", fix, s).replace("'S ", "'s ").replace(' Tv ', ' TV ')


def jit(key, la, lo, r):
    h = int(hashlib.md5(key.encode()).hexdigest()[:8], 16)
    return la + ((h % 1000) / 1000 - .5) * r, lo + ((h // 1000 % 1000) / 1000 - .5) * r * 1.3


def num(x):
    try: return float(x)
    except (TypeError, ValueError): return None


def main(src):
    src = Path(src)
    # 1. the long series
    import openpyxl
    wb = openpyxl.load_workbook(src / 'newfi3slob_work-stoppages' / 'data-analysis' / 'annual-listing.xlsx', read_only=True)
    annual = []
    for r in wb['data'].iter_rows(values_only=True):
        if isinstance(r[0], (int, float)) and 1900 < r[0] < 2100: annual.append([int(r[0]), int(r[1]), round(float(r[2]), 1), round(float(r[3]), 1), r[4] if isinstance(r[4], (int, float)) else None])
    majors = []
    for f in sorted(glob.glob(str(src / 'jeremiak_us-work-stoppages' / 'work-stoppages-*.json'))):
        y = int(f[-9:-5])
        for x in json.load(open(f)):
            b = (x.get('Work stoppage beginning date') or '')[:10]
            if not b: continue
            majors.append({'e': title(x.get('Employers involved')), 'u': x.get('Union') or '', 'ua': x.get('Union acronym') or '', 'st': x.get('States') or '', 'a': x.get('Areas') or '',
                           'w': int(x.get('Number of workers') or 0), 'b': b, 'end': (x.get('Work stoppage ending date') or '')[:10], 'd': int(x.get('Days idle, cumulative for this work stoppage') or 0), 'o': x.get('Ownership') or ''})
    seen = set(); mj = []
    for m in sorted(majors, key=lambda m: m['b']):
        k = (m['e'], m['b'])
        if k not in seen: seen.add(k); mj.append(m)
    last = annual[-1][0]
    for y in sorted({int(m['b'][:4]) for m in mj}):
        if y > last:
            b = [m for m in mj if int(m['b'][:4]) == y]
            annual.append([y, len(b), round(sum(m['w'] for m in b) / 1000, 1), None, None])
    # 2. every stoppage FMCS was told about
    fm = []; names = []; years = Counter(); wk = Counter(); bigs = []
    for x in csv.DictReader(open(src / 'labordata_fmcs-work-stoppage' / 'work_stoppages.csv', encoding='utf-8')):
        d = x['Start Date'][:10]
        if not re.match(r'(198[4-9]|199\d|20[0-2]\d)-\d\d', d): continue
        cs = x['City, State']; st = cs[-2:].upper(); city = cs[:-4].strip().rstrip(',').strip()
        if st not in ST or st in ('AK', 'HI'): continue
        w = int(num(x['# Idled']) or 0)
        la, lo = CITY.get(city, (None, None))
        la, lo = jit(x['Case Number'] + cs, la, lo, .35) if la else jit(x['Case Number'] + cs, ST[st][1], ST[st][2], 2.2)
        dur = num(x['Duration'])
        if dur is None and x['End Date'][:4].isdigit():
            from datetime import date
            try: dur = (date.fromisoformat(x['End Date'][:10]) - date.fromisoformat(d)).days + 1
            except ValueError: dur = None
        y, m = int(d[:4]), int(d[5:7])
        nm = -1
        if w >= 500:   # names only for the big ones: those are companies and public bodies, never a person
            names.append([title(x['Employer']), re.sub(r'\s+', ' ', x['Union']).strip(), cs.title().replace(', ' + st.title(), ', ' + st), d, x['End Date'][:10]]); nm = len(names) - 1
        fm.append([y * 12 + m - 1, round(lo, 2), round(la, 2), w, ind(x['Industry']), int(dur) if dur and dur > 0 else 0, nm])
        years[y] += 1; wk[y] += w
        if w >= 20000: bigs.append([title(x['Employer']), re.sub(r'\s+', ' ', x['Union']).strip(), cs, w, d, x['End Date'][:10]])
    fm.sort()
    # 3. union density by state
    dens = defaultdict(dict)
    for r in csv.DictReader(open(src / 'labordata_detailed_cps_union_stats' / 'states.csv')):
        ab = next((k for k, v in ST.items() if v[0] == r['State']), None)
        if ab: dens[ab][int(r['YEAR'])] = [round(float(r['members']) / float(r['employment']) * 100, 1), round(float(r['covered']) / float(r['employment']) * 100, 1)]
    us_tot = {}
    for y in range(2016, 2021):
        rows = list(csv.DictReader(open(src / 'labordata_detailed_cps_union_stats' / 'states.csv')))
        e = sum(float(r['employment']) for r in rows if int(r['YEAR']) == y); mm = sum(float(r['members']) for r in rows if int(r['YEAR']) == y)
        us_tot[y] = round(mm / e * 100, 1)
    # 4. the wage share
    pw = list(rda.load(src / 'cran_pwt10' / 'data' / 'pwt10.01.rda').values())[0]
    want = ['USA', 'GBR', 'DEU', 'FRA', 'JPN', 'KOR', 'SWE', 'ITA', 'CAN', 'AUS', 'MEX', 'BRA', 'ZAF', 'IND', 'CHN', 'TUR']
    labsh = defaultdict(list); cname = {}
    for c, nmc, y, v in zip(pw['isocode'], pw['country'], pw['year'], pw['labsh']):
        if c in want and v == v and v is not None: labsh[c].append([int(y), round(float(v) * 100, 1)]); cname[c] = nmc
    # drop series that PWT only imputes as flat lines
    labsh = {c: s for c, s in labsh.items() if len({v for _, v in s}) > 5}
    for c, ser in labsh.items():   # PWT fills early years with a flat estimate; start each line where the real numbers do
        k = 0
        while k + 1 < len(ser) and ser[k + 1][1] == ser[k][1]: k += 1
        labsh[c] = ser[k:]
    # 5. strikes at companies on the map of capital
    capkey = {}
    cap = ROOT / 'assets' / 'spectre' / 'capital.json'
    if cap.exists():
        sys.path.insert(0, str(ROOT / 'tools')); from build_capital import key as ck
        for n in json.loads(cap.read_text())['nodes']:
            if n['t'] == 'company': capkey[ck(n['n'])] = n['i']
    import build_capital
    def match(e):   # exact names only, or the exact name of one of several employers listed together
        out = []
        for part in [e] + re.split(r',|\band\b| - |/', e):
            i = capkey.get(build_capital.key(part))
            if i and i not in out: out.append(i)
        return out
    out = {'annual': annual, 'majors': mj, 'fmcs': fm, 'names': names, 'ind': IND, 'states': {k: v[0] for k, v in ST.items()},
           'density': dens, 'us_density': us_tot, 'labsh': labsh, 'cname': cname, 'bigs': sorted(bigs, key=lambda b: -b[3])[:20],
           'fm_years': sorted(years.items()), 'fm_workers': sorted(wk.items())}
    for m in mj:
        c = match(m['e'])
        if c: m['co'] = c
    d = ROOT / 'assets' / 'strikes'; d.mkdir(parents=True, exist_ok=True)
    (d / 'data.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    # Spectre layer: the major strikes of 2020-2023, their unions, and the companies on the map of capital they hit
    nodes, edges = {}, []
    for m in mj:
        i = 'st:' + hashlib.md5((m['e'] + m['b']).encode()).hexdigest()[:10]
        y = int(m['b'][:4])
        nodes[i] = {'i': i, 't': 'strike', 'n': f"{m['e']} strike", 'y': y, 'u': '/spectre/strikes/figures/#majors', 'g': f"{m['w']:,} workers · {m['st']}",
                    'd': f"{m['w']:,} workers{' with ' + m['u'] if m['u'] else ''} stopped work at {m['e']} from {m['b']}{' to ' + m['end'] if m['end'] else ', still out when the record was taken'}.",
                    'facts': [['Workers', f"{m['w']:,}"], ['Began', m['b']], ['Ended', m['end'] or 'still going'], ['Days of work lost', f"{m['d']:,}"], ['Where', m['a'] or m['st']]]}
        st0 = (m['st'] or '').split(',')[0].strip()
        if st0 in ST: nodes[i]['la'], nodes[i]['lo'] = ST[st0][1], ST[st0][2]
        if m['u']:
            ui = 'un:' + re.sub(r'[^a-z0-9]+', '-', m['u'].lower()).strip('-')[:40]
            if ui not in nodes: nodes[ui] = {'i': ui, 't': 'union', 'n': m['u'], 'd': f"{m['u']}: a union in the BLS record of major US work stoppages."}
            edges.append([ui, i, 'led'])
        for co in m.get('co', []): edges.append([i, co, 'struck'])
        edges.append([i, 's:usa', 'within', 'today'])
    layer = {'types': {'strike': ['Strike', '#FF2A2A'], 'union': ['Union', '#34CFB0']}, 'rel': {'led': 'Led', 'struck': 'Struck'}, 'nodes': list(nodes.values()), 'edges': edges}
    (ROOT / 'assets' / 'spectre' / 'strikes.json').write_text(json.dumps(layer, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print(f"strikes: annual {annual[0][0]}-{annual[-1][0]}; {len(mj)} major stoppages 2020+, {sum(1 for m in mj if m.get('co'))} at S&P 500 companies; FMCS {len(fm)} stoppages, {len(names)} named; density {len(dens)} states; wage share {sorted(labsh)}")


if __name__ == '__main__':
    main(sys.argv[1])
