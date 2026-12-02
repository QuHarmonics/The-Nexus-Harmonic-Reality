"""Centre-growth generator transfer and exact local return audit; standalone."""
from hashlib import sha256
from itertools import combinations, combinations_with_replacement
import numpy as np
CONTRACT = '''For native seam-exchanged rings n>=2, the widened representative prefix is obtained from old prefix ranks by the even and odd centre-block formulas in this script. Insertion coordinates (w,b) intertwine Johnson continuation with old Johnson followed by swapping the new bit and output bit k=floor(n/2). Native step uses lifted prefix rank, reflected sheet and seam, and bitwise rank unranking; inverse uses address decrement. Verify all words of widened rings n=2..9 against independent direct construction. For LEN3 integer M6 from supplied attachment, verify exact depth 6, final determinant -1/16 under T T tau tau T T, and count distinct inverse-policy ancestors, with T priority compared to unrestricted shortest paths. Way home: inverse generators and predecessor policy; report ambiguities, no assertion of fixed tape minimality. Internal audit only.'''
print('SEAL',sha256(CONTRACT.encode()).hexdigest(),flush=True)
def rev(w,n):
    r=0
    for _ in range(n):r=(r<<1)|(w&1);w>>=1
    return r
def face(w,n):
    r=rev(w,n);return r if r!=w else w^((1<<n)-1)
