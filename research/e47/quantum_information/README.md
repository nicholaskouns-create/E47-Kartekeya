# E47 Symmetry-Selected Quantum Information Validation

This package records the October 16, 2026 PyTorch validation pass for the E47 spectral-projector construction and two illustrative noise studies.

## Formal core

\[
H=V_2^{\otimes 3},\quad \dim H=125,
\]
\[
C=J_{\rm tot}^2,\qquad K=(C-6I)(C-30I),
\]
\[
E_{47}=\ker K=E_6\oplus E_{30},\qquad \dim E_{47}=47,
\]
\[
\Gamma_*=I-K^2/99144,\qquad \|\Gamma_*^n-P_{47}\|_2=(15/17)^n.
\]

## Files

- `e47_torch.py` — finite-dimensional construction and projector checks.
- `e47_noise_experiment.py` — collective-vs-local random-unitary dephasing experiment.
- `e47_logical_benchmark.py` — logical-qubit benchmark with an unencoded control.
- `e47_logical_benchmark_results.json` — selected numerical results, environment and source hashes.

## Evidence boundary

The exact finite-dimensional algebra and projector identities are E0-style mathematical statements. The PyTorch runs are E1 numerical validations of those statements and of the specified channel models. The observed protection under collective dephasing is a symmetry-protection result for that model only. It is **not** universal quantum error correction, experimental validation, a hardware demonstration, or evidence that E47 outperforms established error-correcting codes under realistic device noise.

No canonical-status or evidence-class promotion is implied by this repository update.

## See also

- [Logical qubit in the spin-2 multiplicity](../E47_Logical_Qubit_Multiplicity_Validation.md): gauge-aware collective-noise test and an independent reproduction of `e47_logical_benchmark.py`.

## Packed encoding, measurement and RTL components

[Executable package and validation](qgnn_components/README.md) supplies the actual coupled-basis transform, seven-qubit packed encoding, E47 syndrome measurement, trace-preserving attenuation/reset channel, independent complex128 PyTorch validation, and fixed-point RTL. Execution: 36 quantum-component checks and 21 tensor checks passed; 768 complex RTL outputs across six frames matched the integer oracle.

[Tensor-to-RTL formalism](qgnn_components/Tensor_and_RTL_Validation.md) · [Accessible proof plate](qgnn_components/proof_plate/E47_Proof_Plate.html) · [Print PDF](qgnn_components/proof_plate/E47_Proof_Plate.pdf). The contraction is exact algebra; the reported circuit and RTL results are simulations. RTL is technology-neutral; physical ASIC implementation has not been run.
\n## Exact finite polynomial projector · dual verification\n\n[Research page](../../../website/interfaces/e47-exact-projector/index.html) · [Lean 4 source](../exact_projector/E47VariationalAndProjector.lean) · [Coq 8.18 mirror](../exact_projector/E47VariationalAndProjector.v) · [SymPy validator](../exact_projector/validate_exact_projector.py). Exact symbolic algebra was executed; Lean and Coq compilation remains to be run.\n