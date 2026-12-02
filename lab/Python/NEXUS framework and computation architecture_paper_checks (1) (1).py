# Every numerical claim in "Value First, View Second" is executed here.
import itertools, math, cmath
import numpy as np
from math import comb, gcd
np.random.seed(0)
out = []
def say(*a):
    s = " ".join(str(x) for x in a); print(s); out.append(s)

# ---------- A0. the first run: one difference, repeated, equal neighbours fuse ----------
def push(stack, w):
    stack.append(w); c = 0
    while len(stack) > 1 and stack[-1] == stack[-2]:
        stack.pop(); stack[-1] *= 2; c += 1
    return c
st, moves, ok = [], [], True
for n in range(1, 257):
    moves.append(push(st, 1))
    ok &= st == [1 << i for i in reversed(range(n.bit_length())) if n >> i & 1]
def R(k): return [] if k == 0 else R(k - 1) + [k - 1] + R(k - 1)
say("A0 first run: stack shape = binary digits of n for n<=256:", ok,
    "| closures per arrival = R(k-1), new, R(k-1) (centre-out mirror):", all(moves[:2 ** k - 1] == R(k) for k in range(1, 9)),
    "| first 15:", "".join(map(str, moves[:15])))
def mu(n):
    r, p = 1, 2
    while p * p <= n:
        if n % p == 0:
            n //= p
            if n % p == 0: return 0
            r = -r
        p += 1
    return -r if n > 1 else r
newc = []
for n in range(1, 15):
    seen, prim = set(), 0
    for x in range(1 << n):
        if x in seen: continue
        o = {x}; y = ((x << 1) | (x >> (n - 1))) & ((1 << n) - 1)
        while y != x: o.add(y); y = ((y << 1) | (y >> (n - 1))) & ((1 << n) - 1)
        seen |= o; prim += len(o) == n
    newc.append(prim)
