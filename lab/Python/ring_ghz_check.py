import hashlib
import numpy as np
from itertools import product
prediction='For widths 2 through 6, using quarter-turn Q and complement P, the triangle controlled half-turn on the encoded quarter-turn orbit is involutive, conjugates local U into UVV on the encoded difference sector, and produces joint parity +1,+1,+1,-1. Way home: exact signed vector permutation and inverse on encoded orbit; full-address involution checked by chunks.'
print('SEAL',hashlib.sha256(prediction.encode()).hexdigest(),prediction,flush=True)
for n in range(2,7):
 N=2**n; q=N//4; h=N//2
 # choose orbit under Q and P: at higher widths P maps residue 0 to q-1; use full P orbit (8 sites) or choose offset reflection P0(k)=q-1-k and residue paired.
 # P(k)=N-1-k; orbit residues 0 and q-1. construct signed difference basis from U,V directly using V=-1 vector.
 P=lambda k:(N-1-k)%N
 V=lambda k:P((k+q)%N)
 # parity label must swap under P and remain under H; quarter block parity does so.
 p=lambda k:(k//q)%2
 # choose e0 from V=-1 and H=-1 sector: project delta0
 e=np.zeros(N,dtype=int); e[0]+=1;e[h]-=1;e[V(0)]-=1;e[V(h)]+=1
 if not np.any(e): raise ValueError(n)
 def perm1(a,f):
  b=np.zeros_like(a);b[[f(k) for k in range(N)]]=a;return b
 e1=-perm1(e,P)
 assert np.array_equal(perm1(e,V),-e) and np.array_equal(perm1(e1,V),e1)
 assert all(p(k)==0 for k in np.flatnonzero(e)) and all(p(k)==1 for k in np.flatnonzero(e1))
 a=e-e1; psi=np.einsum('i,j,k->ijk',a,a,a)
 x,y,z=np.indices((N,N,N)); px,py,pz=p(x),p(y),p(z)
 dest=((x+h*pz*px)%N,(y+h*px*py)%N,(z+h*py*pz)%N)
 assert all(np.array_equal(d[dest],v) for d,v in zip(dest,(x,y,z)))
 def K(a):
  b=np.empty_like(a);b[dest]=a;return b
 def op(a,word):
  idx=[np.array([f(k) for k in range(N)]) for f in word];return a[np.ix_(*idx)]
 I=lambda k:k
 out=K(psi)
 words=[(P,V,V),(V,P,V),(V,V,P),(P,P,P)]
 signs=[1 if np.array_equal(op(out,w),out) else -1 if np.array_equal(op(out,w),-out) else 0 for w in words]
 # verify conjugation on every encoded basis vector
 for bits in product(range(2),repeat=3):
  b=np.einsum('i,j,k->ijk',*[(e,e1)[i] for i in bits])
  for local,joint in zip([(P,I,I),(I,P,I),(I,I,P)],words): assert np.array_equal(K(op(K(b),local)),op(b,joint))
 assert signs==[1,1,1,-1]
 print(n,N**3,'support',np.count_nonzero(out),'parities',signs,flush=True)
