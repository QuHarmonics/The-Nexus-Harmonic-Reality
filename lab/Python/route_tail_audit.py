import numpy as np
from scipy.special import roots_legendre
from scipy.linalg import eigvalsh
from itertools import product
from hashlib import sha256
from pathlib import Path
print('seal',sha256(Path(__file__).with_name('route_tail_contract.txt').read_bytes()).hexdigest(),flush=True)
X=np.array([[0,1],[1,0]]); Z=np.diag([1,-1]); I=np.eye(2); I4=np.eye(4)
def direct(M, defects, mass):
    n=M*M; N=n+2*sum(defects.values()); T=[np.eye(N) for _ in range(2)]; cur=n
    for x,y in product(range(M),repeat=2):
        u=x*M+y; v=((x+1)%M)*M+y; w=x*M+(y+1)%M
        T[0][u,u]=0; T[1][u,u]=0;T[1][w,u]=1
        l=defects.get((x,y),0); ch=list(range(cur,cur+2*l));cur+=2*l
        for a,b in zip([u]+ch,ch+[v]):
            T[0][a,a]=0;T[0][b,a]=1
    H=sum(np.kron((t-t.T)/(2j),a) for t,a in zip(T,[X,Z]));e=eigvalsh(H)
    return -.5*np.hypot(e,mass).sum()
def calc(M, positions, ell1,ell2,mass=0,nquad=180):
    k=2*np.pi*np.fft.fftfreq(M); sx=np.sin(k)[:,None];sy=np.sin(k)[None,:];sq=sx*sx+sy*sy
    p,w=roots_legendre(nquad);t=(p+1)*np.pi/4; ws=w*np.pi/4/np.cos(t)**2; out=np.zeros(len(positions));a=[(0,0),(1,0)]
    for t0,weight in zip(t,ws):
        om=np.hypot(np.tan(t0),mass); den=1/(om*om+sq)
        g0=np.fft.ifft2(-1j*om*den);gx=np.fft.ifft2(sx*den);gy=np.fft.ifft2(sy*den)
        def G(a,b):
            ix=(a[0]-b[0])%M;iy=(a[1]-b[1])%M
            return g0[ix,iy]*I+gx[ix,iy]*X+gy[ix,iy]*Z
        def block(a,b):return np.block([[G(u,v) for v in b] for u in a])
        g=block(a,a)
        def tm(l):
            eta=np.arcsinh(om); L=2*l+1
            b=np.exp(-(L-1)*eta)*(1+np.exp(-2*eta))/(1+np.exp(-2*L*eta))
            h=np.exp(-eta)*(-np.expm1(-2*(L-1)*eta))/(2*om*(1+np.exp(-2*L*eta)))
            V=1j*om*h*I4+(1-b)*np.kron(np.array([[0,1j],[-1j,0]])/2,X)
            return np.linalg.solve((I4+V@g),V)
        T1,T2=tm(ell1),tm(ell2)
        for j,(x,y) in enumerate(positions):
            b=[(x,y),(x+1,y)];Q=block(a,b)@T2@block(b,a)@T1
            out[j]-=weight*np.log1p(-np.linalg.eigvals(Q)).real.sum()/np.pi
    return out
if __name__=='__main__':
    for m in (0,.5,1):
        pos=[(2,0),(0,2),(1,1),(3,3)];val=calc(11,pos,24,1,m)
        e0=direct(11,{},m);e1=direct(11,{(0,0):24},m);e2=direct(11,{(0,0):1},m)
        ex=np.array([direct(11,{(0,0):24,p:1},m)-e1-e2+e0 for p in pos]);err=max(abs(val-ex))
        print('M11 mass',m,'positions',pos,'exact',ex,'resolvent',val,'error',err,flush=True);assert err<1e-8
    pos=[(r,0) for r in (8,16,24,32)]+[(0,r) for r in (8,16,24,32)]+[(0,r) for r in (9,17,25,33)]
    v=calc(512,pos,1,1,nquad=200)
    for p,e in zip(pos,v):print('M512',p,'V',f'{e:+.12e}','r^5 V',f'{e*np.hypot(*p)**5:+.7f}',flush=True)
    target=np.array([-9/(16*np.pi),27/(32*np.pi),-45/(32*np.pi)])
    measured=np.array([v[3]*32**5,v[7]*32**5,v[11]*33**5]);print('asymptotic target',target,'measured',measured,flush=True)
    assert np.max(abs(measured/target-1))<.15
    for d,ls in [(2,[1,0]),(2,[1,1]),(3,[1,1,1])]:
        sizes=[1+2*l for l in ls];N=np.prod(sizes);As=[X,Z] if d==2 else [np.kron(Z,I),np.kron(X,I),np.kron(np.array([[0,-1],[1,0]]),np.array([[0,-1],[1,0]]))];s=len(As[0]); H=np.zeros((s*N,s*N),complex);Vs=[]
        for i,a in enumerate(As):
            t=np.roll(np.eye(sizes[i]),1,axis=0);v=np.zeros_like(t);v[0,-1]=1
            def emb(b):
                r=np.ones((1,1))
                for j,n in enumerate(sizes):r=np.kron(r,b if i==j else np.eye(n))
                return r
            H+=np.kron(emb((t-t.T)/(2j)),a);Vs.append(np.kron(emb((v+v.T)/2),a))
        U=np.kron(np.ones((N,1))/np.sqrt(N),np.eye(s));assert np.max(abs(H@U))<1e-13
        slopes=[eigvalsh(U.T@v@U) for v in Vs]
        for i,v in enumerate(slopes):assert np.max(abs(abs(v)-1/sizes[i]))<1e-13
        print('product',sizes,'slopes',[np.max(v) for v in slopes],'external mass slope',1/N,flush=True)
    print('ALL ASSERTIONS PASSED',flush=True)
