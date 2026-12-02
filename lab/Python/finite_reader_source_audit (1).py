import numpy as np
from scipy.integrate import quad
from pathlib import Path
from hashlib import sha256
p=Path(__file__).with_name('finite_reader_source_contract.txt')
print('SEAL',sha256(p.read_bytes()).hexdigest())
maxerr=0.
for u in (0., .2, .8, .98, .999):
    v=(1+u)/(1-u)
    # transfer sum with an exponentially bounded omitted tail
    j=np.arange(1, max(100, int(40/(1-u)))+1)
    a=(1-u*u)*u**(j-1); l=2*j+1
    norm=u*u+np.dot(a,a); mean=u*u+np.dot(l,a*a)
    assert abs(norm-1)<1e-12 and abs(mean-3)<1e-10
    z=np.exp(1j*.371); F=z*(z*z-u)/(1-u*z*z)
    assert abs(F-(-u*z+np.dot(a,z**l)))<1e-10
    for T in (5,11,27,103):
        M=(T-1)//2
        tau=lambda t:1+2*(1-u*u)/(1-2*u*np.cos(2*t)+u*u)
        window=1+2*T/np.pi*np.arctan(v*np.tan(np.pi/T))
        direct=quad(tau,0,np.pi/T,epsabs=1e-10)[0]*T/np.pi
        jj=np.arange(1,M+1)
        coherent=3+4*np.sum((1-2*jj/T)*u**jj)
        # The finite time-delay Toeplitz matrix has diagonal 3,
        # and even off-diagonals 2*u**(lag/2).
        lag=np.abs(np.arange(T)[:,None]-np.arange(T)[None,:]); Q=np.zeros((T,T)); np.fill_diagonal(Q,3)
        mask=(lag>0)&(lag%2==0); Q[mask]=2*u**(lag[mask]//2)
        packet=np.ones(T)/np.sqrt(T); direct_packet=packet@Q@packet
        cens=3-2*u**(2*M); direct_cens=u*u+np.dot(np.minimum(l,T),a*a)
        err=max(abs(window-direct),abs(coherent-direct_packet),abs(cens-direct_cens));maxerr=max(maxerr,err)
        assert err<2e-7
        if T==27: print(f'u={u:.3f} G={1+2*v:.6f} window={window:.9f} coherent={coherent:.9f} censored={cens:.9f} mean={mean:.9f}')
print('max finite-reader residual',maxerr)
for T in (5,11,27,103):
    j=np.arange(1,(T-1)//2+1); limit=3+4*np.sum(1-2*j/T)
    assert abs(limit-(T+1+1/T))<1e-12
    print('T',T,'rectangular spectral cap',T+1,'finite coherent cap',limit)
# Independent Clifford trace formula, static scale source and gauge vertices.
N=24;m=.4;k=2*np.pi*np.arange(N)/N
w=k[:,None,None,None]; sw=np.sin(w);cw=np.cos(w)
pv=[np.sin(k).reshape([1]+[N if j==i else 1 for j in range(3)]) for i in range(3)]
E=sw**2+sum(p*p for p in pv)+m*m
for qn in ((0,0,0),(1,0,0),(1,2,3),(3,4,5)):
    q=2*np.pi*np.array(qn)/N
    pp=[np.sin(k+q[i]).reshape([1]+[N if j==i else 1 for j in range(3)]) for i in range(3)]
    Ep=sw**2+sum(p*p for p in pp)+m*m
    dot=sw**2+sum(x*y for x,y in zip(pv,pp))+m*m
    cross=[]
    for i in range(3):
        ci=np.cos(k+q[i]/2).reshape([1]+[N if j==i else 1 for j in range(3)])
        cross.append(np.mean(4*sw**3*ci*(pv[i]+pp[i])/(E*Ep)))
    phase=np.mean(4*sw*cw*(2*sw**2-dot)/(E*Ep))
    scale=np.mean(4*sw**2*(2*sw**2-dot)/(E*Ep))
    assert max(abs(phase),*map(abs,cross))<1e-14
    print('q',qn,'mixed scale/time-shift',cross,'scale/phase',phase,'scale Hessian (linear scale)',scale)
print('ALL ASSERTIONS PASSED')
