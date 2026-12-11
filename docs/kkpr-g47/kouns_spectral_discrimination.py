import json, math
from fractions import Fraction as F
from collections import Counter
import numpy as np
import sympy as sp
from scipy.linalg import eigh
checks={}
def check(name, test):
    checks[name]=bool(test)
    assert checks[name],name
w=Counter(a+b+c for a in range(-2,3) for b in range(-2,3) for c in range(-2,3))
m=[w[j]-w[j+1] for j in range(7)]
c=[j*(j+1) for j in range(7)]; d=[(2*j+1)*m[j] for j in range(7)]
k=[(x-6)*(x-30) for x in c]; a=[x*x for x in k]
check('character',m==[1,3,5,4,3,2,1] and sum(d)==125)
levels=sorted(set(a)); counts=[sum(y for x,y in zip(a,d) if x==v) for v in levels]
check('census',counts==[47,28,9,27,1,13]); check('gcd',math.gcd(*levels)==16)
beta=[F(v,11664) for v in levels]; check('ratios',beta==[0,1,F(784,729),F(1225,729),F(25,9),16])
x=sp.symbols('x'); p=x*(x-2)*(x-12)*(x-20)*(x-31)*(x-42)/1814400
check('projector_values',[p.subs(x,t) for t in c]==[0,0,1,0,0,1,0])
f=sp.prod(x-t for t in c); check('projector_idempotence',sp.rem(p*p-p,f,x)==0)
check('selector_annihilation',sp.rem((x-6)*(x-30)*p,f,x)==0)
roots=[v//16 for v in levels]; poly=sp.prod(x-v for v in roots)
e=[sp.prod((x-b)/sp.Integer(v-b) for b in roots if b!=v) for v in roots]
check('CRT_36',all(sp.rem(u*v-(u if i==j else 0),poly,x)==0 for i,u in enumerate(e) for j,v in enumerate(e)))
check('CRT_partition',sp.expand(sum(e)-1)==0)
check('commutant_dimension',m[2]**2+m[5]**2==29)
check('contraction',max(abs(1-F(v,99144)) for v in levels[1:])==F(15,17))
for M2,delta in [(F(1,4),F(3,7)),(F(8,3),F(11,5))]:
    s=[4*(M2+delta*b) for b in beta]
    check('threshold_'+str(M2),all((s[i]-s[0])/(s[1]-s[0])==beta[i] for i in range(6)))
Jz=np.diag(np.arange(2,-3,-1)); Jp=np.zeros((5,5))
for i in range(1,5):
    z=2-i; Jp[i-1,i]=math.sqrt(6-z*(z+1))
Jm=Jp.T; I=np.eye(5)
def total(j): return np.kron(np.kron(j,I),I)+np.kron(np.kron(I,j),I)+np.kron(np.kron(I,I),j)
Z,Pm,Mm=map(total,[Jz,Jp,Jm]); C=Z@Z+(Pm@Mm+Mm@Pm)/2
lie=max(np.linalg.norm(Z@Pm-Pm@Z-Pm),np.linalg.norm(Pm@Mm-Mm@Pm-2*Z))
check('Lie_numeric',lie<1e-10)
vals,V=eigh(C); rounded=np.rint(vals).astype(int)
check('matrix_spectrum',Counter(rounded)==dict(zip(c,d)) and np.max(abs(vals-rounded))<1e-10)
Bvals=np.array([float(F((int(v)-6)**2*(int(v)-30)**2,11664)) for v in rounded]); tau=.73
U=np.eye(128,dtype=complex); U[:125,:125]=(V*np.exp(-1j*tau*Bvals))@V.T
psi=np.zeros((128,128),complex); psi[:125,:125]=np.eye(125)/math.sqrt(125)
out=U@psi; rho=out@out.conj().T; overlap=np.vdot(psi,out)
expected=sum(n*np.exp(-1j*tau*float(b)) for n,b in zip(counts,beta))/125
probs=[np.trace(V[:,np.isclose(Bvals,float(b))].T@rho[:125,:125]@V[:,np.isclose(Bvals,float(b))]).real for b in beta]
res={'lie_frobenius':float(lie),'unitarity_frobenius':float(np.linalg.norm(U.conj().T@U-np.eye(128))),'state_norm':float(abs(np.linalg.norm(out)-1)),'overlap':float(abs(overlap-expected)),'probabilities':float(max(abs(np.array(probs)-np.array(counts)/125)))}
check('quantum_statevector_14q',max(res.values())<1e-10)
print(json.dumps({'checks':checks,'passed':sum(checks.values()),'total':len(checks),'A':levels,'degeneracies':counts,'ratios':[str(b) for b in beta],'residuals':res,'scope':'CPU statevector; algebraic category decomposition; conditional tree-level physics; no QPU or empirical test'},indent=2))
