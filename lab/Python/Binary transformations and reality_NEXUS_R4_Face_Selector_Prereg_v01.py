"""NEXUS R4 four-residue face selector: predeclared algebra and evaluation interface.

Python >=3.8; standard library only; no structural data in the prediction path.
INPUT JSON schema: {"records":[{
  "id":"protein/crease", "sequence_carbon_bits":"010101...", 
  "old_end":integer_0_based, "new_start":integer_0_based,
  "observed_shift":integer  # truth only, NEVER read by predict()
}]}

The 0/1 sequence MUST be fixed by a predeclared sequence-only R2 atom-byte
reader, not derived from contacts or the target coordinates. If it is a
hydrophobicity label or structural contact mask, the result is not a primitive
R2 decompile or an independent test. No protein benchmark files shipped here.

Freeze: take exactly 4 bits outward from the crease on each run, in that
orientation; require each word to belong to the cyclic orbit of 1100.
Compare the new word to P4(old) using only cyclic phase. Predict a MOD-4
seam shift; do not invent the turn/block-lane offset.

Note that physical meaning of P4 complementing the target face is a falsifiable
assumption, not a conclusion of the algebra.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path

def reverse_word(x, bits):
    return int(f'{x:0{bits}b}'[::-1], 2)

def native_partner(x, bits):
    rev = reverse_word(x, bits)
    return (x ^ ((1 << bits) - 1)) if rev == x else rev

def expand_r2(x):
    return (x << 2) | native_partner(x, 2)

def rotate4_left(x, steps):
    k = steps % 4
    return ((x << k) | (x >> (4-k))) & 15 if k else x

# Clockwise phase convention frozen as 1100,1001,0011,0110.
FACE_ORBIT = tuple(rotate4_left(0b1100, i) for i in range(4))
FACE_PHASE = {w: i for i, w in enumerate(FACE_ORBIT)}
assert FACE_ORBIT == (0b1100, 0b1001, 0b0011, 0b0110)

def from_sequence_bits(bits, old_end, new_start):
    """Read exactly 4 residues on each side, crease outward; NO searching."""
    if any(c not in '01' for c in bits):
        raise ValueError('The whole sequence must be a binary 0/1 string')
    if not(3 <= old_end < new_start and new_start+3 < len(bits)):
        raise ValueError('Both four-residue windows must lie within the sequence')
    old = int(''.join(bits[old_end-k] for k in range(4)), 2)
    new = int(''.join(bits[new_start+k] for k in range(4)), 2)
    return old, new

def predict(bits, old_end, new_start):
    """All predictions are independent of the observed seam shift."""
    old, new = from_sequence_bits(bits, old_end, new_start)
    output={'old_face':f'{old:04b}', 'new_face':f'{new:04b}',
            'bound':old in FACE_PHASE and new in FACE_PHASE}
    if not output['bound']:
        output['predicted_shift_mod4'] = None
        output['reason'] = 'face word outside four-word orbit: UNBOUND'
        return output
    want = native_partner(old, 4)
    shift = (FACE_PHASE[want] - FACE_PHASE[new]) % 4
    assert rotate4_left(new,shift)==want
    output.update(predicted_shift_mod4=shift, reason='P4 phase alignment')
    return output

def evaluate(records):
    rows=[]
    for rec in records:
        p=predict(rec['sequence_carbon_bits'], rec['old_end'], rec['new_start'])
        observed=rec.get('observed_shift',None)
        result={'id':rec['id'], **p}
        if observed is not None:
            if not isinstance(observed,int):
                raise ValueError('observed_shift must be integer')
            result['truth_shift_mod4'] = observed%4
            result['p4_phase_hit'] = (p['predicted_shift_mod4']==observed%4) if p['bound'] else None
            result['zero_baseline_hit'] = (observed%4==0)
            result['within_one_residue'] = None  # requires absolute turn/block shift
        rows.append(result)
    return rows

def audit():
    print('R2 expanded word -> native P4 and cyclic phase')
    for x in range(4):
        w=expand_r2(x)
        q=native_partner(w,4)
        rhs=expand_r2(native_partner(x,2))
        assert w in FACE_PHASE
        assert q==rhs== (w ^ 0b1111) == rotate4_left(w,2)
        print(f'  R2 {x:02b} -> R4 {w:04b} -> P4 {q:04b}; '
              f'phase {FACE_PHASE[w]} -> {FACE_PHASE[q]}')
    assert set(FACE_ORBIT)=={expand_r2(x) for x in range(4)}
    assert len(FACE_PHASE)==4
    for a in FACE_ORBIT:
        for b in FACE_ORBIT:
            k=(FACE_PHASE[native_partner(a,4)]-FACE_PHASE[b])%4
            assert rotate4_left(b,k)==native_partner(a,4)
            assert sum(rotate4_left(b,z)==native_partner(a,4) for z in range(4))==1
    assert len([(a,b) for a in FACE_ORBIT for b in FACE_ORBIT])==16
    assert {x for x in range(16) if x.bit_count()==2} == set(FACE_ORBIT)|{0b0101,0b1010}
    # No learned motif assignment: outside the declared orbit is explicitly unbound.
    demo='0000001100001100000'
    assert not predict(demo, 6, 11)['bound'] or isinstance(predict(demo,6,11)['predicted_shift_mod4'],int)
    # Verify the prediction is independent of truth labels.
    r={'id':'synthetic_algebra','sequence_carbon_bits':'00001100000000110000',
       'old_end':7,'new_start':14}
    p=predict(r['sequence_carbon_bits'],r['old_end'],r['new_start'])
    p0=evaluate([{**r,'observed_shift':0}])[0]
    p1=evaluate([{**r,'observed_shift':3}])[0]
    assert p0['predicted_shift_mod4']==p1['predicted_shift_mod4']==p['predicted_shift_mod4']
    print('PASS: 4 expanded words, 4 P4 equalities, 16 unique phase registrations')
    print('PASS: two additional balanced words (0101,1010) explicitly excluded')
    print('PASS: held-out structural labels cannot change the predictor')
    print('LIMIT: no mapping from residue chemistry to carbon_bits proved here')
    print('LIMIT: phase modulo four is not an absolute contact-register prediction')

if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--input',type=Path,help='Optional design/landing JSON in frozen schema')
    opts=parser.parse_args()
    audit()
    if opts.input:
        records=json.loads(opts.input.read_text(encoding='utf-8'))['records']
        rows=evaluate(records)
        print('\nEVALUATION (all records, no silent exclusions)')
        for row in rows:
            print(json.dumps(row,sort_keys=True))
        measured=[r for r in rows if 'truth_shift_mod4' in r]
        bound=[r for r in measured if r['bound']]
        print('N_ALL',len(rows),'N_SCORED',len(measured),'N_BOUND',len(bound),
              'N_UNBOUND',len(measured)-len(bound))
        if measured:
            print('BASELINE_MOD4',sum(r['zero_baseline_hit'] for r in measured),'/',len(measured))
        if bound:
            print('P4_MOD4_BOUND',sum(r['p4_phase_hit'] for r in bound),'/',len(bound))
            print('P4_MOD4_ALL',sum(r['p4_phase_hit'] for r in bound),'/',len(measured))
    else:
        print('DATA STATUS: no design-set or E. coli crease truth tables were supplied.')
        print('No protein accuracy or creator improvement is claimed.')
