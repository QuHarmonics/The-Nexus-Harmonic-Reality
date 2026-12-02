from four_clock_return_audit import *
p=Path(__file__).with_name('four_clock_stationary_contract.txt')
print('FOLLOWUP SEAL',sha256(p.read_bytes()).hexdigest())
stationary=lie([J[c]@S(a,b) for a,b in combinations(range(4),2) for c in range(4) if c not in (a,b)])
Is=G@(P2-C)/2; Ys=Y+Is
for name,gs in [('color',color),('left',left),('right',right),('Ystat',[Ys]),('Y restricted',[Y])]:
    err=max(norm(t-sum(np.vdot(b,t).real*b for b in stationary)) for t in gs)
    print(name,'stationary span residual',err)
    if name!='Y restricted':assert err<1e-10
ck(V@Ys@V,Y);ck(np.trace((G@P2/2).T@Ys));ck(Ys@P4)
print('all follow-up assertions passed')
