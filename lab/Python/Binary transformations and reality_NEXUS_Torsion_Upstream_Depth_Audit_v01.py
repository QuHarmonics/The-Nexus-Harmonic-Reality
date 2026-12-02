"""NEXUS backbone torsion read-back and nested geometric controls.

Needs NEXUS_Fold_Compiler_Notebook (2).zip in the same directory.
Reports retrospective torsion classification and counterfactual local coordinate
rotations for T3/T4 hydrogen-bond endpoints. The latter preserve supplied
bond lengths/angles but impose chosen ideal helix torsions; they are NOT
sequence-only fold predictions or physically relaxed trajectories.
"""

import os, json, zipfile, math, collections
import numpy as np

with zipfile.ZipFile(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'NEXUS_Fold_Compiler_Notebook (2).zip')) as f:
    RAW = json.loads(f.read('NEXUS_Fold_Compiler_Notebook/data/ecoli_chains.json'))
    WAT_LIST = json.loads(f.read('NEXUS_Fold_Compiler_Notebook/data/ecoli_water.json'))
WAT = {(e['acc'], e['set']): e for e in WAT_LIST}

def longest(res):
    if not res: return []
    segs, cur = [], [res[0]]
    for a in res[1:]:
        if a[0] == cur[-1][0] + 1: cur.append(a)
        else: segs.append(cur); cur = [a]
    segs.append(cur)
    return max(segs, key=len)

def anynear(a, pts, cutoff=3.5):
    return bool(len(pts) and np.any(np.sum((pts - a)**2, axis=1) <= cutoff**2))

# Backbone geometry helpers (bend angle and dihedral twist from Cell 22)
def sub(a, b): return a - b
def norm(a): return float(np.linalg.norm(a))
def unit(a): return a / norm(a)
def angle_deg(a, b, c):
    u1, u2 = unit(a - b), unit(c - b)
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(u1, u2))))))
def dihed_deg(a, b, c, d):
    b0, b1, b2 = a - b, c - b, d - c
    b1u = unit(b1)
    v = b0 - np.dot(b0, b1u) * b1u
    w = b2 - np.dot(b2, b1u) * b1u
    return math.degrees(math.atan2(float(np.dot(np.cross(b1u, v), w)), float(np.dot(v, w))))

# Also compute actual backbone (phi, psi) torsion angles for each residue i:
# phi_i = dihedral(C'_{i-1}, N_i, CA_i, C'_i)
# psi_i = dihedral(N_i, CA_i, C'_i, N_{i+1})
def phi_psi(N, CA, C, i):
    phi = dihed_deg(C[i-1], N[i], CA[i], C[i]) if i > 0 else 0.0
    psi = dihed_deg(N[i], CA[i], C[i], N[i+1]) if i + 1 < len(N) else 0.0
    return phi, psi

def prep(e):
    seg = longest(e['residues'])
    if len(seg) < 40: return None
    s = ''.join(r[1] for r in seg); n = len(s)
    N  = np.asarray([r[2] for r in seg], dtype=float)
    CA = np.asarray([r[3] for r in seg], dtype=float)
    C  = np.asarray([r[4] for r in seg], dtype=float)
    O  = np.asarray([r[5] for r in seg], dtype=float)
    D  = np.linalg.norm(N[:, None, :] - O[None, :, :], axis=2)
    idx = np.arange(n)
    D[np.abs(idx[:, None] - idx[None, :]) <= 2] = np.inf
    D[0, :] = np.inf
    for i, aa in enumerate(s):
        if aa == 'P': D[i, :] = np.inf
    nearest = np.argmin(D, axis=1)
    bb_map = {i: int(nearest[i]) for i in range(n) if D[i, nearest[i]] <= 3.5}
    h_donors = sorted(i for i, j in bb_map.items() if 3 <= i - j <= 4)
    h_runs = []
    if h_donors:
        run = [h_donors[0]]
        for x in h_donors[1:] + [None]:
            if x is not None and x - run[-1] <= 2:
                run.append(x); continue
            if len(run) >= 2: h_runs.append(run)
            if x is not None: run = [x]
    wat = WAT.get((e['acc'], e['set']), {'sidechain_NO': [], 'waters': []})
    gidx = {r[0]: k for k, r in enumerate(seg)}
    scO = np.asarray([a[2:] for a in wat['sidechain_NO'] if a[0] in gidx and a[1].startswith('O')], dtype=float).reshape(-1, 3)
    scN = np.asarray([a[2:] for a in wat['sidechain_NO'] if a[0] in gidx and a[1].startswith('N')], dtype=float).reshape(-1, 3)
    WX  = np.asarray([x[:3] for x in wat['waters']], dtype=float).reshape(-1, 3)
    return dict(seq=s, N=N, CA=CA, C=C, O=O, D=D, bb=bb_map, h=h_runs, scO=scO, scN=scN, WX=WX, acc=e['acc'], pdb=e['pdb'])

