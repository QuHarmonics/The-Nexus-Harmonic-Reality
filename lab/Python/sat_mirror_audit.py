from itertools import product, combinations
from hashlib import sha256
from pathlib import Path
import random
print('SEAL',sha256(Path(__file__).with_name('sat_mirror_contract.txt').read_bytes()).hexdigest(),flush=True)
def ring(n):
    F=[]
    for i in range(n):
        a,b,z=i+1,(i+1)%n+1,(i+2)%n+1
        for A in [(-a,b),(a,-b)]:
            for s in [z,-z]: F.append(frozenset((*A,s)))
    for u,v in product([1,-1],repeat=2):F.append(frozenset((1,2*u,3*v)))
    return F
def sat(C,x):return any(x[abs(l)-1]==(l>0) for l in C)
def energy(F,x):return sum(not sat(C,x) for C in F)
def random3(n,seed):
    rng=random.Random(seed); F=set()
    while len(F)<4*n:
        F.add(frozenset(v*rng.choice((-1,1)) for v in rng.sample(range(1,n+1),3)))
    return F
def simplify(F):
    # Exact absorption, only using constraints, never assignments. Check subset via small-clause index.
    if frozenset() in F:return {frozenset()}
    out=set(); bylit={}
    for C in sorted(F,key=lambda c:(len(c),tuple(sorted(c)))):
        if any(D<=C for l in C for D in bylit.get(l,())):continue
        out.add(C)
        for l in C:bylit.setdefault(l,[]).append(C)
    return out
def reduce_pairs(F):
    # (A or z) AND (A or not z) = A. Simultaneous contraction, not a trial assignment.
    work=0
    while True:
        add=set(); remove=set()
        for C in F:
            for l in C:
                A=C-{l}; D=A|{-l}
                work+=1
                if D in F:add.add(A);remove.update((C,D))
        if not add:return F,work
        F=simplify((F-remove)|add)
def compile(F,n,check=False,cap=2000000):
    F=set(F); records=[]; pairs=0; peak=len(F); retained=0; errors=0; audits=0
    for v in range(1,n+1):
        if frozenset() in F:break
        P=[C-{v} for C in F if v in C]; M=[C-{-v} for C in F if -v in C]
        rest={C for C in F if v not in C and -v not in C}
        pairs+=len(P)*len(M)
        if pairs>cap:return None,(pairs,peak,retained,audits,errors),'OPEN cap'
        records.append((v,P,M));retained+=sum(len(C)+1 for C in P+M)
        for A in P:
            for B in M:
                C=A|B
                if not any(-l in C for l in C):rest.add(C)
        peak=max(peak,len(rest)); R=simplify(rest)
        if check:
            for tail in product([0,1],repeat=n-v):
                x=[0]*v+list(tail); actual=not energy(R,x)
                possible=False
                for bit in (0,1):
                    x[v-1]=bit;possible|=not energy(F,x)
                errors+=actual!=possible;audits+=1
        F=R
    if frozenset() in F:return None,(pairs,peak,retained,audits,errors),'UNSAT'
    x=[0]*n
    for v,P,M in reversed(records):
        need1=any(not sat(A,x) for A in P);need0=any(not sat(B,x) for B in M)
        assert not (need1 and need0)
        x[v-1]=int(need1)
    return x,(pairs,peak,retained,audits,errors),'SAT'
for n in [3,4,5,6,8,10]:
    F=ring(n); zero=[0]*n; E=energy(F,zero); neighbors=[energy(F,[int(i==j) for i in range(n)]) for j in range(n)]
    sols=0
    for x in product([0,1],repeat=n):
        assert energy(F,x)==sum(x[i]!=x[(i+1)%n] for i in range(n))+1-x[0]
        sols+=energy(F,x)==0
    assert E==1 and min(neighbors)==2 and sols==1
    x,stats,status=compile(F,n,True);assert x==[1]*n and stats[-1]==0
    print('ring exact',n,'assignments',2**n,'local',E,min(neighbors),'projection',stats,flush=True)
for n in [8,16,32,64,128]:
    F=ring(n); R,w=reduce_pairs(set(F));x,stats,status=compile(R,n)
    assert x==[1]*n and not energy(F,x)
    print('ring compiled',n,len(F),len(R),'pair contraction reads',w,'elimination',stats,flush=True)
for n in [8,10,12,16,20]:
    for seed in [19,23] if n<=10 else [19]:
        F=random3(n,seed);x,stats,status=compile(F,n,n<=10)
        assert stats[-1]==0
        if status=='SAT':assert not energy(F,x)
        if n<=10:assert (status=='SAT')==any(not energy(F,a) for a in product([0,1],repeat=n))
        print('random',n,seed,len(F),status,stats,flush=True)
