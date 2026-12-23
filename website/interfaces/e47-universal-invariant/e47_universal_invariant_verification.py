"""
E47 Universal Invariant & Rational Coupling Theorem
Standalone Symbolic (SymPy), Numerical (NumPy/SciPy), and 8-Qubit Gate Synthesis (Qiskit) Audit
"""

import numpy as np
import sympy as sp
from scipy.linalg import sqrtm


def verify_sympy_exact():
    print("=== 1. SYMPY EXACT RATIONAL & SYMBOLIC AUDIT ===")
    j = sp.Rational(2)
    m_vals = [sp.Rational(m) for m in [2, 1, 0, -1, -2]]
    Jp = sp.zeros(5, 5)
    for idx in range(4):
        m = m_vals[idx + 1]
        Jp[idx, idx + 1] = sp.sqrt(j * (j + 1) - m * (m + 1))
    Jm = Jp.T
    Jx = (Jp + Jm) / 2
    Jy = (Jp - Jm) / (2 * sp.I)
    Jz = sp.diag(*m_vals)

    I5 = sp.eye(5)
    J1 = (
        sp.kronecker_product(Jx, sp.kronecker_product(I5, I5))
        + sp.kronecker_product(I5, sp.kronecker_product(Jx, I5))
        + sp.kronecker_product(I5, sp.kronecker_product(I5, Jx))
    )
    J2 = (
        sp.kronecker_product(Jy, sp.kronecker_product(I5, I5))
        + sp.kronecker_product(I5, sp.kronecker_product(Jy, I5))
        + sp.kronecker_product(I5, sp.kronecker_product(I5, Jy))
    )
    J3 = (
        sp.kronecker_product(Jz, sp.kronecker_product(I5, I5))
        + sp.kronecker_product(I5, sp.kronecker_product(Jz, I5))
        + sp.kronecker_product(I5, sp.kronecker_product(I5, Jz))
    )

    C = J1 * J1 + J2 * J2 + J3 * J3
    I125 = sp.eye(125)
    K = (C - 6 * I125) * (C - 30 * I125)
    A = K * K

    cg_sectors = [(0, 1), (1, 3), (2, 5), (3, 4), (4, 3), (5, 2), (6, 1)]
    dim_E47 = 0
    dim_E78 = 0
    pos_mu = set()
    for spin, mult in cg_sectors:
        c_j = spin * (spin + 1)
        k_j = (c_j - 6) * (c_j - 30)
        mu_j = k_j**2
        d_j = mult * (2 * spin + 1)
        if mu_j == 0:
            dim_E47 += d_j
        else:
            dim_E78 += d_j
            pos_mu.add(mu_j)

    assert dim_E47 == 47 and dim_E78 == 78
    assert sorted(pos_mu) == [11664, 12544, 19600, 32400, 186624]
    assert sp.trace(A) == sum(
        mult * (2 * spin + 1) * ((spin * (spin + 1) - 6) * (spin * (spin + 1) - 30)) ** 2
        for spin, mult in cg_sectors
    )

    mu_min, mu_max = sp.Rational(11664), sp.Rational(186624)
    eps_star = sp.Rational(2) / (mu_min + mu_max)
    rho_star = (mu_max - mu_min) / (mu_max + mu_min)
    assert eps_star == sp.Rational(1, 99144)
    assert rho_star == sp.Rational(15, 17)

    kappa_s = sp.Rational(5, 16) / sp.pi**2
    tr_G = (2 * sp.pi**2 / sp.Rational(125)) * sp.Rational(78)
    tr_H = sp.simplify(kappa_s * tr_G)
    assert tr_H == sp.Rational(39, 100)

    n = sp.Symbol("n", integer=True, positive=True)
    C_n = sp.Rational(78, 125) * (
        n**2 * (sp.harmonic(2 * n) - sp.harmonic(n)) + sp.Rational(1, 8) * n
    )
    asymp_limit = sp.limit(C_n / n**2, n, sp.oo)
    assert asymp_limit == sp.Rational(78, 125) * sp.log(2)

    print(f"dim(E47) = {dim_E47}, dim(E47_perp) = {dim_E78}, Omega_c = {sp.Rational(dim_E47, 125)}")
    print(f"eps_star = {eps_star}, rho_star = {rho_star}")
    print(f"Tr(H) = {tr_H} (exact pi^2 cancellation verified)")
    print(f"Harmonic limit lim_{{n->oo}} C_n / n^2 = {asymp_limit} (~{float(asymp_limit):.6f})")


