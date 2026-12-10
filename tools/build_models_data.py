"""Data for the planning model at /models/world-plan/: the World Input-Output Database, 2016 release, year 2014
(Timmer et al. 2015, CC BY 4.0), 43 countries plus the rest of the world, 56 industries.

Writes assets/models/wiod2014.bin and wiod2014.json:
  A, the technical coefficients (inputs from i per dollar of output of j), as sparse rows. Coefficients below 0.0005 are
  dropped and each column is rescaled to keep its total input share, which keeps world totals within about 0.1% and the
  output of the biggest industries within a few per cent of the full table.
  y, final demand for each industry's product (households, government, investment, all countries), and x, gross output.
Run:  python3 tools/build_models_data.py <folder with WIOD2014B.rda>
"""
import json, sys, struct
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rda
from build_chokepoints import SHORT, COUNTRY

ROOT = Path(__file__).resolve().parent.parent
TH = 5e-4


def main(src):
    d = rda.load(Path(src) / 'WIOD2014B.rda')['WIOT']
    D = d['dataio']; C = list(d['countries']); nc = len(C); n = nc * 56
    Z = np.clip(D[:n, :n], 0, None); x = D[-1, :n]; va = np.clip(D[n + 5, :n], 0, None)
    y = np.clip(D[:n, n:n + nc * 5], 0, None).sum(1)
    xs = np.where(x > 0, x, 1)
    A = Z / xs[None, :]
    M = A * (A > TH); cs, ms = A.sum(0), M.sum(0)
    M = M * np.where(ms > 0, cs / np.where(ms > 0, ms, 1), 1)[None, :]
    xh = np.linalg.solve(np.eye(n) - M, y)
    print('world output: table %.2f tn, model %.2f tn' % (x.sum() / 1e6, xh.sum() / 1e6))
    # rows as CSR; values on a log scale in 16 bits
    lo = np.log(TH * 0.5)
    ptr, cols, vals = [0], [], []
    for i in range(n):
        j = np.nonzero(M[i])[0]
        cols.extend(j.tolist()); vals.extend(np.clip(np.round((np.log(M[i, j]) - lo) / (-lo) * 65535), 0, 65535).astype(int).tolist()); ptr.append(len(cols))
    out = ROOT / 'assets' / 'models'; out.mkdir(parents=True, exist_ok=True)
    with open(out / 'wiod2014.bin', 'wb') as f:
        f.write(struct.pack('<4I', n, len(cols), 0, 0))
        f.write(np.array(ptr, '<u4').tobytes()); f.write(np.array(cols, '<u2').tobytes()); f.write(np.array(vals, '<u2').tobytes())
        f.write(y.astype('<f4').tobytes()); f.write(xh.astype('<f4').tobytes()); f.write(x.astype('<f4').tobytes()); f.write((va / xs).astype('<f4').tobytes())
    meta = {'year': 2014, 'lo': lo, 'countries': [[c, COUNTRY[c][0]] for c in C], 'sectors': SHORT, 'nnz': len(cols),
            'world_x': round(x.sum() / 1e6, 2), 'world_va': round(va.sum() / 1e6, 2), 'world_y': round(y.sum() / 1e6, 2)}
    (out / 'wiod2014.json').write_text(json.dumps(meta, separators=(',', ':')), encoding='utf-8')
    print('wrote', len(cols), 'coefficients,', (out / 'wiod2014.bin').stat().st_size // 1024, 'KB')


if __name__ == '__main__':
    main(sys.argv[1])
