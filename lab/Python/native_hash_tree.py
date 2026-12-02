import hashlib, csv
from fractions import Fraction
from pathlib import Path

# Native address functions from QuHarmonics/The_Incomplete_Universe,
# kernel/address.py at a54778daa2e5ff4a7d90c324718ee8767563f8c8.
def J(x,n): return int(format(x,'0%db'%n)[::-1],2) if n>0 else 0
def P(x,n):
    j=J(x,n)
    return x^((1<<n)-1) if j==x else j
def count_prefix(q,n):
    L=len(q); k=n//2; odd=n&1
    mid_free=1 if (odd and k>=L) else 0
    free_pair=[(0 if i<L else 1)+(0 if n-1-i<L else 1) for i in range(k)]
    rem=[0]*(k+1); rem[k]=mid_free
    for i in range(k-1,-1,-1): rem[i]=rem[i+1]+free_pair[i]
    total=0; ways=1
    for i in range(k):
        j=n-1-i; after=rem[i+1]
        if j<L:
            if q[i]==q[j]: continue
            if q[i]==0: total+=ways<<after
            ways=0; break
        elif i<L:
            if q[i]==0: total+=ways<<after
        else: total+=ways<<after; ways<<=1
    if ways:
        pal=ways<<mid_free
        if L>=1: total+=pal if q[0]==0 else 0
        else: total+=pal>>1
    return total
def bits(w,n): return [(w>>(n-1-i))&1 for i in range(n)]
def rank_rep(w,n):
    b=bits(w,n)
    return sum(count_prefix(b[:p]+[0],n) for p in range(n) if b[p])
def address(w,n):
    N=1<<n; m=N>>1; Pw=P(w,n)
    if w<Pw:
        r=rank_rep(w,n); return m if r==m-1 else r
    r=rank_rep(Pw,n); return m-1 if r==m-1 else N-1-r
def _cntA(Z,K,lead0,o):
    return (((2*Z+1)<<(2*K))+(((1<<(2*K))-(1<<K))>>1)+(lead0<<K))<<o
def unrank(j,n):
    h,o=n>>1,n&1; b=[0]*n; Z=0; Zs=[0]*(h+1)
    for p in range(h):
        Zs[p]=Z; c0=_cntA(Z,h-1-p,1 if p==0 else 1-b[0],o)
        if j>=c0: b[p]=1; j-=c0
        Z=(Z<<1)|(1-b[p])
    Zs[h]=Z; M=0
    for p in range(h,n):
        q=n-1-p; lead0=1 if p==0 else 1-b[0]
        if q>=h: c0=Zs[h]+lead0
        else:
            E=0 if b[q] else (1 if M==1 else (0 if M==2 else lead0))
            c0=Zs[q]+E
        if j>=c0: b[p]=1; j-=c0
        if q<h and b[q]!=b[p]: M=1 if b[q]==0 else 2
    x=0
    for bit in b: x=(x<<1)|bit
    return x
def word_at(a,n):
    N=1<<n; m=N>>1; a%=N
    if a<=m-2: return unrank(a,n)
    if a==m-1: return P(unrank(m-1,n),n)
    if a==m: return unrank(m-1,n)
    return P(unrank(N-1-a,n),n)

def run(digest, outdir):
    b=f'{int(digest,16):0256b}'; assert len(b)==256 and len(digest)==64
    rows=[]
    for depth in range(9):
        n=256>>depth
        for i in range(1<<depth):
            s=b[i*n:(i+1)*n]; w=int(s,2); a=address(w,n)
            path=f'{i:0{depth}b}'.translate(str.maketrans('01','LR')) if depth else 'root'
            pa=address(int(b[(i//2)*2*n:(i//2+1)*2*n],2),2*n) if depth else None
            assert word_at(a,n)==w and address(P(w,n),n)==(1<<n)-1-a
            rows.append(dict(depth=depth,width=n,index=i,path=path,parent_path=(path[:-1] or 'root') if depth else '',start_bit=i*n,end_bit_exclusive=(i+1)*n,word_binary=s,word_hex=f'{w:0{(n+3)//4}x}',address_binary=f'{a:0{n}b}',address_hex=f'{a:0{(n+3)//4}x}',address_decimal=str(a),relative_address=float(Fraction(a,1<<n)),parent_address_hex=f'{pa:0{(2*n+3)//4}x}' if depth else '',face_address_hex=f'{((1<<n)-1-a):0{(n+3)//4}x}',sheet=a>>(n-1),roundtrip=True))
    assert len(rows)==511
    for depth in range(9):
        r=[x for x in rows if x['depth']==depth]; n=256>>depth
        assert ''.join(f'{word_at(int(x["address_hex"],16),n):0{n}b}' for x in r)==b
    outdir=Path(outdir); outdir.mkdir(exist_ok=True,parents=True)
    with (outdir/'native_hash_tree.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    with (outdir/'native_hash_tree.txt').open('w') as f:
        f.write(f'SHA-256 digest: {digest}\nNative ring addresses (zero-based); binary source split MSB first.\n')
        for depth in range(9):
            r=[x for x in rows if x['depth']==depth]; n=256>>depth
            f.write(f'\nR{n}: {len(r)} words\n')
            for x in r: f.write(f'{x["path"]:8} bits [{x["start_bit"]:3}:{x["end_bit_exclusive"]:3}] word={x["word_hex"]} address={x["address_hex"]} ({x["address_decimal"]})\n')
    print('digest',digest)
    for depth in range(9):
        r=[x for x in rows if x['depth']==depth]; n=256>>depth
        a=[int(x['address_hex'],16) for x in r]; w=[int(x['word_hex'],16) for x in r]
        print(n,len(r),'distinct',len(set(a)),'sheet',sum(x['sheet'] for x in r),'mean',float(Fraction(sum(a),len(a)*(1<<n))),'word changes',sum(x!=y for x,y in zip(a,w)))
        if n>=32:
            for x in r: print(x['path'],x['word_hex'],x['address_hex'],x['relative_address'])
        if n<=8:
            from collections import Counter
            print('counts',sorted(Counter(a).items()) if n<=4 else Counter(a).most_common(10))
        if n==16: print('addresses', ' '.join(x['address_hex'] for x in r))
        if n==8: print('addresses', ' '.join(x['address_hex'] for x in r))
    print('PASS 511 node roundtrips, 511 facing checks, nine complete digest reconstructions')
    return rows
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(); p.add_argument('--digest'); p.add_argument('--message',default='abc');p.add_argument('--outdir',default=str(Path(__file__).resolve().parent));args=p.parse_args()
    run(args.digest or hashlib.sha256(args.message.encode()).hexdigest(),args.outdir)
