"""Nexus: coupled SHA working state and schedule, scalar temporal coordinates.
Dean A. Kulik / QuHarmonics Research Group / ORCID 0009-0003-3128-8828.
Scope: fixed known round constants, before feed-forward; not digest inversion.
"""
import hashlib, random, struct
MASK = (1<<32)-1
CONTRACT = """At time t>=15, the SHA joint state consisting of eight working words and sixteen newest-first schedule words is bijective to 24 newest-first temporal A words. Encode by sixteen fixed-W inverse rounds, decode by recovering each W from adjacent eight-word states. The scalar forward rule shifts 23 coordinates and inserts a new word whose dependence on the discarded oldest word is exactly minus that word modulo 2^32. The return reads that oldest word by subtraction against the zero reference. The joint permutation and scalar recurrence commute for arbitrary joint states and real expanded blocks. A fixed-initial-state 16-round working-state map has exactly 2^256 preimages per target: choose first eight independent block words, route the last eight. A reversible U on X lifts to a reversible map on X times a direction bit, with U on one sheet and U inverse on the other; flipping the bit conjugates the lift to its inverse. This is not a single-copy mirror and assumes the inverse already available. Way home: inverse scalar recurrence, joint inverse and sheet flip. No claim of full digest inversion or independent final expanded writes."""
print('SEAL:',hashlib.sha256(CONTRACT.encode()).hexdigest(),flush=True)
IV=(1779033703, 3144134277, 1013904242, 2773480762, 1359893119, 2600822924, 528734635, 1541459225)
K=(1116352408, 1899447441, 3049323471, 3921009573, 961987163, 1508970993, 2453635748, 2870763221, 3624381080, 310598401, 607225278, 1426881987, 1925078388, 2162078206, 2614888103, 3248222580, 3835390401, 4022224774, 264347078, 604807628, 770255983, 1249150122, 1555081692, 1996064986, 2554220882, 2821834349, 2952996808, 3210313671, 3336571891, 3584528711, 113926993, 338241895, 666307205, 773529912, 1294757372, 1396182291, 1695183700, 1986661051, 2177026350, 2456956037, 2730485921, 2820302411, 3259730800, 3345764771, 3516065817, 3600352804, 4094571909, 275423344, 430227734, 506948616, 659060556, 883997877, 958139571, 1322822218, 1537002063, 1747873779, 1955562222, 2024104815, 2227730452, 2361852424, 2428436474, 2756734187, 3204031479, 3329325298)
def rot(x,n): return ((x>>n)|(x<<(32-n)))&MASK
def S0(x): return rot(x,2)^rot(x,13)^rot(x,22)
def S1(x): return rot(x,6)^rot(x,11)^rot(x,25)
def maj(a,b,c): return (a&b)^(a&c)^(b&c)
def ch(e,f,g): return (e&f)^((~e)&g)
def t2(a,b,c): return (S0(a)+maj(a,b,c))&MASK
def base(s,k):
    a,b,c,d,e,f,g,h=s
    return (h+S1(e)+ch(e,f,g)+k)&MASK
def step(s,w,k):
    a,b,c,d,e,f,g,h=s
    t1=(base(s,k)+w)&MASK
    return ((t1+t2(a,b,c))&MASK,a,b,c,(d+t1)&MASK,e,f,g)
def inv(s,w,k):
    a1,a,b,c,e1,e,f,g=s
    t1=(a1-t2(a,b,c))&MASK
    d=(e1-t1)&MASK
    h=(t1-S1(e)-ch(e,f,g)-k-w)&MASK
    return a,b,c,d,e,f,g,h
def encode(s):
    A=list(s[:4])
    for e in s[4:]:
        i=len(A)-4
        A.append((e-A[i]+t2(*A[i+1:i+4]))&MASK)
    return tuple(A)
def decode(A):
    return tuple(A[:4])+tuple((A[i]+A[i+4]-t2(*A[i+1:i+4]))&MASK for i in range(4))
def write_for(s,new_a,k): return (new_a-base(s,k)-t2(*s[:3]))&MASK
def route(s,target,kseq):
    """Eight independently supplied round words: direct assignment of target coordinates."""
    assert len(kseq)==8
    words=[]
    for a,k in zip(reversed(encode(target)),kseq):
        w=write_for(s,a,k); words.append(w); s=step(s,w,k)
    assert s==target
    return tuple(words)

def sig0(x): return rot(x,7)^rot(x,18)^(x>>3)
def sig1(x): return rot(x,17)^rot(x,19)^(x>>10)
def expand(m):
    w=list(m)
    for t in range(16,64): w.append((sig1(w[t-2])+w[t-7]+sig0(w[t-15])+w[t-16])&MASK)
    return w

def joint_encode(s,w,t):
    # w = (W_t,...,W_{t-15})
    h=list(encode(s))
    for j,wj in enumerate(w):
        s=inv(s,wj,K[t-j]); h.append(encode(s)[-1])
    return tuple(h)
