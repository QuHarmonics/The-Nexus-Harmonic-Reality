import sympy as s
from hashlib import sha256
from pathlib import Path
print('SEAL',sha256(Path(__file__).with_name('chiral_return_contract.txt').read_bytes()).hexdigest())
I=s.I; I2=s.eye(2); J=s.Matrix([[0,-1],[1,0]]); Z=s.diag(1,-1); X=J*Z
k=s.kronecker_product
A,B,C=[k(*[J if j==i else I2 for j in range(3)]) for i in range(3)]
G=A+B+C; L=A*B*C; P=-(G*G+s.eye(8))/8; Q=s.eye(8)-P; D=3*P+Q
jp=(G+L)/2; t1=k(Z,Z,Z); t2=jp*t1; t3=I*jp
assert P*P==P and P.trace()==2 and Q.trace()==6
assert all(t*t==s.eye(8) and t.H==t and t*D==D*t for t in (t1,t2,t3))
assert s.eye(8)-2*D/3==Q/3-P
print('centered mass reader exact')
a,b=s.symbols('a b',real=True); YL=a*P+b*Q; YR=YL+t3/2
weak=s.factor(s.trace(YL)/2); cubic=s.factor(s.trace(YL**3-YR**3)); grav=s.trace(YL-YR); color=s.trace(Q*(YL-YR))
print('anomalies (weak proportional, cubic, grav, color proportional):',weak,cubic,grav,color)
assert weak==a+3*b and s.simplify(cubic+3*(a+3*b)/2)==0 and grav==0 and color==0
sol=s.solve([weak,a+s.Rational(1,2)],(a,b)); print('neutral upper singlet:',sol)
assert sol=={a:-s.Rational(1,2),b:s.Rational(1,6)}
Y=YL.subs(sol); R=YR.subs(sol); print('charge eigenvalues',R.eigenvals()); assert R.eigenvals()=={0:1,-1:1,s.Rational(2,3):3,-s.Rational(1,3):3}
assert s.trace(YL**3-YR**3).subs(b,-a/3)==0
# Vector action has equal left/right traces; mirror reverses all signed anomalies.
assert all(s.expand(-p).subs(b,-a/3)==0 for p in (weak,cubic,grav,color))
print('mirror local anomalies zero; vector left/right traces cancel identically; Witten count 1+3=4 even')
S=[k(Z,I2),k(X,I2),k(J,J)]; V=S[0]*S[1]*S[2]; E=(s.eye(4)+I*V)/2; F=s.eye(4)-E
assert E.conjugate()==F
weakL=I*k(E,t1); weakR=I*k(F,t1)
assert weakL.conjugate()==-weakR and weakL.conjugate()!=weakL
print('real conjugation exchanges Weyl projectors; weakL conjugate = -weakR; not real')
# Full mass return and Gram on actual 32D matrices.
Bfull=k(k(J,Z),D); W=[I*k(E,t/2) for t in (t1,t2,t3)]; W.append(I*(k(E,Y)+k(F,R)))
Cs=[Bfull*g-g*Bfull for g in W]; Gram=s.Matrix(4,4,lambda i,j:s.trace(Cs[i].H*Cs[j])/2) # divide spin degeneracy 2
expected=12*s.Matrix([[1,0,0,0],[0,1,0,0],[0,0,1,-1],[0,0,-1,1]])
print('mass Gram (spin trace divided by 2):',Gram); assert Gram==expected and Gram.rank()==3 and Gram*s.Matrix([0,0,1,1])==s.zeros(4,1)
assert W[2]+W[3]==I*k(s.eye(4),R)
# common quaternion orientation, exact polynomial constraints
u,v,w,z=s.symbols('u v w z',real=True); U=u*s.eye(8)+I*(v*t1+w*t2+z*t3)
assert s.simplify(U.H*U-(u*u+v*v+w*w+z*z)*s.eye(8))==s.zeros(8)
assert s.simplify((D*U).H*(D*U)-(u*u+v*v+w*w+z*z)*D**2)==s.zeros(8)
print('common mass orientation sphere S^3, norm preserved exactly')
# Realification preserves product, adjoint and all commutators; test original weak and mass.
def realify(M):
 r=M.applyfunc(s.re); j=M.applyfunc(s.im); return r.row_join(-j).col_join(j.row_join(r))
assert realify(weakL).shape==(64,64) and realify(weakL).T==-realify(weakL)
assert realify(Bfull*weakL-weakL*Bfull)==realify(Bfull)*realify(weakL)-realify(weakL)*realify(Bfull)
print('realification exact: 64 real components; all assertions passed')
