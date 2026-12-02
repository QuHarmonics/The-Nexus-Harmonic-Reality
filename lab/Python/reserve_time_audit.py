import numpy as np
from scipy.linalg import eigh, expm
from pathlib import Path
from hashlib import sha256
print('seal',sha256(Path(__file__).with_name('reserve_time_contract.txt').read_bytes()).hexdigest())
w=.4; masses=[3*w,w,w,w]
def response(L,q,omega=0):
    k=2*np.pi*np.arange(L)/L; s=np.sin(k); t=np.sin(k+q)
    K=Kstatic=M=H2=0.
    for m in masses:
        e=np.hypot(s,m); d=np.hypot(t,m); S=e+d
        # cancellation-free 1-dot via unit-vector difference
        o=.5*((s/e-t/d)**2+(m/e-m/d)**2)
        a=.25*(d-e)**2*o
        H2+=np.mean(.25*S*o)
        K+=np.mean(.25*S*o-a*S/(S*S-omega*omega))
        Kstatic+=np.mean(e*d/S*o)
        M+=np.mean(a/S**3)
    return K,Kstatic,M,H2
for L in [128,256,512,1024]:
    q=2*np.pi/L; K,Ks,M,H2=response(L,q)
    assert abs(K-Ks)<1e-14 and K>0 and M>0
    print(f'L={L:4d} q={q:.8f} K={K:.12g} M={M:.12g} K/q^2={K/q**2:.9g} M/q^4={M/q**4:.9g}')
assert response(128,0,.3)==(0.,0.,0.,0.)
K,Ks,M,H2=response(1024,2*np.pi/1024); assert abs(K/(2*np.pi/1024)**2-.49594727)<.001 # finite ring value close
# independent real-space spectral calculation
J=np.array([[0,-1],[1,0.]]); Z=np.diag([1.,-1.]); I=np.eye(2); kron=lambda a,b,c:np.kron(np.kron(a,b),c)
G=kron(J,I,I)+kron(I,J,I)+kron(I,I,J); MZ=kron(Z,Z,Z)
L=16; H=np.kron(np.eye(L),1j*w*G); T=np.roll(np.eye(L),-1,axis=1); H+=np.kron(-.5j*(T-T.T),MZ)
e,U=eigh(H); neg=e<0; pos=e>0
worst=0
for j in range(1,L//2+1):
    q=2*np.pi*j/L; delta=np.cos(q*np.arange(L)); delta/=np.linalg.norm(delta); D=np.diag(np.repeat(delta,8)); A=(D@H+H@D)/2; B=D@H@D/4-(D@D@H+H@D@D)/8
    a=U[:,pos].conj().T@A@U[:,neg]; gaps=e[pos,None]-e[None,neg]; direct=2*np.trace(U[:,neg].conj().T@B@U[:,neg]).real
    for om in [0,.2,.5]:
        r=direct-2*np.sum(abs(a)**2*gaps/(gaps*gaps-om*om)); pred=response(L,q,om)[0]; worst=max(worst,abs(r-pred))
assert worst<1e-12
print('independent position-space response max residual',worst)
rng=np.random.default_rng(155); f=rng.uniform(.2,.9,L); F=np.diag(np.repeat(np.sqrt(f),8)); B=np.diag(np.repeat(np.sqrt(1-f),8)); Hf=F@H@F; absH=(U*abs(e))@U.conj().T; gap=.5*(np.trace(F@absH@F).real-np.sum(abs(eigh(Hf,eigvals_only=True)))); assert gap>0
print('pressure-subtracted vacuum energy',gap)
W=np.vstack([F,B]); V=np.vstack([B,-F]); O=np.hstack([W,V]); bare=np.zeros((2*len(H),2*len(H)),complex); bare[:len(H),:len(H)]=H
rot=O.T@bare@O; C=B@H@F; assert np.max(abs(rot[len(H):,:len(H)]-C))<1e-14
spectrum=np.sort(np.r_[e,np.zeros(len(H))]); err=np.max(abs(eigh(rot,eigvals_only=True)-spectrum)); assert err<1e-12
fdot=rng.normal(size=L)*.1; a=np.diag(np.repeat(fdot/(2*np.sqrt(f*(1-f))),8)); eps=1e-6
make=lambda f:np.vstack([np.diag(np.repeat(np.sqrt(f),8)),np.diag(np.repeat(np.sqrt(1-f),8))]); dW=(make(f+eps*fdot)-make(f-eps*fdot))/(2*eps)
errc=np.max(abs(V.T@dW-a)); assert errc<1e-9 and np.max(abs(W.T@dW))<1e-9
print('full bare spectral residual',err,'moving-frame connection residual',errc)
# uniform time dependent gate evolution exact via integrated clock; piecewise nonconstant f
h=H[:8,:8]; f1,f2=.6,.8; t1,t2=.3,.7; erru=np.max(abs(expm(-1j*f2*t2*h)@expm(-1j*f1*t1*h)-expm(-1j*(f1*t1+f2*t2)*h))); assert erru<1e-14
print('uniform clock reparameterization residual',erru)
print('ALL ASSERTIONS PASSED')
