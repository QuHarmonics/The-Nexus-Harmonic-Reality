"""Direct sparse seam construction. No expanded ring in patch compiler."""
from hashlib import sha256
from collections import Counter
CONTRACT='''For centre growth n>=2, cut each widened representative block (fixed high bits above its k=floor(n/2) lower bits) at the unique lower reversal tie, giving strict-before, singleton, strict-after intervals. For nonempty runs, the last representative and face of the first representative are the only possible outgoing discontinuities relative to the old raw step on two slices. Add old and new seam outgoing sources. Evaluate only these derived cut endpoints, dropping unchanged edges. The resulting patch exactly reproduces the widened native step and is invertible using the inverse patch on destinations. The number of cut endpoints is O(2^ceil(n/2)); no expanded ring in construction. Independent full census n=2..12, compare support, inverse and cycles; no independent physical readout.'''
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
        return B+b*H+R(w,n)
    h=w>>(k+1);c=(w>>k)&1;s=h<<(k+1);m=int(h<(1<<(k-1)))
    B=R(s,n);H=(R(s+(1<<(k+1)),n)-B)//2-m
    I=int(l>rev(h,k));L=R(s+l,n)-B-m*I
    e=[m,1,0,m];j=2*c+b
    return 2*B+h-2*min(h,1<<(k-1))+j*H+sum(e[:j])+L+e[j]*I
def raw_address(x,n,prefix):
    f=face(x,n);j=prefix(min(x,f));return j if x<f else (1<<n)-1-j
def raw_word(a,n,prefix):
    N=1<<n;j=min(a,N-1-a);lo=0;hi=N
    while hi-lo>1:
        mid=(hi+lo)//2
        if j<prefix(mid):hi=mid
        else:lo=mid
    return lo if a<N//2 else face(lo,n)
def seam(a,n):
    m=1<<(n-1);return (1<<n)-1-a if a in (m-1,m) else a
def advance(x,n,prefix,d=1):
    a=seam(raw_address(x,n,prefix),n)
    return raw_word(seam((a+d)%(1<<n),n),n,prefix)
def compile_patch(n):
    k=n//2;L=1<<k;N=1<<n
    old=lambda w:R(w,n);new=lambda x:Rnext(x,n)
    cuts=set();runs=0
    # h = outer left half; middle bits are b (even old) or c,b (odd old).
    for h in range(L):
        tie=rev(h,k)
        for j in range(2 if n%2==0 else 4):
            base=((h<<(1+n%2))|j)*L
            for lo,hi in ((0,tie),(tie,tie+1),(tie+1,L)):
                a,b=new(base+lo),new(base+hi)
                if a==b:continue
                runs+=1
                first=raw_word(a,n+1,new);last=raw_word(b-1,n+1,new)
                cuts.add(last);cuts.add(face(first,n+1))
    # Seam exchange changes exactly three outgoing sources of the raw cycle.
    for a in (N-2,N-1,N):cuts.add(raw_word(a,n+1,new))
    m=N//2
    for a in (m-2,m-1,m):
        w=raw_word(a,n,old)
        for b in (0,1):cuts.add(grow(w,n,b))
    patch={};dest_patch={}
    for x in cuts:
        w,b=shrink(x,n);expected=grow(advance(w,n,old),n,b)
        actual=advance(x,n+1,new)
        if actual!=expected:
            patch[x]=actual;dest_patch[actual]=x
    assert len(patch)==len(dest_patch)
    return patch,dest_patch,len(cuts),runs

def ring(n):
    r=[w for w in range(1<<n) if w<face(w,n)];r += [face(w,n) for w in r[::-1]];m=len(r)//2;r[m-1],r[m]=r[m],r[m-1];return r

def census(n):
    patch,inv,ncuts,nruns=compile_patch(n)
    r0,r1=ring(n),ring(n+1)
    old=dict(zip(r0,r0[1:]+r0[:1]));new=dict(zip(r1,r1[1:]+r1[:1]));oldinv={v:k for k,v in old.items()}
    base={x:grow(old[w],n,b) for x in r1 for w,b in [shrink(x,n)]}
    assert patch=={x:y for x,y in new.items() if y!=base[x]}
    for x,y in new.items():
        assert patch.get(x,base[x])==y
        w,b=shrink(y,n);assert inv.get(y,grow(oldinv[w],n,b))==x
    s={base[x]:y for x,y in patch.items()};seen=set();cyc=[]
    for x in s:
        if x in seen:continue
        a=x;cnt=0
        while a not in seen:seen.add(a);cnt+=1;a=s[a]
        cyc.append(cnt)
    cross=sum(shrink(x,n)[1]!=shrink(y,n)[1] for x,y in patch.items())
    print(n,n+1,'runs',nruns,'cuts',ncuts,'patch',len(patch),'cross',cross,'cycles',len(cyc),'rank',len(patch)-len(cyc),flush=True)
    return len(patch)
if __name__=='__main__':
    for n in range(2,13):census(n)
    print('ALL PATCH AND INVERSE TESTS PASSED')

# Additional derived count theorem. Strict-before exists iff h has a 0 before a 1;
# strict-after exists iff h is not all ones. Exactly L-k-1 and L-1 such h.
COUNT_CONTRACT='''For n>=2, k=floor(n/2), L=2^k, the number of nonempty strict-before/tie/strict-after representative runs equals (5L-2k-4) times 2^(n mod 2). For even n the centre-bit crossing count is 6L-8; for odd n it is 8L-6. For even n>=4 the only same-slice changed source is (2^n-1,0), so support=6L-7. Way home: inverse patch from compile_patch. Validate n=2..15; widths n=13..15 use direct cut construction only, no materialized expanded ring. Existing odd support and even cycle formula are tested, not asserted as proved.'''
if __name__=='__main__':
    print('COUNT SEAL',sha256(COUNT_CONTRACT.encode()).hexdigest(),flush=True)
    for n in range(2,16):
        p,inv,ncuts,runs=compile_patch(n);k=n//2;L=1<<k
        cross=sum(shrink(x,n)[1]!=shrink(y,n)[1] for x,y in p.items())
        assert runs==(5*L-2*k-4)*(1<<(n%2))
        assert cross==(6*L-8 if n%2==0 else 8*L-6)
        if n%2==0 and n>=4:
            assert [x for x,y in p.items() if shrink(x,n)[1]==shrink(y,n)[1]]==[grow((1<<n)-1,n,0)]
            assert len(p)==6*L-7
        if n%2 and n>=5:assert len(p)==12*L-k-9
        assert all(inv[y]==x for x,y in p.items())
        if n>=13:print('Compiled only',n,n+1,'runs',runs,'cuts',ncuts,'patch',len(p),'cross',cross,flush=True)
    print('ALL COUNT ASSERTIONS PASSED',flush=True)
