"""NEXUS fixed-frame turn-lane address audit.

Demonstrates *candidate addressing*, not a protein-fold predictor.
Uses only declared run endpoints and a 4-residue k=4 propagation block;
4 residues is the alpha-helix H-bond offset, not a complete 3.6-residue turn.
No experimental protein or coordinates are read.
"""
from collections import Counter


def lane_cell(i, j, previous_end, next_start, block=4):
    """Return coarse lane registers and residual crease shift."""
    assert i <= previous_end and j >= next_start
    old_lane = (previous_end - i) // block
    new_lane = (j - next_start) // block
    return old_lane, new_lane, new_lane - old_lane, i + j - previous_end - next_start


def run(previous=(10, 29), following=(33, 52), block=4):
    a, e = previous
    s, b = following
    assert a <= e < s <= b and block > 0
    c = e + s
    pairs = [(i, j) for i in range(a, e + 1) for j in range(s, b + 1)]
    print(f"Fixed frame: earlier {previous}, later {following}; crease S0={c}")
    print(f"Using fixed block width {block}; eligible unordered cross-run pairs: {len(pairs)}")
    print("Declared candidate readers — NOT experimentally confirmed contacts:")
    by_shift = {}
    for delta in (-1, 0, 1):
        group = [(i, j) for i, j in pairs if lane_cell(i, j, e, s, block)[2] == delta]
        by_shift[delta] = set(group)
        offsets = Counter(i + j - c for i, j in group)
        print(f"  lane delta {delta:+d}: {len(group)} cells; offsets "
              f"[{min(offsets):+d},{max(offsets):+d}]")
        print("    shift histogram:", ", ".join(f"{k:+d}:{v}" for k,v in sorted(offsets.items())))
    exact = {(i,c-i) for i in range(a, e+1) if s<=c-i<=b}
    same = by_shift[0]
    adjacent = set.union(*by_shift.values())
    print(f"Residue-crease exact candidates: {len(exact)}")
    print(f"Same-block candidates: {len(same)}")
    print(f"Same or adjacent-block candidates: {len(adjacent)}")
    print(f"Unconstrained fixed frame cells: {len(pairs)}")
    assert exact <= same <= adjacent
    assert (len(exact), len(same), len(adjacent)) == (20,80,208)
    assert -5 not in {i+j-c for i,j in same}
    assert -5 in {i+j-c for i,j in adjacent}
    assert 2 in {i+j-c for i,j in adjacent}
    print("RESULT: a +/- one-block shift covers -5 through +2, but candidate"
          " count grows from 20 to 208. A selector is still needed.")

    print("\nNATIVE R2 PHASE PAIRING: one candidate per residue per block offset")
    # Four phase positions are the two-bit alphabet; the canonical native
    # partner P2 is exactly (3-p). This is a declared phase-interface choice,
    # not established molecular torsion or a validated physical contact.
    def p2(phase):
        assert 0 <= phase < 4
        return phase ^ 3

    phase_sets = {}
    for delta in (-1,0,1):
        contacts=set()
        for i in range(a,e+1):
            r_old=e-i
            old_block, old_phase=divmod(r_old,4)
            r_new=4*(old_block+delta)+p2(old_phase)
            j=s+r_new
            if s<=j<=b:
                contacts.add((i,j))
        assert contacts <= by_shift[delta]
        hist=Counter(i+j-c for i,j in contacts)
        phase_sets[delta]=contacts
        print(f"  phase P2, turn delta {delta:+d}: {len(contacts):>2} candidate pairs"
              f"; S-c shifts = {dict(sorted(hist.items()))}")
    assert tuple(map(lambda d:len(phase_sets[d]),(-1,0,1))) == (16,20,16)
    assert len(set.union(*phase_sets.values())) == 52
    assert -5 in {i+j-c for i,j in phase_sets[-1]}
    assert 2 not in {i+j-c for group in phase_sets.values() for i,j in group}
    print("  All 3 branch choices: 52 candidate pairs, versus 208 for loose block matching")
    print("  IMPORTANT: P2 phase pairing only permits ODD S-c offsets; observed +2")
    print("  is excluded. A phase offset/interface beyond P2 is needed, or the")
    print("  P2 phase-partner assumption is wrong for the helix case.")

    print("\nSECOND NATIVE PHASE READER: T2^2 o P2")
    # Native R2 = 00, 10, 01, 11 (numeric addresses 0, 2, 1, 3)
    native_r2 = [0, 2, 1, 3]
    successor = {native_r2[t]:native_r2[(t+1)%4] for t in range(4)}
    def t2sq(x):
        return successor[successor[x]]
    assert all(t2sq(p2(k)) == (k ^ 2) for k in range(4))
    second_sets={}
    for delta in (-1,0,1):
        contacts=set()
        for i in range(a,e+1):
            r=e-i
            u,phase=divmod(r,4)
            j=s+4*(u+delta)+t2sq(p2(phase))
            if s<=j<=b:
                contacts.add((i,j))
        second_sets[delta]=contacts
        hist=Counter(i+j-c for i,j in contacts)
        print(f"  T2^2 o P2, turn delta {delta:+d}: {len(contacts):>2} pairs "
              f"S-c = {dict(sorted(hist.items()))}")
    assert tuple(len(second_sets[d]) for d in (-1,0,1))==(16,20,16)
    assert 2 in {i+j-c for group in second_sets.values() for i,j in group}
    both=set.union(*phase_sets.values(), *second_sets.values())
    assert len(both)==104
    print("  P2 or T2^2P2 across three block registers: 104 pairs, vs 208")
    print("  Both offset parities covered using EXISTING R2 native operators;")
    print("  which branch and register execute is an OPEN selection rule.")

    print("\nADD IDENTITY PHASE (NO PHASE CHANGE): the actual old crease rule")
    identity_sets={}
    for delta in (-1,0,1):
        contacts=set()
        for i in range(a,e+1):
            r=e-i
            u,phase=divmod(r,4)
            j=s+4*(u+delta)+phase
            if s<=j<=b:
                contacts.add((i,j))
        identity_sets[delta]=contacts
        shifts=sorted({i+j-c for i,j in contacts})
        print(f"  identity phase, turn delta {delta:+d}: {len(contacts)} pairs;"
              f" S-c = {shifts}")
    assert identity_sets[0] == exact
    all_three=set.union(*phase_sets.values(),*second_sets.values(),*identity_sets.values())
    assert len(all_three)==156
    shifts={i+j-c for i,j in all_three}
    assert set(range(-7,8)) <= shifts
    print(f"  I, P2, T2^2P2 times 3 turn registers = {len(all_three)} candidates")
    print("  These cover EVERY offset -7..+7, including the reported -5..+2.")
    print("  But this is a candidate ADDRESS GENERATOR, not a selector.")
    print("ALL ASSERTIONS PASSED")


if __name__ == '__main__':
    run()
