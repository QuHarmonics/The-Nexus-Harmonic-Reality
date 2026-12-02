"""partner_general.py - the ring's partner as a match type at every symbol scale, and layered on a DNA mixing model.
Way home for seal_partner_general.txt (Q1-Q6). Dean A. Kulik, QuHarmonics Research Group, ORCID 0009-0003-3128-8828."""
import glob, hashlib, json, lzma, math, os, random, subprocess, sys, time
import numpy as np
from scipy.signal import firwin

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/claude/compress'); import ringpack as rp
SEAL = open(os.path.join(HERE, 'seal_partner_general.txt'), 'rb').read()
assert hashlib.sha256(SEAL).hexdigest() == '0805b5ebe9068ae568ef20bee1658f36d982a0a6dfecd528d20dd59092f0f3fc', 'seal mismatch'
LZ = lambda b: len(lzma.compress(b, preset=9 | lzma.PRESET_EXTREME))
MASK64 = (1 << 64) - 1

def varints(nums):
    out = bytearray()
    for v in nums:
        while True:
            b = v & 0x7F; v >>= 7
            out.append(b | (0x80 if v else 0))
            if not v: break
    return bytes(out)

# ------------------------------------------------------------------ the general coder
def window_hash(seq, k):
    B = np.uint64(0x9E3779B97F4A7C15); h = np.zeros(len(seq) - k + 1, dtype=np.uint64)
    for t in range(k):
        h = h * B + (seq[t:t + len(h)] + 1).astype(np.uint64)
    return h

def encode(S, phi, k, lmin):
    """greedy: at each candidate the longer of a forward copy and a partner copy (reverse, map by phi); ties to forward"""
    N = len(S); W = N - k + 1
    if W <= 1: return S.copy(), []
    F = window_hash(S, k)
    rev_phi = phi[S][::-1]                                   # partner hash of window i = forward hash of phi-reversed window
    Pk = window_hash(rev_phi, k)[::-1]                       # Pk[i] = hash(phi(S[i+k-1]), ..., phi(S[i]))
    uniq, fi = np.unique(F, return_index=True)
    def first_of(keys):
        j = np.searchsorted(uniq, keys); jc = np.minimum(j, len(uniq) - 1)
        return np.where((j < len(uniq)) & (uniq[jc] == keys), fi[jc], -1)
    jf = first_of(F); sp = first_of(Pk); idx = np.arange(W)
    fwd_ok = (jf >= 0) & (jf < idx); par_ok = (sp >= 0) & (sp + k <= idx)
    cands = np.flatnonzero(fwd_ok | par_ok)
    Sl = S.tolist(); ph = phi.tolist(); jf = jf.tolist(); sp = sp.tolist(); fo = fwd_ok.tolist(); po = par_ok.tolist()
    lits, tokens = [], []; i = 0; ci = 0; nc = len(cands)
    while True:
        while ci < nc and cands[ci] < i: ci += 1
        if ci >= nc: break
        p = int(cands[ci]); best = None
        if fo[p]:
            j = jf[p]
            if Sl[j:j + k] == Sl[p:p + k]:
                L = k
                while p + L < N and Sl[p + L] == Sl[j + L]: L += 1
                best = (L, 0, p - j)
        if po[p]:
            s = sp[p]
            if all(Sl[p + t] == ph[Sl[s + k - 1 - t]] for t in range(k)):
                L = k; s0 = s
                while p + L < N and s0 - 1 >= 0 and Sl[p + L] == ph[Sl[s0 - 1]]: L += 1; s0 -= 1
                if best is None or L > best[0]: best = (L, 1, p - s0)
        if best is None or best[0] < lmin:
            ci += 1; continue
        L, typ, dist = best
        lits.append(S[i:p]); tokens.append((p - i, typ, dist, L)); i = p + L
    lits.append(S[i:])
    return np.concatenate(lits), tokens

def decode(lit, tokens, phi):
    out = []; lp = 0; ph = phi.tolist(); lit = lit.tolist()
    for lr, typ, dist, L in tokens:
        out.extend(lit[lp:lp + lr]); lp += lr; i = len(out)
        if typ == 0:
            j = i - dist
            for t in range(L): out.append(out[j + t])
        else:
            s = i - dist; seg = out[s:s + L]
            out.extend(ph[v] for v in reversed(seg))
    out.extend(lit[lp:])
    return np.array(out, dtype=np.int64)

