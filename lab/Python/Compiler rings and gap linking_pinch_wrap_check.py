"""Route back after PF1 ran (not a landing): PF1b fails only at the all-zero palindrome, whose partner 1^L sits in
the last slot; the window there wraps to slot 0 and closes the head chain (it says rot_s(0^s 1^(L-s))), while
1^L is said by the representative-face window at 1^(s-1) 0 1^(L-s), the end of the head chain.
Dean A. Kulik, QuHarmonics Research Group, ORCID 0009-0003-3128-8828."""
import sys, os, json
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', 'wheels'))
import numpy as np
import wheels as wh

allok = True
for L in range(6, 23):
    _, _, Pw, R, loc = wh.ring_arrays(L)
    N = 1 << L; h = L // 2; full = N - 1
    x = np.arange(N, dtype=np.int64)
    reps = np.sort(x[x < Pw])
    Rn = np.roll(R, -1)
    for s in range(2, h):
        rot = lambda y: ((y & ((1 << (L - s)) - 1)) << s) | (y >> (L - s))
        w = ((R & ((1 << (L - s)) - 1)) << s) | (Rn >> (L - s))
        bad = []
        for p in [int(v) for v in reps if wh.J(int(v), L) == int(v) and (int(v) >> (L - s + 1)) == 0]:
            blk = reps[(reps >> s) == (p >> s)]
            below = blk[blk < p]
            q = int(below.max()) if below.size else int(blk.max())
            i = int(loc[full ^ p])
            if not (int(w[i]) == int(rot(full ^ p)) and int(w[(i - 1) % N]) == int(rot(int(Pw[q])))):
                bad.append(p)
        chain_end = (((1 << (s - 1)) - 1) << (L - s + 1)) | ((1 << (L - s)) - 1)      # 1^(s-1) 0 1^(L-s)
        wrap_ok = (bad == [0] and int(w[N - 1]) == int(rot((1 << (L - s)) - 1)) and int(w[int(loc[chain_end])]) == full)
        allok = allok and bool(wrap_ok)
print('PF1b fails only at the all-zero palindrome; its wrap window closes the head chain and 1^L is said at the chain end, at every L = 6..22, s = 2..h-1:', allok)
json.dump({'wrap_owner_ok': bool(allok)}, open(os.path.join(here, 'pinch_wrap_results.json'), 'w'))
