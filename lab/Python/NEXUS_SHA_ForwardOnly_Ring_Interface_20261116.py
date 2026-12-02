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


def read_forward(message: bytes) -> dict:
    """Only SHA call is hashlib.sha256(message).digest()."""
    n = 8 * len(message)
    assert n >= 2, 'Use nonempty byte-aligned source; empty message can still be read in R256.'
    x = int.from_bytes(message, 'big')
    h = int.from_bytes(hashlib.sha256(message).digest(), 'big')
    source_addr = rank_native(n, x)
    destination_addr = rank_native(256, h)
    # Compile the interface as a transition between RING ADDRESSES, not bit words.
    pair = (source_addr << 256) | destination_addr
    edge_addr = rank_native(n + 256, pair)
    recovered_pair = unrank_native(n + 256, edge_addr)
    source_return = recovered_pair >> 256
    destination_return = recovered_pair & ((1 << 256) - 1)
    assert source_return == source_addr and destination_return == destination_addr
    assert unrank_native(n, source_return) == x
    assert unrank_native(256, destination_return) == h
    # Native-facing geometry of the DIGEST itself (P20.2).
    left = h >> 128
    right = h & ((1 << 128) - 1)
    g = left ^ reverse_bits(right, 128)
    faced_left = left ^ (g if g else ((1 << 128) - 1))
    faced_h = native_partner(h, 256)
    assert faced_left == faced_h >> 128
    assert rank_native(256, faced_h) == (1 << 256) - 1 - destination_addr
    assert rank_native(n + 256, native_partner(pair, n + 256)) == (1 << (n + 256)) - 1 - edge_addr
    return {
        'message': message.hex(), 'bits': n,
        'digest': f'{h:064x}',
        'source_address': f'{source_addr:0{n//4}x}',
        'destination_address': f'{destination_addr:064x}',
        'mirror_register_g': f'{g:032x}',
        'edge_address': f'{edge_addr:0{(n+256)//4}x}',
        'edge_width': n + 256,
        'return': 'PASS',
    }


def main():
    # Prove native rank/unrank on small complete rings.
    for n in range(2, 12):
        for a in range(1 << n):
            w = unrank_native(n, a)
            assert rank_native(n, w) == a
            assert unrank_native(n, ((1 << n) - 1 - a)) == native_partner(w, n)
    print('NATIVE C18 ALL-ADDRESS AUDIT n=2..11: RUNS')
    # Fixed forward-only test vectors. No candidate search or inverse hash calls.
    examples = [b'abc', b'NEXUS_RING_INTERFACE', bytes(range(32))]
    for message in examples:
        item = read_forward(message)
        print('\nMESSAGE_HEX       ', item['message'])
        print('SOURCE_BITS       ', item['bits'])
        print('SHA256_HEX        ', item['digest'])
        print('SOURCE_RING_ADDR  ', item['source_address'])
        print('OUTPUT_R256_ADDR  ', item['destination_address'])
        print('MIRROR_G_128      ', item['mirror_register_g'])
        print(f'EDGE_R{item["edge_width"]}_ADDR ', item['edge_address'])
        print('EDGE_RETURN       ', item['return'])
    # Does hashing commute with native facing of the source? One counterexample
    # suffices to show that the global intertwining relation is not an identity.
    x = b'abc'; nx = 24; source_word = int.from_bytes(x,'big')
    faced_message = native_partner(source_word,nx).to_bytes(3,'big')
    hx = int.from_bytes(hashlib.sha256(x).digest(),'big')
    hface = int.from_bytes(hashlib.sha256(faced_message).digest(),'big')
    is_intertwined = hface == native_partner(hx,256)
    print('\nSOURCE_FACING_TEST')
    print('ORIGINAL_MESSAGE   ',x.hex())
    print('FACED_MESSAGE      ',faced_message.hex())
    print('H(FACE_SOURCE)     ',f'{hface:064x}')
    print('FACE(H(SOURCE))    ',f'{native_partner(hx,256):064x}')
    print('SHA_P_COMMUTES     ',is_intertwined)
    assert not is_intertwined
    # Distinguish zero-length domain from output: even empty hashes forward to R256.
    empty_digest = int.from_bytes(hashlib.sha256(b'').digest(), 'big')
    empty_addr = rank_native(256, empty_digest)
    assert unrank_native(256, empty_addr) == empty_digest
    print('\nEMPTY_MESSAGE_R256_ADDRESS',f'{empty_addr:064x}')
    print('RUNS: SHA forward-only; native read, return, facing, edge interface')

if __name__ == '__main__':
    main()
