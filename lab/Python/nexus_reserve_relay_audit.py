"""Nexus: intra-triplet relay, energy-sector obstruction, conserved reserve.
Dean A. Kulik / QuHarmonics Research Group / ORCID 0009-0003-3128-8828.
Mathematical model audit, not physical validation.
"""
import hashlib
import numpy as np
import sympy as s
from scipy.linalg import eigh, null_space
from scipy.optimize import minimize
CONTRACT='''For J=[[0,-1],[1,0]], X=JZ, B=PA+PB, L=XA ZB B, R=M L=ZC(JB-JA)/2: R is skew, R^2=-B, [R,G^2]=0, {R,G}=0, [L,G]=0. A positive-energy rest preparation in B under exp(theta R) has negative-energy weight sin(theta)^2 and signed velocity readout sin(2theta)<L>. At fixed p, the positive-energy compression of M is (p/E) times the positive-energy projector within B. For the scalar reserve D=diag(sqrt(f)), the pressure-subtracted vacuum energy is exactly half the difference tr(f |H0|)-||D H0 D||_1, nonnegative. Uniform reserve on a translation-invariant carrier has zero excess; sum(f)=N at ceiling f<=1 is trivial. Interior fixed total removes the pressure from the constrained variational problem without a counterterm, and yields opposite signed redistribution around its mean. Return: inverse relay exp(-theta R), conserved total, projected stationarity and exact trace norm equality. No assertion of a physical gravity law or autonomous tilt.'''
print('SEAL',hashlib.sha256(CONTRACT.encode()).hexdigest(),flush=True)
I=s.eye(2); J=s.Matrix([[0,-1],[1,0]]); Z=s.diag(1,-1); X=J*Z
k=s.kronecker_product
A,Bj,C=[k(*[J if i==j else I for j in range(3)]) for i in range(3)]
XA=k(X,I,I); ZB=k(I,Z,I); ZC=k(I,I,Z); M=k(Z,Z,Z); G=A+Bj+C
Id=s.eye(8); O=s.zeros(8); P0=-(G**2+Id)/8
PA=-((G-2*A)**2+Id)/8; PB=-((G-2*Bj)**2+Id)/8; PC=-((G-2*C)**2+Id)/8
B=PA+PB; L=XA*ZB*B; R=M*L
assert B==(Id+A*Bj)/2 and R==ZC*(Bj-A)/2
assert L.T==L and L**2==B and M*L+L*M==O
assert R.T==-R and R**2==-B and R*(P0+PC)==O
assert R*G+G*R==O and L*G-G*L==O and R*G**2-G**2*R==O
print('Exact symbolic triplet relay and energy parity: passed',flush=True)
# The original hop readout is independently reproduced on the same 41-address carrier.
arr=lambda x:np.array(x,dtype=complex)
M,G,B,L,R,PA,P0,PC=map(arr,(M,G,B,L,R,PA,P0,PC))
I8=np.eye(8); plus=(B+1j*G@B)/2; minus=B-plus
right=(I8+M)/2; left=(I8-M)/2
size=41; coord=np.arange(size)-20
apply=lambda op,state:np.einsum('ab,jbc->jac',op,state)
def hop(state): return np.roll(apply(right,state),1,axis=0)+np.roll(apply(left,state),-1,axis=0)
def frame(P):
 e,v=eigh(P); return v[:,e>.5]
# Pure positive-energy rank-one mode on PA; the lag rotation preserves energy.
u=frame(PA@plus)[:,0]; partner=L@u
for alpha in (np.pi/12,-np.pi/12,0,.12,-.12):
 psi=np.cos(alpha)*u+np.sin(alpha)*partner
 assert np.linalg.norm(minus@psi)<1e-12
 for theta in (0,np.pi/8,np.pi/4):
  U=I8-B+np.cos(theta)*B+np.sin(theta)*R
  moved=U@psi
  assert abs(np.vdot(moved,minus@moved).real-np.sin(theta)**2)<1e-12
  assert np.linalg.norm((I8-B)@moved)<1e-12
  assert np.linalg.norm(U.conj().T@moved-psi)<1e-12
  state=np.zeros((size,8,1),complex); state[20,:,0]=moved
  probs=np.sum(abs(hop(state))**2,axis=(1,2)); mean=probs@coord
  assert abs(mean-np.sin(2*alpha)*np.sin(2*theta))<1e-12
  if abs(theta-np.pi/4)<1e-12: print('alpha=%+.6f left=%.6f right=%.6f mean=%+.6f negative_energy=%.6f'%(alpha,probs[19],probs[21],mean,np.vdot(moved,minus@moved).real))
