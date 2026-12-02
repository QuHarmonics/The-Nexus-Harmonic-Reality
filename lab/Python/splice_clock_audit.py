import numpy as np
from scipy.linalg import eigh
from pathlib import Path
from hashlib import sha256
print('SEAL',sha256(Path(__file__).with_name('splice_clock_contract.txt').read_bytes()).hexdigest())

def T(k,phi):
 c,s=np.cos(phi),np.sin(phi); p=np.exp(1j*k)
 return np.array([[c*p,0,s*p],[s,0,-c],[0,1,0]],complex)
def tau(theta,c): return 1+2*(1-c*c)/(1+2*c*np.cos(2*theta)+c*c)
N=2048; th=2*np.pi*np.arange(N)/N
for phi in [.4,np.pi/2,2.2]:
 c=np.cos(phi); t=np.tan(phi/2); G=1+2*t*t
 l=np.exp(1j*th); p=l*(l*l+c)/(1+c*l*l)
 # characteristic equation and analytic phase derivative
 h=1e-6; ll=np.exp(1j*(th+h)); pp=ll*(ll*ll+c)/(1+c*ll*ll)
 err=np.max(np.abs(np.angle(pp/p)/h-tau(th+h/2,c)))
 ch=np.max(np.abs(l*(l*l+c)-p*(1+c*l*l)))
 u=np.array([1,t,t])/np.sqrt(G)
 assert np.max(np.abs(T(0,phi)@u-u))<1e-14
 v=[]
 for k in [h,-h]:
  ev=np.linalg.eigvals(T(k,phi)); v.append(np.angle(ev[np.argmin(abs(ev-1))]))
 slope=(v[0]-v[1])/(2*h)
 assert abs(tau(th,c).mean()-3)<1e-12 and abs(tau(0,c)-G)<1e-12 and err<1e-7 and ch<1e-13 and abs(slope-1/G)<1e-8
 print('phi',phi,'winding',tau(th,c).mean(),'G',G,'slope',slope,'mass overlap',u[0]**2,'phase derivative err',err)
# ring Schur lift: internal equations D u =0 force u1=t psi_v, u2=t psi_u
n=7; phis=np.array([.4,.7,1.1,1.57,1.9,2.2,.9]); P=np.zeros((3*n,3*n)); L=np.zeros((3*n,n)); L[:n]=np.eye(n); P0=np.roll(np.eye(n),1,axis=0)
for x,phi in enumerate(phis):
 y=(x+1)%n; a=n+2*x;b=a+1;c,s=np.cos(phi),np.sin(phi);t=np.tan(phi/2)
 P[y,x]=c;P[a,x]=s;P[b,a]=1;P[y,b]=s;P[a,b]=-c
 L[a,y]=t;L[b,x]=t
D=(P-P.T)/(2j); D0=(P0-P0.T)/(2j); ts=np.tan(phis/2)**2; G=1+ts+np.roll(ts,1)
err=max(np.max(abs((D@L)[:n]-D0)),np.max(abs((D@L)[n:])),np.max(abs(L.T@L-np.diag(G))))
assert err<1e-14 and np.max(abs(P.T@P-np.eye(3*n)))<1e-14
print('nonuniform ring lift residual',err,'G',G)
# thermodynamic energy from winding measure vs independent 512^2 Bloch
m=.2; eps=np.sqrt(m*m+np.sin(th)[:,None]**2+np.sin(th)[None,:]**2).mean(axis=1)
def energy(phi):return -np.mean(tau(th,np.cos(phi))*eps)
def bloch(phi,N=512):
 ks=2*np.pi*np.arange(N)/N; sy=np.sin(ks)**2; e=0
 for k in ks:
  t=T(k,phi); vals=eigh((t-t.conj().T)/(2j),eigvals_only=True)
  e-=np.sqrt(m*m+vals[:,None]**2+sy[None,:]).sum(axis=0).mean()/N
 return e
for phi in [.4,np.pi/2,2.2]:
 a,b=energy(phi),bloch(phi);assert abs(a-b)<1e-10
 print('energy',phi,a,b,'residual',abs(a-b))
a1=np.mean(eps*np.cos(2*th));a2=np.mean(eps*np.cos(4*th));p1=-4*a1;p2=-8*a2;h=1e-3;phi=np.pi/2
fd1=(energy(phi+h)-energy(phi-h))/(2*h);fd2=(energy(phi+h)+energy(phi-h)-2*energy(phi))/h**2
assert p1>0 and p2>0 and p2-2*p1<0 and abs(fd1-p1)<1e-6 and abs(fd2-p2)<1e-6
print('Fourier a1,a2',a1,a2,'Eprime',p1,'Esecond',p2,'FD',fd1,fd2)
def phi_G(g):return np.arccos((3-g)/(g+1))
delta=.02; bulk=(energy(phi_G(3+delta))+energy(phi_G(3-delta)))/2-energy(phi)
assert bulk<0 and abs(2*bulk/delta**2-(p2-2*p1)/16)<1e-5
print('fixed mean G: angle-normalized Hessian',p2-2*p1,'G Hessian',(p2-2*p1)/16,'two-domain bulk delta',bulk,'FD',2*bulk/delta**2)
print('ALL SEALED ASSERTIONS PASSED')