def build_256_unitaries():
    j = 2.0
    m_vals = np.array([2.0, 1.0, 0.0, -1.0, -2.0])
    Jp = np.zeros((5, 5), dtype=np.complex128)
    for idx in range(4):
        m = m_vals[idx + 1]
        Jp[idx, idx + 1] = np.sqrt(j * (j + 1) - m * (m + 1))
    Jm = Jp.conj().T
    Jx = 0.5 * (Jp + Jm)
    Jy = -0.5j * (Jp - Jm)
    Jz = np.diag(m_vals)

    I5 = np.eye(5, dtype=np.complex128)
    J1 = np.kron(Jx, np.kron(I5, I5)) + np.kron(I5, np.kron(Jx, I5)) + np.kron(I5, np.kron(I5, Jx))
    J2 = np.kron(Jy, np.kron(I5, I5)) + np.kron(I5, np.kron(Jy, I5)) + np.kron(I5, np.kron(I5, Jy))
    J3 = np.kron(Jz, np.kron(I5, I5)) + np.kron(I5, np.kron(Jz, I5)) + np.kron(I5, np.kron(I5, Jz))

    C = J1 @ J1 + J2 @ J2 + J3 @ J3
    I125 = np.eye(125, dtype=np.complex128)
    K = (C - 6.0 * I125) @ (C - 30.0 * I125)
    A = K @ K

    eps_star = 1.0 / 99144.0
    Gamma_125 = I125 - eps_star * A

    evals, evecs = np.linalg.eigh(A)
    mask_47 = np.abs(evals) < 1e-6
    assert np.sum(mask_47) == 47
    V47 = evecs[:, mask_47]
    P47_125 = V47 @ V47.conj().T

    # Zero-pad 125D carrier into 128D (7 qubits) with 3 padded basis states
    Gamma_128 = np.zeros((128, 128), dtype=np.complex128)
    Gamma_128[:125, :125] = Gamma_125

    P47_128 = np.zeros((128, 128), dtype=np.complex128)
    P47_128[:125, :125] = P47_125

    # Construct 256x256 (8-qubit = 1 ancilla + 7 carrier) Sz.-Nagy unitary dilations
    I128 = np.eye(128, dtype=np.complex128)
    # Take the defect from Gamma's own eigenbasis: sqrtm loses half the digits
    # on the kernel, where I - Gamma^2 is singular.
    g, V = np.linalg.eigh(Gamma_128)
    Gamma_128 = (V * g) @ V.conj().T
    D_128 = (V * np.sqrt(np.clip(1.0 - g * g, 0.0, None))) @ V.conj().T
    U_256 = np.block([
        [Gamma_128, D_128],
        [D_128, -Gamma_128],
    ])

    U_Pi_256 = np.block([
        [P47_128, I128 - P47_128],
        [I128 - P47_128, -P47_128],
    ])

    return Gamma_125, P47_125, P47_128, U_256, U_Pi_256


