import sympy as s, numpy as np, json, math
from fractions import Fraction as F
from pathlib import Path
I5=s.eye(5); Jz=s.diag(-2,-1,0,1,2); Jp=s.zeros(5)
for i,m in enumerate(range(-2,2)): Jp[i+1,i]=s.sqrt(6-m*(m+1))
# Rational similarity basis: J+ e_m=(2-m)e_(m+1), J- e_m=(2+m)e_(m-1).
R=s.zeros(5); L=s.zeros(5)
for i,m in enumerate(range(-2,3)):
 if i<4:R[i+1,i]=2-m
 if i>0:L[i-1,i]=2+m
ks=lambda x: sum((s.kronecker_product(*[x if i==j else I5 for i in range(3)]) for j in range(3)),s.zeros(125))
Z,U,V=map(ks,(Jz,R,L)); I=s.eye(125); C=Z*Z+(U*V+V*U)/2
cs=[0,2,6,12,20,30,42]; ds=[1,9,25,28,27,22,13]
B=(C-6*I)*(C-30*I); K=B; B=K*K
vals=[(c-6)**2*(c-30)**2 for c in cs]; S=sorted(set(vals)-{0}); P=I
for v in S:P=P*(I-B/v)
Q=I-P
assert P*P==P and K*P==s.zeros(125) and s.trace(P)==47
# Independently verify spectral multiplicities using exact Lagrange projectors.
for c,d in zip(cs,ds):
 E=I
 for h in cs:
  if h!=c:E=E*(C-h*I)/(c-h)
 assert s.trace(E)==d and C*E==c*E
T=P+Q/5; assert T*(P+5*Q)==I and T**3==P+Q/125
# Orthogonal spectral basis: exact rational Newton eigenvalues.
gamma=min(S); upper=max(S); A=[F(1)-F(2*v,gamma) for v in vals]; target=[int(v==0) for v in vals]
rows=[]; X=A[:]
for k in range(11):
 r=max(abs((1+x)/2-t) for x,t in zip(X,target)); a=F(15,16)**(2**k); assert r==a/(1-a)
 rows.append({'k':k,'error':float(r)})
 assert all(X); X=[(x+1/x)/2 for x in X]
# Physical contraction: Newton projector overshoots below zero on Q at k>=1;
# at k=9 absolute eigenvalues <=1, so dilation is valid without clipping.
k=9; a=F(15,16)**(2**k); X=A[:]
for _ in range(k):X=[(x+1/x)/2 for x in X]
D=np.repeat([float((1+x)/2) for x in X],ds); Pdiag=np.repeat(target,ds)
# 7 carrier qubits, unused states zero. One ancilla via block dilation.
rng=np.random.default_rng(47); psi=rng.normal(size=125)+1j*rng.normal(size=125); psi/=np.linalg.norm(psi); psi=np.pad(psi,(0,3)); p=np.pad(Pdiag,(0,3)); d=np.pad(D,(0,3)); q=np.pad(1-Pdiag,(0,3))
def simulate(d):
 assert np.max(np.abs(d))<=1
 H=np.diag(d); J=np.diag(np.sqrt(1-d*d)); W=np.block([[H,-J],[J,H]]); state=W@np.r_[psi,np.zeros(128)]; got=state[:128]; expect=p*psi
 err=float(np.linalg.norm(got-expect)); uni=float(np.linalg.norm(W.conj().T@W-np.eye(256))); success=float(np.vdot(got,got).real)
 assert uni<1e-12 and np.allclose(got,d*psi,atol=1e-14)
 return {'unitarity_frobenius':uni,'state_error_vs_exact_P':err,'success':success}
res={'casimir_spectrum':cs,'multiplicities':ds,'B_spectrum':vals,'rank':int(s.trace(P)),'exact_matrix_checks':['P^2=P','KP=0','trace(P)=47','seven exact spectral projectors','T(1/5)T(5)=I','T(1/5)^3=P+Q/125'],'newton':rows,'stationary_steps_1e-13':math.ceil(math.log(1e-13)/math.log(15/17)),'quantum':{'newton_k9':simulate(d),'exact_projector':simulate(p),'stationary_n240':simulate(p+(15/17)**240*q)},'quantum_basis':'orthonormal Casimir spectral basis; 125 used carrier states, 3 zero-padded, one ancilla; deterministic seed 47; classical statevector, not gate-compiled hardware'}
Path(__file__).with_name('results.json').write_text(json.dumps(res,indent=2)+'\n');print(json.dumps(res,indent=2))
