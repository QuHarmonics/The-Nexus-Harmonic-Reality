from pathlib import Path
from hashlib import sha256
import numpy as np
from scipy.linalg import eigh
from itertools import product
print('SEAL',sha256(Path(__file__).with_name('even_chain_return_contract.txt').read_bytes()).hexdigest())
I=np.eye(2,dtype=np.int64); Z=np.diag([1,-1]); X=np.array([[0,1],[1,0]]); J=X@Z
A={1:[np.ones((1,1),dtype=np.int64)],2:[X,Z],3:[np.kron(Z,I),np.kron(X,I),np.kron(J,J)]}
def build(M,d,profile):
    a=A[d]; s=len(a[0]); S=sum(a); assert np.array_equal(S@S,d*np.eye(s,dtype=int))
    sites=list(product(range(M),repeat=d)); ix={x:i for i,x in enumerate(sites)}; n=len(sites); N=n
    chains={}
    for x,k in profile.items():
        assert k%2==0; chains[ix[x]]=list(range(N,N+k)); N+=k
    K=np.zeros((s*N,s*N),dtype=np.int64); K0=np.zeros((s*n,s*n),dtype=np.int64)
    L=np.zeros((s*N,s*n),dtype=np.int64); L[:s*n]=d*np.eye(s*n,dtype=np.int64)
    G=d*d*np.eye(s*n,dtype=np.int64)
    for i,ai in enumerate(a):
        for x,u in ix.items():
            y=list(x);y[i]=(y[i]+1)%M;v=ix[tuple(y)]
            seq=[u]+chains.get(u,[])+[v]
            K0[s*v:s*(v+1),s*u:s*(u+1)]+=ai; K0[s*u:s*(u+1),s*v:s*(v+1)]-=ai
            for b,c in zip(seq,seq[1:]):
                K[s*c:s*(c+1),s*b:s*(b+1)]+=ai;K[s*b:s*(b+1),s*c:s*(c+1)]-=ai
    for x,u in ix.items():
        if u not in chains:continue
        B=np.zeros((s,s*n),dtype=np.int64); P=np.zeros_like(B);P[:,s*u:s*(u+1)]=d*np.eye(s,dtype=int)
        for i,ai in enumerate(a):
            y=list(x);y[i]=(y[i]+1)%M;v=ix[tuple(y)];B[:,s*v:s*(v+1)]+=S@ai
        c=chains[u]
        for j,v in enumerate(c):L[s*v:s*(v+1)]=B if j%2==0 else P
        G+=len(c)//2*(P.T@P+B.T@B)
    assert np.array_equal(K@L,np.vstack([d*K0,np.zeros((s*(N-n),s*n),dtype=int)]))
    assert np.array_equal(L.T@L,G)
    # Uniform embedding (site-major ordering)
    U=np.tile(np.eye(s),(n,1))/np.sqrt(n)
    assert np.max(abs(U.T@G@U/d**2-N/n*np.eye(s)))<1e-12
    H=K/(2j); H0=K0/(2j); g=G/d**2; z=s*n
    C=H[z:,z:]; B=H[z:,:z]
    assert min(abs(eigh(C,eigvals_only=True)))>1e-8
    assert np.max(abs(H[:z,:z]-B.conj().T@np.linalg.solve(C,B)-H0))<1e-12
    def pencil(E):return H[:z,:z]-E*np.eye(z)+B.conj().T@np.linalg.solve(E*np.eye(len(C))-C,B)
    delta=1e-5; err=np.max(abs((pencil(delta)-pencil(-delta))/(2*delta)+g)); assert err<1e-8
    null=np.sum(abs(eigh(H,eigvals_only=True))<1e-9); expect=s*(1 if M%2 else 2**d); assert null==expect
    print(f'd={d} M={M} n={n} N={N}: exact lift/norm, null={null} expected={expect}, Schur derivative err={err:.3e}, uniform norm={N/n:.9f}')
for d in [1,2,3]:
    for M in [3,4]:
        build(M,d,{(0,)*d:2,(1,)+(0,)*(d-1):4,(2,)*d:6})
for d in [1,2,3]:
    S=sum(A[d]);s=len(S);T=np.roll(np.eye(3),1,axis=0);H=np.kron((T-T.T)/(2j),S);e=eigh(H,eigvals_only=True);t=np.repeat([-np.sqrt(3*d)/2,0,np.sqrt(3*d)/2],s);assert np.max(abs(e-t))<1e-12
    print(f'homogeneous k=2 d={d}: total bands={3*s}, low={s}, internal bands={2*s}, gap={np.sqrt(3*d)/2:.9f}')
print('ALL ASSERTIONS PASSED')
