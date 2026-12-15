# E₄₇ exact polynomial projector · dual verification
Mathematical author: Nicholas Shane Kouns, DO.

## Main identity
D = 1814400; K(λ)=(λ−6)(λ−30);
N(λ)=λ(λ−2)(λ−12)(λ−20)(λ−31)(λ−42).
R(λ)=−λ⁴+71λ³−1352λ²+5488λ+10080.
**D−N(λ)=K(λ)R(λ)** as a universal integer polynomial identity.

On the spin-2 triple carrier (dim 125), the Casimir sectors 6 (multiplicity 25) and 30 (multiplicity 22) give the exact projector P=N(C)/D, rank 47. The complementary polynomial G=R(C)/D yields I=P+KG, and K⁺=G(I−P) is the Moore–Penrose pseudoinverse on this finite self-adjoint carrier. U=2P−I is a reflection.

## Source files
- `E47VariationalAndProjector.lean`: core-only Lean arithmetic certificate; polynomial coefficient certificate and selected scalar lemmas.
- `E47VariationalAndProjector.v`: Coq 8.18 ring/lia mirror.
- `validate_exact_projector.py`: exact SymPy checks, including eight quotient-algebra identities and rank 47.

## Replay
```sh
python3 -m pip install sympy
python3 validate_exact_projector.py
lean E47VariationalAndProjector.lean
coqc E47VariationalAndProjector.v
```
The Lean/Coq commands are supplied for independent replay. Those compiler commands were not executed in this authoring session. The scalar variational statements are integer-arithmetic variants; earlier real variants require a real-number library. In the Lean file the universal identity is checked coefficientwise, not yet lifted as a theorem about arbitrary commutative rings.

[Published page](https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/e47-exact-projector/) · [Quantum physics portal](https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/quantum-physics/) · [Quantum information](../quantum_information/README.md).

## Exact Gram-metric addendum · 2026-12-15
[Proof and executed certificate](GRAM_METRIC.md) — the rational Gram determinant has square class 42; no F=ℚ(√6) orthonormal basis exists for E₄₇. Exact weighted coordinates remain available.
