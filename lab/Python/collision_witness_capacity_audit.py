from itertools import permutations
from collections import Counter
from fractions import Fraction
from math import factorial, log2, ceil
from hashlib import sha256
from pathlib import Path


def forward(p):
    p=list(p); n=len(p); bits=[]
    for i in range(n):
        b=int(p[i]==i); bits.append(b)
        if b:
            before={j for j in range(n) if p[j]==j}
            j=(i+1)%n; p[i],p[j]=p[j],p[i]
            after={j for j in range(n) if p[j]==j}
            assert after < before and i not in after
    assert all(i!=x for i,x in enumerate(p))
    return tuple(p),tuple(bits)


def inverse(q,bits):
    p=list(q); n=len(p)
    for i in reversed(range(n)):
        if bits[i]:
            j=(i+1)%n
            assert p[j]==i
            p[i],p[j]=p[j],p[i]
        else: assert p[i]!=i
    return tuple(p)


def fib(n):
    a,b=0,1
    for _ in range(n): a,b=b,a+b
    return a


def branches(q):
    n=len(q); assert n>=3
    e=[q[(i+1)%n]==i for i in range(n)]
    yield 0,e[:-1]
    if e[-1] and q[-1]!=0:
        yield 1,e[:-2]+[False]


def counts(e):
    c=[1]
    for i,on in enumerate(e): c.append(c[-1]+(c[-2] if i else 1)*int(on))
    return c


def count(q): return sum(counts(e)[-1] for _,e in branches(q))


def rank(q,bits):
    r=0
    for last,e in branches(q):
        c=counts(e)
        if bits[-1]!=last: r+=c[-1]; continue
        i=len(e)-1
        while i>=0:
            if bits[i]:
                assert e[i]; r+=c[i]; i-=2
            else: i-=1
        return r
    raise ValueError('no branch')


def unrank(q,r):
    for last,e in branches(q):
        c=counts(e)
        if r>=c[-1]: r-=c[-1]; continue
        bits=[0]*len(q); bits[-1]=last; i=len(e)-1
        while i>=0:
            if r>=c[i]:
                assert e[i]; bits[i]=1; r-=c[i]; i-=2
            else: i-=1
        assert r==0
        return tuple(bits)
    raise ValueError('invalid rank')


def mean_pred(n):
    return sum((Fraction((-1)**k*factorial(n-k),factorial(n)) for k in range(n)),Fraction(0))


def main():
    print('SEAL',sha256(Path(__file__).with_name('collision_witness_capacity_contract.txt').read_bytes()).hexdigest())
    print('N inputs outputs maxfiber maxevents mean_events exact_mean entropy_bits H(tape) fixed_width histogram(fiber:outputs)')
    for n in range(2,9):
        fibers=Counter(); events=Counter(); tapes=Counter(); seen=set()
        for p in permutations(range(n)):
            q,b=forward(p); assert inverse(q,b)==p
            assert not any(x*y for x,y in zip(b,b[1:])); assert sum(b)<=ceil(n/2)
            fibers[q]+=1; events[sum(b)]+=1; tapes[b]+=1
            if n>=3:
                r=rank(q,b); assert unrank(q,r)==b
                assert (q,r) not in seen; seen.add((q,r))
        h=Counter(fibers.values()); total=factorial(n)
        avg=Fraction(sum(k*v for k,v in events.items()),total)
        assert avg==mean_pred(n)
        maxfiber=max(fibers.values()); assert maxfiber==(fib(n+2) if n>=3 else 2)
        if n>=3:
            assert all(count(q)==v for q,v in fibers.items())
            assert fibers[tuple((i-1)%n for i in range(n))]==maxfiber
        ent=sum(v*k*log2(k) for k,v in h.items())/total
        tapeent=-sum(v/total*log2(v/total) for v in tapes.values())
        print(n,total,len(fibers),maxfiber,max(events),f'{float(avg):.9f}',str(avg),f'{ent:.9f}',f'{tapeent:.9f}',ceil(log2(maxfiber)),dict(sorted(h.items())))
    print('Predecessor output independent inverse enumeration:')
    for n in range(3,19):
        q=tuple((i-1)%n for i in range(n)); m=count(q); assert m==fib(n+2)
        recovered=set()
        for r in range(m):
            b=unrank(q,r); p=inverse(q,b); assert forward(p)==(q,b); recovered.add(p)
        assert len(recovered)==m
        print(n,m,ceil(n/2),ceil(log2(m)))
    print('Large N predictions (formula, not enumeration):')
    for n in [16,32,64,128,256]: print(n,fib(n+2),ceil(n/2),ceil(log2(fib(n+2))),float(mean_pred(n)))
    print('ALL ASSERTIONS PASSED')

if __name__=='__main__': main()
