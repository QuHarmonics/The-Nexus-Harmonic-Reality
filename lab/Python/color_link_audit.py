import sympy as s
import numpy as np
from scipy.linalg import expm, eigvalsh
from pathlib import Path
from hashlib import sha256
print('SEAL',sha256(Path(__file__).with_name('color_link_contract.txt').read_bytes()).hexdigest(),flush=True)
I=s.eye(2); J=s.Matrix([[0,-1],[1,0]]); Z=s.diag(1,-1); X=J*Z
k=s.kronecker_product
JA,JB,JC=k(J,I,I),k(I,J,I),k(I,I,J)
ZA,ZB,ZC=k(Z,I,I),k(I,Z,I),k(I,I,Z)
XA,XB,XC=k(X,I,I),k(I,X,I),k(I,I,X)
G=JA+JB+JC; M=ZA*ZB*ZC; Id=s.eye(8); P0=-(G*G+Id)/8; P1=Id-P0
N=(Id-2*P0/3)*G*M
br=lambda a,b:a*b-b*a
zero=s.zeros(8); E=(P1+s.I*G*P1)/2
K=[JC*(ZA*ZB+XA*XB)/2,JA*(ZB*ZC+XB*XC)/2,JB*(ZC*ZA+XC*XA)/2]
B=[]
def rank(bs):return s.Matrix.hstack(*[a.reshape(64,1) for a in bs]).rank() if bs else 0
def add(a):
 if rank(B+[a])>len(B):B.append(a)
for a in K:add(a)
i=0
while i<len(B):
 for a in K:add(br(B[i],a))
 i+=1
assert len(B)==8
assert all(br(a,G)==zero and a*P0==zero for a in B)
assert all(br(a,M)!=zero for a in K)
L=lambda a:a*E+M*a*E*M
T=[L(a) for a in B]
assert all(a.H==-a and br(a,G)==zero and br(a,M)==zero and br(a,N)==zero and a*P0==zero and s.trace(a*E)==0 for a in T)
assert all(br(L(a),L(b))==L(br(a,b)) for a in B for b in B)
assert rank(T)==8
A=[k(M,I),k(N,Z),k(N,X)]
assert all(br(k(t,I),a)==s.zeros(16) for t in T for a in A)
real=[s.zeros(8) for _ in range(28)]; n=0
for i in range(8):
 for j in range(i+1,8):real[n][i,j]=1;real[n][j,i]=-1;n+=1
sym=[]
for i in range(8):
 for j in range(i,8):
  a=s.zeros(8);a[i,j]=a[j,i]=s.I;sym.append(a)
def constraints(a,trip=False):
 v=list(br(a,G))+list(br(a,M))+(list(a*P0) if trip else [])
 return s.Matrix([s.re(x) for x in v]+[s.im(x) for x in v])
r=28-s.Matrix.hstack(*[constraints(a,True) for a in real]).rank()
c=64-s.Matrix.hstack(*[constraints(a) for a in real+sym]).rank()
assert (r,c)==(3,10)
print('exact: native contacts 8; bare K fail M; dressed 8; real triplet commutant',r,'full unitary commutant',c,flush=True)
arr=lambda a:np.array(a,dtype=complex)
G,M,N,P0,P1=map(arr,(G,M,N,P0,P1)); T=list(map(arr,T))
# Normalize one Hermitian color generator on the positive spectral face.
t=1j*T[0]; t=t/np.sqrt(np.trace(t@t).real) # full trace=1 => each face trace=1/2
assert np.isclose(np.trace(t@t).real,1)
# finite 2D torus; exact covariance with arbitrary link magnitude, local lapse
rng=np.random.default_rng(156); Lx=6; Ly=6; ns=Lx*Ly; dim=8*ns; w=.4
edges=[(x*Ly+y,((x+dx)%Lx)*Ly+(y+dy)%Ly,a) for x in range(Lx) for y in range(Ly) for dx,dy,a in [(1,0,M),(0,1,N)]]
U=[expm(sum(rng.normal(scale=.15)*a for a in T)) for _ in edges]
R=[expm(sum(rng.normal(scale=.15)*a for a in T)) for _ in range(ns)]
f=rng.uniform(.5,1,ns); b=rng.uniform(.6,1,len(edges))
def build(f,b,U):
 H=np.zeros((dim,dim),complex)
 for x in range(ns):H[8*x:8*x+8,8*x:8*x+8]=f[x]*1j*w*G
 for (x,y,a),bb,u in zip(edges,b,U):
  z=-.5j*np.sqrt(f[x]*f[y])*bb*a@u
  H[8*x:8*x+8,8*y:8*y+8]+=z; H[8*y:8*y+8,8*x:8*x+8]+=z.conj().T
 return H
