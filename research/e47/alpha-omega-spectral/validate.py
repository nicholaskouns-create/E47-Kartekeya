#!/usr/bin/env python3
"""KKP–R Alpha from Omega: independent spectral, Skyrmion and 8-qubit validation.

Status: mathematical E47 proof + a separately POSTULATED electromagnetic coupling model.
No CODATA value enters the model calculation. Requires numpy, scipy, sympy.

Additions, 30 November 2026 (key "spectral_geometric_additions"): the two-sector
spectrum of Z, the coupling trace 4*pi*Tr(Gamma^n Z) under recursion, transcendence of
the candidate, a residual budget inferred from the comparator, and the two seed-47 states.

Additions, 1 December 2026 (key "variational_route"): the chain dS = 0 -> R_sk ->
r0 = (1 + w')^(-1/2) -> Z(R0) -> alpha^-1, checked symbolically, at 30 digits with
certified interval bounds, and in the 8-qubit statevector simulation; the same steps are
proved in Coq in AlphaVariational.v. Also requires mpmath.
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

# ---------------------------------------------------------------------------
# Additions, 1 December 2026: the variational route.
#   dS = 0  ->  R_sk  ->  r0 = (1 + w'(r0))^(-1/2)  ->  Z(R0)  ->  alpha^-1
# Sections A-C fix the map without any measured value. The comparator enters
# only in D-E, to size the one number the action must supply. F runs the radius
# family through the 8-qubit dilation. AlphaVariational.v proves A-C, the
# uniqueness and sign statements, the attractor and the CODATA bracket in Coq.
# ---------------------------------------------------------------------------
from mpmath import iv, quad, inf as mpinf, atan as mpatan, sqrt as mpsqrt
vr={}

# A. Skyrme sector: E(R) = A R + B/R has exactly one minimiser.
Ak,Bk,Rk=sp.symbols("A B R",positive=True)
E_sk=Ak*Rk+Bk/Rk
crit=sp.solve(sp.diff(E_sk,Rk),Rk)
R_sk=sp.sqrt(Bk/Ak)
assert len(crit)==1 and sp.simplify(crit[0]-R_sk)==0
assert sp.simplify(sp.diff(E_sk,Rk,2).subs(Rk,R_sk)-2*Ak/R_sk)==0
assert sp.simplify(E_sk-E_sk.subs(Rk,R_sk)-Ak*(Rk-R_sk)**2/Rk)==0
es,fpi=sp.symbols("e_s f_pi",positive=True)
A_val=3*sp.pi**2*fpi**2/2; B_val=3*sp.pi**2/es**2
assert sp.simplify(sp.sqrt(B_val/A_val)-sp.sqrt(2)/(es*fpi))==0
assert sp.simplify(A_val*R-fpi**2*I2/8)==0 and sp.simplify(B_val/R-I4/(2*es**2))==0
vr["A_skyrme_minimiser"]={
 "E(R)":"A R + B/R with A = 3 pi^2 f_pi^2/2 = f_pi^2 I2/(8R), B = 3 pi^2/e_s^2 = R I4/(2 e_s^2)",
 "critical_points":[str(c) for c in crit],
 "second_derivative_at_R_sk":"2A/R_sk > 0",
 "global_gap":"E(R) - E(R_sk) = A (R - R_sk)^2 / R >= 0, zero only at R = R_sk",
 "R_sk":"sqrt(B/A) = sqrt(2)/(e_s f_pi)",
 "coq":["E_sk_derivative","skyrme_radius","skyrme_radius_value"]}

# B. Backreaction: r = R/R_sk, w(r) = W(r R_sk)/(A R_sk), E(r) = r + 1/r + w(r).
rr=sp.symbols("r",positive=True); wf=sp.Function("w"); dws=sp.symbols("dw",real=True)
uu=sp.symbols("u",positive=True)
dE=sp.diff(rr+1/rr+wf(rr),rr).subs(sp.Derivative(wf(rr),rr),dws)
assert sp.simplify(dE-(1-1/rr**2+dws))==0
assert sp.expand(rr**2*dE-(rr**2*(1+dws)-1))==0
sol_u=sp.solve(sp.Eq(rr**2*uu,1),rr)
assert len(sol_u)==1 and sp.simplify(sol_u[0]-uu**sp.Rational(-1,2))==0
lam,mu=sp.symbols("lambda mu",positive=True)
r_lin=sp.solve(sp.Eq(sp.diff(rr+1/rr+lam*rr,rr),0),rr)
r_inv=sp.solve(sp.Eq(sp.diff(rr+1/rr-mu/rr,rr),0),rr)
assert sp.simplify(r_lin[0]-1/sp.sqrt(1+lam))==0 and sp.simplify(r_inv[0]-sp.sqrt(1-mu))==0
vr["B_backreaction_stationarity"]={
 "E(r)":"r + 1/r + w(r),  r = R/R_sk,  w(r) = W(r R_sk)/(A R_sk)",
 "derivative":"1 - 1/r^2 + w'(r)",
 "stationary":"r0^2 (1 + w'(r0)) = 1  <=>  r0 = (1 + w'(r0))^(-1/2); a fixed-point equation unless w' is constant",
 "tension_W_equals_lambda_A_R":{"w(r)":"lambda r","r0":str(r_lin[0]),"same_as":"A -> A (1 + lambda)"},
 "self_energy_W_equals_minus_mu_B_over_R":{"w(r)":"-mu/r","r0":str(r_inv[0]),"same_as":"B -> B (1 - mu)"},
 "coq":["E_cal_derivative","stationary_iff","radius_from_stationarity","stationary_radius"]}

# C. The coupling at the stationary point, and its inverse.
Rh=sp.symbols("Rhat",positive=True)
zP_R=1/(4*sp.pi); zQ_R=(1+2*sp.pi**2*Rh**3/125)/(4*sp.pi)
assert sp.simplify(4*sp.pi*(47*zP_R+78*zQ_R)-(125+sp.Rational(156,125)*sp.pi**2*Rh**3))==0
Sg,qs=sp.symbols("S q",positive=True); kk=sp.symbols("k",real=True,nonzero=True)
a_of_u=125+Sg*uu**(-kk/2)
assert sp.simplify(a_of_u.subs(uu,qs**(-2/kk))-(125+Sg*qs))==0
assert sp.simplify(sp.diff(a_of_u,uu)+kk*Sg*uu**(-kk/2-1)/2)==0
per_k={}
for k in (3,1,-1):
    expr=125+Sg*uu**sp.Rational(-k,2)
    ustar=qs**sp.Rational(-2,k)
    assert sp.simplify(expr.subs(uu,ustar)-(125+Sg*qs))==0
    per_k[str(k)]={"alpha_inverse":str(expr).replace("u","(1 + w')"),"w_prime_for_target":f"q**({sp.Rational(-2,k)}) - 1"}
vr["C_coupling_map"]={
 "Z(R)":"[I + (2 pi^2 R^3/125) Q]/(4 pi); the factor 1/(4 pi) multiplies both sectors",
 "4_pi_Tr_Z(R)":"125 + 156 pi^2 R^3/125",
 "general":"alpha^-1 = 125 + S (r0/chi)^k,  S = 156 pi^2/125,  chi = e_s f_pi l0/sqrt(2)",
 "reference_length_l0_equals_R_sk":"chi = 1:  alpha^-1 = 125 + S (1 + w')^(-k/2)",
 "inverse":"q = (T - 125)/S,  w' = q^(-2/k) - 1  (one value for each T > 125)",
 "derivative":"d alpha^-1/d w' = -(k/2) S (1 + w')^(-k/2 - 1): sign of -k",
 "per_exponent":per_k,
 "coq":["two_sector_count_R","coupling_at_stationary_point","coupling_volume_reading",
        "coupling_above_125","coupling_decreasing","coupling_increasing","exactly_one_backreaction","backreaction_sign",
        "chi_normalization","reference_length_tradeoff"]}

# D. What the comparator asks of the action, at 30 digits.
mp.dps=30
S_mp=156*mpi**2/125; T_mp=mpf("137.035999177"); q_mp=(T_mp-125)/S_mp
readings=((3,"volume","Vol(S^3_R) = 2 pi^2 R^3"),
          (1,"gradient energy","Int |grad U_R|^2 d^3x = 12 pi^2 R"),
          (-1,"geometric factor","Vol(S^3)/Int |grad U_R|^2 d^3x = 1/(6R)"))
rows=[]
for k,name,quantity in readings:
    r_star=q_mp**(mpf(1)/k); w_star=q_mp**(mpf(-2)/k)-1
    back=125+S_mp*(1+w_star)**(mpf(-k)/2)
    assert abs(back-T_mp)<mpf(10)**-25 and abs(r_star**2*(1+w_star)-1)<mpf(10)**-25
    rows.append({"k":k,"reading":name,"geometric_quantity":quantity,
      "r_star":mp.nstr(r_star,15),"w_prime_star":mp.nstr(w_star,13),
      "sign":"compressive (w' > 0, radius shrinks)" if w_star>0 else "expansive (w' < 0, radius grows)"})
r3=q_mp**(mpf(1)/3); w3=r3**-2-1; mu3=1-r3**2
# Simplest source of W(R): a massless scalar coupled to the baryon density, g psi B0.
# B0 = (1/2 pi^2)(2R/(r^2+R^2))^3 for U_R; its self-energy (1/2) Int Int B0 B0/(4 pi|x-y|) = kappa/R.
sv=sp.symbols("s",positive=True); xv=sp.symbols("x",positive=True)
rho0=(1/(2*sp.pi**2))*(2/(sv**2+1))**3
Qx=sp.simplify(sp.integrate(4*sp.pi*sv**2*rho0,(sv,0,xv)))
kappa=sp.simplify(sp.integrate(sp.simplify(Qx**2/(8*sp.pi*xv**2)),(xv,0,sp.oo)))
assert sp.simplify(sp.integrate(4*sp.pi*sv**2*rho0,(sv,0,sp.oo))-1)==0
assert sp.simplify(kappa-sp.Rational(5,16)/sp.pi**2)==0
Qn=lambda x:(2/mpi)*(x*(x*x-1)/(x*x+1)**2+mpatan(x))
kappa_num=quad(lambda x:Qn(x)**2/(8*mpi*x*x),[0,1,mpinf])
assert abs(kappa_num-5/(16*mpi**2))<mpf(10)**-20
g_es=mpi**2*mpsqrt(48*mu3/5)
chi_rows=[]
for chi in ("0.99","1","1.01"):
    c=mpf(chi); d=1/(c*r3)**2-1
    assert abs(125+S_mp*((1+d)**mpf(-0.5)/c)**3-T_mp)<mpf(10)**-25
    chi_rows.append({"chi":chi,"w_prime":mp.nstr(d,13)})
vr["D_targets_from_comparator"]={
 "status":"inferred from the measured value, not predicted",
 "comparator":"CODATA 2022 alpha^-1 = 137.035999177(21)",
 "q":mp.nstr(q_mp,20),"definition_q":"(T - 125)/S, the fraction of the unit-sphere load the comparator keeps",
 "unit_sphere_w_prime_0":mp.nstr(125+S_mp,16),
 "by_exponent":rows,
 "volume_reading_as_coupling_shifts":{
   "e_s_f_pi_up_by":mp.nstr(1/r3-1,10),
   "A_up_by_at_fixed_B":mp.nstr(w3,10),"same_as":"tension W = lambda A R with lambda = w'*",
   "B_down_by_at_fixed_A":mp.nstr(mu3,10),"same_as_self_energy":"W = -mu B/R with mu = 1 - r*^2",
   "first_order_estimate_2_times_1_minus_r_star":mp.nstr(2*(1-r3),10)},
 "example_source_of_W":{
   "term":"g psi B0 with psi massless (V = 0), B0 the baryon density of U_R",
   "B0":"(1/2 pi^2) (2R/(r^2 + R^2))^3, total charge 1",
   "self_energy":"W(R) = -g^2 kappa / R",
   "kappa_exact":str(kappa),"kappa_value":mp.nstr(5/(16*mpi**2),20),
   "mu":"g^2 kappa / B = 5 g^2 e_s^2 / (48 pi^4)",
   "volume_reading_needs_g_e_s":mp.nstr(g_es,12),
   "status":"an example completion, not a term of the action as listed; a massive psi changes the shape of W(R)"},
 "reference_length_tradeoff":{"statement":"the comparator fixes r0/chi = q^(1/k), not w' and l0 separately",
   "volume_reading_rows":chi_rows}}

# E. Certified enclosures (40-digit interval arithmetic, pi enclosed rigorously).
from decimal import Decimal, localcontext, ROUND_FLOOR, ROUND_CEILING
def _outward(x,digits=22):
    # Endpoints of an mpmath interval, printed with outward (floor/ceiling) rounding from their exact binary values.
    out=[]
    for (s_,man,e_,_),mode in zip(x._mpi_,(ROUND_FLOOR,ROUND_CEILING)):
        v=Fraction(int(man))*(Fraction(2)**e_ if e_>=0 else Fraction(1,2**(-e_)))
        v=-v if s_ else v
        with localcontext() as ctx:
            ctx.prec=digits; ctx.rounding=mode
            out.append(str(Decimal(v.numerator)/Decimal(v.denominator)))
    return out
iv.dps=40
S_iv=156*iv.pi**2/125; T_iv=iv.mpf("137.035999177"); q_iv=(T_iv-125)/S_iv
assert q_iv.a>0 and q_iv.b<1
encl={"q":_outward(q_iv)}
for k in (3,1,-1):
    w_iv=iv.exp(iv.mpf(-2)/k*iv.log(q_iv))-1
    assert (w_iv.a>0) if k>0 else (w_iv.b<0)
    encl[f"w_prime_star_k_{k}"]=_outward(w_iv)
vr["E_interval_certificate"]={
 "bracket":"125 < T < 125 + S holds with q strictly inside (0, 1)",
 "enclosures":encl,
 "sign_theorem":"w'* has the sign of k: positive for k = 3 and k = 1, negative for k = -1",
 "coq":["PI_gt_3135","codata_bracket","codata_signs","codata_volume_reading"]}

# F. The radius family in the 8-qubit dilation: the radius moves the coupling, never the attractor.
def postselected_power(n):
    M=np.eye(128,dtype=complex); Z0=np.zeros((128,128),dtype=complex)
    for _ in range(n):
        M=(U@np.vstack([M,Z0]))[:128]
    return M
G220=postselected_power(220)[:125,:125]
supplied={0.9:(133.979287127,47.000000000051),1.0:(137.317266293,47.000000000053),1.1:(141.394281435,47.000000000056)}
fam=[]
for Rv in (0.9,1.0,1.1,float(r3)):
    ZR=(Id+(2*np.pi**2*Rv**3/125)*Q)/(4*np.pi)
    t0=float((4*np.pi*np.trace(ZR)).real); t220=float((4*np.pi*np.trace(G220@ZR)).real)
    c_mp=1+2*mpi**2*mpf(Rv)**3/125
    exact0=125+S_mp*mpf(Rv)**3
    exact220=47+c_mp*sum(m_*(mpf(g_exact[q_].numerator)/g_exact[q_].denominator)**220 for _,m_,q_ in levels)
    assert abs(t0-float(exact0))<1e-9 and abs(t220-float(exact220))<1e-9
    gap=float(la.norm(G220@ZR-P/(4*np.pi),2)); bound=float(c_mp/(4*mpi)*(mpf(15)/17)**220)
    assert gap<1.5*bound+1e-13
    row={"R":Rv if Rv!=float(r3) else "r* (volume reading)","four_pi_Tr_Z_R":t0,
         "four_pi_Tr_Gamma220_Z_R_matrix":t220,"closed_form_n_220":mp.nstr(exact220,16),
         "norm_Gamma220_Z_minus_P_over_4pi":gap,"exact_norm_c_over_4pi_times_15_over_17_to_220":bound}
    if Rv in supplied:
        s0,s220=supplied[Rv]
        row["supplied_table_reproduced"]=bool(abs(t0-s0)<5e-10 and abs(float(exact220)-s220)<5e-13)
        assert row["supplied_table_reproduced"]
    fam.append(row)
vr["F_quantum_radius_family"]={
 "method":"Gamma^220 realised by 220 postselected applications of the 256 x 256 dilation U (ancilla measured in |0> each step)",
 "rows":fam,"limit":"4 pi Tr(Gamma^n Z(R)) -> 47 for every R; the attractor P/(4 pi) does not depend on R",
 "coq":["coupling_trace_start","coupling_trace_attractor"]}

# G. The U(1) normalisation: S_A = -(z/4) Int F^2 gives alpha = 1/(4 pi z) for any z > 0.
vr["G_gauge_normalisation"]={"statement":"for every alpha > 0, z = 1/(4 pi alpha) > 0 reproduces it; the E47 spectrum is untouched",
 "examples":{"z_for_comparator":float(1/(4*mpi*(1/T_mp))),"z_for_unit_sphere":float(1/(4*mpi*(1/(125+S_mp))))},
 "coq":["gauge_normalization_free"]}

# H. Logical status of every link, and the vehicles that carry it.
vr["H_logical_status"]=[
 {"step":"E47 carrier: 125 = 47 + 78, Omega_c = 47/125","status":"proved","vehicles":["NumPy and SymPy (this file): multiplicities (1, 9, 25, 28, 27, 22, 13) and the projector polynomial","Z[sqrt 6] engine (Spectral Ledger): exact projector residuals","Coq: projector polynomial identities, research/e47/exact_projector/E47VariationalAndProjector.v"]},
 {"step":"Response operator Z(R) = [I + (2 pi^2 R^3/125) Q]/(4 pi) and alpha^-1 = 4 pi Tr Z","status":"defined (postulate)","vehicles":["definition"]},
 {"step":"4 pi Tr Z(R) = 125 + 156 pi^2 R^3/125","status":"proved","vehicles":["Coq: two_sector_count_R","SymPy","statevector"]},
 {"step":"E(R) = A R + B/R from the chosen Skyrme energy convention","status":"conditional on the convention; integrals exact","vehicles":["SymPy: I2 = 12 pi^2 R, I4 = 6 pi^2/R"]},
 {"step":"R_sk = sqrt(B/A) = sqrt 2/(e_s f_pi), the unique minimiser","status":"proved","vehicles":["Coq: skyrme_radius, skyrme_radius_value","SymPy"]},
 {"step":"E'(r) = 1 - 1/r^2 + w'(r); stationary iff r0 = (1 + w'(r0))^(-1/2)","status":"proved","vehicles":["Coq: E_cal_derivative, stationary_radius","SymPy"]},
 {"step":"alpha^-1 = 125 + S (r0/chi)^k; at chi = 1 and k = 3: 125 + S (1 + w')^(-3/2)","status":"proved as algebra; chi = 1 (l0 = R_sk) and k = 3 are choices","vehicles":["Coq: coupling_at_stationary_point, coupling_volume_reading","SymPy"]},
 {"step":"Each target T > 125 is met by exactly one w' > -1","status":"proved","vehicles":["Coq: exactly_one_backreaction, coupling_decreasing, coupling_increasing","SymPy","mpmath 30 digits"]},
 {"step":"Sign theorem: for 125 < T < 125 + S the needed w' has the sign of k","status":"proved","vehicles":["Coq: backreaction_sign"]},
 {"step":"At CODATA 2022: 125 < T < 125 + S; k = 3 needs exactly one w', and w' > 0","status":"proved; value certified","vehicles":["Coq: codata_volume_reading (pi > 3.135 by Machin)","mpmath interval enclosure"]},
 {"step":"The measured value fixes r0/chi only","status":"proved","vehicles":["Coq: reference_length_tradeoff","mpmath"]},
 {"step":"4 pi Tr(Gamma^n Z(R)) -> 47 for every R","status":"proved from the Gamma spectrum; simulated","vehicles":["Coq: coupling_trace_attractor","8-qubit statevector, n = 220"]},
 {"step":"U(1) normalisation reaches every alpha > 0","status":"proved","vehicles":["Coq: gauge_normalization_free"]},
 {"step":"w'(r0) from the action","status":"open","vehicles":[],"needs":"W(R) from a term coupling U to the other sectors; e.g. g psi B0 gives W = -5 g^2/(16 pi^2 R), and k = 3 then needs g e_s = "+mp.nstr(g_es,8)},
 {"step":"k, the geometric quantity the coupling carries","status":"open (k = 3 is the volume reading of Z)","vehicles":[]},
 {"step":"U(1) kinetic normalisation from the action","status":"open","vehicles":[]}]

result["variational_route"]=vr
print(json.dumps(result,indent=2,ensure_ascii=False))
