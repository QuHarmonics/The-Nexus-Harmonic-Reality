from fractions import Fraction
from itertools import permutations
from hashlib import sha256
from functools import lru_cache

contract = '''For carry depth j>=1, from k=2^j-1 to k+1, the required independent bit changes have energies -2^i (i=0..j-1) and +2^j in units epsilon. Every serial monotone path has energy range exactly 2^j, minimum peak above initial 1, and minimum maximum excursion outside endpoint interval [0,1] equal to 2^(j-1). With an auxiliary energy receiver initially holding one quantum, energy conserving individual exchanges require receiver capacity at least 2^j and attain it; the reverse restores all occupations. If the input quantum is a separate two-level degree of freedom with change -1, the full resonant increments sum to zero, no proper nonempty subset sums to zero, and the sum of all shortest-order independent-flip perturbation denominators is exactly zero. Way home: exhaustively enumerate serial paths j=1..7, verify the receiver trajectory and its inverse, evaluate the denominator sum independently by subset recurrence and direct permutation sums j=1..5; verify exact integers and rational arithmetic. This is an internal mathematical test, not a physical prediction.'''
# Range claim above: check whether exact for every path? upper jump exactly 2^j, all other steps decrease, extrema around upper except endpoints within? yes endpoints 0,1 always inside [ -s,2^j-s].
# Save contract before evaluating any cases.
open('/mnt/data/carry_barrier_contract.txt','w').write(contract+'\nSHA-256: '+sha256(contract.encode()).hexdigest()+'\n')
print('SEAL',sha256(contract.encode()).hexdigest(),flush=True)

def denom_sum(ds):
    n=len(ds); full=(1<<n)-1
    @lru_cache(None)
    def f(mask):
        if not mask: return Fraction(1)
        s=sum(ds[i] for i in range(n) if mask>>i&1)
        assert s!=0
        return sum((f(mask^(1<<i)) for i in range(n) if mask>>i&1),Fraction(0))/(-s)
    return sum((f(full^(1<<i)) for i in range(n)),Fraction(0))

def direct(ds):
    out=Fraction(0)
    for p in permutations(ds):
        s=0; v=1
        for d in p[:-1]:
            s+=d; v*= -s
        out+=Fraction(1,v)
    return out

from math import factorial
for j in range(1,8):
    N=1<<j; ds=[-(1<<i) for i in range(j)]+[N]
    count=0; peak=N; excursion=N; receiver_cap=N+1; ranges=set(); feasible=0
    for p in permutations(range(j+1)):
        a=[0]
        for i in p:a.append(a[-1]+ds[i])
        assert a[-1]==1
        ranges.add(max(a)-min(a)); peak=min(peak,max(a)); excursion=min(excursion,max(-min(a),max(a)-1))
        bus=[1-e for e in a]
        if min(bus)>=0:
            feasible+=1; receiver_cap=min(receiver_cap,max(bus))
            # Reverse actual exchanges, restores receiver and each bit
            bits=[1]*j+[0]; b=1
            for i in p:
                bits[i]^=1; b-=ds[i]; assert b>=0
            assert bits==[0]*j+[1] and b==0
            for i in reversed(p):bits[i]^=1; b+=ds[i]
            assert bits==[1]*j+[0] and b==1
        count+=1
    assert ranges=={N} and peak==1 and excursion==N//2 and receiver_cap==N and feasible==factorial(j)
    d=ds+[-1]; val=denom_sum(d)
    assert val==0
    if j<=5: assert direct(d)==val
    print(j,N,count,peak,excursion,receiver_cap,feasible,val,flush=True)
print('ALL CHECKS PASSED')
