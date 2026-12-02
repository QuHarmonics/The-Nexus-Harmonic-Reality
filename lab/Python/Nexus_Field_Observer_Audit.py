"""Independent finite audit of Kulik's field tick and outer-mirror reader.
Requires Python 3 and NumPy. Run as a script or paste as one notebook cell.
Equations: From One Inverter to Matter §§2.5, 10–11; Two Ladders §4.3.
The field observation is the entire labelled array, sampled once per tick.
"""

from collections import Counter
import numpy as np


def low_parity(word):
    return (word ^ (word >> 1)) & 1


def shear(word):
    return word ^ (low_parity(word) << 2)


def face(word):
    return shear(word) ^ 7


representatives = (0, 1, 3, 5)
pair_index = np.zeros(8, dtype=int)
on_facing_side = np.zeros(8, dtype=bool)
for index, position in enumerate(representatives):
    pair_index[position] = pair_index[face(position)] = index
    on_facing_side[face(position)] = True


def cell(field, position):
    local = (field >> (3 * pair_index[position])) & 7
    return np.where(on_facing_side[position], shear(local), local)


def tick(state):
    position, carried, field = state & 7, (state >> 3) & 7, state >> 6
    read = cell(field, position) ^ carried
    write = face(read)
    increment = np.where(on_facing_side[position], shear(write), write)
    updated = field ^ (increment << (3 * pair_index[position]))
    return (updated << 6) | (write << 3) | (position ^ read)


def observer_audit():
    state = np.arange(1 << 18)
    successor = tick(state)
    assert np.unique(successor).size == len(state)
    position, carried, field = state & 7, (state >> 3) & 7, state >> 6
    gauge_partner = (field << 6) | (shear(carried) << 3) | face(position)
    assert np.array_equal(successor[gauge_partner], gauge_partner[successor])

    charge = low_parity(position).copy()
    for j in range(4):
        charge ^= low_parity((field >> (3 * j)) & 7)
    assert np.array_equal(charge, charge[successor])
    residue = low_parity(cell(field, position) ^ carried)

    seen = np.zeros(len(state), dtype=bool)
    residue_cycles = 0
    half_periods = Counter()
    for initial in state:
        if seen[initial]:
            continue
        orbit = []
        current = initial
        while not seen[current]:
            seen[current] = True
            orbit.append(current)
            current = successor[current]
        assert current == initial
        length = len(orbit)
        events = int(residue[orbit].sum())
        assert events % 4 == 0
        if events:
            residue_cycles += 1
            history = field[orbit]
            if length % 2 == 0 and np.array_equal(history, np.roll(history, length // 2)):
                half_periods[length] += 1
    print("Residue cycles:", residue_cycles, "half-period fields by full length:", dict(half_periods))
    assert residue_cycles == 248 and half_periods == {30: 8, 434: 8}

    # Two overlapping windows of length h describe the window of length h+1.
    # Equal successive class counts certify stability since partitions only refine.
    classes = field
    counts = [np.unique(classes).size]
    while True:
        pairs = (classes.astype(np.int64) << 20) | classes[successor]
        _, classes = np.unique(pairs, return_inverse=True)
        counts.append(int(classes.max()) + 1)
        if counts[-1] == counts[-2]:
            break
    print("Field-history classes by number of snapshots:", counts)
    assert counts == [4096, 118784, 130719, 130929, 130929]
    sizes = np.bincount(classes)
    print("Multiplicity -> number of classes:", dict(Counter(sizes.tolist())))
    assert Counter(sizes.tolist()) == {2: 130802, 4: 112, 6: 14, 8: 1}

    silent = (carried == 0) & (cell(field, position) == 7) & (cell(field, position ^ 7) == 7)
    assert np.array_equal(silent, silent[successor])
    assert np.all(field[silent] == field[successor[silent]])
    assert np.all(sizes[classes[~silent]] == 2)
    assert np.all(classes == classes[gauge_partner])
    assert np.all((position ^ position[gauge_partner]) & 1)
    ambiguous = np.intersect1d(classes[charge == 0], classes[charge == 1])
    print("Classes compatible with both conserved charges:", len(ambiguous))
    assert len(ambiguous) == 15


def ladder_audit():
    for width in range(7, 12):
        size = 1 << width

        def facing(word):
            reverse = int(format(word, f"0{width}b")[::-1], 2)
            return reverse if reverse != word else word ^ (size - 1)

        reps = [w for w in range(size) if w < facing(w)]
        ring = reps[:-1] + [facing(reps[-1]), reps[-1]] + [facing(w) for w in reps[-2::-1]]
        tape = bytes(((w >> (width - 1)) ^ w) & 1 for w in ring) * 2
        threshold = (1 << (width - 2)) - (1 << ((width + 1) // 2 - 1))
        classes = [len({tape[i:i + k] for i in range(size)}) for k in (threshold - 1, threshold)]
        print("Width, threshold, distinct windows immediately below and at threshold:",
              width, threshold, classes)
        assert classes == [size - 1, size]


if __name__ == "__main__":
    observer_audit()
    ladder_audit()
