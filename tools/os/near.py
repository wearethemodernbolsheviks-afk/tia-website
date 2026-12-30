"""Gathers the pages that go on the stick, with everything they ask for: near.py WHERE. Only pages that are ours to give away."""
import re
import shutil
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; OUT = Path(sys.argv[1]); PAGES = ['carry/index.html', 'plan/world/index.html', 'lights-out/index.html', 'assets/fonts/InvarianceOrbit.woff2', 'assets/fonts/fonts.css']; seen, todo = set(), list(PAGES)
REF = re.compile(r'''["'(`= ](/?(?:assets|carry)/[A-Za-z0-9_\-./]+\.[a-z0-9]{2,5})''')
shutil.rmtree(OUT, ignore_errors=True)
while todo:
    f = todo.pop()
    if f in seen: continue
    seen.add(f); p = R / f
    if not p.is_file(): print('missing', f); continue
    (OUT / f).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(p, OUT / f)
    if p.suffix in ('.html', '.js', '.css', '.json') and not f.startswith('carry/b/'): t = p.read_text('utf-8', 'replace'); todo += [x.lstrip('/') for x in REF.findall(t)]; todo += [str((p.parent / x).resolve().relative_to(R)) for x in re.findall(r'''url\(['"]?((?:\.\./|\./)?[\w\-/]+\.(?:woff2?|webp|png|svg))''', t) if (p.parent / x).is_file()]
for x in (R / 'carry').rglob('*'):
    if x.is_file() and x.name != 'rescue.html': q = OUT / x.relative_to(R); q.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(x, q)
shutil.copytree(Path(__file__).parent / 'files/site', OUT, dirs_exist_ok=True)
print(len(seen), 'files,', sum(x.stat().st_size for x in OUT.rglob('*') if x.is_file()) // 10**6, 'MB')
