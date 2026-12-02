from pathlib import Path
from hashlib import sha256
from itertools import product
print('SEAL',sha256(Path(__file__).with_name('spare_return_contract.txt').read_bytes()).hexdigest(),flush=True)
def moves(s,n):
    for o in (0,2,4):
        b,c=s[o:o+2]
        for i in range(n-1):
            if (b>>i&1,c>>i&1,c>>(i+1)&1) in ((1,1,0),(0,0,1)):
                z=list(s);z[o]^=1<<i;z[o+1]^=3<<i;yield tuple(z),1
        for i in range(n):
            v,w=b>>i&1,c>>i&1
            if (v,w)==(1,0) and s[6]>0 or (v,w)==(0,1) and s[6]<2:
                z=list(s);z[o]^=1<<i;z[o+1]^=1<<i;z[6]+=w-v;yield tuple(z),1
    for a,b in ((1,3),(3,5),(5,1)):
        if (s[a]^s[b])&1:
            z=list(s);z[a]^=1;z[b]^=1;yield tuple(z),(-1 if a==5 and s[3]&1 else 1)
def route(s,n,o,i):
    N=1<<n;x=s;hist=[];K=sum(s[:6]);phase=1
    def step(flips,dd=0):
        nonlocal x,phase
        z=list(x)
        for p,mask in flips:z[p]^=mask
        z[6]+=dd;z=tuple(z);w=dict(moves(x,n))[z]
        assert sum(z[:6])==K and z[6]+sum(z[p].bit_count() for p in (1,3,5))==2
        hist.append((x,z,w));x=z;phase*=w
    def swap(o,i,unlock):step(((o,1<<i),(o+1,1<<i)),-1 if unlock else 1)
    def fuse(o,i):step(((o,1<<i),(o+1,3<<i)))
    def receive(o,i):
        while x[o]>>i&1:fuse(o,i);i+=1
        swap(o,i,False)
    def deliver(o):
        r=next(r for r in (0,2,4) if r!=o and x[r]<N-1)
        step(((o+1,1),(r+1,1)));receive(r,0)
    if x[o]+(1<<i)<N:receive(o,i)
    else:
        q=x[o]% (1<<i)
        for _ in range(q):
            j=(x[o]&-x[o]).bit_length()-1;assert j<i
            swap(o,j,True)
            for k in range(j-1,-1,-1):fuse(o,k)
            deliver(o)
        for k in range(i-1,-1,-1):fuse(o,k)
        deliver(o)
    assert x[6]==2 and all(x[p]==0 for p in (1,3,5))
    for a,b,w in hist[::-1]:
        assert x==b and dict(moves(x,n))[a]==w;x=a;phase*=w
    assert x==s and phase==1
    return len(hist)
for n in range(1,5):
    N=1<<n;count=outside=mx=0
    for a,b,c in product(range(N),repeat=3):
        for o,i in product((0,2,4),range(n)):
            s=[a,0,b,0,c,0,1];s[o+1]=1<<i;s=tuple(s)
            if sum(s[:6])>3*(N-1):outside+=1;continue
            mx=max(mx,route(s,n,o,i));count+=1
    print(n,'direct',count,'capacity excess',outside,'max moves',mx,flush=True)
s=(7,6,0,0,0,0,0);assert sum(s[:6])==13 and not list(moves(s,3));print('FROZEN',s, 'K=13, capacity=21, degree=0')
