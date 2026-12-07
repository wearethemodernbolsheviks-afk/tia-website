"""The map of capital: a data layer for Spectre (assets/spectre/capital.json) and figures for /spectre/capital/.

Companies: the S&P 500 as listed by the datasets project on GitHub (datasets/s-and-p-500-companies and
datasets/s-and-p-500-companies-financials, CC BY-SA 4.0; the financials come from each company's latest annual
report to the SEC). Optional: directors, chief executives, chairs, owners and parent companies from Wikidata (public
domain), from a query export saved as content/capital/wikidata.csv. Only companies, funds and people in their public
corporate roles.

Run:  python3 tools/build_capital.py <folder with the two datasets>     (the site build then picks the layer up)
"""
import csv, json, re, sys, hashlib
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets' / 'spectre'

STATES = {'Alabama': (32.8, -86.8), 'Alaska': (61.4, -150.0), 'Arizona': (33.45, -112.07), 'Arkansas': (34.75, -92.3), 'California': (36.8, -119.4), 'Colorado': (39.74, -104.99),
          'Connecticut': (41.6, -72.7), 'Delaware': (39.74, -75.55), 'D.C.': (38.9, -77.04), 'Florida': (27.8, -81.7), 'Georgia': (33.75, -84.39), 'Idaho': (43.6, -116.2),
          'Illinois': (41.88, -87.63), 'Indiana': (39.77, -86.16), 'Iowa': (41.6, -93.6), 'Kentucky': (38.25, -85.76), 'Louisiana': (30.0, -90.07), 'Maine': (43.66, -70.26),
          'Maryland': (39.29, -76.61), 'Massachusetts': (42.36, -71.06), 'Michigan': (42.33, -83.05), 'Minnesota': (44.98, -93.27), 'Missouri': (38.63, -90.2), 'Montana': (45.78, -108.5),
          'Nebraska': (41.26, -95.94), 'Nevada': (36.17, -115.14), 'New Hampshire': (43.0, -71.46), 'New Jersey': (40.74, -74.17), 'New York': (40.71, -74.0), 'North Carolina': (35.23, -80.84),
          'Ohio': (40.0, -82.99), 'Oklahoma': (36.15, -95.99), 'Oregon': (45.52, -122.68), 'Pennsylvania': (40.0, -75.6), 'Rhode Island': (41.82, -71.41), 'Tennessee': (36.16, -86.78),
          'Texas': (31.0, -97.5), 'Utah': (40.76, -111.89), 'Virginia': (38.9, -77.3), 'Washington': (47.61, -122.33), 'Wisconsin': (43.04, -87.91),
          'Ireland': (53.35, -6.26), 'United Kingdom': (51.51, -0.13), 'Switzerland': (47.37, 8.54), 'Bermuda': (32.29, -64.78), 'Netherlands': (52.37, 4.9), 'Canada': (43.65, -79.38)}
CITIES = {'New York City': (40.71, -74.0), 'San Francisco': (37.77, -122.42), 'San Jose': (37.34, -121.89), 'Santa Clara': (37.35, -121.95), 'Cupertino': (37.32, -122.03),
          'Mountain View': (37.39, -122.08), 'Menlo Park': (37.45, -122.18), 'Palo Alto': (37.44, -122.14), 'Los Angeles': (34.05, -118.24), 'San Diego': (32.72, -117.16),
          'Chicago': (41.88, -87.63), 'Houston': (29.76, -95.37), 'Dallas': (32.78, -96.8), 'Irving': (32.81, -96.95), 'Austin': (30.27, -97.74), 'Boston': (42.36, -71.06),
          'Seattle': (47.61, -122.33), 'Redmond': (47.67, -122.12), 'Atlanta': (33.75, -84.39), 'Charlotte': (35.23, -80.84), 'Minneapolis': (44.98, -93.27), 'Detroit': (42.33, -83.05),
          'Philadelphia': (39.95, -75.17), 'Pittsburgh': (40.44, -80.0), 'Cleveland': (41.5, -81.69), 'Cincinnati': (39.1, -84.51), 'Columbus': (39.96, -83.0), 'Denver': (39.74, -104.99),
          'Phoenix': (33.45, -112.07), 'Miami': (25.76, -80.19), 'Omaha': (41.26, -95.94), 'St. Louis': (38.63, -90.2), 'Washington': (38.9, -77.04), 'Arlington': (38.88, -77.1),
          'McLean': (38.93, -77.18), 'Stamford': (41.05, -73.54), 'Bentonville': (36.37, -94.21), 'Nashville': (36.16, -86.78), 'Indianapolis': (39.77, -86.16), 'Las Vegas': (36.17, -115.14),
          'Dublin': (53.35, -6.26), 'London': (51.51, -0.13), 'Zurich': (47.37, 8.54), 'Hamilton': (32.29, -64.78), 'Amsterdam': (52.37, 4.9), 'Toronto': (43.65, -79.38)}
