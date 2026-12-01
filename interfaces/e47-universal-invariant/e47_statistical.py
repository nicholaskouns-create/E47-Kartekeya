import numpy as np, sympy as s, json
from scipy.linalg import expm
b=s.symbols('beta', nonnegative=True); n=s.symbols('n',integer=True,positive=True); d=s.Rational(1,200); Z=47+78*s.exp(-b*d); p=47/Z; E=-s.diff(s.log(Z),b); var=s.diff(s.log(Z),b,2)
assert s.simplify(s.diff(p,b)-d*p*(1-p))==0
assert s.simplify(E-d*(1-p))==0
assert s.simplify(var-d*d*p*(1-p))==0
assert s.limit(p,b,s.oo)==1
m=np.arange(2,-3,-1); Jp=np.diag(np.sqrt(6-m[1:]*(m[1:]+1)),1); I=np.eye(5); J=[(Jp+Jp.T)/2,(Jp-Jp.T)/(2j),np.diag(m)]; T=[np.kron(np.kron(a,I),I)+np.kron(np.kron(I,a),I)+np.kron(np.kron(I,I),a) for a in J]; C=sum(a@a for a in T); l,V=np.linalg.eigh(C); W=V[:,np.isclose(l,6)|np.isclose(l,30)]; P=W@W.conj().T; Q=np.eye(125)-P; H=Q/200; assert W.shape[1]==47
# exact diagonal representative, all moments by projector identity
Qe=s.diag(*([0]*47+[1]*78)); He=Qe/200; assert He*He==He/200; assert s.trace(He)==s.Rational(39,100)
rows=[]
for x in [0,50,100,200,400,800,1600,2400]:
 R=expm(-x*H); z=np.trace(R).real; R/=z; target=float(p.subs(b,x)); occ=np.trace(P@R).real
 # 8-qubit postselected thermal filter on maximally mixed 125D input
 S=np.zeros((128,128),complex); S[:125,:125]=P+np.exp(-x/400)*Q; D=np.zeros_like(S); D[:125,:125]=np.sqrt(-np.expm1(-x/200))*Q; D[125:,125:]=np.eye(3); U=np.block([[S,D],[D,-S]]); err=np.linalg.norm(U.conj().T@U-np.eye(256),2); A=U[:128,:125]; out=A@A.conj().T/125; success=np.trace(out).real; out/=success; diff=np.linalg.norm(out[:125,:125]-R,2); assert max(err,diff,abs(occ-target),abs(success-z/125))<1e-12
 rows.append(dict(beta=x,Z=z,occupancy=occ,success=success,unitarity_error=err,density_error=diff,energy=np.trace(H@R).real))
result=dict(rank=47,complement=78,exact_trace='39/100',moment_errors={str(k):float(abs(np.trace(np.linalg.matrix_power(H,k))-78/200**k)) for k in range(1,9)},rows=rows,method='SymPy exact diagonal representative; NumPy spin Casimir; SciPy expm; 8-qubit mixed-state block simulation, no hardware')
print(json.dumps(result,indent=2));
