"""Exact finite checks for the interfaces of a programmable memory.
Standard-library Python 3.10+. Run directly or as one Jupyter cell.
GF(2) vectors use bit 0 for x and bit 1 for m. The two-bit tables print (x,m).
"""

import hashlib
from fractions import Fraction
from itertools import product
from math import log2

PREDICTION = (
    "Exact finite model; no empirical data. An invertible controlled XOR will transport the blank-check equation "
    "to the equality-check equation without changing joint entropy. Under a fair common-mode flip of both source "
    "and memory, equality will remain true on every trajectory even as the delayed memory becomes independent of "
    "the written bit. The way home is the enumerated joint distribution of written bit, current source and current "
    "memory, and the comparison of the equality result with delayed decoding of the written bit. For deterministic "
    "compilation, a future output factors through the retained value exactly when it is constant on each retained fiber.\n"
)
SEAL = "ef14b5858a410b166a606bb95cb6f9be53446df18a12e824ec8187f92c2ac414"


PARITY_PREDICTION = (
    'With the common flip as the only disturbance of two readable bits, the unique nonzero binary linear '
    'read unchanged by that disturbance is their XOR. A command which toggles one coordinate can set the '
    'read to b. The same input u then returns u XOR b regardless of the idle flip. The way home is the '
    'parity read of each written pair and the complete table of outputs for both commands, both idle '
    'flips and both inputs. These are deductions inside the given finite model.\n'
)
PARITY_SEAL = "23548b7e7f0f512c9d7a1f5737990ae821fe13d8a3e75d3ffa2cb6d930a2a6ac"


def check(condition, detail):
    if not condition:
        raise ArithmeticError(detail)


def parity(word):
    return word.bit_count() % 2


def observe(word, read_rows):
    return sum(parity(word & row) << i for i, row in enumerate(read_rows))


def rank(columns):
    pivots = {}
    for word in columns:
        while word:
            h = word.bit_length() - 1
            if h not in pivots:
                pivots[h] = word
                break
            word ^= pivots[h]
    return len(pivots)


def solve(equations, unknowns):
    """Solve parity(mask & z) = rhs; choose zero for free variables.
    Return None exactly when the equations are inconsistent.
    """
    pivots = {}
    for mask, rhs in equations:
        while mask:
            h = mask.bit_length() - 1
            if h not in pivots:
                pivots[h] = (mask, rhs)
                break
            stored, value = pivots[h]
            mask ^= stored
            rhs ^= value
        else:
            if rhs:
                return None
    answer = 0
    for h in sorted(pivots):
        mask, rhs = pivots[h]
        if parity(answer & mask) != rhs:
            answer |= 1 << h
    check(answer.bit_length() <= unknowns, "Invalid solution length")
    return answer


def audit_direction(d, read_rows, noise):
    """Find a read witness, or a noise combination producing the same observation."""
    displacement = observe(d, read_rows)
    nuisances = [observe(v, read_rows) for v in noise]
    gain = rank(nuisances + [displacement]) - rank(nuisances)
    equations = [(v, 0) for v in nuisances] + [(displacement, 1)]
    reader = solve(equations, len(read_rows))
    check((reader is not None) == bool(gain), "Rank and dual witness disagree")
    if reader is not None:
        check(all(parity(reader & v) == 0 for v in nuisances), "Noise leaks into witness")
        check(parity(reader & displacement) == 1, "Missing signal")
        return gain, f"read parity mask {reader}"
    noise_equations = []
    for i in range(len(read_rows)):
        row = sum(((v >> i) & 1) << j for j, v in enumerate(nuisances))
        noise_equations.append((row, (displacement >> i) & 1))
    coefficients = solve(noise_equations, len(noise))
    check(coefficients is not None, "Missing collision certificate")
    collision = 0
    for j, v in enumerate(noise):
        if coefficients & (1 << j):
            collision ^= v
    check(observe(collision, read_rows) == displacement, "False collision")
    return gain, f"noise combination {coefficients} reproduces the observed signal"


def entropy(distribution):
    # Probabilities exact throughout; logs are numerical for display.
    return -sum(float(p) * log2(float(p)) for p in distribution.values() if p)


def marginal(rows, columns):
    result = {}
    for row, probability in rows:
        key = tuple(row[i] for i in columns)
        result[key] = result.get(key, Fraction(0)) + probability
    return result


def mutual_information(rows, left, right):
    return (entropy(marginal(rows, left)) + entropy(marginal(rows, right))
            - entropy(marginal(rows, left + right)))


