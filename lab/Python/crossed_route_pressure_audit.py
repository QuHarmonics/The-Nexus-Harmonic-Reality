import numpy as np
from itertools import product,combinations
from scipy.linalg import eigvalsh
from scipy.integrate import quad
from hashlib import sha256
from pathlib import Path
print('SEAL',sha256(Path(__file__).with_name('crossed_route_pressure_contract.txt').read_bytes()).hexdigest())
X=np.array([[0,1],[1,0]]); Z=np.diag([1,-1]); J=X@Z; I=np.eye(2)
As={1:[np.ones((1,1))],2:[X,Z],3:[np.kron(Z,I),np.kron(X,I),np.kron(J,J)]}
def build(M,d,ells):
    A=As[d]; s=len(A[0]); sites=list(product(range(M),repeat=d)); ids={x:i for i,x in enumerate(sites)}; n=len(sites); N=n; edges=[]
    for x in sites:
        for i in range(d):
            y=list(x);y[i]=(y[i]+1)%M;l=ells.get((x,i),0);c=list(range(N,N+2*l));N+=2*l;edges.append((ids[x],ids[tuple(y)],i,c))
    Ds=[]
    for i in range(d):
        p=np.arange(N)
        for u,v,j,c in edges:
            if i==j:
                seq=[u]+c+[v]
                for a,b in zip(seq,seq[1:]):p[a]=b
            else:
                for a,b in zip(c[::2],c[1::2]):p[a]=b;p[b]=a
        assert np.array_equal(np.sort(p),np.arange(N)) and np.all(p!=np.arange(N))
        T=np.eye(N,dtype=int)[p].T;Ds.append((T-T.T)/(2j))
    K=sum(np.kron(D,a) for D,a in zip(Ds,A));S=sum(D@D for D in Ds);S0=np.kron(S,np.eye(s));C=np.zeros_like(K);c2=0.
    for i,j in combinations(range(d),2):
        B=Ds[i]@Ds[j]-Ds[j]@Ds[i];C+=np.kron(B,A[i]@A[j]);c2+=np.sum(abs(B)**2)
    assert np.array_equal(K@K,S0+C)
    assert np.array_equal(np.trace(C.reshape(N,s,N,s),axis1=1,axis2=3),np.zeros((N,N)))
    assert abs(np.sum(abs(C)**2)-s*c2)<1e-12
    e=eigvalsh(K);a=np.maximum(eigvalsh(S),0);a[a<1e-13]=0;return c2,e,a,s

def read(c2,e,a,s,m):
    E=-.5*np.sqrt(e*e+m*m).sum();B=-s*.5*np.sqrt(a+m*m).sum();R=E-B
    assert R>=-1e-10
    if c2==0:assert abs(R)<1e-10
    if m==32 and c2:assert abs(m**3*R/(s*c2/16)-1)<.01
    return E,B,R
configs=[(1,9,{'uniform':{((x,),0):1 for x in range(9)},'spike':{((0,),0):9}}),(2,5,{'uniform':{((x,y),0):1 for x,y in product(range(5),repeat=2)},'stripe':{((x,y),0):2 if x<2 else 1 if x==2 else 0 for x,y in product(range(5),repeat=2)},'spike':{((2,2),0):25},'fixed-support 1+24':{((0,0),0):1,((2,2),0):24},'fixed-support 12+13':{((0,0),0):12,((2,2),0):13}}),(3,3,{'spread':{((0,0,0),0):1,((1,1,1),1):1,((2,2,2),2):1},'spike':{((0,0,0),0):3}})]
for d,M,cs in configs:
    obs={}
    for name,ell in cs.items():
        c,e,a,s=build(M,d,ell);obs[name]=(c,e,a,s)
        print(f'd={d} {name}: comm={c:.8f}')
        for m in (0,.5,4,32):
            E,B,R=read(c,e,a,s,m); print(f' m={m:4g} full={E:+.9f} scalar={B:+.9f} curvature={R:+.9f} m^3*curv={m**3*R:.9f}')
        # integral evaluated with m=.5 to keep integrand regular at zero
        m=.5
        def f(w):
            # log determinant ratio, log1p reduces cancellation at infinity
            z=w*w+m*m
            return -(np.log1p(e*e/z).sum()-s*np.log1p(a/z).sum())/(2*np.pi)
        q,err=quad(f,0,np.inf,epsabs=2e-10,limit=200)
        assert abs(q-read(c,e,a,s,m)[2])<1e-8
        print(' integral residual',abs(q-read(c,e,a,s,m)[2]))
    if d==2:
        x=obs['fixed-support 1+24'];y=obs['fixed-support 12+13'];assert x[0]==y[0]
        print('FIXED COMMUTATOR delta full,scalar,curvature:',np.array(read(*y,0))-np.array(read(*x,0)))
print('ALL ASSERTIONS PASSED')
