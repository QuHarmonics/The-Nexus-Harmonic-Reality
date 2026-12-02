from pathlib import Path
from hashlib import sha256
import sympy as s
import numpy as np
from scipy.integrate import solve_ivp
print('SEAL',sha256(Path(__file__).with_name('boundary_pull_contract.txt').read_bytes()).hexdigest(),flush=True)
I2=s.eye(2); I=s.eye(8); J=s.Matrix([[0,-1],[1,0]]); X=s.Matrix([[0,1],[1,0]])
k=lambda a,b,c:s.kronecker_product(a,b,c)
JA,JB,JC=k(J,I2,I2),k(I2,J,I2),k(I2,I2,J)
G=JA+JB+JC; P=-(G*G+I)/8; K=k(X,J,I2)
com=lambda A,B:A*B-B*A
norm2=lambda A:s.trace(A.T*A)
W=K*P*K.T; V=P+W; B=com(K,P)
assert K.T==-K and K*K==-I and P*P==P and P*K*P==s.zeros(8) and P*W==s.zeros(8)
assert P.trace()==W.trace()==2
# parameterization by cos(2theta), sin(2theta)
def R(c,t):return ((1+c)*P+(1-c)*W+t*B)/2
for c,t in [(1,0),(0,1),(-1,0),(s.Rational(4,5),s.Rational(3,5)),(s.Rational(5,13),s.Rational(12,13))]:
 Q=R(c,t); assert Q*Q==Q and Q.trace()==2
 C=com(Q,P); S=I-2*Q; leak=s.trace(P*S*(I-P)*S*P)
 assert C==t*K*V/2
 assert norm2(C)==2*s.trace(P*Q*(I-P)*Q*P)==leak/2
 pd=com(C,P); qd=com(-C,Q)
 rate=s.trace(pd*Q+P*qd)
 assert rate==2*norm2(C)
 print('cos2,sin2',c,t,'overlap',s.trace(P*Q),'force_norm2',norm2(C),'leak',leak,'gradient_overlap_rate',rate)
assert norm2(B)==4
# Discrete exact pull: Q at pi/4, P at zero. Q next at pi/4-d.
Q=R(0,1); lam=s.Rational(3,5)
Pn=R(s.Rational(4,5),lam); Qn=R(lam,s.Rational(4,5))
MP=com(Pn,P); MQ=com(Qn,Q)
assert MP==lam*com(Q,P) and MQ==lam*com(P,Q) and MP+MQ==s.zeros(8)
assert Pn*Pn==Pn and Qn*Qn==Qn
# Free extension from P0 -> Pn -> P(2d)
Pnn=R(s.Rational(7,25),s.Rational(24,25))
assert com(Pnn,Pn)==MP
print('discrete balance exact; edge momenta cancel; free edge conserved; overlap before/after',s.trace(P*Q),s.trace(Pn*Qn))
# Continuous reduced model: kinetic 2 m theta_dot^2 for each rank-2 plane
m1,m2,g=1.3,0.7,0.9
def rhs(t,y):
 a,b,u,v=y; f=g*np.sin(2*(b-a))/2
 return [u,v,f/m1,-f/m2]
y0=[.1,.8,.25,-.4]
sol=solve_ivp(rhs,[0,30],y0,rtol=1e-11,atol=1e-12,t_eval=np.linspace(0,30,1001),method='DOP853')
a,b,u,v=sol.y; momentum=4*(m1*u+m2*v); energy=2*(m1*u*u+m2*v*v)-2*g*np.cos(b-a)**2
pe=np.max(np.abs(momentum-momentum[0])); ee=np.max(np.abs(energy-energy[0])); assert max(pe,ee)<1e-8
print('trajectory: points',len(a),'momentum residual',pe,'energy residual',ee)
