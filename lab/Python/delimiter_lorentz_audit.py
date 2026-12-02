import sympy as s
from pathlib import Path
from hashlib import sha256
print('SEAL',sha256(Path(__file__).with_name('delimiter_lorentz_contract.txt').read_bytes()).hexdigest(),flush=True)
I=s.eye(2); J=s.Matrix([[0,-1],[1,0]]); Z=s.diag(1,-1); X=J*Z
k=lambda a,b,c:s.kronecker_product(a,b,c)
Js=[k(J,I,I),k(I,J,I),k(I,I,J)]; Xs=[k(X,I,I),k(I,X,I),k(I,I,X)]; Zs=[k(Z,I,I),k(I,Z,I),k(I,I,Z)]
I8=s.eye(8); O=s.zeros(8); G=sum(Js,O); Ps=[-(G*G+I8)/8]+[-((G-2*j)**2+I8)/8 for j in Js]; Ss=[I8-2*p for p in Ps]; Ds=[I8+m for m in Ss]
comm=lambda a,b:a*b-b*a
bs=[(Zs[j]*Zs[k]-Xs[j]*Xs[k])/2 for j,k in [(1,2),(2,0),(0,1)]]
ss=[(Zs[j]*Zs[k]+Xs[j]*Xs[k])/2 for j,k in [(1,2),(2,0),(0,1)]]
for i,x in enumerate(Xs):
    assert x*Ps[0]*x==Ps[i+1] and x*Ss[0]*x==Ss[i+1] and x*Ds[0]*x==Ds[i+1]
    dest=[]
    for j,b in enumerate(bs):
        a=x*b*x; assert a== (bs[j] if j==i else -ss[j]); assert a.T*Ss[i+1]+Ss[i+1]*a==O
        d=[z for z,p in enumerate(Ps) if z!=i+1 and a*a==Ps[i+1]+p]; assert len(d)==1; dest+=d
    print('Flip',i+1,'boost destinations',dest,'exact')
MZ=Zs[0]*Zs[1]*Zs[2]; W=(I8+MZ)/2
U=s.Matrix.hstack(*[(W*p).columnspace()[0]/s.sqrt(((W*p).columnspace()[0].T*(W*p).columnspace()[0])[0]) for p in Ps])
assert U.T*U==s.eye(4)
def common_dim(a,b):
    n=a.rows; cols=[]
    for i in range(n):
        for j in range(n):
            e=s.zeros(n);e[i,j]=1
            cols.append(s.Matrix(list(e.T*a+a*e)+list(e.T*b+b*e)))
    return n*n-s.Matrix.hstack(*cols).rank()
print('Common isometries',common_dim(Ss[0],Ss[1]),common_dim(U.T*Ss[0]*U,U.T*Ss[1]*U))
assert common_dim(Ss[0],Ss[1])==12 and common_dim(U.T*Ss[0]*U,U.T*Ss[1]*U)==2
P,Q=Ps[:2]; B=bs[0]; H=Q-P; R=H*B; T=P+Q
assert H==(Ds[0]-Ds[1])/2 and H*H==B*B==-R*R==T
assert comm(H,B)==2*R and comm(H,R)==2*B and comm(R,B)==2*H
F=I8-T+R
assert F.T*F==I8 and F*P*F.T==Q and F*Q*F.T==P and F.T*Ss[0]*F==Ss[1] and Ss[1]!=Ss[0]
print('Native sl2 return and quarter-turn delimiter exchange exact')
u,t=s.symbols('u t',real=True); c=s.cosh(u); h=s.sinh(u); e0=U[:,0]; ea=B*e0
assert ea.T*ea==s.ones(1) and Q*ea==ea
v=c*e0+h*ea
simp=lambda x:s.simplify(s.expand(x))
assert simp((v.T*Ss[0]*v)[0])==-1
for j,sgn in [(0,-1),(1,1)]:
    V=(Ps[j]+s.exp(-2*t)*(I8-Ps[j]))*v
    ratio=simp((ea.T*V)[0]/(e0.T*V)[0]); assert simp(ratio-s.exp(sgn*2*t)*s.tanh(u))==0
    ex=simp((v.T*Ds[j]*v)[0]/(v.T*v)[0]); assert s.simplify(s.expand_trig(ex-(1+sgn/s.cosh(2*u))))==0
    print('Fixed decay',j,'ratio',ratio,'expectation',ex)
# Null crossing algebra in ratio coordinate r=tanh(u), 0<r<1.
r=s.symbols('r',positive=True); assert s.simplify(r*s.exp(2*(-s.log(r)/2)))==1
# rational boost c=5/4,h=3/4 gives exact nonzero test of two transported readers
La=I8-T+s.Rational(5,4)*T+s.Rational(3,4)*B; Li=I8-T+s.Rational(5,4)*T-s.Rational(3,4)*B
assert La*Li==I8 and La.T*Ss[0]*La==Ss[0]
Psim=La*P*Li; Portho=La*P*La.T/s.Rational(17,8)
assert Psim**2==Psim and Portho**2==Portho and Portho.T==Portho and Psim.T!=Psim and Psim!=Portho
assert (I8-Psim)*La*P==O and (I8-Portho)*La*P==O
print('Boosted similarity vs orthogonal readers distinct; same kernel exact')
print('ALL ASSERTIONS PASSED')
