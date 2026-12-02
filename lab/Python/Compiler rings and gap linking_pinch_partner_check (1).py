"""Route back after PF1 ran (a check of the derivation, not a landing): for every pinching palindrome p the two windows
it disturbs say the words the derivation names, and each of those words is said by exactly one other window.
  window starting at C(p):  rot_s( J( C(tau) || beta' ) )      tau = top L-s bits of p, beta' = low s bits of q(p)
  window ending at C(p):    rot_s( J( tau || C(beta) ) )       beta = low s bits of p
Dean A. Kulik, QuHarmonics Research Group, ORCID 0009-0003-3128-8828."""
import sys, os, json
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', 'wheels'))
import numpy as np
import wheels as wh

allok = True
rows = {}
for L in range(6, 23):
    _, _, Pw, R, loc = wh.ring_arrays(L)
    N = 1 << L; h = L // 2; full = N - 1
    x = np.arange(N, dtype=np.int64)
    reps = np.sort(x[x < Pw])
    Rn = np.roll(R, -1)
    okL = True
    for s in range(2, h):
        lowmask = (1 << s) - 1
        rot = lambda y: ((y & ((1 << (L - s)) - 1)) << s) | (y >> (L - s))
        w = ((R & ((1 << (L - s)) - 1)) << s) | (Rn >> (L - s))
        cnt = np.bincount(w, minlength=N)
        for p in [int(v) for v in reps if wh.J(int(v), L) == int(v) and (int(v) >> (L - s + 1)) != 0]:
            blk = reps[(reps >> s) == (p >> s)]; below = blk[blk < p]
            q = int(below.max()) if below.size else int(blk.max())
            tau = p >> s; beta = p & lowmask; betaq = q & lowmask
            i = int(loc[full ^ p])
            a = rot(wh.J((((full >> s) ^ tau) << s) | betaq, L))
            b = rot(wh.J((tau << s) | (lowmask ^ beta), L))
            ok = bool(int(w[i]) == a and int(w[(i - 1) % N]) == b and cnt[a] == 2 and cnt[b] == 2)
            okL = okL and ok
    rows[L] = bool(okL)
    allok = allok and bool(okL)
    print('L', L, okL, flush=True)
print('every pinching palindrome says the two derived words, each also said by exactly one other window:', allok)
json.dump({'by_L': rows, 'all_ok': allok}, open(os.path.join(here, 'pinch_partner_results.json'), 'w'))
