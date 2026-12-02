import numpy as np
from itertools import combinations
from hashlib import sha256
from pathlib import Path
p=Path(__file__).with_name('four_clock_return_contract.txt')
print('SEAL',sha256(p.read_bytes()).hexdigest())
I2=np.eye(2); j=np.array([[0.,-1],[1,0]]); z=np.diag([1.,-1]); x=j@z
I=np.eye(16)
def at(a,m):
    r=np.array([[1.]])
    for k in range(4): r=np.kron(r,m if k==a else I2)
    return r
J=[at(a,j) for a in range(4)]; Z=[at(a,z) for a in range(4)]; X=[at(a,x) for a in range(4)]
G=sum(J); g=G@G
P0=(g+4*I)@(g+16*I)/64
P2=-g@(g+16*I)/48
P4=g@(g+4*I)/192
S=lambda a,b:(Z[a]@Z[b]+X[a]@X[b])/2
br=lambda a,b:a@b-b@a
norm=lambda a:np.linalg.norm(a)
def ck(a,b=0,tol=1e-10):
    e=norm(a-b); assert e<tol,e; return e
for P,n,r in [(P0,0,6),(P2,2,8),(P4,4,2)]:
    ck(P@P,P); ck(g@P,-n*n*P); assert np.trace(P)==r
ck(P0+P2+P4,I);ck(P0@P2);ck(P0@P4);ck(P2@P4)
print('frequency sectors',[(n,int(np.trace(P))) for n,P in [(0,P0),(2,P2),(4,P4)]])
col=[G@S(a,b)/2 for a,b in combinations(range(3),2)]
C=-sum(t@t for t in col)/2
ck(C@C,C); ck(C@P2,C); assert np.trace(C)==6
for t in col: ck(C@t,t)
def lie(gens):
    basis=[]
    def add(t):
        t=t.copy()
        for b in basis:t-=np.vdot(b,t).real*b
        for b in basis:t-=np.vdot(b,t).real*b
        n=norm(t)
        if n>1e-9: basis.append(t/n)
    for t in gens:add(t)
    k=0
    while k<len(basis):
        for l in range(k):add(br(basis[k],basis[l]))
        k+=1
    return basis
color=lie(col); assert len(color)==8
A=P0@(J[0]-J[1])/2; K=P0@J[2]@S(0,1)
B=P0@(J[2]-J[3])/2; L=P0@J[0]@S(2,3)
W=-A@A
ck(W@W,W);assert np.trace(W)==4
for t in (A,K,B,L):ck(t@t,-W);ck(W@t,t)
ck(A@K+K@A);ck(B@L+L@B)
left=[A,K,A@K]; right=[B,L,B@L]
for a in left:
    for b in right:ck(br(a,b))
for a in color:
    for b in left+right:ck(br(a,b))
for ts in [left,right]:
    for i in range(3):ck(br(ts[i],ts[(i+1)%3]),2*ts[(i+2)%3])
print('color dim',len(color),'support',np.trace(C),'weak support',np.trace(W),'left/right commutator',max(norm(br(a,b)) for a in left for b in right))
print('native stationary Lie dimension',len(lie([J[c]@S(a,b) for a,b in combinations(range(4),2) for c in range(4) if c not in (a,b)])))
Ic=G@C/2; Iw=B; V=C+W; II=Ic+Iw; Y=-Ic/3+Iw/2
ck(II@II,-V)
for t in color+left:ck(br(t,II));ck(br(t,Y))
# construct complex orthonormal bases from real projector and its complex structure
def cbasis(P,Jc):
    es=[]
    for i in range(16):
        v=P[:,i].copy()
        for e in es:
            je=Jc@e;v-=e*(e@v)+je*(je@v)
        if norm(v)>1e-9:es.append(v/norm(v))
    return np.column_stack(es)
E=np.column_stack([cbasis(C,Ic),cbasis(W,Iw)])
F=II@E
ck(E.T@E,np.eye(5));ck(F.T@F,np.eye(5));ck(E.T@F);ck(E@E.T+F@F.T,V)
cm=lambda t:E.T@t@E+1j*F.T@t@E
cc=[cm(t) for t in color]; ll=[cm(t) for t in left]; yy=cm(Y)
ck(yy,1j*np.diag([-1/3]*3+[1/2]*2));ck(np.trace(yy))
for t in cc+ll:ck(t+t.conj().T);ck(np.trace(t))
# Fock action of u(5) on full exterior algebra, traceless case = spin lift.
def wedge(t):
    out=np.zeros((32,32),complex)
    for s in range(32):
        for b in range(5):
            if not (s>>b)&1:continue
            u=s^(1<<b);sign=(-1)**((s&((1<<b)-1)).bit_count())
            for a in range(5):
                if (u>>a)&1:continue
                out[u|(1<<a),s]+=t[a,b]*sign*(-1)**((u&((1<<a)-1)).bit_count())
    return out
allg=cc+ll+[yy]; lifted=[wedge(t) for t in allg]
maxbr=max(norm(br(lifted[i],lifted[k])-wedge(br(allg[i],allg[k]))) for i in range(len(allg)) for k in range(i))
assert maxbr<1e-10
# orthonormal generators wrt -tr on fundamental complex representation.
cc=[t/np.sqrt(-np.trace(t@t).real) for t in cc];ll=[t/np.sqrt(-np.trace(t@t).real) for t in ll]
Cc=-sum(wedge(t)@wedge(t) for t in cc);Cw=-sum(wedge(t)@wedge(t) for t in ll)
Yf=-1j*wedge(yy)
print('even Weyl spinor branches: (color degree,weak degree),dimension,Y,C2color,C2weak')
expected={(0,0):(1,0,0,0),(2,0):(3,-2/3,8/3,0),(1,1):(6,1/6,8/3,1.5),(0,2):(1,1,0,0),(2,2):(3,1/3,8/3,0),(3,1):(2,-.5,0,1.5)}
for (a,b),(d,y,c,w) in expected.items():
    ids=[s for s in range(32) if (s&7).bit_count()==a and (s>>3).bit_count()==b]
    assert len(ids)==d
    for t,v in [(Yf,y),(Cc,c),(Cw,w)]:ck(t[np.ix_(ids,ids)],v*np.eye(d));ck(t[np.ix_(ids,[s for s in range(32) if s not in ids])])
    print((a,b),d,round(y,9),round(c,9),w)
even=[s for s in range(32) if s.bit_count()%2==0];odd=[s for s in range(32) if s.bit_count()%2==1]
res=[t[np.ix_(even,even)] for t in lifted]
H=[-1j*t for t in res]
lin=max(abs(np.trace(t)) for t in H)
cubic=max(abs(np.trace(a@(b@c+c@b))) for a in H for b in H for c in H)
assert max(lin,cubic)<1e-10
ck(np.sort(np.diag(Yf)[even].real),np.sort(-np.diag(Yf)[odd].real))
print('spin lift bracket residual',maxbr,'linear anomaly',lin,'cubic sym trace anomaly',cubic)
print('vector representation: no color-weak overlap',norm(C@W),'unused real dimensions',16-int(np.trace(V)))
print('ALL SEALED ASSERTIONS PASSED')
