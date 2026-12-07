"""The class struggle monitor, worldwide: strikes, labour protests and union membership for every country with data.

Sources (public GitHub mirrors):
  ILOSTAT (International Labour Organization, CC BY 4.0), via open-numbers/ddf--ilo--ilostat:
    STR_WORK_ECO_NB workers involved in strikes and lockouts, STR_DAYS_ECO_NB days not worked, STR_TSTR_ECO_NB number of strikes,
    STR_DAYS_ECO_RT days not worked per 1,000 workers, ILR_TUMT_NOC_RT trade union density
  Mass Mobilization Protest Data v5 (David Clark and Patrick Regan, Harvard Dataverse), protests against governments
    1990-2020; we keep those whose demands include a labour or wage dispute. Via Marvalfr/Mass-Mobilization-Data-Project-Analysis.

Run:  python3 tools/build_world_strikes.py <folder with ilo_data/ and the MM repo>
"""
import csv, hashlib, json, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALIAS = {'Bolivia (Plurinational State of)': 'Bolivia', "Côte d'Ivoire": 'Ivory Coast', 'Congo, Democratic Republic of the': 'Zaire', 'Congo Kinshasa': 'Zaire', 'Congo Brazzaville': 'Congo',
         'Czechia': 'Czech Republic', 'Czechoslovakia': 'Czech Republic', 'United Kingdom of Great Britain and Northern Ireland': 'United Kingdom', 'Gambia': 'Gambia, The', 'Hong Kong, China': 'Hong Kong',
         'Republic of Korea': 'Korea, Republic of', 'South Korea': 'Korea, Republic of', 'North Korea': "Korea, Democratic People's Republic of", "Lao People's Democratic Republic": 'Laos',
         'Republic of Moldova': 'Moldova', 'North Macedonia': 'Macedonia', 'Myanmar': 'Burma', 'Russian Federation': 'Russia', 'USSR': 'Russia', 'Eswatini': 'Swaziland', 'Syrian Arab Republic': 'Syria',
         'Trinidad and Tobago': 'Trinidad', 'Türkiye': 'Turkey', 'Taiwan, China': 'Taiwan', 'United States of America': 'United States', 'Venezuela (Bolivarian Republic of)': 'Venezuela', 'Viet Nam': 'Vietnam',
         'Belarus': 'Byelarus', 'Bosnia': 'Bosnia and Herzegovina', 'Cape Verde': 'Cabo Verde', 'Germany East': 'Germany', 'Germany West': 'Germany', 'Serbia and Montenegro': 'Serbia', 'Yugoslavia': 'Serbia',
         'Slovak Republic': 'Slovakia', 'Tanzania': 'Tanzania, United Republic of', 'United Arab Emirate': 'United Arab Emirates', 'Timor Leste': 'Timor-Leste', 'Palestine (State of)': 'Palestine'}
EXTRA = {'Aruba': (12.5, -70.0), 'Anguilla': (18.22, -63.06), 'Bahrain': (26.07, 50.55), 'Bermuda': (32.3, -64.78), 'Switzerland': (46.8, 8.2), 'Cabo Verde': (15.1, -23.6), 'Comoros': (-11.9, 43.9),
         'Curaçao': (12.17, -68.98), 'Cayman Islands': (19.3, -81.25), 'Isle of Man': (54.24, -4.55), 'Mauritius': (-20.2, 57.5), 'New Caledonia': (-21.3, 165.5), 'Palestine': (31.9, 35.2),
         'Singapore': (1.35, 103.82), 'Saint Helena': (-15.96, -5.7), 'San Marino': (43.94, 12.46), 'Seychelles': (-4.68, 55.49), 'Kosovo': (42.6, 20.9), 'South Sudan': (7.3, 30.3), 'Timor-Leste': (-8.8, 125.7)}
