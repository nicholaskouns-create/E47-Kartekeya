# E₄₇ ⟶ S(U(3) × U(2)) ⟶ 5̄ ⊕ 10: Verified Derivation and Exact Obstruction Boundary from the Locked E₄₇ Spectral Kernel

This folder is the canonical kernel-authority copy of the verified E₄₇ → Standard Model derivation.

## Verified results

- **Lean 4.36 core** (no Mathlib): `E47_StandardModel_Derivation.lean` — 60 theorems, no `sorry`, standard axioms only (`propext`, `Classical.choice`, `Quot.sound`).
- **Python** (numpy, sympy): `e47_standard_model_derivation.py` — 75/75 checks pass. Receipts: `e47_standard_model_derivation_results.json`, `python_output.txt`, `lean_output.txt`.

The locked kernel and a transposition τ give the Standard Model gauge group and one generation of fermions:

- ℋ = V₂⊗³ (dim 125), K = (C−6I)(C−30I), E₄₇ = ker K ≅ (W⊗V₂) ⊕ (T⊗V₅), dim 47, Ω_c = 47/125; A_inv ≅ M₅ ⊕ M₂.
- τ splits W = U(3) ⊕ V(2), so G_τ ≅ S(U(3)×U(2)) ≅ (SU(3)×SU(2)×U(1))/ℤ₆, with 6Y = −2p₊ + 3p₋.
- ℱ = W* ⊕ Λ²W ≅ dᶜ ⊕ L ⊕ uᶜ ⊕ Q ⊕ eᶜ (15 states). All anomalies cancel for every generation count n.

## Exact obstruction boundary

The kernel does not force:

- n = 3 generations
- the Yukawa matrices Y_u, Y_d, Y_e
- a unique ℒ_SM (the Standard Model Lagrangian), including a unique Higgs potential

## How to run

Python (requires `numpy` and `sympy`):

```bash
python3 e47_standard_model_derivation.py
```

Lean 4.36.0, core library only (no Mathlib):

```bash
lean E47_StandardModel_Derivation.lean
```

## Hubs

- [E47-Kartekeya](https://github.com/nicholaskouns-create/E47-Kartekeya)
- [E47 Identity](https://nicholaskouns-create.github.io/e47-identity/)
- [Instruments](https://nicholaskouns-create.github.io/instruments/)
- [Public App Index](https://gem-sunny-beacon-mountain.grok.me/)
