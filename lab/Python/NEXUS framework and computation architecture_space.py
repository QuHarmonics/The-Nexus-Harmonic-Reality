"""The ever-running compiler space, derived exhaustively.

Nothing is chosen here. At each width we enumerate EVERY possible reader
(every function from two arrivals to an output) and keep only what the
constraints force:

  C1  runs the moment it can     -> a reader is a total function, no waiting
  C2  hard wall                  -> an arrived object is never rewritten;
                                    a new arrival can only be READ against it
  C3  pure difference            -> the reader of "new against old" must not
                                    favour either side (symmetric) and must
                                    not hide either side (invertible in each
                                    argument: given old and output, new is
                                    recoverable, and vice versa)

Then we look at what that forced reader merges (saturation), and enumerate
every possible minimal "keeper" of what it merged.
"""
from itertools import product
from collections import Counter

def latin_symmetric_readers(n):
    """All f: n x n -> n, symmetric and a bijection in each argument
    (commutative Latin squares on labels 0..n-1). Backtracking."""
    cells = [(i, j) for i in range(n) for j in range(i, n)]
    out = []
    grid = [[None] * n for _ in range(n)]
    def ok(i, j, v):
        for k in range(n):
            if grid[i][k] == v or grid[k][j] == v:
                return False
            if grid[j][k] == v or grid[k][i] == v:
                return False
        return True
    def go(idx):
        if idx == len(cells):
            out.append(tuple(tuple(r) for r in grid))
            return
        i, j = cells[idx]
        for v in range(n):
            if ok(i, j, v):
                grid[i][j] = grid[j][i] = v
                go(idx + 1)
                grid[i][j] = grid[j][i] = None
    go(0)
    return out

def has_identity(f, n):
    return [e for e in range(n) if all(f[e][x] == x for x in range(n))]

def is_assoc(f, n):
    return all(f[f[a][b]][c] == f[a][f[b][c]]
               for a in range(n) for b in range(n) for c in range(n))

def fibers(f, n):
    """What the reader merges: output value -> list of input pairs."""
    fb = {}
    for a, b in product(range(n), repeat=2):
        fb.setdefault(f[a][b], []).append((a, b))
    return fb

def keepers(f, n):
    """Every g: n x n -> n such that the pair (f, g) separates more than f
    alone. Classify: does (f,g) become injective (nothing merged at all)?
    Is g symmetric (favours neither side) or not?"""
    res = Counter()
    examples = {}
    base_classes = len(set(f[a][b] for a, b in product(range(n), repeat=2)))
    for table in product(range(n), repeat=n * n):
        g = [table[i * n:(i + 1) * n] for i in range(n)]
        outs = set((f[a][b], g[a][b]) for a, b in product(range(n), repeat=2))
        if len(outs) <= base_classes:
            continue
        sym = all(g[a][b] == g[b][a] for a in range(n) for b in range(n))
        inj = len(outs) == n * n
        key = ("symmetric" if sym else "asymmetric",
               "injective" if inj else "still merges")
        res[key] += 1
        examples.setdefault(key, g)
    return res, examples

def show(n):
    print(f"\n=========== width: {n} symbols ===========")
    R = latin_symmetric_readers(n)
    print(f"pure-difference readers (C1-C3): {len(R)}")
    for f in R:
        ids = has_identity(f, n)
        print("  reader:", [list(r) for r in f],
              "identity:", ids, "associative:", is_assoc(f, n))
    f = R[0]
    fb = fibers(f, n)
    sizes = sorted(len(v) for v in fb.values())
    print(f"saturation of reader {[list(r) for r in f]}: {n*n} arrivals -> "
          f"{len(fb)} readings, fiber sizes {sizes}")
    if n == 2:
        res, ex = keepers(f, n)
        print("every possible keeper of what it merged:")
        for k, c in sorted(res.items()):
            print(f"  {k}: {c} keepers, e.g. {[list(r) for r in ex[k]]}")

if __name__ == "__main__":
    for n in (2, 3, 4):
        show(n)
