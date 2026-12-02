"""Exact finite-group balance audit. Dean A. Kulik / QuHarmonics Research Group.
ORCID 0009-0003-3128-8828. No full digest inversion or preimage search."""
import hashlib
from collections import Counter
from itertools import product

CONTRACT = ('For g(x)=sigma0(x)-x modulo 2^32, the projection to k low bits '
            'is uniform conditional on the low k input bits whenever the high-input '
            'GF(2) restriction of sigma0 to low k output bits has rank k. '
            'The return on this quotient is affine elimination with its free bits retained. '
            'Two nonbijective functions can have uniform convolution: the Z4 example '
            'g=(0,0,1,1), h=(0,0,2,2) has four pairs per sum. '
            'Exact convolution balance on Z_(2^m) is equivalent to disjoint nontrivial Fourier support, '
            'or at each dyadic character order at least one input histogram having equal opposite halves. '
            'Verify using integer cyclotomic differences on all pairs of maps Z4 -> Z4. '
            'No claim of full 32-bit balance, full-round fiber size or a cheap digest inverse.')
print('SEAL:', hashlib.sha256(CONTRACT.encode()).hexdigest())
MASK=(1<<32)-1
def rotr(x,n): return ((x>>n)|(x<<(32-n)))&MASK
def sig0(x): return rotr(x,7)^rotr(x,18)^(x>>3)
def rank(v):
    piv={}
    for x in v:
        while x:
            i=x.bit_length()-1
            if i in piv: x ^= piv[i]
            else: piv[i]=x; break
    return len(piv)

def restricted(k):
    return [sig0(1<<j)&((1<<k)-1) for j in range(k,32)]

def histogram(f): return [f.count(i) for i in range(len(f))]
def convolve(a,b):
    n=len(a);return [sum(a[i]*b[(j-i)%n] for i in range(n)) for j in range(n)]
def cyclotomic_zero(a,j):
    d=1<<j
    folded=[sum(a[i::d]) for i in range(d)]
    return folded[:d//2]==folded[d//2:]
def spectral_balance(a,b):
    return all(cyclotomic_zero(a,j) or cyclotomic_zero(b,j) for j in range(1,len(a).bit_length()))

def main():
    ranks=[rank(restricted(k)) for k in range(1,33)]
    full=[k for k,r in enumerate(ranks,1) if k==r]
    print('k:rank',list(enumerate(ranks,1)))
    print('Full restricted ranks:',full)
    k=max(full); cols=restricted(k); n=1<<k
    # Direct certificate: the selected high input basis has independent columns.
    piv={}; basis=[]
    for j,v in enumerate(cols,k):
        r=v
        while r:
            p=r.bit_length()-1
            if p in piv:r^=piv[p]
            else:piv[p]=r;basis.append(j);break
    assert len(basis)==k
    print('Independent high bit positions:',basis)
    # Exhaustively verify the linear map of those chosen bits to the low output.
    ys=[0]
    for j in basis: ys += [v^(sig0(1<<j)&(n-1)) for v in ys]
    assert len(ys)==len(set(ys))==n
    # All low input assignments are translations of this image; sample a few explicitly.
    for low in [0,1, n//2, n-1]:
        f=[((sig0(low)^v)-low)&(n-1) for v in ys]
        assert len(set(f))==n
    print(f'Exact quotient basis: {n} distinct outputs; 4 affine shifts verified.')
    a,b=histogram((0,0,1,1)),histogram((0,0,2,2))
    assert convolve(a,b)==[4]*4
    print('Counterexample:',a,b,convolve(a,b))
    maps=list(product(range(4),repeat=4)); hs=[histogram(f) for f in maps]
    count=0; both=0
    for a in hs:
        for b in hs:
            c=convolve(a,b); bal=len(set(c))==1
            assert bal==spectral_balance(a,b)
            count+=1
            both+=bal and a!=[1]*4 and b!=[1]*4
    print('Exact Z4 map pairs:',count,'uniform with both nonbijective:',both)
if __name__=='__main__':main()