say("A0 new rings per length 1..14:", newc, "| formula agrees:",
    newc == [sum(mu(d) * 2 ** (n // d) for d in range(1, n + 1) if n % d == 0) // n for n in range(1, 15)])

# ---------- A. binary: rotation, poles, rings, compile tower ----------
def rot(x, n): return ((x << 1) | (x >> (n - 1))) & ((1 << n) - 1)
def orbit(x, n):
    o = [x]; y = rot(x, n)
    while y != x: o.append(y); y = rot(y, n)
    return o
for n in (6, 8, 12):
    fixed = [x for x in range(1 << n) if rot(x, n) == x]
    say(f"A1 n={n}: strings fixed by one rotation step:", [format(x, f'0{n}b') for x in fixed])
    free_iff_primitive = all((len(orbit(x, n)) == n) == all(
        x != (((x << d) | (x >> (n - d))) & ((1 << n) - 1)) for d in range(1, n)) for x in range(1 << n))
    say(f"A1 n={n}: orbit is free (all rotations distinct) exactly for primitive rings:", free_iff_primitive)
n = 12; seen = set(); bands = {}
for x in range(1 << n):
    if x in seen: continue
    o = orbit(x, n); seen |= set(o); k = bin(x).count('1')
    b = bands.setdefault(k, [0, 0, 0]); b[0] += len(o); b[1] += 1; b[2] += (len(o) == n)
say("A2 n=12 latitude k: points, rings, new rings")
for k in sorted(bands): say(f"   k={k:2d}", bands[k])
def canon(s): return min(s[i:] + s[:i] for i in range(len(s)))
tower = []
for n in range(1, 5):
    L = 1 << n; rs = set()
    for x in range(1 << L):
        s = format(x, f'0{L}b')
        if len({(s + s)[i:i + n] for i in range(L)}) == L: rs.add(canon(s))
    tower.append(sorted(rs))
say("A3 ways to compile a saturated layer into one ring, n=1..4:", [len(t) for t in tower],
    "| formula n=1..7:", [2 ** (2 ** (n - 1) - n) for n in range(1, 8)])
a, b = tower[2]
say("A3 n=3 rings:", a, b, "| mirror images:", canon(a[::-1]) == b,
    "| identical content (same 3-bit windows):", {(a + a)[i:i+3] for i in range(8)} == {(b + b)[i:i+3] for i in range(8)})
def debruijn(n):
    A = [0] * (n + 1); s = []
    def gen(t, p):
        if t > n:
            if n % p == 0: s.extend(A[1:p + 1])
        else:
            A[t] = A[t - p]; gen(t + 1, p)
            for j in range(A[t - p] + 1, 2): A[t] = j; gen(t + 1, t)
    gen(1, 1); return s
s = debruijn(8); L = len(s)
for k in (8, 6, 4, 2):
    cnt = {}
    for i in range(L):
        w = tuple(s[(i + j) % L] for j in range(k)); cnt[w] = cnt.get(w, 0) + 1
    say(f"A4 order-8 ring read with width {k}: every window occurs {set(cnt.values())} time(s) -> location known up to {2**(8-k)}")

# ---------- A5. setwise invariance of a complete binary layer ----------
# These are bijections of the complete set X_n = {0,1}^n. They may permute
# members, but their image of the whole layer is the same whole layer.
setwise_ok = True
for n in range(1, 9):
    X = set(range(1 << n))
    mask = (1 << n) - 1
    rotations = {rot(x, n) for x in X}
    complements = {x ^ mask for x in X}
    reversals = {int(format(x, f'0{n}b')[::-1], 2) for x in X}
    setwise_ok &= (rotations == X and complements == X and reversals == X)
say("A5 setwise invariance, n = 1..8: rotation, bitwise complement and positional reversal each map the complete layer onto itself:", setwise_ok)

# ---------- B. sphere topology ----------
def rho(n):  # Radon-Hurwitz
    v = 0
    while n % 2 == 0: n //= 2; v += 1
    c, d = v % 4, v // 4
    return 2 ** c + 8 * d
row = [(n, 1 + (-1) ** (n - 1), rho(n) - 1) for n in range(1, 65)]
say("B1 width n -> (Euler char of S^(n-1), independent gap-free flows):",
    [r for r in row if r[0] in (1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 16, 24, 32, 64)])
say("B1 widths whose sphere carries a full set of gap-free flows (n-1 of them):",
    [n for n, _, f in row if f == n - 1])
# the face rotation has gaps at the poles; its spin-1/2 lift never stops
pts = np.random.randn(20000, 4); pts /= np.linalg.norm(pts, axis=1, keepdims=True)
z1, z2 = pts[:, 0] + 1j * pts[:, 1], pts[:, 2] + 1j * pts[:, 3]
v1, v2 = -0.5j * z1, 0.5j * z2                       # generator of exp(-i t sigma_z/2)
speed = np.sqrt(np.abs(v1) ** 2 + np.abs(v2) ** 2)
bloch = np.stack([2 * (np.conj(z1) * z2).real, 2 * (np.conj(z1) * z2).imag, np.abs(z1) ** 2 - np.abs(z2) ** 2], 1)
face_speed = np.linalg.norm(np.cross([0, 0, 1], bloch), axis=1)
say(f"B2 inner (S^3) speed: min {speed.min():.6f} max {speed.max():.6f} | face (S^2) speed near poles:",
    f"{face_speed[np.abs(bloch[:, 2]) > 0.9999].max():.4f}, at equator: {face_speed[np.abs(bloch[:, 2]) < 1e-3].min():.4f}")

psi = np.stack([z1, z2], 1); vv = np.stack([v1, v2], 1)
hidden = np.abs(np.real(np.sum(np.conj(1j * psi) * vv, 1)))       # component along the phase direction
face = np.sqrt(np.maximum(speed ** 2 - hidden ** 2, 0))
say(f"B3 split of the motion: hidden = |cos(theta)|/2 within {np.abs(hidden - np.abs(bloch[:, 2]) / 2).max():.1e},",
    f"face = sin(theta)/2 within {np.abs(face - np.sqrt(1 - bloch[:, 2] ** 2) / 2).max():.1e}, total always 1/2")

# ---------- C. flux ----------
for l in range(4):
    cap = 2 * (2 * l + 1)
    tent = [min(k, cap - k) / 2 for k in range(cap + 1)]
    say(f"C1 l={l} (capacity {cap}) Hund max spin by filling k=0..{cap}:", tent)
try:
    from scipy.special import sph_harm_y
    Y = lambda l, m, th, ph: sph_harm_y(l, m, th, ph)
except ImportError:
    from scipy.special import sph_harm
    Y = lambda l, m, th, ph: sph_harm(m, l, ph, th)
th = np.random.uniform(0.05, np.pi - 0.05, 2000); ph = np.random.uniform(0, 2 * np.pi, 2000)
for l in (1, 2, 3):
    dens = sum(np.abs(Y(l, m, th, ph)) ** 2 for m in range(-l, l + 1))
    curr_full = sum(m * np.abs(Y(l, m, th, ph)) ** 2 for m in range(-l, l + 1)) / np.sin(th)
    curr_part = sum(m * np.abs(Y(l, m, th, ph)) ** 2 for m in range(1, l + 1)) / np.sin(th)
    pole = max(abs(Y(l, m, 1e-6, 0.3)) ** 2 for m in range(-l, l + 1) if m != 0)
    say(f"C2 l={l}: full subshell density spread {np.ptp(dens):.2e} (const {(2*l+1)/(4*np.pi):.4f}),"
        f" full net current max {np.abs(curr_full).max():.2e}, partial net current max {np.abs(curr_part).max():.3f},"
        f" m!=0 density at pole {pole:.2e}")
def spinor(t, p): return np.array([np.cos(t / 2), np.exp(1j * p) * np.sin(t / 2)])
for t in (0.3, 1.0, np.pi / 2, 2.0):
    N = 4000; ps = np.linspace(0, 2 * np.pi, N, endpoint=False)
    prod = 1 + 0j
    for i in range(N): prod *= np.vdot(spinor(t, ps[i]), spinor(t, ps[(i + 1) % N]))
    gam = -cmath.phase(prod); pred = -np.pi * (1 - np.cos(t))
    say(f"C3 loop at polar angle {t:.3f}: return phase {gam:+.6f}, minus half the solid angle {((pred + np.pi) % (2*np.pi)) - np.pi:+.6f}")
M = 120; T = np.linspace(1e-4, np.pi - 1e-4, M + 1); P = np.linspace(0, 2 * np.pi, M + 1)
def st(t, p): return spinor(t, p)
F = 0
for i in range(M):
    for j in range(M):
        a, b_, c, d = st(T[i], P[j]), st(T[i + 1], P[j]), st(T[i + 1], P[j + 1]), st(T[i], P[j + 1])
        F += cmath.phase(np.vdot(a, b_) * np.vdot(b_, c) * np.vdot(c, d) * np.vdot(d, a))
say(f"C4 total phase flux through the sphere of views / 2pi = {F/(2*np.pi):+.4f}")

# ---------- D. closures: value first, view second ----------
def closures(levels):  # levels: list of (energy, degeneracy); return cumulative counts with gaps
    levels = sorted(levels); cum = 0; res = []
    for i, (e, g) in enumerate(levels):
        cum += g
        gap = levels[i + 1][0] - e if i + 1 < len(levels) else 9e9
        res.append((cum, gap))
    return res
hyd = [2 * n * n for n in range(1, 6)]; say("D1 atoms, count by shell n:", list(itertools.accumulate(hyd)))
orbs = sorted([(n + l, n, l) for n in range(1, 8) for l in range(0, n)])
cum = 0; noble = []
for i, (nl, n_, l) in enumerate(orbs):
    cum += 2 * (2 * l + 1)
    if i + 1 < len(orbs) and orbs[i + 1][2] == 0 and cum <= 118: noble.append(cum)
say("D1 atoms, order by access (n+l, then n):", noble + [118])
def nuc_levels(kappa, mu, Nmax=8, ls=True):
    lev = []
    for N in range(Nmax + 1):
        for l in range(N % 2, N + 1, 2):
            for j2 in ((2 * l + 1, 2 * l - 1) if l > 0 else (1,)):
                lsv = (l / 2 if j2 == 2 * l + 1 else -(l + 1) / 2) if ls else 0
                e = N + 1.5 - kappa * (2 * lsv + mu * (l * (l + 1) - N * (N + 3) / 2))
                lev.append((e, j2 + 1))
    return sorted(lev)
def top_gaps(lev, k=7, cap=184):
    cum = 0; gs = []
    for i, (e, g) in enumerate(lev[:-1]):
        cum += g
        if cum <= cap: gs.append((lev[i + 1][0] - e, cum))
    return sorted(c for _, c in sorted(gs, reverse=True)[:k])
magic = [2, 8, 20, 28, 50, 82, 126]
grid = [(k / 1000, m / 100) for k in range(40, 111, 2) for m in range(0, 71, 2)]
hits = [(k, m) for k, m in grid if top_gaps(nuc_levels(k, m)) == magic]
say(f"D2 nuclei: {len(hits)} of {len(grid)} uniform (kappa, mu) pairs give exactly the observed magic numbers;",
    f"kappa {min(h[0] for h in hits)}-{max(h[0] for h in hits)}, mu {min(h[1] for h in hits)}-{max(h[1] for h in hits)}")
k0, m0 = 0.068, 0.34
say("D2 nuclei, count only (no surface, no spin-orbit):", top_gaps(nuc_levels(0, 0)))
say("D2 nuclei, + surface/access term:", top_gaps(nuc_levels(k0, m0, ls=False)))
say("D2 nuclei, + spin-orbit (view):", top_gaps(nuc_levels(k0, m0)))
from scipy.optimize import brentq
from scipy.special import spherical_jn
wl = []
for l in range(0, 9):
    f = lambda x: spherical_jn(l, x); xs = np.linspace(0.5, 25, 5000); vals = f(xs)
    roots = [brentq(f, xs[i], xs[i + 1]) for i in range(len(xs) - 1) if vals[i] * vals[i + 1] < 0]
    for r in roots: wl.append((r * r, 2 * (2 * l + 1), l))
wl.sort(); cum = 0; rows = []
for i, (e, g, l) in enumerate(wl):
    cum += g; rel = (wl[i + 1][0] - e) / e if i + 1 < len(wl) else 9
    rows.append((cum, round(rel, 3)))
say("D3 metal cluster, hard-wall sphere (access at the surface): cumulative with relative gap:",
    [r for r in rows if r[0] <= 140])
osc = list(itertools.accumulate((N + 1) * (N + 2) for N in range(6)))
say("D3 same particles, soft (oscillator) count only:", osc)
dot = list(itertools.accumulate(2 * (N + 1) for N in range(5)))
half = [dot[i] + (N + 2) for i, N in enumerate(range(0, 4))]
say("D4 2D quantum dot, closures:", dot[:4], "| half-filled shells (max spin):", [c + (2 * (N + 2)) // 2 for c, N in zip(dot[:3], range(3))])

say("D5 harmonics of degree n-1 on the hidden 3-sphere (Fock): dims", [n * n for n in range(1, 6)],
    "| x2 for spin:", [2 * n * n for n in range(1, 6)], "| oscillator level N holds (N+1)(N+2):", [(N + 1) * (N + 2) for N in range(6)])

# ---------- E. limited collision ----------
tet = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]]) / np.sqrt(3)
def bstate(v):
    t = math.acos(v[2]); p = math.atan2(v[1], v[0]); return spinor(t, p)
ov = {float(round(abs(np.vdot(bstate(tet[i]), bstate(tet[j]))) ** 2, 6)) for i in range(4) for j in range(4) if i < j}
say("E1 qubit tetrahedron: state overlaps", ov, "| Bloch dot", {float(round(tet[i] @ tet[j], 6)) for i in range(4) for j in range(i + 1, 4)},
    "| angle", round(math.degrees(math.acos(-1 / 3)), 2), "deg (carbon sp3)")
eps = np.zeros((3, 3, 3))
for p in itertools.permutations(range(3)):
    sgn = round(np.linalg.det(np.eye(3)[list(p)])); eps[p] = sgn
Z = np.random.randn(3, 3) + 1j * np.random.randn(3, 3); U, _ = np.linalg.qr(Z); U /= np.linalg.det(U) ** (1 / 3)
eps2 = np.einsum('ia,jb,kc,abc->ijk', U, U, U, eps)
say("E2 one of each colour: unchanged under a random SU(3):", np.allclose(eps2, eps), "| ways to fill 3 slots with 3 distinct fermions:", 1)
open('checks_output.txt', 'w').write("\n".join(out))
