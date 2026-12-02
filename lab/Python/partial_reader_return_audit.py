import numpy as np
from math import gcd
from pathlib import Path
from hashlib import sha256

contract=Path(__file__).with_name('partial_reader_return_contract.txt').read_bytes()
print('SEAL',sha256(contract).hexdigest())

def audit(Us,Bs):
    r=Bs[0].shape[1]; n=Bs[0].shape[0]
    A=np.eye(r); defect=np.zeros((r,r)); V=np.eye(n); rows=[]
    for t,U in enumerate(Us):
        B,C=Bs[t:t+2]; M=C.T@U@B
        E=(np.eye(n)-C@C.T)@U@B
        defect+=A.T@E.T@E@A
        A=M@A; V=U@V
        rows.append((np.eye(n)-C@C.T)@V@Bs[0])
    err=np.max(np.abs(np.eye(r)-A.T@A-defect))
    stack=np.vstack(rows); _,s,Vh=np.linalg.svd(stack,full_matrices=False)
    W=Vh[s<1e-10].T
    vals=np.linalg.svd(A,compute_uv=False)
    k=np.count_nonzero(np.abs(vals-1)<1e-10)
    assert k==W.shape[1] and err<1e-10
    if k: assert np.max(np.abs((V@Bs[0]-Bs[-1]@A)@W))<1e-10
    return k,err,A,W

for n in range(2,7):
    N=2**n; I=np.eye(N); T=np.roll(I,1,axis=0); B=I[:,1:]
    print('N',N)
    for v in (-1,0,1,2,3,5):
        Bs=[np.roll(B,v*t,axis=0) for t in range(N+1)]
        k,err,A,W=audit([T]*N,Bs)
        expected=N-N//gcd(N,v-1)
        assert k==expected
        assert np.array_equal(A@A,A) and np.array_equal(A,A.T)
        print(f'  v={v:+d} lossless={k:2d} expected={expected:2d} defect_error={err:.2e}')
    # Outer reader co-moves, inner removes a second address, either fixed or
    # moving through odd addresses in co-moving coordinates. Outer excludes 0.
    for v in (0,2):
        Bs=[np.roll(I[:,[i for i in range(N) if i not in (0,(1+v*t)%N)]],t,axis=0) for t in range(N+1)]
        # ensure closed frame, cols sorted in comoving coordinates
        k,err,A,W=audit([T]*N,Bs)
        expected=N-2 if v==0 else N//2-1
        assert k==expected
        print(f'  nested inner stride={v} lossless={k} expected={expected}')

rng=np.random.default_rng(20261129)
# Generic example with a known nonempty intersection: 8 dimensions, three
# independent codimension-one exclusions in pulled-back initial coordinates.
N=8; I=np.eye(N); Ulist=[np.linalg.qr(rng.normal(size=(N,N)))[0] for _ in range(3)]
V=I; Bs=[I[:,1:]]
for t,U in enumerate(Ulist):
    V=U@V; Bs.append(V@I[:,[i for i in range(N) if i!=t+1]])
k,err,A,W=audit(Ulist,Bs)
assert k==4
print(f'generic orthogonal trajectory: lossless={k}, defect_error={err:.2e}')
print('ALL ASSERTIONS PASSED')
