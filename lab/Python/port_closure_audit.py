import numpy as np
from scipy.linalg import expm
from collections import defaultdict,Counter
from itertools import product
from pathlib import Path
from hashlib import sha256
print('SEAL',sha256(Path(__file__).with_name('port_closure_contract.txt').read_bytes()).hexdigest(),flush=True)
def edge(m,a,b,string=False):
    E=np.zeros((1<<m,1<<m))
    mask=sum(1<<k for k in range(min(a,b)+1,max(a,b)))
    for x in range(1<<m):
        if x>>a&1 and not x>>b&1: E[x^(1<<a)^(1<<b),x]=(-1)**((x&mask).bit_count()) if string else 1
    return E
def rank_lie(gs):
    basis=[];queue=[]
    def add(x):
        for _ in range(2):
            for b in basis:x=x-np.vdot(b,x).real*b
        norm=np.linalg.norm(x)
        if norm>1e-9:basis.append(x/norm);queue.append(x/norm)
    for g in gs:add(g)
    while queue:
        a=queue.pop()
        for b in gs:add(a@b-b@a)
    return len(basis)
for m in (3,4,5):
    es=[edge(m,i,i+1) for i in range(m-1)];E=es[0]
    for e in es[1:]:E=e@E-E@e
    assert np.array_equal(E,edge(m,0,m-1,True))
    x=np.eye(1<<m)[:,1]; y=x.copy()
    for e in es:y=e@y
    y=E.T@y;assert np.array_equal(x,y)
    x=np.eye(1<<m)[:,(1<<(m-1))-1];y=x.copy()
    for e in es[::-1]:y=e@y
    y=E.T@y;assert np.array_equal(y,(-1)**(m-2)*x)
    print('PORT',m,'particle +1 vacancy',(-1)**(m-2),flush=True)
    if m==3:
        R=expm(np.pi/2*(es[1]-es[1].T)); A=es[0]+es[0].T
        print('quarter residual',np.max(abs(R@A@R.T-E-E.T)))
        gs=[g for e in es for g in (e-e.T,1j*(e+e.T))];bare=edge(m,0,2)
        print('Lie ranks',rank_lie(gs),rank_lie(gs+[bare-bare.T,1j*(bare+bare.T)]))
        # arbitrary deterministic phases, compare determinant identity and exchange coefficient
        for alpha,beta,p0,p1 in [(0,np.pi,0,0),(.3,.7,.2,1.1),(0,0,0,0),(-np.pi/2,-np.pi/2,0,0)]:
            V=np.zeros((4,4),complex);V[0,0]=np.exp(1j*p0);V[3,3]=np.exp(1j*p1);V[2,1]=np.exp(1j*alpha);V[1,2]=np.exp(1j*beta)
            U=np.kron(V,np.eye(2));M=U@es[0]@U.conj().T
            ratio=M[6,3]/M[4,1];rhs=-np.linalg.det(V[np.ix_([0,3],[0,3])])/np.linalg.det(V[np.ix_([1,2],[1,2])]);assert abs(ratio-rhs)<1e-12
# full hardware. state tuple bA,cA,bB,cB,bC,cC,d

def moves(s,n,T):
    for o in (0,2,4):
        b,c=s[o:o+2]
        for i in range(n-1):
            if (b>>i&1,c>>i&1,c>>(i+1)&1) in ((1,1,0),(0,0,1)):
                z=list(s);z[o]^=1<<i;z[o+1]^=3<<i;yield tuple(z),1
        for i in range(n):
            v,w=b>>i&1,c>>i&1
            if (v,w)==(1,0) and s[6]>0 or (v,w)==(0,1) and s[6]<T:
                z=list(s);z[o]^=1<<i;z[o+1]^=1<<i;z[6]+=w-v;yield tuple(z),1
    for a,b in ((1,3),(3,5),(5,1)):
        if (s[a]^s[b])&1:
            z=list(s);z[a]^=1;z[b]^=1;yield tuple(z),(-1 if a==5 and s[3]&1 else 1)
def check_loop(s,n,T,ops):
    sign=1;x=s;hist=[]
    for flips,dd in ops:
        y=list(x)
        for i in flips:y[i]^=1
        y[6]+=dd;y=tuple(y);w=dict(moves(x,n,T))[y];hist.append((x,y,w));sign*=w;x=y
    assert x==s
    for a,b,w in hist[::-1]:assert x==b and dict(moves(x,n,T))[a]==w;x=a;sign*=w
    assert sign==1
    return np.prod([w for a,b,w in hist])
for n in range(1,5):
    N=1<<n; old=set();new=set()
    for T in (1,2):
        buses=[c for c in product(range(N),repeat=3) if sum(x.bit_count() for x in c)<=T]
        remaining={(a,x,b,y,c,z,T-x.bit_count()-y.bit_count()-z.bit_count()) for x,y,z in buses for a,b,c in product(range(N),repeat=3)}
        total=len(remaining);stranded=set();counts=Counter();rs=Counter();components=Counter();bad=Counter()
        while remaining:
            s=remaining.pop();stack=[s];comp={s};rest=False;K=sum(s[:6])
            while stack:
                x=stack.pop();rest|=x[6]==T
                for y,w in moves(x,n,T):
                    assert sum(y[:6])==K and y[6]+sum(y[i].bit_count() for i in (1,3,5))==T
                    if y in remaining:remaining.remove(y);comp.add(y);stack.append(y)
                    else:assert y in comp
            counts[K]+=1;components[len(comp)]+=1
            if rest:rs[K]+=1
            else:stranded.update(comp);bad[K]+=len(comp)
        assert max(rs.values())==1 and len(rs)==3*(N-1)+1
        print('HARDWARE',n,T,'all',total,'stranded',len(stranded),'components',sum(counts.values()),'rest sectors',len(rs),'stranded component sizes',sorted((k,v) for k,v in components.items() if k==1),flush=True)
        if T==1:old=stranded
        else:
            mapped={s[:6]+(s[6]+1,) for s in old};print('RECONNECTED',n,len(mapped-stranded), 'of',len(mapped),'new stranded',len(stranded-mapped), 'old within capacity',sum(sum(x[:6])<=3*(N-1) for x in mapped),'remaining within capacity',sum(sum(x[:6])<=3*(N-1) for x in mapped&stranded),'all stranded within capacity',sum(sum(x[:6])<=3*(N-1) for x in stranded),flush=True)
        # no arbitrary cut: all resting odd A / B etc
        loops=0
        for a,b,c in product(range(N),repeat=3):
            if not a&1:continue
            s=(a,0,b,0,c,0,T)
            if T==1:
                ops=[((0,1),-1),((1,3),0),((3,5),0),((5,1),0),((0,1),1)];assert check_loop(s,n,T,ops)==1;loops+=1
            elif b&1:
                ops=[((0,1),-1),((2,3),-1),((3,5),0),((1,3),0),((5,1),0),((2,3),1),((0,1),1)];assert check_loop(s,n,T,ops)==-1;loops+=1
        print('LOOPS',n,T,loops,flush=True)
