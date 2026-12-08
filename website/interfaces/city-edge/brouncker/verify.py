from fractions import Fraction as F
from math import gcd
import numpy as np
import mpmath as mp
import json
from pathlib import Path
mp.mp.dps=100
Aprev,A=1,1; Bprev,B=0,1
S=F(1); checks=0; rows=[]; max_norm=0.; max_error=0.
for n in range(1,257):
    k=(2*n-1)**2
    Aprev,A=A,2*A+k*Aprev
    Bprev,B=B,2*B+k*Bprev
    S+=F((-1)**n,2*n+1)
    assert F(B,A)==S; checks+=1
    assert A==(2*n+1)*Aprev; checks+=1
    assert B*Aprev-Bprev*A==(-1)**n*Aprev**2; checks+=1
    assert F(B,A)-F(Bprev,Aprev)==F((-1)**n,2*n+1); checks+=1
    approx=mp.mpf(4*B)/A
    assert 0<(-1)**n*(approx-mp.pi)<mp.mpf(4)/(2*n+3); checks+=1
    # Hadamard test of diagonal sign oracle, using positive odd-reciprocal weights.
    d=1<<(n.bit_length()); w=[F(1,2*j+1) for j in range(n+1)]; H=sum(w,F(0))
    psi=np.zeros(d,dtype=complex); psi[:n+1]=np.sqrt([float(x/H) for x in w]); signs=np.ones(d); signs[1:n+1:2]=-1
    state=np.zeros((2,d),dtype=complex); state[0]=psi
    had=np.array([[1,1],[1,-1]],dtype=complex)/np.sqrt(2)
    state=had@state; state[1]*=signs; state=had@state
    p0=float(np.vdot(state[0],state[0]).real); p1=float(np.vdot(state[1],state[1]).real)
    exact_p0=sum(w[::2],F(0))/H; exact_p1=sum(w[1::2],F(0))/H
    assert exact_p0+exact_p1==1; checks+=1
    assert 4*H*(exact_p0-exact_p1)==4*S; checks+=1
    estimate=4*float(H)*(p0-p1); err=abs(estimate-float(4*S)); norm=abs(p0+p1-1)
    assert norm<1e-13; checks+=1
    assert abs(p0-float(exact_p0))<1e-13 and abs(p1-float(exact_p1))<1e-13; checks+=1
    assert err<1e-12; checks+=1
    max_norm=max(max_norm,norm); max_error=max(max_error,err)
    if n in (1,4,16,64,125,124,256): rows.append(dict(n=n,qubits=n.bit_length()+1,pi_approx=estimate,exact_approx=float(4*S),error_vs_pi=float(abs(approx-mp.pi)),state_error=norm,readout_error=err))
assert gcd(355,113)==1; checks+=1
result=dict(assertions=checks,rounds=256,max_norm_error=max_norm,max_readout_error=max_error,rows=rows,scope='NumPy statevector simulation with direct weighted state preparation; no physical quantum hardware or gate synthesis; exact rational probability identity independently checked.')
Path(__file__).with_name('receipt.json').write_text(json.dumps(result,indent=2)); print(json.dumps(result,indent=2))
