import numpy as np
from scipy import sparse as sp
from scipy.linalg import eigvalsh
from itertools import product, combinations
from hashlib import sha256
from pathlib import Path
print('SEAL',sha256(Path(__file__).with_name('local_route_curvature_contract.txt').read_bytes()).hexdigest())
L=5; d=4; sites=list(product(range(L),repeat=3)); ids={x:i for i,x in enumerate(sites)}; n=len(sites); dim=2*n
I=np.eye(2,dtype=int); X=np.array([[0,1],[1,0]]); Z=np.diag([1,-1]); J=X@Z
A=[np.kron(Z,I),np.kron(X,I),np.kron(J,J)]; B=np.kron(J,Z)
for i in range(3):
    assert np.array_equal(A[i]@A[i],np.eye(d)) and not np.any(A[i]@B+B@A[i])
    for j in range(i): assert not np.any(A[i]@A[j]+A[j]@A[i])
assert np.array_equal(B@B,-np.eye(d))
def shift(x,i):
    y=list(x); y[i]=(y[i]+1)%L; return tuple(y)
def routes(b):
    ts=[]
    for i in range(3):
        dest=[2*ids[shift(x,i)]+(a^int(b[ids[x],i])) for x in sites for a in range(2)]
        assert len(set(dest))==dim
        ts.append(sp.csr_matrix((np.ones(dim,dtype=np.int64),(dest,np.arange(dim))),shape=(dim,dim)))
    return ts
def flux(b):
    f={}
    for x in sites:
        for i,j in combinations(range(3),2):
            f[x,i,j]=int(b[ids[x],i]^b[ids[shift(x,i)],j]^b[ids[shift(x,j)],i]^b[ids[x],j])
    return f
def cubes(f):
    return [f[x,0,1]^f[shift(x,2),0,1]^f[x,0,2]^f[shift(x,1),0,2]^f[x,1,2]^f[shift(x,0),1,2] for x in sites]
b0=np.zeros((n,3),dtype=np.int8); b1=b0.copy(); b1[0,0]=1
f=flux(b1); assert sum(f.values())==4 and not any(cubes(f)); print('nontrivial plaquettes', [k for k,v in f.items() if v]); print('cube parity residual',sum(cubes(f)))
# local address rename, no physical edge change
h=np.zeros(n,dtype=np.int8); h[0]=1
b_g=np.array([[h[ids[x]]^h[ids[shift(x,i)]] for i in range(3)] for x in sites],dtype=np.int8)
assert b_g.sum()==6 and sum(flux(b_g).values())==0
P=sp.csr_matrix((np.ones(dim,dtype=np.int64),([2*j+(a^int(h[j])) for j in range(n) for a in range(2)],np.arange(dim))),shape=(dim,dim))
T0,T1,Tg=map(routes,(b0,b1,b_g)); assert all((P@a@P.T-b).nnz==0 for a,b in zip(T0,Tg)); print('local relabel: 6 links, zero flux, exact conjugation')
def tr(a): return a.diagonal().sum()
def calc(ts):
    # integer matrices R_i=2i D_i; Q=2i K; all moments exact
    R=[t-t.T for t in ts]; Q=sum((sp.kron(a,rr,format='csr') for a,rr in zip(A,R)),sp.csr_matrix((d*dim,d*dim),dtype=np.int64)); Q2=Q@Q
    SS=sum((rr@rr for rr in R),sp.csr_matrix((dim,dim),dtype=np.int64)); scalar=d*tr(SS@SS)
    comms=[R[i]@R[j]-R[j]@R[i] for i,j in combinations(range(3),2)]; cross=d*sum(int(c.multiply(c).sum()) for c in comms)
    assert tr(Q2@Q2)==scalar+cross
    return Q, -tr(Q2)/4,tr(Q2@Q2)/16,scalar/16,cross/16
q0,k20,k40,s0,c0=calc(T0); q1,k21,k41,s1,c1=calc(T1)
assert k20==k21 and s0==s1 and k41-k40==c1-c0==16
print('flat moments',k20,k40,s0,c0); print('switched moments',k21,k41,s1,c1)
# K^2 eigenvalues suffice because mass mirror anticommutes and beta pairs K signs.
# energy difference evaluated stably using sqrt(m^2+x)-m and cancellation of linear moment.
x0=eigvalsh((-q0@q0).toarray().astype(float)/4); x1=eigvalsh((-q1@q1).toarray().astype(float)/4)
for m in (4.,8.,16.,32.):
    # sqrt(m^2+x)-m-x/(2m) = -x^2/(2m*(sqrt(m^2+x)+m)^2)
    def correction(x): return -x*x/(2*m*(np.sqrt(m*m+x)+m)**2)
    diff=-.5*(np.sum(correction(x1))-np.sum(correction(x0)))
    print('m, delta E, m^3 delta E',m,diff,m**3*diff)
    assert diff>0
assert abs(m**3*diff-1)<.01
print('ALL ASSERTIONS PASSED')
