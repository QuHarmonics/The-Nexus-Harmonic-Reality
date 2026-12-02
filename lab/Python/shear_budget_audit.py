import numpy as np
from scipy.optimize import brentq
from hashlib import sha256
from pathlib import Path
print('SEAL',sha256(Path(__file__).with_name('shear_budget_contract.txt').read_bytes()).hexdigest())
N=48
k=2*np.pi*np.arange(N)/N
p=np.sin(k); u=p[:,None,None]**2; v=p[None,:,None]**2; z=p[None,None,:]**2; S=u+v+z
kp=(2*np.arange(N)+1)*np.pi/N; a=np.sin(kp)**2; Sa=a[:,None,None]+a[None,:,None]+a[None,None,:]
wmin=np.sqrt(np.mean(np.sqrt(Sa))/(3*np.mean(1/np.sqrt(Sa)))); wmax=np.sqrt(5/6)
print('AP critical window',wmin,wmax,'literal unit',wmin/np.sqrt(3),wmax/np.sqrt(3))
print('periodic exact nodes',np.count_nonzero(S<1e-28),'of',S.size)
# periodic endpoint derivative diverges negative for any w>0; finite grid tiny mass not exact zero.
for w in (.70,.75,.80,.85):
    specs=[(4,3*w),(12,w)]
    def deriv(x):return -sum(n*np.mean((m*m-S)/(2*np.sqrt((1-x)*S+x*m*m))) for n,m in specs)
    x=brentq(deriv,1e-12,1-1e-12,xtol=1e-15); r=np.sqrt(x); s=np.sqrt(1-x)
    def energy(a,b,c,rr):return -sum(n*np.mean(np.sqrt(a*a*u+b*b*v+c*c*z+rr*rr*m*m)) for n,m in specs)
    def es(t,phi=0):
        # orthonormal direction in coefficient sphere: e0=(1,1,1)/sqrt3, e1=(1,-1,0)/sqrt2, e2=(1,1,-2)/sqrt6.
        # both shear t parameters have tangent norm sqrt2*s, so their curvature matches.
        e=np.ones(3)*np.cos(np.sqrt(2/3)*t)+np.sqrt(3)*np.sin(np.sqrt(2/3)*t)*(np.cos(phi)*np.array([1,-1,0])/np.sqrt(2)+np.sin(phi)*np.array([1,1,-2])/np.sqrt(6))
        return energy(*(s*e),r)
    Ebase=energy(s,s,s,r); dt=1e-4
    fd=(es(dt)+es(-dt)-2*Ebase)/dt**2
    fd2=(es(dt,np.pi/2)+es(-dt,np.pi/2)-2*Ebase)/dt**2
    curv=0.; ku=0.; inertia=0.; records=[]; kq=[]
    for n,m in specs:
        E=np.sqrt(s*s*S+r*r*m*m); vv=s*s*(u+v); vn=s*s*(u-v)/E
        # n occupied states: transition norm n*(v^2-(v.n)^2)
        tr=n*(vv-vn*vn); dia=n*np.mean(vv/E)
        curv+=n*np.mean(s**4*(u-v)**2/E**3)
        ku+=dia-np.mean(tr/E); inertia+=np.mean(tr/(4*E**3)); records.append((E,tr,dia))
    def kernel(om):return sum(dia-2*np.mean(tr*2*E/(4*E**2-om**2)) for E,tr,dia in records)
    for q in (1e-3,-1e-3):
        zz=np.sin(k+q)[None,None,:]**2; zprod=p[None,None,:]*np.sin(k+q)[None,None,:]; val=0.
        for n,m in specs:
            E=np.sqrt(s*s*S+r*r*m*m); Ep=np.sqrt(s*s*(u+v+zz)+r*r*m*m)
            dot=(s*s*(u+v+zprod)+r*r*m*m)/(E*Ep)
            vv=s*s*(u+v); vn=s*s*(u-v)/E; vnp=s*s*(u-v)/Ep
            trq=n/2*(vv*(1+dot)-2*vn*vnp)
            val+=n*np.mean(vv/E)-2*np.mean(trq/(E+Ep))
        kq.append(val)
    chi=(sum(kq)-2*curv)/(2e-6)
    threshold=2*r*w; edge=kernel(threshold*(1-1e-7)); pole=brentq(kernel,0,threshold*(1-1e-7)) if edge<0 else None
    assert curv>0 and abs(curv-ku)<1e-12 and abs(curv-fd)<3e-6 and abs(curv-fd2)<3e-6 and inertia>0
    # exact permutation identities of quadratic Hessian in squared transport amplitudes
    H=np.array([[sum(n*np.mean(b*c/(4*np.sqrt(s*s*S+r*r*m*m)**3)) for n,m in specs) for c in (u,v,z)] for b in (u,v,z)])
    assert np.max(np.abs(H-H[[1,2,0]][:,[1,2,0]]))<1e-12
    assert abs(np.array([1,-1,0])@H@np.array([1,1,-2]))<1e-12
    print(f'w={w:.2f} theta={np.degrees(np.arcsin(r)):.5f} s={s:.6f} K={curv:.9f} fd={fd:.9f} fd2={fd2:.9f} Kubo_err={abs(curv-ku):.2e} Z={inertia:.9f} chi_z={chi:.9f} Mlow={np.sqrt(curv/inertia):.9f} threshold={threshold:.9f} Kedge={edge:.9f} pole={pole}')
print('ALL ASSERTIONS PASSED')
