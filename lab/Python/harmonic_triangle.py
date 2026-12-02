import numpy as np, hashlib, itertools
prediction='For N=8,16,32,64, spectral triangle K built from V=PT^(N/4) negative-eigenvalue projectors is an orthogonal involution, preserves fundamental tensor sector, and conjugates local U to UVV,VUV,VVU; prepared state returns parities +,+,+,-. Way home: operator identities and harmonic projection residual. At N=8 sharp mask leaks half squared norm.'
print('SEAL',hashlib.sha256(prediction.encode()).hexdigest(),prediction)
for N in (8,16,32,64):
 x=np.arange(N); I=np.eye(N); T=I[:,(x+1)%N]; U=I[:,(-x)%N]; V=U@np.linalg.matrix_power(T,N//4); E=np.linalg.matrix_power(T,N//8)
 B=np.sqrt(2/N)*np.stack([np.cos(2*np.pi*x/N),np.sin(2*np.pi*x/N)],axis=1)
 u=B.T@U@B; v=B.T@V@B; j=np.eye(2); A=(j-v)/2
 kron=lambda a,b,c:np.kron(np.kron(a,b),c)
 K=(np.eye(8)-2*kron(A,A,j))@(np.eye(8)-2*kron(j,A,A))@(np.eye(8)-2*kron(A,j,A))
 local=[kron(u,j,j),kron(j,u,j),kron(j,j,u)]; target=[kron(u,v,v),kron(v,u,v),kron(v,v,u)]
 seed=np.zeros(8);seed[0]=1; psi=K@seed
 err=max(np.linalg.norm(K@a@K-b) for a,b in zip(local,target)); leak=max(np.linalg.norm(M@B-B@(B.T@M@B)) for M in (U,V,E)); parity=[psi@a@psi for a in target+[kron(u,u,u)]]
 mask=(-1.)**(x//(N//4)%2); z=mask*B[:,0]; ml=np.linalg.norm(z-B@(B.T@z))**2
 print(N,'local leakage',leak,'involution',np.linalg.norm(K@K-np.eye(8)),'conjugation',err,'parity',np.round(parity,12),'mask leak',ml)
 assert max(leak,err,np.linalg.norm(K@K-np.eye(8)))<1e-12
 assert np.allclose(parity,[1,1,1,-1])
 if N==8:
  B3=np.sqrt(2/N)*np.stack([np.cos(6*np.pi*x/N),np.sin(6*np.pi*x/N)],axis=1);print('mask coefficients',np.column_stack([B,B3]).T@z)
  # Full 512-dimensional address operator check
  A8=(I-V)/2; F=(np.eye(N**3)-2*kron(A8,A8,I))@(np.eye(N**3)-2*kron(I,A8,A8))@(np.eye(N**3)-2*kron(A8,I,A8)); L=kron(B,B,B)
  print('full leakage',np.linalg.norm(F@L-L@K),'full involution',np.linalg.norm(F@F-np.eye(N**3)),'column nonzeros',np.unique(np.sum(abs(F)>1e-12,axis=0),return_counts=True))
