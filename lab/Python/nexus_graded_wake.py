"""Exact finite-ring audit: graded commutator wake. No hash inversion claim."""
from hashlib import sha256
from itertools import product

CONTRACT = '''For N=2^m and the bare cyclic clock F:a->a+1, a fixed surface write W swaps 0 and 1. The age-a write swaps a and a+1 modulo N. For a suffix V formed from these age writes in ascending age product order, define Q_j(h)=h>>j, K_j(h,k)=[Q_j(h)=Q_j(k)]. For any permutation V, the summed squared Frobenius commutator over all Q_j label projectors is exactly twice the number of h with Q_j(V(h)) != Q_j(h). The nested K_j partition pairs by their first common dyadic block. For suffixes of length <=N-2, contiguous runs [l,r] of enabled ages give cycles l->l+1->...->r+1->l. Their contribution to the crossing count at grade j is B+[B>0], B=floor((r+1)/2^j)-floor(l/2^j). For any shift s the bit-j sign reader disagrees on fraction min(s mod 2^(j+1),2^(j+1)-(s mod 2^(j+1)))/2^j. Way home: reverse the age factors, or reverse each disjoint run cycle; the grade readout alone is not asserted invertible. Verify exhaustive suffixes at N=4,8,16, all grades, and all shifts at N=4..256. These are constructed permutation identities, not physical or SHA readouts.'''
print('SEAL',sha256(CONTRACT.encode()).hexdigest())

def compose(a,b): return tuple(a[i] for i in b)
def swap(N,a):
    p=list(range(N)); b=(a+1)%N; p[a],p[b]=p[b],p[a]; return tuple(p)
def runs(bits):
    l=None
    for a,b in enumerate(bits+(0,),1):
        if b and l is None: l=a
        if not b and l is not None:
            yield l,a-1; l=None

def inv(p):
    q=[0]*len(p)
    for i,v in enumerate(p): q[v]=i
    return tuple(q)

def audit():
    cases=grades=shift_tests=0
    for m in (2,3,4):
        N=1<<m; I=tuple(range(N)); sc=0
        # Every shorter suffix is represented by trailing zeros in a maximal suffix.
        for bits in product((0,1),repeat=N-2):
            V=I
            for a,b in enumerate(bits,1):
                if b: V=compose(V,swap(N,a))
            R=list(runs(bits)); C=list(I)
            for l,r in R:
                for h in range(l,r+1): C[h]=h+1
                C[r+1]=l
            assert tuple(C)==V
            back=I
            for a in range(N-2,0,-1):
                if bits[a-1]: back=compose(back,swap(N,a))
            assert back==inv(V) and compose(V,back)==I
            prev=N
            for j in range(m+1):
                B=[((r+1)>>j)-(l>>j) for l,r in R]
                predicted=sum(b+int(b>0) for b in B)
                count=sum((h>>j)!=(V[h]>>j) for h in I)
                # squared commutator is sum over all h and labels; each mismatch has two terms
                comm=sum((int((V[h]>>j)==a)-int((h>>j)==a))**2 for h in I for a in range(N>>j))
                assert count==predicted and comm==2*count and count<=prev
                prev=count; grades+=1
            cases+=1; sc+=1
        print('N',N,'suffixes',sc)
    for m in range(2,9):
        N=1<<m
        for s in range(N):
            for j in range(m):
                p=1<<(j+1); r=s%p
                actual=sum(((h>>j)&1)!=((((h+s)%N)>>j)&1) for h in range(N))
                assert actual*(1<<j)==N*min(r,p-r)
                shift_tests+=1
    # Verify full age factorization on arbitrary short streams, including wrapping.
    age_cases=0
    for m in (2,3):
        N=1<<m; I=tuple(range(N)); F=tuple((h+1)%N for h in I); W=swap(N,0)
        for bits in product((0,1),repeat=N+2):
            lhs=I
            for x in bits: lhs=compose(compose(F,W if x else I),lhs)
            rhs=I
            for a,x in enumerate(reversed(bits),1):
                if x: rhs=compose(rhs,swap(N,a%N))
            rhs=compose(rhs,tuple((h+len(bits))%N for h in I))
            assert lhs==rhs; age_cases+=1
    print('suffixes',cases,'grade checks',grades,'shift checks',shift_tests,'age factorizations',age_cases)
    # No-wrap examples: one write at age 1; whole run 1..6 in N=8.
    for bits in ((1,0,0,0,0,0),(1,1,1,1,1,1)):
        V=tuple(range(8))
        for a,b in enumerate(bits,1):
            if b: V=compose(V,swap(8,a))
        print('example',bits,'crossing counts',[sum((h>>j)!=(V[h]>>j) for h in range(8)) for j in range(4)])

if __name__=='__main__': audit()
