import numpy as np
from scipy.integrate import quad
from collections import Counter
from pathlib import Path
from hashlib import sha256
print('SEAL', sha256(Path(__file__).with_name('carry_capacity_contract.txt').read_bytes()).hexdigest())
N=1024
th=2*np.pi*np.arange(N)/N
sy2=np.sin(th)**2

def eval_model(m,G):
    v=(G-1)/2
    # Cauchy pushforward of the Poisson kernel; no narrow-peak quadrature.
    a=np.sin(th)**2; b=np.cos(th)**2
    st=a/(v*v*b+a) if v>0 else np.ones_like(a)
    eps=np.sqrt(m*m+sy2[:,None]+a[None,:])
    e0=-eps.mean()-2*np.sqrt(m*m+sy2+1).mean()
    e=-eps.mean()-2*np.sqrt(m*m+sy2[:,None]+st[None,:]).mean()
    return e,e0,eps

for m in [.2,1.,50.]:
    for G in [1.5,3.,7.,20.]:
        v=(G-1)/2
        def terms(t):
            b=np.sqrt(m*m+sy2+t); d=np.sqrt(b*b+1)
            return np.sqrt(t)*np.array([(v/(b*d*d*(b*v+d))).mean(),(1/(b*d*(b*v+d)**2)).mean(),(-1/(d*(b*v+d)**3)).mean()])
        vals=np.array([quad(lambda t: terms(t)[i],0,np.inf,epsabs=1e-11,epsrel=1e-9)[0] for i in range(3)])/np.pi
        vals[0]*=2
        e,e0,eps=eval_model(m,G)
        assert abs(e-e0-vals[0])<1e-9 and vals[1]>0 and vals[2]<0
        if G==3:
            a1=(eps*np.cos(2*th)).mean(); a2=(eps*np.cos(4*th)).mean()
            assert abs(vals[1]+a1)<1e-10 and abs(vals[2]-(a1-a2)/2)<1e-10
            print(f'm={m:5g}  e_G={vals[1]:+.10f}  e_GG={vals[2]:+.10f}  constrained phi stiffness={16*vals[2]:+.10f}')
    e1=eval_model(m,1)[0]; e3=eval_model(m,3)[0]
    for cap in [5,7,11]:
        ecap=eval_model(m,cap)[0]; chord=e1+2/(cap-1)*(ecap-e1)
        assert chord<e3
        if m==.2: print(f'conditional cap {cap}: e_floor={chord:.10f}, uniform excess={e3-chord:.10f}')

for n in range(2,13):
    Nn=2**n
    ell=np.array([1+(n if a==0 else (a&-a).bit_length()-1) for a in range(Nn)])
    G=1+ell+np.roll(ell,-1)
    want={3+j:2**(n-j) for j in range(1,n)}; want[n+3]=2
    assert Counter(G)==want and G.sum()==5*Nn-2 and G.max()==n+3
    Go=1+ell[1:-1]+ell[2:]
    assert Go.max()==n+2
    if n in [3,4,6,8,12]: print(f'LEN {n}: edge ticks max={2*n+3}, G range={G.min()}..{G.max()}, mean={G.mean():.9f}, max occupancy count={want[n+3]}')

for j in [0,4,8,12,16,20]:
    v=2.**j; t=np.sqrt(v); c=(1-v)/(1+v); s=2*t/(1+v)
    T=np.array([[c,0,s],[s,0,-c],[0,1,0]])
    u=np.array([1,t,t])/np.sqrt(1+2*v)
    assert np.max(abs(T.T@T-np.eye(3)))<1e-14 and np.max(abs(T@u-u))<1e-14
    assert abs(1/u[0]**2-(1+2*v))<1e-8
    print(f'3 states, v={v:g}, G={1+2*v:g}, external overlap={u[0]**2:.10g}')
print('ALL ASSERTIONS PASSED')
