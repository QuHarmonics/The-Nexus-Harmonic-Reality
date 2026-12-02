"""NEXUS: controlled stateful transformation reader against the shipped 155-chain set.

Single runnable Python cell/file.  Needs only numpy and the *unmodified* archive
'NEXUS_Fold_Compiler_Notebook (2).zip' in the same directory (or current dir).
Does not use structural endpoints, true node labels, or hand-tuned residue gates to
choose a contact; it does use the finished PDB geometry to supply candidate contacts.

This is an intervention on a stateful *toy* closure scheduler, NOT a causal protein
folding simulation.  Single-use / double-use acceptor caps are user-chosen rules.
Three uses suffice for all *chosen nearest* contacts in this dataset, even
though one acceptor can have four geometrically eligible donors.
"""
import collections
import json
import os
import zipfile
import numpy as np

ZIP_NAME = 'NEXUS_Fold_Compiler_Notebook (2).zip'
ROOT = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
ZIP_PATH = os.path.join(ROOT, ZIP_NAME)
if not os.path.exists(ZIP_PATH):
    raise FileNotFoundError(f"Place {ZIP_NAME} beside this file: {ZIP_PATH}")

with zipfile.ZipFile(ZIP_PATH) as zf:
    rec = json.loads(zf.read('NEXUS_Fold_Compiler_Notebook/data/ecoli_chains.json'))


def longest(res):
    if not res:
        return []
    chunks, cur = [], [res[0]]
    for r in res[1:]:
        if r[0] == cur[-1][0] + 1:
            cur.append(r)
        else:
            chunks.append(cur)
            cur = [r]
    chunks.append(cur)
    return max(chunks, key=len)


def pair_word(i, j, m=8):
    bj = format(j, f'0{m}b')[::-1]
    return format(i, f'0{m}b') + bj


def facing(w):
    reverse = w[::-1]
    return ''.join('1' if bit == '0' else '0' for bit in w) if reverse == w else reverse


def read_chain(e):
    seg = longest(e['residues'])
    if len(seg) < 40:
        return None
    seq = ''.join(r[1] for r in seg)
    N = np.asarray([r[2] for r in seg], dtype=float)
    O = np.asarray([r[5] for r in seg], dtype=float)
    n = len(seq)
    D = np.linalg.norm(N[:, None, :] - O[None, :, :], axis=2)
    idx = np.arange(n)
    D[np.abs(idx[:, None] - idx[None, :]) <= 2] = np.inf
    # First residue is skipped to match the supplied reader; proline lacks NH.
    valid = D <= 3.5
    valid[0, :] = False
    for i, aa in enumerate(seq):
        if aa == 'P':
            valid[i, :] = False
    neighbors = [sorted(np.where(valid[i])[0].tolist(), key=lambda j: (D[i, j], j))
                 for i in range(n)]
    actual = {i: neighbors[i][0] for i in range(n) if neighbors[i]}
    return dict(id=e['acc'], pdb=e['pdb'], seq=seq, D=D, candidates=neighbors, actual=actual)


def execute(p, capacity, forward=True):
    """Consume the next compatible available O.  Retain occupancy across scan steps.

    Returns donor->acceptor, occupied acceptor->list of donors, and no-choice donors.
    This is a scheduling/competition experiment, not a bond energy model.
    """
    n = len(p['seq'])
    occupied = collections.defaultdict(list)
    decisions = {}
    exhausted = []
    order = range(n) if forward else range(n - 1, -1, -1)
    for i in order:
        cand = p['candidates'][i]
        if not cand:
            continue
        chosen = next((j for j in cand if len(occupied[j]) < capacity), None)
        if chosen is None:
            exhausted.append(i)
        else:
            occupied[chosen].append(i)
            decisions[i] = chosen
    return decisions, occupied, exhausted


