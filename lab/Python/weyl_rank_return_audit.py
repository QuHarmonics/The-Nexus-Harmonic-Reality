import sympy as s
from pathlib import Path
from hashlib import sha256
print('SEAL',sha256(Path(__file__).with_name('weyl_rank_return_contract.txt').read_bytes()).hexdigest())
I=s.I; X=s.Matrix([[0,1],[1,0]]); Y=s.Matrix([[0,-I],[I,0]]); Z=s.diag(1,-1); J=s.Matrix([[0,-1],[1,0]]); kp=s.kronecker_product
cycles=[(0,1,2,3),(0,1,3,2),(0,2,1,3)]
Ds=[]
for c in cycles:
    T=s.zeros(4)
    for a,b in zip(c,c[1:]+c[:1]): T[b,a]=1
    assert T.T*T==s.eye(4) and T.trace()==0
    D=(T-T.T)/(2*I); assert D*s.ones(4,1)==s.zeros(4,1)
    Ds.append(D)
B=sum((kp(a,d) for a,d in zip([X,Y,Z],Ds)),s.zeros(8))
E=kp(-J,s.eye(4));assert (E*B).T==-(E*B);assert E*B.conjugate()==B*E;assert E*E==-s.eye(8)
A=[kp(Z,s.eye(2)),kp(X,s.eye(2)),kp(J,J)]
H=sum((kp(a,d) for a,d in zip(A,Ds)),s.zeros(16))
assert B.rank()==6 and H.rank()==12
print('N=4, Weyl rank',B.rank(),'Weyl nullity',8-B.rank(),'full nullity',16-H.rank())
print('Weyl spectrum',B.eigenvals())
print('Kramers and skew identities exact; rank not divisible by four')
print('ALL ASSERTIONS PASSED')
