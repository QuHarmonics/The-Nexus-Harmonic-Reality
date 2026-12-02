import numpy as np
from scipy.linalg import eigh
from itertools import product
from pathlib import Path
from hashlib import sha256
print('SEAL',sha256(Path(__file__).with_name('route_delay_contract.txt').read_bytes()).hexdigest())
I=np.eye(2); Z=np.diag([1.,-1.]); X=np.array([[0.,1.],[1.,0.]]); J=X@Z
A={1:[np.ones((1,1))],2:[X,Z],3:[np.kron(Z,I),np.kron(X,I),np.kron(J,J)]}
def routes(M,d,anchors,k):
    sites=list(product(range(M),repeat=d)); ix={x:i for i,x in enumerate(sites)}
    n=len(sites); N=n+len(anchors)*k
    chain={ix[x]:list(range(n+j*k,n+(j+1)*k)) for j,x in enumerate(anchors)}
    P=[]; W=[]
    for i in range(d):
        p=np.empty(N,dtype=int); w=np.ones(N,dtype=int)
        for x,u in ix.items():
            y=list(x); y[i]=(y[i]+1)%M; v=ix[tuple(y)]
            c=chain.get(u,[]); seq=[u]+c+[v]
            for a,b in zip(seq,seq[1:]): p[a]=b; w[a]=int(b==v)
        assert np.array_equal(np.sort(p),np.arange(N)) and np.all(p!=np.arange(N))
        assert np.sum(w)==n
        for x,u in ix.items():
            y=list(x); y[i]=(y[i]+1)%M; v=ix[tuple(y)]
            a=p[u]; t=1
            while a>=n: a=p[a]; t+=1
            assert a==v and t==1+(k if u in chain else 0)
        P.append(p); W.append(w)
    return P,W,n,N

def hams(M,d,anchors,k):
    P,W,n,N=routes(M,d,anchors,k); a=A[d]; s=a[0].shape[0]
    H=np.zeros((s*N,s*N),complex); V=H.copy()
    for i,(p,w) in enumerate(zip(P,W)):
        T=np.zeros((N,N)); T[p,np.arange(N)]=1
        H+=np.kron(a[i],(T-T.T)/(2j))
        if i==0:
            B=np.zeros_like(T); B[p,np.arange(N)]=w
            V+=np.kron(a[i],(B+B.T)/2)
    U=np.kron(np.eye(s),np.ones((N,1))/np.sqrt(N))
    assert np.max(abs(H@U))<1e-12
    assert np.max(abs(U.T@V@U-(n/N)*a[0]))<1e-12
    if d>1 and anchors and k: assert np.any(P[0][P[1]]!=P[1][P[0]])
    return H,V,U,n,N
for k in (1,2,3):
    P,W,n,N=routes(11,1,[(0,)],k)
    q=.0123; T=np.zeros((N,N),complex); T[P[0],np.arange(N)]=np.exp(1j*q*W[0]);
    target=np.exp(1j*(q*n+2*np.pi*np.arange(N))/N)
    er=max(min(abs(z-target)) for z in np.linalg.eigvals(T)); assert er<1e-12
    print(f'1D L=11 k={k}: return ticks={N}, speed={n/N:.9f}, eigenphase residual={er:.2e}')
for d,Ms in [(2,(3,4,5,7)),(3,(3,5))]:
    for M in Ms:
        for k in (1,2):
            H,V,U,n,N=hams(M,d,[(0,)*d],k)
            e,Q=eigh(H); Q=Q[:,abs(e)<1e-9]; sl=eigh(Q.conj().T@V@Q,eigvals_only=True)
            if Q.shape[1]==U.shape[1]: assert np.max(abs(np.sort(sl)-np.sort(eigh((n/N)*A[d][0],eigvals_only=True))))<1e-10
            print(f'{d}D M={M} k={k}: N={N}, uniform={n/N:.9f}, null={Q.shape[1]}, slopes={np.round(sl,7)}')
# vacuum interaction, exact trace of square root via eigenvalues of K
M=5; d=3; k=2; o=(0,0,0); masses=np.array([0.,.2,1.,4.])
def sea(anchors):
    H,_,_,n,N=hams(M,d,anchors,k); e=eigh(H,eigvals_only=True)
    return -.5*np.sqrt(e[:,None]**2+masses[None,:]**2).sum(axis=0),np.sum(e**2),np.sum(e**4)
f=sea([]); b=sea([o]);print('3D pair k=2 masses',masses,'one-body moments delta',np.array(b[1:])-np.array(f[1:]))
for x in [(1,0,0),(2,0,0),(1,1,0),(1,1,1),(2,2,2)]:
    c=sea([o,x]); print('pair',x,'V',np.array2string(c[0]-2*b[0]+f[0],precision=9),'pair moments',np.array(c[1:])-2*np.array(b[1:])+np.array(f[1:]))
print('ALL ASSERTIONS PASSED (pair signs observational)')
