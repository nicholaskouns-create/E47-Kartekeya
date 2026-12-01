import itertools as it, numpy as np, sympy as s, json
from fractions import Fraction
rng=np.random.default_rng(47)
counts={'CNF':0,'SAT':0,'UNSAT':0,'polynomial_selector':0,'elimination':0,'quantum_blocks':0,'recruitment':0,'amortization':0}; err=0.
for n in range(1,7):
 X=np.array(list(it.product([0,1],repeat=n))); d=len(X)
 for trial in range(30):
  clauses=[]
  for j in range(2*n+1):
   ids=rng.choice(n,min(n,3),replace=False); signs=rng.integers(0,2,len(ids)); clauses.append(np.any(X[:,ids]==signs,axis=1))
  if trial%3==0: clauses.extend([X[:,0]==0,X[:,0]==1])
  A=np.sum(~np.array(clauses),axis=0); p=A==0; r=int(p.sum()); counts['CNF']+=1; counts['SAT' if r else 'UNSAT']+=1
  assert np.array_equal(p,np.all(clauses,axis=0))
  for a in set(A):
   f=Fraction(1)
   for k in range(1,len(clauses)+1): f*=1-Fraction(int(a),k)
   assert f==int(a==0)
  counts['polynomial_selector']+=1
  R=p.reshape((2,)*n).astype(int)
  for i in range(n):
   a,b=R[0],R[1]; R=a+b-a*b; assert np.array_equal(R,np.logical_or(a,b)); counts['elimination']+=1
  assert int(R)==int(r>0)
  z=rng.normal(size=d)+1j*rng.normal(size=d); z/=np.linalg.norm(z)
  for beta in [.1,1,10]:
   f=np.exp(-beta*A/2); g=np.sqrt(-np.expm1(-beta*A)); U=np.block([[np.diag(f),np.diag(g)],[np.diag(g),-np.diag(f)]])
   out=U@np.r_[z,np.zeros(d)]; v=out[:d]; residual=max(np.max(abs(U.T@U-np.eye(2*d))),abs(np.sum(abs(v[p])**2)-np.sum(abs(z[p])**2))); err=max(err,residual); assert residual<1e-12; counts['quantum_blocks']+=1
  if r:
   P=np.diag(p.astype(float)); Q=np.eye(d)-P; R=P@rng.normal(size=(d,d))@Q; G=P+R; norm=np.linalg.norm(G,2); B=G/norm
   residual=max(np.max(abs(G@G-G)),abs(norm**2-1-np.linalg.norm(R,2)**2)); err=max(err,residual); assert residual<1e-10; assert np.sum(B*B)/d<=r/d+1e-12; counts['recruitment']+=1
for j in range(1000):
 c=rng.integers(0,100,20); psi=rng.integers(0,100,21); a=c+np.diff(psi); assert sum(c)==sum(a)+psi[0]-psi[-1]; assert sum(c)<=sum(a)+psi[0]; counts['amortization']+=1
x,y=s.symbols('x y'); assert s.expand(x+y-x*y-(1-(1-x)*(1-y)))==0
print(json.dumps({'checks':counts,'maximum_absolute_residual':err,'universal_polynomial_closure':'not established','hardware':False},indent=2))
