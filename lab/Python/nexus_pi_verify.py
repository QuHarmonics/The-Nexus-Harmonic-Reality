#!/usr/bin/env python3
"""
Counting, the Square Rule, and pi on Native Binary Rings
Dean A. Kulik — QuHarmonics Research Group

Self-contained, single-cell-compatible executable audit for Entries 1–7.
Dependencies: Python >=3.9 and numpy. This file is also the sole code cell
of the companion Jupyter notebook. All assertions execute, not just print.

IMPORTANT distinctions:
- Native numeric ring and the exactly nested sibling tower are different orders.
- The hemisphere ADDRESS indicator is not the literal representative flag at
  the native equatorial seam.
- The first harmonic is dominant but not the only component of the indicator.
- C1 -> unbounded widths is a PULL, not an established implication.

Corrections to user-supplied Entry-7 script:
1. Stable lower root lambda/(2+sqrt(4-lambda)) replaces 2-sqrt(4-lambda).
2. The end-of-loop polygon calculation uses lambda at width 11, not 12.
3. Broken-palindrome inverse uses b1=MSB(h_odd), not b xor MSB(h_odd).
4. Comments distinguish R* orientation and the twofold real spectral eigenspace.
"""
import math
from collections import Counter
import numpy as np


def heading(label):
    print("\n" + "=" * 78 + "\n" + label + "\n" + "=" * 78)


def J(x, n):
    y = 0
    for _ in range(n):
        y = (y << 1) | (x & 1)
        x >>= 1
    return y


def C(x, n):
    return x ^ ((1 << n) - 1)


def P(x, n):
    return C(x, n) if J(x, n) == x else J(x, n)


def native_ring(n):
    reps = sorted(w for w in range(1 << n) if w < P(w, n))
    assert len(reps) == (1 << (n - 1))
    reps[-1] = P(reps[-1], n)     # Native equatorial seam swap.
    return reps + [P(r, n) for r in reversed(reps)]


# -----------------------------------------------------------------------------
# CELL 1 — Counted and measured p-circles
# -----------------------------------------------------------------------------
heading("CELL 1 — Counted versus measured p-circles")


def compute_pi_p(p, steps=250000):
    """Half the self-p-norm perimeter of |x|^p+|y|^p=1.

    Via eightfold symmetry, integrate x=0 to 2^(-1/p) and multiply by 4.
    This integral evaluates to pi_p, NOT the Euclidean circumference unless p=2.
    """
    if p == 1 or math.isinf(p):
        return 4.0
    x_max = 2.0 ** (-1.0 / p)
    dx = x_max / steps
    x = (np.arange(steps, dtype=np.float64) + 0.5) * dx
    slope_p = x ** (p * (p - 1.0)) / (1.0 - x ** p) ** (p - 1.0)
    return float(4.0 * np.sum((1.0 + slope_p) ** (1.0 / p)) * dx)


benchmarks = {
    1.0: 4.0, 1.5: 3.259768, 1.9: 3.144641, 2.0: 3.141593,
    2.1: 3.144088, 3.0: 3.259768, 10.0: 3.733961,
    math.inf: 4.0,
}
for p, benchmark in benchmarks.items():
    value = compute_pi_p(p)
    assert abs(value - benchmark) < 1.4e-6, (p, value, benchmark)
    print(f"p={p:>5}  pi_p={value:.9f}")
assert abs(compute_pi_p(2) - math.pi) < 2e-7
print("RUNS: all eight pi_p benchmarks; the strict global minimum is literature-supported (Adler–Tanton).")


# -----------------------------------------------------------------------------
# CELL 2 — Reader rigidity / distinct role of linearity
# -----------------------------------------------------------------------------
heading("CELL 2 — Linear mirror reader and norm rigidity")
Z = np.array([[1.0, 0.0], [0.0, -1.0]])
Not = np.array([[0.0, 1.0], [1.0, 0.0]])
W = np.array([[1.0, 1.0], [1.0, -1.0]])
H = W / math.sqrt(2.0)
I2 = np.eye(2)
assert np.array_equal(W @ W, 2 * I2)
assert np.allclose(H @ H, I2)
assert np.allclose(H @ Z, Not @ H)
assert np.allclose(H @ Not, Z @ H)
assert np.allclose(H @ Z @ H, Not)

# Independent linear-algebra check: all R intertwining Z <-> Not form span{W}.
# Both equations are linear in the four entries of R.
constraint = []
for B, D in ((Z, Not), (Not, Z)):
    for row in range(2):
        for col in range(2):
            coeffs = []
            for slot in range(4):
                E = np.zeros((2, 2)); E.flat[slot] = 1
                coeffs.append((E @ B - D @ E)[row, col])
            constraint.append(coeffs)
