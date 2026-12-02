from pathlib import Path
from hashlib import sha256
from itertools import permutations
from collections import Counter
from math import factorial,gcd,lcm
import numpy as np
print('SEAL',sha256(Path(__file__).with_name('shape_program_contract.txt').read_bytes()).hexdigest())
for N in [4,8]:
    counts=Counter(); tests=0
    for C in permutations(range(N)):
        F=[0]*N
        for i in range(N): F[C[i]]=C[(i+1)%N]
        F=tuple(F); counts[F]+=1
        phase=C.index(0)
        canon=[0]
        for i in range(N-1): canon.append(F[canon[-1]])
        assert tuple(canon[(i-phase)%N] for i in range(N))==C
        for a in range(N):
            b=(a+1)%N
            S=list(range(N)); S[a],S[b]=b,a
            D=[S[x] for x in C]; H=[0]*N
            for i in range(N): H[D[i]]=D[(i+1)%N]
            assert H==[S[F[S[i]]] for i in range(N)]
            tests+=1
    assert len(counts)==factorial(N-1) and set(counts.values())=={N}
    print(f'Program quotient N={N}: {factorial(N)} configurations -> {len(counts)} successor shapes, {N} phases each; {tests} local updates verified')
for N in [4,8,16,32]:
    T=np.roll(np.eye(N,dtype=int),1,axis=0); I=np.eye(N,dtype=int)
    supports=Counter(); maxerr=0
    for a in range(N):
        for b in range(a+1,N):
            S=I.copy(); S[:,[a,b]]=S[:,[b,a]]
            F=S@T@S; D=F-T
            supp=set(np.flatnonzero(np.any(D,axis=0)))
            assert supp=={a,b,(a-1)%N,(b-1)%N}
            assert np.linalg.matrix_rank(D)==2 and np.array_equal(S@F@S,T)
            supports[len(supp)]+=1
    print(f'Native shape surgery N={N}: rank 2 for all {N*(N-1)//2} swaps; changed columns {dict(supports)}')
    # Translation symmetry permits initial aperture a1=0, enumerate every relative offset.
    holes={(v,a):sum(1<<k for k in {(a+(v-1)*t)%N for t in range(N)}) for v in range(N) for a in range(N)}
    for v in range(N):
        for w in range(N):
            for a in range(N):
                g,h=gcd(N,v-1),gcd(N,w-1)
                actual=N-(holes[v,0]|holes[w,a]).bit_count()
                pred=N-N//g-N//h+(N//lcm(g,h) if a%gcd(g,h)==0 else 0)
                assert actual==pred
    print(f'Two independent readers N={N}: {N**3} velocity/relative-offset cases exact')
N=8; T=np.roll(np.eye(N),1,axis=0); I=np.eye(N)
u=np.array([1,0,-1,0,1,0,-1,0])/2; v=T@u
P=I-np.outer(u,u); Q=I-np.outer(v,v)
Bp=np.linalg.eigh(P)[1][:,1:]; Bq=np.linalg.eigh(Q)[1][:,1:]
rank=lambda A: int(np.sum(abs(np.linalg.svd(A,compute_uv=False)-1)<1e-10))
a=rank(np.linalg.matrix_power(Bp.T@T@Bp,8)); b=rank(np.linalg.matrix_power(Bq.T@T@Bq,8)); pair=rank(np.linalg.matrix_power(Bp.T@T@Bq@Bq.T@T@Bp,8))
assert (a,b,pair)==(6,6,7)
print('Relay independently tested: ',a,b,pair)
B=I[:,1:]; A=np.eye(7); Ws=[]
for t in range(8):
    Ws.append((I-B@B.T)@T@B@A)
    A=B.T@T@B@A
W=np.vstack(Ws); Wc=W[np.any(W,axis=1)]
assert Wc.shape==(7,7) and np.array_equal(Wc.T@Wc,np.eye(7)) and not np.any(A)
# A square orthogonal dilation: first seven columns equal [A;Wc], other columns supply inverse path.
V=np.block([[np.zeros((7,7)),Wc.T],[Wc,np.zeros((7,7))]])
assert np.array_equal(V.T@V,np.eye(14)) and np.array_equal(V@V,np.eye(14))
print('Witness compressed to actual reversible 14-address joint permutation; local 7->0, witness rank 7; inverse exact')
print('ALL ASSERTIONS PASSED')
