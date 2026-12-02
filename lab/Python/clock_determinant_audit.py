from pathlib import Path
from hashlib import sha256
import sympy as s
import numpy as np
from scipy.linalg import expm
from itertools import combinations
print('SEAL',sha256(Path(__file__).with_name('clock_determinant_contract.txt').read_bytes()).hexdigest())
I=s.eye(2); J=s.Matrix([[0,-1],[1,0]]); Z=s.diag(1,-1); X=J*Z
op=lambda d:s.kronecker_product(*(d.get(i,I) for i in range(3)))
js=[op({i:J}) for i in range(3)]; G=sum(js,s.zeros(8)); L=js[0]*js[1]*js[2]
ks=[G*(op({i:Z,j:Z})+op({i:X,j:X}))/2 for i,j in combinations(range(3),2)]
v={1:s.Matrix([1,-s.I]),-1:s.Matrix([1,s.I])}
vec=lambda signs:s.kronecker_product(*(v[i] for i in signs))
B=s.Matrix.hstack(*(vec([-1 if i==j else 1 for i in range(3)]) for j in range(3)))
w=vec([1,1,1]); b=B/ s.sqrt(8); w=w/s.sqrt(8)
for A in js+ks+[L]:
    a=s.simplify(b.H*A*b); c=s.simplify((w.H*A*w)[0]); assert b*a==A*b and w*c==A*w
    tr=s.simplify(s.trace(a)); print('triplet trace',tr,'singlet',c)
    assert (tr==c) if A!=L else (tr==3*s.I and c==-s.I)
# Lie closure over rationals
flat=lambda A:s.Matrix(1,64,list(A))
def closure(gs):
    bs=[]; rows=s.zeros(0,64)
    def add(A):
        nonlocal rows
        trial=rows.col_join(flat(A))
        if trial.rank()>len(bs): rows=trial; bs.append(A)
    for A in gs:add(A)
    i=0
    while i<len(bs):
        for j in range(i):add(bs[i]*bs[j]-bs[j]*bs[i])
        i+=1
    return bs
r=closure(js+ks); r2=closure(js+ks+[L]); print('Lie dimensions',len(r),len(r2)); assert (len(r),len(r2))==(9,10)
P3=-(G*G+s.eye(8))/8; P1=s.eye(8)-P3
assert P3*P3==P3 and P1*P1==P1
assert G==G*P1+G*P3 and L==G*P1-G*P3/3
# basis of cross-sector maps using rational independent columns
u=P3.columnspace(); t=P1.columnspace(); maps=[a*c.T for a in u for c in t]; M=s.Matrix.hstack(*(s.Matrix(64,1,list(a)) for a in maps));
def comm(a):return G*a-a*G
C=s.Matrix.hstack(*(s.Matrix(64,1,list(comm(comm(a)))) for a in maps)); D=(M.T*M).inv()*M.T*C; assert M*D==C
print('cross-sector squared commutator',D.eigenvals()); assert D.eigenvals()=={-4:6,-16:6}
rng=np.random.default_rng(149); conv=lambda a:np.array(a.evalf(),dtype=complex); bn=conv(b); wn=conv(w); gs=[conv(a) for a in js+ks]; worst=0.; inverse=0.
for _ in range(100):
    U=np.eye(8,dtype=complex)
    for A in gs:U=expm(rng.normal()*A)@U
    for V in [U,U.conj().T]:
        e=abs((wn.conj().T@V@wn)[0,0]-np.linalg.det(bn.conj().T@V@bn)); worst=max(worst,e)
    inverse=max(inverse,np.max(abs(U.conj().T@U-np.eye(8))))
assert worst<1e-12
print('100 products and inverses max determinant discrepancy',worst,'inverse residual',inverse)
