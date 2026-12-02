from pathlib import Path
import hashlib
import numpy as np
from collections import deque
# Reuse the same local generator without executing the larger census.
from three_counter_geometry_audit import moves, rest, energy
contract=Path(__file__).with_name('three_port_return_contract.txt').read_bytes()
print('SEAL',hashlib.sha256(contract).hexdigest(),flush=True)
I=np.eye(3); J=np.ones((3,3)); P=J-I
for n in (1,2,3,4):
    rs=[rest(tuple(int(i==j) for i in range(3))) for j in range(3)]
    qs=[next(iter(moves(r,n))) for r in rs]
    states=rs+qs; assert len(set(states))==6
    H=np.array([[int(t in set(moves(s,n))) for t in states] for s in states],float)
    assert all(set(moves(s,n))<=set(states) and energy(s)==1 for s in states)
    assert np.array_equal(H,np.block([[np.zeros((3,3)),I],[I,P]]))
    Q=H[3:,3:]; S0=-np.linalg.inv(Q); G=I+np.linalg.inv(Q)@np.linalg.inv(Q)
    assert np.array_equal(S0,I-J/2) and np.array_equal(G,2*I-J/4)
    assert np.allclose(np.linalg.eigvalsh(S0),[-.5,1,1])
    assert np.allclose(np.linalg.eigvalsh(G),[1.25,2,2])
    T=np.roll(I,1,axis=0); C=T-T.T
    assert np.linalg.matrix_rank(C)==2 and np.array_equal(C@np.ones(3),np.zeros(3))
    print(f'LEN {n} K=1: states={len(states)}, Schur eigenvalues={np.linalg.eigvalsh(S0)}, measure eigenvalues={np.linalg.eigvalsh(G)}, cyclic port rank={np.linalg.matrix_rank(C)}',flush=True)
print('ALL SEALED ASSERTIONS PASSED')
