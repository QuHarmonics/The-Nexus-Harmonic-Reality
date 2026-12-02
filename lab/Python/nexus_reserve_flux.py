"""Dean A. Kulik / QuHarmonics Research Group / ORCID 0009-0003-3128-8828.
Retrospective walk audit; conditional reserve-exchange model, not a physical prediction.
"""
import hashlib
import numpy as np
import sympy as s
from scipy.linalg import expm
CONTRACT='''Notebook cell 182 zero-pulse walk: for M e=-e, Ghat e orthogonal, Ghat^2=-I, the two-site preparation at 0 and 2 with relative sign s has mean 1 at tick 1 and 1-s sin(theta)^2 sin(2theta) at tick 2 on an unwrapped ring. Its way home is W.T twice. On the conditional nearest-neighbor coherent hard-core exchange model with energy -2g sum a_i a_j cos(phi_i-phi_j), a_i=sqrt(f_i(1-f_i)), at f0=1/2 on a regular graph degree z the density Hessian is 2gz I and phase Hessian g/2 L. The conserved linear response with additional sea Hessian K is omega^2=(g/2) lambda (2gz+K(q)) for a common Fourier eigenmode. With only gradient density stiffness K=kappa L and no local density cost the same phase mobility gives omega proportional to lambda, not sqrt(lambda). Full exchange changes static density stiffness. This is conditional on local exchange and a product-state variational reduction, not a derivation from the notebook's three-body activation swap. On the fixed-number variation space the source is Qm. Return of the linear Hamiltonian flow is time reversal with phase sign changed.'''
print('SEAL',hashlib.sha256(CONTRACT.encode()).hexdigest(),flush=True)
# Symbolic route to the walk probabilities.
c,b,z=s.symbols('c b z',real=True)
state={0:s.Matrix([1,0])/s.sqrt(2),2:s.Matrix([0,z])/s.sqrt(2)}
for t in [1,2]:
    nxt={}
    for x,v in state.items():
        u=s.Matrix([[c,-b],[b,c]])*v
        for d,j in [(-1,0),(1,1)]: nxt.setdefault(x+d,s.zeros(2,1))[j]+=u[j]
    state=nxt
    if t==2:
        assert all(s.rem(s.expand((state[0].dot(state[0])-b*b*(1+c*c+2*z*b*c)/2).subs(z,sg)), b*b+c*c-1,b)==0 for sg in [-1,1])
# native 8D ring, use actual sectors
J=np.array([[0.,-1.],[1.,0.]]); Z=np.diag([1.,-1.]); I=np.eye(2); I8=np.eye(8)
kron=lambda a,b,c:np.kron(np.kron(a,b),c)
JA,JB,JC=kron(J,I,I),kron(I,J,I),kron(I,I,J); G=JA+JB+JC; M=kron(Z,Z,Z)
P0=-(G@G+I8)/8; PA=-((G-2*JA)@(G-2*JA)+I8)/8
N=16; T=np.roll(np.eye(N),1,axis=0); D=(T-T.T)/2; C=(T+T.T)/2
x=np.arange(N); origin=6; coord=x-origin; err=0; count=0
for P,scale in [(P0,3),(PA,1)]:
    gh=G@P/scale; Q=(I8-M)@P/2; e=Q[:,np.argmax(np.linalg.norm(Q,axis=0))]; e/=np.linalg.norm(e)
    for theta in [.01,.1,.3,.7,1.1]:
        W=(np.kron(C,I8)+np.kron(D,M))@np.kron(np.eye(N),expm(theta*gh))
        for sign in [-1,1]:
            v=np.zeros((N,8)); v[origin]=e/np.sqrt(2); v[origin+2]=sign*gh@e/np.sqrt(2); v=v.ravel(); u=v.copy()
            for t in [1,2]:
                u=W@u; prob=np.sum(u.reshape(N,8)**2,axis=1); mean=coord@prob; expected=1 if t==1 else 1-sign*np.sin(theta)**2*np.sin(2*theta)
                err=max(err,abs(mean-expected)); count+=1; assert abs(mean-expected)<1e-12
                if P is PA and theta==.1: print('walk sign',sign,'tick',t,'mean',mean,'prob',[(int(i-origin),round(p,10)) for i,p in enumerate(prob) if p>1e-12])
            assert np.linalg.norm(W.T@W.T@u-v)<1e-12
print('Walk checks',count,'max residual',err)
# Local exchange expectation directly from the exact two-qubit swap matrix.
g=.7; kappa=.9; hop=np.zeros((4,4)); hop[1,2]=hop[2,1]=-g
rng=np.random.default_rng(182); err=0
for _ in range(100):
    f1,f2=rng.uniform(.05,.95,2); p1,p2=rng.normal(size=2)
    v=np.kron([np.sqrt(1-f1),np.sqrt(f1)*np.exp(1j*p1)],[np.sqrt(1-f2),np.sqrt(f2)*np.exp(1j*p2)])
    want=-2*g*np.sqrt(f1*(1-f1)*f2*(1-f2))*np.cos(p1-p2)
    err=max(err,abs(np.vdot(v,hop@v)-want))
assert err<1e-12
# Exact symbolic edge Hessians at half occupancy.
f1,f2,p1,p2,h=s.symbols('f1 f2 p1 p2 h',real=True)
F=-2*h*s.sqrt(f1*(1-f1)*f2*(1-f2))*s.cos(p1-p2)
H=s.hessian(F,[f1,f2,p1,p2]).subs({f1:s.Rational(1,2),f2:s.Rational(1,2),p1:0,p2:0}).applyfunc(s.simplify)
assert H==s.diag(2*h,2*h,0,0)+s.Matrix([[0,0,0,0],[0,0,0,0],[0,0,h/2,-h/2],[0,0,-h/2,h/2]])
print('Swap expectations',100,'max error',err,'edge Hessian',H)
# Linear Hamiltonian time evolution on a periodic ring; no numerical stiffness fit.
for N in [16,32,64,128]:
    T=np.roll(np.eye(N),1,axis=0); L=2*np.eye(N)-T-T.T; Q=np.eye(N)-np.ones((N,N))/N
    phase=g/2*L; density=4*g*np.eye(N)+kappa*L; grad_only=kappa*L
    lam=4*np.sin(np.pi/N)**2
    omega=np.sqrt(g/2*lam*(4*g+kappa*lam)); om2=np.sqrt(g*kappa/2)*lam
    mode=np.cos(2*np.pi*np.arange(N)/N); mode/=np.linalg.norm(mode)
    assert np.linalg.norm(phase@density@mode-omega**2*mode)<1e-12
    assert np.linalg.norm(phase@grad_only@mode-om2**2*mode)<1e-12
    print('N',N,'omega full',omega,'omega gradient only',om2,'full omega/q',omega/(2*np.pi/N),'gradient omega/q^2',om2/(2*np.pi/N)**2)
    if N==16:
        A=np.block([[np.zeros_like(L),phase],[-density,np.zeros_like(L)]])
        u=np.r_[Q@rng.normal(size=N),Q@rng.normal(size=N)]; U=expm(.3*A); v=U@u
        assert abs(v[:N].sum())<1e-12 and np.linalg.norm(expm(-.3*A)@v-u)<1e-12
        R=np.diag(np.r_[np.ones(N),-np.ones(N)]); assert np.linalg.norm(R@U@R-expm(-.3*A))<1e-12
print('ALL ASSERTIONS PASSED')
