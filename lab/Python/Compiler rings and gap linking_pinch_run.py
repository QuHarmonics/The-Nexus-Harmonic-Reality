"""Run of seal_pinch.txt (PF1): the words a tape frame cannot say are the words the palindromes displace.
Dean A. Kulik, QuHarmonics Research Group, ORCID 0009-0003-3128-8828."""
import sys, os, json, time, hashlib
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', 'wheels'))
import numpy as np
import wheels as wh

T0 = time.time()
seal = hashlib.sha256(open(os.path.join(here, 'seal_pinch.txt'), 'rb').read()).hexdigest()
print('seal', seal, flush=True)


def J_arr(x, n):
    r = np.zeros_like(x); y = x.copy()
    for _ in range(n):
        r = (r << 1) | (y & 1); y >>= 1
    return r


out = {'seal': seal, 'by_L': {}}
okA = okB = okC = True
cells = 0
for L in range(6, int(os.environ.get('LMAX', '22')) + 1):
    _, _, Pw, R, loc = wh.ring_arrays(L)
    N = 1 << L; h = L // 2; full = N - 1
    x = np.arange(N, dtype=np.int64)
    pal = J_arr(x, L) == x
    reps = np.sort(x[x < Pw])
    pal_reps = [int(p) for p in reps[pal[reps]]]           # leading bit 0
    Rn = np.roll(R, -1)
    rows = []
    for s in range(2, h):
        rot = lambda y: ((y & ((1 << (L - s)) - 1)) << s) | (y >> (L - s))
        w = ((R & ((1 << (L - s)) - 1)) << s) | (Rn >> (L - s))
        present = np.zeros(N, bool); present[w] = True
        missing = set(np.nonzero(~present)[0].tolist())
        top = reps >> s                                       # block key: top L-s bits
        pred = set(); pinch = 0; escB = True
        for p in pal_reps:
            blk = reps[top == (p >> s)]
            below = blk[blk < p]
            q = int(below.max()) if below.size else int(blk.max())
            Cp = full ^ p
            Pq = int(Pw[q])
            pinching = (p >> (L - s + 1)) != 0
            if pinching:
                pinch += 1
                pred.add(int(rot(Cp))); pred.add(int(rot(Pq)))
            else:
                i = int(loc[Cp])                              # slot of C(p) on the partner face
                start_ok = int(w[i]) == int(rot(Cp))
                end_ok = int(w[(i - 1) % N]) == int(rot(Pq))
                escB &= start_ok and end_ok
        a_ok = (missing == pred) and len(pred) == 2 * pinch
        P = 1 << ((L + 1) // 2)
        c_ok = len(missing) == P - (P >> (s - 2))
        okA &= a_ok; okB &= escB; okC &= c_ok
        cells += 1
        rows.append(dict(s=s, missing=len(missing), pinching=pinch, PF1a=a_ok, PF1b=escB, PF1c=c_ok))
    out['by_L'][L] = rows
    print(f'L={L:2d} ' + '  '.join(f's{r["s"]}: miss {r["missing"]} pinch {r["pinching"]} {"ok" if r["PF1a"] and r["PF1b"] and r["PF1c"] else "FAIL"}' for r in rows), flush=True)
out['ledger'] = dict(PF1a=okA, PF1b=okB, PF1c=okC, cells=cells)
out['seconds'] = time.time() - T0
out['seal_after'] = hashlib.sha256(open(os.path.join(here, 'seal_pinch.txt'), 'rb').read()).hexdigest()
print('ledger', out['ledger'], 'seconds %.1f' % out['seconds'], 'seal unchanged', out['seal_after'] == seal)
json.dump(out, open(os.path.join(here, 'pinch_results.json'), 'w'), indent=1)