def nodes_of(cl_dir):
    """Literal node grouping from the reproduction notebook's cell 92.

    Needed ONLY for the independent T3/T4 bookkeeping test.
    No node data are used by the closure scheduler.
    """
    nodes = []
    used = set()
    by_k = collections.defaultdict(list)
    for i, j in cl_dir:
        if 3 <= i - j <= 4:
            by_k[i - j].append(i)
    for k, ds in sorted(by_k.items()):
        ds = sorted(ds)
        run = [ds[0]]
        for x in ds[1:] + [None]:
            if x is not None and x - run[-1] <= 2:
                run.append(x)
                continue
            if len(run) >= 2:
                pairs = [(i, i - k) for i in run]
                nodes.append({'type': 'T', 'par': k, 'pairs': pairs})
                used |= set(pairs)
            if x is not None:
                run = [x]
    far = sorted({tuple(sorted(c)) for c in cl_dir if abs(c[0] - c[1]) > 5})
    seen = set()
    for c in far:
        if c in seen:
            continue
        run = [c]
        seen.add(c)
        while True:
            a, b = run[-1]
            nxt = [x for x in far if x not in seen and 1 <= x[0] - a <= 3 and 1 <= b - x[1] <= 3]
            if not nxt:
                break
            x = min(nxt)
            run.append(x)
            seen.add(x)
        if len(run) >= 2:
            nodes.append({'type': 'P', 'par': run[0][0] + run[0][1], 'pairs': run})
            used |= set(run) | {(b, a) for a, b in run}
        else:
            seen.discard(c)
    rest = [c for c in far if c not in seen]
    seen2 = set()
    for c in rest:
        if c in seen2:
            continue
        run = [c]
        seen2.add(c)
        while True:
            a, b = run[-1]
            nxt = [x for x in rest if x not in seen2 and 1 <= x[0] - a <= 3 and 1 <= x[1] - b <= 3]
            if not nxt:
                break
            x = min(nxt)
            run.append(x)
            seen2.add(x)
        if len(run) >= 2:
            nodes.append({'type': 'D', 'par': run[0][1] - run[0][0], 'pairs': run})
            used |= set(run) | {(b, a) for a, b in run}
    return sorted(nodes, key=lambda q: q['pairs'][0][0])


chains = [p for p in (read_chain(e) for e in rec) if p]
print('=== NEXUS STATEFUL TRANSFORMATION READER: ACTUAL EXECUTION ===')
print('Source: bundled exact-gene E. coli chain coordinates; 3.5 A N--O candidates')
print('Held constant: sequence and coordinates; changed: execution order')
print('Rule: each donor requests its nearest unoccupied acceptor, up to chosen capacity')
print('Chains:', len(chains), '| residues:', sum(map(lambda p: len(p['seq']), chains)))
assert len(chains) == 155 and sum(len(p['seq']) for p in chains) == 16877

baseline = sum(len(p['actual']) for p in chains)
ambiguous = sum(sum(len(js) >= 2 for js in p['candidates']) for p in chains)
all_edges = sum(sum(map(len, p['candidates'])) for p in chains)
max_per_acceptor = max(max(collections.Counter(j for js in p['candidates'] for j in js).values())
                       for p in chains)
print('Finite geometrical compatibility:')
print('  Closable donors (nearest-N/O read-back) :', baseline)
print('  All donor-acceptor pairs <= 3.5 A     :', all_edges)
print('  Donors with 2+ eligible acceptors     :', ambiguous)
print('  Maximum donors per acceptor          :', max_per_acceptor)
assert baseline == 9983

print('\nCAPACITY SWEEP: same input, different earlier allocation histories')
print(' cap | forward closures | reverse closures | differing donor outcomes | forward nearest matches')
for capacity in (1, 2, 3, 10**9):
    totals = collections.Counter()
    for p in chains:
        F, _, _ = execute(p, capacity, True)
        R, _, _ = execute(p, capacity, False)
        totals['F'] += len(F)
        totals['R'] += len(R)
        totals['difference'] += sum(F.get(i) != R.get(i) for i in set(F) | set(R))
        totals['exact'] += sum(F.get(i) == j for i, j in p['actual'].items())
    print(f'{capacity:>4} | {totals["F"]:>16} | {totals["R"]:>16} | {totals["difference"]:>24} | {totals["exact"]:>22}')
    expected = {1: (9103, 9154, 4308, 6812), 2: (9958, 9966, 52, 9957),
                3: (9983, 9983, 0, 9983), 10**9: (9983, 9983, 0, 9983)}[capacity]
    assert (totals['F'], totals['R'], totals['difference'], totals['exact']) == expected

p = next(q for q in chains if q['pdb'] == '1ZUD')
F, F_occ, _ = execute(p, 1, True)
R, R_occ, _ = execute(p, 1, False)
i = 18; j = 15
print('\nA SINGLE HISTORY-DEPENDENT TRANSITION: 1ZUD')
print('  Identical offered input: donor 18 (E), geometric acceptor O15, distance', round(float(p['D'][i,j]), 3), 'A')
print('  Forward history: N18 arrives first; gets O15:', F.get(i), ' | final O15 owner:', F_occ[j])
print('  Reverse history: N19 reserved O15 first; N18 result:', R.get(i), ' | final O15 owner:', R_occ[j])
print('  Same geometry and input; different retained occupancy -> different response.')
print('  For capacity two, both donors can select O15: state dependence disappears at this site.')

