"""Nexus: one boundary, two routes of projection.
Dean A. Kulik / QuHarmonics Research Group / ORCID 0009-0003-3128-8828.
Reduced-round SHA working states, unrestricted 512-bit blocks, fixed standard IV and constants.
"""
import hashlib, random
MASK=(1<<32)-1
CONTRACT="""For any externally supplied round-16 working state S15 and any desired next newest temporal word a16, use only these nine words, fixed SHA constants, and five selected free temporal coordinates A0,A1,A5,A6,A7. Set A4=T2(A7,A6,A5)-A8 and A3=A4, with A8..A15 obtained by encoding S15. The round-17 newest word depends on A2 with coefficient -1 on this slice. A2 is recovered by subtraction from its zero reference. Reconstruct the sixteen independent message words from the temporal spine, then expand the schedule normally. Both S15 and S16 match the prescribed boundary and next word, with no source block needed. Distinct chosen free coordinates give distinct blocks. The 32-bit next-word difference for two continuations sharing S15 is exactly their W16 difference, affecting only a and e modulo 2^32. The following round can expose further distinctions. Way home: recover temporal spine from forward execution, recover the five chosen coordinates; on this slice the 288-bit visible reading plus 160 free bits addresses the constructed 448-bit domain. No claim about all 64 rounds or literal biological or physical SHA."""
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


def run(m):
    s=IV; hist=[]; w=expand(m)
    for t in range(64):
        s=step(s,w[t],K[t]); hist.append(s)
    return hist,w

def project(s15,a16,free):
    A=dict(zip((0,1,5,6,7),free))
    A.update(zip(range(15,7,-1),encode(s15)))
    A[4]=(t2(A[7],A[6],A[5])-A[8])&MASK
    A[3]=A[4]
    def build(a2):
        A[2]=a2; s=IV; m=[]
        for t in range(16):
            w=write_for(s,A[t],K[t]); m.append(w); s=step(s,w,K[t])
        w16=(sig1(m[14])+m[9]+sig0(m[1])+m[0])&MASK
        return tuple(m),s,step(s,w16,K[16])[0]
    _,_,ref=build(0)
    m,s,y=build((ref-a16)&MASK)
    assert s==s15 and y==a16
    return m

def project16(s15,free):
    s=IV
    for j,w in enumerate(free): s=step(s,w,K[j])
    return tuple(free)+route(s,s15,K[8:16])

def main():
    rng=random.Random(20261202)
    trials=256; diff16=diff17=distinct=0; same16=same17=0
    for i in range(trials):
        raw=tuple(rng.getrandbits(32) for _ in range(16)); src,ws=run(raw)
        s15=src[15]; a16=src[16][0]
        # External block is not passed to either projector.
        m0=project16(s15,(0,)*8); h0,w0=run(m0)
        assert h0[15]==s15
        d=(w0[16]-ws[16])&MASK
        assert tuple((a-b)&MASK for a,b in zip(h0[16],src[16]))==(d,0,0,0,d,0,0,0)
        diff16+=d!=0
        # Supply one more reading: the new word at the next tick.
        m1=project(s15,a16,(0,)*5)
        m2=project(s15,a16,(1,0,0,0,0))
        h1,w1=run(m1); h2,w2=run(m2)
        assert m1!=m2
        assert h1[15:17]==h2[15:17]==src[15:17]
        for m,h,free in ((m1,h1,(0,)*5),(m2,h2,(1,0,0,0,0))):
            assert tuple(h[j][0] for j in (0,1,5,6,7))==free
            assert project(h[15],h[16][0],free)==m
        distinct+=(raw!=m1 and raw!=m2)
        diff17+=h1[17]!=h2[17]
        same16+=1; same17+=2
    print('16-round externally read boundaries reproduced:',same16,'/',trials)
    print('Next tick distinguishes original and canonical 16-round projection:',diff16,'/',trials)
    print('Two-boundary projections (rounds 16 and 17) exact:',same17,'/',2*trials)
    print('Both projected blocks distinct from source:',distinct,'/',trials)
    print('Two projections diverge at round 18:',diff17,'/',trials)
    print('Free-coordinate return and all assertions passed.')
if __name__=='__main__': main()
