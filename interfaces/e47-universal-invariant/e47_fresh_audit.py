#!/usr/bin/env python3
"""E47 fresh thermodynamic audit; NumPy/SciPy/SymPy 256-dimensional block simulation."""
import json, platform
import numpy as np
import sympy as sp
from scipy.linalg import expm
d,r=125,47
b=sp.symbols("beta",real=True,nonnegative=True)
gap=sp.Rational(1,200)
Z=47+78*sp.exp(-b*gap)
p=47/Z; success=Z/125
E=-sp.diff(sp.log(Z),b); V=sp.diff(sp.log(Z),b,2)
assert sp.simplify(p*success-sp.Rational(47,125))==0
assert sp.simplify(sp.diff(p*success,b))==0
assert sp.simplify(sp.diff(p,b)-gap*p*(1-p))==0
assert sp.simplify(E-gap*(1-p))==0
assert sp.simplify(V-gap**2*p*(1-p))==0
assert sp.limit(sp.log(Z)+b*E,b,sp.oo)==sp.log(47)
assert sp.simplify(sp.exp(-sp.log(sp.Rational(125,47)))-sp.Rational(47,125))==0
bc=sp.log(sp.Rational(78,47))/gap
assert sp.simplify(p.subs(b,bc)-sp.Rational(1,2))==0
assert sp.simplify(Z.subs(b,bc)-94)==0
assert sp.simplify(V.subs(b,bc)-sp.Rational(1,160000))==0
assert sp.simplify(sp.Rational(39,100)/78-gap)==0
m=np.array([2.,1.,0.,-1.,-2.])
Jp=np.zeros((5,5),complex)
for i in range(4):
    mi=m[i+1]; Jp[i,i+1]=np.sqrt(6-mi*(mi+1))
Jx=(Jp+Jp.conj().T)/2
Jy=(Jp-Jp.conj().T)/(2j)
Jz=np.diag(m)
I=np.eye(5)
def total(J):
    return np.kron(np.kron(J,I),I)+np.kron(np.kron(I,J),I)+np.kron(np.kron(I,I),J)
J=[total(t) for t in (Jx,Jy,Jz)]
C=sum(t@t for t in J)
ev,U=np.linalg.eigh(C)
V47=U[:,np.isclose(ev,6,atol=1e-8,rtol=0)|np.isclose(ev,30,atol=1e-8,rtol=0)]
P=V47@V47.conj().T
Q=np.eye(125)-P
H=Q/200
assert V47.shape==(125,47)
assert np.linalg.norm(P@P-P,2)<1e-12
assert np.linalg.norm(C@P-P@C,2)<1e-11
Hs=sp.diag(*([0]*47+[sp.Rational(1,200)]*78))
assert sp.trace(Hs)==sp.Rational(39,100)
assert Hs**2==Hs/200
moments=[]
for k in range(1,9):
    x=float(np.trace(np.linalg.matrix_power(H,k)).real)
    expected=float(sp.Rational(78,200**k))
    err=abs(x-expected)
    moments.append(dict(n=k,computed=x,expected=expected,absolute_error=err,relative_error=err/expected,ulp_error=err/np.spacing(expected)))
rows=[]
maxerr=dict.fromkeys(["partition","conservation","unitarity","density","variance","entropy","success","occupancy","energy"],0.)
for beta in (0,50,100,float(sp.N(bc,18)),200,400,800,1600,2400):
    G=expm(-beta*H)
    z=np.trace(G).real; target=47+78*np.exp(-beta/200)
    rho=G/z
    F=P+np.exp(-beta/400)*Q
    D=np.sqrt(-np.expm1(-beta/200))*Q
    S128=np.zeros((128,128),complex); S128[:125,:125]=F
    D128=np.zeros((128,128),complex); D128[:125,:125]=D; D128[125:,125:]=np.eye(3)
    block=np.block([[S128,D128],[D128,-S128]])
    inputrho=np.zeros((256,256),complex); inputrho[:125,:125]=np.eye(125)/125
    out=block@inputrho@block.conj().T
    extracted=out[:125,:125]
    ps=np.trace(extracted).real; post=extracted/ps
    occ=np.trace(P@post).real
    energy=np.trace(H@post).real
    variance=np.trace(H@H@post).real-energy**2
    eig=np.linalg.eigvalsh(post); nz=eig[eig>1e-14]
    ent=-np.sum(nz*np.log(nz))
    target_p=47/target
    err=dict(partition=abs(z-target),conservation=abs(occ*ps-47/125),
       unitarity=np.linalg.norm(block.conj().T@block-np.eye(256),2),
       density=np.linalg.norm(post-rho,2),
       variance=abs(variance-target_p*(1-target_p)/40000),
       entropy=abs(ent-(np.log(target)+beta*(1-target_p)/200)),
       success=abs(ps-target/125),occupancy=abs(occ-target_p),
       energy=abs(energy-(1-target_p)/200))
    assert max(err.values())<2e-12
    for k,v in err.items(): maxerr[k]=max(maxerr[k],float(v))
    rows.append(dict(beta=beta,Z=z,occupancy=occ,success=ps,joint=occ*ps,energy=energy,variance=variance,entropy=ent,errors=err))
rng=np.random.default_rng(20261201)
trials=[]
for _ in range(12):
    coeff=rng.uniform(0,1,47)
    M=(V47*coeff[None,:])@V47.conj().T
    ps=np.linalg.norm(M,'fro')**2/125
    assert ps<=47/125+1e-14
    trials.append(float(ps))
result=dict(certificate="E47-FRESH-PROJECTOR-THERMAL-AUDIT-20261201",status="pass",hardware="none",
   environment=dict(python=platform.python_version(),numpy=np.__version__,sympy=sp.__version__,scipy=__import__("scipy").__version__),
   dimension=125,rank=47,gap="1/200",trace="39/100",critical_beta=float(sp.N(bc,18)),
   omega=47/125,entropy_difference=float(sp.log(sp.Rational(125,47))),
   symbolic_assertions=11,thermal_checkpoints=9,max_errors=maxerr,
   moments=moments,extraction_bound=dict(p_max=float(np.trace(P@P).real/125),random_trials=trials,number_trials=len(trials)),rows=rows,
   scope="Classical matrix simulation; single-Kraus range restriction and maximally mixed input for extraction bound; no QPU or elementary gate synthesis.")
print(json.dumps(result,indent=2))
