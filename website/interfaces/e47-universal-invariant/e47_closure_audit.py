from pathlib import Path as _Path
_HERE = _Path(__file__).resolve().parent
import numpy as np
import sympy as s
import json
x=s.symbols('x'); r=s.Rational(47,125); a=-1/(1-r)**2; p=-s.Rational(484375,3356418)
f=7750000*x**3-15500000*x**2+14947211*x-3840793
assert s.expand(f-(125*x-47)*(62000*x*x-100688*x+81719))==0
assert s.discriminant(62000*x*x-100688*x+81719,x)==-10128238656
assert s.expand(p*(1-17*x+32*x*x-16*x**3)-(1-2*x)-f/3356418)==0
L=1/(1-x)+a*x
assert s.diff(L,x).subs(x,r)==0
assert s.simplify(L.subs(x,r))==s.Rational(3875,6084)
assert s.simplify(1/(r*(1-r))+a)==s.Rational(484375,285948)
assert s.simplify(s.diff(L,x,2).subs(x,r))==s.Rational(1953125,237276)
assert s.Rational(5,16)/s.pi**2*2*s.pi**2*78/125==s.Rational(39,100)
jp=np.diag(np.sqrt([4,6,6,4]),1); jm=jp.T; I=np.eye(5)
J=[sum(np.kron(np.kron(g if i==0 else I,g if i==1 else I),g if i==2 else I) for i in range(3)) for g in [(jp+jm)/2,(jp-jm)/(2j),np.diag([2,1,0,-1,-2])]]
C=sum(g@g for g in J); c,V=np.linalg.eigh(C); cr=np.rint(c).astype(int); assert np.max(abs(c-cr))<1e-10
assert np.unique(cr,return_counts=True)[1].tolist()==[1,9,25,28,27,22,13]
mu=(cr-6)**2*(cr-30)**2; assert sorted(set(mu))==[0,11664,12544,19600,32400,186624]
g=1-mu/99144; mask=mu==0; assert sum(mask)==47
G=np.zeros((128,128),complex); P=G.copy(); D=np.eye(128,dtype=complex); G[:125,:125]=(V*g)@V.conj().T; P[:125,:125]=V[:,mask]@V[:,mask].conj().T; D[:125,:125]=(V*np.sqrt(np.maximum(0,1-g*g)))@V.conj().T
U=np.block([[G,D],[D,-G]]); Q=np.eye(128)-P; W=np.block([[P,Q],[Q,-P]])
errs=[float(np.linalg.norm(M.conj().T@M-np.eye(256),2)) for M in (U,W)]; assert max(errs)<1e-13
rng=np.random.default_rng(47); v=rng.normal(size=125)+1j*rng.normal(size=125); v/=np.linalg.norm(v); v=np.pad(v,(0,3)); w=v.copy()
for _ in range(220): w=(U@np.r_[w,np.zeros(128)])[:128]
res={'unitarity_errors':errs,'operator_error_220':float(np.linalg.norm(np.linalg.matrix_power(G,220)-P,2)),'exact_bound':(15/17)**220,'survival':float(np.vdot(w,w).real),'protected_overlap':float(np.vdot(v,P@v).real),'qiskit_synthesis':'not executed','physical_hardware':False}
print(json.dumps(res,indent=2)); open(str(_HERE / "e47_closure_audit.json"),'w').write(json.dumps(res,indent=2))