def distributions(displacement):
    # B labels the original write event. It is not available to the decoder.
    rows = []
    for b, switch in product((0, 1), repeat=2):
        x = b ^ (switch * (displacement & 1))
        m = b ^ (switch * ((displacement >> 1) & 1))
        rows.append(((b, x, m), Fraction(1, 4)))
    return rows


def factor(states, retained, requested):
    """Construct the continuation on the image, or return two conflicting histories."""
    outputs, owners = {}, {}
    for s in states:
        value = retained(s)
        out = requested(s)
        if value in outputs and out != outputs[value]:
            return None, (owners[value], s)
        outputs[value], owners[value] = out, s
    return outputs, None


def main():
    check(hashlib.sha256(PREDICTION.encode()).hexdigest() == SEAL, "Prediction text differs")
    print("Model prediction SHA-256", SEAL)
    print("\nWRITE AND INVERSE")
    for x, m in product((0, 1), repeat=2):
        written = x, m ^ x
        back = written[0], written[1] ^ written[0]
        check(back == (x, m), "Inverse failed")
        check(written[0] ^ written[1] == m, "Transport of constraint failed")
        print((x, m), "->", written, "->", back)
    print("\nHOLD AND READ  (B = original write, X = current source, M = memory)")
    print("Full observation masks: 1 reads X, 2 reads M, 3 reads X XOR M.")
    for name, direction, expected in [
        ("quiet", 0, (1, 1, 1)),
        ("source flips", 1, (Fraction(1, 2), 1, 1)),
        ("memory flips", 2, (Fraction(1, 2), 0, 1)),
        ("both flip together", 3, (1, 0, 0)),
    ]:
        rows = distributions(direction)
        equality = sum(p for (_, x, m), p in rows if x == m)
        i_m = mutual_information(rows, (0,), (2,))
        i_xm = mutual_information(rows, (0,), (1, 2))
        check((equality, i_m, i_xm) == expected, "History read disagrees with the derived value")
        print(f"\n{name}: P(X=M)={equality}, I(B;M)={i_m:g} bits, I(B;X,M)={i_xm:g} bits")
        for row, probability in marginal(rows, (0, 1, 2)).items():
            print("   (B,X,M)", row, "p =", probability)
        noise = [direction] if direction else []
        for label, observation, information in [("memory", [2], i_m), ("pair", [1, 2], i_xm)]:
            gain, certificate = audit_direction(3, observation, noise)
            check(gain == information, "Rank and experiment disagree")
            print(f"   {label}: {gain} protected bit(s), {certificate}")
    print("\nPROGRAM THROUGH PARITY")
    check(hashlib.sha256(PARITY_PREDICTION.encode()).hexdigest() == PARITY_SEAL, "Parity seal differs")
    print("Model prediction SHA-256", PARITY_SEAL)
    common_flip = 3
    write_one_coordinate = 2
    reader = solve([(common_flip, 0), (write_one_coordinate, 1)], 2)
    check(reader == 3, "Incorrect parity decoder")
    print("   b z u | x m | output")
    for b, z, u in product((0, 1), repeat=3):
        state = (b * write_one_coordinate) ^ (z * common_flip)
        decoded = parity(state & reader)
        output = u ^ decoded
        check(decoded == b and output == (u ^ b), "Delayed program selection failed")
        print(f"   {b} {z} {u} | {state & 1} {state >> 1} | {output}")
    print("\nSAFE FORGETTING")
    states = list(product((0, 1), repeat=2))
    for label, requested, expected in [
        ("next read needs M", lambda s: s[1], True),
        ("next read needs X XOR M", lambda s: s[0] ^ s[1], False),
    ]:
        mapping, collision = factor(states, lambda s: s[1], requested)
        check((mapping is not None) == expected, "Incorrect factorization")
        print(label, "induced read =", mapping, "collision =", collision)
    print("\nTWO-STATE WRITE WINDOW (derived example, no measured parameters)")
    # Both protocols have exp[-(k_+ + k_-)t] = 1/100 and start in state zero.
    residual = Fraction(1, 100)
    for up, down, expected in [(50, 50, Fraction(99, 200)), (99, 1, Fraction(9801, 10000))]:
        target = Fraction(up, up + down)
        p_one = target * (1 - residual)
        check(p_one == expected, "Write-window probability differs")
        print(f"   k+/k-={up}/{down}, P(final state 1)={p_one}")
    print("\nChecks passed. Heat and barrier heights require a physical protocol.")


if __name__ == "__main__":
    main()
