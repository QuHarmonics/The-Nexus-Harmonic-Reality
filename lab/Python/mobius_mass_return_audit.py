import numpy as np
from scipy.linalg import expm,eigvalsh
from scipy.integrate import solve_ivp
from pathlib import Path
from hashlib import sha256
print('SEAL',sha256(Path(__file__).with_name('mobius_mass_return_contract.txt').read_bytes()).hexdigest())
I=np.eye(8); e=I[:,0]; n=I[:,3]
def frames(L,w,alpha=0.):
    theta=np.arange(L)*w*np.pi/L
    v=np.cos(alpha)*(np.cos(theta)[:,None]*I[:,1]+np.sin(theta)[:,None]*I[:,2])+np.sin(alpha)*n
    return np.array([np.outer(e,e)+np.outer(x,x) for x in v])
def energy(P):return len(P)*2-sum(np.trace(p@q) for p,q in zip(P,np.roll(P,-1,axis=0)))
def torque(P):
    N=np.roll(P,1,axis=0)+np.roll(P,-1,axis=0)
    return N@P-P@N

def full_hessian(L,w):
    P=frames(L,w); N=np.roll(P,1,axis=0)+np.roll(P,-1,axis=0); K=[]; DP=[]
    for x in range(L):
        vals,U=np.linalg.eigh(P[x]);
        for a in U[:,-2:].T:
            for b in U[:,:6].T:
                g=np.outer(b,a)-np.outer(a,b); d=g@P[x]-P[x]@g
                K.append((x,g)); DP.append(d)
    H=np.zeros((len(K),len(K)))
    for i,(x,g) in enumerate(K):
        for j,(y,h) in enumerate(K[:i+1]):
            if x==y:
                dd=(g@DP[j]-DP[j]@g+h@DP[i]-DP[i]@h)/2
                val=-np.trace(N[x]@dd)
            elif (x-y)%L in (1,L-1):val=-np.trace(DP[i]@DP[j])
            else:val=0.
            H[i,j]=H[j,i]=val
    return eigvalsh(H)
for L,w in [(6,1),(12,1),(12,2),(24,1)]:
    P=frames(L,w); ev=full_hessian(L,w); E=energy(P); c=np.cos(w*np.pi/L)
    assert abs(E-L*(1-c*c))<1e-12 and np.max(abs(torque(P)))<1e-14
    if w==1:assert ev.min()>-1e-12
    else:assert ev.min()<-1e-3
    print(f'L={L} w={w}: E={E:.12f}, eig_min={ev.min():+.12f}, neg={sum(ev<-1e-9)}, zero={sum(abs(ev)<1e-9)}, pos={sum(ev>1e-9)}')
L=12; w=2; c=np.cos(w*np.pi/L)
def r(a):return c*np.cos(a)**2+np.sin(a)**2
def speed(a):return 2*r(a)*(1-c)*np.sin(a)*np.cos(a)
for a in [0,.01,.2,.7,np.pi/2]:
    P=frames(L,w,a); E=energy(P); assert abs(E-L*(1-r(a)**2))<1e-12
    v=torque(P); dp=v@P-P@v; h=1e-6
    assert np.max(abs(dp-speed(a)*(frames(L,w,a+h)-frames(L,w,a-h))/(2*h)))<1e-9
    print(f'even tilt alpha={a:.8f}, deficit={E:.12f}, rate={speed(a):.12f}')
P=frames(L,w,.01); dt=.05
for j in range(2000):
    U=np.array([expm(dt*g) for g in torque(P)]); P=U@P@U.transpose(0,2,1)
assert energy(P)<1e-10 and np.max(abs(P@P-P))<1e-11
print('full mutual gradient, t=100, final deficit',energy(P))
# Conservative coordinate reduction, inherited from the full supplied torque.
a=.01; v=0.; dt=.005; E0=L*(v*v+1-r(a)**2); err=0.; minU=E0; maxK=0.
for j in range(10000):
    v+=dt/2*speed(a); a+=dt*v; v+=dt/2*speed(a)
    U=L*(1-r(a)**2); K=L*v*v; err=max(err,abs(K+U-E0));minU=min(minU,U);maxK=max(maxK,K)
print(f'conservative tilt: initial E={E0:.9f}, min potential={minU:.9f}, max kinetic={maxK:.9f}, max energy error={err:.3e}')
assert minU<1e-4 and err<1e-4
for j in range(10000):
    v-=dt/2*speed(a); a-=dt*v; v-=dt/2*speed(a)
print('inverse return',a-.01,v);assert abs(a-.01)<1e-8 and abs(v)<1e-8
X=np.array([[0.,1.],[1.,0.]]);Z=np.diag([1.,-1.])
for ell in (1,2,3):
    G=1+2*ell
    def H(k,m,mask):
        T=np.roll(np.eye(G,dtype=complex),1,axis=0); T[0,-1]=np.exp(1j*k)
        return np.kron((T-T.conj().T)/(2j),X)+m*np.kron(np.diag(mask),Z)
    k=1e-5; vel=np.min(abs(eigvalsh(H(k,0,np.zeros(G)))))/k
    assert abs(vel-1/G)<1e-7
    for phi in (0,.5,1):
        mask=np.zeros(G);mask[0]=1
        if phi==.5:mask[2::2]=1
        if phi==1:mask[:]=1
        m=1e-5; slope=np.min(abs(eigvalsh(H(0,m,mask))))/m
        expected=mask.sum()/G; assert abs(slope-expected)<1e-7
        print(f'G={G} phi={phi:g}: mass slope={slope:.10f} target={expected:.10f}, velocity={vel:.10f}')
print('ALL ASSERTIONS PASSED')
