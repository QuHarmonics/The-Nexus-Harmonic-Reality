"""NEXUS Stage 27: address-chart bridge, exact inverse, and independent regressions.
Dean A. Kulik · QuHarmonics Research Group · ORCID 0009-0003-3128-8828.
No external packages. The equations derive addresses; reference arrays are generated only for validation.
"""
from collections import defaultdict
import hashlib, json, time

PREDICTION = '''NEXUS Entry 19 / Stage 27, sealed before reference arrays are built.
WHAT: The previously divergent native R_n and sigma-corrected fibre-lift Rtilde_n
are two exact coordinate charts on the same 2^n binary words, not the same ordering.
WHERE: Given a word w, native_index(w,n) and rebuilt_index(w,n) compute the two
addresses from the paired comparison rule and the Stage-26 coarse projection.
WAY HOME: unproject(project(w,n,sharp=True),n,sharp=True)==w;
rebuilt_word(rebuilt_index(w,n),n)==w;
native_ring(n)[native_index(w,n)]==w.
DEPENDENCIES: P, bit reversal, palindrome/complement case, coarse native index,
and sigma_k. No learned transformer coefficients are linked.
TEST DOMAIN: all n-bit words n=3..10 and fixed representatives up to n=16.
BOUNDARY: These address identities do not provide a learned softmax replacement.
'''
PREDICTION_SHA256 = hashlib.sha256(PREDICTION.encode()).hexdigest()


def J(x, n):
    out = 0
    for _ in range(n):
        out = (out << 1) | (x & 1)
        x >>= 1
    return out


def C(x, n): return x ^ ((1 << n)-1)

def P(x, n): return C(x, n) if J(x, n)==x else J(x, n)

def rep(x, n): return x < P(x, n)


def native_ring(n):
    reps = sorted(x for x in range(1<<n) if rep(x,n))
    reps[-1] = P(reps[-1], n)
    return reps + [P(r, n) for r in reversed(reps)]


def sigma(x, k):
    n=2*k-1; full=(1<<n)-1
    v=full ^ (1<<(k-1)); u=full ^ (1<<k)
    return {v:P(u,n), P(u,n):v, P(v,n):u, u:P(v,n)}.get(x,x)


def project(w,n,sharp=True):
    k=n//2
    if n%2:
        return ((w>>(k+1))<<k)|(w&((1<<k)-1)), (w>>k)&1
    m=k-1;mask=(1<<m)-1
    h=(w>>(k+1))&mask; b1=(w>>k)&1; b0=(w>>m)&1; r=w&mask
    f=b1^b0
    if not f:
        x=(h<<k)|(b1<<m)|r
    elif r != J(h,m):
        lead=((h<<m)|r)<((J(r,m)<<m)|J(h,m))
        x=(h<<k)|((b1 if lead else b0)<<m)|r
    else:
        s=b1^(h>>(m-1)); z=mask if s else 0
        x=((h^z)<<k)|(s<<m)|(r^z)
    return sigma(x,k) if sharp and f else x, f


def unproject(x,f,n,sharp=True):
    """Direct inverse of Stage-26 odd deletion and even Pi/sigma; zero candidate enumeration."""
    assert 0<=x<(1<<(n-1)) and f in (0,1) and n>=3
    k=n//2
    if n%2:
        return ((x>>k)<<(k+1))|(f<<k)|(x&((1<<k)-1))
    m=k-1;mask=(1<<m)-1
    if sharp and f:
        x=sigma(x,k)
    h=(x>>k)&mask; s=(x>>m)&1; r=x&mask
    if not f:
        b1=b0=s; h0=h; r0=r
    elif r!=J(h,m):
        lead=((h<<m)|r)<((J(r,m)<<m)|J(h,m))
        b1=s if lead else 1-s
        b0=1-b1; h0=h; r0=r
    else:
        z=mask if s else 0
        h0=h^z; r0=r^z
        b1=s^(h0>>(m-1));b0=1-b1
    return (h0<<(k+1)) | (b1<<k) | (b0<<m) | r0


