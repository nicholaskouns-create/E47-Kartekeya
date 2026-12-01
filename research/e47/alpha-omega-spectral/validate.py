#!/usr/bin/env python3
"""KKP–R Alpha from Omega: independent spectral, Skyrmion and 8-qubit validation.

Status: mathematical E47 proof + a separately POSTULATED electromagnetic coupling model.
No CODATA value enters the model calculation. Requires numpy, scipy, sympy.
"""
import json
from fractions import Fraction
import numpy as np
import scipy.linalg as la
import sympy as sp

j=2
m=np.arange(2,-3,-1,dtype=float)
Jz=np.diag(m)
Jp=np.zeros((5,5))
for i in range(4):
    lo=m[i+1]
    Jp[i,i+1]=np.sqrt(j*(j+1)-lo*(lo+1))
Jx=(Jp+Jp.T)/2
Jy=-0.5j*(Jp-Jp.T)
I5=np.eye(5)
def kron3(a,b,c): return np.kron(np.kron(a,b),c)
axes=[kron3(J,I5,I5)+kron3(I5,J,I5)+kron3(I5,I5,J)
      for J in (Jx,Jy,Jz)]
C=sum(J@J for J in axes)
C=(C+C.conj().T)/2
Id=np.eye(125,dtype=complex)
K=(C-6*Id)@(C-30*Id)
K2=K@K
spectrum=[0,2,6,12,20,30,42]
mult=[1,9,25,28,27,22,13]
eig_C=la.eigvalsh(C)
observed=[int(np.count_nonzero(abs(eig_C-v)<1.e-7)) for v in spectrum]
assert observed==mult,(observed,mult)

# Independently construct the 125-by-125 polynomial projector.
P=Id.copy()
for v in (0,2,12,20,31,42): P=P@(C-v*Id)
P=(P/1814400)
P=(P+P.conj().T)/2
Q=Id-P

# Exact symbolic polynomial proof over rational coefficients.
t=sp.symbols("t")
p=sp.prod(t-v for v in (0,2,12,20,31,42))/sp.Integer(1814400)
minimal=sp.prod(t-v for v in spectrum)
assert sp.rem(p*p-p,minimal,t)==0
assert sp.rem((t-6)*(t-30)*p,minimal,t)==0
assert [sp.simplify(p.subs(t,v)) for v in spectrum]==[0,0,1,0,0,1,0]

lambda_K2=[int((v-6)**2*(v-30)**2) for v in spectrum]
gamma=min(v for v in lambda_K2 if v>0)
Lambda=max(lambda_K2)
eps=Fraction(2,gamma+Lambda)
rho=Fraction(Lambda-gamma,Lambda+gamma)
assert (gamma,Lambda,eps,rho)==(11664,186624,Fraction(1,99144),Fraction(15,17))
Gamma=Id-float(eps)*K2

rng=np.random.default_rng(47)
x=rng.standard_normal(125)+1j*rng.standard_normal(125)
x=x/la.norm(x)
errors={
 "P2_minus_P":float(la.norm(P@P-P,2)),
 "K_P":float(la.norm(K@P,2)),
 "P_Q":float(la.norm(P@Q,2)),
 "P_Gamma_minus_P":float(la.norm(P@Gamma-P,2)),
 "Gamma_P_minus_P":float(la.norm(Gamma@P-P,2)),
 "P_hermiticity":float(la.norm(P.conj().T-P,2)),
 "decomposition":float(la.norm(x-P@x-Q@x)),
 "orthogonality":float(abs(np.vdot(P@x,Q@x)))
}
assert int(round(np.trace(P).real))==47
assert int(round(np.trace(Q).real))==78

# Unitary dilation on 7 system qubits + 1 ancilla (256 complex amplitudes).
G128=la.block_diag(Gamma,np.eye(3))
w,V=la.eigh(G128)
D=V@np.diag(np.sqrt(np.maximum(0,1-w*w)))@V.conj().T
U=np.block([[G128,D],[D,-G128]])
errors["dilation_unitarity"]=float(la.norm(U.conj().T@U-np.eye(256),2))
errors["dilation_top_block"]=float(la.norm(U[:128,:128]-G128,2))
x128=np.r_[x,np.zeros(3,dtype=complex)]
P128=la.block_diag(P,np.zeros((3,3)))
quantum=[]
for n in (0,1,20,100,220):
    v=V@(w**n*(V.conj().T@x128))
    success=float(np.vdot(v,v).real)
    fidelity=float(np.vdot(P128@v,P128@v).real/success)
    quantum.append({"n":n,"success":success,"conditional_fidelity":fidelity,
        "projection_residual":float(la.norm(v-P128@x128)),
        "operator_bound":float(rho)**n})

# Selected degree-one inverse-stereographic Skyrmion family.
r,R=sp.symbols("r R",positive=True)
I2=sp.simplify(sp.integrate(48*sp.pi*R**2*r**2/(r*r+R*R)**2,(r,0,sp.oo)))
I4=sp.simplify(sp.integrate(3*(2*R/(r*r+R*R))**4*4*sp.pi*r*r,(r,0,sp.oo)))
assert sp.simplify(I2-12*sp.pi**2*R)==0
assert sp.simplify(I4-6*sp.pi**2/R)==0

# DEFINE the coupling ansatz; this is not yet derived from the original UFRME.
alpha_inv_symbolic=125+sp.Rational(78,125)*(2*sp.pi**2)
Z=(Id+(2*np.pi**2/125)*Q)/(4*np.pi)
alpha_inv=float(sp.N(alpha_inv_symbolic,30))
assert abs(float((4*np.pi*np.trace(Z)).real)-alpha_inv)<1e-9

# The benchmark is used only after the independent candidate evaluation.
codata_2022_alpha_inv=137.035999177
result={
 "status":"conditional_geometric_candidate",
 "carrier_dimension":125,"kernel_dimension":47,"complement_dimension":78,
 "Omega_c":"47/125","Casimir_spectrum":spectrum,"multiplicities":observed,
 "gamma":gamma,"Lambda":Lambda,"epsilon_opt":str(eps),"rho_opt":str(rho),
 "projector_polynomial":str(p),"skyrmion_I2":str(I2),"skyrmion_I4":str(I4),
 "candidate_alpha_inverse_exact":str(alpha_inv_symbolic),
 "candidate_alpha_inverse":alpha_inv,
 "candidate_alpha":1/alpha_inv,
 "experimental_alpha_inverse_comparator":codata_2022_alpha_inv,
 "signed_inverse_discrepancy":alpha_inv-codata_2022_alpha_inv,
 "relative_inverse_discrepancy":abs(alpha_inv-codata_2022_alpha_inv)/codata_2022_alpha_inv,
 "operator_residuals":errors,"quantum_statevector":quantum,
 "interpretation":"E47 exact; stereographic integral exact for chosen ansatz; quantum dilation simulated; electromagnetic response Z postulated, not derived from UFRME; discrepancy is not an established QED correction."
}
print(json.dumps(result,indent=2,ensure_ascii=False))
