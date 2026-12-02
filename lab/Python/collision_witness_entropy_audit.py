from collision_witness_capacity_audit import count, mean_pred
from itertools import permutations
from fractions import Fraction
from math import log2
from pathlib import Path
from hashlib import sha256
import numpy as np


def stats(p):
    p=list(p); n=len(p); a=[p[(i+1)%n]==i for i in range(n)]; f=[p[i]==i for i in range(n)]
    w=x=0
    for i in range(n):
        if p[i]==i:
            j=(i+1)%n; w+=1; x+=int(p[j]==(i-1)%n)
            p[i],p[j]=p[j],p[i]
    e=[p[(i+1)%n]==i for i in range(n)]; k=sum(e); j=sum(s and t for s,t in zip(e,e[1:])); af=[s or t for s,t in zip(a,f)]
    assert k==sum(a)+w+x
    assert j<=sum(s and t for s,t in zip(af,af[1:]))+2*x
    h=log2(count(p)); assert k-2*j-e[-1]-1e-12<=h<=k+1e-12
    return [w,x,k,j,int(e[-1]),h]


def main():
    print('SEAL',sha256(Path(__file__).with_name('collision_witness_entropy_contract.txt').read_bytes()).hexdigest())
    print('N samples E[events] E[extras] E[eligible] E[adjacency] E[last] H(input|output)')
    for n in range(3,9):
        sums=np.zeros(6); num=0
        for p in permutations(range(n)): sums+=stats(p); num+=1
        m=sums/num; b=(n+1)/(n*(n-1)); assert m[1]<=b+1e-12 and m[3]<=4/n+2*m[1]+1e-12 and m[4]<=2/n+m[1]+1e-12
        assert abs(m[0]-float(mean_pred(n)))<1e-12
        print(n,num,*[f'{z:.8f}' for z in m])
    rng=np.random.default_rng(162)
    print('Diagnostic samples, not exact expectations:')
    for n in [16,32,64,128,256,1024]:
        num=4000; sums=np.zeros(6)
        for _ in range(num): sums+=stats(rng.permutation(n))
        print(n,num,*[f'{z:.8f}' for z in sums/num])
    print('ALL ASSERTIONS PASSED')
if __name__=='__main__':main()
