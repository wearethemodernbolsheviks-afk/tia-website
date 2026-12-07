"""Chokepoints: where a stoppage ripples furthest through the world economy.

Data: the World Input-Output Database, 2016 release (Timmer, Dietzenbacher, Los, Stehrer and de Vries, 2015; CC BY 4.0),
43 countries plus the rest of the world, 56 industries, in millions of US dollars. Read from the R files in
github.com/DarekScigala/wiod_data (WIOD2014B.rda, WIOD2000B.rda).

Method: the supply-side (Ghosh) input-output model. B = Z / x row by row (the share of each industry's output sold to
each other industry), G = (I - B)^-1. If industry i stops for a week, the value it would have added that week, v_i/52,
goes missing from everything downstream: output elsewhere falls by (v_i/52) * G[i, j]. Fixed shares, no stockpiles, no
substitution: an upper bound for the first weeks, which is roughly how long a strike that matters takes to bite.

Run:  python3 tools/build_chokepoints.py <folder with WIOD2014B.rda and WIOD2000B.rda>
"""
import json, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rda

ROOT = Path(__file__).resolve().parent.parent
NS = 56
SHORT = ['Farming', 'Forestry and logging', 'Fishing', 'Mining, oil and gas', 'Food and drink', 'Textiles and clothing', 'Wood products', 'Paper', 'Printing',
         'Oil refining and coke', 'Chemicals', 'Pharmaceuticals', 'Rubber and plastics', 'Glass, cement and ceramics', 'Steel and basic metals', 'Metal products',
         'Computers and electronics', 'Electrical equipment', 'Machinery', 'Cars and trucks', 'Ships, planes and trains', 'Furniture and other manufacturing',
         'Machine repair and installation', 'Electricity and gas', 'Water supply', 'Waste and sewage', 'Construction', 'Car sales and repair', 'Wholesale trade',
         'Retail', 'Trucking, rail and pipelines', 'Shipping', 'Airlines', 'Ports and warehousing', 'Post and couriers', 'Hotels and restaurants', 'Publishing',
         'Film, TV and music', 'Telecoms', 'Software and IT', 'Banking', 'Insurance and pensions', 'Financial auxiliaries', 'Real estate',
         'Law, accounting and head offices', 'Engineering and testing', 'Research and development', 'Advertising', 'Other professional services',
         'Admin and support services', 'Public administration and defence', 'Education', 'Health and social care', 'Other services', 'Household employers', 'International bodies']
COUNTRY = {'AUS': ('Australia', -33.87, 151.21), 'AUT': ('Austria', 48.21, 16.37), 'BEL': ('Belgium', 50.85, 4.35), 'BGR': ('Bulgaria', 42.7, 23.32), 'BRA': ('Brazil', -23.55, -46.63),
           'CAN': ('Canada', 43.65, -79.38), 'CHE': ('Switzerland', 47.37, 8.54), 'CHN': ('China', 31.23, 121.47), 'CYP': ('Cyprus', 35.17, 33.36), 'CZE': ('Czechia', 50.08, 14.44),
           'DEU': ('Germany', 50.11, 8.68), 'DNK': ('Denmark', 55.68, 12.57), 'ESP': ('Spain', 40.42, -3.7), 'EST': ('Estonia', 59.44, 24.75), 'FIN': ('Finland', 60.17, 24.94),
           'FRA': ('France', 48.86, 2.35), 'GBR': ('Britain', 51.51, -0.13), 'GRC': ('Greece', 37.98, 23.73), 'HRV': ('Croatia', 45.81, 15.98), 'HUN': ('Hungary', 47.5, 19.04),
           'IDN': ('Indonesia', -6.21, 106.85), 'IND': ('India', 19.08, 72.88), 'IRL': ('Ireland', 53.35, -6.26), 'ITA': ('Italy', 45.46, 9.19), 'JPN': ('Japan', 35.68, 139.69),
           'KOR': ('South Korea', 37.57, 126.98), 'LTU': ('Lithuania', 54.69, 25.28), 'LUX': ('Luxembourg', 49.61, 6.13), 'LVA': ('Latvia', 56.95, 24.11), 'MEX': ('Mexico', 19.43, -99.13),
           'MLT': ('Malta', 35.9, 14.51), 'NLD': ('Netherlands', 51.92, 4.48), 'NOR': ('Norway', 59.91, 10.75), 'POL': ('Poland', 52.23, 21.01), 'PRT': ('Portugal', 38.72, -9.14),
           'ROU': ('Romania', 44.43, 26.1), 'RUS': ('Russia', 55.76, 37.62), 'SVK': ('Slovakia', 48.15, 17.11), 'SVN': ('Slovenia', 46.06, 14.51), 'SWE': ('Sweden', 59.33, 18.07),
           'TUR': ('Turkey', 41.01, 28.98), 'TWN': ('Taiwan', 25.03, 121.57), 'USA': ('United States', 39.0, -98.0), 'RoW': ('Rest of the world', None, None)}
