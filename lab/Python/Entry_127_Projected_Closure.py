"""Transient degree five and retained degree four in the multilinear Boolean ring.

Python 3.10+ standard library. Run this file directly or paste it into one Jupyter
cell. It regenerates the two previously published Entry 127 formulas. For each it
computes the complete prolongation/projection passes (including the final zero
pass) and checks the result against a direct restricted-degree-five closure.

Variable indices start at zero. The clause sign 1 denotes a positive literal.
Peak memory and time grow with both the top-degree border and the row ranks.
"""

import argparse
import hashlib
import sys
from collections import deque
from itertools import combinations
from math import comb
from random import Random


PREDICTION = (
    'On the two fixed Entry 127 draws, iterate V -> (V + sum_i x_i V) intersect R_<=4, with a full pass after stabilization.'
    ' Predict one new quartic dimension in pass one, zero in pass two, for both draws, and exact equality of the retained subspaces with the low-degree block of the independent restricted PC5 closure.'
    ' The way home is mutual row-space inclusion (or canonical normal forms for both bases), not agreement of ranks alone.'
    ' The formula identities and one-pass gains are already known.'
    ' Dimensions confined to degree five are unpredicted.\n'
)
PREDICTION_SHA256 = "f8caba647a41fe44ea8ff46deb450b9fc276dca966dcdefdde4ff7f685cd8741"


def bit_indices(word):
    while word:
        bit = word & -word
        yield bit.bit_length() - 1
        word ^= bit


def add_row(basis, row):
    """Insert into an echelon basis keyed by the highest nonzero bit."""
    while row:
        pivot = row.bit_length() - 1
        if pivot not in basis:
            basis[pivot] = row
            return pivot
        row ^= basis[pivot]
    return None


def canonical(basis):
    """Canonical reduced echelon basis, even when free columns interleave pivots."""
    reduced = {}
    for pivot in sorted(basis):
        row = basis[pivot]
        tail = row ^ (1 << pivot)
        while tail:
            leading = tail.bit_length() - 1
            if leading in reduced:
                row ^= reduced[leading]
            tail = row & ((1 << leading) - 1)
        reduced[pivot] = row
    return reduced


def formula(n):
    seed, earlier_n, earlier_count, position = {20: (1271, 16, 8, 5), 24: (1273, 20, 40, 40)}[n]
    rng = Random(seed)

    def draw(width):
        return [[(v, rng.randint(0, 1)) for v in rng.sample(range(width), 3)]
                for _ in range(round(4.26 * width))]

    for _ in range(earlier_count):
        draw(earlier_n)
    for _ in range(position):
        clauses = draw(n)
    return clauses


def falsifier(clause):
    terms = {0}
    for variable, positive in clause:
        shifted = {m | (1 << variable) for m in terms}
        terms = shifted ^ terms if positive else shifted
    return terms


class Monomials:
    def __init__(self, n, degree):
        self.n = n
        self.words = []
        self.end = []
        for d in range(degree + 1):
            for subset in combinations(range(n), d):
                self.words.append(sum(1 << v for v in subset))
            self.end.append(len(self.words))
        self.index = {m: i for i, m in enumerate(self.words)}


def direct_closure(space, clauses, degree, reverse=False, initial_rows=()):
    """Independent forward saturation. Multiply only inputs of degree < degree."""
    low_end = space.end[degree - 1]
    variable_order = list(range(space.n))
    if reverse:
        variable_order.reverse()
    shifts = [[space.index[m | (1 << v)] for m in space.words[:low_end]]
              for v in range(space.n)]
    basis = {}
    ready = deque()

    def insert(row):
        pivot = add_row(basis, row)
        if pivot is not None and pivot < low_end:
            ready.append(basis[pivot])

    for row in initial_rows:
        insert(row)
    for clause in (reversed(clauses) if reverse else clauses):
        insert(sum(1 << space.index[m] for m in falsifier(clause)))
    while ready:
        row = ready.pop() if reverse else ready.popleft()
        inputs = list(bit_indices(row))
        for v in variable_order:
            product = 0
            for i in inputs:
                product ^= 1 << shifts[v][i]
            insert(product)
    return basis


