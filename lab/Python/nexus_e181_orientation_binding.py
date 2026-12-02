"""Dean A. Kulik / QuHarmonics Research Group / ORCID 0009-0003-3128-8828.
Entry 181 audit: relative orientation, hidden dilation and direct SHA quotient.
Retrospective audit; not a prediction on physical data.
"""
import hashlib
import numpy as np
from scipy.linalg import expm

CONTRACT = '''For a nonzero Fourier step mode pair on a real ring, S=pH and S_w=-D K_W have squares p^2 E^2 and p^2 sin(epsilon)^2. Their sign projectors are real and resolve relative propagation orientation, not absolute signed energy. For the Hamiltonian projected state, <M>=s abs(p)/E and <D Ghat>=m<M>. For the walk, <M>=s abs(p) cos(theta)/sin(epsilon) and <D Ghat>=-cos(k) tan(theta)<M>. The way home is the complementary projector plus the same operator spectral resolution; no claim of reconstructing an arbitrary seed from one projection. Full orthogonal completion of the reserve embedding conjugates diag(H0,0), so the full trace norm is independent of reserve; its compressed trace norm can vary. The metric Wdot^T Wdot alone does not fix a binding gap. For SHA g=sigma0-x, fixing the low fifteen input bits and any low seventeen output bits determines all seventeen remaining input bits by triangular subtraction and the upper linear rows. Return reads the free low fifteen input bits and the low seventeen output bits. Counting only those 32768 free coordinates at output 4 mod 2^17 reproduces the octave-18 split 16383/16385. No full digest inversion, physical measurement, or autonomous wave dynamics claim.'''
print('SEAL',hashlib.sha256(CONTRACT.encode()).hexdigest(),flush=True)
I2=np.eye(2); I8=np.eye(8); J=np.array([[0.,-1.],[1.,0.]]); Z=np.diag([1.,-1.]); kron=np.kron
JA=kron(kron(J,I2),I2); JB=kron(kron(I2,J),I2); JC=kron(kron(I2,I2),J)
G=JA+JB+JC; M=kron(kron(Z,Z),Z)
P0=-(G@G+I8)/8; PA=-((G-2*JA)@(G-2*JA)+I8)/8
# Real internal bases for each rank-two sector; the sign projector is evaluated
# in the full tensor carrier on a Fourier pair, not by eigenvector search.
N=16; T=np.roll(np.eye(N),1,axis=0); D=(T-T.T)/2; C=(T+T.T)/2
rng=np.random.default_rng(181); maxerr=0.; total=0
for sector,m in [(P0,1.2),(PA,.4)]:
    gh=G@sector/(3 if m>1 else 1)
    # On this sector, gh^2=-sector; M preserves it.
    for ell in range(1,N//2):
        k=2*np.pi*ell/N; p=np.sin(k); c=np.cos(k); E=np.hypot(p,m)
        # T has eigenvalue e^{ik} on exp(-ikx).
        co=np.cos(k*np.arange(N)); si=np.sin(k*np.arange(N)); Qx=(np.outer(co,co)+np.outer(si,si))*2/N
        Q=kron(Qx,sector); Mx=kron(np.eye(N),M); DG=kron(D,gh)
        H=-1j*kron(D,M)+1j*m*kron(np.eye(N),gh)
        S=-kron(D@D,M)+m*DG
        assert np.linalg.norm(Q@(S@S-p*p*E*E*np.eye(N*8))@Q)<1e-10
        # Actual full carrier walk; on sector its clock angle is theta.
        for theta in [.1,.25]:
            W=kron(C,I8)+kron(D,M)
            W=W@kron(np.eye(N),expm(theta*gh))
            KW=(W-W.T)/2; SW=-kron(D,I8)@KW
            se=np.sqrt(1-(c*np.cos(theta))**2)
            assert np.linalg.norm(Q@(SW@SW-p*p*se*se*np.eye(N*8))@Q)<1e-10
            for sg in [-1,1]:
                for op,scale,v,dg in [(S,p*E,sg*p/E,sg*m*p/E),(SW,p*se,sg*p*np.cos(theta)/se,-sg*p*c*np.sin(theta)/se)]:
                    P=(Q+sg*Q@op@Q/scale)/2
                    assert np.linalg.norm(P@P-P)<1e-10 and np.linalg.norm(P-P.T)<1e-10
                    psi=P@rng.normal(size=N*8); psi/=np.linalg.norm(psi)
                    err=max(abs(psi@Mx@psi-v),abs(psi@DG@psi-dg),np.linalg.norm(op@psi-sg*scale*psi))
                    maxerr=max(maxerr,err); total+=1
                    assert err<1e-10
                    if op is S:
                        # In this gapped sector complex conjugation exchanges signed energy.
                        plus=(Q+Q@H@Q/E)/2
                        assert abs(np.vdot(psi,plus@psi)-.5)<1e-10
                        # A real projection plus its complement reconstructs the seed.
                        seed=Q@rng.normal(size=N*8)
                        assert np.linalg.norm(P@seed+(Q-P)@seed-seed)<1e-10
print('Relative orientation projector tests',total,'max residual',maxerr)

# Reserve: the bare doubled carrier is a fixed operator in moving coordinates.
ns=6; T2=np.roll(np.eye(ns),1,axis=0); dd=(T2-T2.T)/2
H0=-1j*kron(dd,M)+.4j*kron(np.eye(ns),G); z=np.zeros_like(H0)
Hbare=np.block([[H0,z],[z,z]]); base=np.abs(np.linalg.eigvalsh(Hbare)).sum(); vals=[]; err=0.
for _ in range(20):
    f=rng.uniform(.15,.85,ns); A=np.diag(np.repeat(np.sqrt(f),8)); B=np.diag(np.repeat(np.sqrt(1-f),8)); U=np.block([[A,B],[B,-A]])
    hc=A@H0@A; hidden=B@H0@B; leak=B@H0@A
    full=U.T@Hbare@U
    err=max(err,np.linalg.norm(full-np.block([[hc,leak.conj().T],[leak,hidden]])),abs(np.abs(np.linalg.eigvalsh(full)).sum()-base))
    vals.append(-.5*np.abs(np.linalg.eigvalsh(hc)).sum())
    assert np.linalg.norm(U.T@U-np.eye(U.shape[0]))<1e-12
    assert np.linalg.norm(A@H0@H0@A-hc@hc-leak.conj().T@leak)<1e-12
assert err<1e-10 and np.ptp(vals)>1e-3
print('Full dilation tests 20; max residual',err,'compressed energy range',min(vals),max(vals),'full energy',-.5*base)

# SHA: triangular route, not candidate enumeration. 15 free input bits + 17 output bits.
MASK=(1<<32)-1; LOW15=(1<<15)-1; LOW17=(1<<17)-1
rot=lambda x,n: ((x>>n)|(x<<(32-n)))&MASK
sig=lambda x: rot(x,7)^rot(x,18)^(x>>3)
def bind(low,g):
    s=(low+g)&LOW15
    bit=lambda x,j:(x>>j)&1
    s15=bit(s,0)^bit(s,4)^bit(low,1)^bit(low,3)^bit(low,11)
    s16=bit(s,1)^bit(s,5)^bit(low,2)^bit(low,4)^bit(low,12)
    s17=s|(s15<<15)|(s16<<16)
    x=(s17-g)&LOW17
    assert x&LOW15==low
    for i in range(10):
        x|=(bit(s,i)^bit(x,i+7)^bit(x,i+3))<<(i+18)
    x|=(bit(s,14)^bit(x,21)^bit(x,0))<<17
    for i in range(10,14):
        x|=(bit(s,i)^bit(x,i+7)^bit(x,i+3))<<(i+18)
    assert (sig(x)-x)&LOW17==g
    return x
for _ in range(4096):
    x=int(rng.integers(0,1<<32,dtype=np.uint64)); g=(sig(x)-x)&LOW17
    assert bind(x&LOW15,g)==x
hist=[0,0]
for low in range(1<<15):
    x=bind(low,4); hist[((sig(x)-x)>>17)&1]+=1
assert hist==[16383,16385],hist
print('SHA direct quotient return: 4096 arbitrary input tests; octave-18 split at residue 4:',hist)
