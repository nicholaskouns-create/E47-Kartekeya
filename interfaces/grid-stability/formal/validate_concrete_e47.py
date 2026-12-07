"""Independent exact Casimir certificate and eight-qubit statevector dilation."""
import itertools, math, json
import sympy as S
import numpy as np
from fractions import Fraction
states=list(itertools.product(range(5),repeat=3)); n=len(states)
index={a:i for i,a in enumerate(states)}
Jp=S.zeros(n); Jm=S.zeros(n); Z=S.diag(*[6-sum(a) for a in states]); W=S.diag(*[math.prod(math.comb(4,i) for i in a) for a in states])
for col,a in enumerate(states):
 for k in range(3):
  if a[k]>0:
   b=list(a);b[k]-=1;Jp[index[tuple(b)],col]=5-a[k]
  if a[k]<4:
   b=list(a);b[k]+=1;Jm[index[tuple(b)],col]=a[k]+1
C=Jm*Jp+Z*Z+Z
assert W*Jm==Jp.T*W and W*C==C.T*W
assert Jp*Jm-Jm*Jp==2*Z
I=S.eye(n); spec=[0,2,6,12,20,30,42]; counts={l:0 for l in spec}; P=S.zeros(n); block_sizes=[]
for k in range(13):
 ids=[i for i,a in enumerate(states) if sum(a)==k]; block_sizes.append(len(ids)); A=C.extract(ids,ids); B=W.extract(ids,ids); m=len(ids); im=S.eye(m)
 sectors=[]
 for l in spec:
  X=im
  for mu in spec:
   if l!=mu:X=X*(A-mu*im)/S.Integer(l-mu)
  assert X*X==X and A*X==l*X and B*X==X.T*B
  counts[l]+=int(S.trace(X));sectors.append(X)
  if l in (6,30):
   for i,ii in enumerate(ids):
    for j,jj in enumerate(ids):P[ii,jj]+=X[i,j]
 assert sum(sectors,S.zeros(m))==im
 assert all(sectors[i]*sectors[j]==S.zeros(m) for i in range(7) for j in range(i))
assert list(counts.values())==[1,9,25,28,27,22,13]
K=(C-6*I)*(C-30*I);Q=I-P;G=I-K*K/99144
assert P*P==P and K*P==S.zeros(n) and G*P==P and P*G==P and S.trace(P)==47
factors={l:1-Fraction((l-6)**2*(l-30)**2,99144) for l in spec}; q=max(abs(v) for l,v in factors.items() if l not in (6,30)); assert q==Fraction(15,17)
w=np.sqrt(np.array(W.diagonal(),dtype=float).ravel());P0=np.array(P,float)*w[:,None]/w[None,:];G0=np.array(G,float)*w[:,None]/w[None,:]
assert np.linalg.norm(P0-P0.T)<1e-12
Gq=np.zeros((128,128));Gq[:125,:125]=G0;Gq[125:,125:]=np.eye(3); vals,U=np.linalg.eigh(Gq);B=(U*np.sqrt(np.maximum(0,1-vals**2)))@U.T
D=np.block([[Gq,B],[B,-Gq]]);unitarity=np.linalg.norm(D.T@D-np.eye(256),ord=2)
assert unitarity<1e-12
rng=np.random.default_rng(47);x=rng.normal(size=125)+1j*rng.normal(size=125);x/=np.linalg.norm(x);x7=np.pad(x,(0,3));dilation=D@np.r_[x7,np.zeros(128)];post=dilation[:128];assert np.linalg.norm(post-Gq@x7)<1e-12
r0=np.linalg.norm((np.eye(125)-P0)@x);y=x.copy()
for _ in range(220):y=G0@y
r220=np.linalg.norm(y-P0@x);bound=float(q**220)*r0
print(json.dumps(dict(dim=n,blocks=block_sizes,spectrum=counts,rank=47,factors={str(k):str(v) for k,v in factors.items()},q=str(q),quantum_qubits=8,unitarity_residual=unitarity,postselection_error=float(np.linalg.norm(post-Gq@x7)),initial_complement=float(r0),residual_220=float(r220),bound_220=float(bound),all_exact_checks='PASS'),indent=2))