SECTOR_C = {'Information Technology': '#4DA3FF', 'Financials': '#F2C14E', 'Health Care': '#34CFB0', 'Industrials': '#C9824A', 'Consumer Discretionary': '#FF4FA3', 'Consumer Staples': '#9CE37D',
            'Communication Services': '#B48CFF', 'Energy': '#FF6B3D', 'Utilities': '#7FE3FF', 'Real Estate': '#E8C27A', 'Materials': '#A8A29E'}
ABROAD = r'Ireland|United Kingdom|Switzerland|Bermuda|Netherlands|Canada'


def num(x):
    try: return float(x)
    except (TypeError, ValueError): return None


def bn(v): return '—' if v is None else ('−' if v < 0 else '') + ('$%.1f billion' % (abs(v) / 1e9) if abs(v) >= 1e9 else '$%d million' % round(abs(v) / 1e6))


def slug(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')[:48]


def where(hq):
    hq = re.sub(r'\[\d+\]', '', hq or '').strip()
    parts = [p.strip() for p in hq.split(',')]
    city, region = parts[0], parts[-1]
    if city in CITIES: lat, lon = CITIES[city]
    elif region in STATES: lat, lon = STATES[region]
    else: return None
    if city not in CITIES:   # spread companies in the same state a little, so they don't all sit on one dot
        h = int(hashlib.md5(hq.encode()).hexdigest()[:6], 16); lat += ((h % 100) - 50) / 120; lon += ((h // 100 % 100) - 50) / 90
    return hq, round(lat, 3), round(lon, 3)


def clean_name(n): return re.sub(r'\s*\((Class [A-Z]|Series [A-Z])\)$', '', n).strip()


def key(n):  # for matching Wikidata labels to the S&P list
    n = clean_name(n).lower().replace('&', 'and')
    n = re.sub(r'\b(inc|incorporated|corp|corporation|company|co|plc|ltd|limited|holdings?|group|the|n\.?v|s\.?a|llc)\b\.?', ' ', n)
    return re.sub(r'[^a-z0-9]+', '', n)


def main(src):
    src = Path(src)
    rows = list(csv.DictReader(open(src / 's-and-p-500-companies' / 'data' / 'constituents.csv', encoding='utf-8')))
    fin = {r['Symbol']: r for r in csv.DictReader(open(src / 's-and-p-500-companies-financials' / 'data' / 'constituents-financials.csv', encoding='utf-8'))}
    nodes, edges, companies = {}, [], {}
    def edge(a, b, k, note=None, w=None):
        if a in nodes and b in nodes and a != b: edges.append([a, b, k] + ([note] if note or w else []) + ([w] if w else []))
    for r in rows:
        cik = str(int(r['CIK'])) if r['CIK'].strip().isdigit() else r['Symbol']
        f = fin.get(r['Symbol'], {})
        i = 'co:' + cik
        if i in nodes:   # second share class of the same company
            nodes[i]['tickers'].append(r['Symbol']); continue
        rev, op, ni, assets, eq = (num(f.get(k)) for k in ('Revenue', 'Operating Income', 'Net Income', 'Total Assets', 'Stockholders Equity'))
        w = where(r['Headquarters Location'])
        founded = re.match(r'\d{4}', r.get('Founded') or '')
        facts = [['Revenue', bn(rev)], ['Operating profit', bn(op)], ['Net profit', bn(ni)]]
        if rev and ni is not None: facts.append(['Kept as profit, per $100 of sales', '$%.0f' % (ni / rev * 100)])
        facts += [['Assets', bn(assets)], ["Shareholders' equity", bn(eq)], ['Financial year to', f.get('Fiscal Year End') or '—'], ['In the S&P 500 since', (r.get('Date added') or '—')[:4]]]
        hq = re.sub(r'\[\d+\]', '', r['Headquarters Location'])
        nodes[i] = {'i': i, 't': 'company', 'n': clean_name(r['Security']), 'g': r['GICS Sector'] + ' · ' + r['GICS Sub-Industry'], 'y': int(founded.group()) if founded else None,
                    'd': f"{clean_name(r['Security'])}, {r['GICS Sub-Industry'].lower()}, headquartered in {hq}.",
                    'facts': facts, 'tickers': [r['Symbol']], 'rev': rev, 'ni': ni, 'sector': r['GICS Sector'],
                    'u': f.get('SEC Filings') if (f.get('SEC Filings') or '').startswith('https://www.sec.gov/') else None}
        if w: nodes[i]['la'], nodes[i]['lo'] = w[1], w[2]
        companies[key(r['Security'])] = i
        s = 'sec:' + slug(r['GICS Sector'])
        if s not in nodes: nodes[s] = {'i': s, 't': 'sector', 'n': r['GICS Sector']}
        edge(i, s, 'sector')
        if w:
            p = 'hq:' + slug(w[0])
            if p not in nodes: nodes[p] = {'i': p, 't': 'place', 'n': w[0], 'la': w[1], 'lo': w[2]}
            edge(i, p, 'hq')
    for n in nodes.values():
        if n['t'] == 'company' and len(n['tickers']) > 1: n['facts'].append(['Share classes', ', '.join(n['tickers'])])
    cos = [n for n in nodes.values() if n['t'] == 'company']
    pos = sorted([c for c in cos if c['ni'] and c['ni'] > 0], key=lambda c: -c['ni'])
    total_ni = sum(c['ni'] for c in pos); total_rev = sum(c['rev'] or 0 for c in cos)
    bysec = defaultdict(lambda: [0, 0, 0])
    for c in cos:
        b = bysec[c['sector']]; b[0] += 1; b[1] += c['rev'] or 0; b[2] += c['ni'] or 0
    for name, (k, rv, p) in bysec.items():
        n = nodes['sec:' + slug(name)]
        top = sorted([c for c in cos if c['sector'] == name], key=lambda c: -(c['ni'] or 0))[:3]
        n['facts'] = [['Companies', str(k)], ['Revenue', bn(rv)], ['Net profit', bn(p)], ['Share of all S&P 500 profit', '%.1f%%' % (p / total_ni * 100)]]
        n['d'] = f'{name}: {k} of the 500. The biggest earners here: ' + ', '.join(c['n'] for c in top) + '.'
    # headquarters in the United States sit inside the US in the borders data, which ties capital to the rest of Spectre
    for n in list(nodes.values()):
        if n['t'] == 'place' and n['i'].startswith('hq:') and not re.search(ABROAD, n['n']):
            edges.append([n['i'], 's:usa', 'within', 'today'])
    # optional: boards and owners from Wikidata
    wd = ROOT / 'content' / 'capital' / 'wikidata.csv'
    nwd = Counter()
    if wd.exists():
        for r in csv.DictReader(open(wd, encoding='utf-8')):
            co_label, rel, x_label = r.get('coLabel', ''), r.get('rel', ''), r.get('xLabel', '')
            qco, qx = r.get('co', '').rsplit('/', 1)[-1], r.get('x', '').rsplit('/', 1)[-1]
            if not (qco and qx and rel) or re.fullmatch(r'Q\d+', x_label or ''): continue
            ci = companies.get(key(co_label))
            if not ci:
                ci = 'wd:' + qco
                if ci not in nodes: nodes[ci] = {'i': ci, 't': 'company', 'n': co_label, 'd': f'{co_label}, listed in New York (from Wikidata).', 'u': 'https://www.wikidata.org/wiki/' + qco}
            human = (r.get('human') or '').lower() in ('true', '1')
            xi = companies.get(key(x_label)) if not human else None
            if not xi:
                xi = 'wd:' + qx
                if xi not in nodes:
                    nodes[xi] = {'i': xi, 't': 'executive' if human else 'fund', 'n': x_label, 'u': 'https://www.wikidata.org/wiki/' + qx,
                                 'd': (f'{x_label}: in the leadership of companies on this map, according to Wikidata.' if human else f'{x_label}: owns stakes in or controls companies on this map, according to Wikidata.')}
            share = num(r.get('share'))
            note = ('%.1f%% stake' % (share * 100 if share <= 1 else share)) if share else None
            if rel == 'owner': edge(xi, ci, 'owner', note)
            elif rel == 'parent': edge(xi, ci, 'parent')
            elif rel in ('board', 'ceo', 'chair'): edge(xi, ci, {'board': 'director'}.get(rel, rel))
            nwd[rel] += 1
    # interlocks: companies that share a director
    dirs = defaultdict(set)
    for a, b, k, *_ in edges:
        if k in ('director', 'ceo', 'chair'): dirs[a].add(b)
    inter = Counter()
    for p, cs in dirs.items():
        cs = sorted(cs)
        for x in range(len(cs)):
            for y in range(x + 1, len(cs)): inter[(cs[x], cs[y])] += 1
    # figures for the capital page (before the working fields are dropped)
    cum, curve = 0, []
    for k, c in enumerate(pos, 1):
        cum += c['ni']
        if k in (1, 5, 10, 25, 50, 100, 200) or k == len(pos): curve.append([k, round(cum / total_ni * 100, 1)])
    stats = {'companies': len(cos), 'profitable': len(pos), 'total_profit': total_ni, 'total_revenue': total_rev, 'curve': curve,
             'top': [[c['i'], c['n'], c['ni']] for c in pos[:20]],
             'sectors': sorted([[s, SECTOR_C.get(s, '#888'), v[0], v[1], v[2]] for s, v in bysec.items()], key=lambda x: -x[4]),
             'losses': sum(1 for c in cos if c['ni'] is not None and c['ni'] < 0), 'wikidata': dict(nwd),
             'interlocks': [[nodes[a]['n'], nodes[b]['n'], n] for (a, b), n in inter.most_common(30)]}
    for n in nodes.values():
        for k in ('rev', 'ni', 'sector', 'tickers'): n.pop(k, None)
    types = {'company': ['Company', '#FFFFFF'], 'sector': ['Sector', '#8A93B8'], 'executive': ['Director or executive', '#FF6B3D'], 'fund': ['Owner or fund', '#F2C14E']}
    rel = {'sector': 'In the sector', 'hq': 'Headquartered in', 'director': 'Director of', 'ceo': 'Chief executive of', 'chair': 'Chair of', 'owner': 'Owns a stake in', 'parent': 'Parent company of'}
    layer = {'types': types, 'rel': rel, 'nodes': list(nodes.values()), 'edges': edges}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'capital.json').write_text(json.dumps(layer, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    (OUT / 'capital-stats.json').write_text(json.dumps(stats, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print(f"capital: {len(cos)} companies, {len(edges)} links; profit ${total_ni / 1e9:,.0f} bn; top 10 take {curve[2][1]}%; wikidata rows {dict(nwd)}; {len(inter)} interlocked pairs")


if __name__ == '__main__':
    main(sys.argv[1])
