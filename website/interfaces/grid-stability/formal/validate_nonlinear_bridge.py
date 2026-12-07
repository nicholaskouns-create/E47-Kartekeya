"""Synthetic physical coupling witness and nonlinear E47 statevector checks."""
import math, json
from fractions import Fraction as F
import numpy as np
QF=F(15,17)
def physical(e):
    H=F(1000); f0=F(50); dp=2*e; dpmax=F(4); fd=f0*dp/(2*H)
    K=F(100); loss=2*e; df=-loss/K; dfcrit=F(1,2)
    M=F(2); w=e; wmax=F(1); acc=2*e; tc=F(1,10); tcrit=F(1,5)
    dw=f0*acc*tc/(2*H); dwcrit=F(1,10)
    den=F(2); L=F(1); pre=F(10); out=2*e; post=pre+L*out/den; cap=F(15)
    hs=F(800); hv=F(200); hm=F(500); R=F(1); worst=f0*dpmax/(2*(hs+hv))
    assert H>0 and f0>0 and abs(dp)<=dpmax and 2*H*fd==f0*dp
    assert K>0 and -K*df==loss and loss<K*dfcrit
    assert M>=0 and abs(w)<=wmax
    assert acc>=0 and tc<=tcrit and 2*H*dw==f0*acc*tc and f0*acc*tcrit<=2*H*dwcrit
    assert den>0 and abs(L)<=den and out>=0 and pre+out<=cap and abs(pre)+abs(out)<=cap and den*post==den*pre+L*out
    assert hm>0 and hs+hv>=hm and worst>=0 and 2*(hs+hv)*worst==f0*dpmax and f0*dpmax<=2*hm*R
    assert abs(fd)<=f0*dpmax/(2*H) and df>-dfcrit and 0<=M*w*w/2<=M*wmax*wmax/2
    assert dw<=dwcrit and post<=cap and abs(post)<=cap and worst<=R
    assert abs(post-10)==e
def run():
    e=F(1,2); e0=e; exact_steps=5
    for k in range(exact_steps):
        physical(e); V=e*e; u=e/(1+V); U=u*u; w=e; D=F(1,2); r=U-V+D*w*w
        en=QF*u; Vn=en*en
        assert U-V==-D*w*w+r and r<=D*w*w and Vn==QF*QF*U
        assert Vn<=QF*QF*V and en<=QF**(k+1)*e0
        e=en
    physical(e)
    z=np.diag(np.arange(2,-3,-1,dtype=float)); jp=np.zeros((5,5))
    for i,m in enumerate([1,0,-1,-2],1): jp[i-1,i]=math.sqrt(6-m*(m+1))
    I5=np.eye(5)
    def tot(A): return np.kron(np.kron(A,I5),I5)+np.kron(np.kron(I5,A),I5)+np.kron(np.kron(I5,I5),A)
    J=tot(jp); Z=tot(z); C=J.T@J+Z@Z+Z; vals,S=np.linalg.eigh(C); labels=np.rint(vals).astype(int)
    assert np.max(np.abs(vals-labels))<1e-10
    keep=np.isin(labels,[6,30]); assert keep.sum()==47
    factors=1-((labels-6)*(labels-30))**2/99144
    q=float(QF); assert abs(np.max(abs(factors[~keep]))-q)<1e-14
    P=S[:,keep]@S[:,keep].T; G=(S*factors)@S.T
    rng=np.random.default_rng(47); a=rng.normal(size=125); a/=np.linalg.norm(a)
    p=a[keep].copy(); initial=float(np.linalg.norm(a[~keep])); max_ratio=0.; max_leak=0.; energy_violations=0; x=a.copy()
    for k in range(220):
        V=float(x[~keep]@x[~keep]); pre=x.copy(); pre[~keep]/=1+V
        U=float(pre[~keep]@pre[~keep]); y=factors*pre; Vn=float(y[~keep]@y[~keep])
        energy_violations+=int(U>V*(1+1e-13) or Vn>q*q*V*(1+1e-13))
        max_ratio=max(max_ratio, math.sqrt(Vn/V)); max_leak=max(max_leak,float(np.linalg.norm(y[keep]-p)))
        assert math.sqrt(Vn)<=q**(k+1)*initial*(1+1e-12)
        x=y
    assert energy_violations==0 and max_leak==0
    xp=np.zeros(125); xp[keep]=p; yp=factors*xp; assert np.array_equal(xp,yp)
    G7=np.eye(128); G7[:125,:125]=G; lam,B=np.linalg.eigh(G7)
    root=(B*np.sqrt(np.maximum(0.,1-lam**2)))@B.T
    W=np.block([[G7,root],[root,-G7]])
    pre=a.copy(); pre[~keep]/=1+initial**2; pre7=np.pad(S@pre,(0,3))
    actual=(W@np.r_[pre7,np.zeros(128)])[:128]
    unit=float(np.linalg.norm(W.T@W-np.eye(256),ord=2)); err=float(np.linalg.norm(actual-G7@pre7)); assert unit<1e-12 and err<1e-12
    return dict(status='PASS',scope='synthetic normalized physical witness and concrete encoded nonlinear map; no measured physical recovery certification',q='15/17',energy_ratio='225/289',exact_physical_steps=exact_steps,physical_hypothesis_sets=exact_steps+1,carrier_dimension=125,protected_dimension=47,complement_dimension=78,nonlinear_steps=220,max_step_ratio=max_ratio,energy_violations=energy_violations,protected_coordinate_drift=max_leak,initial_error=initial,final_error=float(np.linalg.norm(x[~keep])),bound_220=q**220*initial,quantum_qubits=8,unitarity_residual=unit,linear_stage_postselection_error=err,telemetry_coupling='NOT_ESTABLISHED')
if __name__=='__main__': print(json.dumps(run(),indent=2))