chains = [p for p in (prep(e) for e in RAW) if p]

# Compare the upstream transformations (phi, psi at b=ei-k+1, ei-1, ei, ei+1) on the 98 free-donor ends vs 3,747 continuing steps!
def in_alpha_basin(phi, psi):
    # Standard right-handed alpha/3_10 helical basin: phi in [-100, -35], psi in [-70, 0]
    return (-105.0 <= phi <= -30.0) and (-75.0 <= psi <= 5.0)

stats = {'free_ends': collections.Counter(), 'all_ends': collections.Counter(), 'continuing': collections.Counter()}
dists_by_flip = collections.defaultdict(list)

for p in chains:
    N, CA, C, O = p['N'], p['CA'], p['C'], p['O']
    n = len(p['seq']); bb = p['bb']
    for r in p['h']:
        for idx_pos, ei in enumerate(r):
            k = ei - bb[ei]
            a = ei + 1; b = a - k
            if not (1 <= a < n - 1 and 1 <= b < n - 1): continue
            is_end = (idx_pos == len(r) - 1)
            is_cont_same_k = (not is_end) and (ei + 1 in r) and (bb.get(ei + 1) == b)
            if not is_end and not is_cont_same_k: continue

            donor_free = (p['seq'][a] != 'P' and a not in bb and not anynear(N[a], p['scO']) and not anynear(N[a], p['WX']))
            groups = []
            if is_end:
                groups.append('all_ends')
                if donor_free: groups.append('free_ends')
            elif is_cont_same_k:
                groups.append('continuing')

            # Check which residue between b (acceptor) and a (donor) exited the helical (phi, psi) basin!
            # Note: the position of O_b is set by psi_b (since C'_b=O_b is in peptide plane b -> b+1).
            # The position of N_a (relative to N_{ei}) is set by (phi_{ei}, psi_{ei}) at residue ei!
            phi_b, psi_b   = phi_psi(N, CA, C, b)
            phi_e1, psi_e1 = phi_psi(N, CA, C, ei - 1)
            phi_e, psi_e   = phi_psi(N, CA, C, ei)
            phi_a, psi_a   = phi_psi(N, CA, C, a)

            b_helical  = in_alpha_basin(phi_b, psi_b)
            e1_helical = in_alpha_basin(phi_e1, psi_e1)
            e_helical  = in_alpha_basin(phi_e, psi_e)
            a_helical  = in_alpha_basin(phi_a, psi_a)

            for g in groups:
                stats[g]['TOTAL'] += 1
                if not b_helical:  stats[g]['1_acceptor_b_exited_helix_basin'] += 1
                if not e1_helical: stats[g]['2_pre_last_ei-1_exited_helix_basin'] += 1
                if not e_helical:  stats[g]['3_last_donor_ei_exited_helix_basin'] += 1
                if not a_helical:  stats[g]['4_next_donor_a_exited_helix_basin'] += 1
                if (not e_helical) or (not e1_helical) or (not b_helical):
                    stats[g]['ANY_UPSTREAM_TORSION_EXIT (b, ei-1, or ei)'] += 1

print("=== UPSTREAM TRANSFORMATION AUDIT: WHICH RESIDUE EXITED THE HELICAL (PHI, PSI) BASIN? ===")
for g in ('free_ends', 'all_ends', 'continuing'):
    tot = stats[g]['TOTAL']
    print(f"\nGroup: {g} (N = {tot})")
    for k in sorted(stats[g].keys()):
        if k == 'TOTAL': continue
        v = stats[g][k]
        print(f"  {k:46s}: {v:4d} / {tot:<4d} ({v/tot:.3f})")




