from fractions import Fraction as F
import numpy as np
from scipy.stats import binom
import mpmath as mp
import json
from pathlib import Path
mp.mp.dps=100
def quantile(e,p,c=.8):
    ix=np.argsort(e)
    return float(e[ix[np.searchsorted(np.cumsum(p[ix]),c)]])
checks=0
rows=[]
for n in [1,4,46,124,256]:
    w=[F(1,2*j+1) for j in range(n+1)]
    H=sum(w); S=sum((-1)**j*x for j,x in enumerate(w))
    a=(1+S/H)/2; target=4*S
    for M in [64,256,1024,4096]:
        N=M-1; theta=np.arcsin(np.sqrt(float(a)))
        phases=np.arange(M)*2*theta
        history=np.stack([np.cos(phases+theta),np.sin(phases+theta)],axis=1)/np.sqrt(M)
        p=np.sum(abs(np.fft.fft(history,axis=0)/np.sqrt(M))**2,axis=1)
        y=np.arange(M)
        qe=abs(4*float(H)*(2*np.sin(np.pi*y/M)**2-1)-float(target))
        ce=abs(4*float(H)*(2*np.arange(N+1)/N-1)-float(target))
        cp=binom.pmf(np.arange(N+1),N,float(a))
        assert abs(sum(p)-1)<1e-11; checks+=1
        assert abs(sum(cp)-1)<1e-11; checks+=1
        def kernel(phi):
            delta=phi-y/M
            return (np.sinc(M*delta)/np.sinc(delta))**2
        assert max(abs(p-(kernel(theta/np.pi)+kernel(-theta/np.pi))/2))<2e-11; checks+=1
        bound=8*float(H)*(2*np.pi*np.sqrt(float(a*(1-a)))/M+np.pi**2/M**2)
        success=float(sum(p[qe<=bound+1e-12]))
        assert success>=8/np.pi**2-1e-10; checks+=1
        Nc=2*M-1
        c2=4*float(H)*(2*np.arange(Nc+1)/Nc-1)
        c2p=binom.pmf(np.arange(Nc+1),Nc,float(a))
        rows.append(dict(n=n,M=M,oracle_calls=N,A_calls_quantum=M,A_inverse_calls_quantum=N,A_calls_classical=N,classical_p80=quantile(ce,cp),quantum_p80=quantile(qe,p),classical_matched_preparation_p80=quantile(abs(c2-float(target)),c2p),qae_bound=float(bound),qae_success=success))
t=F(1); L=F(2); accelerated=[]
for n in range(257):
    U=L+4*t*F(n+1,2*n+3)
    assert mp.mpf(L.numerator)/L.denominator < mp.pi < mp.mpf(U.numerator)/U.denominator; checks+=1
    assert U-L<=F(1,2**n)*2; checks+=1
    if n in [10,20,47,64,124,256]:
        accelerated.append(dict(n=n,width=str(U-L),width_float=float(U-L),lower=str(L),upper=str(U)))
    t*=F(n+1,2*n+3); L+=2*t
out=dict(assertions=checks,rows=rows,accelerated=accelerated)
Path(__file__).with_name('receipt.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
