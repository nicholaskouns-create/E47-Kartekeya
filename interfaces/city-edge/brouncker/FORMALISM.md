# Brouncker–Gregory identity: exact recursive rational representation of π

Nicholas Shane Kouns, DO · AIMS Research Institute · Mathematical City research instrument

## Analytic identity

∫₀¹ dx/(1+x²) = arctan(1) = π/4.

1/(1+x²) = ∑ₖ₌₀ⁿ (−1)ᵏx²ᵏ + (−1)ⁿ⁺¹x²ⁿ⁺²/(1+x²).

Sₙ = ∑ₖ₌₀ⁿ (−1)ᵏ/(2k+1).

π/4 − Sₙ = (−1)ⁿ⁺¹∫₀¹ x²ⁿ⁺²/(1+x²) dx.

|π/4 − Sₙ| ≤ 1/(2n+3) → 0.

## Continuants

A₋₁ = A₀ = 1; B₋₁ = 0; B₀ = 1.

Aₙ = 2Aₙ₋₁ + (2n−1)²Aₙ₋₂; Bₙ = 2Bₙ₋₁ + (2n−1)²Bₙ₋₂ (n ≥ 1).

Aₙ = (2n+1)Aₙ₋₁ = (2n+1)!! (induction, with (−1)!! = 1).

Δₙ = BₙAₙ₋₁ − Bₙ₋₁Aₙ; Δ₀ = 1.

Δₙ = −(2n−1)²Δₙ₋₁ = (−1)ⁿ[(2n−1)!!]².

Bₙ/Aₙ − Bₙ₋₁/Aₙ₋₁ = (−1)ⁿ/(2n+1).

Bₙ/Aₙ = Sₙ.

The standard continuant recurrence evaluates the depth-n truncation of 1+1²/(2+3²/(2+⋯+(2n−1)²/2)) to Aₙ/Bₙ. Thus π = limₙ→∞ 4Bₙ/Aₙ = 4/(1+1²/(2+3²/(2+5²/(2+⋯)))).

πₙ = 4Bₙ/Aₙ ∈ ℚ; |πₙ−π| ≤ 4/(2n+3). The limit is irrational; no finite integer ratio equals π (classical irrationality theorem, not proved by this recurrence). 355/113 = 2410₅/423₅ is a separate reduced approximation, not a Brouncker truncation.

## Quantum readout

wₖ = 1/(2k+1), Hₙ = ∑ₖ₌₀ⁿ wₖ, |ψₙ⟩ = Hₙ⁻¹ᐟ²∑ₖ₌₀ⁿ √wₖ|k⟩.

D|k⟩ = (−1)ᵏ|k⟩, D†D = I.

U = (H⊗I)cD(H⊗I), where H is the ancilla Hadamard.

p₀ = (1+Sₙ/Hₙ)/2; p₁ = (1−Sₙ/Hₙ)/2.

πₙ = 4Hₙ(p₀−p₁) = 4Bₙ/Aₙ.

The initial weighted state is prepared directly in the simulator. This is not a claim of quantum speedup, hardware execution, or gate synthesis.

## Evidence

Local Python receipt: 2,561 assertions across 256 rounds, maximum normalization error 6.661338147750939e−16, maximum readout error 5.329070518200751e−15. Lean and Coq sources target the integer induction and readout algebra, not the analytic integral, and were uncompiled locally. See the independent CI workflow for compiler results.

QVM compatibility: continuants use integer addition and multiplication; gcd reduction and quinary conversion are possible. The web demo uses native BigInt, not the symbolic QVM runtime.
