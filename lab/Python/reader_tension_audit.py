import numpy as np
from scipy.linalg import expm
from scipy.integrate import quad_vec
from pathlib import Path
from hashlib import sha256
print('SEAL',sha256(Path(__file__).with_name('reader_tension_contract.txt').read_bytes()).hexdigest())
H3=np.ones((3,3))-np.eye(3)
H6=np.block([[np.zeros((3,3)),np.eye(3)],[np.eye(3),H3]])
rng=np.random.default_rng(149)
def L(H,r): return -1j*(H@r-r@H)
def current(H,r):return 2*H*r.imag
def acc(H,r):return np.diag(L(H,L(H,r))).real
for H in [H3,H6]:
 n=len(H); x=rng.normal(size=n)+1j*rng.normal(size=n); x/=np.linalg.norm(x); rho=np.outer(x,x.conj()); p=rho.diagonal().real
 dr=L(H,rho); J=current(H,rho); dJ=current(H,dr); pred=np.zeros_like(H)
 for i in range(n):
  for j in range(n):
   if i==j:continue
   pred[i,j]=2*H[i,j]**2*(p[i]-p[j])+2*H[i,j]*(H[j,j]-H[i,i])*rho[i,j].real+2*H[i,j]*sum((rho[i,k]*H[k,j]-H[i,k]*rho[k,j]).real for k in range(n) if k not in [i,j])
 w=H**2; lap=np.diag(w.sum(axis=1))-w
 err1=np.max(abs(dr.diagonal().real+J.sum(axis=1)));err2=np.max(abs(pred-dJ));err3=np.max(abs(acc(H,np.diag(p))+2*lap@p))
 # vectorized Liouvillian, C-order
 A=np.column_stack([L(H,np.eye(n*n,dtype=complex)[:,i].reshape(n,n)).ravel() for i in range(n*n)])
 ids=np.arange(n)*(n+1); qids=np.setdiff1d(np.arange(n*n),ids); B=A[np.ix_(ids,qids)]; C=A[np.ix_(qids,ids)]; D=A[np.ix_(qids,qids)]
 assert np.max(abs(A[np.ix_(ids,ids)]))<1e-14
 # solve augmented convolution via quadrature using p(s) from full unitary; compare exact derivative
 def trajectory(t):
  U=expm(-1j*H*t);return U@rho@U.conj().T
 t=.71; rt=trajectory(t); q0=rho.ravel()[qids]
 conv=quad_vec(lambda s:B@expm((t-s)*D)@C@trajectory(s).diagonal(),0,t,epsabs=1e-11)[0]
 err4=np.max(abs((B@expm(t*D)@q0+conv)-L(H,rt).diagonal()))
 # reconstruct projected trajectory independently from integro-differential state-space realization (kernel auxiliary state)
 M=np.block([[np.zeros((n,n)),B],[C,D]])
 predicted=(expm(t*M)@np.r_[p,q0])[:n]
 err5=np.max(abs(predicted-rt.diagonal()))
 print(f'graph n={n}: continuity={err1:.3e} current_accel={err2:.3e} diag_laplacian={err3:.3e} kernel_derivative={err4:.3e} projected_trajectory={err5:.3e}')
 assert max(err1,err2,err3,err4,err5)<1e-9
for x in [np.array([1,1,1])/np.sqrt(3),np.array([1,1,-1])/np.sqrt(3)]:
 rho=np.outer(x,x); print('same p=',rho.diagonal(),'Jmax=',np.max(abs(current(H3,rho))),'pddot=',acc(H3,rho))
assert np.allclose(acc(H3,np.ones((3,3))/3),0)
x=np.array([1,1,-1])/np.sqrt(3); assert np.allclose(acc(H3,np.outer(x,x)),[-4/3,-4/3,8/3])
x=np.array([1,1j,1])/np.sqrt(3);rho=np.outer(x,x.conj());j=current(H3,rho);assert np.max(abs(j))>0 and np.allclose(current(H3,rho.conj()),-j);print('conjugate J01=',j[0,1],-j[0,1])
p=np.array([1.,0,0]);u=np.ones(3)/3
for t in [0,np.pi/6,np.pi/3,np.pi/2,2*np.pi/3]:
 U=expm(-1j*H3*t); actual=(abs(U)**2)@p; expect=u+(1+2*np.cos(3*t))/3*(p-u); assert np.allclose(actual,expect); print(f't={t:.6f} p={actual}')
print('ALL SEALED ASSERTIONS PASSED')