rank = np.linalg.matrix_rank(np.asarray(constraint))
assert rank == 3 and np.linalg.norm(np.asarray(constraint) @ W.reshape(4)) < 1e-12
print("Intertwiner solution space dimension: 1; R = alpha W")


def norm_p(x, p):
    return np.max(np.abs(x)) if math.isinf(p) else np.sum(np.abs(x) ** p) ** (1.0 / p)

for p in (1.0, 1.5, 1.9, 2.0, 2.1, 3.0, 10.0, math.inf):
    axis = np.array([1.0, 0.0])
    image_norm = norm_p(H @ axis, p)
    expected = 2 ** ((0.0 if math.isinf(p) else 1.0 / p) - 0.5)
    assert abs(image_norm - expected) < 1e-13
    if p == 2:
        assert abs(image_norm - 1.0) < 1e-13
    else:
        assert abs(image_norm - 1.0) > 1e-3
    print(f"p={p:>5}  ||H e0||_p={image_norm:.9f}  rigid={p==2}")

# State-dependent normalizing readers return twice but violate additivity.
def F_p(v, p):
    wv = W @ v
    return wv / norm_p(wv, p)
for p in (1, 2, 3, math.inf):
    v = np.array([1.0, 0.0]); u = np.array([0.0, 1.0])
    assert np.allclose(F_p(F_p(v, p), p), v)
    assert not np.allclose(F_p(2*v, p), 2*F_p(v, p))
print("RUNS: the fixed linear involution is an ell_p isometry only at p=2; a nonlinear return does not imply additivity.")


# -----------------------------------------------------------------------------
# CELL 3 — Read direction and state-space compression
# -----------------------------------------------------------------------------
heading("CELL 3 — Outside-in versus left-to-right comparison memory")


def rep_memory_peak(n, order):
    table = np.array([1 if w < P(w, n) else 0 for w in range(1 << n)], dtype=np.uint8)
    table = table.reshape([2] * n).transpose(order)
    return max(len(np.unique(table.reshape(1 << k, 1 << (n - k)), axis=0))
               for k in range(n + 1))

