"""What each of the 500 biggest US companies keeps, and how many people work there: assets/money/co.json.
   Profit, sales: assets/spectre/capital.json (latest annual reports to the SEC). Headcount: public copies of Yahoo Finance's company list, 2024 to 2026.
   python3 tools/build_money.py <constituents.csv with Symbol and CIK> <headcounts, older> <headcounts, newer>"""
import csv, json, math, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
csv.field_size_limit(10 ** 9)

def money(s):
    m = re.match(r'([−-]?)\$([\d.,]+) ?(billion|million|trillion)?', s or '')
    return None if not m else float(m[2].replace(',', '')) * {'billion': 1e9, 'million': 1e6, 'trillion': 1e12, None: 1}[m[3]] * (-1 if m[1] else 1)

def pack(R, asp):
    """Circles set down one at a time, biggest first, each as near the middle as it'll go without touching."""
    import numpy as np
    T = np.arange(48) / 48 * 2 * math.pi; out = np.zeros((0, 3))
    for r in R:
        if not len(out): out = np.array([[0., 0., r]]); continue
        D = out[:, 2:3] + r + 1.3; C = np.stack([(out[:, 0:1] + np.cos(T) * D).ravel(), (out[:, 1:2] + np.sin(T) * D).ravel()], 1); o = np.argsort((C[:, 0] / asp) ** 2 + (C[:, 1] * asp) ** 2)
        for i in range(0, len(o), 400):
            Q = C[o[i:i + 400]]; ok = ((Q[:, None, 0] - out[None, :, 0]) ** 2 + (Q[:, None, 1] - out[None, :, 1]) ** 2 >= (r + out[None, :, 2] + 1.25) ** 2).all(1)
            if ok.any(): k = int(np.argmax(ok)); out = np.vstack([out, [Q[k, 0], Q[k, 1], r]]); break
    return out

def main(fin, old, new):
    sym = {int(r['CIK']): r['Symbol'] for r in csv.DictReader(open(fin, encoding='utf-8')) if r.get('CIK')}
    emp = {}
    for f in (old, new):
        for r in csv.DictReader(open(f, encoding='utf-8', errors='replace')):
            s = r.get('Symbol') or r.get('symbol') or r.get('ticker'); k = next(c for c in r if 'mploy' in c.lower()); v = (r[k] or '').strip()
            if v: emp[s.replace('-', '.')] = int(float(v))
    # not in either list: from the companies' own annual reports for 2024
    for k, v in {'XOM': 61000, 'SBUX': 361000, 'BK': 51800, 'BNY': 51800, 'MMC': 90000, 'MRSH': 90000, 'FI': 38000, 'FISV': 38000, 'DASH': 23700, 'WDAY': 20400, 'COIN': 3772, 'CVNA': 17400, 'XYZ': 11372, 'FERG': 35000, 'CRH': 79800}.items(): emp.setdefault(k, v)
    N = []
    for c in json.load(open(ROOT / 'assets/spectre/capital.json', encoding='utf-8'))['nodes']:
        if c['t'] != 'company': continue
        F = dict(c['facts']); p = money(F.get('Net profit', '').replace('–', '-')); cik = int(c['i'][3:]); sec, _, sub = c['g'].partition(' · ')
        N.append({'i': cik, 'n': c['n'], 's': sec, 'g': sub, 'p': round((p or 0) / 1e6), 'r': round((money(F.get('Revenue', '')) or 0) / 1e6), 'e': {'ExxonMobil': 61000}.get(c['n']) or emp.get((sym.get(cik) or '').replace('-', '.'), 0), 'y': F.get('Financial year to', '')[:4]})
    N.sort(key=lambda c: -c['p']); R = [max(.62, math.sqrt(max(0, c['p']) / 1000)) for c in N]
    for key, asp in (('w', .99), ('t', 1.13)):
        for c, (x, y, r) in zip(N, pack(R, asp)): c[key] = [round(x, 2), round(y, 2)]
    for c, r in zip(N, R): c['q'] = round(r, 2)
    (ROOT / 'assets/money').mkdir(exist_ok=True); json.dump(N, open(ROOT / 'assets/money/co.json', 'w'), separators=(',', ':'), ensure_ascii=False)
    print(len(N), 'companies', sum(1 for c in N if not c['e']), 'without a headcount', [c['n'] for c in N if not c['e']][:40])
    for c in sorted((c for c in N if c['e'] and c['p'] > 0), key=lambda c: -c['p'] / c['e'])[:12]: print(c['n'], c['e'], round(c['p'] * 1e6 / c['e']))
    for n in ('Walmart', 'Amazon', 'McDonald', 'Starbucks', 'Nvidia', 'Apple', 'UPS', 'United Parcel', 'Kroger', 'Boeing', 'Intel'): print([(c['n'], c['p'], c['e'], c['y']) for c in N if c['n'].startswith(n)][:2])
    for k in ('w', 't'): X = [c[k][0] for c in N]; Y = [c[k][1] for c in N]; print(k, min(X), max(X), min(Y), max(Y))
main(*sys.argv[1:])
