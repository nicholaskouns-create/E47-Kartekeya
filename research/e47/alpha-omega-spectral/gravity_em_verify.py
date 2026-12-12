import json
from fractions import Fraction as F
import numpy as np
from scipy.linalg import expm
from scipy.optimize import brentq
import sympy as sp
m=np.arange(-2,3,dtype=float)
Jp=np.diag(np.sqrt(6-m[:-1]*(m[:-1]+1)),-1)
I5=np.eye(5); I=np.eye(125)
def total(a):
    return np.kron(np.kron(a,I5),I5)+np.kron(np.kron(I5,a),I5)+np.kron(np.kron(I5,I5),a)
X,Y,Z=map(total,[(Jp+Jp.T)/2,(Jp-Jp.T)/(2j),np.diag(m)])
C=X@X+Y@Y+Z@Z
K=(C-6*I)@(C-30*I)
w,U=np.linalg.eigh(C); mask=np.isclose(w,6)|np.isclose(w,30); P=U[:,mask]@U[:,mask].conj().T; Q=I-P
norm=lambda a:float(np.linalg.norm(a,2))
charge=lambda a:float(np.trace(a@Z@Z).real)
A=expm(.37*P); logdet=np.linalg.slogdet(A)[1]/125
P8=np.zeros((128,128),complex); P8[:125,:125]=P; Q8=np.eye(128)-P8
W=np.block([[P8,Q8],[Q8,-P8]])
phi=np.zeros((128,128),complex); phi[:125,:125]=I/np.sqrt(125)
psi=W@np.vstack([phi,np.zeros_like(phi)]); branch=psi[:128]; Z8=np.zeros_like(P8);Z8[:125,:125]=Z
p0=float(np.vdot(branch,branch).real); q2=float(np.vdot(branch,Z8@Z8@branch).real)
o=F(47,125); beta=o/(1+4*o); s,t,M=sp.symbols('s T M',real=True); O=sp.Rational(47,125); V=sp.exp((1+4*O)*s); Vq=M**4*O*s**2/2
assert sp.simplify(sp.diff(V,s)-(1+4*O)*V)==0
assert sp.simplify(sp.diff(Vq,s).subs(s,t/M**4)-O*t)==0
r=brentq(lambda s:s+np.exp(float(o)*s),-3,0)
base=125+156*np.pi**2/125; target=137.035999177; chi=(target-125)/(base-125)
out=dict(rank=int(mask.sum()),casimir_multiplicities={str(int(x)):int(n) for x,n in zip(*np.unique(np.rint(w).astype(int),return_counts=True))},lie_residual=norm(X@Y-Y@X-1j*Z),projector_residual=norm(P@P-P),kernel_residual=norm(K@P),charge_commutator_residual=norm(P@Z-Z@P),charge_protected=charge(P),charge_complement=charge(Q),charge_total=charge(I),determinant_residual=abs(logdet-.37*float(o)),unitary_residual=norm(W.conj().T@W-np.eye(256)),quantum_p0=p0,quantum_joint_charge_moment=q2,quantum_norm=float(np.vdot(psi,psi).real),beta=str(beta),quadratic_dust_s=r,quadratic_dust_stationary_residual=abs(r+np.exp(float(o)*r)),quadratic_dust_hessian=float(o)+float(o)**2*np.exp(float(o)*r),alpha_inverse_model=base,alpha_model=1/base,relative_percent=(base-target)/target*100,comparator=target,chi_calibrated=chi,delta_calibrated=1-chi,alpha_inverse_calibrated=125+chi*(base-125))
assert out['rank']==47 and abs(charge(P)-270)<1e-9 and abs(p0-.376)<1e-12 and abs(q2-2.16)<1e-12 and out['unitary_residual']<1e-12 and out['kernel_residual']<1e-9
print(json.dumps(out,indent=2))
