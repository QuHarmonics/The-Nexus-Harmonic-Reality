import numpy as np, json, math, pathlib
from scipy.fft import rfft
from matplotlib import pyplot as plt
O=pathlib.Path('/mnt/data')

def reversal(x,n):
    out=0
    for i in range(n):
        out=(out<<1)|(x&1)
        x>>=1
    return out

def facing(x,n):
    y=reversal(x,n)
    return x^((1<<n)-1) if y==x else y

def ring(n):
    N=1<<n
    reps=[i for i in range(N) if i<facing(i,n)]
    return np.array(reps[:-1]+[facing(reps[-1],n),reps[-1]]+[facing(x,n) for x in reversed(reps[:-1])], dtype=np.int64)

def spectral_energy(signal):
    F=np.fft.rfft(signal)
    E=np.abs(F)**2
    if len(signal)%2==0:
        E[1:-1]*=2
    else:
        E[1:]*=2
    return E,F

def main(n):
    R=ring(n);N=1<<n
    assert len(R)==N and len(set(R.tolist()))==N
    assert all(int(R[N-1-t])==facing(int(R[t]),n) for t in range(N))
    pal=np.array([reversal(int(w),n)==w for w in R])
    L=np.stack([( (R>>(n-1-i)) &1).astype(float)-0.5 for i in range(n)])
    D=np.stack([L[i,::-1]-L[n-1-i] for i in range(n)])
    assert np.all(D[:,~pal]==0)
    assert np.all(np.abs(D[:,pal])==1)
    alpha=np.exp(2j*np.pi*np.arange(N//2+1)/N)
    E_res=[];maxerrs=[]
    for i in range(n):
        Fi=np.fft.rfft(L[i]); Fr=np.fft.rfft(L[n-1-i]); Fd=np.fft.rfft(D[i])
        err=np.max(np.abs(alpha*np.conj(Fi)-Fr-Fd))
        maxerrs.append(float(err));assert err<2e-9,err
        E_res.append(float(np.sum(D[i]*D[i])))
    w=(R-(N-1)/2)/N
    energies,F=spectral_energy(w)
    total=energies[1:].sum()
    indices=np.argsort(energies[1:])[::-1]+1
    top10=[(int(k), round(float(energies[k]/total),6)) for k in indices[:10]]
    eff=(total**2/np.sum(energies[1:]**2))
    # Compare to numeric counter. This is a useful control as it has the same domain and equal energy.
    c=(np.arange(N)-(N-1)/2)/N
    Ec,Fc=spectral_energy(c)
    n90=int(np.searchsorted(np.cumsum(energies[indices])/total,0.90)+1)
    n99=int(np.searchsorted(np.cumsum(energies[indices])/total,0.99)+1)
    Ec_ratio=float(Ec[1]/Ec[1:].sum())
    calc = dict(n=n,N=N, palindrome=int(pal.sum()), defect_frac=float(pal.mean()), exact_palindrome_formula=2**math.ceil(n/2),
                spectral_identity_max_error=float(max(maxerrs)), defect_L2_per_lane=E_res,
                raw_top10=top10, raw_top1=float(energies[indices[0]]/total), raw_90pct_modes=n90,
                raw_99pct_modes=n99,raw_effective_modes=float(eff), count_first_mode=Ec_ratio,
                retained_fft_information_100pct=True)
    return calc,R,L,D,pal,w,F

if __name__=='__main__':
    results=[]
    for n in [4,6,8,10,12,14]:
        r,R,L,D,pal,w,F=main(n);results.append(r)
        print(f"n={n:>2}, N={len(R):>6}, pal={r['palindrome']:>3}, defect={r['defect_frac']:.4f}, "
              f"first={r['raw_top10'][0]}, top90={r['raw_90pct_modes']:>4}, top99={r['raw_99pct_modes']:>5}, "
              f"spectral_id_err={r['spectral_identity_max_error']:.2e}")
    (O/'ring_fft_results.json').write_text(json.dumps(results,indent=2))
    n=10
    r,R,L,D,pal,w,F=main(n);N=len(R)
    fig,axs=plt.subplots(3,1,figsize=(12,10),layout='constrained')
    axs[0].plot(np.arange(N),w,lw=0.8);axs[0].set(title=f'Native ring $R_{{{n}}}$ word-value wave (normalized)',xlabel='Native ring address $t$',ylabel='Word value')
    E,_=spectral_energy(w)
    axs[1].plot(np.arange(len(E))[1:],E[1:]/E[1:].sum(),lw=0.9);axs[1].set(xscale='log',yscale='log',title='FFT power fraction per nonzero frequency',xlabel='Fourier bin $k$',ylabel='Power fraction')
    axs[2].plot(np.arange(N),D[0],linewidth=0.8,label='mirror-symmetry defect, bit lane 0');axs[2].scatter(np.nonzero(pal)[0],D[0,pal],s=7,alpha=0.5,label='palindromic addresses');axs[2].set(xlabel='Native ring address $t$',ylabel='Defect',title='Mirror residual is exactly supported on palindrome contacts');axs[2].legend(loc='upper right')
    fig.savefig(O/'ring_fft_wave_spectrum.png',dpi=160);plt.close(fig)
    # Paired bits, parity of projections, defect spectrum
    fig,axs=plt.subplots(2,1,figsize=(12,7),layout='constrained')
    f0=np.fft.rfft(L[0]); fn=np.fft.rfft(L[n-1]); defect=np.fft.rfft(D[0]); k=np.arange(len(f0))
    axs[0].plot(k[1:],np.abs(f0[1:]),label='|FFT(bit 0)|');axs[0].plot(k[1:],np.abs(fn[1:]),label='|FFT(bit 9)|',alpha=.8);axs[0].set(xlabel='Frequency bin',ylabel='Amplitude',title='Paired bit-lane spectra');axs[0].legend()
    axs[1].plot(k[1:],np.abs(defect[1:]),label='|FFT(palindrome defect)|');axs[1].set(xlabel='Frequency bin',ylabel='Amplitude',title='What remains after exact facing/reversal transport');axs[1].legend()
    fig.savefig(O/'ring_fft_bit_lane_defect.png',dpi=160);plt.close(fig)
