"""NEXUS R2 symbolic atom ports: exact arithmetic and graph-consistency audit.
This audits a proposed encoding; it does not infer physical valence or folding.
Python standard library only, prints every result; no fake protein data.
"""
from collections import Counter

ATOM_PORTS = {
    "CH2_chain":   ("01", "10", "11", "11"),
    "Amide_N":     ("01", "10", "11", "00"),
    "Ca_atom":     ("01", "10", "10", "11"),
    "C_prime":     ("01", "10", "10", "10"),
    "Carbonyl_O":  ("01", "01", "00", "00"),
    "Hydroxyl_O": ("01", "11", "00", "00"),
    "Neg_O":      ("01", "00", "00", "00"),
    "Pos_N":      ("01", "11", "11", "11"),
}

R2 = ("00", "10", "01", "11")
def J(w): return w[::-1]
def C(w): return "".join('0' if c=='1' else '1' for c in w)
def P(w): return C(w) if J(w)==w else J(w)
assert [P(w) for w in R2] == ["11", "01", "10", "00"]

print("NEXUS R2 ATOM BYTE AUDIT — supplied word definitions")
print("NAME          BYTE       DEC  IN  OUT  H   LP  BALANCE  LOCAL_ASSERT")
for name,slots in ATOM_PORTS.items():
    word=''.join(slots); k=Counter(slots)
    bal=k['10']-k['01']
    print(f"{name:13} {word} {int(word,2):4}  {k['01']:2}  {k['10']:3}  {k['11']:2}  {k['00']:3}  {bal:+7}  {'PASS' if bal==0 else 'FAIL'}")
print("LOCAL_ASSERT passes for 2/8 atom prototypes, not 8/8.")

# An illustrative backbone subgraph: actual connections to external residues
# and side chains remain exposed and are NOT silently zeroed out.
backbone={x:ATOM_PORTS[x] for x in ('Amide_N','Ca_atom','C_prime','Carbonyl_O')}
connections = [
    (('Amide_N',1),('Ca_atom',0), 'N--Ca'),
    (('Ca_atom',1),('C_prime',0), 'Ca--Cprime'),
    (('C_prime',1),('Carbonyl_O',0), 'Cprime==O bond channel 1'),
    (('C_prime',2),('Carbonyl_O',1), 'Cprime==O bond channel 2'),
]
used=set()
print("\nEXPLICIT GRAPH MATCHING (one local backbone unit, connections assigned)")
for source,dest,label in connections:
    assert source not in used and dest not in used
    assert backbone[source[0]][source[1]]=='10'
    assert backbone[dest[0]][dest[1]]=='01'
    used.update((source,dest))
    print(f" MATCH {source} 10 -> {dest} 01 : {label}")
remaining=[(name,position,sym) for name,slots in backbone.items()
          for position,sym in enumerate(slots)
          if (name,position) not in used and sym in ('10','01')]
print(' EXPOSED BOUNDARY STUBS:',remaining)
assert set(remaining)=={
    ('Amide_N',0,'01'),
    ('Ca_atom',2,'10'),
    ('C_prime',3,'10'),
}
print(' Four covalent edges matched; 3 expected boundary stubs remain: PASS')

w=''.join(ATOM_PORTS['Amide_N'])
local=''.join(P(sym) for sym in ATOM_PORTS['Amide_N'])
global_partner=P(w)
print('\nOPERATOR-SCOPE CHECK')
print(f' Amide N: original={w} | local P2 x4={local} | global P8={global_partner}')
assert (local,global_partner)==('10010011','00110110')
assert local!=global_partner
print(' Local 2-bit partner != native whole-word 8-bit partner: PASS')

print('\nCOUNTDOWN CHECK (numerical difference vs bit flips)')
sequence=[('N',108),('Ca',107),('Cprime',106),('O',80)]
for (na,a),(nb,b) in zip(sequence,sequence[1:]):
    diff=a-b; bitflips=(a^b).bit_count()
    print(f' {na:6} {a:03} -> {nb:6} {b:03}: decrement={diff:2}, Hamming flips={bitflips}')
assert [(a-b,(a^b).bit_count()) for (_,a),(_,b) in zip(sequence,sequence[1:])]==[(1,3),(1,1),(26,4)]

print('\nCONCLUSION: P2 pairing is exact symbolic algebra; graph-edge matching')
print('must be tested across atoms; atom-byte assignment and physical contact')
print('geometry remain independent modeling assumptions. ALL CHECKS PASSED.')
