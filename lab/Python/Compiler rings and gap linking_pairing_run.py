"""Run of seal_pairing.txt (PF2): every colliding palindrome window below the middle and the one window it meets.
Dean A. Kulik, QuHarmonics Research Group, ORCID 0009-0003-3128-8828."""
import sys, os, json, time, hashlib
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', 'wheels'))
import numpy as np
import wheels as wh

T0 = time.time()
seal = hashlib.sha256(open(os.path.join(here, 'seal_pairing.txt'), 'rb').read()).hexdigest()
print('seal', seal, flush=True)

res = {}
okA = okB = okC = True
counts = dict(exit_partner_face=0, exit_rep_face=0, exit_rep_face_chain=0, entry=0, s27_rule_true=0, s27_rule_false=0, total=0)
for L in range(6, int(os.environ.get('LMAX', '22')) + 1):
    _, _, Pw, R, loc = wh.ring_arrays(L)
    N = 1 << L; h = L // 2; full = N - 1
    x = np.arange(N, dtype=np.int64)
    isrep = x < Pw
    reps = np.sort(x[isrep])
    rank = np.full(N, -1, np.int64); rank[reps] = np.arange(len(reps))
    Rn = np.roll(R, -1)
    rowL = []
    for s in range(2, h):
        low = (1 << s) - 1
        w = ((R & ((1 << (L - s)) - 1)) << s) | (Rn >> (L - s))
        order = np.argsort(w, kind='stable')
        ws = w[order]
        dup = np.nonzero(ws[1:] == ws[:-1])[0]
        mate = {}
        for d in dup:
            i, j = int(order[d]), int(order[d + 1])
            mate[i] = j; mate[j] = i
        blocks = {}
        def block_of(z):
            key = z >> s
            if key not in blocks:
                blocks[key] = reps[(reps >> s) == key]
            return blocks[key]
        def nxt(z):
            b = block_of(z)
            above = b[b > z]
            return int(above.min()) if above.size else int(b.min())
        a_ok = b_ok = c_ok = True
        for p in [int(v) for v in reps if wh.J(int(v), L) == int(v) and (int(v) >> (L - s + 1)) != 0]:
            b = block_of(p); below = b[b < p]
            q = int(below.max()) if below.size else int(b.max())
            tau = p >> s; beta = p & low; betaq = q & low
            iexit = int(loc[full ^ p]); ientry = (iexit - 1) % N
            # PF2a
            z1 = (((full >> s) ^ tau) << s) | betaq
            if isrep[z1]:
                pred_exit = int(loc[int(Pw[nxt(z1)])]); kind = 'exit_partner_face'
            else:
                W1 = wh.J(z1, L)
                if (W1 & ((1 << (L - s)) - 1)) == (1 << (L - s)) - 1 and W1 >> (L - s) > 0:
                    pred_exit = int(loc[((W1 >> (L - s)) - 1) << (L - s) | ((1 << (L - s)) - 1)]); kind = 'exit_rep_face_chain'
                else:
                    pred_exit = int(loc[W1]); kind = 'exit_rep_face'
            counts[kind] += 1
            a_ok = a_ok and (mate.get(iexit) == pred_exit)
            # PF2b
            z2 = (tau << s) | (low ^ beta)
            pred_entry = int(loc[int(Pw[nxt(z2)])]) if isrep[z2] else -1
            counts['entry'] += 1
            b_ok = b_ok and isrep[z2] and (mate.get(ientry) == pred_entry)
            # PF2c: the S27.1 rule on both windows
            for iw, expect in ((iexit, kind == 'exit_rep_face'), (ientry, False)):
                j = mate.get(iw)
                if j is None:
                    continue
                xr = ((int(w[iw]) & low) << (L - s)) | (int(w[iw]) >> s)
                rule = (int(loc[xr]) == j) and ((int(R[j]) >> (L - s)) == (int(R[(j + 1) % N]) >> (L - s)))
                counts['s27_rule_true' if rule else 's27_rule_false'] += 1
                counts['total'] += 1
                c_ok = c_ok and (rule == expect)
        okA &= a_ok; okB &= b_ok; okC &= c_ok
        rowL.append(dict(s=s, PF2a=bool(a_ok), PF2b=bool(b_ok), PF2c=bool(c_ok)))
    res[L] = rowL
    print(f'L={L:2d} ' + ' '.join(f's{r["s"]}:{"ok" if r["PF2a"] and r["PF2b"] and r["PF2c"] else "FAIL"}' for r in rowL), flush=True)
out = dict(seal=seal, by_L=res, ledger=dict(PF2a=bool(okA), PF2b=bool(okB), PF2c=bool(okC)), counts=counts,
           seconds=time.time() - T0,
           seal_after=hashlib.sha256(open(os.path.join(here, 'seal_pairing.txt'), 'rb').read()).hexdigest())
print('ledger', out['ledger'], 'counts', counts, 'seconds %.1f' % out['seconds'], 'seal unchanged', out['seal_after'] == seal)
json.dump(out, open(os.path.join(here, 'pairing_results.json'), 'w'), indent=1)