for p in np.linspace(-2,2,41):
 m=.4; H=p*M+1j*m*G; E=np.sqrt(p*p+m*m); P=(B+H@B/E)/2
 assert np.max(abs(P@M@P-p/E*P))<1e-12
print('41 fixed-momentum positive-band velocity checks passed',flush=True)
# Same 8D bare carrier, periodic central-difference hopping, omega=.4, 16 sites.
N=16; omega=.4; shift=np.roll(np.eye(N),1,axis=0)
H0=np.kron(-.5j*(shift-shift.T),M)+np.kron(np.eye(N),1j*omega*G)
e,V=eigh(H0); absH=(V*abs(e))@V.conj().T
pressure=-.5*np.trace(absH).real/N
print('Vacuum pressure per site',pressure,flush=True)
def sea(f):
 d=np.repeat(np.sqrt(f),8); h=d[:,None]*H0*d[None,:]; e,v=eigh(h,check_finite=False)
 val=-.5*np.sum(abs(e)); weights=np.sum(abs(v.reshape(N,8,-1))**2,axis=1)
 grad=-.5*(weights@abs(e))/f
 return val,grad
rng=np.random.default_rng(179)
for _ in range(16):
 f=rng.uniform(.1,1,N); val,_=sea(f)
 assert val-pressure*sum(f)>=-1e-11
 # Return through the full positive/negative decomposition of the original carrier.
 assert abs(val-pressure*sum(f)-.5*(np.dot(np.repeat(f,8),np.diag(absH).real)+2*val))<1e-11
print('16 arbitrary reserve gaps: exact identity within tolerance; nonnegative',flush=True)
# No counterterm in objective. An interior baseline is deliberately selected.
fbar=.75; base=np.full(N,fbar); Q=null_space(np.ones((1,N))); E0=sea(base)[0]
def solve(source):
 def objective(z):
  f=base+Q@z; E,g=sea(f); return E+source@f-E0,Q.T@(g+source)
 res=minimize(objective,np.zeros(N-1),jac=True,method='SLSQP',constraints=[{'type':'ineq','fun':lambda z:base+Q@z-.05,'jac':lambda z:Q},{'type':'ineq','fun':lambda z:1-base-Q@z,'jac':lambda z:-Q}],options={'ftol':1e-13,'maxiter':200})
 f=base+Q@res.x; val,g=sea(f); err=np.linalg.norm(Q.T@(g+source),np.inf)
 assert abs(sum(f)-N*fbar)<1e-12 and err<2e-6 and f.min()>.05 and f.max()<1
 return f,val+source@f,err
s1=np.zeros(N); s1[0]=.002; s3=3*s1
f1,e1,g1=solve(s1); f3,e3,g3=solve(s3)
print('Interior reserve baseline',fbar,'total',N*fbar)
for name,f,err in [('triplet',f1,g1),('singlet',f3,g3)]:
 print(name,'source_f',f[0],'max_f',f.max(),'sum',sum(f),'gradient',err)
 print('profile',np.round(f,8).tolist())
print('Deficit ratio',(fbar-f3[0])/(fbar-f1[0]))
# Exact constrained vs counterterm objective difference is constant.
print('Fixed-total two-source interaction (negative near, may be positive far):')
for d in (1,2,4,6,8):
 s2=np.roll(s1,d); f12,e12,g12=solve(s1+s2)
 interaction=e12-2*e1+E0
 print('distance',d,'interaction',interaction,'stationarity',g12)
print('All assertions passed.')