def run(name, S, phi, k, lmin, ser):
    raw = LZ(ser(S)); t0 = time.time()
    lit, tok = encode(S, phi, k, lmin); exact = np.array_equal(decode(lit, tok, phi), S)
    tb = varints([v for t in tok for v in t]); size = LZ(ser(lit)) + (LZ(tb) if tok else 0)
    fz = np.zeros(1, dtype=np.int64)
    # forward-only control: same coder with an involution that can never match (partner disabled)
    lit_f, tok_f = encode_fwd_only(S, k, lmin); exact_f = np.array_equal(decode(lit_f, tok_f, phi), S)
    tbf = varints([v for t in tok_f for v in t]); size_f = LZ(ser(lit_f)) + (LZ(tbf) if tok_f else 0)
    par = [t for t in tok if t[1] == 1]; fwd = [t for t in tok if t[1] == 0]
    r = {'symbols': int(len(S)), 'lzma_raw': raw, 'size': size, 'ratio': size / raw, 'tokens': len(tok),
         'partner_tokens': len(par), 'forward_tokens': len(fwd),
         'partner_coverage': sum(t[3] for t in par) / len(S), 'forward_coverage': sum(t[3] for t in fwd) / len(S),
         'longest_partner': max([t[3] for t in par], default=0), 'exact': bool(exact and exact_f),
         'forward_only_size': size_f, 'forward_only_ratio': size_f / raw, 'seconds': time.time() - t0,
         'first_partner': None}
    pos = 0
    for lr, typ, dist, L in tok:
        pos += lr
        if typ == 1 and r['first_partner'] is None: r['first_partner'] = {'at': pos, 'length': L, 'source_start': pos - dist}
        pos += L
    return r

def encode_fwd_only(S, k, lmin):
    never = np.full(int(S.max()) + 2, -7, dtype=np.int64)    # phi that maps every symbol outside the alphabet
    never = np.arange(int(S.max()) + 1) * 0 - 7
    return encode(S, never, k, lmin) if False else _encode_fwd(S, k, lmin)

def _encode_fwd(S, k, lmin):
    N = len(S); F = window_hash(S, k); W = len(F)
    uniq, fi = np.unique(F, return_index=True)
    j = np.searchsorted(uniq, F); jf = np.where(uniq[np.minimum(j, len(uniq) - 1)] == F, fi[np.minimum(j, len(uniq) - 1)], -1)
    cands = np.flatnonzero((jf >= 0) & (jf < np.arange(W))); Sl = S.tolist(); jf = jf.tolist()
    lits, tokens = [], []; i = 0; ci = 0; nc = len(cands)
    while True:
        while ci < nc and cands[ci] < i: ci += 1
        if ci >= nc: break
        p = int(cands[ci]); jj = jf[p]
        if Sl[jj:jj + k] != Sl[p:p + k]: ci += 1; continue
        L = k
        while p + L < N and Sl[p + L] == Sl[jj + L]: L += 1
        if L < lmin: ci += 1; continue
        lits.append(S[i:p]); tokens.append((p - i, 0, p - jj, L)); i = p + L
    lits.append(S[i:])
    return np.concatenate(lits), tokens

# ------------------------------------------------------------------ datasets
def ser16(a): return (np.asarray(a, dtype=np.int64) & 0xFFFF).astype('<u2').tobytes()
def ser8(a): return np.asarray(a, dtype=np.uint8).tobytes()
def serdna(a): return np.frombuffer(b'ACGT', dtype=np.uint8)[np.asarray(a)].tobytes()

