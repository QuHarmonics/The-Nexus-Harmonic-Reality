# Reverse the open item "why does the top-j drop?" instead of searching for a mechanism.
# Rule (Kulik): there is no WHAT without a way home. So ask of every orbital: where is its way home?
#
# NUCLEUS  (oscillator shell N, orbitals (n_r, l, j), n_r >= 1)
#   way home inside a shell = its pseudospin partner:
#     (n_r, l, j=l+1/2)  <->  (n_r-1, l+2, j=l+3/2)        pseudo-orbital l~ = l+1
#   l~ = 0 orbitals (p1/2) have one j only: complete by themselves.
#   HOMELESS = l~ >= 1 but the partner does not exist (it would need n_r = 0).
# ATOM  (Madelung group s = n+l, orbitals (n, l))
#   way home = its copy one step back, (n-1, l), in the previous group (the copy map found last turn).
#   HOMELESS = no (n-1, l) exists, i.e. n = l+1: the nodeless orbital.
# No data is read in this file.
import io
OUT = io.StringIO()
def say(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n")
L = "spdfghijkl"
lab = lambda nr, l, j2: f"{nr}{L[l]}{j2}/2"

say("== NUCLEUS: which orbital in each shell has no way home ==")
def nuc_shell(N):
    out = []
    for l in range(N, -1, -2):
        nr = (N - l) // 2 + 1
        for j2 in ((2*l+1, 2*l-1) if l > 0 else (1,)):
            out.append((nr, l, j2))
    return out
all_ok = True
for N in range(0, 9):
    orbs = set(nuc_shell(N)); homeless, self_complete = [], []
    for nr, l, j2 in orbs:
        if j2 == 2*l + 1:                         # aligned: l~ = l+1, partner (nr-1, l+2, 2l+3)
            if (nr - 1, l + 2, 2*l + 3) not in orbs: homeless.append((nr, l, j2))
        else:                                     # anti-aligned j = l-1/2: l~ = l-1, partner (nr+1, l-2, 2l-3)
            if l - 1 == 0: self_complete.append((nr, l, j2))
            elif (nr + 1, l - 2, 2*l - 3) not in orbs: homeless.append((nr, l, j2))
    top = (1, N, 2*N + 1)
    ok = homeless == [top]; all_ok &= ok
    say(f"  shell {N}: homeless {[lab(*o) for o in homeless]}  (top-j {lab(*top)})  "
        f"self-complete l~=0: {[lab(*o) for o in self_complete]}  {'only the top-j' if ok else 'NO'}")
say(f"  -> in every shell exactly one orbital has no way home, and it is the top-j: {all_ok}")
say("     its partner would need n_r = 0: it falls off the radial ladder. Everything else in the")
say("     shell is paired, and the paired part is the copy of shell N-1 (count identity, last turn).\n")

say("== ATOM: which orbital in each Madelung group has no way home ==")
prev = set()
for s in range(1, 11):
    grp = [(s - l, l) for l in range(0, s) if s - l > l]
    homeless = [(n, l) for n, l in grp if (n - 1, l) not in prev and not (n - 1 > l and False)]
    homeless = [(n, l) for n, l in grp if n == l + 1]
    capg = sum(2*(2*l+1) for _, l in grp)
    say(f"  group n+l={s:2d}: {' '.join(f'{n}{L[l]}' for n, l in sorted(grp, key=lambda o: -o[1])):22s} "
        f"cap {capg:3d}   homeless: {[f'{n}{L[l]}' for n, l in homeless] or '-'}")
    prev = set(grp)
say("  -> odd groups carry one homeless (nodeless) orbital, even groups carry none: the Madelung")
say("     GROUP CAPACITIES come in pairs 2,2,8,8,18,18,32,32 because the homeless piece arrives every other")
say("     step. (Corrected 2026-10-15: these are group capacities, not period lengths. Periods straddle")
say("     groups; the period lengths 2,8,8,18,18,32,32 inherit the pairing.)\n")

say("== Same homeless piece, moved in opposite directions ==")
say("  ATOM: the nodeless orbital fills LATE, after s orbitals of higher n:")
order = sorted({(n, l) for s in range(1, 9) for l in range(s) for n in [s - l] if n > l},
               key=lambda o: (o[0] + o[1], o[0]))
for l in (2, 3):
    pos = order.index((l + 1, l))
    later_n = [f"{n}{L[ll]}" for n, ll in order[:pos] if n > l + 1]
    say(f"    {l+1}{L[l]} fills after {later_n}")
say("  NUCLEUS: the homeless top-j fills EARLY, ahead of its own shell, closing the shell below:")
for N in range(3, 7):
    fl = sum((k+1)*(k+2) for k in range(N))          # Floor(N-1)
    say(f"    {lab(1, N, 2*N+1)} (shell {N}) joins Floor({N-1}) = {fl}:  {fl} + {2*N+2} = magic {fl + 2*N + 2}")
open("no_way_home_output.txt", "w").write(OUT.getvalue())
