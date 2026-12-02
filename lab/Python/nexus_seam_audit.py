from collections import deque
from itertools import product, combinations
from pathlib import Path
from hashlib import sha256
import numpy as np
CONTRACT = Path('/mnt/data/nexus_seam_contract.txt')
# When copied elsewhere, put contract beside script or use the embedded notebook seal.
if not CONTRACT.exists(): CONTRACT=Path('nexus_seam_contract.txt')
print('SEAL',sha256(CONTRACT.read_bytes()).hexdigest())
def v2(x):
    assert x>0
    return (x&-x).bit_length()-1
def rest(b): return (b[0],0,b[1],0,b[2],0,1)
def data(s): return s[0:6:2]
def moves(s,n=2):
    for i in (0,2,4):
        x,y=s[i:i+2]
        for j in range(n-1):
            if ((x>>j)&1,(y>>j)&1,(y>>(j+1))&1) in ((1,1,0),(0,0,1)):
                z=list(s);z[i]^=1<<j;z[i+1]^=3<<j;yield tuple(z)
        for j in range(n):
            bx,by=(x>>j)&1,(y>>j)&1
            if (bx and not by and s[6]==1) or (by and not bx and s[6]==0):
                z=list(s);z[i]^=1<<j;z[i+1]^=1<<j;z[6]^=1;yield tuple(z)
    for i,j in ((1,3),(3,5),(5,1)):
        if (s[i]^s[j])&1:
            z=list(s);z[i]^=1;z[j]^=1;yield tuple(z)
