import numpy as np
from scipy.linalg import eigh,solve_continuous_lyapunov,eigvals
from collections import deque
from hashlib import sha256
from pathlib import Path
print('SEAL',sha256(Path(__file__).with_name('fixed_bus_contract.txt').read_bytes()).hexdigest())
def moves(b,c,n,V=True,W=True):
    if V:
        for i in range(n-1):
            if ((b>>i)&1,(c>>i)&1,(c>>(i+1))&1) in ((1,1,0),(0,0,1)):
                yield (b^(1<<i),c^(3<<i)),'V'
    if W:
        for i in range(n):
            if ((b^c)>>i)&1: yield (b^(1<<i),c^(1<<i)),'W'
def reach(start,fn):
    seen={start}; q=deque([start])
    while q:
        for x in fn(q.popleft()):
            if x not in seen: seen.add(x);q.append(x)
    return seen
for n in (3,4):
    N=1<<n; states=[(b,c) for b in range(N) for c in range(N)]; ix={s:i for i,s in enumerate(states)}
    H=np.zeros((N*N,N*N)); edges=0
    for s in states:
        for t,kind in moves(*s,n):
            assert sum(s)==sum(t)
            assert (t[1].bit_count()-s[1].bit_count()) in ((0,) if kind=='V' else (-1,1))
            H[ix[t],ix[s]]=1;edges+=1
    assert np.array_equal(H,H.T)
    for K in range(2*N-1):
        sl={s for s in states if sum(s)==K}; assert reach(next(iter(sl)),lambda s:(t for t,_ in moves(*s,n)))==sl
    assert all(sum(1 for t,kind in moves(*s,n) if kind=='V')==0 and sum(1 for t,kind in moves(*s,n) if kind=='W')==n for s in states if sum(s)==N-1)
    for k in range(N):
        j=min(n-1,((k+1)&-(k+1)).bit_length()-1)
        path={(k+1-(1<<i),1<<i) for i in range(j+1)}
        assert reach((k,1),lambda s:(t for t,_ in moves(*s,n,W=False)))==path
        exits=[s for s in path if s[0]&s[1]==0]
        assert exits==([] if k==N-1 else [(k+1-(1<<j),1<<j)])
    print('FULL',n,len(states),'edges',edges//2,'slices',2*N-1,'all initial k',N)
    # exact block of full H: all transitions to/from full basis accounted for by K
    K=1<<(n-1); sl=[s for s in states if sum(s)==K]; ids=[ix[s] for s in sl]; A=H[np.ix_(ids,ids)]; tokens=np.array([c.bit_count() for b,c in sl]); initial=sl.index((K-1,1)); terminal=sl.index((K,0)); times=np.linspace(0,30,3001)
    for D in (0,4,16,64):
        vals,vec=eigh(A+np.diag(D*tokens)); psi=vec@ (vec[initial,:].conj()[:,None]*np.exp(-1j*vals[:,None]*times)); P=abs(psi)**2
        print('COHERENT',n,D,'max outside Nc1',round(float(P[tokens!=1].sum(axis=0).max()),8),'max target',round(float(P[terminal].max()),8),'max multi',round(float(P[tokens>1].sum(axis=0).max()),8))
# cold sink: exact no-jump evolution in path; integrated survival from Lyapunov
for j in range(0,9):
    L=j+1; H=np.eye(L,k=1)+np.eye(L,k=-1)
    for kap in (0.5,1,2,4):
        A=-1j*H.astype(complex);A[-1,-1]-=kap/2
        assert np.max(eigvals(A).real)<0
        Q=solve_continuous_lyapunov(A.conj().T,-np.eye(L)); tau=Q[0,0].real
        pred=L/kap+kap*(L-1)/4 # corrected after the initial run; verified independently in activation_return_audit.py
        assert abs(tau-pred)<1e-9
        print('SINK',j,kap,round(tau,8),round(pred,8))
# two-counter path: no W; all V and port exchange on
n=4
start=(0,8,3,0); end=(7,0,0,4)
def dual(s,activation=False):
    a,c,b,d=s[:4]
    for (x,y),_ in moves(a,c,n,W=False):yield (x,y,b,d)+s[4:]
    for (x,y),_ in moves(b,d,n,W=False):yield (a,c,x,y)+s[4:]
    if (c^d)&1:yield (a,c^1,b,d^1)+s[4:]
    if activation:
        t=s[4]
        for (x,y),kind in moves(a,c,n,V=False):
            if y.bit_count()-c.bit_count()==2*t-1:yield (x,y,b,d,1-t)
        for (x,y),kind in moves(b,d,n,V=False):
            if y.bit_count()-d.bit_count()==2*t-1:yield (a,c,x,y,1-t)
r=reach(start,dual);assert end in r and all(sum(s)==11 and s[1].bit_count()+s[3].bit_count()==1 for s in r)
print('TWO BUS PATH',len(r),sorted(r),'degrees',sorted(len(list(dual(s))) for s in r))
s0=(8,0,3,0,1);s1=(7,0,4,0,1); rr=reach(s0,lambda s:dual(s,True));assert s1 in rr and all(sum(s[:4])==11 and s[1].bit_count()+s[3].bit_count()+s[4]==1 for s in rr)
print('SHARED ACTIVATION',len(rr),'resting states',sorted((s[0],s[2]) for s in rr if s[4]),'target reachable',s1 in rr)
