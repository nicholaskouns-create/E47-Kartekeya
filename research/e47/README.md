# E47 Research Notes

This directory holds theorem plates, exact notes, and open proof obligations adjacent to the executable `src/e47/` implementation.

## Current notes

- [The E₄₇ formalism bundle, 29 November 2026](formalism-2026-11-29/README.md) — quantum energy H = gK² from first principles (56 checks), the distilled paper (91), the UMVP field layer (34), a fresh Moment Ladder certificate (18/18) and the AES S-box energy spectrum, with code, data, diagrams and a SHA-256 manifest. Page: [e47-formalism](https://nicholaskouns-create.github.io/e47-formalism/)
- [Grassmann–Casimir compatibility and spectral stabilization](E47_Grassmann_Casimir_Proof.md) — explicit 90/82 intersection and rank-47 Casimir core; 34/34 exact checks. [Python](validation/e47_grassmann_validation.py) · [machine record](../../artifacts/e47_grassmann_validation.json) · [web proof](https://nicholaskouns-create.github.io/E47-Kartekeya/notes/e47-grassmann-casimir/)

- [E47 45-check harness correction](E47_45_Check_Harness_Correction_20260930.md) — preserves two first-run harness failures and their exact repairs: operator 2-norm contraction, exact Pell √5 identity, Lagrange denominators, 47/1/10 kernel separation, 8√3 twist defect, and the explicit finite-search E1 boundary; [machine record](../../certificates/MC-E47-HARNESS-CORRECTION-20260930-001.json)
- [E47 exact spectral core](E47_Core_Spectral_Certificate.md)
- [E47 Prism Spectral Formalism](E47_Prism_Spectral_Formalism.md) — seven-band Casimir decomposition, THE MATRIX typed lift, and E1 parity receipt
- [E47 × KKP-RADAR spectral operator bridge](E47_KKP_RADAR_Spectral_Operator_Bridge.md) — explicit 5×5×5 complex I/Q → C^125 carrier map, seven-shell Casimir observables, isotropic-null 47/125 identity, and synthetic E1 benchmark; [validator](validation/e47_radar_bridge_validator.py) · [certificate](../../certificates/MC-E47-RADAR-BRIDGE-20260927-001.json) · [live proof](https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/e47-radar-bridge/)
- [Projection flow theorem](E47_Projection_Flow_Theorem.md)
- [E₄₇ is one phase of an order-four unitary](E47_Four_Phase_Projector_20261222.md) — P₄₇ = ¼(I + iU − U² − iU³), U = exp(iπC/4); [exact check](verification/e47_four_phase_projector.py)
- [E₄₇ as an explicit quantum circuit](E47_Native_Quantum_Projection_20261222.md) — two phase bits, a one-Toffoli flag on J, the Clebsch–Gordan basis change and the compiled 8-qubit circuit; [check](verification/e47_native_quantum_projection.py)
- [Count the Rest](../count-the-rest/README.md) — one rule, Selected = ker A and Whole = Selected + Rest, in an ECG, a Hamming code, Socorro and E₄₇. Python 9/9 · [page](https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/count-the-rest/)
- [E₄₇ as 47 PageRank systems](../e47-pagerank/README.md) — Γ is orthogonally equivalent to exactly 47 PageRank operators with damping 15⁄17, at every step; the count and the least damping are forced. Python 12/12 · [page](https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/e47-pagerank/)
- [The selector at rest, the balance of the complement, and the flock](../e47-rest-balance/README.md) — K = (C−6)(C−30) is the trace-free quadratic nearest the mean (the unique real rest point, J = 2σ² = 288); E₄₇⊥ balances at ±6804; three totals recover any three hidden sectors and no more; xₙ₊₁ = Txₙ + sₙ splits exactly and η = −1⁄Cₙ₊₁ for every kernel-preserving T. Python 21/21, Coq and Lean on GitHub · [page](https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/e47-rest-balance/)
- [Convergence + noiseless multiplicity validator](validation/e47_convergence_noiseless_validator.py) — uniform operator-norm threshold first passes at n=270 and explicitly factorizes the E47 multiplicity spaces `C^5` and `C^2` as noiseless subsystems for collective SU(2); [certificate](../../certificates/MC-E47-CONVERGENCE-NOISELESS-20260928-001.json)
- [E47 condition lock](E47_Condition_Lock_Theorem.md) — condition-4 lock, equioscillation optimality of 15/17, five-factor exact projector, five-step termination, Chebyshev rate 3/5 (25/25 PASS)
- [E47 signature and symmetry](E47_Signature_Symmetry_Theorem.md) — exact SU(2)×S₃ resolution, fermion exclusion, bosonic slice V₂, 42-dim mixed core, K inertia (23,55,47), Krein form and its isometries (28/28 PASS)
- [E47 Casimir census](E47_Casimir_Census_Theorem.md) — census (1,3,5,4,3,2,1), selector rule, E47 as the unique quadratic selector of dimension 47 (12/12 PASS)
- [E47 moment selector](E47_Moment_Selector_Theorem.md) — μ ± σ of the Casimir lands on the spectrum of V_j⊗³ exactly for 2j+1 = F_k (k odd), with upper sector 2J+1 = L_k; the cube is the first proper carrier, 125 → 47 (13/13 PASS)
- [E47 moment dynamics](E47_Moment_Dynamics_Theorem.md) — flow e^{−tK²} and iteration I − εK² on every Fibonacci–Lucas carrier: gap at J = j+1, top at J = 3j, √κ = j²(4j+1)/(j+1)²; the cube is best-conditioned (4, 15/17, 3/5, 1/99144) (13/13 PASS)
- [E47 six claims — discrete deductions](E47_Six_Claims_Discrete_Deductions.md) — six interpretive claims (independence, error correction, trapdoor, A5, median, Horner) written as symbolic deductions with verdicts; gap 108², rank 78, 78/125 rate, A5 = 2T₁⊕2T₂⊕7H, exact Haar mean 47/125 (22/22 PASS); [validator](validation/e47_six_claims_deductions.py) · [certificate](../../artifacts/E47_SIX_CLAIMS_DEDUCTIONS_CERTIFICATE.json)
- [Profile-injection lemma](E47_Profile_Injection_Lemma.md) — vacuum plane-wave family for any n; injective for odd n, parity obstruction for even n; conditional on one imported fact (9/9 PASS)
- [Evidence monotonicity](Evidence_Monotonicity.md) — how evidence classes and assumptions propagate; enforced over an 18-claim [ledger](evidence_ledger.json)
- [Cross-plate validation](validation/e47_extracted_invariants_validation.py) — 47/47 exact and NumPy checks across the supplied E47 plates; [receipt](../../artifacts/E47_EXTRACTED_INVARIANTS_CERTIFICATE.json) records image-derived observations and separate unvalidated claims.
- [Linearized Einstein intertwiner candidate](E47_Linearized_Einstein_Intertwiner_Theorem.md)
- [Gauge-inequivalent Einstein conditional construction](E47_Gauge_Inequivalent_Einstein_Conditional_Construction.md)
- [Einstein full executable closure certificate](E47_Einstein_Full_Executable_Closure_Certificate.md)
- [E47 intrinsic Lorentzian spacetime and unmarked Einstein-moduli embedding](E47_Intrinsic_Lorentzian_Unmarked_Proof.md)
- [E47 Casimir-spectral Lorentzian signature](E47_Casimir_Spectral_Lorentzian_Signature.md) — `eta=P6-P0`, explicit 125D pullback, 12/12 machine PASS
- [E47 Prima-Facie Spacetime Closure — 26/26 Casimir pullback](E47_Prima_Facie_Spacetime_Closure_26.md) — metric derived as `B4†(P6-P0)B4`
- [Proof obligation ledger: nontrivial Einstein sector](NEXT_PROOF_OBLIGATION_Nontrivial_Einstein_Sector.md)
- [Neural–quantum benchmark and Recursive Identity validation](E47_Neural_Quantum_RI_Validation.md) — the 220-layer PyTorch network, NumPy iteration and postselected quantum process all realise Γ = I − K²/99144, with error (15/17)^L at every depth L ≤ 220 (V1–V6), plus Theorems 1–2, descent and dilation of the Recursive Identity formalization and five consequences (45/45 PASS); [suite](validation/e47_neural_quantum_validation_suite.py) · [certificate](../../certificates/MC-E47-NEURAL-QUANTUM-RI-20261016-001.json) · [infographic](figures/E47_Neural_Quantum_RI_Validation_20261016.png)
- [Logical qubit in the spin-2 multiplicity](E47_Logical_Qubit_Multiplicity_Validation.md) — the J = 2 sector of E47 is C⁵ ⊗ V₂, so a qubit in the multiplicity keeps fidelity 1 under every collective rotation with a gauge-aware decoder; reproduces the logical-qubit report and records that its SVD code basis is not unique (13/13 PASS); [checks](validation/e47_logical_subsystem_checks.py) · [certificate](../../certificates/MC-E47-LOGICAL-SUBSYSTEM-20261016-001.json) · [plate](figures/E47_Logical_Qubit_Multiplicity_20261016.png)

## Relationship to executable code

The canonical finite-dimensional implementation remains `src/e47/`.

These documents can state mathematical constructions, candidates, or open obligations. Their status is determined by their own evidence record and the repository validation scope, not by their location in this directory.