SHORT = {'United Kingdom': 'Britain', 'Korea, Republic of': 'South Korea', "Korea, Democratic People's Republic of": 'North Korea', 'Tanzania, United Republic of': 'Tanzania', 'Gambia, The': 'Gambia',
         'Byelarus': 'Belarus', 'Burma': 'Myanmar', 'Zaire': 'DR Congo', 'Swaziland': 'Eswatini', 'Macedonia': 'North Macedonia', 'Czech Republic': 'Czechia', 'Trinidad': 'Trinidad and Tobago'}
SIZE = {'50-99': 75, '100-999': 300, '1000-1999': 1500, '2000-4999': 3000, '5000-10000': 7000, '>10000': 15000}
RESP = ['accomodation', 'arrests', 'beatings', 'crowd dispersal', 'ignore', 'killings', 'shootings']
RESP_LABEL = ['Concessions', 'Arrests', 'Beatings', 'Crowds broken up', 'Ignored', 'Killings', 'Shootings']


def centroids():
    out = {}
    for f in json.loads((ROOT / 'assets' / 'borders' / 'world-2010.json').read_text())['f']:
        polys = json.loads(f['p']) if isinstance(f['p'], str) else f['p']
        best = None
        for poly in polys:
            ring = poly[0]; pts = [(ring[i] / 100, ring[i + 1] / 100) for i in range(0, len(ring) - 1, 2)]
            a = cx = cy = 0
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                c = x0 * y1 - x1 * y0; a += c; cx += (x0 + x1) * c; cy += (y0 + y1) * c
            if a and (best is None or abs(a) > abs(best[0])): best = (a, cx / (3 * a), cy / (3 * a))
        if best and f['n'] not in out: out[f['n']] = (round(best[2], 2), round(best[1], 2))
    out['United States'] = (39.5, -98.5); out['France'] = (46.6, 2.4); out['Norway'] = (61.5, 9.0); out['Russia'] = (57.0, 45.0); out['Canada'] = (52.0, -100.0); out['Malaysia'] = (3.8, 102.0)
    out.update(EXTRA)
    return out


