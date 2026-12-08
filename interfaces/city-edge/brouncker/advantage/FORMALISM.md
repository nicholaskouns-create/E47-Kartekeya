# Coherent estimation and accelerated quinary π

AIMS Research Institute · Mathematical City · independent extension to Brouncker–Gregory

## Positive rational expansion

1/(1+x²) = ½ ∑ₖ₌₀∞ ((1−x²)/2)ᵏ for x∈[0,1], by uniform geometric convergence.

Iₖ = ∫₀¹(1−x²)ᵏ dx. I₀=1. For k≥1, integration of d[x(1−x²)ᵏ]/dx gives Iₖ=2k(Iₖ₋₁−Iₖ), hence (2k+1)Iₖ=2kIₖ₋₁.

tₖ=Iₖ/2ᵏ; t₀=1; tₖ₊₁=(k+1)tₖ/(2k+3).

π=2∑ₖ₌₀∞tₖ; Lₙ=2∑ₖ₌₀ⁿtₖ; Uₙ=Lₙ+4tₙ₊₁.

0<tₖ₊₁/tₖ<1/2 ⇒ 0<π−Lₙ<4tₙ₊₁ ≤ 2·2⁻ⁿ.

All finite bounds are reduced rational numbers. The QVM extension performs the exact fraction recurrence entirely through linked-symbol base-five arithmetic; JS host controls and the numerical estimation panel are separate.

## Coherent estimation

a=(1+Sₙ/Hₙ)/2, πₙ=4Hₙ(2a−1). In good/bad coordinates the Grover rotation has angle 2θ, a=sin²θ. A uniform clock of size M controls powers Qʲ; the inverse Fourier transform gives the equal mixture of phase distributions for ±θ/π. Readout at y is sin²(πy/M).

Theorem 12 of Brassard, Høyer, Mosca and Tapp (https://arxiv.org/abs/quant-ph/0005055): error ≤ 2π√(a(1−a))/M+π²/M² with probability ≥8/π². Scale by 8Hₙ for πₙ. Query advantage O(1/ε) versus independent Bernoulli sampling O(1/ε²), for unknown interior probabilities at fixed confidence. This is not a speedup claim against exact classical π algorithms.

M−1 controlled Grover iterates require M forward and M−1 inverse preparations including the initial A. Compare independent samples at 2M−1 preparation calls; the quantum side additionally needs phase reflections, coherent controls and QFT. No physical gate counts or wall-clock advantage are inferred. The numerical simulation uses known probabilities and trigonometric functions to evaluate the circuit distribution.

For E47 occupancy replace the good projector with P47, so a=⟨ψ|P47|ψ⟩ and the marking reflection is I−2P47. This extension supports arbitrary interior a in the browser; unknown physical-state preparation remains an implementation requirement.
