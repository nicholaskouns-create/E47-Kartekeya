import numpy as np, itertools, sympy as s, json
from pathlib import Path
rng=np.random.default_rng(47)
checks=0; residual=0.; cases=0
x,y,z=s.symbols('x y z')
for l in (2,5):
 b=[x**i*y**j*z**(l-i-j) for i in range(l+1) for j in range(l-i+1)]
 M=s.Matrix([[s.Poly(sum(s.diff(p,t,2) for t in (x,y,z)),x,y,z).coeff_monomial(q) for p in b] for q in [x**i*y**j*z**(l-2-i-j) for i in range(l-1) for j in range(l-1-i)]])
 assert len(M.nullspace())==2*l+1; checks+=1
C=np.repeat([0,2,6,12,20,30,42],[1,9,25,28,27,22,13]); B=((C-6)*(C-30))**2
assert sum(B==0)==47; checks+=1
for n in range(1,9):
 X=np.array(list(itertools.product([0,1],repeat=n)))
 for trial in range(20):
  clauses=[]
  for j in range(2*n):
   ids=rng.choice(n,min(3,n),replace=False); signs=rng.integers(0,2,len(ids)); clauses.append(np.any(X[:,ids]==signs,axis=1))
  if trial%4==0: clauses.extend([X[:,0]==0,X[:,0]==1])
  A=np.sum(~np.array(clauses),axis=0); P=A==0; m=len(clauses); F=1-A/m
  assert np.array_equal(P,np.all(clauses,axis=0)); assert np.all(F[P]==1); assert np.all(F[~P]<=1-1/m+1e-15); checks+=3
  D=A[:,None]+B[None,:]; assert np.sum(D==0)==47*np.sum(P); checks+=1
  # product contraction, padded 125 internal coordinates to 128
  g=1-B/99144; g=np.r_[g,np.zeros(3)]; f=(F[:,None]*g[None,:]).ravel(); p=((A[:,None]==0)&(np.r_[B==0,[False]*3][None,:])).ravel()
  psi=rng.normal(size=f.size)+1j*rng.normal(size=f.size); psi/=np.linalg.norm(psi)
  for k in (1,5,20):
   a=f**k; b=np.sqrt(np.maximum(0,1-a*a)); u=a*psi; v=b*psi
   e=max(abs(np.vdot(u,u).real+np.vdot(v,v).real-1),abs(np.vdot(u[p],u[p]).real-np.vdot(psi[p],psi[p]).real)); assert e<1e-12; residual=max(residual,e); checks+=1
  cases+=1
out=dict(cases=cases,assertion_groups=checks,quantum_dilation_checks=cases*3,max_residual=residual,max_qubits=16,universal_polynomial_closure=False)
Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=2)); print(out)