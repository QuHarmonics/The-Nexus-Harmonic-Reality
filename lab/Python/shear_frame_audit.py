import numpy as np
from scipy.optimize import brentq
from scipy.linalg import expm
from hashlib import sha256
from pathlib import Path
print('SEAL',sha256(Path(__file__).with_name('shear_frame_contract.txt').read_bytes()).hexdigest())
N=48; k=2*np.pi*np.arange(N)/N; p=np.stack(np.meshgrid(*[np.sin(k)]*3,indexing='ij'),axis=-1).reshape(-1,3); S=np.sum(p*p,axis=1)
w=.8; specs=[(4,3*w),(12,w)]
x=brentq(lambda x:-sum(n*np.mean((m*m-S)/(2*np.sqrt((1-x)*S+x*m*m))) for n,m in specs),1e-12,1-1e-12,xtol=1e-15); s=np.sqrt(1-x);r=np.sqrt(x)
def energy(F):
    q=np.sum((p@F.T)**2,axis=1)
    return -sum(n*np.mean(np.sqrt(q+r*r*m*m)) for n,m in specs)
D1=np.diag([1.,-1.,0]); D2=np.diag([1.,1.,-2.])/np.sqrt(3)
Ts=[D1,D2];
for i,j in [(0,1),(0,2),(1,2)]:
    T=np.zeros((3,3));T[i,j]=T[j,i]=1.;Ts.append(T)
E0=energy(s*np.eye(3)); dt=2e-4
for j,T in enumerate(Ts):
    assert abs(np.trace(T))<1e-14 and abs(np.sum(T*T)-2)<1e-14
    def f(t):
        a=expm(t*T); return s*np.sqrt(3)*a/np.linalg.norm(a)
    q=np.einsum('ni,ij,nj->n',p,T,p)
    K=sum(n*np.mean(s**4*q*q/(s*s*S+r*r*m*m)**1.5) for n,m in specs)
    fd=(energy(f(dt))+energy(f(-dt))-2*E0)/dt**2
    assert K>0 and abs(K-fd)<3e-6
    print('shear',j,'analytic',K,'FD',fd,'err',abs(K-fd))
R=np.array([[0.,-1.,0.],[1.,0.,0.],[0.,0.,0.]])
for t in (.1,.5,1.2):
    err=abs(energy(s*expm(t*R))-E0);assert err<1e-13;print('frame rotation',t,'energy residual',err)
print('ALL ASSERTIONS PASSED')
