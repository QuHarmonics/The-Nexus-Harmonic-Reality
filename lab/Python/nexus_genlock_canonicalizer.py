"""NEXUS: native Genlock canonicalizer and clock-derived error witness.
Dean A. Kulik | QuHarmonics Research Group | ORCID 0009-0003-3128-8828
Independent mathematical audit; no biological or sensory dataset.
"""
import hashlib
from itertools import combinations
from math import gcd
from functools import reduce

CONTRACT = '''For a cyclic address event (a,b), the common translation quotient is d=b-a mod N, with inverse (a,d)->(a,a+d). If a sensor reports y=d+e, e in E, a universally exact canonical label must factor through d mod gcd(N, all e-e0). The canonical read is (y-e0) mod gcd; an allowed adjacent error collapses every guaranteed distinction. For the Johnson clock tau on n-bit words and fixed bit-0 port, the t-th sample is the input bit at (-t mod n) XOR the known sample of tau^t(0). A length L observation code has minimum Hamming distance floor(L/n). Therefore n(t+1) samples are necessary and sufficient for guaranteed detection of t bit errors, and n(2t+1) samples are necessary and sufficient for unique correction of t errors. Direct normalized per-coordinate majority at the correction horizon returns the original word, and XOR with its regenerated tape returns the exact error witness. Way home: compare explicit native clock tapes against direct formula, exact pairwise minimum distances, exhaustive bounded errors and translation returns; verify subgroup fibers using overlapping observation sets. The parameter t in horizon formulas denotes error budget, not clock tick.'''
print('SEAL:', hashlib.sha256(CONTRACT.encode()).hexdigest(), flush=True)

def tau(w,n): return ((w<<1)&((1<<n)-1)) | (1^(w>>(n-1)))
def tape(w,n,L):
    out=0
    for k in range(L):
        out |= (w&1)<<k
        w=tau(w,n)
    return out

def read_word(w,n,L):
    # tau^k(0) has period 2n; the first n samples are 0,1,...,1.
    return sum((((w>>((-k)%n))&1)^int(1<=k%(2*n)<=n))<<k for k in range(L))

def decode(y,n,L):
    z=y^read_word(0,n,L)
    w=0
    for i in range(n):
        samples=[(z>>k)&1 for k in range((-i)%n,L,n)]
        s=sum(samples)
        if s*2==len(samples): raise ValueError('ambiguous coordinate')
        w |= int(s*2>len(samples))<<i
    error=y^read_word(w,n,L)
    return w,error

# Canonicalizer from error ambiguity, with no fitting or candidate choice.
# Reference component check is independent of direct gcd formula.
class DSU:
    def __init__(self,N): self.p=list(range(N))
    def find(self,x):
        while self.p[x]!=x:
            self.p[x]=self.p[self.p[x]]; x=self.p[x]
        return x
    def union(self,x,y): self.p[self.find(x)]=self.find(y)

translation=0; groupchecks=0
for n in range(1,9):
    N=1<<n
    if n<=6:
        for a in range(N):
            for b in range(N):
                d=(b-a)%N
                assert (a+d)%N==b
                for r in range(N):
                    assert ((b+r)%N-(a+r)%N)%N==d
                    translation+=1
    for E in [(0,), (0,1),(-1,1), (0,2),(1,5),(0,4,12),(0,8,16),(-2,-1,0,1,2)]:
        e0=E[0]; g=reduce(gcd,(e-e0 for e in E),N)
        ds=DSU(N)
        for y in range(N):
            xs=[(y-e)%N for e in E]
            for x in xs[1:]: ds.union(xs[0],x)
        for a in range(N):
            for e in E: assert ((a+e)%N-e0)%g==a%g
            for b in range(N):
                assert (ds.find(a)==ds.find(b))==(a%g==b%g)
                groupchecks+=1
print('translation checks:',translation,'ambiguity component checks:',groupchecks,flush=True)

