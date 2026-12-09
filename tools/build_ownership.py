"""Who owns the S&P 500: institutional holdings from SEC Form 13F, matched to the companies in the map of capital.

Input: one quarterly "Form 13F Data Set" zip from the SEC (https://www.sec.gov/dera/data/form-13f), public domain.
    python3 tools/build_ownership.py path/to/01mar2026-31may2026_form13f.zip
Writes assets/spectre/ownership.json:
    {"period": ..., "filed": ..., "managers": {cik: [name, total_usd, n_sp500_holdings]},
     "companies": {company_name: {"t": total 13F value, "h": [[cik, usd], ... top 15]}},
     "stats": {...}}

What 13F can and cannot say: it lists the US-listed shares each manager with over $100 million under management
held at quarter end, by value. It does not give the share of a company each one owns (that needs shares outstanding),
so the page reports value held, rank among holders, and share of all the 13F-reported holdings in each company."""
import csv, io, json, re, sys, zipfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
csv.field_size_limit(10 ** 9)

SUFFIX = re.compile(r'\b(INC|INCORPORATED|CORP|CORPORATION|CO|COMPANY|LTD|LIMITED|PLC|HLDGS?|HOLDINGS?|GROUP|GRP|THE|NV|N V|SA|AG|LP|L P|LLC|SE|TR|TRUST|CL [A-C]|CLASS [A-C]|COM|NEW|DEL|INTL|INTERNATIONAL|ENTERPRISES?|COS|COMPANIES)\b')


def norm(s):
    s = (s or '').upper().replace('&', ' AND ').replace('.COM', ' COM')
    s = re.sub(r"[.,'’/()\-]", ' ', s)
    s = SUFFIX.sub(' ', s)
    return re.sub(r'\s+', ' ', s).strip()


# where the SEC's abbreviated issuer names don't reduce to the same words as the company's own name
ALIAS = {'ALPHABET': ['ALPHABET'], 'META PLATFORMS': ['META PLATFORMS'], 'BERKSHIRE HATHAWAY': ['BERKSHIRE HATHAWAY'],
         'JPMORGAN CHASE': ['JPMORGAN CHASE', 'J P MORGAN CHASE'], 'EXXON MOBIL': ['EXXON MOBIL'], 'PROCTER AND GAMBLE': ['PROCTER AND GAMBLE', 'PROCTER GAMBLE']}


def read_tsv(z, name):
    n = next(x for x in z.namelist() if x.upper().endswith(name))
    with z.open(n) as f:
        yield from csv.DictReader(io.TextIOWrapper(f, encoding='utf-8', errors='replace'), delimiter='\t')


def main(zpath):
    z = zipfile.ZipFile(zpath)
    # the latest 13F-HR report per manager for the main period in this file
    subs = {}
    for r in read_tsv(z, 'SUBMISSION.TSV'):
        if r['SUBMISSIONTYPE'] in ('13F-HR', '13F-HR/A'):
            subs[r['ACCESSION_NUMBER']] = r
    periods = defaultdict(int)
    for r in subs.values():
        periods[r['PERIODOFREPORT']] += 1
    period = max(periods, key=periods.get)
    cover = {r['ACCESSION_NUMBER']: r for r in read_tsv(z, 'COVERPAGE.TSV')}
    keep = {}
    for acc, r in subs.items():
        if r['PERIODOFREPORT'] != period:
            continue
        c = cover.get(acc, {})
        if (c.get('ISAMENDMENT') or '').upper() in ('Y', 'TRUE') and (c.get('AMENDMENTTYPE') or '').upper() == 'NEW HOLDINGS':
            continue   # an amendment that only adds positions: skip rather than double-count
        cik = r['CIK']
        if cik not in keep or r['FILING_DATE'] > subs[keep[cik]]['FILING_DATE']:
            keep[cik] = acc
    accs = {a: cik for cik, a in keep.items()}
    names = {cik: (cover.get(a, {}).get('FILINGMANAGER_NAME') or cik).strip() for cik, a in keep.items()}

    # the companies in the map of capital, by normalised name
    cap = json.loads((ROOT / 'assets' / 'spectre' / 'capital.json').read_text(encoding='utf-8'))
    cos = [n['n'] for n in cap['nodes'] if n.get('t') == 'company']
    key = {}
    for c in cos:
        for k in ALIAS.get(norm(c), [norm(c)]):
            key.setdefault(k, c)

    hold = defaultdict(lambda: defaultdict(float))   # company -> cik -> usd
    tot = defaultdict(float); unmatched = defaultdict(float)
    for r in read_tsv(z, 'INFOTABLE.TSV'):
        cik = accs.get(r['ACCESSION_NUMBER'])
        if not cik or (r.get('PUTCALL') or '').strip() or (r.get('SSHPRNAMTTYPE') or 'SH') != 'SH':
            continue   # shares only: no options, no bonds
        try:
            v = float(r['VALUE'])   # whole dollars since 2023
        except ValueError:
            continue
        tot[cik] += v
        c = key.get(norm(r['NAMEOFISSUER']))
        if c:
            hold[c][cik] += v
        else:
            unmatched[norm(r['NAMEOFISSUER'])] += v

    companies, nsp = {}, defaultdict(int)
    for c, by in hold.items():
        t = sum(by.values())
        top = sorted(by.items(), key=lambda kv: -kv[1])[:15]
        companies[c] = {'t': round(t), 'h': [[cik, round(v)] for cik, v in top]}
        for cik in by:
            nsp[cik] += 1
    big = sorted(tot, key=lambda k: -tot[k])[:400]
    used = {cik for c in companies.values() for cik, _ in c['h']} | set(big)
    managers = {cik: [names[cik], round(tot[cik]), nsp[cik]] for cik in used}

    # how often the three index giants come first among a company's holders
    def is_(cik, word):
        return word in names.get(cik, '').upper()
    first = defaultdict(int); top3 = 0
    for c in companies.values():
        if c['h']:
            n0 = names[c['h'][0][0]].upper()
            fam = 'Vanguard' if 'VANGUARD' in n0 else 'BlackRock' if 'BLACKROCK' in n0 else 'State Street' if 'STATE STREET' in n0 else 'other'
            first[fam] += 1
            if len(c['h']) >= 3 and all(any(w in names[k].upper() for w in ('VANGUARD', 'BLACKROCK', 'STATE STREET')) for k, _ in c['h'][:3]):
                top3 += 1
    out = {'period': period, 'managers_filing': len(keep), 'matched': len(companies), 'of': len(cos),
           'first': dict(first), 'big3_top3': top3, 'managers': managers, 'companies': companies,
           'source': 'SEC Form 13F data set ' + Path(zpath).name}
    (ROOT / 'assets' / 'spectre' / 'ownership.json').write_text(json.dumps(out, separators=(',', ':')), encoding='utf-8')
    print(f'period {period}: {len(keep)} managers, {len(companies)}/{len(cos)} companies matched; largest holder: {dict(first)}; '
          f'the Big Three hold all top-3 places in {top3}')
    print('biggest unmatched issuer names (check for S&P companies missed):')
    for k, v in sorted(unmatched.items(), key=lambda kv: -kv[1])[:40]:
        print(f'  {v / 1e9:8.1f} bn  {k}')


if __name__ == '__main__':
    main(sys.argv[1])