N=4;total=np.zeros(5,int);U=-1j*np.array([[0,1],[1,0]])
print('\nA. BFS, contracted edges, all triangular faces')
for K in range(10):
    R={rest(b) for b in product(range(N),repeat=3) if sum(b)==K}
    seen={min(R)};queue=deque(seen);adj={}
    while queue:
        s=queue.popleft();adj[s]=set(moves(s));assert sum(s[:6])==K and s[6]+sum(x.bit_count() for x in s[1:6:2])==1
        for t in adj[s]-seen:seen.add(t);queue.append(t)
    assert {s for s in seen if s[6]}==R
    assert all(s in adj[t] for s in adj for t in adj[s])
    paths={};graph={r:set() for r in R}
    for r in sorted(R):
        q=deque([r]);prev={r:None}
        while q:
            s=q.popleft()
            if s!=r and s in R:
                graph[r].add(s);p=[s]
                while p[-1]!=r:p.append(prev[p[-1]])
                paths[r,s]=p[::-1];continue
            for t in sorted(adj[s]):
                if t not in prev:prev[t]=s;q.append(t)
        b=data(r);expected=set()
        for i,j in product(range(3),repeat=2):
            if i==j or b[i]==0 or b[j]==N-1:continue
            t=list(b);t[i]-=1;t[j]+=1;t=rest(t);expected.add(t)
            assert len(paths[r,t])-1==3+v2(b[i])+v2(b[j]+1)
        assert graph[r]==expected
    tri=[(a,b,c) for a in sorted(R) for b,c in combinations(sorted(graph[a]),2) if a<b<c and c in graph[b]]
    up=down=0
    print(f'K={K}: micro={len(seen)}, resting={len(R)}, microedges={sum(map(len,adj.values()))//2}, restedges={len(paths)//2}, triangles={len(tri)}')
    if K==4:
        print(' K=4 resting states:',[data(r) for r in sorted(R)])
        for (a,b),p in sorted(paths.items()):
            if a<b: print(' edge',data(a),data(b),'L',len(p)-1,'micro path',p)
    for rr in tri:
        bb=np.array([data(r) for r in rr]);lo=bb.min(0);hi=bb.max(0)
        if K-sum(lo)==1: typ='particle';pred=9+2*sum(v2(int(x)+1) for x in lo);up+=1
        else: assert sum(hi)-K==1;typ='vacancy';pred=9+2*sum(v2(int(x)) for x in hi);down+=1
        phases=[];lens=[]
        for rrr in (rr,rr[::-1]):
            p=[paths[rrr[i],rrr[(i+1)%3]] for i in range(3)]
            L=sum(len(x)-1 for x in p);assert L==pred and L%2==1
            amp=1+0j;inv=1+0j
            for path in p:
                for a,b in zip(path,path[1:]):
                    assert b in adj[a];amp*=U[1,0];inv*=U.conj().T[0,1]
            assert amp==(-1j)**L and inv==amp.conjugate();phases.append(amp);lens.append(L)
        assert phases[0]==phases[1]
        print(' face',typ,tuple(map(data,rr)),'edges',tuple(len(paths[rr[i],rr[(i+1)%3]])-1 for i in range(3)),'L',pred,'forward/reverse',phases,'inverse',phases[0].conjugate())
    total+=np.array([len(seen),len(R),len(paths)//2,up,down])
assert tuple(total[1:])==(64,108,27,27)
print('TOTAL micro/rest/edges/particle/vacancy:',total)
print('\nB. Original stretch and cross Hessian, 48^3')
k=2*np.pi*np.arange(48)/48;x,y,z=k[:,None,None],k[None,:,None],k[None,None,:]
sx,sy,sz=np.sin(x),np.sin(y),np.sin(z);cx,cz=np.cos(x),np.cos(z)
for m in (.4,.2,.1,.05,.02,.01,0.):
    E=np.sqrt(sx*sx+sy*sy+sz*sz+m*m);safe=np.where(E>1e-14,E,np.inf)
    numerator=(sx*sx+sz*sz)*(sy*sy+m*m)+4*sx*sx*sz*sz
    diag=-2*np.mean(numerator/safe**3)
    # plus vertex (sx,0,-sz,0), cross vertex (sz cx,0,sx cz,0)
    ab=sx*sz*(cx-cz);an=(sx*sx-sz*sz)/safe;bn=sx*sz*(cx+cz)/safe
    mixed=-np.mean((2*ab-2*an*bn)/safe)
    assert diag < -1.2 and abs(mixed)<1e-13
    print(f'm={m:.2f} stretch={diag:+.12f} mixed={mixed:+.3e}')
print('\nC. Nested-reader return from impulse data only')
def impulse(F,B,C,n):
    X=B.copy();out=[]
    for k in range(n):out.append(C@X);X=F@X
    return out
def realize(M,L):
    # Markov H0(i,j)=M[i+j], H1(i,j)=M[i+j+1]. SVD gives minimal realization.
    H0=np.block([[M[i+j] for j in range(L)] for i in range(L)])
    H1=np.block([[M[i+j+1] for j in range(L)] for i in range(L)])
    u,s,v=np.linalg.svd(H0,full_matrices=False);r=np.count_nonzero(s>1e-10)
    O=u[:,:r]*np.sqrt(s[:r]);R=np.sqrt(s[:r])[:,None]*v[:r,:]
    A=np.linalg.pinv(O)@H1@np.linalg.pinv(R)
    w=M[0].shape[0];return A,R[:,:w],O[:w],r
for N in (4,8,16,32):
    for d in (1,2,4,8,16,32):
        if d>N:continue
        F=np.roll(np.eye(N),d,axis=0);L=N//d
        for w in sorted({1,d}):
            B=np.eye(N)[:,:w];C=B.T;M=impulse(F,B,C,3*L+2)
            A,b,c,r=realize(M[:2*L],L);assert r==w*L
            pred=impulse(A,b,c,len(M));err=max(np.max(abs(a-b)) for a,b in zip(pred[2*L:],M[2*L:]))
            assert err<1e-10
            # Unseen orbit can be changed with no readout difference.
            if w<d:
                alt=F.copy();inds=np.arange(1,N,d);alt[:,inds]*=-1
                assert np.array_equal(np.array(impulse(alt,B,C,len(M))),np.array(M)) and not np.array_equal(alt,F)
            print(f'N={N:2d} stride={d:2d} width={w:2d} horizon={L:2d} rank={r:2d} held-out error={err:.2e}')
print('ALL SEALED ASSERTIONS PASSED')
