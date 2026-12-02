# Reciprocal E₄₇ contraction — completed diagrams

**Author:** Nicholas Shane Kouns · **Date:** 2026-12-02 · **Evidence:** E0 exact finite theorem / E1 computed matrix reconstruction and classical eight-qubit state-vector simulation.

[Live diagram companion](https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/reciprocal-contraction/diagrams/) · [Main theorem](https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/reciprocal-contraction/) · [Existing numerical certificate](../validation/results.json) · [Python](../validation/validate.py) · [Lean](../formal/ReciprocalContraction.lean) · [Coq](../formal/ReciprocalContraction.v)

## Complete source diagrams

- [Full research flowchart](./complete.mmd) — carrier, exact spectral projector, real/5-adic norms, eight-qubit dilation, and Born rule.
- [Compact scientific diagram](./compact.mmd) — publication-friendly overview.
- [Public webpage](../../../website/interfaces/reciprocal-contraction/diagrams/index.html) — browser-native visual figures and the exact mathematics.

## Exact rational construction

ℋ = V₂ ⊗ V₂ ⊗ V₂; dim ℋ = 125.

C = (J₁ + J₂ + J₃)²; σ(C) = {0, 2, 6, 12, 20, 30, 42}; multiplicities {1, 9, 25, 28, 27, 22, 13}.

K = (C−6I)(C−30I), E₄₇ = ker K = 5V₂ ⊕ 2V₅.

P(C) = C(C−2I)(C−12I)(C−20I)(C−31I)(C−42I)/1814400.

At C=6 and C=30, P=1. At other distinct Casimir eigenvalues, P=0. Consequently P²=P, KP=0, rank P=47; Q=I−P has rank 78.

## Universal reciprocal law

T(a)=P+aQ; T(a)T(b)=T(ab); T(a)ⁿ=P+aⁿQ for n≥0.

T∞=T(1/5), T₅=T(5), and T∞T₅=I.

In a real orthonormal eigenbasis, ‖T∞ⁿ−P‖₂=5⁻ⁿ.

Over ℚ₅, ‖T₅ⁿ−P‖₅=5⁻ⁿ‖Q‖₅ for any fixed finite-dimensional 5-adic matrix norm, and tends to zero.

**Distinct completions:** These are different metrics on one rational algebra. They do not identify real and 5-adic probabilities.

## Quantum dilation and exact probability

Pad ℂ¹²⁵ to ℂ¹²⁸ (seven system qubits, three unused states). Define T=P+Q/5, S=(√24/5)Q on the physical subspace and extend with T=I, S=0 on the unused states.

U = [[T,S],[S,−T]] is a 256×256 unitary: T²+S²=I, TS=ST.

Starting from ρ₀=I₁₂₅/125 on the physical carrier and an ancilla in |0⟩, n **successful successive ancilla-0 postselections** have probability

p(n) = Tr(T²ⁿρ₀) = (47+78·25⁻ⁿ)/125 → 47/125.

The normalized conditional state converges to P/47. This numerical eight-qubit **state-vector simulation** is not a physical hardware execution.

## Execution evidence and boundaries

The [existing validator](../validation/validate.py) checks exact rational polynomial identities, 125-dimensional Casimir decomposition, eight-qubit block-unitary numerical reconstruction and postselection probabilities. Its [recorded result](../validation/results.json) reports a Frobenius unitary residual ≈ 2.62×10⁻¹⁴. Lean and Coq files are source developments; their compilation status must be determined from actual CI jobs, not from their mere presence.

These diagrams reconstruct the visible mathematical content of user-supplied figures; blacked-out labels were restored by mathematical implication, **not by pixel recovery**.
