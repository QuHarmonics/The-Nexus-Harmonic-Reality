#!/usr/bin/env python3
"""NEXUS §181: exact finite verification of the native ring as a transition table.

No random samples, no external input files. Deterministic integer operations only.
Requires sympy for exact T,C permutation group orders. All checks print output.

Scopes:
- ring/transition/facing, n=2..8 (2n-bit tables, max 65,536 entries)
- tau/P facing closure, n=2..8
- second-order composable transition pairs, n=2..4
- native successor facing exceptions, n=2..12
- T,C permutation group order, n=2..6 (exact Schreier-Sims)

The output asserts finite facts only; it does not claim a physical distance law.
"""
from math import ceil, factorial
from sympy.combinatorics import Permutation, PermutationGroup


def reverse_bits(x, width):
    return int(format(x, f"0{width}b")[::-1], 2)


def complement(x, width):
    return x ^ ((1 << width) - 1)


def partner(x, width):
    j = reverse_bits(x, width)
    return j if j != x else complement(x, width)


def native_ring(width):
    """Partner-ordered native ring, including the equatorial seam."""
    assert width >= 2
    size = 1 << width
    reps = sorted(x for x in range(size) if x < partner(x, width))
    assert len(reps) == size // 2
    out = (reps[:-1] + [partner(reps[-1], width), reps[-1]]
           + [partner(x, width) for x in reversed(reps[:-1])])
    assert len(out) == size and len(set(out)) == size
    assert all(out[size - 1 - a] == partner(out[a], width)
               for a in range(size))
    return out


def tau(x, width):
    mask = (1 << width) - 1
    return ((x << 1) & mask) | (1 ^ (x >> (width - 1)))


def facing_pair(x, y, width):
    """Partner in the 2n-bit table; returns (x', y', exception)."""
    joined = (x << width) | y
    face = partner(joined, 2 * width)
    return face >> width, face & ((1 << width) - 1), \
           reverse_bits(joined, 2 * width) == joined


def report_table_and_graph(width):
    ring2 = native_ring(2 * width)
    n = 1 << width
    assert len(ring2) == n * n
    # Whole-table check, not a sample: all 2^(2n) bit words appear once.
    seen = bytearray(n * n)
    for word in ring2:
        assert not seen[word]
        seen[word] = 1
    assert all(seen)
    print(f"TABLE n={width:2d}  R_(2n) entries={len(ring2):6d} "
          f"ordered pairs={n*n:6d}  coverage=PASS")

    # A graph of a deterministic operator contains exactly one pair per input.
    rank2 = {word: i for i, word in enumerate(ring2)}
    for name, op in (("tau", tau), ("P", partner)):
        graph = {(x << width) | op(x, width) for x in range(n)}
        assert len(graph) == n
        faces = {partner(word, 2 * width) for word in graph}
        assert graph == faces
        left = sum(rank2[word] < (len(ring2) // 2) for word in graph)
        right = n - left
        assert left == right == n // 2
        print(f"GRAPH n={width:2d} op={name:3s} edges={n:4d} "
              f"facing_closed=PASS hemispheres={left}/{right}")


def report_second_order(width):
    """R_(4n): all ordered edge pairs; only y == u compose as a path."""
    n = 1 << width
    full = native_ring(4 * width)
    m = n - 1
    composable = 0
    for word in full:
        # word = (x | y | u | v) as four n-bit sections.
        y = (word >> (2 * width)) & m
        u = (word >> width) & m
        composable += (y == u)
    total = len(full)
    expected = n ** 3
    assert total == n ** 4 and composable == expected
    print(f"SECOND_ORDER n={width:2d} edge_pairs={total:6d} "
          f"composable={composable:6d} "
          f"noncomposable={total-composable:6d} PASS")


def report_successor(width):
    ring = native_ring(width)
    n = len(ring)
    loc = {v: i for i, v in enumerate(ring)}
    P = lambda x: partner(x, width)
    palindrome = lambda x: reverse_bits(x, width) == x
    bad_indices = []
    # Test every native-successor edge against its opposite slot.
    for i, x in enumerate(ring):
        y = ring[(i + 1) % n]
        xp, yp, is_table_pal = facing_pair(x, y, width)
        if ring[(loc[xp] + 1) % n] != yp:
            bad_indices.append(i)
    expected = 2 * (1 << ceil(width / 2))
    assert len(bad_indices) == expected, (width, len(bad_indices), expected)
    # Exact claimed localization: incident to an n-bit palindrome or center seam.
    predicted = {i for i, x in enumerate(ring)
                 if palindrome(x) or palindrome(ring[(i + 1) % n])}
    predicted.add(n // 2 - 1)
    assert set(bad_indices) == predicted
    print(f"SUCCESSOR n={width:2d} edges={n:5d} exceptions={len(bad_indices):4d} "
          f"formula={expected:4d} palindrome_incidence+seam=PASS")


def report_group(width):
    ring = native_ring(width)
    n = len(ring)
    pos = {word: i for i, word in enumerate(ring)}
    # Permutations act on n-bit WORDS, not merely on rank labels.
    successors = [ring[(pos[x] + 1) % n] for x in range(n)]
    complements = [complement(x, width) for x in range(n)]
    g = PermutationGroup(Permutation(successors), Permutation(complements))
    actual, target = g.order(), factorial(n)
    assert actual == target if width >= 3 else actual == 8
    print(f"GROUP n={width:2d} degree={n:3d} order={actual} "
          f"symmetric_group={'YES' if actual == target else 'NO'}")


def main():
    print('NEXUS §181 — deterministic native ring transition-table verifier')
    print('No sampling; exact exhaustive finite checks. 0-based addresses.')
    print('Facing law: nonpalindrome x|y -> J(y)|J(x); palindrome -> C(x)|C(y).')
    print('SECTION A: complete (2n)-bit transition tables and operator closure')
    for n in range(2, 9):
        report_table_and_graph(n)
    print('SECTION A2: second-order table and interface composability')
    for n in range(2, 5):
        report_second_order(n)
    print('SECTION B: native successor exceptions (all 2^n edges)')
    for n in range(2, 13):
        report_successor(n)
    print('SECTION C: exact permutation groups generated by T and C')
    for n in range(2, 7):
        report_group(n)
    print('RESULT: ALL ASSERTIONS PASSED in these declared finite ranges.')
    print('NOTE: group order for n=7..12 and physical route distances NOT checked.')


if __name__ == '__main__':
    main()