def count_reps_below(t,n):
    """Exact digit DP for # {x<t | x<P(x)}, bounded by O(n) states and memory.
    Pair outer bits inwards; comparison to t has high and low halves, while
    comparison to reversal is decided by the FIRST mismatching outer pair.
    Palindrome case binds to complement orientation via leading zero.
    """
    N=1<<n
    if t<=0:return 0
    if t>=N:return N>>1
    if n==1:return int(t>0)
    states={(0,0,0,-1):1} # high comparison, low comparison, reversal comparison, leading bit unknown
    for j in range(n//2):
        th=(t>>(n-1-j))&1; tl=(t>>j)&1
        nxt=defaultdict(int)
        for (hc,lc,oc,first),count in states.items():
            for a in (0,1):
                for b in (0,1):
                    nhc=hc if hc else ((a>th)-(a<th))
                    nlc=((b>tl)-(b<tl)) if b!=tl else lc
                    noc=oc if oc else ((a>b)-(a<b))
                    nxt[(nhc,nlc,noc,a if j==0 else first)]+=count
        states=nxt
    total=0
    if n%2:
        mid=(t>>(n//2))&1
        for (hc,lc,oc,first),count in states.items():
            if not (oc<0 or (oc==0 and first==0)):continue
            for b in (0,1):
                comp=hc if hc else (((b>mid)-(b<mid)) if b!=mid else lc)
                if comp<0:total+=count
    else:
        for (hc,lc,oc,first),count in states.items():
            if (oc<0 or (oc==0 and first==0)) and (hc if hc else lc)<0:
                total+=count
    return total


def native_index(w,n):
    """O(n) native-ring word -> address, no native_ring creation."""
    assert 0<=w<(1<<n)
    r=w if rep(w,n) else P(w,n)
    j=count_reps_below(r,n)
    m=1<<(n-1);N=1<<n
    if j==m-1:
        return m if w==r else m-1
    return j if w==r else N-1-j


def rebuilt_index(w,n):
    """O(n) address of w on tilde-R_n made from Stage-26 sharp fibre lift."""
    assert n>=3
    x,f=project(w,n,True)
    a=native_index(x,n-1)
    N=1<<n;M=N//2
    if a<M//2:
        return 2*a+f
    x2,f2=project(P(w,n),n,True)
    # Equivariance is tested, not silently assumed.
    a2=native_index(x2,n-1)
    assert a2<M//2, (n,w,x,f,a,x2,f2,a2)
    return N-1-(2*a2+f2)


def rep_by_rank(j,n):
    """O(n^2) exact order-statistic unranking, one determined binary decision per bit.
    No candidate list, no stored ring, no scan over words.
    """
    assert 0<=j<(1<<(n-1))
    lo,hi=0,1<<n
    while lo+1<hi:
        mid=(lo+hi)//2
        if count_reps_below(mid,n)>=j+1:
            hi=mid
        else:
            lo=mid
    return hi-1


def native_word(address,n):
    """Return the native word at an address without constructing an array."""
    N=1<<n;m=N//2
    assert 0<=address<N
    if address<m-1:
        return rep_by_rank(address,n)
    if address==m-1:
        return P(rep_by_rank(m-1,n),n)
    if address==m:
        return rep_by_rank(m-1,n)
    return P(rep_by_rank(N-1-address,n),n)


def rebuilt_word(address,n):
    """O(n^2) address -> exact rebuilt word; no native ring array or search."""
    N=1<<n;M=N//2
    assert n>=3 and 0<=address<N
    if address<M:
        index=address//2;f=address%2
    else:
        j=N-1-address
        index=j//2;f=j%2
    x=native_word(index,n-1)
    w=unproject(x,f,n,True)
    if address>=M:w=P(w,n)
    return w

def native_to_rebuilt(address,n):
    """The exact address change: native address -> same WHAT in rebuilt chart."""
    return rebuilt_index(native_word(address,n),n)


def rebuilt_to_native(address,n):
    """Its way home: rebuilt address -> same WHAT in native chart."""
    return native_index(rebuilt_word(address,n),n)


def tests():
    start=time.monotonic()
    results={'prediction_sha256':PREDICTION_SHA256,'n':{},'status':'RUNS'}
    for n in range(3,17):
        N=1<<n
        R=native_ring(n)
        T=[]
        coarse=native_ring(n-1)
        first=[unproject(x,f,n,True) for x in coarse[:N//4] for f in (0,1)]
        T=first+[P(w,n) for w in reversed(first)]
        # Independently rebuild the *Stage-26-style* preimage table from project(),
        # and compare it to Stage-27's direct inverse-generated word sequence.
        pre={}
        for w0 in range(N):
            x0,f0=project(w0,n,True)
            pre.setdefault(x0,[None,None])[f0]=w0
        first_reference=[w0 for x0 in coarse[:N//4] for w0 in pre[x0]]
        T_reference=first_reference+[P(w0,n) for w0 in reversed(first_reference)]
        assert T==T_reference, ('fibre_chart_mismatch',n)
        assert len(set(T))==N and len(set(R))==N
        assert R[1]==1 and T[1]==(1<<((n-1)//2)), ('first_gap',n,R[1],T[1])
        invR={w:i for i,w in enumerate(R)};invT={w:i for i,w in enumerate(T)}
        # Sealed before the current tests were run. Exhaustive small widths,
        # fixed deterministic probe positions at wider widths.
        probe=range(N) if n<=10 else sorted(set([0,1,2,3,N//2-2,N//2-1,N//2,N-2,N-1] + [(i*104729)%N for i in range(256)]))
        for w in probe:
            x,f=project(w,n,True)
            assert unproject(x,f,n,True)==w, ('inverse',n,w,x,f)
            assert native_index(w,n)==invR[w], ('native',n,w,native_index(w,n),invR[w])
            assert rebuilt_index(w,n)==invT[w], ('rebuilt',n,w,rebuilt_index(w,n),invT[w])
            aa=rebuilt_index(w,n)
            assert rebuilt_word(aa,n)==w, ('way_home',n,w,aa)
            if n<=10 or w<64:
                na=invR[w]
                assert native_to_rebuilt(na,n)==aa, ('chart_forward',n,na)
                assert rebuilt_to_native(aa,n)==na, ('chart_return',n,aa)
        results['n'][str(n)]={'probes':len(probe),'charts_equal':R==T,'first_difference':next((i for i,(a,b) in enumerate(zip(R,T)) if a!=b),None),'native_at_1':R[1], 'rebuilt_at_1':T[1]}
        print('Stage27',n,'words',N,'probes',len(probe),'chart_equal',R==T,'result RUNS',flush=True)
    results['elapsed_seconds']=round(time.monotonic()-start,3)
    return results

if __name__=='__main__':
    print('SEALED PREDICTION',PREDICTION_SHA256,flush=True)
    print(json.dumps(tests(),sort_keys=True))
