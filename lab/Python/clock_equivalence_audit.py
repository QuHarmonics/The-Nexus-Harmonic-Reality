import sympy as s
import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import eigh, expm
from pathlib import Path
from hashlib import sha256
print('SEAL',sha256(Path(__file__).with_name('clock_equivalence_contract.txt').read_bytes()).hexdigest())
I=s.eye(2); J=s.Matrix([[0,-1],[1,0]]); Z=s.diag(1,-1); X=J*Z
kron=s.kronecker_product
A,B,C=[kron(*[J if j==i else I for j in range(3)]) for i in range(3)]
G=A+B+C; L=A*B*C; Jp=(G+L)/2; I8=s.eye(8); P=-(G*G+I8)/8
K=kron(X,I,I)*(B+C)/2; P_A=-((-A+B+C)**2+I8)/8
M=kron(Z,Z,Z); D=Jp*(K*P-P*K); comm=lambda a,b:a*b-b*a
alpha,delta=s.symbols('alpha delta',real=True); simp=lambda m:m.applyfunc(s.trigsimp)
R=lambda a:I8+s.sin(a)*D+(1-s.cos(a))*D**2
rp=simp(R(-alpha)*P*R(-alpha).T); rm=simp(R(alpha)*P*R(alpha).T)
S=rp+rm; T=rp-rm
assert simp(S-2*s.cos(alpha)**2*P-2*s.sin(alpha)**2*P_A)==s.zeros(8)
assert simp(Jp*T/2-s.sin(2*alpha)*K/2)==s.zeros(8)
assert comm(comm(K,P),P)==K
sp=comm(-2*delta*Jp*P,rp); sm=comm(2*delta*Jp*P,rm)
assert simp(sp-sm)==s.zeros(8)
assert simp(sp+sm-delta*s.tan(2*alpha)*comm(K,S))==s.zeros(8)
assert simp(comm(K,T))==s.zeros(8)
print('Native coasting identities exact; [ [K,P],P ] = +K')
x,p,m=s.symbols('x p m',real=True); f=s.Function('f')(x)
for name,H,target in [('whole',f*s.sqrt(p*p+m*m),lambda u:-f*s.diff(f,x)+2*s.diff(f,x)/f*u*u),('internal',s.sqrt(p*p+m*m*f*f),lambda u:-s.diff(f,x)/f*(1-u*u))]:
    u=s.diff(H,p); acc=s.diff(u,x)*u-s.diff(u,p)*s.diff(H,x)
    assert s.simplify(acc-target(u))==0
    print(name,'acceleration identity exact')
w=s.symbols('w',positive=True)
assert (p*M+s.I*w*G)**2==p*p*I8-w*w*G*G
assert -G*G==I8+8*P
print('Dirac square exact; sector masses 3w,w')
tau=s.symbols('tau',real=True); print('Finite-tick mass ratio series:',s.series(s.tan(3*tau)/s.tan(tau),tau,0,6))
# Integrate original 8x8 projector equations, no fitted mass or scalar reduction in RHS.
Pn,Kn,Jn,Dn=[np.array(a,dtype=float) for a in (P,K,Jp,D)]; I8n=np.eye(8); dPn=Kn@Pn-Pn@Kn
cn=lambda a,b:a@b-b@a
def top(S):
    _,V=eigh(S); V=V[:,-2:]; return V@V.T
def angle(P):return .5*np.arctan2(.5*np.trace(dPn@P),np.trace(Pn@P)-1)
def rate(th):return 2*(1+.25*np.sin(2*th))
def rhs(t,y):
    a,b=y.reshape(2,8,8); P=top(a+b); d=rate(angle(P)); H=-2*d*Jn@P
    return np.stack([cn(H,a),-cn(H,b)]).ravel()
for al in [0,.12,-.12]:
    U=expm(-al*Dn); V=expm(al*Dn); y0=np.stack([U@Pn@U.T,V@Pn@V.T]).ravel(); times=np.linspace(0,1,101)
    sol=solve_ivp(rhs,(0,1),y0,t_eval=times,rtol=1e-11,atol=1e-13)
    ref=solve_ivp(lambda t,y: [rate(y[0])*np.tan(2*al)],(0,1),[0.],t_eval=times,rtol=1e-12,atol=1e-14)
    ang=[]; mom=[]
    for y in sol.y.T:
        a,b=y.reshape(2,8,8); ang.append(angle(top(a+b))); mom.append(Jn@(a-b)/2)
    err=np.max(np.abs(np.array(ang)-ref.y[0])); drift=np.max(np.abs(np.array(mom)-mom[0])); print(f'alpha={al:+.2f} theta(1)={ang[-1]:+.12f} scalar_error={err:.3e} momentum_drift={drift:.3e}'); assert err<1e-9 and drift<1e-9
print('ALL ASSERTIONS PASSED')
