from math import comb
from collections import Counter
from itertools import product
import numpy as np
from hashlib import sha256
from pathlib import Path
print('seal',sha256(Path(__file__).with_name('rgb_return_contract.txt').read_bytes()).hexdigest())
def count(K,N):
    return sum((-1)**j*comb(3,j)*comb(K-j*N+2,2) for j in range(4) if K>=j*N)
for n in (1,2,3,4,8):
    N=1<<n; M=N-1
    if n<=4:
        states=[((w>>(2*n))&M,(w>>n)&M,w&M) for w in range(N**3)]
        h=Counter(map(sum,states))
        for s in states:
            assert sum(M-x for x in s)==3*M-sum(s)
            for i in range(3):
                for j in range(3):
                    if i!=j and s[i]>0 and s[j]<M:
                        t=list(s); t[i]-=1; t[j]+=1
                        assert sum(t)==sum(s) and t[j]>0 and t[i]<M
                        t[j]-=1;t[i]+=1; assert tuple(t)==s
        hist=np.array([h[k] for k in range(3*M+1)])
    else:
        # Each pair (r,g) contributes one interval of N possible K values.
        rg=np.add.outer(np.arange(N),np.arange(N)).ravel()
        hist=np.cumsum(np.bincount(rg,minlength=3*M+2)-np.bincount(rg+N,minlength=3*M+2))[:-1]
    assert np.array_equal(hist,[count(k,N) for k in range(3*M+1)])
    assert np.array_equal(hist,hist[::-1]);assert sum(hist)==N**3
    if n==1:
        for k in (1,2):
            a=[s for s in states if sum(s)==k]
            assert sum(sum(abs(x-y) for x,y in zip(s,t))==2 for s in a for t in a)//2==3
    print(f'n={n:2d} RGB words={N**3:9d} slices={3*M+1:4d} max slice={max(hist):6d} primary slice K={M}: {hist[M]}')
for n in range(1,13):
    M=(1<<n)-1
    q=np.arange(M+1,dtype=np.int64); weights=1<<np.arange(n,dtype=np.int64)
    bits=(q[:,None]&weights)!=0; inv=((M-q)[:,None]&weights)!=0
    assert np.all(bits!=inv)
    assert np.array_equal(bits@weights,q)
    # The inverse is opposite on every weighted slot, without allocating full waveforms.
    delta=bits[1:].astype(int)-bits[:-1].astype(int)
    assert np.all(delta@weights==1)
    assert np.max(np.count_nonzero(delta,axis=1))==n
    if n==8: print('8-bit 127->128: flips',np.count_nonzero(delta[127]),'off weight',-sum(weights[delta[127]<0]),'on weight',sum(weights[delta[127]>0]),'net',delta[127]@weights)
print('ALL ASSERTIONS PASSED')