def projection_pass(space, retained, degree=4):
    """Image of the entire left kernel of the high block, modulo retained rows.

    With RREF pivot h, the input relation is h + normal(h). Use short coordinates
    for the quotient R_{<=degree}/V. High coordinates are ordered above them.
    Complete Gaussian elimination of every variable multiple leaves exactly the
    projected consequences as pivots in the low block. Zero high coefficients
    can arise from combinations of arbitrarily many lifted rows.
    """
    reduced = canonical(retained)
    limit = space.end[degree]
    free = [i for i in range(limit) if i not in reduced]
    normal = [0] * limit
    for j, i in enumerate(free):
        normal[i] = 1 << j
    for h, row in reduced.items():
        for i in bit_indices(row ^ (1 << h)):
            normal[h] ^= normal[i]

    low_width = len(free)
    # The value contains only the tail of each pivot to avoid storing a long
    # singleton word for every high pivot. These data expire at end of pass.
    transient = {}
    for variable in range(space.n):
        bit = 1 << variable

        def image(index):
            target = space.index[space.words[index] | bit]
            if target < limit:
                return normal[target]
            return 1 << (low_width + target - limit)

        free_images = [image(i) for i in free]
        lifted_normals = {0: 0}
        for h in reduced:
            remainder = normal[h]
            if remainder not in lifted_normals:
                out = 0
                for j in bit_indices(remainder):
                    out ^= free_images[j]
                lifted_normals[remainder] = out
            row = image(h) ^ lifted_normals[remainder]
            while row:
                pivot = row.bit_length() - 1
                tail = row ^ (1 << pivot)
                if pivot not in transient:
                    transient[pivot] = tail
                    break
                row = tail ^ transient[pivot]

    additions = []
    for pivot, tail in transient.items():
        if pivot < low_width:
            row = (1 << pivot) | tail
            additions.append(sum(1 << free[j] for j in bit_indices(row)))
    high_rank = len(transient) - len(additions)
    return additions, high_rank


def projected_closure(space, clauses):
    retained = direct_closure(space, clauses, 4)
    history = []
    while True:
        additions, high_rank = projection_pass(space, retained)
        history.append((len(retained), len(additions), high_rank))
        if not additions:
            return canonical(retained), history
        for row in additions:
            if add_row(retained, row) is None:
                raise ArithmeticError("The projected basis included a dependent row.")


def digest(basis, width):
    byte_width = (width + 7) // 8
    h = hashlib.sha256()
    for pivot in sorted(basis):
        h.update(basis[pivot].to_bytes(byte_width, "little"))
    return h.hexdigest()


def replay(n):
    space = Monomials(n, 5)
    clauses = formula(n)
    retained, history = projected_closure(space, clauses)
    for i, (rank, gain, high) in enumerate(history, start=1):
        print(f"n={n} pass={i} rank_in={rank} low_gain={gain} high_rank={high}", flush=True)

    # At a fixed point the direct five-space is V + sum_i x_i V. The rank of
    # its homogeneous high image is high, and its low intersection is V.
    high_rank = history[-1][2]
    reconstructed_rank = len(retained) + high_rank
    # Independently rederive the quartic seed from the original clauses in
    # reverse order. Its reduced rows are redundant, sound lemmas for the raw
    # five-degree calculation. No row inferred by projection is supplied.
    # Seeding before multiplying avoids a large number of dense transients.
    quartic_seed = canonical(direct_closure(space, clauses, 4, reverse=True))
    direct = direct_closure(space, clauses, 5, initial_rows=quartic_seed.values())
    low = canonical({p: row for p, row in direct.items() if p < space.end[4]})
    if low != retained or len(direct) != reconstructed_rank:
        raise ArithmeticError("Projected and direct row spaces differ.")
    if [gain for _, gain, _ in history] != [1, 0]:
        raise ArithmeticError("Fixed-point pass counts differ from the Entry 127 prediction.")
    high_only_dual = comb(n, 5) - high_rank
    print(f"  equal low RREFs=True, retained rank={len(retained)}, "
          f"low nullity={space.end[4] - len(retained)}")
    print(f"  full restricted PC5 rank={len(direct)}/{space.end[5]}, "
          f"nullity={space.end[5] - len(direct)}, high-only dual dimensions={high_only_dual}")
    print(f"  canonical low SHA-256={digest(retained, space.end[4])}", flush=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("width", type=int, nargs="*", help="published widths: 20 and/or 24")
    args = parser.parse_args(argv)
    if hashlib.sha256(PREDICTION.encode()).hexdigest() != PREDICTION_SHA256:
        raise ValueError("Prediction text differs from its recorded digest.")
    print("Prediction SHA-256", PREDICTION_SHA256, flush=True)
    for n in args.width or [20, 24]:
        if n not in (20, 24):
            parser.error("The recorded fixtures have widths 20 and 24.")
        replay(n)


if __name__ == "__main__":
    main([] if "ipykernel" in sys.modules else None)
