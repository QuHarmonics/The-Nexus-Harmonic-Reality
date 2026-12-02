import numpy as np
import sympy as sp
from itertools import product
from pathlib import Path
from hashlib import sha256
print('seal',sha256(Path(__file__).with_name('edge_route_contract.txt').read_bytes()).hexdigest())
N=5
coords=list(product(range(N),repeat=3)); idx={x:i for i,x in enumerate(coords)}
L=np.array([[1,1,0],[0,1,1],[0,0,1]],dtype=int)
Li=np.array(sp.Matrix(L).inv()).astype(int)
U=np.zeros((N**3,N**3),dtype=int)
for i,x in enumerate(coords): U[idx[tuple(L@x%N)],i]=1

def T(e):
    a=np.zeros_like(U)
    for i,x in enumerate(coords): a[idx[tuple((np.array(x)+e)%N)],i]=1
    return a
for e in np.eye(3,dtype=int):
    assert np.array_equal(U@T(e)@U.T,T(L@e))
    for k in coords:
        assert ((Li.T@k)@(L@e)-np.array(k)@e)%N==0
print('exact route conjugation and reciprocal phases:',3*N**3,'checks')
I=np.eye(2); J=np.array([[0,-1],[1,0]]); Z=np.diag([1,-1]); X=J@Z
A=[np.kron(Z,I),np.kron(X,I),np.kron(J,J)]; B=1j*np.kron(J,Z)
# test complete 3:1 walker with carried nonuniform site field; route kinetic coefficients are constant
D=np.diag([3,1,1,1]); a=[np.kron(t,np.eye(4)) for t in A]; b=np.kron(B,D)
# verify conjugacy by sparse reindexing instead of dense multiplication
p=np.argmax(U,axis=0); inv=np.argsort(p); order=(inv[:,None]*16+np.arange(16)).ravel()
f=1+np.arange(N**3)/N**3
H=np.kron(np.diag(f),b)
Hp=np.kron(np.diag(f[inv]),b)
for e,ai in zip(np.eye(3,dtype=int),a):
    t=T(e); tp=T(L@e)
    H+=np.kron((t-t.T)/(2j),ai)
    Hp+=np.kron((tp-tp.T)/(2j),ai)
assert np.array_equal(H[np.ix_(order,order)],Hp)
print('full Hamiltonian covariance: exact, dimension',H.shape[0])
E=sp.Matrix([[2,1,0],[0,3,1],[0,0,1]]); S=sp.Matrix([[1,sp.Rational(2,3),0],[0,1,sp.Rational(1,5)],[0,0,1]])
k=sp.Matrix(sp.symbols('kx ky kz')); assert (S*E).T*S.inv().T*k==E.T*k
print('rational embedding: exact edge phase identity')
# periodic grid N=5 has <sin²>=1/2, <sin⁴>=3/8, independent axes
w=sp.symbols('w',positive=True); xs=sp.symbols('x y z',nonnegative=True)
# x_i = squared transport amplitudes; energy squared = sum x_i sin² + m²
m=sp.symbols('m',positive=True)
second=m*m+sum(xs)/2
fourth= m**4 + m*m*sum(xs)+sp.Rational(3,8)*sum(x*x for x in xs)+sp.Rational(1,2)*sum(xs[i]*xs[j] for i in range(3) for j in range(i+1,3))
d=sp.symbols('d',real=True)
sub={xs[0]:w+d,xs[1]:w-d,xs[2]:w}; iso={x:w for x in xs}
assert sp.simplify(second.subs(sub)-second.subs(iso))==0
assert sp.simplify(fourth.subs(sub)-fourth.subs(iso))==d*d/4
print('fixed-edge amplitude shear: delta <E^2> = 0; delta <E^4> = d^2/4')
# numerical check per mass on same finite route character grid
p2=np.sin(2*np.pi*np.array(coords)/N)**2
for mass in (.4,1.2):
    e2=p2@np.array([.7,.5,.6])+mass**2; e20=p2@np.array([.6,.6,.6])+mass**2
    assert abs(np.mean(e2)-np.mean(e20))<1e-14
    assert abs(np.mean(e2**2)-np.mean(e20**2)-.1**2/4)<1e-14
print('all assertions passed')
