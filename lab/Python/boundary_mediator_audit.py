from pathlib import Path
from hashlib import sha256
import sympy as s
print('SEAL',sha256(Path(__file__).with_name('boundary_mediator_contract.txt').read_bytes()).hexdigest())
I2=s.eye(2); I=s.eye(8); J=s.Matrix([[0,-1],[1,0]]); X=s.Matrix([[0,1],[1,0]])
k=lambda a,b,c:s.kronecker_product(a,b,c)
G=k(J,I2,I2)+k(I2,J,I2)+k(I2,I2,J); P=-(G*G+I)/8; K=k(X,J,I2); Q=K*P*K.T; V=P+Q
c=lambda A,B:A*B-B*A
R=(V+c(K,P))/2
assert R*R==R and R.trace()==2 and P*Q==s.zeros(8)
assert c(Q,P)==s.zeros(8) and c(R,P)==K*V/2 and c(R,Q)==-K*V/2 and c(V,R)==s.zeros(8)
print('direct torque zero; midpoint endpoint torque norms squared',s.trace(c(R,P).T*c(R,P)),s.trace(c(R,Q).T*c(R,Q)),'net midpoint torque zero')
