# NEXUS: separate radial ADDRESS inheritance from native WORD inheritance.
# Python 3 stdlib; no random data, no external modules.

def reverse(x,n):
    return int(f'{x:0{n}b}'[::-1], 2)

def p(x,n):
    r=reverse(x,n)
    return r if r != x else x ^ ((1<<n)-1)

def ring(n):
    roots=[x for x in range(1<<n) if x<p(x,n)]
    result=roots[:-1]+[p(roots[-1],n),roots[-1]]+[p(x,n) for x in roots[-2::-1]]
    assert len(result)==1<<n and len(set(result))==1<<n
    assert all(result[(1<<n)-1-a] == p(result[a],n) for a in range(1<<n))
    return result

def extends(parent, child, n):
    # n-bit parent occurs as leading n or trailing n bits of (n+1)-bit child.
    return ((child>>1)==parent) or ((child & ((1<<n)-1))==parent)

print('NEXUS EXACT INHERITANCE AUDIT: ADDRESS vs WORD')
print('R_n -> R_(n+1) | total radial branches | literal word extensions | failures | parents with 2/1/0 extensions')
first_failure = None
for n in range(2,12):
    inside,outside=ring(n),ring(n+1)
    passing=0
    parent_hist={0:0,1:0,2:0}
    for a,x in enumerate(inside):
        kids=outside[2*a:2*a+2]
        hits=sum(extends(x,y,n) for y in kids)
        passing+=hits
        parent_hist[hits]+=1
        if hits<2 and first_failure is None:
            first_failure=(n,a,f'{x:0{n}b}',[f'{y:0{n+1}b}' for y in kids],hits)
        N=1<<n
        for b in (0,1):
            lhs=(1<<(n+1))-1-(2*a+b)
            rhs=2*(N-1-a)+(1-b)
            assert lhs==rhs
    print(f'R{n:2} -> R{n+1:2}    | {2**(n+1):7}               | {passing:7}                 | {2**(n+1)-passing:7}  | {parent_hist[2]:5}/{parent_hist[1]:5}/{parent_hist[0]:5}')
print('FIRST FAILURE:',first_failure)
print('\nFull radial map R2->R3 (word inheritance):')
r2,r3=ring(2),ring(3)
for a,x in enumerate(r2):
    kids=r3[2*a:2*a+2]
    print(f'parent addr {a}={x:02b}: ', '  '.join(f'branch{b}: {v:03b} {"EXTENDS" if extends(x,v,2) else "DOES NOT EXTEND"}' for b,v in enumerate(kids)))
print('\nRing property checks:')
for n in range(2,9):
    r=ring(n)
    halves=sum(p(x,n)==(x^((1<<n)-1)) for x in r)
    print(f'R{n}: P==C for {halves}/{len(r)} native words')
print('\nTwo routes of the SAME radix-2 root reach DISTINCT finite addresses:')
for bits_a,bits_b in (([0,1,1,1],[1,0,0,0]),([0,1,1,1,1,1],[1,0,0,0,0,0])):
    a=0;b=0
    for t,(ba,bb) in enumerate(zip(bits_a,bits_b),1):
        a=2*a+ba
        b=2*b+bb
    print('levels',len(bits_a),'routes', ''.join(map(str,bits_a)), ''.join(map(str,bits_b)),'end addresses',a,b,'equal?',a==b)
print('PASS: all address-facing identities, all native ring partner involutions; word-extending assumption is not universal.')

print('\nFULL ROUTE INVERSION TEST: ring-facing reverses every fork bit')
for base_n in (2,3,4,5):
    N=1<<base_n
    for a in range(N):
        for length in range(0,7):
            for suffix in range(1<<length):
                addr=(a<<length)|suffix
                opposite=(N-1-a)<<length | ((1<<length)-1-suffix)
                assert opposite==((1<<(base_n+length))-1-addr)
                r=ring(base_n+length)
                assert r[opposite] == p(r[addr],base_n+length)
    print(f'  native face across every path from R{base_n} to R{base_n+6}: PASS')
print('\nREVERSE + COMPLEMENT OF THE WHOLE RING BITSTREAM: is it counting order?')
for n in range(2,7):
    seq=''.join(f'{x:0{n}b}' for x in ring(n))
    inv=''.join('1' if bit=='0' else '0' for bit in seq[::-1])
    counting=''.join(f'{x:0{n}b}' for x in range(1<<n))
    print(f'  R{n}: {inv==counting}  (R2 coincidence does not generalize)')
print('\nCAPACITY CHECK: distinct length-k fork histories from one root')
for k in range(1,9):
    addresses={(1<<k)*1+suffix for suffix in range(1<<k)}
    assert len(addresses)==1<<k
    print(f'  {k} forks -> {len(addresses)} distinct finite addresses; no merging')
print('\nALL VERIFIED TESTS PASSED. STATEMENT ``ALL WORDS INHERIT`` REFUTED BY COUNTEREXAMPLES.')

print('\nMULTISCALE CLOCK AND FACING LAWS (all positions across R2 to R12)')
for n in range(2,12):
    N=1<<n
    for a in range(N):
        for b in (0,1):
            B=lambda z,k: ((z<<1)|k)%(2*N)
            T=lambda z,m: (z+1)%m
            F=lambda z,m: m-1-z
            assert B(T(a,N),b) == (B(a,b)+2)%(2*N)
            assert F(B(a,b),2*N) == B(F(a,N),1-b)
            assert F(T(a,N),N) == T(F(a,N)-2,N) # reverse one tangential tick
        assert B(a,1)==T(B(a,0),2*N)
    print(f' R{n} -> R{n+1}: B_b*T = T^2*B_b; B1 = T*B0; F*B_b = B_(1-b)*F; F*T = T^-1*F: PASS')

start=1
bits=(0,1,1)
a=start
for b in bits: a=2*a+b
other=(1<<2)-1-start
for b in bits: other=2*other+1-b
assert (a,other)==(11,20)
assert p(ring(5)[a],5)==ring(5)[other]
print(f'Example R2 root {start:02b} (word {ring(2)[start]:02b}), route 011 -> R5 addr {a}, word {ring(5)[a]:05b}')
print(f'Inverted R2 root  {2:02b} (word {ring(2)[2]:02b}), route 100 -> R5 addr {other}, word {ring(5)[other]:05b}')
print('ALL MULTISCALE IDENTITIES PASS')
