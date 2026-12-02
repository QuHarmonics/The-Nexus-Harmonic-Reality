#!/usr/bin/env python3
"""
nexus_e088_forgetting.py
QuHarmonics Research Group - Dean A. Kulik (ORCID 0009-0003-3128-8828)
Entry 88a: does the signed tree of uncrossings forget?

Every exchange of two neighbouring wires is split by the ring's exchange of a pair, S = I - E, where S swaps the
two wires and E = I - S = 2 x (singlet projector). k exchanges give a tree of 2^k signed stems. Here the stems are
run as a DAG: after each layer, stems that are the same operator up to a scalar are merged onto one bus (their
coefficients add), and buses whose coefficients sum to zero are dropped (phase cancellation). The frontier is the
number of buses alive after a layer; the span is the rank of the buses, the least number of shared buses that
carries them all as linear combinations.

Measured on bare wires and with a gate after every exchange: XOR phase (polarity inverter on three wires), XOR
check (keep one parity of three wires), 2-SAT clause (mute 1 of 4), 3-SAT clause (mute 1 of 8), and a generic
integer diagonal gate on three wires (control). The outside symmetries are tested on every bus: the Hadamard
on every wire at once, H^(x)n, and the wire-weight operator W = number of 1s.

Dependencies: Python 3.9+, NumPy.
"""
import hashlib
import math
import time
from collections import OrderedDict

import numpy as np

PREDICTIONS_TEXT = """\
NEXUS E088a FORGETTING PROBE - PRE-RUN SEALED PREDICTIONS (Claude, 24 November 2026)
F1 Bare wires: at every layer the DAG frontier is at most the Catalan number C_n (14, 42, 132 at n = 4, 5, 6),
   the span equals the frontier, every bus commutes with H^(x)n and with W, and the merged sum equals the routed
   permutation exactly. The forgetting is the Temperley-Lieb algebra TL_n(2), the commutant of the symmetry that
   acts on every wire at once (Schur-Weyl duality).
F2 The braid s1 s2 s1 = s2 s1 s2: each side expands into 8 signed stems that merge into the same 5 = C_3 buses.
F3 With diagonal gates of any kind (XOR phase, XOR check, 2-SAT, 3-SAT, generic) every bus still commutes with W,
   so the span is at most C(2n, n) (70, 252, 924); the buses stop commuting with H^(x)n; the frontier passes C_n.
F4 The span cap does not separate XOR, 2-SAT and 3-SAT gates: all three sit under the same cap C(2n, n).
"""
PREDICTION_SHA256 = hashlib.sha256(PREDICTIONS_TEXT.encode("utf-8")).hexdigest()
SEED = 20261124
PRIME = 2147483647


def header(t):
    print()
    print("=" * 100)
    print(t)
    print("=" * 100)


# ------------------------------------------------------------------------------------------------ operators
def basis_bits(n):
    idx = np.arange(1 << n)
    return np.array([(idx >> (n - 1 - w)) & 1 for w in range(n)])   # bits[w][state], wire 0 = most significant


def swap_matrix(n, i):
    """Permutation matrix exchanging wires i and i + 1."""
    N = 1 << n
    b = basis_bits(n)
    M = np.zeros((N, N), dtype=np.int64)
    for s in range(N):
        t = s
        bi, bj = b[i][s], b[i + 1][s]
        if bi != bj:
            t = s ^ (1 << (n - 1 - i)) ^ (1 << (n - 2 - i))
        M[t, s] = 1
    return M


def diag_gate(n, wires, table):
    """Diagonal gate: entry table[bits of the state on `wires`]."""
    b = basis_bits(n)
    idx = np.zeros(1 << n, dtype=np.int64)
    for w in wires:
        idx = idx * 2 + b[w]
    return np.diag(np.array([table[v] for v in idx], dtype=np.int64))


def hadamard_all(n):
    H = np.array([[1, 1], [1, -1]], dtype=np.int64)
    out = np.array([[1]], dtype=np.int64)
    for _ in range(n):
        out = np.kron(out, H)
    return out


def weight_op(n):
    return np.diag(basis_bits(n).sum(axis=0).astype(np.int64))


def canon(M):
    """M = scale * C with C primitive (gcd 1) and first nonzero entry positive. Returns (key, scale, C)."""
    flat = M.ravel()
    nz = np.flatnonzero(flat)
    if nz.size == 0:
        return None, 0, None
    g = int(np.gcd.reduce(np.abs(flat[nz])))
    if flat[nz[0]] < 0:
        g = -g
    C = M // g
    return C.tobytes(), g, C