H=build(f,b,U); H2=build(f,b,[R[x]@u@R[y].conj().T for (x,y,a),u in zip(edges,U)])
RR=np.zeros_like(H)
for x in range(ns):RR[8*x:8*x+8,8*x:8*x+8]=R[x]
err=np.max(abs(H2-RR@H@RR.conj().T)); assert err<1e-12
P=np.kron(np.eye(ns),P0); Hflat=build(f,b,[np.eye(8)]*len(edges)); serr=np.max(abs((H-Hflat)@P));assert serr<1e-12
# first square x=y=0, directions indexed alternating x,y
edge_dict={(x,y):u for (x,y,a),u in zip(edges,U)}
U2={(x,y):R[x]@u@R[y].conj().T for (x,y),u in edge_dict.items()}
loop=lambda d:d[0,Ly]@d[Ly,Ly+1]@d[1,Ly+1].conj().T@d[0,1].conj().T
plerr=np.max(abs(loop(U2)-R[0]@loop(edge_dict)@R[0].conj().T));assert plerr<1e-12
print('gauge covariance',err,'plaquette',plerr,'singlet',serr,flush=True)
# direct finite differences: phase on x edges modulated in y. Compare color with phase on entire triplet.
f=np.ones(ns);b=np.ones(len(edges)); phase=np.array([np.cos(2*np.pi*(x%Ly)/Ly) if i%2==0 else 0 for i,(x,y,a) in enumerate(edges)])
qf=np.cos(2*np.pi*np.arange(ns)% (2*np.pi*Ly)/Ly) # replace with y-mode below
qf=np.cos(2*np.pi*(np.arange(ns)%Ly)/Ly)
# exploit diagonal t in color; full direct eigenspectrum still computed
from scipy.linalg import eigh
def energy(c=0,u=0,df=0):
 links=[expm(1j*z*(c*t+u*P1)) for z in phase]
 h=build(f+df*qf,b,links)
 return -.5*np.sum(np.abs(eigvalsh(h,check_finite=False)))
eps=1e-3;e0=energy(); kc=(energy(c=eps)+energy(c=-eps)-2*e0)/eps**2; ku=(energy(u=eps)+energy(u=-eps)-2*e0)/eps**2
mixed=lambda kind:sum(a*b*energy(c=a*eps,**{kind:b*eps}) for a in [-1,1] for b in [-1,1])/(4*eps**2)
cf=mixed('df');cu=mixed('u')
assert abs(kc-ku/6)<1e-6 and abs(cf)<1e-6 and abs(cu)<1e-6
print('phase curvature color',kc,'triplet U1',ku,'ratio',kc/ku,'mixed lapse',cf,'mixed phase',cu,flush=True)
# thermodynamic response in 2D: exact projector-trace formula on momentum grid
n=256; kk=2*np.pi*np.arange(n)/n; x,y=np.meshgrid(kk,kk,indexing='ij'); sx,sy,cx=np.sin(x),np.sin(y),np.cos(x);q=2*np.pi/n
for m in [.4,1.2]:
 E=np.sqrt(sx*sx+sy*sy+m*m); nx,ny,nz=sx/E,sy/E,m/E
 def v(j):
  ex,xx,yy,zz=[np.roll(a,-j,axis=1) for a in [E,nx,ny,nz]]
  M2=cx**2*(1-nx*xx+ny*yy+nz*zz)/2
  return np.mean(sx*sx/E)-2*np.mean(M2/(E+ex)),2*np.mean(M2/(E+ex)**3)
 z,mu=v(0);p,_=v(1);kap=(p-z)/q**2
 print('2D block m',m,'K0',z,'chi',kap,'mu',mu,'speed',np.sqrt(kap/mu),flush=True)
print('PASS',flush=True)
