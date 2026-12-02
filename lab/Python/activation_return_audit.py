from collections import deque
from pathlib import Path
from hashlib import sha256
import numpy as np
from scipy.linalg import solve_continuous_lyapunov
print('SEAL',sha256(Path(__file__).with_name('activation_return_contract.txt').read_bytes()).hexdigest())
def moves(s,n):
    a,c,b,d,t=s
    for x,y,off in ((a,c,0),(b,d,2)):
        for i in range(n-1):
            if ((x>>i)&1,(y>>i)&1,(y>>(i+1))&1) in ((1,1,0),(0,0,1)):
                z=list(s);z[off]^=1<<i;z[off+1]^=3<<i;yield tuple(z)
        for i in range(n):
            if ((x>>i)&1,(y>>i)&1)==(t,1-t):
                z=list(s);z[off]^=1<<i;z[off+1]^=1<<i;z[4]^=1;yield tuple(z)
    if (c^d)&1:yield (a,c^1,b,d^1,t)
def v2(x):return (x&-x).bit_length()-1
for n in range(1,6):
    N=1<<n; totals=[0,0,0,0]
    for K in range(2*N-1):
        lo=max(0,K-N+1);hi=min(K,N-1);s=(lo,0,K-lo,0,1)
        G={};q=deque([s]);seen={s}
        while q:
            x=q.popleft(); G[x]=set(moves(x,n))
            assert sum(x[:4])==K and x[1].bit_count()+x[3].bit_count()+x[4]==1
            for y in G[x]:
                if y not in seen:seen.add(y);q.append(y)
        assert all(x in G[y] for x in G for y in G[x]); assert sum(map(len,G.values()))//2==len(G)-1
        rests={x for x in G if x[4]}; assert {x[0] for x in rests}==set(range(lo,hi+1)); unseen=set(G)-rests; pairs=set();spurs=0
        while unseen:
            x=unseen.pop();comp={x};q=deque([x]);ends=[]
            while q:
                x=q.popleft();assert len(G[x])<=2
                for y in G[x]:
                    if y in rests:ends.append(y)
                    elif y in unseen:unseen.remove(y);comp.add(y);q.append(y)
            assert len(ends) in (1,2)
            if len(ends)==2:
                a,b=sorted([x[0] for x in ends]);assert b==a+1
                assert len(comp)+1==v2(b)+v2(K-b+1)+3
                pairs.add((a,b))
            else:spurs+=1
        assert pairs=={(a,a+1) for a in range(lo,hi)}
        totals=np.array(totals)+[len(G),len(rests),len(pairs),spurs]
    print('TREE',n,'vertices, rests, links, spurs',totals)
err=0
for L in range(1,17):
    for g in (.5,1,2):
        for k in (.25,.5,1,2,4,8):
            A=-1j*g*(np.eye(L,k=1)+np.eye(L,k=-1));A[-1,-1]-=k/2
            rho=np.zeros((L,L));rho[0,0]=1
            R=solve_continuous_lyapunov(A,-rho)
            R0=np.diag(np.r_[np.repeat(1/k+k/(4*g*g),L-1),1/k]).astype(complex)+1j/(2*g)*(np.eye(L,k=1)-np.eye(L,k=-1))
            err=max(err,np.max(abs(R-R0)),abs(np.trace(R).real-L/k-(L-1)*k/(4*g*g)))
            assert np.max(abs(A@R0+R0@A.conj().T+rho))<1e-12
print('SINK integrated density max numerical error',err)