def rank_mod_p(rows, p=PRIME):
    A = np.array(rows, dtype=np.int64) % p
    n_rows, n_cols = A.shape
    r = 0
    for c in range(n_cols):
        if r == n_rows:
            break
        nz = np.flatnonzero(A[r:, c])
        if nz.size == 0:
            continue
        i = r + int(nz[0])
        if i != r:
            A[[r, i], c:] = A[[i, r], c:]
        A[r, c:] = (A[r, c:] * pow(int(A[r, c]), p - 2, p)) % p
        below = r + 1 + np.flatnonzero(A[r + 1:, c])
        if below.size:
            A[below, c:] = (A[below, c:] - (A[below, c][:, None] * A[r, c:][None, :]) % p) % p
        r += 1
    return r


# ------------------------------------------------------------------------------------------------ the DAG run
def run_dag(n, layers, checkpoints, cap=6000, snap_at=None):
    """layers: list of (exchange position i, gate matrix or None). Each layer maps X to G (I - E_i) X, split as
    X -> G X and X -> -G E_i X. Returns per-checkpoint stats and the final buses."""
    N = 1 << n
    I = np.eye(N, dtype=np.int64)
    buses = OrderedDict()
    key, s, C = canon(I)
    buses[key] = [C, 1]
    merges = cancels = annihilated = 0
    stats = []
    snapshot = None
    direct = I.astype(object)
    for j, (i, G) in enumerate(layers, start=1):
        S = swap_matrix(n, i)
        E = I - S
        GI = I if G is None else G
        GE = E if G is None else G @ E
        direct = GI.astype(object).dot(S.astype(object)).dot(direct)
        new = OrderedDict()
        for C0, c0 in buses.values():
            for B, sgn in ((GI, 1), (GE, -1)):
                Y = B @ C0
                k2, s2, C2 = canon(Y)
                if k2 is None:
                    annihilated += 1
                    continue
                if k2 in new:
                    merges += 1
                    new[k2][1] += sgn * c0 * s2
                else:
                    new[k2] = [C2, sgn * c0 * s2]
        alive = OrderedDict()
        for k2, (C2, c2) in new.items():
            if c2 == 0:
                cancels += 1
            else:
                alive[k2] = [C2, c2]
        buses = alive
        if j in checkpoints:
            stats.append((j, len(buses), merges, cancels, annihilated))
        if snap_at is not None and j == snap_at:
            snapshot = [C for C, _ in buses.values()]
        if len(buses) > cap:
            stats.append((j, len(buses), merges, cancels, annihilated))
            return stats, buses, None, snapshot
    total = np.zeros((N, N), dtype=object)
    for C, c in buses.values():
        total = total + c * C.astype(object)
    return stats, buses, bool(np.all(total == direct.astype(object))), snapshot


def surviving_states(n, layers):
    """Input basis states that the whole gated circuit keeps alive: the nonzero columns of its operator."""
    N = 1 << n
    M = np.eye(N, dtype=np.int64)
    for i, G in layers:
        M = swap_matrix(n, i) @ M
        if G is not None:
            M = G @ M
    return int(np.count_nonzero(np.any(M != 0, axis=0)))


def symmetry_counts(n, buses):
    H = hadamard_all(n)
    W = weight_op(n)
    h = sum(1 for C, _ in buses.values() if np.array_equal(H @ C, C @ H))
    w = sum(1 for C, _ in buses.values() if np.array_equal(W @ C, C @ W))
    return h, w


def span_rank(mats, n):
    """Rank of the buses as vectors. Every bus measured here commutes with W, so its entries sit on pairs of basis
    states of equal weight; the rank is taken on those C(2n, n) coordinates (checked: no entry lies outside)."""
    if not mats:
        return 0
    b = basis_bits(n).sum(axis=0)
    support = (b[:, None] == b[None, :]).ravel()
    rows = []
    for C in mats:
        v = C.ravel()
        assert not np.any(v[~support]), "entry outside the equal-weight support"
        rows.append(v[support])
    return rank_mod_p(rows)


# ------------------------------------------------------------------------------------------------ experiments
def braid_example():
    header("E1  The braid s1 s2 s1 = s2 s1 s2 on three bare wires")
    for word in ((0, 1, 0), (1, 0, 1)):
        layers = [(i, None) for i in word]
        stats, buses, ok, _ = run_dag(3, layers, {3})
        name = " ".join(f"s{i + 1}" for i in word)
        print(f"   {name}: 2^3 = 8 signed stems -> {len(buses)} buses after merging; merges {stats[-1][2]},"
              f" cancellations {stats[-1][3]}; merged sum = routed permutation: {ok}")
    b1 = run_dag(3, [(0, None), (1, None), (0, None)], {3})[1]
    b2 = run_dag(3, [(1, None), (0, None), (1, None)], {3})[1]
    same = set(b1.keys()) == set(b2.keys())
    coeff_same = same and all(b1[k][1] == b2[k][1] for k in b1)
    print(f"   both sides land on the same buses: {same}; with the same coefficients: {coeff_same};"
          f" Catalan C_3 = {math.comb(6, 3) // 4}")


