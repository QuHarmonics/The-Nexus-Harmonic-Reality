#!/usr/bin/env python3
"""NEXUS real-sequence -> HP -> native honeycomb turn-reader test.

Stage 1: python NEXUS_TC5b_gene_to_turn_test.py seal
Stage 2: python NEXUS_TC5b_gene_to_turn_test.py score 1L2Y.pdb

Seal stage MUST precede obtaining/reading coordinates. Standard library only.
Protein sequence is published peptide TC5b, NOT claimed to be an identified DNA gene.
"""
import collections
import hashlib
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
SEAL_PATH = HERE / 'NEXUS_TC5b_prediction_seal.json'
SEQUENCE = 'NLYIQWLKDGGPSSGRPPPS'  # 20 residues, BMRB 5292 and PDB 1L2Y
PDB_ID = '1L2Y'
# Fixed 2-class HP coding including G and P in H, from standard HP example table.
H_SET = frozenset('ACGILMFPWYV')
HP = ''.join('H' if a in H_SET else 'P' for a in SEQUENCE)
TURN_COUNT = len(SEQUENCE) - 2
# Honeycomb bond unit vectors: equal lengths, headings change +/-60 degrees.
DIRECTIONS = ((2, 0), (1, 1), (-1, 1), (-2, 0), (-1, -1), (1, -1))
# Compare only spatial contacts between residues at least 3 positions apart.
MIN_SEPARATION = 3
CA_DISTANCE_ANG = 8.0
NMR_FRACTION = 0.5
PREDICTION_K = 8


def path_for_turn_word(word, nbits):
    x, y, heading = 0, 0, 0
    pts = [(x, y)]
    x += 2
    pts.append((x, y))
    visited = {(0, 0), (x, y)}
    for index in range(nbits):
        digit = (word >> (nbits - 1 - index)) & 1
        heading = (heading + (1 if digit else -1)) % 6
        dx, dy = DIRECTIONS[heading]
        x += dx; y += dy
        if (x, y) in visited:
            return None
        visited.add((x, y))
        pts.append((x, y))
    assert len(pts) == nbits + 2
    return pts


def candidate_pairs():
    return [(i, j) for i in range(len(SEQUENCE)) for j in range(i + MIN_SEPARATION, len(SEQUENCE))
            if HP[i] == 'H' and HP[j] == 'H']


def hh_contacts(pts, eligible):
    locations = {p: i for i,p in enumerate(pts)}
    contacts = []
    for i,j in eligible:
        x,y = pts[i]
        # Two nonconsecutive residues are in contact if honeycomb nearest-neighbors.
        if any(locations.get((x+dx,y+dy)) == j for dx,dy in DIRECTIONS):
            contacts.append((i,j))
    return contacts


def reverse_bits(word, n):
    return int(f'{word:0{n}b}'[::-1], 2)


def native_partner(word, n):
    r = reverse_bits(word,n)
    return r if r != word else word ^ ((1<<n)-1)


