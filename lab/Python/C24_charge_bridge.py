#!/usr/bin/env python3
"""The conserved 17-bit sector as an 18-bit binary interface; no candidate search.

18-bit state: p (3b), w (3b), four 3-bit cells d[0..3].
The 17-bit sectors are indexed by chi = ell(p) XOR XOR_i ell(d[i]).
"""
import numpy as np

N = 1 << 18
s = np.arange(N, dtype=np.int64)
mask = 7
ell_table = np.array([((x ^ (x >> 1)) & 1) for x in range(8)], dtype=np.int64)
P = np.array([x ^ (3 if ell_table[x] else 7) for x in range(8)], dtype=np.int64)
A = np.array([x ^ (4 * ell_table[x]) for x in range(8)], dtype=np.int64)
orb = np.array([0, 1, 1, 2, 2, 3, 3, 0], dtype=np.int64)
part = np.array([0, 0, 1, 0, 1, 0, 1, 1], dtype=np.int64)

def unpack(z):
    return ((z >> 3) & 7, z & 7, np.stack([((z >> (6 + 3*j)) & 7) for j in range(4)], axis=1))

def pack(p,w,d):
    return w | (p << 3) | (d[:,0] << 6) | (d[:,1] << 9) | (d[:,2] << 12) | (d[:,3] << 15)

def charge(p,d):
    q=ell_table[p].copy()
    for j in range(4): q^=ell_table[d[:,j]]
    return q

p,w,d=unpack(s)
row=np.arange(N)
o=orb[p]
t=part[p]
dp=np.where(t==0, d[row,o], A[d[row,o]])
x=dp^w
y=P[x]
assert np.array_equal(ell_table[P],ell_table)

# W: write through current cell port, retaining p.
dw=d.copy(); dw[row,o]^=np.where(t==0,y,A[y])
W=pack(p,y,dw)
# S: move the position through the carry, keeping field+carry fixed.
S=pack(p^P[w],w,d)
assert np.array_equal(S[S],s)
# F = S after W, important to take *post-write* carry.
F=S[W]
# Direct inverse by reversing port readings, not enumerating cycles.
Sinv=S
Winv=np.empty(N,dtype=np.int64);Winv[W]=s
assert np.unique(W).size==N
assert np.unique(F).size==N
Finv=Winv[S]
assert np.array_equal(Finv[F],s)

chi0=charge(p,d)
pw,ww,dww=unpack(W); chiW=charge(pw,dww)
pf,wf,df=unpack(F); chiF=charge(pf,df)
k=ell_table[x]
assert np.array_equal(ell_table[y],k)
assert np.array_equal(chiW,chi0^k)
assert np.array_equal(chiF,chi0)
assert np.array_equal(ell_table[P[y]],ell_table[y])
# S on the intermediate state cancels exactly the charge displacement.
assert np.array_equal((chiW^chiF),ell_table[ww])
# The same displacement is observable from the resulting carry (no hidden bit).
assert np.array_equal(ell_table[wf],k)

# Correct global QA on the lifted 18-bit domain, independent of missing C=u half-domain.
dqa=d.copy()
dqa[row,o]^=(w & 4)
wqa=((dp^w^3)&3)|(w&4)
QA=pack(p,wqa,dqa)
assert np.array_equal(QA[QA],s)
assert np.array_equal(QA[W[QA]],Winv)
assert np.array_equal(charge(*[unpack(QA)[i] for i in [0,2]]),chi0)
# The simple composite S Q is not an involution; record the obstruction.
SQ=S[QA]
SQ2=SQ[SQ]
pqa,wqa,dqa_out=unpack(QA)
chiQA=charge(pqa,dqa_out)
chiSQ=charge(*[unpack(SQ)[i] for i in [0,2]])
assert np.array_equal(chiQA,chi0)
assert np.array_equal(ell_table[wqa],k)
assert np.array_equal(chiSQ,chi0^k)
# The non-involutive pairing S Q leaves the 17-bit sector exactly when k=1.
F_twin=S[Winv]
pt,wt,dt=unpack(F_twin)
chi_twin=charge(pt,dt)
assert np.array_equal(S[F_twin[S]],Finv)
# Four derived charge-compensated MOVE providers, j=0..3: each toggles one cell low bit
# whenever the position move crosses charge. These are ALTERNATIVE circuits, not S.
compensated=[]
for j in range(4):
    dj=d.copy();dj[:,j]^=ell_table[w]
    m=pack(p^P[w],w,dj)
    mp, mw, md=unpack(m)
    assert np.array_equal(charge(mp,md),chi0)
    assert np.array_equal(m[m],s)
    compensated.append(int(np.sum(m!=S)))

print('states',N,'fixed_charge_0',int((chi0==0).sum()),'fixed_charge_1',int((chi0==1).sum()))
print('W_cross_0_to_1',int(np.sum((chi0==0)&(chiW==1))))
print('W_cross_1_to_0',int(np.sum((chi0==1)&(chiW==0))))
print('S_at_W_cross_1_to_0',int(np.sum((chi0==0)&(chiW==1)&(chiF==0))))
print('F_charge_cross',int(np.sum(chi0!=chiF)))
print('syndrome_k_0',int(np.sum(k==0)),'syndrome_k_1',int(np.sum(k==1)))
print('SQ_squared_nonfixed',int(np.sum(SQ2!=s)))
print('SQ_cross_0_to_1',int(np.sum((chi0==0)&(chiSQ==1))))
print('QA_carry_syndrome_mismatch',int(np.sum(ell_table[wqa]!=k)))
print('twin_cross_0_to_1',int(np.sum((chi0==0)&(chi_twin==1))))
print('charge_corrected_move_implementations',len(compensated),'per_map_word_changes',compensated)
print('raw_state p w d0 d1 d2 d3 chi_pre x y syndrome chi_after_W chi_after_S new_p new_w')
for target in (0,1):
    idxs=np.flatnonzero((chi0==0)&(k==target))[:4]
    for i in idxs:
        print(int(i),int(p[i]),int(w[i]),*(int(z) for z in d[i]),int(chi0[i]),int(x[i]),int(y[i]),int(k[i]),int(chiW[i]),int(chiF[i]),int(pf[i]),int(wf[i]))
