"""Evaluation of Gemini's sealed S27.2 (seal digest 3725ed15...7602, inside its seal_and_verify_sec27.py) with the
verified readiness machinery of reader_atlas_lib.py, because the submitted way home crashes (IndexError in its
fold indexing). Family sigma_n(k): pairs (n-1-j, j) for j < k, high member first, then the remaining positions
in descending order. Claims: C_n(k) strictly unimodal in k; argmin k* = 2,2,3,3,4,4,4,4,5,5 for n = 7..16;
Delta C_11(3) = C_11(4) - C_11(3) < 0. Extended here to n = 17..19 as a measurement.
Dean A. Kulik, QuHarmonics Research Group, ORCID 0009-0003-3128-8828."""
import sys, os, json
from fractions import Fraction
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', 'wheels'))
import importlib.util
import numpy as np
import wheels as wh
spec = importlib.util.spec_from_file_location('ra', os.path.join(here, 'reader_atlas_lib.py'))
ra = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ra)

expected = {7: 2, 8: 2, 9: 3, 10: 3, 11: 4, 12: 4, 13: 4, 14: 4, 15: 5, 16: 5}
global_k = {7: 2, 8: 2, 9: 3, 10: 3, 11: 4, 12: 4, 13: 4, 14: 4, 15: 5, 16: 5, 17: 5, 18: 6, 19: 6}
out = {}
allok = True
for n in range(7, int(os.environ.get('NMAX', '19')) + 1):
    N = 1 << n; h = n // 2
    _, _, Pw, R, loc = wh.ring_arrays(n)
    V = np.zeros(N, np.uint64)
    ra.bits_into(V, loc[np.arange(N)], 0, n)
    perbit, _ = ra.fold_counts(V, n, [(1 << n) - 1])
    u = perbit[0]
    f, cnt = ra.dp(u, n)
    C = {}
    for k in range(1, h + 1):
        seq = []
        for j in range(k):
            seq += [n - 1 - j, j]
        seq += sorted(set(range(n)) - set(seq), reverse=True)
        C[k] = Fraction(ra.cost(seq, u), N * n)
    ks = sorted(C)
    kstar = min(ks, key=lambda k: C[k])
    d = [C[k + 1] - C[k] for k in ks[:-1]]
    signs = [1 if x > 0 else (-1 if x < 0 else 0) for x in d]
    unimodal = all(signs[i] <= signs[i + 1] for i in range(len(signs) - 1)) and 0 not in signs
    gmin = Fraction(int(f[0]), N * n)
    rec = dict(C={k: str(C[k]) for k in ks}, C_float={k: float(C[k]) for k in ks}, k_star=kstar, unimodal=unimodal,
               family_min=float(C[kstar]), global_min=float(gmin), family_equals_global=(C[kstar] == gmin),
               k_star_equals_global_k=(kstar == global_k[n]))
    if n in expected:
        allok = allok and (kstar == expected[n]) and unimodal
    out[n] = rec
    print(f'n={n:2d} k*={kstar} (Gemini {expected.get(n, "-")}, global {global_k[n]})  unimodal {unimodal}  family min {float(C[kstar]):.6f}  '
          f'global {float(gmin):.6f}  equal {C[kstar] == gmin}  dC: ' + ' '.join(f'{float(x):+.5f}' for x in d), flush=True)
dc11 = Fraction(out[11]['C'][4]) - Fraction(out[11]['C'][3])
print('Delta C_11(3) =', dc11, float(dc11))
print('S27.2 as sealed (argmin and strict unimodality, n = 7..16):', allok)
json.dump({'by_n': out, 'S27_2': allok, 'dC11_3': str(dc11)}, open(os.path.join(here, 's27_family_results.json'), 'w'), indent=1, default=str)
