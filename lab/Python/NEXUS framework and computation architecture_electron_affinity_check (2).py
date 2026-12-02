# Electron affinity as the mirror of the ionization cliff, read by value-then-view.
#
# PRE-REGISTERED (fixed before the data is read; closures come from periodic_unfold.py):
#   closures (noble gases) Z = 2, 10, 18, 36, 54, 86
#   T1  every closure has no bound anion: EA <= 0
#   T2  in each period 2-6, the largest EA in the whole period is the halogen (offset -1)
#   T3  the five halogen -> noble-gas steps are the five largest downward adjacent EA steps in Z = 1..86
#   T4  secondary closures (ns2: groups 2; nd10 ns2: group 12; half-filled p3: N; d5 s2: Mn)
#       are local minima of EA against both neighbours
#
# Convention, fixed in advance: an element with no stable anion (missing value or non-positive
# estimate in the source) is set to EA = 0. This is conservative: it does not deepen the
# noble-gas drops. Astatine uses the measured value 2.416 eV (Leimbach et al. 2020) in place of
# the older estimate in the source table.
import io, math
from mendeleev.fetch import fetch_table
OUT = io.StringIO()
def say(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n")

t = fetch_table('elements')[['atomic_number', 'symbol', 'electron_affinity', 'period', 'group_id']]
t = t[t.atomic_number <= 86].sort_values('atomic_number')
EA, SYM, PER, GRP = {}, {}, {}, {}
UNLINKED = set()     # route-protocol rule: a missing value is unlinked; it can never count as a landing
for _, r in t.iterrows():
    z = int(r.atomic_number); v = r.electron_affinity
    if v is None or (isinstance(v, float) and math.isnan(v)): UNLINKED.add(z)
    v = 0.0 if (v is None or (isinstance(v, float) and math.isnan(v)) or v <= 0) else float(v)
    EA[z], SYM[z], PER[z] = v, r.symbol, int(r.period)
    GRP[z] = None if (r.group_id is None or (isinstance(r.group_id, float) and math.isnan(r.group_id))) else int(r.group_id)
EA[85] = 2.416

closures = [2, 10, 18, 36, 54, 86]
halogens = [9, 17, 35, 53, 85]

say("== T1  every closure has no bound anion (EA <= 0) ==")
t1 = all(EA[z] <= 0 for z in closures)
unl = [SYM[z] for z in closures if z in UNLINKED]
say("  ", ", ".join(f"{SYM[z]} {EA[z]:.3f}" for z in closures), " ->", t1)
say(f"   unlinked closures (missing in source, set to 0 by convention): {unl}")
say("   CORRECTION: with missing -> 0, T1 cannot fail on those entries. It is not a landing.")
say("   The fact itself (no stable noble-gas anion) is experiment: STANDS, not RUNS.")

say("\n== T2  the halogen holds the largest EA in its period ==")
t2 = True
for p in range(2, 7):
    zs = [z for z in EA if PER[z] == p]
    top = max(zs, key=lambda z: EA[z])
    ok = top in halogens; t2 &= ok
    runner = sorted(zs, key=lambda z: -EA[z])[1]
    say(f"   period {p}: max {SYM[top]} {EA[top]:.3f} eV   (next: {SYM[runner]} {EA[runner]:.3f})   {'yes' if ok else 'NO'}")
say("   ->", t2)

say("\n== T3  halogen -> noble-gas steps are the five largest drops ==")
steps = sorted(((EA[z + 1] - EA[z], z) for z in range(1, 86)), key=lambda s: s[0])
rank = {z: i + 1 for i, (_, z) in enumerate(steps)}
for z in halogens:
    say(f"   {SYM[z]}->{SYM[z+1]}: {EA[z+1]-EA[z]:+.3f} eV   rank {rank[z]}")
say("   six largest drops overall:", ", ".join(f"{SYM[z]}->{SYM[z+1]} {d:+.2f}" for d, z in steps[:6]))
t3 = sorted(rank[z] for z in halogens) == [1, 2, 3, 4, 5]
say("   ->", t3)

say("\n== T4  secondary closures are local minima of EA ==")
secondary = {4: 'Be 2s2', 12: 'Mg 3s2', 20: 'Ca 4s2', 38: 'Sr 5s2', 56: 'Ba 6s2',
             30: 'Zn 3d10 4s2', 48: 'Cd 4d10 5s2', 80: 'Hg 5d10 6s2', 7: 'N 2p3', 25: 'Mn 3d5 4s2'}
t4 = True
for z, lab in secondary.items():
    ok = EA[z] < EA[z - 1] and EA[z] < EA[z + 1]; t4 &= ok
    say(f"   {lab:12s}: {SYM[z-1]} {EA[z-1]:.3f} > {EA[z]:.3f} < {EA[z+1]:.3f} {SYM[z+1]}   {'min' if ok else 'NOT a min'}")
say("   ->", t4)

say("\n== LEDGER ==")
say(f"   {'T1 closures hold no anion':38s}: STANDS (experiment; check could not fail under the 0-convention)")
for name, res in (("T2 halogen tops each period", t2),
                  ("T3 halogen->noble = 5 largest drops", t3), ("T4 secondary closures are minima", t4)):
    say(f"   {name:38s}: {'RUNS' if res else 'DEAD END'}")
open("electron_affinity_output.txt", "w").write(OUT.getvalue())