def joint_decode(h,t):
    return decode(h[:8]), tuple(write_for(decode(h[j+1:j+9]),h[j],K[t-j]) for j in range(16))
def joint_step(s,w,t):
    nw=(sig1(w[1])+w[6]+sig0(w[14])+w[15])&MASK
    return step(s,nw,K[t+1]),(nw,)+w[:15]
def joint_inverse(s,w,t):
    old=(w[0]-sig1(w[2])-w[7]-sig0(w[15]))&MASK
    return inv(s,w[0],K[t]),w[1:]+(old,)
def feedback(a):
    s=decode(a)
    return (base(s,0)+t2(*s[:3])-a[7])&MASK

def scalar_new(h,t):
    # Read only the four schedule dependencies needed by this tick.
    def wt(j): return (h[j]-h[j+8]-feedback(h[j+1:j+9])-K[t-j])&MASK
    return (h[7]+feedback(h[:8])+K[t+1]+sig1(wt(1))+wt(6)+sig0(wt(14))+wt(15))&MASK

def scalar_step(h,t): return (scalar_new(h,t),)+h[:23]
def scalar_inverse(h,t):
    # t is the time of the current state. The zero is an algebraic reference,
    # not a candidate. The unknown oldest word has coefficient -1.
    old=h[1:]+(0,)
    missing=(scalar_new(old,t-1)-h[0])&MASK
    return h[1:]+(missing,)
def raw_rounds(m):
    w=expand(m); s=IV
    for j in range(16): s=step(s,w[j],K[j])
    return s,tuple(reversed(w[:16])),w

def audit():
    rng=random.Random(180); rand=lambda n:tuple(rng.getrandbits(32) for _ in range(n))
    for _ in range(1024):
        t=rng.randrange(15,63); s,w=rand(8),rand(16)
        h=joint_encode(s,w,t)
        assert joint_decode(h,t)==(s,w)
        arbitrary=rand(24); assert joint_encode(*joint_decode(arbitrary,t),t)==arbitrary
        sn,wn=joint_step(s,w,t)
        hn=scalar_step(h,t)
        assert joint_decode(hn,t+1)==(sn,wn)
        assert joint_inverse(sn,wn,t+1)==(s,w)
        assert scalar_inverse(hn,t+1)==h
        delta=rng.getrandbits(32)
        shifted=h[:-1]+((h[-1]+delta)&MASK,)
        assert scalar_new(shifted,t)==(hn[0]-delta)&MASK
    print('Arbitrary joint-state, inverse, scalar and coefficient checks: 1024 cases')
    blocks=[(0x61626380,)+(0,)*14+(24,)]+[rand(16) for _ in range(127)]
    for m in blocks:
        s,w,full=raw_rounds(m); start=joint_encode(s,w,15); h=start
        for t in range(15,63):
            s,w=joint_step(s,w,t); h=scalar_step(h,t)
            assert w[0]==full[t+1] and joint_decode(h,t+1)==(s,w)
        if m==blocks[0]:
            digest=''.join(f'{(a+b)&MASK:08x}' for a,b in zip(s,IV))
            assert digest==hashlib.sha256(b'abc').hexdigest()
        for t in range(63,15,-1): h=scalar_inverse(h,t)
        assert h==start
    print('Real schedule blocks: 128; exact forward and reverse ticks each:',128*48)
    for _ in range(256):
        target=rand(8); prefix=rand(8); s=IV
        for j,x in enumerate(prefix): s=step(s,x,K[j])
        suffix=route(s,target,K[8:16]); m=prefix+suffix
        assert raw_rounds(m)[0]==target
        # A second choice of prefix yields a distinct block and same working state.
        p2=((prefix[0]+1)&MASK,)+prefix[1:]; s=IV
        for j,x in enumerate(p2): s=step(s,x,K[j])
        m2=p2+route(s,target,K[8:16]); assert m!=m2 and raw_rounds(m2)[0]==target
    print('16-round exact working-state fiber pairs: 256')
    w=expand(blocks[0])
    def U(x):
        for j in range(64): x=step(x,w[j],K[j])
        return x
    def Ui(x):
        for j in range(63,-1,-1): x=inv(x,w[j],K[j])
        return x
    def M(p): return (p[0],p[1]^1)
    def F(p): return ((Ui if p[1] else U)(p[0]),p[1])
    def N(p): return M(F(p))
    for _ in range(256):
        x=rand(8)
        for b in (0,1):
            p=(x,b)
            assert M(M(p))==p and N(N(p))==p
            assert F(M(F(M(p))))==p and M(N(p))==F(p)
    print('Direction-bit lifted full 64-round fixed-schedule mirror: 512 cases')
    print('All assertions passed.')
if __name__=='__main__': audit()