for n in (6, 8, 10, 12, 14):
    lr = list(range(n))
    oi = [i for j in range(n // 2) for i in (j, n - 1 - j)]
    left = rep_memory_peak(n, lr)
    outside = rep_memory_peak(n, oi)
    assert left == (1 << (n // 2)) and outside == 6
    print(f"width={n:2d}  left-to-right={left:4d}  outside-in={outside}")
R90 = Not @ Z
assert np.allclose(R90 @ R90, -I2)
assert np.allclose(R90.T @ R90, I2)
for p in (1., 1.5, 2., 3., math.inf):
    for v in (np.array([1., 2.]), np.array([-3., 5.])):
        assert abs(norm_p(R90 @ v, p) - norm_p(v, p)) < 1e-12
print("RUNS: 90-degree signed-coordinate permutation is rigid for every ell_p; the 22.5-degree H is not.")


# -----------------------------------------------------------------------------
# CELL 4 — Spectral Archimedes tower and exact Fourier weights
# -----------------------------------------------------------------------------
heading("CELL 4 — Two mirror operators, exact eigenvalue split, and pi")

# D=J-G; D^T D=L=2I-T-T^-1. Dense independent spot checks.
for n in range(2, 9):
    N = 1 << n
    Jm = np.zeros((N, N)); Gm = np.zeros((N, N))
    for a in range(N):
        Jm[(N-1-a) % N, a] = 1.0
        Gm[(N-2-a) % N, a] = 1.0
    D = Jm - Gm
    Tm = Jm @ Gm
    L = D.T @ D
    assert np.array_equal(L, 2 * np.eye(N) - Tm - Tm.T)
    assert np.array_equal(2 * np.eye(N) - Tm @ Tm - (Tm @ Tm).T,
                          L @ (4 * np.eye(N) - L))
    mineig = float(np.linalg.eigvalsh(L)[1])
    # Numeric benchmark only: math.pi is NOT used to construct L or the recurrence.
    expected = 4 * math.sin(math.pi / N) ** 2
    assert abs(mineig - expected) < 1e-10
    print(f"n={n:2d} N={N:3d}  eigenvalue via mirror matrices={mineig:.12f}")

# The odd-harmonic spectral tree starts with the two width-2 values lambda=2.
# The lower root is rationalized to avoid catastrophic subtraction near zero.
lam_tree = [2., 2.]
results = []
for n in range(2, 12):
    N = 1 << n
    assert len(lam_tree) == N // 2
    parseval = sum(16. / (N * N * lk) for lk in lam_tree)
    assert abs(parseval - 1.) < 1e-12, (n, parseval)
    if n <= 8:
        h = np.r_[np.ones(N//2), -np.ones(N//2)]
        hhat = np.fft.fft(h) / N
        got = sorted((abs(hhat[k])**2 for k in range(1, N, 2)), reverse=True)
        predicted = sorted((16. / (N*N*lk) for lk in lam_tree), reverse=True)
        assert np.allclose(got, predicted, rtol=1e-12, atol=1e-12)
        assert np.max(np.abs(hhat[::2])) < 1e-12
        # Of the discrete odd-frequency pairs, only +/-1 have one lobe per half.
        positive_half = []
        for k in range(1, N, 2):
            f = np.sin(2*math.pi*k*(np.arange(N//2)+0.5)/N)
            if np.all(f > 0) or np.all(f < 0):
                positive_half.append(k)
        assert positive_half == [1, N-1]
    lam = min(lam_tree)
    b = (N/2) * math.sqrt(lam)
    a = N * math.sqrt(lam / (4-lam))
    assert b < math.pi < a
    if n > 2:
        old_a, old_b = results[-1][2:4]
        assert abs(a - (2*old_a*old_b/(old_a+old_b))) < 1e-9
        assert abs(b - math.sqrt(a*old_b)) < 1e-9
    pair_weight = 32. / (N*N*lam)  # k=1 and k=N-1, not a single mode.
    results.append((n, N, a, b, pair_weight))
    print(f"n={n:2d} N={N:5d}  inscribed={b:.9f}  circumscribed={a:.9f}  first-pair weight={pair_weight:.8%}")
    next_tree = []
    for lk in lam_tree:
        root = math.sqrt(4 - lk)
        low = lk / (2 + root)
        high = 2 + root
        assert abs(low * high - lk) < 3e-15
        next_tree.extend((low, high))
    lam_tree = next_tree
n_last, N_last, a_last, b_last, pair_last = results[-1]
assert n_last == 11 and N_last == 2048
assert abs(a_last - math.pi) < 3e-6
assert abs(b_last - math.pi) < 2e-6
assert abs(pair_last - 8/(math.pi*math.pi)) < 1e-6
print("RUNS: stable reciprocal tree, Parseval, hemisphere spectrum, Archimedes recurrence, and bounds.")


# -----------------------------------------------------------------------------
# CELL 5 — Even-to-odd seam carry and all-width exact-halving tower
# -----------------------------------------------------------------------------
heading("CELL 5 — Explicit seam carry and all-width exact-halving sibling tower")


def Pi_even_to_odd(w, k):
    m = k - 1; mask_m = (1 << m) - 1
    h = (w >> (k + 1)) & mask_m
    b1 = (w >> k) & 1
    b0 = (w >> (k - 1)) & 1
    r = w & mask_m
    if b1 == b0:
        return (h << k) | (b1 << m) | r
    jh = J(h, m)
    if r != jh:
        b = b1 if ((h << m) | r) < ((J(r, m) << m) | jh) else b0
        return (h << k) | (b << m) | r
    msb_h = (h >> (m - 1)) & 1
    s = b1 ^ msb_h
    flip = mask_m if s else 0
    return ((h ^ flip) << k) | (s << m) | (r ^ flip)


def sigma_k(x, k):
    """Swap the two coarse facing orbits for the unequal-center branch."""
    n = 2*k - 1
    v = ((1 << n) - 1) ^ (1 << (k - 1))   # palindrome 1^(k-1)0 1^(k-1)
    u = ((1 << n) - 1) ^ (1 << k)         # coarse turn representative 1^(k-2)0 1^k
    pu, pv = P(u, n), P(v, n)
    return {v:pu, pu:v, pv:u, u:pv}.get(x, x)


def Pi_sharp(w, k):
    p = Pi_even_to_odd(w, k)
    return sigma_k(p, k) if (((w >> k) ^ (w >> (k-1))) & 1) else p


def w_same(x, k):
    m = k - 1; mask = (1 << m) - 1
    h = (x >> k) & mask; b = (x >> m) & 1; r = x & mask
    return (h << (k+1)) | (b << k) | (b << (k-1)) | r


def w_diff(x, k):
    """Correct unequal-center inverse; broken-palindrome b1=MSB(h_odd)."""
    m = k-1; mask = (1 << m)-1
    h = (x >> k) & mask; b = (x >> m) & 1; r = x & mask
    jh = J(h, m)
    if r != jh:
        if ((h << m) | r) < ((J(r,m) << m) | jh):
            b1, b0 = b, 1^b
        else:
            b1, b0 = 1^b, b
        return (h << (k+1)) | (b1 << k) | (b0 << (k-1)) | r
    msb_h = (h >> (m-1)) & 1
    flip = mask if b else 0
    b1 = msb_h
    b0 = 1 ^ b1
    return ((h^flip) << (k+1)) | (b1 << k) | (b0 << (k-1)) | (r^flip)


def w_diff_sharp(x, k):
    return w_diff(sigma_k(x, k), k)


def pi_center_odd(w, k):
    return ((w >> (k+1)) << k) | (w & ((1 << k)-1))

# Direct exact inversion and P-commutation checks for the local even->odd map.
for k in range(2, 8):
    nf=2*k; nc=2*k-1; N=1<<nf
    same_count=Counter(); diff_count=Counter()
    for w in range(N):
        coarse=Pi_even_to_odd(w,k)
        assert Pi_even_to_odd(P(w,nf),k) == P(coarse,nc)
        assert (w<P(w,nf)) == (coarse<P(coarse,nc))
        if ((w>>k) & 1) == ((w>>(k-1))&1):
            same_count[coarse]+=1
        else:
            diff_count[coarse]+=1
    assert len(same_count)==len(diff_count)==(1<<nc)
    assert set(same_count.values())==set(diff_count.values())=={1}
    for x in range(1<<nc):
        assert Pi_even_to_odd(w_same(x,k),k)==x
        assert Pi_even_to_odd(w_diff(x,k),k)==x
        assert w_same(x,k)!=w_diff(x,k)
    print(f"n={nf:2d}->{nc:2d}  P commute, sheet, two fibers, inverses: PASS")

# Pass A: rebuild each even width from a native coarse odd ring; near-native sheet.
for k in range(2,9):
    nf=2*k; nc=nf-1; N=1<<nf
    coarse=native_ring(nc); native=native_ring(nf)
    first=[]
    for x in coarse[:(1 << (nc-1))]:
        first.extend((w_same(x,k), w_diff_sharp(x,k)))
    lifted=first + [P(w,nf) for w in reversed(first)]
    assert len(lifted)==N and len(set(lifted))==N
    assert all(Pi_sharp(lifted[a],k)==coarse[a//2] for a in range(N))
    assert (lifted[N//2-1],lifted[N//2])==(native[N//2-1],native[N//2])
    different=[a for a in range(N) if (lifted[a]<P(lifted[a],nf)) != (native[a]<P(native[a],nf))]
    assert different == [N//2-2,N//2+1]
    print(f"Pass A n={nf:2d}: exact halving {N}/{N}, sheet exceptions {different}")

# Pass B: all widths in one global tower: root four-quarter sheet stays encoded.
tower={2:[0,2,1,3]}
root=tower[2]
for n in range(3,15):
    N=1<<n; k=n//2; prev=tower[n-1]; first=[]
    for x in prev[:(1 << (n-2))]:
        if n % 2:
            h=x>>k; r=x&((1<<k)-1)
            first.extend(((h<<(k+1))|r, (h<<(k+1))|(1<<k)|r))
        else:
            first.extend((w_same(x,k),w_diff(x,k)))
    fine=first + [P(w,n) for w in reversed(first)]
    tower[n]=fine
    assert len(set(fine))==N and fine[0]==0 and fine[-1]==N-1
    assert all(fine[N-1-a] == P(fine[a],n) for a in range(N))
    if n%2:
        assert all(pi_center_odd(fine[a],k)==prev[a//2] for a in range(N))
    else:
        assert all(Pi_even_to_odd(fine[a],k)==prev[a//2] for a in range(N))
    native=native_ring(n)
    sheet=[int(w<P(w,n)) for w in fine]
    expected=[int(root[a>>(n-2)]<P(root[a>>(n-2)],2)) for a in range(N)]
    assert sheet==expected
    diffs=sum(int(sheet[a] != int(native[a]<P(native[a],n))) for a in range(N))
    assert diffs == (1<<(n-1))-2
    print(f"Pass B n={n:2d}: exact halving {N}/{N}, sheet diff vs native={diffs}")

print("\n"+"="*78)
print("ALL FIVE CELLS PASSED. Exact identities STAND; bounded checks RUN.")
print("C1 -> mandatory unbounded width remains PULL; no claim that finite cycling forces growth.")
print("="*78)
