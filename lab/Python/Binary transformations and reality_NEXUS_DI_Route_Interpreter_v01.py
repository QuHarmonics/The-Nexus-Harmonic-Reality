"""NEXUS DI route interpreter: exact native-ring frame / continue / facing.

    Source: nested_ring_beyond_2bit.xlsx / 'DI chain'.
    No global lookup required to decode a word; each recursion reduces the width by 2.

    This is an exact COMBINATORIAL compiler/decompiler.  The CAST demo illustrates
    provenance-independent compatibility; it is NOT a physical protein predictor.
"""
from __future__ import annotations
from dataclasses import dataclass
from collections import Counter
from typing import Optional


def complement(w: str) -> str:
    return ''.join('1' if b == '0' else '0' for b in w)


def facing(w: str) -> str:
    return complement(w) if w == w[::-1] else w[::-1]


def representative(w: str) -> str:
    return min(w, facing(w))


@dataclass(frozen=True)
class Step:
    verb: str
    word: str
    provider: Optional[str]


def back_one(word: str) -> Step:
    """Return the single local parent operation; never search the ring."""
    assert word and set(word) <= {'0', '1'}
    if len(word) <= 2:
        if word != representative(word):
            return Step('REFLECT', word, representative(word))
        return Step('BASE', word, None)
    if word != representative(word):
        return Step('REFLECT', word, representative(word))
    middle = word[1:-1]
    if word[0] == '0' and word[-1] == '1':
        return Step('FRAME_ANY', word, middle)
    if word[0] == '0' and word[-1] == '0':
        if middle == representative(middle):
            return Step('FRAME_KIND', word, middle)
        a = complement(middle)
        assert a == representative(a), (word, a)
        return Step('CONTINUE_COMPLEMENT', word, a)
    if word[0] == '1' and word[-1] == '1':
        assert middle == representative(middle), (word, middle)
        return Step('CONTINUE_REVERSAL', word, middle)
    raise AssertionError(('Unclassified representative', word))


def forward(step: Step) -> str:
    """Compile a local operation and its provider back to the output word."""
    op, p = step.verb, step.provider
    if op == 'BASE': return step.word
    if op == 'REFLECT': return facing(p)
    if op == 'FRAME_ANY': return '0' + p + '1'
    if op == 'FRAME_KIND':
        assert p == representative(p)
        return '0' + p + '0'
    if op == 'CONTINUE_REVERSAL': return '1' + p + '1'
    if op == 'CONTINUE_COMPLEMENT': return '0' + complement(p) + '0'
    raise ValueError(op)


def trace(word: str) -> list[Step]:
    """Trace all dependencies down to first frame/base; includes reflection."""
    steps=[]
    while True:
        x=back_one(word)
        assert forward(x) == word, (word,x)
        steps.append(x)
        if x.verb in ('BASE', 'FRAME_ANY', 'FRAME_KIND'):
            break
        word=x.provider
    return steps


def depth_root(word: str) -> tuple[int, str]:
    steps=trace(word)
    root=steps[-1].word
    depth=sum(x.verb.startswith('CONTINUE') for x in steps)
    return depth, root


def build_native_ring(n: int) -> list[str]:
    used=set(); reps=[]
    for k in range(1 << n):
        w=format(k, f'0{n}b')
        if w in used: continue
        r=representative(w)
        used.update((r, facing(r)))
        reps.append(r)
    assert len(reps)==(1 << (n-1)), n
    created=[facing(w) for w in reversed(reps)]
    if n == 1:
        return reps + created
    return reps[:-1] + [created[0], reps[-1]] + created[1:]


