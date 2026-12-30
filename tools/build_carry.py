"""The archive cut into pieces that readers can carry for each other (/carry/).

Every text that anybody may copy is compressed, cut into pieces and named by the SHA-256 of what's in it, and the list of pieces is
signed. A browser can take a piece from a stranger and still know it's ours, because the piece has to match its name and the list has
to match the signature. Texts we host with somebody's permission are left out: that permission is for this site, and carrying makes
copies on other people's computers. To put them in once the permission covers it, set PERMITTED.

Writes carry/b/<name> and carry/list.json. The signing key is not in the repository; without it the last signed list stays as it is.
Run after build_archive.py:  python3 tools/build_carry.py
"""
import base64, gzip, hashlib, json, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; OUT = ROOT / 'carry'; KEY = Path('/home/claude/keys/carry_ed25519'); PERMITTED = False; PIECE = 256 * 1024


def main():
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives import serialization as S
    if not KEY.exists():
        if (OUT / 'list.json').exists(): print('carry: no signing key here, so the last signed list stays'); return
        KEY.write_bytes(Ed25519PrivateKey.generate().private_bytes(S.Encoding.Raw, S.PrivateFormat.Raw, S.NoEncryption())); KEY.chmod(0o600)
    k = Ed25519PrivateKey.from_private_bytes(KEY.read_bytes()); pub = k.public_key().public_bytes(S.Encoding.Raw, S.PublicFormat.Raw).hex()
    cat, oth = (json.loads((ROOT / 'content' / f).read_text(encoding='utf-8')) for f in ('catalogue.json', 'others.json')); people = {p['slug']: p for p in cat['authors'] + oth['people']}
    names_ = {x['path'].split('/')[2]: x['author'] for x in json.loads((ROOT / 'librarian/data/works.json').read_text(encoding='utf-8'))}      # what the site calls each writer
    (OUT / 'b').mkdir(parents=True, exist_ok=True); items, names, left = [], set(), 0
    for slug, a in people.items():
        for w in a['works']:
            if w['kind'] != 'hosted': continue
            if 'ermission' in (w.get('edition') or '') and not PERMITTED: left += 1; continue
            f = ROOT / 'archive' / slug / w['slug'] / f"{w['slug']}.txt"
            if not f.exists(): continue
            t = f.read_bytes(); z = gzip.compress(t, 9, mtime=0); ps = []
            for i in range(0, len(z), PIECE):
                b = z[i:i + PIECE]; h = hashlib.sha256(b).hexdigest(); names.add(h); ps.append([h, len(b)]); p = OUT / 'b' / h
                if not p.exists(): p.write_bytes(b)
            items.append({'i': w['id'], 'a': a.get('name') or names_.get(slug) or slug.replace('-', ' ').title(), 't': w['title'], 'y': str(w.get('year') or ''), 'u': f'/archive/{slug}/{w["slug"]}/', 'w': len(t.split()), 'p': ps})
    items.sort(key=lambda x: (int((__import__('re').findall(r'\d{4}', x['y']) or ['0'])[0]), x['a'], x['t'])); body = json.dumps(items, ensure_ascii=False, separators=(',', ':'))
    old = json.loads((OUT / 'list.json').read_text(encoding='utf-8')) if (OUT / 'list.json').exists() else {}
    if old.get('items') == body and old.get('key') == pub: print('carry: nothing has changed'); return
    now = int(time.time()); sig = k.sign(f'tia-carry-1\n{now}\n{body}'.encode()).hex()
    (OUT / 'list.json').write_text(json.dumps({'v': 1, 'time': now, 'key': pub, 'sig': sig, 'items': body}, ensure_ascii=False), encoding='utf-8')
    for f in (OUT / 'b').iterdir():
        if f.name not in names: f.unlink()
    print(f'carry: {len(items)} texts, {len(names)} pieces, {sum(p[1] for x in items for p in x["p"]) / 1e6:.1f} MB; {left} texts held by permission left out; key {pub[:12]}…')


if __name__ == '__main__': main()
