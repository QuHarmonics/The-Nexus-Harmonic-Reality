"""Independent native chord rank readout; does NOT import symbolic prediction code.
Every d-chord product expanded over all endpoint selections; every reflection axis included.
"""
from math import comb
from itertools import combinations
from sys import argv
from time import perf_counter

def colex(pos):return sum(comb(p,i+1) for i,p in enumerate(pos))
def exact(n,d):
    k=n//2;pivots={}
    for shift in range(n):
        chords=[((shift+i)%n,(shift+n-1-i)%n) for i in range(k)]
        for S in combinations(chords,d):
            row=0
            for signs in range(1<<d):
                pos=sorted(pair[(signs>>j)&1] for j,pair in enumerate(S))
                row^=1<<colex(pos)
            while row:
                p=row.bit_length()-1
                old=pivots.get(p)
                if old is None:
                    pivots[p]=row;break
                row^=old
    return len(pivots)
if __name__=='__main__':
    n=int(argv[1]) if len(argv)>1 else 21
    max_d=int(argv[2]) if len(argv)>2 else n//2
    ranks=[1]
    for d in range(1,max_d+1):
        start=perf_counter();r=exact(n,d);ranks.append(r)
        print(f'width={n} degree={d} rank={r} seconds={perf_counter()-start:.3f}',flush=True)
    print(f'width={n} rankvector={ranks} subtotal={sum(ranks)}')
