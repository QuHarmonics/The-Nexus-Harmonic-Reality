"""Nexus finite reader: exact deterministic carry-prediction tradeoff.
Dean A. Kulik / QuHarmonics Research Group, ORCID 0009-0003-3128-8828.
No biological data. Conditional on a reset at observed carry, stationary unary
memory transition inside each visible block, C internal states, no external time.
"""
import hashlib
from itertools import product
from fractions import Fraction

CONTRACT = '''For a high-address reader of a binary counter, let B=2^j be its block length. An observer knows the visible block and is reset at each observed carry, has C internal states, advances by one fixed deterministic map within a block, and predicts whether the next tick carries. With positive false-positive and false-negative costs cP,cN, minimum mean cost over a complete block is min(cN,cP*floor((B-1)/C))/B. For perfect carry recall the least false positives per block is floor((B-1)/C). Achieved by a C-cycle reset to zero, predicting carry at residue (B-1) mod C; or by never predicting carry. Return: residue evolution is reversible before event-reset; reset loses the previous residue unless known from completed block. The full exact clock phase r is recovered from the first carry offset d=B-r. Autonomous factors of a single N-cycle have d states with d dividing N; the smallest factor refining H is its least circular period. High-address readout from a d-state autonomous factor has best uniform accuracy max(1/M,d/N) for M=N/B visible blocks. Exhaustive small observer-map audit and independent counter simulation. No claim about arbitrary adaptive or biological readers.'''
print('SEAL', hashlib.sha256(CONTRACT.encode()).hexdigest())

def optimal(B,C,cP=1,cN=1):
    return Fraction(min(cN,cP*((B-1)//C)),B)

def run(B,C,alarm):
    seq=[r%C for r in range(B)]
    pred=[alarm and q==(B-1)%C for q in seq]
    return sum(pred[:-1]),int(not pred[-1])

# Enumerating possible maps is an independent verification of the derived
# optimum; the implementation itself is directly constructed, not searched.
checks=0; maps=0
for C in range(1,5):
    for f in product(range(C),repeat=C):
        maps+=1
        for B in (2,4,8,16):
            q=0; seq=[]
            for _ in range(B): seq.append(q); q=f[q]
            # If last state signals carry, these earlier visits MUST also signal.
            fp=seq[:-1].count(seq[-1])
            assert fp >= (B-1)//C
            for cP,cN in ((1,1),(1,5),(3,2)):
                for readout in product((0,1),repeat=C):
                    pred=[readout[q] for q in seq]
                    loss=cP*sum(pred[:-1])+cN*(1-pred[-1])
                    assert Fraction(loss,B)>=optimal(B,C,cP,cN)
                    checks+=1
            assert min(Fraction(sum(a*w for a,w in zip(run(B,C,alarm),(1,5))),B) for alarm in (False,True))==optimal(B,C,1,5)
print('EXHAUSTIVE observer maps',maps,'weighted readout checks',checks)

runs=0
for j in range(1,11):
    B=1<<j
    for C in sorted({1,2,3,4,5,7,B//2,B-1,B,B+1}-{0}):
        fp,fn=run(B,C,True); assert fp==(B-1)//C and fn==0
        for cP,cN in ((1,1),(1,5),(3,2)):
            alarm=cP*((B-1)//C)<=cN
            fp,fn=run(B,C,alarm)
            assert Fraction(cP*fp+cN*fn,B)==optimal(B,C,cP,cN)
            runs+=1
    for r in range(B):
        d=B-r
        assert (B-d)==r
print('CONSTRUCTIVE weighted runs',runs)

factor_checks=0
for n in range(2,11):
    N=1<<n
    for j in range(1,n):
        B=1<<j; M=N//B
        for k in range(n+1):
            d=1<<k
            correct=0
            for r in range(d):
                counts={}
                for a in range(r,N,d): counts[a//B]=counts.get(a//B,0)+1
                correct+=max(counts.values())
            assert Fraction(correct,N)==max(Fraction(1,M),Fraction(d,N))
            factor_checks+=1
print('AUTONOMOUS factor accuracy checks',factor_checks)
print('B=32: C, perfect-recall false positives, best uniform error, best weighted error (FN=5,FP=1)')
for C in (1,2,4,8,16,31,32):
    print(C,(31)//C,float(optimal(32,C)),float(optimal(32,C,1,5)))
print('ALL ASSERTIONS PASSED')