formchecks=0; distchecks=0; corrections=0; detchecks=0; lower=0
for n in range(1,9):
    N=1<<n
    for L in range(1,5*n+1):
        for w in range(N):
            assert tape(w,n,L)==read_word(w,n,L)
            formchecks+=1
        # Differences are linear after removing the common clock mask.
        dmin=min((tape(0,n,L)^tape(w,n,L)).bit_count() for w in range(1,N))
        assert dmin==L//n
        distchecks+=N-1
    for t in (1,2):
        L=n*(2*t+1)
        # Tight lower witness from one coordinate visited only 2t times.
        short=L-1
        i=(-(short%n))%n
        a=tape(0,n,short); b=tape(1<<i,n,short); d=a^b
        assert d.bit_count()==2*t
        loc=[k for k in range(short) if (d>>k)&1]
        ambiguous=a^sum(1<<k for k in loc[:t])
        assert (ambiguous^a).bit_count()==(ambiguous^b).bit_count()==t
        lower+=1
        # At detection horizon, bounded nonzero errors cannot be another codeword.
        Ld=n*(t+1); valid={tape(w,n,Ld) for w in range(N)}
        for w in range(N):
            clean=tape(w,n,Ld)
            for r in range(1,t+1):
                for inds in combinations(range(Ld),r):
                    assert clean^sum(1<<k for k in inds) not in valid
                    detchecks+=1
        # Direct majority plus exact error witness, no word search.
        for w in range(N):
            clean=tape(w,n,L)
            for r in range(t+1):
                for inds in combinations(range(L),r):
                    error=sum(1<<k for k in inds); y=clean^error
                    got,receipt=decode(y,n,L)
                    assert got==w and receipt==error and tape(got,n,L)^receipt==y
                    corrections+=1
    print(f'n={n}: no-error samples={n}, one-error detect={2*n}, correct={3*n}; two-error detect={3*n}, correct={5*n}',flush=True)
print('clock formula checks:',formchecks,'distance checks:',distchecks)
print('bounded error detection:',detchecks,'correction & inverse witness:',corrections,'sharp lower witnesses:',lower)
print('ALL ASSERTIONS PASSED')

INTEGRATION = '''On the native seam-exchanged R_8, the relative address of an ordered pair is invariant under independent common translations. Two readers each receive a Johnson tape of that relative address, corrupted in two sample positions. At 40 samples each reader directly decodes the same relative signature and SHA-256 of its one-byte encoding. A common step on both endpoints preserves that certificate. A single additional step of the second endpoint changes the signature and is detected in all 256 cases. Way home: decode both corrupted tapes, compare exact relative addresses, and hash only the canonical byte; regenerate the tapes with their error witnesses. This is a constructed finite sensor channel, not evidence of natural SHA.'''
print('INTEGRATION SEAL:',hashlib.sha256(INTEGRATION.encode()).hexdigest(),flush=True)
import random
rng=random.Random(20261202)
n=8; N=1<<n; L=5*n
rev=lambda w:int(f'{w:08b}'[::-1],2)
def face(w):
    r=rev(w); return w^(N-1) if r==w else r
reps=[w for w in range(N) if w<face(w)]
ring=reps+[face(w) for w in reversed(reps)]
ring[N//2-1],ring[N//2]=ring[N//2],ring[N//2-1]
addr={w:i for i,w in enumerate(ring)}
def observed(a,b,offset):
    u=ring[(a+offset)%N]; v=ring[(b+offset)%N]
    d=(addr[v]-addr[u])%N
    clean=tape(d,n,L); e=sum(1<<k for k in rng.sample(range(L),2)); y=clean^e
    got,receipt=decode(y,n,L)
    assert got==d and tape(got,n,L)^receipt==y
    return got,hashlib.sha256(bytes([got])).digest()
for d in range(N):
    a=rng.randrange(N); b=(a+d)%N
    off_a=rng.randrange(N); off_b=(off_a+rng.randrange(1,N))%N
    hA=observed(a,b,off_a); hB=observed(a,b,off_b)
    assert hA==hB and hA[0]==d
    assert observed(a+1,b+1,off_b)==hA
    new=observed(a+1,b+2,off_b)
    assert new[0]==(d+1)%N and new[1]!=hA[1]
print('integrated independent-reader locks: 256/256; common-step locks: 256/256; perturbations detected: 256/256')
