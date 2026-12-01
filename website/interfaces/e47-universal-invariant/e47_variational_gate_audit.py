#!/usr/bin/env python3
"""E47 exact cubic / rank-derived quadratic + 8-qubit dilation audit.

Author/source: conversation-supplied formalism and code, corrected for portable Python.
Numerical checks are classical statevector linear algebra. No QPU is used.
Optional Qiskit unitary synthesis: --qiskit (may be computationally expensive).
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import numpy as np
import sympy as sp


def exact_audit():
    w=sp.symbols('Omega'); om=sp.Rational(47,125)
    sector=[(0,1),(1,3),(2,5),(3,4),(4,3),(5,2),(6,1)]
    dims=[(2*j+1)*mult for j,mult in sector]
    cas=[j*(j+1) for j,_ in sector]
    kval=[(c-6)*(c-30) for c in cas]
    mus=[k*k for k in kval]
    assert sum(dims)==125 and sum(d for d,k in zip(dims,kval) if k==0)==47
    assert sum(d for d,k in zip(dims,kval) if k!=0)==78
    assert sorted(set(mu for mu in mus if mu))==[11664,12544,19600,32400,186624]
    assert sum(c*d for c,d in zip(cas,dims))==2250
    eps=sp.Rational(2,11664+186624)
    rho=sp.Rational(186624-11664,186624+11664)
    assert eps==sp.Rational(1,99144) and rho==sp.Rational(15,17)
    kappa_s=sp.Rational(5,16)/sp.pi**2
    tr_G=(2*sp.pi**2/sp.Rational(125))*78
    assert sp.simplify(kappa_s*tr_G)==sp.Rational(39,100)
    n=sp.symbols('n',integer=True,positive=True)
    Cn=sp.Rational(78,125)*(n**2*(sp.harmonic(2*n)-sp.harmonic(n))+n/8)
    assert sp.simplify(sp.limit(Cn/n**2,n,sp.oo)-sp.Rational(78,125)*sp.log(2))==0
    # Earlier cubic, calibrated with Omega=47/125 and baseline A=-16.
    p=-sp.Rational(484375,3356418)
    poly3=7750000*w**3-15500000*w**2+14947211*w-3840793
    assert sp.expand(poly3-(125*w-47)*(62000*w**2-100688*w+81719))==0
    assert sp.simplify(p*(1-17*om+32*om**2-16*om**3)-(1-2*om))==0
    discriminant=100688**2-4*62000*81719
    assert discriminant==-10128238656
    assert sp.minimal_polynomial(om,w)==125*w-47
    # Rank-derived quadratic, with exponent 1 and A=-1/(1-47/125)^2.
    aa=-(sp.Rational(125,78))**2
    curv=1/(w*(1-w)); spectral=curv+aa; Lambda=sp.factor(w*spectral)
    poly2=sp.factor(-6084*(1-w)**2*sp.diff(Lambda,w))
    assert sp.expand(poly2-(125*w-47)*(125*w-203))==0
    assert sp.simplify(sp.diff(Lambda,w,2)-2/(1-w)**3)==0
    assert sp.simplify(sp.diff(Lambda,w).subs(w,om))==0
    assert sp.factor(spectral.subs(w,om))==sp.Rational(484375,285948)
    assert sp.factor(Lambda.subs(w,om))==sp.Rational(3875,6084)
    assert 4+aa>0
    # Exact O2 domain counterexample and rank-one factorization failure.
    u,v=sp.symbols('u v'); p_h=u**2-v**2
    assert sp.diff(p_h,u,2)+sp.diff(p_h,v,2)==0
    Np=v*sp.diff(p_h,v)
    assert sp.diff(Np,u,2)+sp.diff(Np,v,2)==-4
    assert sp.det(sp.Matrix([[0,1],[1,1]]))==-1
    return dict(carrier=125,kernel=47,complement=78,casimir_eigenvalues=cas,
        spectrum_K=kval,positive_spectrum_K2=sorted(set(mu for mu in mus if mu)),
        epsilon_star=str(eps),rho_star=str(rho),Tr_H='39/100',
        harmonic_limit='78*log(2)/125',cubic=str(sp.factor(poly3)),
        cubic_p=str(p),cubic_discriminant=discriminant,
        quadratic=str(sp.factor(poly2)),quadratic_A=str(aa),
        quadratic_lambda_at_omega=str(sp.factor(spectral.subs(w,om))),
        quadratic_Lambda_at_omega=str(sp.factor(Lambda.subs(w,om))),
        quadratic_curvature_at_omega=str(sp.factor(sp.diff(Lambda,w,2).subs(w,om))),
        minimum_lambda=str(4+aa),minimum_polynomial='125*Omega - 47',
        exact_checks='PASS',polynomial_harmonic_domain='multilinear W_n only')


def spin2_operators():
    m=np.array([2.,1.,0.,-1.,-2.]); Jp=np.zeros((5,5),dtype=np.complex128)
    for i in range(4):
        mm=m[i+1]; Jp[i,i+1]=np.sqrt(6-mm*(mm+1))
    Jm=Jp.conj().T
    return (Jp+Jm)/2, (Jp-Jm)/(2j), np.diag(m).astype(complex)


def quantum_audit():
    Ix=np.eye(5,dtype=complex); I125=np.eye(125,dtype=complex)
    Jx,Jy,Jz=spin2_operators()
    err_spin=float(np.max(abs(Jx@Jx+Jy@Jy+Jz@Jz-6*Ix)))
    assert err_spin<2e-14
    Js=[]
    for J in (Jx,Jy,Jz):
        Js.append(np.kron(J,np.kron(Ix,Ix)) + np.kron(Ix,np.kron(J,Ix))+np.kron(Ix,np.kron(Ix,J)))
    C=sum(J@J for J in Js)
    K=(C-6*I125)@(C-30*I125); A=K@K
    ev,V=np.linalg.eigh(A); keep=abs(ev)<1e-6
    assert int(keep.sum())==47
    P=V[:,keep]@V[:,keep].conj().T
    G=I125-A/99144.
    evg,W=np.linalg.eigh(G)
    assert np.max(abs(evg))<=1+1e-10
    # Symmetric block unitary dilation with 3 null padded carrier coordinates.
    Gp=np.zeros((128,128),complex); Gp[:125,:125]=G
    Pp=np.zeros((128,128),complex); Pp[:125,:125]=P
    lam,W=np.linalg.eigh(Gp)
    D=(W*np.sqrt(np.clip(1-lam**2,0,None)))@W.conj().T
    U=np.block([[Gp,D],[D,-Gp]])
    Up=np.block([[Pp,np.eye(128)-Pp],[np.eye(128)-Pp,-Pp]])
    I256=np.eye(256,dtype=complex)
    unitary_inf=float(np.max(np.sum(abs(U.conj().T@U-I256),axis=1)))
    reflect_inf=float(np.max(np.sum(abs(Up.conj().T@Up-I256),axis=1)))
    assert unitary_inf<1e-11 and reflect_inf<1e-11
    rng=np.random.default_rng(47)
    psi=rng.normal(size=125)+1j*rng.normal(size=125);psi/=np.linalg.norm(psi)
    z=np.zeros(128,complex);z[:125]=psi
    x=z.copy()
    for _ in range(220):
        x=(U@np.r_[x,np.zeros(128,complex)])[:128]
    exact=float(np.vdot(z,Pp@z).real)
    survival=float(np.vdot(x,x).real)
    # robust spectral norm of (Gamma^220-P) is the max |lambda| for its hermitian spectral factors
    contraction_error=float(np.max(abs(np.linalg.eigvalsh(G-P)**220)))
    bound=float((15/17)**220)
    assert contraction_error<=bound*(1+1e-8)+1e-14
    assert abs(survival-exact)<1e-11
    reflect_step=float(np.linalg.norm(Up[:128,:128]@z-Pp@z))
    assert reflect_step<1e-13
    return dict(qubits=8,carrier_dim=125,padded_dim=128,dilation_dim=256,
        unitarity_error_row_sum=unitary_inf,projector_reflection_error_row_sum=reflect_inf,
        spin_casimir_residual=err_spin,operator_contraction_error_220=contraction_error,
        contraction_bound_220=bound,postselection_survival_220=survival,
        protected_initial_overlap=exact,postselection_gap=abs(survival-exact),
        theoretical_postselection_gap_bound=float((15/17)**440),
        projector_reflection_residual=reflect_step,simulation='classical NumPy, no hardware',
        qiskit_gate_level='NOT RUN (optional)') ,(U,Up)


def qiskit_optional(matrices):
    try:
        from qiskit import QuantumCircuit,transpile
        from qiskit.circuit.library import UnitaryGate
        from qiskit.quantum_info import Operator
    except ImportError:
        return {'status':'NOT RUN','reason':'Qiskit not installed'}
    reports={}
    for label,unitary in zip(('gamma_dilation','projector_reflection'),matrices):
        qc=QuantumCircuit(8);qc.append(UnitaryGate(unitary),list(range(8)))
        transpiled=transpile(qc,basis_gates=['cx','u3'],optimization_level=3)
        synthesized=Operator(transpiled).data
        phase=np.vdot(unitary.ravel(),synthesized.ravel())
        phase/=abs(phase)
        reports[label]={'cx':transpiled.count_ops().get('cx',0),
                        'u3':transpiled.count_ops().get('u3',0),
                        'depth':transpiled.depth(),
                        'frobenius_error_phase_adjusted':float(np.linalg.norm(synthesized-phase*unitary))}
    return reports


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--qiskit',action='store_true',help='Optional expensive 8-qubit unitary synthesis');ap.add_argument('--output',type=Path,default=Path(__file__).with_name('e47_variational_gate_audit.json'));args=ap.parse_args()
    e=exact_audit();q,mats=quantum_audit()
    if args.qiskit:q['qiskit_gate_level']=qiskit_optional(mats)
    result={'source':'User-supplied E47 universal invariant + variational cubic and rank-derived quadratic','exact':e,'quantum':q,'status':'PASS','hardware_executed':False,'physical_interpretation':'not established by algebra', 'P_equals_NP_proved':False}
    args.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(result,indent=2,ensure_ascii=False))
if __name__=='__main__':main()