def verify_numpy_256_quantum_dilation(Gamma_125, P47_125, P47_128, U_256, U_Pi_256):
    print("\n=== 2. NUMPY 8-QUBIT (256-STATE) QUANTUM BLOCK-ENCODING AUDIT ===")
    I256 = np.eye(256, dtype=np.complex128)
    err_U = np.linalg.norm(U_256.conj().T @ U_256 - I256, ord=2)
    err_UPi = np.linalg.norm(U_Pi_256.conj().T @ U_Pi_256 - I256, ord=2)
    assert err_U < 1e-13 and err_UPi < 1e-13

    rng = np.random.default_rng(47)
    psi_125 = rng.standard_normal(125) + 1j * rng.standard_normal(125)
    psi_125 /= np.linalg.norm(psi_125)

    psi_128 = np.zeros(128, dtype=np.complex128)
    psi_128[:125] = psi_125

    state_0 = psi_128.copy()
    for _ in range(220):
        ancilla_in = np.concatenate([state_0, np.zeros(128, dtype=np.complex128)])
        ancilla_out = U_256 @ ancilla_in
        state_0 = ancilla_out[:128]

    p_220 = np.vdot(state_0, state_0).real
    exact_overlap = np.vdot(psi_128, P47_128 @ psi_128).real
    op_err_220 = np.linalg.norm(np.linalg.matrix_power(Gamma_125, 220) - P47_125, ord=2)
    single_step_err = np.linalg.norm(U_Pi_256[:128, :128] @ psi_128 - P47_128 @ psi_128, ord=2)

    print(f"256D Unitary checks: ||U^H U - I||_2 = {err_U:.3e}, ||U_Pi^H U_Pi - I||_2 = {err_UPi:.3e}")
    print(f"n = 220 Operator error ||Gamma^220 - P47||_2 = {op_err_220:.6e} (bound (15/17)^220 = {(15/17)**220:.6e})")
    print(f"n = 220 Postselection survival p_220(psi) = {p_220:.15f}")
    print(f"Exact target overlap <psi|P47|psi>         = {exact_overlap:.15f}")
    print(f"Survival gap |p_220 - <psi|P47|psi>|        = {abs(p_220 - exact_overlap):.3e} (bound (15/17)^440 = {(15/17)**440:.3e})")
    print(f"Single-step reflection B(U_Pi) residual     = {single_step_err:.3e}")


def synthesize_qiskit_8qubit_benchmark(U_256, U_Pi_256):
    print("\n=== 3. QISKIT 8-QUBIT GATE-LEVEL DECOMPOSITION BENCHMARK ===")
    try:
        from qiskit import QuantumCircuit, transpile
        from qiskit.circuit.library import UnitaryGate
        from qiskit.quantum_info import Operator
    except ImportError:
        print("Qiskit not installed in active environment. Install via: pip install qiskit")
        return

    for label, mat in [("U_256 (Iterated Sz.-Nagy Block-Encoding)", U_256), ("U_Pi_256 (Single-Step Reflection)", U_Pi_256)]:
        qc = QuantumCircuit(8, name=label.split()[0])
        qc.append(UnitaryGate(mat), range(8))
        decomposed = transpile(qc, basis_gates=["cx", "u3"], optimization_level=3)
        ops = decomposed.count_ops()
        cx_count = ops.get("cx", 0)
        u3_count = ops.get("u3", 0)
        depth = decomposed.depth()

        # Verify synthesized circuit fidelity against exact 256x256 target unitary
        synth_op = Operator(decomposed).data
        phase = np.vdot(mat.ravel(), synth_op.ravel())
        phase /= np.abs(phase)
        frob_err = np.linalg.norm(synth_op - phase * mat, ord="fro")

        print(f"Target: {label}")
        print(f"  Basis: {{cx, u3}} | CX gates: {cx_count} | U3 gates: {u3_count} | Circuit depth: {depth}")
        print(f"  Synthesized Frobenius fidelity error: {frob_err:.3e}")


if __name__ == "__main__":
    verify_sympy_exact()
    Gamma_125, P47_125, P47_128, U_256, U_Pi_256 = build_256_unitaries()
    verify_numpy_256_quantum_dilation(Gamma_125, P47_125, P47_128, U_256, U_Pi_256)
    synthesize_qiskit_8qubit_benchmark(U_256, U_Pi_256)