def main(src):
    src = Path(src); C = centroids()
    def place(name):
        n = ALIAS.get(name, name)
        return (SHORT.get(n, n), C.get(n)) if n in C else (n, None)
    lab = {r['ref_area']: r['ref_area_label'] for r in csv.DictReader(open(src / 'ilo_data' / 'ref_area.csv', encoding='utf-8'))}
    PREF = ['eco_aggregate_total', 'eco_sector_total', 'eco_isic4_total', 'eco_isic3_total', 'eco_isic2_total']
    def series(f, col):
        best = {}
        for r in csv.DictReader(open(src / 'ilo_data' / f, encoding='utf-8')):
            if r['classif1'] not in PREF: continue
            k = (r['ref_area'], int(r['time'])); p = PREF.index(r['classif1'])
            if k not in best or p < best[k][0]: best[k] = (p, float(r[col]))
        return {k: v[1] for k, v in best.items()}
    W = series('str_work_eco_nb--by--ref_area--classif1--time.csv', 'str_work_eco_nb')
    Dd = series('str_days_eco_nb--by--ref_area--classif1--time.csv', 'str_days_eco_nb')
    N = series('str_tstr_eco_nb--by--ref_area--classif1--time.csv', 'str_tstr_eco_nb')
    R = series('str_days_eco_rt--by--ref_area--classif1--time.csv', 'str_days_eco_rt')
    # ILO counts workers and days in thousands, but a few reports are clearly in a different unit. Drop any year that
    # claims more strikers than a third of the country's population (Penn World Table), or over a million where we don't know it.
    sys.path.insert(0, str(ROOT / 'tools')); import rda
    pw = list(rda.load(src / 'cran_pwt10' / 'data' / 'pwt10.01.rda').values())[0]
    pop = {}
    for c, y, v in zip(pw['isocode'], pw['year'], pw['pop']):
        if v == v and v is not None: pop[c.lower()] = float(v) * 1000      # thousands of people
    bad = 0
    for k in list(W):
        cap = pop.get(k[0], 3000) / 3
        if W[k] > cap: W.pop(k); Dd.pop(k, None); bad += 1
    print('dropped', bad, 'implausible strike-year values')
    countries = {}
    for (a, y) in set(W) | set(Dd) | set(N):
        nm, ll = place(lab.get(a, a))
        if not ll: continue
        c = countries.setdefault(a, {'n': nm, 'la': ll[0], 'lo': ll[1], 's': {}})
        c['s'][y] = [W.get((a, y)), Dd.get((a, y)), N.get((a, y)), R.get((a, y))]
    for c in countries.values():
        c['s'] = {y: [None if v is None else round(v, 1) for v in vals] for y, vals in sorted(c['s'].items())}
    # union density
    dens = defaultdict(dict)
    for r in csv.DictReader(open(src / 'ilo_data' / 'ilr_tumt_noc_rt--by--ref_area--time.csv', encoding='utf-8')):
        dens[r['ref_area']][int(r['time'])] = round(float(r['ilr_tumt_noc_rt']), 1)
    cov = defaultdict(dict)
    for r in csv.DictReader(open(src / 'ilo_data' / 'ilr_cbct_noc_rt--by--ref_area--time.csv', encoding='utf-8')):
        cov[r['ref_area']][int(r['time'])] = round(float(r['ilr_cbct_noc_rt']), 1)
    union = []
    for a, s in dens.items():
        nm, ll = place(lab.get(a, a)); ys = sorted(s)
        last = ys[-1]; first = ys[0]
        cv = cov.get(a, {}); cl = max(cv) if cv else None
        union.append([nm, last, s[last], first, s[first], cl, cv.get(cl) if cl else None])
    union.sort(key=lambda u: -u[2])
    # labour protests
    mm = []; resp = Counter(); resp_reg = defaultdict(Counter); reg_n = Counter(); bycountry = Counter()
    mmf = src / 'Marvalfr_Mass-Mobilization-Data-Project-Analysis' / 'data' / 'mmALL_073120_csv.csv'
    for r in csv.DictReader(open(mmf, encoding='latin-1')):
        if r['protest'] != '1': continue
        dem = [r.get('protesterdemand%d' % i, '') for i in range(1, 5)]
        if 'labor wage dispute' not in dem: continue
        nm, ll = place(r['country'])
        if not ll: continue
        rs = {r.get('stateresponse%d' % i, '').strip() for i in range(1, 8)}
        bits = sum(1 << k for k, x in enumerate(RESP) if x in rs)
        for k, x in enumerate(RESP):
            if x in rs: resp[k] += 1; resp_reg[r['region']][k] += 1
        reg_n[r['region']] += 1; bycountry[nm] += 1
        h = int(hashlib.md5(r['id'].encode()).hexdigest()[:8], 16)
        la = ll[0] + ((h % 1000) / 1000 - .5) * 2.4; lo = ll[1] + ((h // 1000 % 1000) / 1000 - .5) * 3
        try: ym = int(r['startyear']) * 12 + int(float(r['startmonth'])) - 1
        except ValueError: continue
        size = SIZE.get(r['participants_category'].strip())
        if size is None:
            p = r['participants'].lower()
            size = 15000 if '10000' in p or 'tens of thousands' in p or '100000' in p else 3000 if '1000' in p else 300
        mm.append([ym, round(lo, 2), round(la, 2), size, bits, nm, (r['location'] or '').strip()[:40].title()])
    mm.sort()
    total = len(mm)
    out = {'countries': countries, 'union': union, 'mm': mm, 'resp': [[RESP_LABEL[k], resp[k]] for k in range(len(RESP))], 'mm_total': total,
           'resp_region': {g: [reg_n[g]] + [resp_reg[g][k] for k in range(len(RESP))] for g in reg_n}, 'mm_top': bycountry.most_common(12)}
    d = ROOT / 'assets' / 'strikes'; d.mkdir(parents=True, exist_ok=True)
    (d / 'world.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    yrs = Counter(y for c in countries.values() for y in c['s'])
    print(f"world strikes: {len(countries)} countries with strike data, years {min(yrs)}-{max(yrs)}; union density {len(union)} countries; {total} labour protests in {len(bycountry)} countries")


if __name__ == '__main__':
    main(sys.argv[1])