def datasets():
    R, loc = rp.ring_table(16); N = 1 << 16; w = np.arange(N, dtype=np.int64); Jw = rp._revarr(w, 16)
    P16 = np.where(Jw == w, (N - 1) ^ w, Jw)
    rng = np.random.default_rng(20261020); fir = []
    for c in rng.uniform(0.02, 0.98, 512):
        h = firwin(255, c, window='hamming'); fir.append(np.round(h * (32767 / np.abs(h).max())).astype(np.int64))
    fir = (np.array(fir).ravel() & 0xFFFF)
    rec = '/home/claude/partner/data_NC_000932/NC_000932.gb'
    assert hashlib.sha256(open(rec, 'rb').read()).hexdigest().startswith('a8b5d8239001f56a'), 'record changed'
    txt = open(rec).read().split('\nORIGIN', 1)[1].split('\n//', 1)[0]
    dna = np.array(['ACGT'.index(c) for c in ''.join(ch for ch in txt if ch.isalpha()).upper()], dtype=np.int64)
    text = b''.join(subprocess.run(['pandoc', '-t', 'plain', f], capture_output=True, check=True).stdout
                    for f in sorted(glob.glob('/mnt/user-data/uploads/*.docx')))
    rand16 = np.frombuffer(random.Random(20261020).randbytes(1 << 17), dtype='<u2').astype(np.int64)
    ident16 = np.arange(1 << 16, dtype=np.int64); ident8 = np.arange(256, dtype=np.int64)
    return {'RING16': (R.astype(np.int64), P16, 4, 8, ser16), 'FIR': (fir, ident16, 4, 8, ser16),
            'DNA': (dna, np.array([3, 2, 1, 0], dtype=np.int64), 24, 32, serdna),
            'TEXT': (np.frombuffer(text, dtype=np.uint8).astype(np.int64), ident8, 8, 16, ser8),
            'RAND16': (rand16, ident16, 4, 8, ser16)}

# ------------------------------------------------------------------ DNA order mixture (ideal code length)
ORDERS = [1, 2, 3, 4, 6, 8, 10, 11, 12, 13, 14, 16, 18, 20, 22, 24]
def mixture_bits(x, ir, charged=None):
    M = len(ORDERS); tabs = [dict() for _ in ORDERS]; a = [0.5 if k <= 10 else 1 / 32 for k in ORDERS]
    masks = [(1 << (2 * k)) - 1 for k in ORDERS]; w = [1.0 / M] * M; share = 1 / 512
    h = 0; r = 0; KX = 24; bits = 0.0; xs = x
    for i, sym in enumerate(xs):
        ps = [0.0] * M; ctxs = [None] * M
        for m in range(M):
            k = ORDERS[m]
            if i >= k:
                c = h & masks[m]; ctxs[m] = c; cnt = tabs[m].get(c)
                ps[m] = (cnt[sym] + a[m]) / (cnt[4] + 4 * a[m]) if cnt is not None else 0.25
            else:
                ps[m] = 0.25
        p = sum(wm * pm for wm, pm in zip(w, ps))
        if charged is None or charged[i]: bits -= math.log2(p)
        w = [(1 - share) * wm * pm / p + share / M for wm, pm in zip(w, ps)]
        for m in range(M):
            c = ctxs[m]
            if c is not None:
                cnt = tabs[m].get(c)
                if cnt is None: cnt = tabs[m][c] = [0, 0, 0, 0, 0]
                cnt[sym] += 1; cnt[4] += 1
        h = ((h << 2) | sym) & ((1 << 48) - 1)
        r = (r >> 2) | ((3 - sym) << (2 * (KX - 1)))
        if ir:
            for m in range(M):
                k = ORDERS[m]
                if i >= k:
                    c = r >> (2 * (KX - k)); s2 = 3 - xs[i - k]
                    cnt = tabs[m].get(c)
                    if cnt is None: cnt = tabs[m][c] = [0, 0, 0, 0, 0]
                    cnt[s2] += 1; cnt[4] += 1
    return bits

