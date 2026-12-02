import numpy as np
from pathlib import Path
from hashlib import sha256
print('SEAL',sha256(Path(__file__).with_name('nested_shear_contract.txt').read_bytes()).hexdigest(),flush=True)
# Each map is an exact periodic shear. p and m are its two reflected partners.
def plus_map(x,z,h):
    u=x+z; x1=x+.5*h*np.sin(u); z1=z-.5*h*np.sin(u)
    v=x1-z1
    return x1+.5*h*np.sin(v),z1+.5*h*np.sin(v)
def cross_map(x,z,h):
    x1=x+h*np.sin(z)
    return x1,z+h*np.sin(x1)
def audit(N,m,r=0,flat=False):
    k=2*np.pi*np.arange(N)/N
    x,y,z=k[:,None,None],k[None,:,None],k[None,None,:]
    sx,sy,sz=np.sin(x),np.sin(y),np.sin(z)
    cx,cy,cz=np.cos(x),np.cos(y),np.cos(z)
    M=m+r*(3-cx-cy-cz); E=np.sqrt(sx*sx+sy*sy+sz*sz+M*M)
    q=2*np.pi/N; hq2=4*np.sin(q/2)**2
    sp,cp=np.sin(y+q),np.cos(y+q)
    Mp=m+r*(3-cx-cp-cz); Ep=np.sqrt(sx*sx+sp*sp+sz*sz+Mp*Mp)
    dot=(sx*sx+sy*sp+sz*sz+M*Mp)/(E*Ep)
    # Tangents and second derivatives of the composed coordinate maps.
    # v_minus=(sin(x-z)/2,sin(x-z)/2); derivative along v_plus gives cos(x-z)*sin(x+z)/2 per component.
    ax=sx*cz; az=-cx*sz; bx=bz=np.sin(x+z)*np.cos(x-z)
    # 2 Dv_minus v_plus = sin(x+z)*cos(x-z) (both coordinates)
    fields=[(ax,az,bx,bz),(sz,sx,0,2*cx*sz)]
    # cross map second z derivative=2? z'=z+h sin(x+h sin z); derivative2=2 cos x sin z
    verts=[]; outs=[]
    for vx,vz,wx,wz in fields:
        a=vx*cx; b=vz*cz; c=r*(vx*sx+vz*sz)
        da=wx*cx-vx*vx*sx; db=wz*cz-vz*vz*sz
        dc=r*(wx*sx+wz*sz+vx*vx*cx+vz*vz*cz)
        dia=-2*np.mean((da*sx+db*sz+dc*M)/E)
        n=(a*sx+b*sz+c*M)/E; np_=(a*sx+b*sz+c*Mp)/Ep
        norm=a*a+b*b+c*c
        M0=2*norm-2*n*n; Mq=(1+dot)*norm-2*n*np_
        K0=dia-np.mean(M0/E); Kq=dia-2*np.mean(Mq/(E+Ep))
        chi=(Kq-K0)/hq2; Z=np.mean(M0/(4*E**3)); outs.append((K0,chi,Z,np.sqrt(chi/Z)))
        verts.append((a,b,c,n,np_))
    a,b,c,n,np_=verts[0]; d,e,f,o,op=verts[1]
    M0=2*(a*d+b*e+c*f)-2*n*o
    Mq=(1+dot)*(a*d+b*e+c*f)-n*op-o*np_
    mix=max(abs(np.mean(M0/E)),abs(np.mean(Mq/(E+Ep))),abs(np.mean(M0/(4*E**3))))
    old=-2*np.mean((sx*sx+sz*sz)/E-(sx*sx-sz*sz)**2/E**3)
    print(f'N={N} m={m:.3f} r={r} old={old:+.9f} pure+ K0,chi,Z,c={outs[0]} cross={outs[1]} mix={mix:.2e}',flush=True)
    assert old<0 and mix<1e-12
    if flat:
        for h in (.3,1.,2.5):
            for name,fn in [('plus',plus_map),('cross',cross_map)]:
                xx,zz=fn(x,z,h)
                MM=m+r*(3-np.cos(xx)-cy-np.cos(zz))
                delta=-2*np.mean(np.sqrt(np.sin(xx)**2+sy*sy+np.sin(zz)**2+MM*MM)-E)
                print(f'  {name} h={h} dE={delta:+.4e}',flush=True)
    return outs
for m in (.4,.2,.1,.05,.02,.01): audit(96,m,0,flat=m==.4)
audit(48,.4,0,True); audit(96,.4,1,True)
# Nested read: test arbitrary time-dependent observer and fixed orthogonal probe.
rng=np.random.default_rng(74); n=8
G=np.roll(np.eye(n),1,axis=0); P=np.eye(n)[rng.permutation(n)]
S=np.linalg.qr(rng.normal(size=(n,n)))[0]*np.sqrt(n)
Rs=[np.linalg.qr(rng.normal(size=(n,n)))[0] for _ in range(n)]; Rs.append(Rs[0])
Y=[R@np.linalg.matrix_power(G,t)@P@S for t,R in enumerate(Rs)]
W=[Y[t+1]@Y[t].T/n for t in range(n)]
err=max(np.max(abs(W[t]-Rs[t+1]@G@Rs[t].T)) for t in range(n))
prod=np.eye(n)
for w in W: prod=w@prod
loop=np.max(abs(prod-Rs[0]@np.linalg.matrix_power(G,n)@Rs[0].T))
print('Nested reader covariance residual',err,'closed product residual',loop,'bare G discrepancy',np.max(abs(W[0]-G)))
assert max(err,loop)<1e-12
