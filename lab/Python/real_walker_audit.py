import sympy as s
from itertools import product
I=s.eye(2); J=s.Matrix([[0,-1],[1,0]]); Z=s.diag(1,-1); X=J*Z
k=s.kronecker_product
I8=s.eye(8); I16=s.eye(16)
JA,JB,JC=k(J,I,I),k(I,J,I),k(I,I,J)
G=JA+JB+JC; M=k(Z,Z,Z)
P=[-(g*g+I8)/8 for g in [G,-JA+JB+JC,JA-JB+JC,JA+JB-JC]]
N=(I8-s.Rational(2,3)*P[0])*G*M
A=[k(M,I),k(N,Z),k(N,X)]; B=k(G,I)
zero=lambda a:a==s.zeros(*a.shape)
br=lambda a,b:a*b-b*a
an=lambda a,b:a*b+b*a
assert all(a.T==a and a*a==I16 for a in A)
assert all(zero(an(a,b)) for i,a in enumerate(A) for b in A[i+1:])
assert all(zero(an(a,B)) for a in A)
# On each sector use a basis of its image and solve for restricted matrices.
for idx,p in enumerate(P):
    p=k(p,I); basis=s.Matrix.hstack(*p.columnspace()); left=(basis.T*basis).inv()*basis.T
    aa=[left*a*basis for a in A]; j=left*B*basis/(3 if idx==0 else 1); i4=s.eye(4)
    assert j*j==-i4 and j.T*(basis.T*basis)==-(basis.T*basis)*j
    vol=aa[0]*aa[1]*aa[2]
    assert vol*vol==-i4 and all(zero(br(vol,a)) for a in aa) and zero(an(vol,j))
    words=[]
    for bits in product([0,1],repeat=4):
        w=i4
        for bit,a in zip(bits,aa+[j]):
            if bit:w=w*a
        words.append(w.reshape(16,1))
    rank=s.Matrix.hstack(*words).rank(); assert rank==16
    # Doubling the real module gives a commuting phase.
    phase=k(i4,J); assert phase*phase==-s.eye(8) and all(zero(br(phase,k(a,I))) for a in aa+[j])
    print('sector',idx,'rank',basis.cols,'Clifford span',rank,'volume squares -I, anticommutes mass; doubled phase commutes')
# On full field, dimension over R of commutant (complexification has same dimension over C).
cols=[]
for i,j in product(range(16),repeat=2):
    e=s.zeros(16);e[i,j]=1
    cols.append(s.Matrix.vstack(*(br(e,a).reshape(256,1) for a in A+[B])))
# rank from exact DomainMatrix over QQ
mat=s.Matrix.hstack(*cols); dim=256-mat.to_DM().rank(); assert dim==10
sk=[]
for i in range(16):
    for j in range(i+1,16):
        e=s.zeros(16);e[i,j]=1;e[j,i]=-1
        sk.append(s.Matrix.vstack(*(br(e,a).reshape(256,1) for a in A+[B])))
dimsk=120-s.Matrix.hstack(*sk).to_DM().rank();assert dimsk==3
print('full real commutant dimension',dim,'real skew',dimsk,'complex anti-Hermitian',dim)
print('ALL ASSERTIONS PASSED')
