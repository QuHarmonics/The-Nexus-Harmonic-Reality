"""Exhaustive audit of the even -> odd -> even NEXUS ring lift.

The script reconstructs the canonical representative set from the declared
partner involution, then checks whether two outputs per odd-width
representative partition every representative at the next even width.

For even L, an odd-width representative y has a unique decomposition
    y = A m B,  x = AB,
where x is a canonical representative of width L and m is the middle bit.
The two width-(L+2) representatives are:

  continuation: canon(m x m)
  new frame:    0 P_L^m(x) 1

Fixed-width binary words are represented as integers; leading zeroes are
implicit and widths are always passed explicitly to the partner function.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


def reverse_table(width: int) -> list[int]:
    """Build all fixed-width bit reversals in O(2**width) operations."""
    count = 1 << width
    rev = [0] * count
    high_bit = 1 << (width - 1)
    for x in range(1, count):
        rev[x] = (rev[x >> 1] >> 1) | (high_bit if x & 1 else 0)
    return rev


def reverse_bits(x: int, width: int) -> int:
    out = 0
    for _ in range(width):
        out = (out << 1) | (x & 1)
        x >>= 1
    return out


def partner(x: int, width: int, rev_table: list[int] | None = None) -> int:
    rev = rev_table[x] if rev_table is not None else reverse_bits(x, width)
    return rev if rev != x else ((1 << width) - 1) ^ x


def is_representative(x: int, width: int, rev_table: list[int] | None = None) -> bool:
    rev = rev_table[x] if rev_table is not None else reverse_bits(x, width)
    # One member per partner pair: smaller word, including complement branch
    # for palindromes (where the smaller member starts with zero).
    return x < rev or (x == rev and ((x >> (width - 1)) & 1) == 0)


def representatives(width: int, rev_table: list[int] | None = None) -> list[int]:
    return [x for x in range(1 << width) if is_representative(x, width, rev_table)]


def split_middle(y: int, odd_width: int) -> tuple[int, int]:
    """Return (x, m) where y = A m B and x = A B; odd_width is odd."""
    even_width = odd_width - 1
    h = even_width // 2
    A = y >> (h + 1)
    m = (y >> h) & 1
    B = y & ((1 << h) - 1)
    return (A << h) | B, m


def canonicalize(x: int, width: int, rev_table: list[int] | None = None) -> int:
    return min(x, partner(x, width, rev_table))


def lift_outputs(x: int, m: int, width: int) -> tuple[int, int]:
    """Two width-(L+2) representatives from (x,m), for even width L.

    A = canon(m || x || m): same-end continuation. For m=1 this is the
    existing pad law; for m=0 it is the zero-ended continuation.
    B = 0 || P_L^m(x) || 1: the new mixed-end frame. Since x ranges over
    representatives, choosing x or P(x) with m covers every length-L core.
    """
    next_width = width + 2
    # m || x || m
    raw_A = (m << (width + 1)) | (x << 1) | m
    A = canonicalize(raw_A, next_width)

    # 0 || (x if m=0 else P_L(x)) || 1. Leading zero is implicit.
    core = partner(x, width) if m else x
    B = (core << 1) | 1
    return A, B


def main() -> None:
    results = []
    for L in range(2, 19, 2):
        rev_lower = reverse_table(L)
        rev_odd = reverse_table(L + 1)
        rev_target = reverse_table(L + 2)
        lower_reps = representatives(L, rev_lower)
        lower_rep_set = set(lower_reps)
        odd_reps = representatives(L + 1, rev_odd)
        target_reps = set(representatives(L + 2, rev_target))

        # Lemma A: deleting the odd word's middle bit maps onto each lower
        # representative exactly twice, once for each middle bit.
        fibers = []
        for y in odd_reps:
            x, m = split_middle(y, L + 1)
            assert x in lower_rep_set, (L, y, x, m)
            fibers.append((x, m))
        assert set(fibers) == {(x, m) for x in lower_reps for m in (0, 1)}
        assert len(fibers) == len(set(fibers)) == len(odd_reps)
        assert len(odd_reps) == 1 << L

        continuation = []
        new_frame = []
        for x, m in fibers:
            # Inline the lift with the precomputed reversal table for speed.
            next_width = L + 2
            raw_A = (m << (L + 1)) | (x << 1) | m
            A = canonicalize(raw_A, next_width, rev_target)
            core = partner(x, L, rev_lower) if m else x
            B = (core << 1) | 1
            continuation.append(A)
            new_frame.append(B)

            # Exact branch identities:
            if m == 0:
                # x is already canonical, so 0 || x || 0 is canonical.
                assert A == x << 1
            else:
                # m=1 is exactly canon(1 || x || 1), the stated pad law.
                raw = (1 << (L + 1)) | (x << 1) | 1
                assert A == canonicalize(raw, L + 2)

            # New-frame words always have fixed outer digits 0,1 and are
            # canonical because they are lexicographically below their reverse.
            assert is_representative(B, L + 2)
            assert (B >> (L + 1)) == 0
            assert (B & 1) == 1

        # The equal-end branch and mixed-end branch are disjoint and each is
        # injective. Together they must be the complete next-even rep set.
        assert len(continuation) == len(set(continuation)) == 1 << L
        assert len(new_frame) == len(set(new_frame)) == 1 << L
        assert set(continuation).isdisjoint(set(new_frame))
        assert set(continuation) | set(new_frame) == target_reps
        assert len(target_reps) == 1 << (L + 1)

        # Partner completion recovers the entire next ring state space.
        all_words = set(target_reps)
        all_words |= {partner(x, L + 2, rev_target) for x in target_reps}
        assert len(all_words) == 1 << (L + 2)

        results.append({
            "even_width_L": L,
            "odd_width_representatives": len(odd_reps),
            "continuation_outputs": len(set(continuation)),
            "new_frame_outputs": len(set(new_frame)),
            "next_even_representatives": len(target_reps),
            "full_next_ring_words_after_partner_completion": len(all_words),
            "status": "PASS",
        })

    print(json.dumps({
        "claim": "odd representative + its middle bit yields two next-even representatives",
        "widths_tested": [r["even_width_L"] for r in results],
        "all_tests_passed": True,
        "results": results,
    }, indent=2))


if __name__ == "__main__":
    main()
