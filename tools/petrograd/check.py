"""Compares every quotation in src/night.js with its source, letter by letter: check.py REED.txt BRYANT.txt LENIN.txt"""
import re, sys
f = lambda s: re.sub(r'\s+', ' ', s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace('—', '-').replace('–', '-').replace('`', "'"))
S = {k: f(open(p, encoding='utf-8', errors='replace').read()) for k, p in zip('RYV', sys.argv[1:])}; js = open('src/night.js').read(); bad = n = 0
Q = re.compile(r"\[(-?[\d.]+|\.\d+)(?:, (-?[\d.]+))?, '([^']*)', '([^']*)', '([RYV])'(?:, '([^']*)')?\]")
for m in Q.finditer(js):
    for part in (m[6] or m[4]).split('|'):
        n += 1
        if f(part) not in S[m[5]]: bad += 1; print('NOT FOUND', m[5], part)
print(n, 'pieces checked,', bad, 'wrong')
