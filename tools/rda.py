"""Minimal reader for R .rda files (XDR serialization), enough for data frames of numbers, strings and factors."""
import gzip, struct, sys
import numpy as np


class R:
    def __init__(self, b): self.b, self.p, self.refs = b, 0, []
    def i(self):
        v = struct.unpack_from('>i', self.b, self.p)[0]; self.p += 4; return v
    def item(self):
        f = self.i(); t = f & 0xFF; attr = f & (1 << 9); tag = f & (1 << 10)
        if t == 254: return None
        if t in (242, 241, 253, 251, 247): return None
        if t == 255:
            k = f >> 8
            if k == 0: k = self.i()
            return self.refs[k - 1]
        if t == 1:
            s = self.item(); self.refs.append(('sym', s)); return ('sym', s)
        if t in (2, 239):
            out = []
            while True:
                a = self.item() if attr else None
                tg = self.item() if tag else None
                car = self.item()
                out.append((tg[1] if tg else None, car))
                f = self.i(); t2 = f & 0xFF; attr = f & (1 << 9); tag = f & (1 << 10)
                if t2 == 254: break
                if t2 not in (2, 239): raise ValueError('pairlist cdr type %d' % t2)
            return dict(out) if all(k for k, _ in out) else out
        if t == 9:
            n = self.i()
            if n == -1: return None
            s = self.b[self.p:self.p + n].decode('utf-8', 'replace'); self.p += n; return s
        if t == 238:
            info = self.item(); state = self.item(); a = self.item()
            cls = info[0][1][1] if isinstance(info, list) else None
            if cls == 'compact_intseq': n, s, st = state; return np.arange(int(s), int(s) + int(n) * int(st), int(st))
            if cls == 'compact_realseq': n, s, st = state; return np.arange(s, s + n * st, st)
            if cls in ('wrap_real', 'wrap_integer', 'wrap_string', 'wrap_logical'): return state[0]
            if cls == 'deferred_string': return [str(x) for x in state[0]] if state is not None else None
            raise ValueError('altrep ' + str(cls))
        if t in (10, 13, 14, 16, 19, 20):
            n = self.i()
            if n == -1: n = (self.i() << 32) + self.i()
            if t in (10, 13): v = np.frombuffer(self.b, '>i4', n, self.p).astype(np.int64); self.p += 4 * n
            elif t == 14: v = np.frombuffer(self.b, '>f8', n, self.p).astype(np.float64); self.p += 8 * n
            else: v = [self.item() for _ in range(n)]
            if attr:
                a = self.item()
                if isinstance(a, dict) and 'levels' in a and t == 13: v = [a['levels'][k - 1] if k > 0 else None for k in v]
                elif isinstance(a, dict) and 'names' in a and t == 19: v = dict(zip(a['names'], v))
                if isinstance(a, dict) and 'dim' in a and isinstance(v, np.ndarray): v = v.reshape(tuple(int(x) for x in a['dim']), order='F')
                if isinstance(a, dict) and 'dimnames' in a and isinstance(v, np.ndarray): self.dimnames = getattr(self, 'dimnames', {}); self.dimnames[id(v)] = a['dimnames']
            return v
        raise ValueError('type %d at %d' % (t, self.p))


def load(path):
    raw = open(path, 'rb').read()
    if raw[:2] == b'\x1f\x8b': b = gzip.decompress(raw)
    elif raw[:2] == b'\xfd7': import lzma; b = lzma.decompress(raw)
    elif raw[:3] == b'BZh': import bz2; b = bz2.decompress(raw)
    else: b = raw
    assert b[:5] in (b'RDX2\n', b'RDX3\n'), b[:5]
    r = R(b); r.p = 7
    ver = r.i(); r.i(); r.i()
    if ver == 3: n = r.i(); r.p += n
    return r.item()


if __name__ == '__main__':
    d = load(sys.argv[1])
    for k, v in d.items():
        print(k, type(v), len(v) if hasattr(v, '__len__') else '')
        if isinstance(v, dict):
            ks = list(v)
            print(len(ks), ks[:12], ks[-6:])
            for c in ks[:6]: print(c, v[c][:5] if not isinstance(v[c], np.ndarray) else v[c][:5])
