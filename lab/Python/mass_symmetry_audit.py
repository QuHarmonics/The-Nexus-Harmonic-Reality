import sympy as s
from itertools import product
from pathlib import Path
from hashlib import sha256
print('SEAL',sha256(Path(__file__).with_name('mass_symmetry_contract.txt').read_bytes()).hexdigest(),flush=True)
I=s.eye(2); J=s.Matrix([[0,-1],[1,0]]); Z=s.diag(1,-1); X=J*Z; k=s.kronecker_product
I8=s.eye(8); I16=s.eye(16)
JA,JB,JC=k(J,I,I),k(I,J,I),k(I,I,J)
G=JA+JB+JC; M=k(Z,Z,Z); p0=-(G*G+I8)/8
N=(I8-s.Rational(2,3)*p0)*G*M
A=[k(M,I),k(N,Z),k(N,X)]; B=k(G,I); P0=k(p0,I); P1=I16-P0
Bflat=(I16-s.Rational(2,3)*P0)*B
V=A[0]*A[1]*A[2]
br=lambda a,b:a*b-b*a
assert V*V==-I16 and V.T==-V and all(br(V,a)==s.zeros(16) for a in A) and V*B+B*V==s.zeros(16)
# Project onto commutant via commuting involutions of conjugation by A_i.
# This is a linear projection, not a candidate search.
def project(T):
    for a in A:T=(T+a*T*a)/2
    return T

def basis_of(ms):
    mat=s.Matrix.hstack(*(m.reshape(256,1) for m in ms))
    _, piv=mat.to_DM().rref(); return [ms[i] for i in piv]

def rank(ms):
    return s.Matrix.hstack(*(m.reshape(256,1) for m in ms)).to_DM().rank() if ms else 0

def eigcounts(bs,B):
    mat=s.Matrix.hstack(*(b.reshape(256,1) for b in bs)); _,rows=mat.T.to_DM().rref(); rows=list(rows)
    inv=mat[rows,:].inv()
    out=s.Matrix.hstack(*(br(B,br(B,b)).reshape(256,1) for b in bs))
    C=inv*out[rows,:]; assert mat*C==out
    return {l:len((C-l*s.eye(len(bs))).nullspace()) for l in (0,-4,-16,-36)},C
sk=[]; sy=[]
for i in range(16):
    for j in range(i,16):
        e=s.zeros(16);e[i,j]=1
        if i==j:sy.append(project(e))
        else:sy.append(project(e+e.T));sk.append(project(e-e.T))
S=basis_of(sk); H=basis_of(sy); assert len(S)==len(H)==16
assert all(br(V,t)==s.zeros(16) for t in S+H)
print('massless transport commutant skew/symmetric:',len(S),len(H),flush=True)
for name,bs,expected in [('skew',S,{0:3,-4:9,-16:3,-36:1}),('symmetric',H,{0:7,-4:6,-16:3,-36:0})]:
    counts,C=eigcounts(bs,B);assert counts==expected and sum(counts.values())==len(bs)
    flat=len(bs)-rank([br(Bflat,t) for t in bs]);assert flat==(6 if name=='skew' else 10)
    print(name,'ad_B^2 multiplicities',counts,'equal-mass commutant',flat,flush=True)
# Real central volume gives complex chirality after complexification.
for sign in (1,-1):
    E=(I16+sign*s.I*V)/2
    assert E*E==E and s.trace(E)==8
    assert B*E==(I16-E)*B
    # S + H span the full real algebra; E projection yields one complex half.
    assert rank([E*t for t in S+H])==16
    print('chirality',sign,'rank 8, complex commutant 16',flush=True)
# Independent central phases and determinant graph: (3,1) is permitted, not forced.
assert all(br(t,a)==s.zeros(16) for t in [P0,P1] for a in A+[B])
assert rank([P0,P1])==2
# CP2 isotropy generator in triplet representation, not central, and does not commute with all su3.
D=s.I*s.diag(-2,1,1); E=s.zeros(3);E[0,1]=1;E[1,0]=-1
assert D.trace()==0 and br(D,E)!=s.zeros(3)
print('independent sector phases rank 2; determinant-compatible direction 3P0+P1; ray U(1) is not central in SU(3)',flush=True)
print('ALL ASSERTIONS PASSED',flush=True)
