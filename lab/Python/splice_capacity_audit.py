import numpy as np
from scipy.linalg import eigvalsh
from scipy.optimize import brentq
from pathlib import Path
from hashlib import sha256
print('SEAL',sha256(Path(__file__).with_name('splice_capacity_contract.txt').read_bytes()).hexdigest())
M=8;n=M*M;N=3*n;m=.2
X=np.array([[0,1],[1,0]]);Z=np.diag([1,-1]);Y=np.array([[0,-1j],[1j,0]])
T2=np.zeros((N,N)); ext=np.arange(n).reshape(M,M);xp=np.roll(ext,-1,axis=0).ravel();yp=np.roll(ext,-1,axis=1).ravel();u=ext.ravel();a=n+2*u;b=a+1
for v,w in [(u,yp),(a,n+2*yp),(b,n+2*yp+1)]:T2[w,v]=1
D2=(T2-T2.T)/(2j);Hfixed=np.kron(Z,D2)+np.kron(Y,m*np.eye(N))
def E(phi):
 c,s=np.cos(phi),np.sin(phi);T=np.zeros((N,N));T[xp,u]=c;T[a,u]=s;T[b,a]=1;T[xp,b]=s;T[a,b]=-c
 return -.5*np.abs(eigvalsh(np.kron(X,(T-T.T)/(2j))+Hfixed)).sum()
phi=np.pi/2; p=np.full(n,phi); e0=E(p);h=1e-3; p1=(E(p+h)-E(p-h))/(2*h*n);G=lambda v:1+2*np.tan(v/2)**2
x,y=np.indices((M,M)); print('uniform slope',p1,'E0',e0)
for kx,ky in [(1,0),(0,1),(1,1),(0,4)]:
 v=np.cos(2*np.pi*(kx*x+ky*y)/M).ravel();v/=np.linalg.norm(v); pp=p+h*v;pm=p-h*v
 K=(E(pp)+E(pm)-2*e0)/h**2
 pc=[]
 for z in [pp,pm]:
  shift=brentq(lambda t: G(z+t).mean()-3,-.001,.001,xtol=1e-15);pc.append(z+shift)
 assert max(abs(G(z).mean()-3) for z in pc)<1e-13
 Kc=(E(pc[0])+E(pc[1])-2*e0)/h**2
 assert Kc<0 and abs(Kc-(K-2*p1))<2e-6
 print((kx,ky),'K',K,'K_fixed_G',Kc,'pred',K-2*p1,'res',abs(Kc-(K-2*p1)))
print('ALL SEALED ASSERTIONS PASSED')
