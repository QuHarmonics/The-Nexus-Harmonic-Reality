"""NEXUS P18.2 / pi audit — complete single-cell executable.

Requires scipy (numerical quadrature); Python standard library for other checks.
Audits the supplied normalization, exhibits a non-Euclidean two-read return,
repairs the pi_p quadrature, tests the Gauss-circle count, and tests Wallis.
"""

import math
from scipy.integrate import quad

P_VALUES = [1.0, 1.5, 1.9, 2.0, 2.1, 3.0, 10.0, float('inf')]


def norm_p(v, p):
    if math.isinf(p):
        return max(abs(z) for z in v)
    return sum(abs(z)**p for z in v)**(1/p)


def W(v):
    x, y = v
    return (x+y, x-y)


def H(v, p):
    factor = 1 if math.isinf(p) else 2**(-1/p)
    return tuple(factor*z for z in W(v))


def F(v, p):
    """p-normalized sum/difference; nonlinear in v unless p=2."""
    w = W(v)
    size = norm_p(w,p)
    return tuple(z/size for z in w)


def pi_p_correct(p):
    """4x arclength from x=0 to x=y, avoiding endpoint singularities."""
    if p == 1 or math.isinf(p):
        return 4.0
    end = 2**(-1/p)
    def integrand(x):
        u = x**p
        # dy/dx = -x**(p-1) / (1-x**p)**(1-1/p)
        dy_abs = x**(p-1) / (1-u)**(1-1/p)
        return (1 + dy_abs**p)**(1/p)
    return 4 * quad(integrand, 0, end, epsabs=1e-12, epsrel=1e-12)[0]


def lattice_count(R):
    return 1 + 4*(R + sum(math.isqrt(R*R - x*x) for x in range(1,R+1)))


def divisor_count(R):
    M=R*R
    return 1+4*sum((1 if k%2==0 else -1)*(M//(2*k+1)) for k in range((M-1)//2+1))


def wallis_ratio(k):
    # log(16**k/(k * comb(2k,k)**2)) avoids overflowing floats
    return math.exp(k*math.log(16)-math.log(k)-2*(math.lgamma(2*k+1)-2*math.lgamma(k+1)))

print('A. Linear, fixed-scale H_p: unit first read vs involutive return')
for p in P_VALUES:
    first = H((1.,0.),p)
    second = H(first,p)
    expect= 2.0 if math.isinf(p) else 2**(1-2/p)
    assert abs(norm_p(first,p)-1)<1e-12
    assert abs(second[0]-expect)<1e-12 and abs(second[1])<1e-12
    print(f' p={p:>5}: H_p^2(e1)={second[0]:.9f}*e1')

print('\nB. Independent counterexample: statewise p-normalized F_p^2=I on unit sphere')
for p in P_VALUES:
    for seed in [(1.,0.), (0.,1.), (0.37,0.91), (1.,-0.3)]:
        s=norm_p(seed,p)
        v=(seed[0]/s,seed[1]/s)
        recovered=F(F(v,p),p)
        assert max(abs(a-b) for a,b in zip(v,recovered))<1e-12
    print(f' p={p:>5}: all 4 two-read returns exact')

print('\nC. Corrected pi_p integral, checked against pi at p=2 and p<->q')
results={p:pi_p_correct(p) for p in P_VALUES}
for p,val in results.items():
    print(f' p={p:>5}: pi_p={val:.9f}')
assert abs(results[2.0]-math.pi)<1e-11
assert abs(results[1.5]-results[3.0])<1e-10
assert abs(results[1.0]-4)<1e-12 and abs(results[math.inf]-4)<1e-12
assert all(val+1e-11>=math.pi for val in results.values())

print('\nD. Exact lattice count == mod-4 divisor sum')
for R in (10,50,200,1000):
    a,b=lattice_count(R),divisor_count(R)
    assert a==b
    print(f' R={R:4}: N={a}, N/R^2={a/(R*R):.9f}')

print('\nE. Binary balanced-word census / Wallis sequence')
for k in (1,2,5,10,100,1000):
    x=wallis_ratio(k)
    print(f' k={k:4}: ratio={x:.9f}, error={x-math.pi:+.9f}')
assert abs(wallis_ratio(1000)-math.pi)<0.001

print('\nAll implemented checks pass. Logical qualification: the fixed linear same-scale H_p premise is additional to C^2=I.')