if __name__ == '__main__':
    T = time.time(); print('seal verified 0805b5eb...0f3fc')
    D = datasets(); res = {'seal': hashlib.sha256(SEAL).hexdigest()}
    for name, (S, phi, k, lmin, ser) in D.items():
        r = run(name, S, phi, k, lmin, ser); res[name] = r
        print(f"{name:7s} {r['symbols']:8,} symbols  lzma raw {r['lzma_raw']:8,}  coder {r['size']:8,} ({r['ratio']:.4f})  forward-only {r['forward_only_ratio']:.4f}  "
              f"partner copies {r['partner_tokens']} cover {r['partner_coverage']:.4f} (longest {r['longest_partner']:,})  forward copies {r['forward_tokens']} cover {r['forward_coverage']:.4f}  exact {r['exact']}  ({r['seconds']:.1f}s)")
        if r['first_partner']: print(f"          first partner copy at {r['first_partner']['at']:,}, length {r['first_partner']['length']:,}, source [{r['first_partner']['source_start']:,}, ...)")
    g = res
    Q = {}
    rg = g['RING16']; Q['Q1'] = rg['tokens'] == 1 and rg['partner_tokens'] == 1 and rg['first_partner']['at'] == 32768 and rg['first_partner']['length'] == 32768 \
        and abs(rg['partner_coverage'] - 0.5) < 1e-12 and rg['ratio'] <= 0.56 and rg['forward_only_ratio'] >= 0.99
    Q['Q2'] = 0.49 <= g['FIR']['partner_coverage'] <= 0.52 and g['FIR']['ratio'] <= 0.62
    Q['Q3'] = g['DNA']['longest_partner'] == 26264 and abs(g['DNA']['ratio'] - 0.8317) <= 0.005
    Q['Q4'] = g['TEXT']['partner_coverage'] <= 0.01 and g['TEXT']['ratio'] >= 0.99 and g['RAND16']['tokens'] == 0 and 0.995 <= g['RAND16']['ratio'] <= 1.01
    Q['Q5'] = all(g[n]['exact'] for n in D)
    # Q6: the partner layered on a mixing model
    S = D['DNA'][0].tolist(); n = len(S)
    lit, tok = encode(D['DNA'][0], D['DNA'][1], 24, 32)
    charged = [True] * n; pos = 0
    for lr, typ, dist, L in tok:
        pos += lr
        for t in range(pos, pos + L): charged[t] = False
        pos += L
    tok_bits = 8 * len(varints([v for t in tok for v in t]))
    t1 = time.time()
    plain = mixture_bits(S, False); irb = mixture_bits(S, True)
    pp_plain = mixture_bits(S, False, charged) + tok_bits; pp_ir = mixture_bits(S, True, charged) + tok_bits
    m6 = {'plain_bits_per_base': plain / n, 'ir_bits_per_base': irb / n, 'pp_plain_bits_per_base': pp_plain / n, 'pp_ir_bits_per_base': pp_ir / n,
          'a_ir_over_plain': irb / plain, 'b_pp_plain_over_ir': pp_plain / irb, 'c_pp_ir_over_ir': pp_ir / irb,
          'unique_part_bits_per_base': (pp_ir - tok_bits) / sum(charged), 'seconds': time.time() - t1}
    res['Q6'] = m6
    Q['Q6'] = m6['a_ir_over_plain'] <= 0.88 and abs(m6['b_pp_plain_over_ir'] - 1) <= 0.03 and abs(m6['c_pp_ir_over_ir'] - 1) <= 0.03
    print(f"\nDNA order mixture (bits/base): plain {m6['plain_bits_per_base']:.4f}  IR-aware {m6['ir_bits_per_base']:.4f}  "
          f"partner pre-pass + plain {m6['pp_plain_bits_per_base']:.4f}  pre-pass + IR-aware {m6['pp_ir_bits_per_base']:.4f}  ({m6['seconds']:.0f}s)")
    print(f"   (a) IR/plain {m6['a_ir_over_plain']:.4f}   (b) pre-pass+plain / IR {m6['b_pp_plain_over_ir']:.4f}   (c) pre-pass+IR / IR {m6['c_pp_ir_over_ir']:.4f}   "
          f"unique part {m6['unique_part_bits_per_base']:.4f} b/base")
    print()
    for q, v in Q.items(): print(f"{q}: {'RUNS' if v else 'DEAD END'}")
    res['Q'] = Q; res['seconds'] = time.time() - T
    json.dump(res, open(os.path.join(HERE, 'partner_general_results.json'), 'w'), indent=2, default=lambda o: int(o) if isinstance(o, np.integer) else float(o))
    print(f"({res['seconds']:.0f}s)")
