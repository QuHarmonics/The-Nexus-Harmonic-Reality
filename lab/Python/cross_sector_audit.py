import sympy as s
from pathlib import Path
from hashlib import sha256
from itertools import combinations
root=Path(__file__).resolve().parent
print('SEAL',sha256((root/'cross_sector_contract.txt').read_bytes()).hexdigest(),flush=True)
I=s.eye(2); J=s.Matrix([[0,-1],[1,0]]); Z=s.diag(1,-1); X=J*Z
I8=s.eye(8); O=s.zeros(8)
def at(A,i): return s.kronecker_product(*[A if j==i else I for j in range(3)])
js=[at(J,i) for i in range(3)]; zs=[at(Z,i) for i in range(3)]; xs=[at(X,i) for i in range(3)]
G=sum(js,O); P3=-(G*G+I8)/8; P1=I8-P3; J3=G*P3/3; J1=G*P1
M=zs[0]*zs[1]*zs[2]; R=M*P3
B=[P1*z*P3 for z in zs]; P=[b*b.T for b in B]
comm=lambda a,b:a*b-b*a
T=lambda b:b-b.T
rank=lambda ms:s.Matrix.hstack(*[m.reshape(64,1) for m in ms]).rank()
assert P3*P3==P3 and P3.trace()==2 and P1.trace()==6
assert all(B[i].T*B[j]==(P3 if i==j else O) for i in range(3) for j in range(3))
assert sum(P,O)==P1 and all(J1*b==b*J3 for b in B)
print('1. Three orthogonal isometries P3 -> P1: exact',flush=True)
assert R*R==P3 and R*J3==-J3*R
for i in range(3):
 j,k=[h for h in range(3) if h!=i]; D=(zs[j]*zs[k]-xs[j]*xs[k])/2
 assert D*P3==B[i]*R
print('2. Oscillating two-reflection contacts are opposite reads of the same cross map: exact',flush=True)
C=[T(b) for b in B]; Cp=[T(b*J3) for b in B]; E=[T(b*R) for b in B]; Ep=[T(b*J3*R) for b in B]
allx=C+Cp+E+Ep
assert rank(allx)==12 and all(a.T==-a and P1*a*P1==O and P3*a*P3==O for a in allx)
assert all(comm(G,comm(G,a))==-4*a for a in C+Cp)
assert all(comm(G,comm(G,a))==-16*a for a in E+Ep)
print('3. Cross rank=12; frequency 2 rank=6; frequency 4 rank=6: exact',flush=True)
for i,b in enumerate(B):
 q=b*J3*b.T; f=comm(C[i],Cp[i]); h=comm(E[i],Ep[i]); assert f==2*(q-J3) and h==2*(q+J3)
 assert h-f==4*J3 and h+f==4*q
print('4. Opposite-minus-same returns 4 J3; sum returns 4 local triplet clock: exact (all 3)',flush=True)
returns=[comm(a,b) for a,b in combinations(allx,2)]
assert all(P1*a*P3==O and P3*a*P1==O for a in returns)
assert rank(returns)==16 and rank(allx+returns)==28
print('5. Return bracket rank=16; combined rank=28: exact',flush=True)
for i,b in enumerate(B):
 for a,sgn in ((C[i],1),(E[i],-1)):
  U=I8-P3-P[i]+a
  assert a*a==-P3-P[i] and U.T*U==I8 and U*P3*U.T==P[i] and U*J3*U.T==sgn*b*J3*b.T
  assert U.T*P[i]*U==P3
print('6. Quarter-turn routes transfer singlet plane with + or - orientation and exact inverse: exact (6 routes)',flush=True)
