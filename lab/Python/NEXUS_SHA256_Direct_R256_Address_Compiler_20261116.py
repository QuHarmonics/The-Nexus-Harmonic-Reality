#!/usr/bin/env python3
"""SHA-256 -> native binary-ring interface. Forward hash only; NO SHA internals.
Dean A. Kulik / QuHarmonics Research Group / 2026-11-16.
Standard library, single-cell compatible.

Source of native ring logic: supplied NEXUS C18 direct reader;
partner: reverse-bit except palindromes -> complement.
R_(n+256) encodes (source R_n address || destination R_256 address).
"""
import hashlib
import random


def reverse_bits(x: int, n: int) -> int:
    y = 0
    for _ in range(n):
        y = (y << 1) | (x & 1)
        x >>= 1
    return y


def native_partner(x: int, n: int) -> int:
    r = reverse_bits(x, n)
    return x ^ ((1 << n) - 1) if r == x else r


def _lex_cum_before_ell(n: int, ell: int) -> int:
    k, odd = n // 2, n & 1
    M = 1 << k
    return (((ell * (2 * M - 1 - ell)) >> 1) << odd) + (min(ell, M >> 1) << odd)


def rank_native(n: int, w: int) -> int:
    N, m = 1 << n, 1 << (n - 1)
    assert n >= 2 and 0 <= w < N
    rstar = (N - 1) ^ (1 << (n - n // 2))
    if w == reverse_bits(rstar, n):
        return m - 1
    if w == rstar:
        return m
    pw = native_partner(w, n)
    rep = min(w, pw)
    k, odd = n // 2, n & 1
    M = 1 << k
    r = rep & (M - 1)
    c_bit = ((rep >> k) & 1) if odd else 0
    ell = rep >> (k + odd)
    has_pal = int(ell < (M >> 1))
    per_c = M - 1 - ell + has_pal
    idx = _lex_cum_before_ell(n, ell) + c_bit * per_c
    for d in range(1, k + 1):
        if (r >> (k - d)) & 1:
            rp0 = (r >> (k - d)) ^ 1
            low_d = reverse_bits(rp0, d)
            ell_high, ell_low = ell >> d, ell & ((1 << d) - 1)
            cmp_bonus = int(low_d >= ell_low) if has_pal else int(low_d > ell_low)
            idx += (1 << (k - d)) - 1 - ell_high + cmp_bonus
    return idx if w == rep else (N - 1 - idx)


def unrank_native(n: int, addr: int) -> int:
    N, m = 1 << n, 1 << (n - 1)
    assert n >= 2 and 0 <= addr < N
    rstar = (N - 1) ^ (1 << (n - n // 2))
    if addr == m - 1:
        return reverse_bits(rstar, n)
    if addr == m:
        return rstar
    is_partner = addr > m
    idx = (N - 1 - addr) if is_partner else addr
    k, odd = n // 2, n & 1
    M = 1 << k
    lo, hi = 0, M - 2
    while lo < hi:
        mid = (lo + hi + 1) >> 1
        if _lex_cum_before_ell(n, mid) <= idx:
            lo = mid
        else:
            hi = mid - 1
    ell = lo
    rem = idx - _lex_cum_before_ell(n, ell)
    has_pal = int(ell < (M >> 1))
    per_c = M - 1 - ell + has_pal
    c_bit = (rem // per_c) if odd else 0
    if odd:
        rem %= per_c
    r_prefix = 0
    for d in range(1, k + 1):
        rp0 = r_prefix << 1
        low_d = reverse_bits(rp0, d)
        ell_high, ell_low = ell >> d, ell & ((1 << d) - 1)
        cmp_bonus = int(low_d >= ell_low) if has_pal else int(low_d > ell_low)
        cnt0 = (1 << (k - d)) - 1 - ell_high + cmp_bonus
        if rem < cnt0:
            r_prefix = rp0
        else:
            rem -= cnt0
            r_prefix = rp0 | 1
    w = ((ell << (k + 1)) | (c_bit << k) | r_prefix) if odd else ((ell << k) | r_prefix)
    return native_partner(w, n) if is_partner else w



# Compiler-side pair reader from NEXUS §181, with P20.2 mirror register.
# SHA is called exclusively as the standard-library forward digest API.
def decode_transition(word: int, half_bits: int):
    mask=(1<<half_bits)-1
    u=word>>half_bits
    v=reverse_bits(word&mask, half_bits)
    g=u^v
    return u,v,g


def encode_transition(u: int, g: int, half_bits: int):
    mask=(1<<half_bits)-1
    assert 0<=u<=mask and 0<=g<=mask
    return (u<<half_bits)|reverse_bits(u^g,half_bits)


def audit_complete_small_rings():
    # Predicted algebraic law: all directed edges lie in the ring, and native
    # facing reverses non-loop edges, while paired loops complement.
    for n in range(2,7):
        M=1<<n
        by_g=[0]*M
        oriented_reversals=0
        complemented_loops=0
        for w in range(M*M):
            u,v,g=decode_transition(w,n)
            assert encode_transition(u,g,n)==w
            assert v==(u^g)
            by_g[g]+=1
            pf=native_partner(w,2*n)
            up,vp,gp=decode_transition(pf,n)
            assert gp==g
            if g:
                assert (up,vp)==(v,u)
                oriented_reversals+=1
            else:
                assert (up,vp)==(u^(M-1),u^(M-1))
                complemented_loops+=1
            addr=rank_native(2*n,w)
            assert unrank_native(2*n,addr)==w
            assert rank_native(2*n,pf)==M*M-1-addr
        assert all(x==M for x in by_g)
        assert oriented_reversals==M*(M-1)
        assert complemented_loops==M
        print('EXHAUSTIVE n=',n,'directed transitions=',M*M,
              'g classes=',M,'class cardinality=',M,
              'native pairs per g=',M//2,'RUNS')


def forward_digest_reader(message: bytes):
    h=int.from_bytes(hashlib.sha256(message).digest(),'big')
    u,v,g=decode_transition(h,128)
    assert encode_transition(u,g,128)==h
    assert (u^g)==v
    p=native_partner(h,256)
    up,vp,gp=decode_transition(p,128)
    assert gp==g
    if g:
        assert (up,vp)==(v,u)
    else:
        assert (up,vp)==(u^((1<<128)-1),u^((1<<128)-1))
    addr=rank_native(256,h)
    assert unrank_native(256,addr)==h
    paired_addr=rank_native(256,p)
    assert paired_addr==(1<<256)-1-addr
    return {'message':repr(message),'SHA256':f'{h:064x}',
            'u':f'{u:032x}','v':f'{v:032x}','g':f'{g:032x}',
            'ring_addr':f'{addr:064x}', 'faced_ring_addr':f'{paired_addr:064x}',
            'face_class':'reverse edge' if g else 'complemented loop'}



def direct_address_read(message: bytes):
    # SHA is a FORWARD mapping to the numeric ring ADDRESS.
    address=int.from_bytes(hashlib.sha256(message).digest(),'big')
    word=unrank_native(256,address)  # This is the compiler-side read.
    assert rank_native(256,word)==address
    u,v,g=decode_transition(word,128)
    assert encode_transition(u,g,128)==word
    assert v==u^g and u==v^g
    mate_address=((1<<256)-1)^address
    mate_word=unrank_native(256,mate_address)
    assert mate_word==native_partner(word,256)
    u2,v2,g2=decode_transition(mate_word,128)
    assert g2==g
    assert (u2,v2)==((v,u) if g else (u^((1<<128)-1),)*2)
    return {
       'SHA_ADDRESS': f'{address:064x}',
       'R256_SLOT_WORD': f'{word:064x}',
       'INSTRUCTION_START': f'{u:032x}',
       'INSTRUCTION_DELTA_XOR': f'{g:032x}',
       'INSTRUCTION_END': f'{v:032x}',
       'FACE_ADDRESS': f'{mate_address:064x}',
       'FACE_RING_WORD': f'{mate_word:064x}',
       'FACE_TYPE': 'RETURN EDGE' if g else 'COMPLEMENTED ZERO-ROUTE',
       'UNNECESSARY_EXTRA_RANK': f'{rank_native(256,address):064x}',
    }


def main():
    # Exhaustive native §181 / P20.2 ring algebra, independent of SHA.
    audit_complete_small_rings()
    for message in (b'',b'abc',b'NEXUS_RING_INTERFACE',bytes(range(32))):
       print('\nMESSAGE', repr(message))
       for k,v in direct_address_read(message).items(): print(' ',k,v)
    print('\nRUNS: HASH->ADDRESS->UNRANK->(START,DELTA,END); RETURN->ADDRESS.')
    print('OPEN: Relation of selected transition to original message semantics.')

if __name__=='__main__':
    main()