def count_reps_below(bound,n):
    # Digit DP over mirrored pairs; exact native-ring rank without ring enumeration.
    bits = [(bound >> (n-1-i)) & 1 for i in range(n)]
    state = {(0,0,0,0):1}
    sign = lambda x,y:(x>y)-(x<y)
    for i in range(n//2):
        j=n-1-i; nxt={}
        for (hi,lo,mir,lz),cnt in state.items():
            for a in (0,1):
                for b in (0,1):
                    h=hi if hi else sign(a,bits[i])
                    l=sign(b,bits[j]) if b!=bits[j] else lo
                    m=mir if mir else sign(a,b)
                    key=(h,l,m,(int(a==0) if i==0 else lz))
                    nxt[key]=nxt.get(key,0)+cnt
        state=nxt
    if n%2:
        i=n//2;nxt={}
        for (hi,lo,mir,lz),cnt in state.items():
            for b in (0,1):
                h=hi if hi else sign(b,bits[i]);key=(h,lo,mir,int(b==0) if n==1 else lz)
                nxt[key]=nxt.get(key,0)+cnt
        state=nxt
    return sum(cnt for (hi,lo,mir,lz),cnt in state.items()
               if (hi if hi else lo)<0 and (mir<0 or mir==0 and lz))


def native_rank(word,n):
    companion=native_partner(word,n)
    representative=min(word,companion)
    index=count_reps_below(representative,n)
    half=1<<(n-1)
    if word==representative:
        return half if index==half-1 else index
    return half-1 if index==half-1 else (1<<n)-1-index


def seal():
    # Reproduce the documented native honeycomb enumeration before folding.
    expected={2:4,3:8,4:16,5:30,6:58,7:112,8:216,9:406,10:776}
    for m,count in expected.items():
        actual=sum(path_for_turn_word(w,m) is not None for w in range(1<<m))
        assert actual==count,(m,actual,count)
    eligible=candidate_pairs()
    scores=collections.Counter()
    optimal_words=[]
    best=-1
    valid=0
    contact_counts=collections.Counter()
    for word in range(1<<TURN_COUNT):
        pts=path_for_turn_word(word,TURN_COUNT)
        if pts is None: continue
        valid+=1
        contacts=hh_contacts(pts,eligible)
        score=len(contacts)
        scores[score]+=1
        if score>best:
            best=score
            optimal_words=[word]
            contact_counts=collections.Counter(contacts)
        elif score==best:
            optimal_words.append(word)
            contact_counts.update(contacts)
    # Rank by frequency over all best-score paths, breaking ties by residue index.
    ranked=sorted(eligible,key=lambda pair:(-contact_counts[pair],pair))
    predicted=ranked[:PREDICTION_K]
    top_word=min(optimal_words)
    ans={
        'pdb_id':PDB_ID,
        'protein_name':'Trp-cage miniprotein TC5b',
        'sequence':SEQUENCE,
        'sequence_source':'BMRB 5292; RCSB PDB 1L2Y',
        'dna_sequence':'NOT KNOWN FOR THIS CHEMICALLY SYNTHESIZED PEPTIDE',
        'hp_hydrophobic_letters':''.join(sorted(H_SET)),
        'hp_word':HP,
        'honeycomb_binary_turns':TURN_COUNT,
        'total_binary_turn_words':1<<TURN_COUNT,
        'valid_self_avoiding_turn_words':valid,
        'score_def':'Maximize number of nonconsecutive H-H nearest-neighbor pairs on honeycomb lattice',
        'min_sequence_separation':MIN_SEPARATION,
        'eligible_hh_pairs':len(eligible),
        'best_hh_contacts':best,
        'best_score_degeneracy':len(optimal_words),
        'score_histogram':{str(k):scores[k] for k in sorted(scores)},
        'canonical_best_turn_word':f'{top_word:0{TURN_COUNT}b}',
        'canonical_best_native_R18_address':native_rank(top_word,TURN_COUNT),
        'predicted_pairs_1based':[[i+1,j+1] for i,j in predicted],
        'predicted_pair_frequencies':[[i+1,j+1,contact_counts[(i,j)],len(optimal_words)] for i,j in predicted],
        'evaluation':'PDB 1L2Y chain A, all MODEL conformers; C-alpha <=8.0 A, separation >=3; consensus if >=50% models',
        'prediction_k':PREDICTION_K,
        'sequence_and_scoring_predeclared_without_coordinate_read':True,
    }
    canonical=json.dumps(ans,sort_keys=True,separators=(',',':')).encode()
    digest=hashlib.sha256(canonical).hexdigest()
    seal_record={'prediction_sha256':digest,'prediction':ans,
                 'script_sha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()}
    if SEAL_PATH.exists():
        old=json.loads(SEAL_PATH.read_text())
        assert old==seal_record,'Previously sealed prediction differs: refusing overwrite'
    else:
        SEAL_PATH.write_text(json.dumps(seal_record,indent=2,sort_keys=True)+'\n')
    print('=== COORDINATE-BLIND PREDICTION SEAL ===')
    print('SOURCE:', PDB_ID, SEQUENCE, '| H/P:',HP)
    print('Honeycomb sanity: published counts m=2..10 PASS')
    print('Legal paths:',valid,'/',1<<TURN_COUNT)
    print('Best H-H contacts:',best,'| optimal route count:',len(optimal_words))
    print('Route hex:',hex(top_word),'| native R18 address:',native_rank(top_word,TURN_COUNT))
    print('Predicted pairs (1-based):',ans['predicted_pairs_1based'])
    print('Contact frequencies:',ans['predicted_pair_frequencies'])
    print('Prediction SHA256:',digest)
    print('Script SHA256:    ',seal_record['script_sha256'])
    print('SEAL SAVED:',SEAL_PATH)
    return seal_record


THREE_TO_ONE={
    'ALA':'A','ARG':'R','ASN':'N','ASP':'D','CYS':'C','GLU':'E','GLN':'Q',
    'GLY':'G','HIS':'H','ILE':'I','LEU':'L','LYS':'K','MET':'M','PHE':'F',
    'PRO':'P','SER':'S','THR':'T','TRP':'W','TYR':'Y','VAL':'V',
}


def parse_pdb_models(filename):
    models=[]; chain={}; model_index=1
    for line in pathlib.Path(filename).read_text().splitlines():
        if line.startswith('MODEL '):
            if chain:models.append(chain)
            chain={}
            model_index=int(line[10:14].strip())
        elif line.startswith('ATOM  ') and line[21]=='A' and line[12:16].strip()=='CA':
            # Use only major altloc (blank or A), one C-alpha per residue.
            if line[16] not in (' ','A'):continue
            name=line[17:20].strip(); idx=int(line[22:26].strip())
            if name in THREE_TO_ONE:
                chain[idx]=(THREE_TO_ONE[name],tuple(float(line[i:i+8]) for i in (30,38,46)))
        elif line.startswith('ENDMDL'):
            if chain:models.append(chain)
            chain={}
    if chain:models.append(chain)
    assert models,'PDB contains no chain A CA coordinates'
    for index,model in enumerate(models):
        seq=''.join(model[i][0] for i in range(1,21))
        assert seq==SEQUENCE,(index,seq)
    return models


def score(path):
    assert SEAL_PATH.exists(),'SEAL MUST EXIST BEFORE COORDINATES ARE READ'
    record=json.loads(SEAL_PATH.read_text())
    ans=record['prediction']
    canonical=json.dumps(ans,sort_keys=True,separators=(',',':')).encode()
    assert hashlib.sha256(canonical).hexdigest()==record['prediction_sha256']
    assert hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()==record['script_sha256']
    assert ans['sequence']==SEQUENCE and ans['hp_word']==HP
    models=parse_pdb_models(path)
    eligible=candidate_pairs()
    observed={}
    for i,j in eligible:
        hit=0
        for model in models:
            a=model[i+1][1];b=model[j+1][1]
            dd=sum((x-y)**2 for x,y in zip(a,b))
            if dd<=CA_DISTANCE_ANG**2:hit+=1
        observed[(i+1,j+1)]=hit
    consensus={pair for pair,n in observed.items() if n/len(models)>=NMR_FRACTION}
    guesses=[tuple(pair) for pair in ans['predicted_pairs_1based']]
    hits=[pair for pair in guesses if pair in consensus]
    expected=len(guesses)*len(consensus)/len(eligible)
    # Hypergeometric chance of >=hits when drawing K of M uniformly without replacement.
    M=len(eligible); G=len(consensus);K=len(guesses);obs=len(hits)
    denominator=math.comb(M,K)
    pval=sum(math.comb(G,s)*math.comb(M-G,K-s) for s in range(obs,min(G,K)+1)
             if K-s<=M-G)/denominator
    print('=== HELD-OUT EXPERIMENTAL COMPARISON ===')
    print('PDB:',path,'| file SHA256:',hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest())
    print('Sequence / residue count: PASS',SEQUENCE)
    print('NMR conformer count:',len(models))
    print('H-H eligible pairs:',M,'| experimental consensus:',G)
    print('Predicted:',guesses)
    print('Correct predictions:',hits)
    print('Precision:',f'{obs}/{K}={obs/K:.4f}','| random expected matches:',f'{expected:.4f}')
    print('Hypergeometric P(overlap >= observed):',f'{pval:.6g}')
    print('Pair     conformer contact count     fraction      consensus')
    for pair in guesses:
        n=observed[pair]
        print(f'{pair[0]:2}-{pair[1]:2}       {n:2}/{len(models)}             {n/len(models):.3f}           {pair in consensus}')
    print('Original seal SHA256:',record['prediction_sha256'])
    print('PASS: source-seal identity and sequence checks')
    return obs,K,expected,pval


if __name__=='__main__':
    if len(sys.argv)==2 and sys.argv[1]=='seal':seal()
    elif len(sys.argv)==3 and sys.argv[1]=='score':score(sys.argv[2])
    else:raise SystemExit('Usage: python NEXUS_TC5b_gene_to_turn_test.py seal | score path/to/1L2Y.pdb')
