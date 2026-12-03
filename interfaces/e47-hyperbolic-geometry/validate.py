"""Reproduce the E47 hyperbolic geometry receipt (NumPy, seed 47)."""
import numpy as np, json
from math import sinh, cosh
m=np.arange(-2,3)
Jp=np.diag(np.sqrt(6-m[:-1]*(m[:-1]+1)), -1)
Jx=(Jp+Jp.T)/2; Jy=(Jp-Jp.T)/(2j); Jz=np.diag(m); I=np.eye(5)
def J(a):
    return np.kron(np.kron(a,I),I)+np.kron(np.kron(I,a),I)+np.kron(np.kron(I,I),a)
C=sum(J(a)@J(a) for a in [Jx,Jy,Jz]).real
c,U=np.linalg.eigh(C); assert np.max(abs(c-np.rint(c)))<1e-10
c=np.rint(c).astype(int); k=(c-6)*(c-30); g=1-k*k/99144; p=k==0
P=U[:,p]@U[:,p].T
assert p.sum()==47 and abs(max(abs(g[~p]))-15/17)<1e-14
rng=np.random.default_rng(47); v=rng.normal(size=125); v[p]=0; v*=1.2/np.linalg.norm(v)
y=np.zeros(125); y[np.flatnonzero(p)[0]]=sinh(.7); t=cosh(.7)
def lift(v):
    r=np.linalg.norm(v)
    return np.r_[cosh(r)*t,cosh(r)*y+(sinh(r)/r if r else 1)*v]
x=lift(v); xp=np.r_[x[0],x[1:]*p]/np.sqrt(1+np.linalg.norm(x[1:]*~p)**2)
yy=np.r_[t,y]; d1=np.linalg.norm(g*v)
z=np.r_[g,np.zeros(3)]; s=np.sqrt(np.maximum(0,1-z*z)); D=np.diag(z); S=np.diag(s)
W=np.block([[D,-S],[S,D]])
state=np.r_[np.r_[v/1.2,np.zeros(3)],np.zeros(128)]; out=W@state
result=dict(spectrum=dict(zip(*[a.tolist() for a in np.unique(c,return_counts=True)])),rank=int(p.sum()),projector_residual=float(np.linalg.norm(P@P-P)),hyperboloid_residual=float(abs(-x[0]**2+x[1:]@x[1:]+1)),projection_residual=float(np.linalg.norm(xp-yy)),initial_normal_distance=1.2,one_step_distance=float(d1),one_step_bound=1.2*15/17,bounds={n:(15/17)**n for n in [40,171,216,220]},unitarity_residual=float(np.linalg.norm(W.T@W-np.eye(256))),ancilla_zero_error=float(np.linalg.norm(out[:125]-g*v/1.2)),postselection_probability=float(out[:128]@out[:128]))
assert d1<=result['one_step_bound'] and all(result[k]<1e-12 for k in ['projector_residual','hyperboloid_residual','projection_residual','unitarity_residual','ancilla_zero_error'])
print(json.dumps(result,indent=2))