STATE = {'USA': 's:usa', 'CHN': 's:china', 'RUS': 's:russia', 'DEU': 's:germany', 'JPN': 's:japan', 'FRA': 's:france', 'GBR': 's:britain', 'TUR': 's:ottoman'}


def table(path):
    d = rda.load(path)['WIOT']
    D = d['dataio']; n = len(d['countries']) * NS
    Z, x, va = D[:n, :n], D[-1, :n], D[n + 5, :n]
    B = np.clip(Z, 0, None) / np.where(x > 0, x, 1)[:, None]     # a few cells are negative (statistical discrepancies)
    va = np.clip(va, 0, None)
    G = np.linalg.inv(np.eye(n) - B)
    return list(d['countries']), G, x, va


def ripples(G, va):
    hit = (va / 52)[:, None] * G          # row i: output lost in every industry if i stops for a week
    np.fill_diagonal(hit, 0)
    return hit


def main(src):
    src = Path(src)
    C, G, x, va = table(src / 'WIOD2014B.rda')
    C0, G0, x0, va0 = table(src / 'WIOD2000B.rda')
    assert C == C0
    nc = len(C); n = nc * NS
    hit = ripples(G, va); tot = hit.sum(1)
    hit0 = ripples(G0, va0); tot0 = hit0.sum(1)
    own_c = np.repeat(np.arange(nc), NS)
    by_c = hit.reshape(n, nc, NS).sum(2)      # i -> country
    by_s = hit.reshape(n, nc, NS).sum(1)      # i -> industry, worldwide
    abroad = np.where(tot > 0, 1 - by_c[np.arange(n), own_c] / np.where(tot > 0, tot, 1), 0)
    mult = np.where(va > 0, tot / np.where(va > 0, va / 52, 1), 0)
    keep = [i for i in np.argsort(-tot) if va[i] >= 2000 and x[i] > 0 and tot[i] > 0]          # at least $2 billion a year of value added
    rows = []
    for i in keep:
        c = int(np.argsort(-by_c[i])[0])
        rows.append({'k': '%s-%d' % (C[i // NS], i % NS), 'c': C[i // NS], 's': int(i % NS), 'va': round(va[i] / 1e3, 1), 'r': round(tot[i] / 1e3, 2), 'r0': round(tot0[i] / 1e3, 2),
                     'm': round(float(mult[i]), 2), 'a': round(float(abroad[i]) * 100, 1),
                     'bc': [[C[j], round(by_c[i, j] / 1e3, 2)] for j in np.argsort(-by_c[i])[:10] if by_c[i, j] > 0],
                     'bs': [[int(j), round(by_s[i, j] / 1e3, 2)] for j in np.argsort(-by_s[i])[:8] if by_s[i, j] > 0]})
    # country totals: the sum of every industry's weekly ripple, then and now, and how much of it lands abroad
    cc = []
    for k, code in enumerate(C):
        ii = slice(k * NS, (k + 1) * NS)
        cc.append({'c': code, 'r': round(tot[ii].sum() / 1e3, 1), 'r0': round(tot0[ii].sum() / 1e3, 1), 'va': round(va[ii].sum() / 1e3, 1),
                   'a': round(float((tot[ii] * abroad[ii]).sum() / max(tot[ii].sum(), 1)) * 100, 1), 'top': [int(j) for j in np.argsort(-tot[ii])[:3]]})
    # industries worldwide: sum over countries
    ss = [{'s': s, 'r': round(tot[s::NS].sum() / 1e3, 1), 'r0': round(tot0[s::NS].sum() / 1e3, 1), 'm': round(float(tot[s::NS].sum() / max(va[s::NS].sum() / 52, 1)), 2)} for s in range(NS)]
    data = {'year': 2014, 'year0': 2000, 'sectors': SHORT, 'countries': {k: list(v) for k, v in COUNTRY.items()}, 'rows': rows, 'cc': cc, 'ss': ss,
            'world_va': round(va.sum() / 1e6, 1), 'world_x': round(x.sum() / 1e6, 1)}
    out = ROOT / 'assets' / 'chokepoints'; out.mkdir(parents=True, exist_ok=True)
    (out / 'data.json').write_text(json.dumps(data, separators=(',', ':')), encoding='utf-8')
    # the Spectre layer: countries, the 120 biggest chokepoints, and who each one feeds
    nodes, edges = {}, []
    for code, (nm, la, lo) in COUNTRY.items():
        if la is None: continue
        r = next(c for c in cc if c['c'] == code)
        nodes['ck:' + code] = {'i': 'ck:' + code, 't': 'country', 'n': nm, 'la': la, 'lo': lo, 'u': '/spectre/chokepoints/#' + code,
                               'd': f"{nm}. If every industry here stopped for a week, one at a time, the ripples would add up to ${r['r']:,.0f} billion of lost output, {r['a']:.0f}% of it abroad.",
                               'facts': [['Value added, 2014', '$%s billion' % format(round(r['va']), ',')], ['Biggest chokepoint', SHORT[r['top'][0]]], ['Share of the ripple felt abroad', '%.0f%%' % r['a']]]}
        if code in STATE: edges.append(['ck:' + code, STATE[code], 'within', 'today'])
    for row in rows[:120]:
        i = 'ck:' + row['k']; cn = COUNTRY[row['c']][0]
        nodes[i] = {'i': i, 't': 'industry', 'n': f"{SHORT[row['s']]}, {cn}", 'u': '/spectre/chokepoints/#' + row['k'], 'g': 'Chokepoint #%d' % (rows.index(row) + 1),
                    'd': f"Stop {SHORT[row['s']].lower()} in {cn} for a week and about ${row['r']:,.1f} billion of output goes missing downstream. Every dollar of work here holds up ${row['m']:.2f} of other people's.",
                    'facts': [['Lost downstream per week', '$%.1f billion' % row['r']], ['Leverage per dollar', '$%.2f' % row['m']], ['Felt abroad', '%.0f%%' % row['a']], ['Value added a year', '$%s billion' % format(round(row['va']), ',')], ['Same week in 2000', '$%.1f billion' % row['r0']]]}
        if row['c'] != 'RoW': edges.append([i, 'ck:' + row['c'], 'within', 'today'])
        for code, v in row['bc'][:6]:
            if code != row['c'] and 'ck:' + code in nodes and v >= 0.05 * row['r']:
                edges.append([i, 'ck:' + code, 'feeds', '$%.1f bn a week' % v, round(v, 2)])
    layer = {'types': {'industry': ['Chokepoint', '#FF4FA3'], 'country': ['Economy', '#7FE3FF']}, 'rel': {'feeds': 'Feeds', 'within': 'Inside'},
             'nodes': list(nodes.values()), 'edges': edges}
    (ROOT / 'assets' / 'spectre' / 'chokepoints.json').write_text(json.dumps(layer, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print(f'chokepoints: {len(rows)} industries kept, layer {len(nodes)} nodes / {len(edges)} links; top: ' + '; '.join(f"{SHORT[r['s']]} {r['c']} ${r['r']:.0f}bn" for r in rows[:5]))


if __name__ == '__main__':
    main(sys.argv[1])
