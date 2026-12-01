import numpy as np,itertools,json
rng=np.random.default_rng(47)
checks=cases=sat=0; err=0.; peak=0
for n in range(1,9):
 for trial in range(40):
  F={frozenset(int(v)*int(s) for v,s in zip(rng.choice(np.arange(1,n+1),min(n,3),replace=False),rng.choice([-1,1],min(n,3)))) for _ in range(3*n)}
  if trial%4==0:F.update([frozenset([1]),frozenset([-1])])
  def energies(F,vs):
   X=np.array(list(itertools.product([0,1],repeat=len(vs))),dtype=int).reshape(2**len(vs),len(vs)); A=np.zeros(len(X),int)
   for c in F:
    ok=np.zeros(len(X),bool)
    for l in c:ok |= X[:,vs.index(abs(l))]==int(l>0)
    A+=~ok
   return A
  A=energies(F,list(range(1,n+1))); sat+=int(np.any(A==0)); cases+=1
  for i in range(1,n+1):
   a=[c-{i} for c in F if i in c]; b=[c-{-i} for c in F if -i in c]; G={c for c in F if i not in c and -i not in c}
   for u in a:
    for v in b:
     r=u|v
     if not any(-l in r for l in r):G.add(r)
   F={c for c in G if not any(d<c for d in G)}; peak=max(peak,len(F))
   B=energies(F,list(range(i+1,n+1))); p=A==0; q=B==0; h=len(B)
   assert np.array_equal(q,p[:h]|p[h:])
   # coherent OR oracle: compute q into ancilla by controlled X, then uncompute inputs implicitly via classical diagonal oracle
   z=rng.normal(size=h)+1j*rng.normal(size=h); z/=np.linalg.norm(z); state=np.zeros((2,h),complex); state[0]=z; out=state.copy(); out[:,q]=state[::-1,q]; assert np.allclose(out[1],z*q)
   # imaginary time dilation on original carrier, ancilla rotation
   z=rng.normal(size=len(A))+1j*rng.normal(size=len(A)); z/=np.linalg.norm(z)
   for t in [.1,1,10]:
    f=np.exp(-t*A); g=np.sqrt(-np.expm1(-2*t*A)); u=f*z; v=g*z
    e=max(abs(np.vdot(u,u).real+np.vdot(v,v).real-1),abs(np.sum(abs(u[p])**2)-np.sum(abs(z[p])**2)),np.max(abs(f*f+g*g-1))); err=max(err,e); assert e<1e-12; checks+=1
   A=B
  assert bool(A[0]==0)==bool(energies(F,[])[0]==0)
print(json.dumps(dict(cases=cases,SAT=sat,UNSAT=cases-sat,eliminations=1440,quantum_dilations=checks,OR_oracles=1440,max_residual=err,peak_clauses=peak),indent=2))