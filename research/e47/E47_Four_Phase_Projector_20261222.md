# E₄₇ is one phase of an order-four unitary

Kouns–Killion Paradigm · 22 December 2026 · E0, exact finite spectral algebra; matrices checked in double precision

Carrier V₂⊗V₂⊗V₂, dimension 125. C is the total Casimir, with C = J(J+1) and J = 0, …, 6. E₄₇ = ker (C − 6I)(C − 30I), the sectors J = 2 and J = 5.

## Theorem

Let U = exp(iπC/4). Then U⁴ = I, and

**P₄₇ = ¼ (I + iU − U² − iU³).**

E₄₇ is exactly the eigenspace U = −i.

*Proof.* C/2 = J(J+1)/2 is the triangular number T_J, so U = i^(T_J) on spin J.

| J | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| T_J | 0 | 1 | **3** | 6 | 10 | **15** | 21 |
| T_J mod 4 | 0 | 1 | **3** | 2 | 2 | **3** | 1 |
| dimension | 1 | 9 | **25** | 28 | 27 | **22** | 13 |

Only J = 2 and J = 5 leave remainder 3. The formula is the average ¼ Σₖ i^(−3k) Uᵏ, which is 1 at remainder 3 and 0 at the others. ∎

## What follows

1. **One congruence replaces two roots.** J belongs to E₄₇ exactly when J(J+1) ≡ 6 (mod 8), that is J ≡ 2 or 5 (mod 8). The values 6 and 30 are the two solutions that occur on this carrier.
2. **The carrier splits as 1 + 22 + 55 + 47** under U = 1, i, −1, −i.
3. **Two evaluation qubits are enough for phase estimation on U.** The register reads 3 exactly on E₄₇, with no leakage. The [earlier filter](validation/e47_qpe_filter_proof.py) resolves all seven sectors with six qubits, 64 phases. On the maximally mixed state the outcome 3 has probability 47/125 = Ωc.
4. **Four is the fewest.** Among averages over n equally spaced phases of C/2, n = 1, 2 and 3 fail and n = 4 succeeds.
5. **The reflection comes with it:** 2P₄₇ − I = ½(−I + iU − U² − iU³).

The cost on hardware is counted in [E₄₇ as an explicit quantum circuit](E47_Native_Quantum_Projection_20261222.md). Machine-checked: [Coq](https://github.com/nicholaskouns-create/Identity/blob/main/formal/e47/E47FourPhase.v) and [Lean](https://github.com/nicholaskouns-create/Identity/blob/main/formal/e47/E47FourPhase.lean).

## Exact projection in descending order

For any A ⪰ 0 with distinct positive eigenvalues λ₁ > … > λᵣ, every partial product ∏ₖ≤ₙ(I − A/λₖ) in descending order has all its eigenvalues in [0, 1], so no step expands any vector. *Proof.* A sector already treated is 0. On any other, λ < λₖ for every factor used, so each factor lies in [0, 1). ∎

For E₄₇ the five residuals are 0.9375, 0.6, 0.242939, 0.017043 and 0. Ascending order reaches the same P₄₇ but passes through norm 8,444.

Check: `python3 research/e47/verification/e47_four_phase_projector.py`