def planted_gate(n, rng, kind, planted):
    """A gate on three (or two) neighbouring wires that keeps the planted basis state alive."""
    ar = 2 if kind == "2-SAT clause" else 3
    start = int(rng.integers(0, n - ar + 1))
    wires = list(range(start, start + ar))
    cur = 0
    for w in wires:
        cur = cur * 2 + ((planted >> (n - 1 - w)) & 1)
    if kind == "XOR phase":
        table = [(-1) ** (bin(v).count("1") % 2) for v in range(8)]
    elif kind == "XOR check":
        par = bin(cur).count("1") % 2
        table = [1 if bin(v).count("1") % 2 == par else 0 for v in range(8)]
    elif kind in ("2-SAT clause", "3-SAT clause"):
        choices = [v for v in range(1 << ar) if v != cur]
        dead = choices[int(rng.integers(0, len(choices)))]
        table = [0 if v == dead else 1 for v in range(1 << ar)]
    elif kind == "generic":
        table = [int(a) for a in rng.integers(1, 6, size=8)]
    else:
        raise ValueError(kind)
    return diag_gate(n, wires, table)


def swap_state(n, s, i):
    bi, bj = (s >> (n - 1 - i)) & 1, (s >> (n - 2 - i)) & 1
    return s ^ (1 << (n - 1 - i)) ^ (1 << (n - 2 - i)) if bi != bj else s


def main_runs():
    header("E2  Frontier of the DAG, span of the buses, and the outside symmetries")
    kinds = ["bare", "XOR phase", "XOR check", "2-SAT clause", "3-SAT clause", "generic"]
    print("   frontier = buses alive after merging identical stems and dropping cancelled ones; the tree has 2^k stems.")
    print("   Gates are planted: each keeps one moving basis state alive, so no circuit is zero by contradiction.")
    print("   Runs stop when the frontier passes 6000 buses (marked >). States alive: input basis states the whole")
    print("   gated circuit keeps, the solution count of the routed formula.")
    rows = []
    for n in (4, 5, 6, 7):
        rng = np.random.default_rng(SEED + n)
        positions = [int(p) for p in rng.integers(0, n - 1, size=32)]
        cat, cen = math.comb(2 * n, n) // (n + 1), math.comb(2 * n, n)
        for kind in kinds:
            if n == 7 and kind != "bare":
                continue
            grng = np.random.default_rng(SEED + 100 * n + kinds.index(kind))
            k = 32 if kind == "bare" else 24
            planted = int(grng.integers(0, 1 << n))
            layers = []
            for j in range(k):
                i = positions[j]
                planted = swap_state(n, planted, i)
                G = None if kind == "bare" else planted_gate(n, grng, kind, planted)
                layers.append((i, G))
            checkpoints = set(range(4, k + 1, 4))
            stats, buses, ok, snap = run_dag(n, layers, checkpoints, cap=6000, snap_at=12)
            stopped = ok is None
            fr = ", ".join(str(t[1]) for t in stats)
            if stopped:
                fr = ", ".join(str(t[1]) for t in stats[:-1]) + f", >{6000} at k={stats[-1][0]}"
            last = stats[-1]
            h, w = symmetry_counts(n, buses)
            sr = span_rank(snap, n) if snap is not None else 0
            nb = len(buses)
            alive = surviving_states(n, layers)
            rows.append((n, kind, k, fr, last, sr, cat, cen, h, w, nb, stopped, ok, alive))
    print()
    print("   (a) frontier after every 4 crossings")
    print("   n | gate         |  k | tree stems | states alive | frontier at k = 4, 8, 12, ...")
    for n, kind, k, fr, *rest in rows:
        alive = rest[-1]
        print(f"   {n} | {kind:<12} | {k:>2} | {2 ** k:>10} | {str(alive) + ' of ' + str(1 << n):>12} | {fr}")
    print()
    print("   (b) merges, cancellations, stems sent to zero (by a gate or by E), span, caps and outside symmetries")
    print("   n | gate         | merges | cancels | killed | span@12 | C_n | C(2n,n) | H-commuting | W-commuting | exact")
    for n, kind, k, fr, last, sr, cat, cen, h, w, nb, stopped, ok, alive in rows:
        print(f"   {n} | {kind:<12} | {last[2]:>6} | {last[3]:>7} | {last[4]:>6} | {sr:>7} | {cat:>3} | {cen:>7} |"
              f" {str(h) + '/' + str(nb):>11} | {str(w) + '/' + str(nb):>11} | {'stopped' if stopped else ok}")

if __name__ == "__main__":
    t_start = time.time()
    header("E088a sealed predictions")
    print(PREDICTIONS_TEXT.rstrip())
    print(f"sha256 of the prediction text: {PREDICTION_SHA256}")
    braid_example()
    main_runs()
    print()
    print(f"total run time {time.time() - t_start:.1f} s")