def verify_workbook(path: str):
    # The spreadsheet is read only to VERIFY independently generated routes.
    from artifact_tool import Blob, SpreadsheetFile
    wb=SpreadsheetFile.import_xlsx(Blob.load(path))
    values=wb.worksheets.get_item('DI chain').get_range('A5:P2050').values
    rows=[r for r in values if isinstance(r[0], int)]
    table={}
    for r in rows:
        n,pos,word,half,other,partner,_,frame,middle,provider,_,_,_,depth,root,_=r
        table[n,pos]=(word,half,other,partner,provider,depth,root)
    errors=[]; counts={}
    for n in range(1,11):
        ring=build_native_ring(n)
        ops=Counter()
        for pos,word in enumerate(ring):
            assert word==table[n,pos][0], ('native-order',n,pos,word,table[n,pos][0])
            step=back_one(word)
            d,r=depth_root(word)
            _,_,other,partner,provider,d_sheet,r_sheet=table[n,pos]
            assert facing(word)==partner and ring[len(ring)-1-pos]==partner
            assert (d,r)==(d_sheet,r_sheet), ('root-depth',n,pos,word,(d,r),(d_sheet,r_sheet))
            predicted={
                'BASE':None,
                'REFLECT':'reflection of the facing rep',
                'FRAME_ANY':'0.m.1 (any word of ring L-2)',
                'FRAME_KIND':'0.a.0 (rep of ring L-2)',
                'CONTINUE_REVERSAL':'F reversal branch: 1 a 1',
                'CONTINUE_COMPLEMENT':'F complement branch: 0 C(a) 0'
            }[step.verb]
            # Spreadsheet's R1/R2 base partners have no specified provider.
            if n>2: assert predicted==provider,(n,pos,word,predicted,provider)
            ops[step.verb]+=1
        counts[n]=ops
        assert all(forward(s)==s.word for w in ring for s in trace(w))
    return len(rows), counts


@dataclass(frozen=True)
class Offered:
    """An illustrative local input: previous identity retained separately from usable word."""
    source: str
    word: str
    arrival: int


def cast_and_frame(items: list[Offered], want_width: int) -> list[tuple]:
    """Accept ANY same-width bitword at the local 0.m.1 interface.

    Items are supplied by local arrival time. No search for a specific source.
    The FRAME_ANY operation makes a new root; provenance can still be logged.
    """
    log=[]
    for x in sorted(items, key=lambda t: t.arrival):
        if len(x.word) != want_width: continue
        result=forward(Step('FRAME_ANY', '', x.word))
        assert depth_root(result)==(0,result)
        log.append((x.arrival,x.source,x.word,result,'new root'))
    return log


def main():
    import os
    workbook='/mnt/data/nested_ring_beyond_2bit.xlsx'
    if os.path.exists(workbook):
        count, stats=verify_workbook(workbook)
        print(f'EXACT DI SHEET AGREEMENT: {count:,}/{count:,} words (R1-R10): native order, facing, provider, root, depth')
    else:
        print('Workbook not present: running independent tests only.')
        stats={}
    print('\nALL REPRESENTATIVE ROUTES / RING DEPTHS:')
    for n in (4,6,8,10,12,16):
        ring=build_native_ring(n)
        reps=[w for w in ring if w==representative(w)]
        c=Counter(back_one(w).verb for w in reps)
        depth=Counter(depth_root(w)[0] for w in reps)
        assert c['FRAME_ANY'] == (1 << (n-2))
        assert c['FRAME_KIND'] == (1 << (n-3))
        assert c['CONTINUE_REVERSAL'] + c['CONTINUE_COMPLEMENT'] == (1 << (n-3))
        assert sum(c.values()) == len(reps)
        print(f'R{n:2d}: reps={len(reps):6d}, any={c["FRAME_ANY"]:6d}, kind={c["FRAME_KIND"]:6d}, '
              f'continuation={c["CONTINUE_REVERSAL"]+c["CONTINUE_COMPLEMENT"]:6d}, depth={dict(sorted(depth.items()))}')
    print('\nCAST / PROVENANCE EXAMPLE (mathematical interface, not metabolic chemistry):')
    for row in cast_and_frame([
        Offered('source_A', '0110', arrival=4),
        Offered('source_B', '1011', arrival=2),
        Offered('source_C', '0110', arrival=8),
        Offered('wrong_width', '101', arrival=1),
    ], want_width=4):
        print(' t=%d, %s offers %s -> frame %s (%s)'%row)
    w='010010'
    print('\nTRACE nested continuation example:')
    for step in trace(w): print(' ',step.verb,step.word,'<=',step.provider)
    print(' depth/root:',depth_root(w))
    print('\nINTERPRETATION: exact structural CAST and route history; no encoded biological matching or rate law.')


if __name__=='__main__': main()