def rot(pt, o, axis, deg):
    x=np.array(pt)-o
    axis=axis/np.linalg.norm(axis)
    a=np.deg2rad(deg)
    return o+x*np.cos(a)+np.cross(axis,x)*np.sin(a)+axis*np.sum(axis*x,axis=-1,keepdims=True)*(1-np.cos(a))

def set_torsion(N,CA,C,t,ph_target,ps_target, upto):
    # Modify all downstream atoms to preserve the existing covalent geometry.
    # The target O atom is on an earlier residue and is not rotated.
    ph=dihed_deg(C[t-1],N[t],CA[t],C[t])
    dphi=((ph_target-ph+180)%360)-180
    axis=CA[t]-N[t]; origin=N[t]
    C[t]=rot(C[t],origin,axis,dphi)
    N[t+1:upto+1]=rot(N[t+1:upto+1],origin,axis,dphi)
    CA[t+1:upto+1]=rot(CA[t+1:upto+1],origin,axis,dphi)
    C[t+1:upto+1]=rot(C[t+1:upto+1],origin,axis,dphi)
    ps=dihed_deg(N[t],CA[t],C[t],N[t+1])
    dpsi=((ps_target-ps+180)%360)-180
    axis=C[t]-CA[t];origin=CA[t]
    N[t+1:upto+1]=rot(N[t+1:upto+1],origin,axis,dpsi)
    CA[t+1:upto+1]=rot(CA[t+1:upto+1],origin,axis,dpsi)
    C[t+1:upto+1]=rot(C[t+1:upto+1],origin,axis,dpsi)
    ph=dihed_deg(C[t-1],N[t],CA[t],C[t])
    ps=dihed_deg(N[t],CA[t],C[t],N[t+1])
    assert abs(((ph-ph_target+180)%360)-180)<1e-4,(ph,ph_target)
    assert abs(((ps-ps_target+180)%360)-180)<1e-4,(ps,ps_target)

def process(p,ei,depth):
    n=len(p['seq']);k=ei-p['bb'][ei];a=ei+1;b=a-k
    if b<1 or a>=n-1:return None
    Ni,CAi,Ci=p['N'].copy(),p['CA'].copy(),p['C'].copy()
    start=max(1,ei-depth+1)
    for t in range(start,ei+1):
      # prechosen helical centers. For k=3, use central 3_10-like torsion instead of alpha.
      target=(-65,-40) if k==4 else (-52,-25)
      set_torsion(Ni,CAi,Ci,t,*target,upto=a)
    return float(np.linalg.norm(Ni[a]-p['O'][b]))

for kind in ('end','continue'):
 samples=[]
 for p in chains:
  for r in p['h']:
   for it,ei in enumerate(r):
    k=ei-p['bb'][ei];a=ei+1;b=a-k;n=len(p['seq'])
    if not(1<=b<n-1 and 1<=a<n-1):continue
    is_end=it==len(r)-1
    is_cont=(not is_end) and (a in r) and (p['bb'].get(a)==b)
    if not (is_end if kind=='end' else is_cont):continue
    samples.append((p,ei,k,float(np.linalg.norm(p['N'][a]-p['O'][b]))))
 print('\n',kind,'n',len(samples),'k by class',dict(collections.Counter(k for p,ei,k,d in samples)))
 for depth in (0,1,2,3,4):
  vals=[d if depth==0 else process(p,ei,depth) for p,ei,k,d in samples]
  vals=np.array([v for v in vals if v is not None]);
  print('depth',depth,'median',round(float(np.median(vals)),3),'<=3.5',int((vals<=3.5).sum()),'<=4',int((vals<=4).sum()),'n',len(vals))
  for k in (3,4):
   sub=[d if depth==0 else process(p,ei,depth) for p,ei,kk,d in samples if kk==k]
   sub=np.array([v for v in sub if v is not None]);print('    T',k,'median',round(float(np.median(sub)),3),'<=3.5',int((sub<=3.5).sum()),'n',len(sub))
