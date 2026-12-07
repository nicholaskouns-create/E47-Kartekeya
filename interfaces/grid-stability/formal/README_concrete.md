# Concrete E47 Casimir bridge — independent extension of GridBounds

The existing GridBounds sources, compiler logs and their manifest remain unchanged. This extension replaces the abstract spectral hypotheses with a finite, integer certificate and connects actual checked complementary spectral modes to a uniform squared-norm estimate.

## Exact finite-dimensional representation

Packed basis index s=25a+5b+c, 0<=a,b,c<=4. J+ sends a to a-1 with coefficient 5-a, J- sends a to a+1 with coefficient a+1, Jz has eigenvalue 2-a on each factor. The tensor-product Casimir C=J-J+ + Jz^2+Jz is implemented directly by `cas` in both theorem files. The positive diagonal metric W_s=binom(4,a)binom(4,b)binom(4,c) makes J- adjoint to J+. The basis partitions by a+b+c into 13 weight blocks.

Each block certificate contains integer eigenvectors v_i, eigenvalue l_i, positive squared norm g_i=v_i^T W v_i and a common positive denominator D with integer scales s_i=D/g_i. `checkBlock` checks the eigen-equations, weighted Gram diagonal, dimension and exact completeness identity sum_i s_i v_i v_i^T W = D I. Each of the thirteen block propositions is a closed computational equality, with no unchecked eigensolver output. The spectral census is [1,9,25,28,27,22,13] on [0,2,6,12,20,30,42]. The mask for 6 and 30 therefore has rank 47.

## Theorems

| Property | Lean / Coq |
|---|---|
| Actual integer Casimir blocks, orthogonality, completeness | block0_verified through block12_verified |
| Census, dimensions | census, carrier_dimension, protected_rank, complementary_rank, basis_partition |
| Exact gamma factors | exact_factors, minimax_endpoint_balance, concrete_factor_bound |
| General squared norm and convergence | step_bound, squared_operator_bound, residual_energy_limit, uniform_operator_limit |
| Actual complementary modes, independent coefficients | all_mode_factors, factors_from_certificate, coordinates_valid |
| Concrete uniform estimate | concrete_squared_operator_bound, concrete_uniform_operator_limit |
| Diagonal projector relations and sharpness | projector_identities, extremal_sector_present, sharp_endpoint |
| Minimax optimality against both spectral endpoints | optimal_minimax |

The spectral coordinate proof uses a list of independent amplitudes, whose squared Euclidean norm is the sum of squares. The checked Gram and completeness identities supply the orthonormal spectral coordinate isomorphism by rescaling each mode by the square root of its norm. Lean core uses rational amplitudes; Coq uses real amplitudes. The operator limit is expressed by a uniform epsilon-N estimate of squared residual energy over all unit-ball coefficient lists. The full matrix norm as a Mathlib object and a formal proof of the equivalence of the checker to a library matrix representation are not introduced; the explicit checked integer identities and the elementary spectral-coordinate argument are the bridge. The physical operator-norm equality follows because the complementary eigenvalues include both extremal signs.

## Reproduce

- [ConcreteE47.lean](ConcreteE47.lean), [ConcreteE47.v](ConcreteE47.v)
- [Independent Python and quantum statevector validator](validate_concrete_e47.py)
- [Executed Python receipt](concrete-python-receipt.json)
- [Dual-prover workflow](https://github.com/nicholaskouns-create/E47-Kartekeya/actions/workflows/grid-concrete-e47.yml)

Commands from this directory: `lean -o GridBounds.olean GridBounds.lean && LEAN_PATH=. lean ConcreteE47.lean`; `coqc GridBounds.v && coqc ConcreteE47.v`; `python validate_concrete_e47.py`. Inspect the current workflow run for compiler status; the Python receipt does not imply compiler success. No operational electrical-grid prediction is inferred from this exact mathematical construction.

## Nonlinear composition

[Bound ⑨](README_nonlinear.md) instantiates the new GridBounds nonlinear theorem with actual complementary modes and the checked Casimir filter. It preserves the existing linear certificate and adds conditional nonlinear energy decay and zero-leakage results.
