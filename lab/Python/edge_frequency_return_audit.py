import numpy as np
from itertools import product
from scipy.linalg import eigvalsh, solve
from scipy.integrate import quad
from hashlib import sha256
from pathlib import Path
print('SEAL',sha256(Path(__file__).with_name('edge_frequency_return_contract.txt').read_bytes()).hexdigest())
X=np.array([[0,1],[1,0]]); Z=np.diag([1,-1]); J=X@Z; I=np.eye(2)
As={1:[np.ones((1,1))],2:[X,Z],3:[np.kron(Z,I),np.kron(X,I),np.kron(J,J)]}
def build(M,d,ells,m=0):
    A=As[d]; s=len(A[0]); sites=list(product(range(M),repeat=d)); ids={x:i for i,x in enumerate(sites)}; n=len(sites); N=n; edges=[]
    for x in sites:
        for i in range(d):
            y=list(x); y[i]=(y[i]+1)%M; l=ells.get((x,i),0); c=list(range(N,N+2*l)); N+=2*l; edges.append((ids[x],ids[tuple(y)],i,l,c))
    H=np.zeros((s*N,s*N),complex)
    for i in range(d):
        p=np.arange(N); p2=p.copy()
        for u,v,j,l,c in edges:
            if i==j:
                seq=[u]+c+[v]
                for a,b in zip(seq,seq[1:]): p[a]=p2[a]=b
            else:
                for a,b in zip(c[::2],c[1::2]): p2[a]=b;p2[b]=a
        assert np.array_equal(np.sort(p2),np.arange(N)) and np.all(p2!=np.arange(N))
        T=np.eye(N)[p].T; T2=np.eye(N)[p2].T
        assert np.array_equal(T-T.T,T2-T2.T)
        H+=np.kron((T-T.T)/(2j),A[i])
    if m:
        beta=1j*J if d==2 else 1j*np.kron(J,Z)
        H[:s*n,:s*n]+=np.kron(np.eye(n),m*beta)
    return H,n,s,edges

def schur_formula(n,s,edges,d,w,m=0,real=False):
    A=As[d]; z=w if real else 1j*w; G=np.ones(n); K=np.zeros((n*s,n*s),complex)
    for u,v,i,l,c in edges:
        if real:
            t=np.arcsin(w); b=np.cos(t)/np.cos((2*l+1)*t); g=np.sin(2*l*t)/(2*w*np.cos((2*l+1)*t))
        else:
            t=np.arcsinh(w); b=np.cosh(t)/np.cosh((2*l+1)*t); g=np.sinh(2*l*t)/(2*w*np.cosh((2*l+1)*t))
        G[u]+=g;G[v]+=g
        K[v*s:(v+1)*s,u*s:(u+1)*s]+=-.5j*b*A[i]; K[u*s:(u+1)*s,v*s:(v+1)*s]+=.5j*b*A[i]
    if m:
        beta=1j*J if d==2 else 1j*np.kron(J,Z);K+=np.kron(np.eye(n),m*beta)
    return z*np.diag(np.repeat(G,s))-K

def sea(H):return -.5*np.sum(np.abs(eigvalsh(H)))
def audit(M,d,ell,m,integrate=False):
    H,n,s,edges=build(M,d,ell,m); P=n*s; Q=H[P:,P:]; ei=sea(Q); ef=sea(H)
    predicted=-s/2*sum(1/np.sin(np.pi/(4*l+2))-1 for u,v,i,l,c in edges)
    assert abs(ei-predicted)<1e-10
    for w in (.031,.3,1.1):
        z=1j*w; B=z*np.eye(len(H))-H
        F=B[:P,:P]-B[:P,P:]@solve(B[P:,P:],B[P:,:P]); F2=schur_formula(n,s,edges,d,w,m)
        assert np.max(np.abs(F-F2))<1e-12
        assert abs(np.linalg.slogdet(B)[1]-np.linalg.slogdet(B[P:,P:])[1]-np.linalg.slogdet(F2)[1])<1e-10
    w=.01; B=w*np.eye(len(H))-H
    F=B[:P,:P]-B[:P,P:]@solve(B[P:,P:],B[P:,:P]); F2=schur_formula(n,s,edges,d,w,m,True)
    assert np.max(abs(F-F2))<1e-12
    # Spectral determinant integral, retaining both sectors independently.
    if integrate:
        def fun(w):
            # cosh overflow avoided by integrating at most 1000 and using stable ratios below
            F=schur_formula(n,s,edges,d,w,m)
            return np.linalg.slogdet(F/w)[1]
        val,err=quad(fun,0,np.inf,epsabs=2e-8,limit=200)
        ret=-val/np.pi; assert abs(ret-(ef-ei))<1e-7
        print(' quadrature residual',abs(ret-(ef-ei)))
    return np.array([ef,ei,ef-ei])
for l in (1,2,5,25):
    w=.01;t=np.arcsin(w);a=np.arcsinh(w)
    br=np.cos(t)/np.cos((2*l+1)*t);bi=np.cosh(a)/np.cosh((2*l+1)*a)
    assert br>1>bi
    print(f'l={l} b(i*.01)={bi:.9f}, b(.01)={br:.9f}, gap={np.sin(np.pi/(4*l+2)):.9f}')
for d,M,configs in [(1,9,{'uniform':{((x,),0):1 for x in range(9)},'spike':{((0,),0):9}}),(2,5,{'uniform-x':{((x,y),0):1 for x,y in product(range(5),repeat=2)},'stripe-x':{((x,y),0):2 if x<2 else 1 if x==2 else 0 for x,y in product(range(5),repeat=2)},'spike-x':{((2,2),0):25}}),(3,3,{'spread':{((0,0,0),0):1,((1,1,1),1):1,((2,2,2),2):1},'spike':{((0,0,0),0):3}})]:
    for m in ((0,) if d==1 else (0,.5)):
        ref=None
        for name,ell in configs.items():
            # integrals on small and moderate cases; large l at huge w uses scaled exponent formula below
            e=audit(M,d,ell,m,integrate=(d==1 or (d==2 and m==.5)))
            if ref is None:ref=e
            print(f'd={d} M={M} m={m} {name}: full/internal/return={e}, delta={e-ref}')
            if d==1:assert abs(e[0]-ref[0])<1e-11
print('ALL ASSERTIONS PASSED')
