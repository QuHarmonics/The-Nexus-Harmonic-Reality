from pathlib import Path
from hashlib import sha256
from itertools import permutations
from collections import defaultdict
import numpy as np
from scipy.linalg import expm
print('SEAL',sha256(Path(__file__).with_name('witness_relay_contract.txt').read_bytes()).hexdigest())

def err(a,b): return np.max(np.abs(a-b))
def close(a,b): assert err(a,b)<1e-10,err(a,b)
def dim(A): return int(np.sum(np.abs(np.linalg.svd(A,compute_uv=False)-1)<1e-9))
def Tmat(N): return np.roll(np.eye(N),1,axis=0)
def frame(P):
    ev,B=np.linalg.eigh(P); return B[:,ev>.5]
for N in (4,8):
    fibers=defaultdict(set)
    for C in permutations(range(N)):
        F=[0]*N
        for i in range(N): F[C[i]]=C[(i+1)%N]
        a=C[0]; orbit=[a]
        for i in range(N-1): orbit.append(F[orbit[-1]])
        assert tuple(orbit)==C
        Cp=tuple(F[x] for x in C)
        assert Cp==C[1:]+C[:1] and Cp.index(0)==(C.index(0)-1)%N
        Fp=[0]*N
        for i in range(N): Fp[Cp[i]]=Cp[(i+1)%N]
        assert F==Fp and Cp[0]==F[a]
        fibers[tuple(F)].add(a)
    assert all(len(s)==N for s in fibers.values())
    print(f'Own-method compile N={N}: {len(fibers)} shape fibers, each one {N}-cycle; all configurations recovered')
N=8; T=Tmat(N); I=np.eye(N)
u=np.array([1,0,-1,0,1,0,-1,0])/2; v=T@u
P=I-np.outer(u,u); Q=I-np.outer(v,v); S=I-np.outer(u,u)-np.outer(v,v)
W=(I-P)@T@P
close(W@v,-u); close(Q@W,W); close(S@W,0*W); close(T@W@v,-v)
close(T@P@T.T,Q); close(T@Q@T.T,P)
A=P@T@P; B=Q@T@Q; relay=P@T@Q@T@P
assert (dim(np.linalg.matrix_power(A,8)),dim(np.linalg.matrix_power(B,8)),dim(relay))==(6,6,7)
close(A@v,np.zeros(N)); close(relay@v,-v)
print('C8 quarter-turn: witness v -> -u -> -v; individual lossless 6, partner aperture catches witness, stationary partner lossless excludes it, relay 7')
# General nonorthogonal counterexample; same period, different witness geometry.
u=np.cos(np.pi/6)*np.ones(N)/np.sqrt(N)+np.sin(np.pi/6)*(-1.)**np.arange(N)/np.sqrt(N)
v=T@u; P=I-np.outer(u,u); Q=I-np.outer(v,v); W=(I-P)@T@P
close(T@Q@T.T,P); close(Q@T@P,T@P); assert dim(P@T@Q@T@P)==7
leak=np.linalg.norm(W,'fro'); outside=np.linalg.norm((I-Q)@W,'fro')
close(leak,np.sqrt(3)/2); close(outside,np.sqrt(3)/4)
assert dim(np.linalg.matrix_power(P@T@P,N))==6 and dim(np.linalg.matrix_power(Q@T@Q,N))==6
print(f'Nonorthogonal relay: witness norm={leak:.9f}, witness outside Q={outside:.9f}, full handoff loss=0, relay=7')
for N in (4,8,16,32):
    T=Tmat(N); I=np.eye(N)
    for d in (2**k for k in range(N.bit_length())):
        us=[]
        for j in range(d):
            u=np.zeros(N); u[j::d]=np.sqrt(d/N); us.append(u)
        V=np.column_stack(us); close(V.T@V,np.eye(d)); Ps=[I-np.outer(u,u) for u in us]
        close(T@us[-1],us[0]); A=Ps[0].copy()
        for j in range(d):
            close(T@Ps[j]@T.T,Ps[(j+1)%d]); A=Ps[(j+1)%d]@T@A
        close(A,np.linalg.matrix_power(T,d)@Ps[0]); assert dim(A)==N-1
        assert all(dim(np.linalg.matrix_power(P@T@P,N))==N-d for P in Ps)
        if d>1: assert all(np.linalg.norm(Ps[j]-Ps[0])>1 for j in range(1,d))
        print(f'N={N:2d} d={d:2d}: alone={N-d:2d} relay={N-1:2d} active={d-1:2d} blind=1')

def witness(U,Bs):
    N=U.shape[0]; L=len(Bs)-1; r=Bs[0].shape[1]; A=np.eye(r); Ws=[]
    for B,C in zip(Bs[:-1],Bs[1:]):
        Ws.append((np.eye(N)-C@C.T)@U@B@A); A=C.T@U@B@A
    V=np.vstack([A]+Ws); close(V.T@V,np.eye(r))
    full=Bs[-1]@A+sum(np.linalg.matrix_power(U,L-1-t)@W for t,W in enumerate(Ws))
    exact=np.linalg.matrix_power(U,L)@Bs[0]; close(full,exact); close(np.linalg.matrix_power(U.T,L)@full,Bs[0]);
    return A,full,err(full,exact)
N=8; I=np.eye(N); T=Tmat(N); B=I[:,1:]
A,full,e=witness(T,[B]*9); close(A,np.zeros((7,7))); close(full,B)
print(f'Stationary C8: projected rank={np.linalg.matrix_rank(A)}, actual full-cycle return rank={np.linalg.matrix_rank(B.T@full)}, first-exit reconstruction error={e:.2e}')
rng=np.random.default_rng(162); X=rng.normal(size=(8,8)); U=expm(.2*(X-X.T)); Bs=[np.linalg.qr(rng.normal(size=(8,2)))[0] for _ in range(13)]
A,full,e=witness(U,Bs)
print(f'Noncommuting variable apertures: first-exit reconstruction error={e:.2e}; repeated versus final-only read difference={np.linalg.norm(Bs[-1].T@full-A):.6f}')
for N in (4,16):
    for v,w in ((0,2),(1,3)):
        ds=[]
        for a in (0,1):
            H1={(v-1)*t%N for t in range(N)}; H2={(a+(w-1)*t)%N for t in range(N)}; ds.append(N-len(H1|H2))
        assert ds==([0,0] if v==0 else [N//2,N//2-1])
        print(f'Offset correction N={N}, velocities=({v},{w}), even/odd={ds}')
print('ALL ASSERTIONS PASSED')
