#!/usr/bin/env python3
"""KKP–R Alpha from Omega: independent spectral, Skyrmion and 8-qubit validation.

Status: mathematical E47 proof + a separately POSTULATED electromagnetic coupling model.
No CODATA value enters the model calculation. Requires numpy, scipy, sympy.

Additions, 30 November 2026 (key "spectral_geometric_additions"): the two-sector
spectrum of Z, the coupling trace 4*pi*Tr(Gamma^n Z) under recursion, transcendence of
the candidate, a residual budget inferred from the comparator, and the two seed-47 states.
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
# ---------------------------------------------------------------------------
# Additions, 30 November 2026: the spectral-geometric structure of Z.
# Exact statements are asserted; the comparator still enters only after the
# candidate is fixed, and only in the residual budget (section D).
# ---------------------------------------------------------------------------
add={}

# A. Z has exactly two eigenvalues: z_P on E47 (47 states) and z_Q on its complement (78).
zP=1/(4*sp.pi)
zQ=(125+2*sp.pi**2)/(500*sp.pi)
assert sp.simplify(4*sp.pi*(47*zP+78*zQ)-alpha_inv_symbolic)==0
Zh=(Z+Z.conj().T)/2
eig_Z=la.eigvalsh(Zh)
nP=int(np.count_nonzero(abs(eig_Z-float(zP))<1e-9))
nQ=int(np.count_nonzero(abs(eig_Z-float(zQ))<1e-9))
assert (nP,nQ)==(47,78)
add["two_sector_impedance"]={
 "Z":"P/(4*pi) + (125+2*pi**2)/(500*pi) * Q",
 "z_P":str(zP),"z_P_value":float(zP),"multiplicity_P":nP,
 "z_Q":str(sp.simplify(zQ)),"z_Q_value":float(zQ),"multiplicity_Q":nQ,
 "per_state_contribution_to_alpha_inverse":{"protected":1,"complement":"1 + 2*pi**2/125",
    "complement_value":float(1+2*sp.pi**2/125)},
 "alpha_inverse_as_count":"47*1 + 78*(1 + 2*pi**2/125)",
 "residual_Z_minus_two_sector":float(la.norm(Z-(float(zP)*P+float(zQ)*Q),2)),
 "commutator_Z_C":float(la.norm(Z@C-C@Z,2)),
 "commutator_Z_Gamma":float(la.norm(Z@Gamma-Gamma@Z,2)),
 "functional_calculus":"f(Z) = f(z_P) P + f(z_Q) Q"}

# B. The coupling trace under recursion. Gamma = I - K^2/99144 has eigenvalue 1 on E47 and
#    1 - q/99144 on each complement level q = (c-6)^2 (c-30)^2, so
#    T(n) = 4*pi*Tr(Gamma^n Z) = 47 + (1 + 2*pi^2/125) * sum_q m_q (1 - q/99144)^n  ->  47.
levels=[(c,mu,(c-6)**2*(c-30)**2) for c,mu in zip(spectrum,observed) if c not in (6,30)]
g_exact={q:Fraction(99144-q,99144) for _,_,q in levels}
wq=1+2*sp.pi**2/125
def trace_closed(n):
    return 47+wq*sum(mu*sp.Rational(g_exact[q].numerator,g_exact[q].denominator)**n for _,mu,q in levels)
gw,gV=la.eigh((Gamma+Gamma.conj().T)/2)
trace_rows=[]
for n in (0,1,2,10,50,100,220):
    Gn=gV@np.diag(gw**n)@gV.conj().T
    t_matrix=float((4*np.pi*np.trace(Gn@Z)).real)
    t_exact=float(sp.N(trace_closed(n),25))
    assert abs(t_matrix-t_exact)<1e-8*max(1.0,abs(t_exact)),(n,t_matrix,t_exact)
    trace_rows.append({"n":n,"closed_form":t_exact,"matrix":t_matrix})
add["coupling_trace_under_recursion"]={
 "formula":"4*pi*Tr(Gamma^n Z) = 47 + (1 + 2*pi**2/125) * sum_q m_q (1 - q/99144)^n",
 "Gamma_eigenvalues_on_complement":{f"C={c}":{"multiplicity":mu,"eigenvalue":str(g_exact[q])} for c,mu,q in levels},
 "limit":47,"rows":trace_rows,
 "note":"Gamma has eigenvalue -15/17 on the 13 states with C = 42, so the trace swings between odd and even n before settling."}

# C. Transcendence (E0, by citation): alpha_model^-1 = 125 + (156/125) pi^2 lies in Q(pi^2) with a
#    nonzero pi^2 coefficient. pi is transcendental (Lindemann 1882), hence so is pi^2, hence so are
#    alpha_model^-1 and alpha_model, and Q(alpha_model) = Q(pi^2).
add["transcendence"]={"statement":"alpha_model^-1 = 125 + (156/125) pi^2 is transcendental; Q(alpha_model) = Q(pi^2)",
 "basis":"Lindemann (1882): pi is transcendental, so pi^2 is; a rational affine image with nonzero slope stays transcendental",
 "sympy_is_algebraic":str(sp.sympify(alpha_inv_symbolic).is_algebraic)}

# D. Residual budget, inferred FROM the comparator: what a derivation from the action would have to supply.
from mpmath import mp, mpf, pi as mpi, cbrt
mp.dps=30
nu=mpf(78)/125
a_mod=125+2*mpi**2*nu
a_exp=mpf("137.035999177"); u_exp=mpf("0.000000021")
delta_star=1-(a_exp-125)/(2*mpi**2*nu)
R_star=cbrt(1-delta_star)
d3=mpf(3)/128
add["residual_budget_inferred_from_CODATA"]={
 "comparator":"CODATA 2022 alpha^-1 = 137.035999177(21)",
 "signed_discrepancy":float(a_mod-a_exp),
 "discrepancy_in_standard_uncertainties":float((a_mod-a_exp)/u_exp),
 "delta_star":str(mp.nstr(delta_star,16)),"definition_delta":"alpha^-1(delta) = 125 + 2 pi^2 (1 - Omega_c)(1 - delta)",
 "R_star":str(mp.nstr(R_star,16)),"definition_R":"alpha^-1(R) = 125 + 2 pi^2 (1 - Omega_c) R^3",
 "per_complement_state_required":str(mp.nstr((a_exp-125)/78,13)),
 "per_complement_state_unit_sphere":str(mp.nstr(2*mpi**2/125,13)),
 "alpha_inverse_at_R_1":str(mp.nstr(a_mod,13)),
 "example_delta_3_over_128":{"alpha_inverse":str(mp.nstr(125+2*mpi**2*nu*(1-d3),13)),
    "minus_comparator":str(mp.nstr(125+2*mpi**2*nu*(1-d3)-a_exp,8))},
 "slider_check":"at R = 1 the radius model must read 125 + 156 pi^2/125 = 137.317266293; 125 + 2 pi (1 - Omega_c) = 128.920707632 drops a factor of pi",
 "status":"inferred from the measured value, not predicted"}

# E. Which seed-47 state? The complex Gaussian state used above, and the real Gaussian state used
#    by the certification bundle's coherence certificate (website/interfaces/e47-certification/
#    bundle/coherence/results.json). Each is right for its own state; both average Tr P/125 = 47/125.
xr=np.random.default_rng(47).standard_normal(125); xr=xr/la.norm(xr)
w_complex=float(np.vdot(P@x,P@x).real); w_real=float(np.vdot(P@xr,P@xr).real)
assert abs(w_complex-0.329700278729789)<1e-12 and abs(w_real-0.2588326047691745)<1e-12
mc=np.random.default_rng(2026)
Zc=mc.standard_normal((20000,125))+1j*mc.standard_normal((20000,125)); Zc/=la.norm(Zc,axis=1)[:,None]
Zr=mc.standard_normal((20000,125)); Zr/=la.norm(Zr,axis=1)[:,None]
mean_c=float(np.mean(np.sum(abs(Zc@P.T)**2,axis=1))); mean_r=float(np.mean(np.sum(abs(Zr@P.T)**2,axis=1)))
add["seed_47_state_conventions"]={
 "complex_gaussian_default_rng_47":{"Px_norm_sq":w_complex,"used_by":"this validator and research/e47-quantum-energy/validate.py"},
 "real_gaussian_default_rng_47":{"Px_norm_sq":w_real,"used_by":"e47-certification bundle, coherence/results.json"},
 "exact_mean_over_random_unit_states":"Tr P / 125 = 47/125",
 "laws":{"complex":"Beta(47, 78)","real":"Beta(23.5, 39)"},
 "seeded_sample_means_20000":{"complex":mean_c,"real":mean_r}}

result["spectral_geometric_additions"]=add
print(json.dumps(result,indent=2,ensure_ascii=False))
