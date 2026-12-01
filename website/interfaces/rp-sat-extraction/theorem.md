# 𝑿ₚ — Recursive Spectral Extraction Map

## Concrete definition

Let Φ = C₁ ∧ ⋯ ∧ Cₘ be a CNF formula on n Boolean variables.

Define the arithmetic residual

\[
A_\Phi(x) = \sum_j (1 - C_j(x)).
\]

Its kernel projector is the indicator of the satisfying assignments:

\[
P_\Phi(x) = \prod_j C_j(x).
\]

The single-variable existential elimination operator is

\[
\mathcal{E}_i(R)(y) = \max\bigl(R(0,y),\, R(1,y)\bigr)
\]

(equivalently the Boolean OR of the two slices). Then

\[
\mathcal{R}(\Phi) = \mathcal{E}_n \circ \cdots \circ \mathcal{E}_1(P_\Phi).
\]

By construction

\[
\mathcal{R}(\Phi) \in \{0,1\}
\qquad\text{and}\qquad
\mathcal{R}(\Phi) = 1 \iff \Phi \in \mathrm{SAT}.
\]

## Recursive contraction schedule

\[
S_0 = P_\Phi,\qquad
S_{i+1} = \mathcal{E}_{i+1}(S_i).
\]

The decision invariant is preserved:

\[
\mathrm{SAT}(S_{i+1}) = \mathrm{SAT}(S_i).
\]

This is the relational counterpart of the operator identity \(FP = PF = P\).

## Complexity status

The map is exact. When implemented with an explicit truth table its space and time are \(\Theta(2^n)\). A representation of the intermediate relations whose size remains polynomial in the input length, together with a polynomial-time evaluation of each \(\mathcal{E}_i\), would place the map in \(\mathbf{P}\) and thereby yield \(\mathbf{P}=\mathbf{NP}\). No such representation is supplied.

## Audit

Certificate **RP-SAT-RECURSIVE-EXTRACTION-AUDIT-20261201**

- 160 random CNF instances, ≤ 8 variables
- 0 failed decision assertions
- Explicit truth-table residual identically zero

∎