nodes_total = 0
node_types = collections.Counter()
strict_merges = 0
near_merges = 0
facing_swaps = 0
for p in chains:
    cl = set(p['actual'].items())
    nd = nodes_of(cl)
    nodes_total += len(nd)
    node_types.update(q['type'] for q in nd)
    helix = sorted((q for q in nd if q['type'] == 'T'), key=lambda q: q['pairs'][0][0])
    for a, b in zip(helix, helix[1:]):
        delta = b['pairs'][0][0] - a['pairs'][-1][0]
        if delta == 1 and a['par'] != b['par']:
            strict_merges += 1
        if 0 < delta <= 2 and a['par'] != b['par']:
            near_merges += 1
    for i, j in cl:
        assert i != j and facing(pair_word(i, j)) == pair_word(j, i)
        facing_swaps += 1
print('\nNATIVE RING READ-BACK + HELIX ACCOUNTING')
print('  Pair-word facing swaps:', facing_swaps, 'of', baseline, '(exact identity)')
print('  Decompiled nodes:', nodes_total, '| operator types:', dict(node_types))
print('  T3 <-> T4 strict adjacent transitions (gap=1):', strict_merges)
print('  T3 <-> T4 transitions allowing one skipped donor (gap<=2):', near_merges)
print('  Merging only strict adjacent nodes yields:', nodes_total - strict_merges, 'node groups')
print('  Reported 1,289 endpoints would require:', nodes_total - 1289, 'mergers.')
print('  The reported 419 pitch changes and 259 mergers are NOT automatically identical.')
assert nodes_total == 1548 and node_types == {'T': 925, 'P': 392, 'D': 231}
assert strict_merges == 257 and near_merges == 273
print('\nINTERPRETATION:')
print('  RUNS: retaining previous allocation can change the next readout in this model.')
print('  CONTROL: lifting the capacity constraint eliminates all ordering effects here.')
print('  OPEN: no real-time conformational trajectories or experimentally known kinetic states')
print('        are in this archive; this does not validate physical fold-memory dynamics.')
print('  OPEN: no prospective sequence-to-node prediction is made by this reader.')

# Optional canonical ubiquitin structure, shipped in the same archive.
THREE = {'ALA':'A','ARG':'R','ASN':'N','ASP':'D','CYS':'C','GLU':'E','GLN':'Q','GLY':'G','HIS':'H',
         'ILE':'I','LEU':'L','LYS':'K','MET':'M','PHE':'F','PRO':'P','SER':'S','THR':'T',
         'TRP':'W','TYR':'Y','VAL':'V'}
with zipfile.ZipFile(ZIP_PATH) as zf:
    pdb = zf.read('NEXUS_Fold_Compiler_Notebook/data/training_pdb/1UBQ.pdb').decode('ascii')
res_map = collections.OrderedDict()
for line in pdb.splitlines():
    if not line.startswith('ATOM  ') or line[21] != 'A':
        continue
    atom = line[12:16].strip()
    if atom not in ('N','O') or line[16] not in (' ', 'A'):
        continue
    key = (int(line[22:26]), line[26])
    res_map.setdefault(key, {'aa':THREE.get(line[17:20], 'X')})[atom] = [float(line[p:p+8]) for p in (30,38,46)]
res_list = [v for v in res_map.values() if 'N' in v and 'O' in v]
seq = ''.join(v['aa'] for v in res_list)
N = np.asarray([v['N'] for v in res_list]); O = np.asarray([v['O'] for v in res_list]);
D = np.linalg.norm(N[:,None,:]-O[None,:,:],axis=2)
ix = np.arange(len(seq));D[np.abs(ix[:,None]-ix[None,:])<=2]=np.inf
for i, aa in enumerate(seq):
    if i==0 or aa=='P':D[i,:]=np.inf
cand = [sorted(np.where(D[i] <= 3.5)[0].tolist(),key=lambda j:(D[i,j],j)) for i in range(len(seq))]
ubq = {'pdb':'1UBQ','seq':seq,'D':D,'candidates':cand,'actual':{i:js[0] for i,js in enumerate(cand) if js}}
print('\nCANONICAL 1UBQ EXECUTION (same rule, independent training PDB)')
print(' residues',len(seq),'| candidate donor closures',len(ubq['actual']))
for cap in (1,2,3):
    A,_,_=execute(ubq,cap,True); B,_,_=execute(ubq,cap,False)
    changed = sum(A.get(i)!=B.get(i) for i in set(A)|set(B))
    print(' capacity',cap, '| forward',len(A),'| reverse',len(B),'| changed',changed)
