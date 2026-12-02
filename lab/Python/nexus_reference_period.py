"""Nexus reference compatibility and epoch ambiguity. Dean A. Kulik, QuHarmonics Research Group, ORCID 0009-0003-3128-8828.
Retrospective mathematical audit; no external data. All periods are tick counts, not calibrated physical times.
"""
from hashlib import sha256
from math import gcd,lcm
from collections import Counter
from random import Random
CONTRACT='''For a finite permutation U and a reference period P, the invariant of a co-sampled pair (U^t x,t mod P) is the U^P orbit of U^(-p) y, p=t mod P. On a U cycle of length d, it contains d/gcd(d,P) possible original states. Full original-state recovery on all cycles requires ord(U) dividing P. Parallel zero-seeded Johnson clocks of widths n_i yield reference period lcm(2*n_i) and phase residues can be merged by generalized CRT. A reference for arbitrary payload U can be constructed by choosing periods containing the prime-power factors of ord(U); for even ord(U) choose widths half of the even prime-power and each odd prime-power itself. Odd ord(U) requires an extra factor 2 for Johnson clocks. Way home: direct finite orbit partitions, exact inverse transport, CRT residues from actual stepped and corrupted single-bit tapes, and a payload-only slip. The prior F4 cycle census is already seen; new checks are retrospective, not external landings.'''
print('SEAL:',sha256(CONTRACT.encode()).hexdigest(),flush=True)
def tau(w,n): return ((w<<1)&((1<<n)-1)) | (1^(w>>(n-1)))
def face(w,n):
    r=int(f'{w:0{n}b}'[::-1],2)
    return w^((1<<n)-1) if r==w else r
def fold(x,n):
    mask=(1<<n)-1; L,R=x>>n,x&mask
    return (R<<n)|(((tau(L,n)+face(R,n))&mask)^tau(R,n))
def cycles(U):
    seen=set(); out=[]
    for x in range(len(U)):
        if x in seen: continue
        c=[]; y=x
        while y not in seen: seen.add(y); c.append(y); y=U[y]
        assert y==x; out.append(c)
    return out
def crt_pair(a,m,b,n):
    g=gcd(m,n)
    if (b-a)%g: raise ValueError('inconsistent clock residues')
    q=n//g
    k=0 if q==1 else ((b-a)//g*pow(m//g,-1,q))%q
    M=lcm(m,n)
    return (a+m*k)%M,M
def tape(w,n,L):
    y=0
    for t in range(L): y|=(w&1)<<t; w=tau(w,n)
    return y
def decode(y,n,L):
    z=y^tape(0,n,L); w=0
    for j in range(n):
        idx=range((-j)%n,L,n); c=sum((z>>t)&1 for t in idx)
        if 2*c==len(idx): raise ValueError('tie')
        w|=int(2*c>len(idx))<<j
    return w
def phase(w,n):
    p=(w.bit_count() if w&1 else -w.bit_count())%(2*n)
    assert refs[n][p]==w
    return p
# Exact general orbit formula, independent direct component traversal.
checks=0
for d in range(1,129):
    for P in range(1,129):
        cs=cycles([(x+P)%d for x in range(d)])
        assert len(cs)==gcd(d,P) and all(len(c)==d//gcd(d,P) for c in cs)
        checks+=1
print('General cycle/period checks:',checks)
U=[fold(x,4) for x in range(256)]; cs=cycles(U); order=lcm(*(len(c) for c in cs)); print('F4 cycle lengths:',sorted(map(len,cs),reverse=True),'order:',order)
# Widths derived from prime powers 4,3,5,17 of order 1020.
widths=(2,3,5,17); periods=[2*n for n in widths]; P=lcm(*periods); assert P==order
print('Widths:',widths,'periods:',periods,'joint period:',P)
print('Single width-4 reference: cycle length -> ambiguity -> state count')
for d,count in sorted(Counter(map(len,cs)).items()): print(d,d//gcd(d,8),d*count)
# A 40-tick window is enough for the original n=8 payload but not width17 with two errors.
e=2; L=max(widths)*(2*e+1); rng=Random(1812026); refs={}
for n in widths:
    a=[0]
    for _ in range(2*n-1): a.append(tau(a[-1],n))
    assert len(set(a))==2*n; refs[n]=a
# For each phase all clocks sampled in parallel, independently corrupted.
for t in range(P):
    a,m=0,1
    for n in widths:
        r=refs[n][t%(2*n)]; clean=tape(r,n,L)
        error=sum(1<<j for j in rng.sample(range(L),e)); y=clean^error
        got=decode(y,n,L); assert got==r and tape(got,n,L)^y==error
        a,m=crt_pair(a,m,phase(got,n),2*n)
    assert (a,m)==(t,P)
print('All joint phases recovered with two errors per reference port:',P,'parallel ticks:',L)
# Actual U execution across every cycle and phase, inverse via orbit address.
returns=0
for c in cs:
    d=len(c); index={x:i for i,x in enumerate(c)}
    for i,x in enumerate(c):
        y=x
        for t in range(P):
            assert c[(index[y]-t)%d]==x
            y=U[y]; returns+=1
        assert y==x
print('Exact state/phase inverse returns:',returns)
# Explicit ambiguity under the single width-4 clock; same reading for every alias.
aliaschecks=0
for c in cs:
    d=len(c)
    for i,x in enumerate(c):
        poss={c[(i-8*k)%d] for k in range(d//gcd(d,8))}
        assert len(poss)==d//gcd(d,8)
        for k in range(d//gcd(d,8)):
            assert c[((i-8*k)+8*k)%d]==x
            aliaschecks+=1
print('Single clock ambiguity witnesses:',aliaschecks)
print('ALL ASSERTIONS PASSED')
