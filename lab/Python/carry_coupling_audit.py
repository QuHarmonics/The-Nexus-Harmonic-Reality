from hashlib import sha256
from math import sqrt, pi, comb
import numpy as np
from scipy.linalg import expm
contract='''For depth j=1..12 with j lower occupied bits, one vacant upper bit and one incoming carry token c0, the energy-preserving local exchange b_i+c_i <-> c_(i+1) for i<j, followed by c_j <-> b_j, generates exactly a path of j+2 reachable configurations. Each has total energy 2^j epsilon, each internal configuration has one token, and the terminal configuration has no token. No other edges exist in this component. With m=j+1 edges, choosing couplings g_i=g sqrt((i+1)(m-i)) gives the spin rotation transfer exp(-i H pi/(2g))|0>=(-i)^m|m> and reverse returns input. At intermediate time t the occupation of path position l equals binom(m,l) sin(gt)^(2l) cos(gt)^(2(m-l)). Way home: generate reachable configurations from local reversible moves with energy checks, independently assemble matrix from edge labels and compare endpoints, inverse and distributions. No external data; coupling profile is supplied, not claimed uniquely forced by energy conservation.'''
open('/mnt/data/carry_coupling_contract.txt','w').write(contract+'\nSHA-256: '+sha256(contract.encode()).hexdigest()+'\n')
print('SEAL',sha256(contract.encode()).hexdigest(),flush=True)
for j in range(1,13):
    # state tuple (data mask, token mask); each gate is reversible on local occupations 110 <-> 001
    initial=((1<<j)-1,1); final=(1<<j,0); m=j+1
    def moves(state):
        b,c=state
        for i in range(j):
            x,y,z=(b>>i)&1,(c>>i)&1,(c>>(i+1))&1
            if (x,y,z) in [(1,1,0),(0,0,1)]:yield i,(b^(1<<i),c^(3<<i))
        if ((b>>j)&1)!=((c>>j)&1):yield j,(b^(1<<j),c^(1<<j))
    seen={initial}; todo=[initial]
    while todo:
        a=todo.pop()
        for _,b in moves(a):
            if b not in seen:seen.add(b);todo.append(b)
    states=[((1<<j)-(1<<i),1<<i) for i in range(j+1)]+[final]
    assert set(states)==seen and len(seen)==j+2
    assert all(b+c==1<<j for b,c in seen)
    idx={a:i for i,a in enumerate(states)}
    H=np.zeros((m+1,m+1)); edges=0
    for a in states:
        for i,b in moves(a):
            assert {idx[a],idx[b]}=={i,i+1}
            H[idx[a],idx[b]]=sqrt((i+1)*(m-i));edges+=1
    assert edges==2*m and np.array_equal(H,H.T)
    U=expm(-1j*H*pi/2); v=np.eye(m+1)[:,0]; target=np.eye(m+1)[:,-1]*(-1j)**m
    e=np.max(np.abs(U@v-target)); rev=np.max(np.abs(U.conj().T@target-v)); p=0
    for t in np.linspace(0,pi/2,11):
        z=expm(-1j*H*t)@v
        ideal=np.array([comb(m,l)*np.sin(t)**(2*l)*np.cos(t)**(2*(m-l)) for l in range(m+1)])
        p=max(p,np.max(np.abs(np.abs(z)**2-ideal)))
    assert max(e,rev,p)<1e-12
    print(j,len(seen),edges//2,1<<j, f'{e:.3e}',f'{rev:.3e}',f'{p:.3e}',flush=True)