def counts(w,n):
    if w==1<<n:
        p=1<<((n+1)//2);return ((1<<n)-p)//2,p
    if n==0:return 0,0
    if n==1:return 0,w
    m=n-2;N=1<<m;l=w>>(n-1);b=w&1;v=(w>>1)&(N-1);r=rev(v,m)
    L,P=counts(v,m);totP=1<<((m+1)//2);totL=(N-totP)//2
    if l==0:return v+L+b*int(v<r),P+b*int(v==r)
    return N+totL+L,totP+P
def R(w,n):
    L,_=counts(w,n);return L+counts(min(w,1<<(n-1)),n)[1] if n else 0

def grow(w,n,b):
    k=n//2;return ((w>>k)<<(k+1))|(b<<k)|(w&((1<<k)-1))
def shrink(x,n):
    k=n//2;return ((x>>(k+1))<<k)|(x&((1<<k)-1)),(x>>k)&1

def Rnext(x,n):
    if x==1<<(n+1):return 1<<n
    w,b=shrink(x,n);k=n//2;l=w&((1<<k)-1)
    if n%2==0:
        h=w>>k;s=h<<k;B=R(s,n);H=R(s+(1<<k),n)-B
        return 2*B+b*H+R(w,n)-B
    h=w>>(k+1);c=(w>>k)&1;s=h<<(k+1);m=int(h<(1<<(k-1)))
    B=R(s,n);H=(R(s+(1<<(k+1)),n)-B)//2-m
    I=int(l>rev(h,k));L=R(s+l,n)-B-m*I
    e=[m,1,0,m];j=2*c+b
    return 2*B+h-2*min(h,1<<(k-1))+j*H+sum(e[:j])+L+e[j]*I

def address(x,n):
    N=1<<(n+1);m=N//2;f=face(x,n+1);r=min(x,f);j=Rnext(r,n)
    a=j if x==r else N-1-j
    return N-1-a if j==m-1 else a

def unrank(j,n):
    # Select one prefix by rank, never test a candidate continuation.
    lo=0;hi=1<<(n+1)
    while hi-lo>1:
        mid=(lo+hi)//2
        if j<Rnext(mid,n):hi=mid
        else:lo=mid
    return lo

def word(a,n):
    N=1<<(n+1);m=N//2
    if a in (m-1,m):a=N-1-a
    x=unrank(min(a,N-1-a),n)
    return x if a<m else face(x,n+1)
def step(w,b,n,delta=1):return shrink(word((address(grow(w,n,b),n)+delta)%(1<<(n+1)),n),n)
def tau(w,n):return ((w<<1)&((1<<n)-1))|(1^(w>>(n-1)))
def clock(w,b,n):
    k=n//2;v=tau(w,n);c=(v>>k)&1
    return v^((b^c)<<k),c

def direct_ring(n):
    r=[w for w in range(1<<n) if w<face(w,n)];r += [face(w,n) for w in r[::-1]];m=len(r)//2;r[m-1],r[m]=r[m],r[m-1];return r

num=0
for n in range(2,10):
    r=direct_ring(n+1);a={w:i for i,w in enumerate(r)};N=len(r)
    pref=0;blocksT=np.zeros((2,2),int);blocksTau=np.zeros((2,2),int)
    for x in range(N):
        assert Rnext(x,n)==pref;pref+=int(x<face(x,n+1))
        w,b=shrink(x,n);assert address(x,n)==a[x] and word(a[x],n)==x
        v,c=step(w,b,n);assert grow(v,n,c)==r[(a[x]+1)%N] and step(v,c,n,-1)==(w,b)
        v,c2=clock(w,b,n);assert grow(v,n,c2)==tau(x,n+1)
        blocksT[c,b]+=1;blocksTau[c2,b]+=1;num+=1
    assert Rnext(N,n)==pref==N//2
    print('width',n,'->',n+1,'T block counts',blocksT.tolist(),'tau',blocksTau.tolist(),flush=True)
print('All',num,'exact prefix/address/step/clock/return tests passed.',flush=True)
# Exact LEN3 depth and provenance. Audit row construction, not runtime permutation search.
r=direct_ring(3);T=np.empty(8,int);T[r]=np.roll(r,-1);t=np.array([tau(w,3) for w in range(8)]);gs=[T,t]
P=np.array([[(1,0),(0,-1),(-1,0),(0,1)][w.bit_count()%4] for w in range(8)],dtype=np.int64)
Q=P*np.array([(-1)**(w>>2) for w in range(8)])[:,None]
pairs=list(combinations(range(8),2));idx={p:i for i,p in enumerate(pairs)};ij=list(combinations_with_replacement(range(28),2));ijidx={p:i for i,p in enumerate(ij)}
def wedge(V):return np.array([V[i,0]*V[j,1]-V[j,0]*V[i,1] for i,j in pairs],dtype=np.int64)
p,q=wedge(P),wedge(Q);c=np.array([p[i]*q[j]+(p[j]*q[i] if i!=j else 0) for i,j in ij])
def lift(V):
    z=wedge(V);return np.array([z[i]*z[j] for i,j in ij])
def pull(g):
    dest=[idx[tuple(sorted((g[i],g[j])))] for i,j in pairs];sg=[1 if g[i]<g[j] else -1 for i,j in pairs]
    return np.array([ijidx[tuple(sorted((dest[i],dest[j])))] for i,j in ij]),np.array([sg[i]*sg[j] for i,j in ij])
G0=np.outer(c,c);Gs=[G0];acts=[pull(g) for g in gs]
for d in range(8):
    G=Gs[-1];Gs.append(G0+sum(G[np.ix_(ix,ix)]*np.outer(s,s) for ix,s in acts))
def apply(g,V):
    out=np.empty_like(V);out[g]=V;return out
def depth(V):
    y=lift(V)
    return next(d for d,G in enumerate(Gs) if y@G@y>0)
def policy(V):
    d=depth(V);assert d>0
    return 0 if depth(apply(T,V))==d-1 else 1
def plane_key(V):
    # all frames in this audit have V^T V=4I; projector proportional to VV^T
    return tuple((V@V.T).ravel())
V=np.array([[1,0],[-1,0],[0,1],[0,1],[1,0],[0,-1],[0,-1],[-1,0]],dtype=np.int64)
assert depth(V)==6
V0=V.copy();route=[]
while depth(V):
    b=policy(V);route.append(b);V=apply(gs[b],V)
assert route==[0,0,1,1,0,0] and int(c@lift(V))==-16 # normalized frame and readers divide by 2 each -> /256
print('M6 depth 6, route TTttTT, normalized determinant',int(c@lift(V))/256,flush=True)
for canon in (False,True):
    layer={plane_key(V):V};counts=[]
    for d in range(1,7):
        nxt={}
        for Y in layer.values():
            for b,g in enumerate(gs):
                X=apply(np.argsort(g),Y)
                if depth(X)==d and (not canon or policy(X)==b):nxt[plane_key(X)]=X
        layer=nxt;counts.append(len(layer))
    print('Canonical' if canon else 'All shortest','ancestor counts',counts,'total',sum(counts),flush=True)
print('Return:',np.array_equal(V0,apply(np.argsort(T),apply(np.argsort(T),apply(np.argsort(t),apply(np.argsort(t),apply(np.argsort(T),apply(np.argsort(T),V))))))))
