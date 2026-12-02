"""SHA-256 spine FFT, exact delay/phase relation, standalone stdlib+numpy+matplotlib.
Scans 64 rounds of the standard one-block SHA-256 computation for b'abc'.
Uses the 8-word spine conjugacy Pi(S) from NEXUS audit (same formula, independently executable).
Verifies the seven unmodified shifts as spectral phase relations plus one endpoint impulse.
"""
from __future__ import annotations
import struct, hashlib, json
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
P=Path('/mnt/data')
M=(1<<32)-1
IV=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19]
# SHA-256 round constants (64 official entries).
K=[
0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2]

def rotr(x,k):return ((x>>k)|(x<<(32-k)))&M
S0=lambda x:rotr(x,2)^rotr(x,13)^rotr(x,22)
S1=lambda x:rotr(x,6)^rotr(x,11)^rotr(x,25)
s0=lambda x:rotr(x,7)^rotr(x,18)^(x>>3)
s1=lambda x:rotr(x,17)^rotr(x,19)^(x>>10)
Ch=lambda a,b,c: (a&b)^(~a&c&M)
Mj=lambda a,b,c: (a&b)^(a&c)^(b&c)
T2=lambda a,b,c: (S0(a)+Mj(a,b,c))&M

def schedule(msg):
    data=msg+b'\x80'
    data+=b'\0'*((56-len(data)%64)%64)
    data+=struct.pack('>Q',len(msg)*8)
    assert len(data)==64
    W=list(struct.unpack('>16I',data))
    for t in range(16,64):W.append((W[t-16]+s0(W[t-15])+W[t-7]+s1(W[t-2]))&M)
    return W

def trace(msg):
    W=schedule(msg);s=IV.copy();states=[s.copy()]
    for t in range(64):
        a,b,c,d,e,f,g,h=s
        t1=(h+S1(e)+Ch(e,f,g)+K[t]+W[t])&M
        t2=T2(a,b,c)
        s=[(t1+t2)&M,a,b,c,(d+t1)&M,e,f,g]
        states.append(s)
    digest=b''.join(struct.pack('>I',(s[i]+IV[i])&M) for i in range(8)).hex()
    assert digest==hashlib.sha256(msg).hexdigest(), 'SHA reference mismatch'
    return W,states,digest

def pi(s):
    window=list(s[:4])
    for j in range(4):
        a,am1,am2,am3=window[j:j+4]
        window.append((s[4+j]-a+T2(am1,am2,am3))&M)
    return window

def experiment(msg):
    _,states,dig=trace(msg)
    A=np.asarray([pi(s) for s in states],dtype=np.int64) # (65,8)
    # Seven lanes are shifted, for all 64 actual transitions.
    shifts=int(np.count_nonzero(A[1:,1:]!=A[:-1,:-1]));assert shifts==0,shifts
    X=A[:64].T/(1<<32)  # eight real time streams; 64 columns each
    FFT=np.fft.fft(X,axis=1)
    k=np.arange(64)
    phase=np.exp(-2j*np.pi*k/64)
    boundary=X[1:,0]-X[:-1,-1]
    FFT_errors=FFT[1:]-phase*FFT[:-1]-boundary[:,None]
    maxerr=float(np.max(np.abs(FFT_errors)))
    assert maxerr<2e-13,maxerr
    # Undo phase (and finite-window boundary) for all 8 spectra, yielding identical spectrum.
    recovered=[]
    for j in range(8):
        if j==0: recovered.append(FFT[0]);continue
        correction=sum(boundary[r-1]*np.exp(-2j*np.pi*k*(j-r)/64) for r in range(1,j+1))
        recovered.append((FFT[j]-correction)*np.exp(+2j*np.pi*k*j/64))
    recovered=np.asarray(recovered)
    collapse=float(np.max(np.abs(recovered-FFT[0])))
    assert collapse<1e-12,collapse
    return {'message':msg.decode('latin1'),'digest':dig,'exact_shift_mismatches':shifts,
            'spectral_delay_identity_max_error':maxerr,'corrected_dephased_collapse_max_error':collapse,
            'boundary_impulses_normalized':boundary.tolist()},X,FFT,recovered

if __name__=='__main__':
    result,X,FFT,recovered=experiment(b'abc')
    print(json.dumps(result,indent=2))
    # Validate on 20 deterministic random 32-byte messages.
    import random
    rng=random.Random(20261107)
    tests=[]
    for i in range(20):
        z=bytes(rng.getrandbits(8) for _ in range(32))
        res,_,_,_=experiment(z)
        tests.append((res['spectral_delay_identity_max_error'],res['corrected_dephased_collapse_max_error']))
    result['random_blocks_tested']=len(tests)
    result['random_blocks_max_identity_error']=max(x for x,_ in tests)
    result['random_blocks_max_collapse_error']=max(x for _,x in tests)
    (P/'sha_spine_fft_results.json').write_text(json.dumps(result,indent=2))
    f,axs=plt.subplots(2,1,figsize=(11,7),layout='constrained')
    axs[0].plot(np.arange(64),X[0],label='spine lane 0 (new write)');axs[0].plot(np.arange(64),X[7],label='spine lane 7 (lagged)',alpha=.7)
    axs[0].set(title='SHA-256 abc: 64-round spine waves',xlabel='Round t',ylabel='Unsigned word / 2^32');axs[0].legend()
    for j in [0,1,3,7]:axs[1].plot(np.arange(1,33),np.abs(recovered[j,1:33]),label=f'corrected & dephased lane {j}',alpha=.8)
    axs[1].set(title='Seven shifted lanes collapse to the same frequency spectrum after phase/boundary correction',xlabel='Frequency bin k',ylabel='FFT amplitude');axs[1].legend()
    f.savefig(P/'sha_spine_fft_collapse.png',dpi=160)
