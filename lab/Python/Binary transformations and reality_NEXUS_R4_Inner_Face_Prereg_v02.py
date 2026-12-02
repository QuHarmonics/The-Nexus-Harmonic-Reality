"""NEXUS R4 inner-face register selector, preregistered v0.2.

A sequence-first, phase-MOD-4 experiment. No structures or contact truth in
predict(). IMPORTANT: this is not a complete protein fold/contact predictor.

Input JSON:
{
 "records": [{
   "id": "protein_accession/crease_unique_id",
   "sequence": "M...",            # 20-letter one-char AA sequence, OR
   "sequence_carbon_bits": "010...", # separately supplied fixed chemical reader
   "old_start": 0, "old_end": 17,
   "new_start": 22, "new_end": 39,
   "observed_shift": -2         # OPTIONAL held-out label, not seen by predict()
 }]
}

The old/new run boundaries must be obtained from a PREDECLARED sequence-only
method, not contact labels or observed secondary structure. If structural
information picked the runs/pair, report as 'conditional registration only'.

Design choices are FROZEN: carbon set A C F I L M P V is historical input;
old face: positions 0..3 backward from earlier run end;
new face: positions 4..7 forward from incoming run start (past its cap);
require both 4-bit windows be cyclic rotations of 1100; native P4 predicts
phase modulo 4. Never pick a later/earlier/better window using truth.

This rule is informed by previous design and original E. coli landing; no
claims may be based on re-running it against those exposed proteins.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path

AMINO_ACIDS = frozenset('ACDEFGHIKLMNPQRSTVWY')
CARBON_SET = frozenset('ACFILMPV')
OLD_FACE_OFFSET = 0
NEW_FACE_OFFSET = 4
WINDOW = 4

def reverse_word(x: int, bits: int) -> int:
    return int(format(x, f'0{bits}b')[::-1], 2)

def native_partner(x: int, bits: int) -> int:
    j = reverse_word(x, bits)
    return (x ^ ((1 << bits) - 1)) if j == x else j

def rotate4(x: int, steps: int) -> int:
    k = steps % 4
    return ((x << k) | (x >> (4-k))) & 15 if k else x

FACE_WORDS = tuple(rotate4(0b1100, i) for i in range(4))
PHASE = {w: idx for idx,w in enumerate(FACE_WORDS)}
assert FACE_WORDS == (12, 9, 3, 6)

def bits_for_record(rec: dict) -> str:
    has_aa = 'sequence' in rec
    has_bits = 'sequence_carbon_bits' in rec
    if not (has_aa or has_bits):
        raise ValueError('supply sequence and/or precomputed sequence_carbon_bits')
    if has_aa:
        seq = rec['sequence'].upper()
        if not seq or any(a not in AMINO_ACIDS for a in seq):
            raise ValueError('sequence must use the 20 standard one-letter AAs')
        mapped = ''.join('1' if aa in CARBON_SET else '0' for aa in seq)
    if has_bits:
        bits = rec['sequence_carbon_bits']
        if not bits or any(c not in '01' for c in bits):
            raise ValueError('sequence_carbon_bits must be 0/1 only')
        if has_aa and mapped != bits:
            raise ValueError('sequence_carbon_bits disagree with frozen carbon set')
        return bits
    return mapped

def read_pair(bits: str, old_start: int, old_end: int,
              new_start: int, new_end: int, old_offset: int, new_offset: int):
    n = len(bits)
    coords = (old_start, old_end, new_start, new_end)
    if any(not isinstance(v,int) for v in coords):
        raise ValueError('run boundaries must be integers')
    if not (0<=old_start<=old_end<new_start<=new_end<n):
        raise ValueError('two distinct ordered runs must be entirely in sequence')
    if old_offset + WINDOW - 1 > old_end-old_start or new_offset + WINDOW - 1 > new_end-new_start:
        return None
    old = int(''.join(bits[old_end-old_offset-k] for k in range(WINDOW)), 2)
    new = int(''.join(bits[new_start+new_offset+k] for k in range(WINDOW)), 2)
    return old,new

def selector(pair):
    if pair is None:
        return {'bound': False, 'shift_mod4': None, 'reason': 'run shorter than fixed reader window'}
    old,new=pair
    result={'old_face':f'{old:04b}','new_face':f'{new:04b}',
            'bound':old in PHASE and new in PHASE}
    if not result['bound']:
        result.update(shift_mod4=None,reason='outside frozen R4 face orbit')
        return result
    target=native_partner(old,4)
    phase=(PHASE[target]-PHASE[new])%4
    assert rotate4(new,phase)==target
    result.update(shift_mod4=phase, reason='sequence-only native P4 phase match')
    return result

def predict(rec: dict):
    bits=bits_for_record(rec)
    args=tuple(rec[k] for k in ('old_start','old_end','new_start','new_end'))
    inner=selector(read_pair(bits,*args,old_offset=OLD_FACE_OFFSET,new_offset=NEW_FACE_OFFSET))
    cap=selector(read_pair(bits,*args,old_offset=0,new_offset=0))
    return {'id':rec['id'], 'inner':inner, 'cap_control':cap,
            'sequence_length':len(bits)}

def evaluate(records):
    rows=[]
    ids=set()
    for rec in records:
        if rec['id'] in ids:
            raise ValueError(f'duplicate crease ID: {rec["id"]}')
        ids.add(rec['id'])
        out=predict(rec)
        if 'observed_shift' in rec:
            true=rec['observed_shift']
            if not isinstance(true,int) or isinstance(true,bool):
                raise ValueError('observed_shift must be integer')
            out['truth_mod4']=true%4
            for key in ('inner','cap_control'):
                out[key]['hit']= (out[key]['shift_mod4']==true%4) if out[key]['bound'] else None
            out['zero_phase_hit']=(true%4==0)
        rows.append(out)
    return rows

def count_report(rows):
    labelled=[r for r in rows if 'truth_mod4' in r]
    print('RECORDS_TOTAL',len(rows),'LABELLED',len(labelled))
    print('RULE_LABEL', 'v0.2--old positions 0..3, new positions 4..7 from crease')
    for name in ('inner','cap_control'):
        bound=[r for r in rows if r[name]['bound']]
        scored=[r for r in labelled if r[name]['bound']]
        hits=sum(r[name]['hit'] for r in scored)
        print(name.upper(), 'BOUND_ALL',len(bound),'/',len(rows),
              'BOUND_LABELLED',len(scored),'/',len(labelled),
              'PHASE_HITS',hits,'/',len(scored),'ALL_LABELLED_HITS',hits,'/',len(labelled))
    if labelled:
        print('ZERO_MOD4_BASELINE',sum(r['zero_phase_hit'] for r in labelled),'/',len(labelled))
    else:
        print('NO HELD-OUT LABELS SUPPLIED; NOTHING ABOUT PROTEIN ACCURACY MEASURED')

def audit():
    print('NEXUS R4 INNER FACE PRE-REGISTERED RULE v0.2')
    assert set(FACE_WORDS)=={(x<<2)|native_partner(x,2) for x in range(4)}
    assert all(native_partner(w,4)==rotate4(w,2) for w in FACE_WORDS)
    assert all((w.bit_count()==2 and sum(((w>>p)&1)!=((w>>((p+1)%4))&1) for p in range(4))==2)
               for w in FACE_WORDS)
    for old in FACE_WORDS:
        for new in FACE_WORDS:
            q=selector((old,new))
            assert q['bound'] and sum(rotate4(new,s)==native_partner(old,4) for s in range(4))==1
            assert rotate4(new,q['shift_mod4'])==native_partner(old,4)
    assert len({(a,b) for a in FACE_WORDS for b in FACE_WORDS})==16
    # Purely synthetic fixture verifying reader addressing, not a protein result.
    fixture=['0']*32
    for off,b in enumerate('0011'):
        fixture[11-off]=b
        fixture[16+off]=b
    for off,b in enumerate('1100'):
        fixture[11-4-off]=b
        fixture[16+4+off]=b
    bits=''.join(fixture)
    r={'id':'mechanical_fixture','sequence_carbon_bits':bits,
       'old_start':0,'old_end':11,'new_start':16,'new_end':27}
    cap=read_pair(bits,0,11,16,27,0,0)
    inner=read_pair(bits,0,11,16,27,0,4)
    assert (cap,inner)==((3,3),(3,12)),(cap,inner)
    a=predict(r)
    b=predict({**r,'observed_shift':3})
    assert a==b # prediction must not read observed_shift
    assert a['inner']['bound']
    bad={**r,'new_end':20}
    assert not predict(bad)['inner']['bound']
    print('NATIVE INHERITANCE/AUTOMATIC OVERRIDE CHECK')
    for n in (2,4,6,8):
        mask=(1<<n)-1
        hits=0
        for x in range(1<<n):
            e=(x<<n)|native_partner(x,n)
            lifted=(native_partner(x,n)<<n)|x
            whole=native_partner(e,2*n)
            assert whole==(e^((1<<(2*n))-1))
            agrees=whole==lifted
            assert agrees==(native_partner(x,n)==(x^mask))
            hits+=agrees
        assert hits==2**(n//2+1)
        print(f'  LEN {n:>2} -> {2*n:>2}: lifted inner P == native whole P on '
              f'{hits}/{1<<n} words')
    x=0b0001
    e=(x<<4)|native_partner(x,4)
    whole=native_partner(e,8)
    lift=(native_partner(x,4)<<4)|x
    assert (e,whole,lift)==(0b00011000,0b11100111,0b10000001)
    print('  Witness R4 0001: E4=00011000, P8(E4)=11100111, E4(P4)=10000001')
    print('  NOTE: R2 -> R4 lift identity is special, NOT universal inheritance')
    print('PASS: full native R2/R4 identity and 16 deterministic phase pairs')
    print('PASS: earlier helix end stays 0..3; incoming helix shifts to 4..7')
    print('PASS: short runs UNBOUND, truth does not enter predictor')
    print('PREVIOUS LANDING IS EXPOSED: FRESH HOLDOUT ONLY')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input',type=Path,help='JSON records per frozen schema')
    opts=parser.parse_args()
    audit()
    if opts.input:
        records=json.loads(opts.input.read_text(encoding='utf8'))['records']
        rows=evaluate(records)
        for r in rows: print(json.dumps(r,sort_keys=True))
        count_report(rows)
    else:
        print('NO DESIGN/LANDING FILE PROVIDED: algebra-only audit executed')
