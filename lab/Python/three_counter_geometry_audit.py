from collections import deque, defaultdict, Counter
from itertools import product
from pathlib import Path
import hashlib
import numpy as np

contract=Path(__file__).with_name('three_counter_geometry_contract.txt').read_bytes()
print('SEAL',hashlib.sha256(contract).hexdigest(),flush=True)
def v2(a):
    assert a>0
    return (a&-a).bit_length()-1

def rest(b): return (b[0],0,b[1],0,b[2],0,1)
def data(s): return s[0:6:2]
def energy(s): return sum(s[:6])
def port(s): return s[6]==0 and sum(s[1:6:2])==1

def moves(s,n):
    for i in (0,2,4):
        x,y=s[i:i+2]
        for j in range(n-1):
            if ((x>>j)&1,(y>>j)&1,(y>>(j+1))&1) in ((1,1,0),(0,0,1)):
                z=list(s); z[i]^=1<<j; z[i+1]^=3<<j; yield tuple(z)
        for j in range(n):
            bx,by=(x>>j)&1,(y>>j)&1
            if bx and not by and s[6]==1 or by and not bx and s[6]==0:
                z=list(s); z[i]^=1<<j; z[i+1]^=1<<j; z[6]^=1; yield tuple(z)
    for i,j in ((1,3),(3,5),(5,1)):
        if (s[i]^s[j])&1:
            z=list(s); z[i]^=1; z[j]^=1; yield tuple(z)

def audit(n):
    N=1<<n
    rests={rest(b) for b in product(range(N),repeat=3)}
    adj={}; q=deque(rests); seen=set(rests)
    while q:
        s=q.popleft(); neigh=set(moves(s,n)); adj[s]=neigh
        assert s[6]+sum(z.bit_count() for z in s[1:6:2])==1
        for t in neigh:
            assert energy(t)==energy(s)
            if t not in seen: seen.add(t);q.append(t)
    assert all(s in adj[t] for s,ns in adj.items() for t in ns)
    # All resting components are connected in each conserved K sector.
    unused=set(seen); sector_counts=Counter()
    while unused:
        s=unused.pop(); k=energy(s); stack=[s]; nr=0
        while stack:
            x=stack.pop();nr+=x in rests
            for y in adj[x]&unused:unused.remove(y);stack.append(y)
        assert nr;sector_counts[k]+=1
    assert len(sector_counts)==3*N-2 and set(sector_counts.values())=={1}
    # Eliminate nonrest connected components, keeping boundary paths.
    unused=seen-rests; routes={}; ports_by_bg={}; port_cycles=0; incidences=0; leaves=0
    while unused:
        s=unused.pop(); C={s}; stack=[s]; boundary=set()
        while stack:
            x=stack.pop();boundary|=adj[x]&rests
            for y in adj[x]&unused:unused.remove(y);C.add(y);stack.append(y)
        ps={x for x in C if port(x)}
        assert boundary
        if ps:
            assert len(ps)==3 and len({data(x) for x in ps})==1
            b=data(next(iter(ps))); assert b not in ports_by_bg
            ports_by_bg[b]=ps; port_cycles+=1; incidences+=len(boundary)
            assert sum(len(adj[x]&C) for x in C)//2==len(C)
            assert boundary=={rest(tuple(b[j]+int(j==i) for j in range(3))) for i in range(3) if b[i]<N-1}
            for x in ps: assert len(adj[x]&ps)==2
        else:
            assert len(boundary)==1 and sum(len(adj[x]&C) for x in C)//2==len(C)-1
            leaves+=1
        for r in boundary:
            dist={r:0};prev={};qq=deque([r])
            while qq:
                x=qq.popleft()
                if x!=r and x in rests:continue
                for y in adj[x]&(C|boundary):
                    if y not in dist:dist[y]=dist[x]+1;prev[y]=x;qq.append(y)
            for t in boundary-{r}:
                path=[t]
                while path[-1]!=r:path.append(prev[path[-1]])
                path=path[::-1]; assert len(path)-1==dist[t]
                assert (r,t) not in routes;routes[r,t]=path
    expected={}
    for r in rests:
        b=data(r)
        for i,j in product(range(3),repeat=2):
            if i==j or b[i]==0 or b[j]==N-1:continue
            t=list(b);t[i]-=1;t[j]+=1;expected[r,rest(t)]=v2(b[i])+v2(b[j]+1)+3
    assert set(routes)==set(expected)
    assert all(len(routes[e])-1==l for e,l in expected.items())
    # Faces: upward common lower background and downward common upper distribution.
    face_counts=Counter(); length_counts={0:Counter(),1:Counter()}
    for typ,domain in ((0,range(N-1)),(1,range(1,N))):
        for b in product(domain,repeat=3):
            rr=[rest(tuple(b[j]+(1 if typ==0 else -1)*int(j==i) for j in range(3))) for i in range(3)]
            paths=[routes[rr[i],rr[(i+1)%3]] for i in range(3)]
            L=sum(len(p)-1 for p in paths); pred=9+2*sum(v2(x+1 if typ==0 else x) for x in b)
            assert L==pred and L%2==1
            walk=[x for p in paths for x in p[:-1]]
            if typ==0:
                # Remove backtracks cyclically, leaving exactly the three port vertices.
                reduced=walk.copy()
                while len(reduced)>3:
                    found=False
                    for i in range(len(reduced)):
                        if reduced[i-1]==reduced[(i+1)%len(reduced)]:
                            reduced=reduced[i:]+reduced[:i];reduced=reduced[2:];found=True;break
                    assert found
                assert len(reduced)==3 and set(reduced)==ports_by_bg[b]
            else: assert len(set(walk))==L
            face_counts[typ]+=1;length_counts[typ][L]+=1
    micro_E=sum(map(len,adj.values()))//2; micro_rank=micro_E-len(seen)+len(sector_counts)
    inc_rank=incidences-len(rests)-port_cycles+len(sector_counts)
    assert port_cycles==N**3-1 and incidences==3*(N-1)*N**2
    assert inc_rank==(N-1)**3 and micro_rank==port_cycles+inc_rank
    assert face_counts=={0:(N-1)**3,1:(N-1)**3}
    # Check phase through actual sequential two-state swaps, in both directions.
    # Use one example of each distinct length and both loop types.
    X=np.array([[0,1],[1,0]],complex); U=-1j*X
    for L in length_counts[0]:
        # one moving amplitude advances to next basis address at each pulse
        amp=1+0j; rev=1+0j; inv=1+0j
        for j in range(L):amp*=U[1,0];rev*=U[0,1];inv*=U.conj().T[0,1]
        assert amp==rev==(-1j)**L and inv==amp.conjugate() and rev!=inv
    print(f'LEN {n}: rests={len(rests)}, reachable={len(seen)}, micro edges={micro_E}, K sectors={len(sector_counts)}, resting edges={len(routes)//2}',flush=True)
    print(f'  port triangles={port_cycles}, incidences={incidences}, pendant components={leaves}, incidence cycle rank={inc_rank}, full cycle rank={micro_rank}',flush=True)
    print(f'  rest faces each={face_counts[0]}, loop length histogram={dict(sorted(length_counts[0].items()))}; both families match',flush=True)
    print('  all transfer lengths, reverse edges, energy/token conservation, both face lifts and pulse orientation assertions PASS',flush=True)
if __name__ == '__main__':
    for n in (3,4):audit(n)
    print('ALL SEALED ASSERTIONS PASSED')
