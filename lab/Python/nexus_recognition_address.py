import hashlib
from fractions import Fraction
from math import comb

CONTRACT = '''Native recognition audit. On Z/(2^n), ordered pair (a,b) has translation-invariant signature h=b-a and witness a, returning (a,a+h). Independent translated readers have identical h. The nested signatures h mod 2^j first differ at j=1+v2(delta), delta=h_new-h_old mod 2^n; delta=2^(j-1)(1+2w), 0<=w<2^(n-j). Thus (j,w) exactly addresses each nonzero change; given new h the old h returns by subtraction. A pointer j alone leaves exactly 2^(n-j) possible nonzero deltas. Zero delta has separate code (0,0). For ideal independent uniform Bloom probes with replacement, exact false positive is E[(S/M)^r] where S is occupied count after rK writes, calculated by the occupancy Markov recurrence; the usual power of mean occupancy is a lower bound by Jensen. Way home: exhaustive integer pair/translation/return and fiber counts, exact rational occupancy recurrence against exhaustive small-domain probe sequences. This is a constructed recognition model, not biological evidence.'''
print('SEAL',hashlib.sha256(CONTRACT.encode()).hexdigest())

def encode_change(old,new,n):
    d=(new-old)% (1<<n)
    if not d:return (0,0)
    j=(d&-d).bit_length()
    return j,d>>j

def decode_change(j,w,n):
    if j==0:
        assert w==0
        return 0
    assert 1<=j<=n and 0<=w<1<<(n-j)
    return (1<<(j-1))+(w<<j)

checks=0; translations=0; fibers=0
for n in range(1,11):
    N=1<<n
    counts=[0]*(n+1)
    for delta in range(N):
        j,w=encode_change(0,delta,n)
        assert decode_change(j,w,n)==delta
        counts[j]+=1
        if delta:
            assert all(delta%(1<<k)==0 for k in range(j))
            assert delta%(1<<j)!=0
    assert counts==[1]+[1<<(n-j) for j in range(1,n+1)]
    fibers+=N
    for old in range(N):
        for new in range(N):
            j,w=encode_change(old,new,n)
            assert (new-decode_change(j,w,n))%N==old
            checks+=1
    if n<=6:
        for a in range(N):
            for b in range(N):
                h=(b-a)%N
                assert (a+h)%N==b
                for r in range(N):
                    assert ((b+r)-(a+r))%N==h
                    translations+=1
print('change pair returns',checks,'fiber coordinates',fibers,'translated pair checks',translations)

def occupancy_counts(M,t):
    # counts of ordered sequences of t independent draws producing s occupied bins
    c=[1]+[0]*M
    for _ in range(t):
        d=[0]*(M+1)
        for s,v in enumerate(c):
            d[s]+=s*v
            if s<M:d[s+1]+=(M-s)*v
        c=d
    assert sum(c)==M**t
    return c

def bloom(M,r,K):
    t=r*K;c=occupancy_counts(M,t)
    exact=Fraction(sum(v*s**r for s,v in enumerate(c)),M**(t+r))
    approx=(1-Fraction(M-1,M)**t)**r
    assert exact>=approx
    return exact,approx
from itertools import product
small=0
for M in range(2,5):
    for r in range(1,4):
        for K in range(1,3):
            t=r*K
            c=[0]*(M+1)
            for x in product(range(M),repeat=t):c[len(set(x))]+=1
            assert c==occupancy_counts(M,t)
            bloom(M,r,K);small+=1
print('small occupancy enumerations',small)
for K in (1,5,10,20,40,80):
    a,b=bloom(256,4,K)
    print(f'K={K:2} exact={100*float(a):.8f}% approximation={100*float(b):.8f}%')
print('PASS')
