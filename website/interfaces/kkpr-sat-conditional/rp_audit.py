import numpy as np,itertools,json
rng=np.random.default_rng(47)
counts={'cases':0,'SAT':0,'UNSAT':0,'eliminations':0,'quantum_checks':0}; residual=0.; peak=0
for n in range(1,9):
 x=np.array(list(itertools.product([0,1],repeat=n))); d=len(x)
 for t in range(20):
  clauses=[]
  for j in range(3*n):
   ids=rng.choice(n,min(3,n),replace=False); clauses.append(np.any(x[:,ids]==rng.integers(0,2,len(ids)),axis=1))
  if t%4==0: clauses.extend([x[:,0]==0,x[:,0]==1])
  A=np.sum(~np.array(clauses),axis=0); P=A==0; R=P.reshape((2,)*n).astype(int); peak=max(peak,R.size)
  counts['cases']+=1; counts['SAT' if P.any() else 'UNSAT']+=1
  for i in range(n):
   a,b=R[0],R[1]; R=1-(1-a)*(1-b); assert np.array_equal(R,np.logical_or(a,b)); counts['eliminations']+=1
  assert bool(R)==P.any()
  z=rng.normal(size=d)+1j*rng.normal(size=d); z/=np.linalg.norm(z)
  for tau in [.1,1,10]:
   f=np.exp(-tau*A); g=np.sqrt(-np.expm1(-2*tau*A)); u=f*z; v=g*z
   e=max(np.max(abs(f*f+g*g-1)),abs(np.vdot(u,u).real+np.vdot(v,v).real-1),abs(np.sum(abs(u[P])**2)-np.sum(abs(z[P])**2)))
   assert e<1e-12; residual=max(residual,e); counts['quantum_checks']+=1
result=dict(counts=counts,max_residual=residual,peak_explicit_entries=peak,method='explicit truth tables and ancilla block statevector simulation',polynomial_closure=False)
print(json.dumps(result,indent=2))
