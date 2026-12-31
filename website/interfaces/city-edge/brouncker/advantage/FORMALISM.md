# Coherent estimation and accelerated quinary π

AIMS Research Institute · Mathematical City · independent extension to Brouncker–Gregory

## Positive rational expansion

1/(1+x²) = ½ ∑ₖ₌₀∞ ((1−x²)/2)ᵏ for x∈[0,1], by uniform geometric convergence.

Iₖ = ∫₀¹(1−x²)ᵏ dx. I₀=1. For k≥1, integration of d[x(1−x²)ᵏ]/dx gives Iₖ=2k(Iₖ₋₁−Iₖ), hence (2k+1)Iₖ=2kIₖ₋₁.

tₖ=Iₖ/2ᵏ; t₀=1; tₖ₊₁=(k+1)tₖ/(2k+3).

π=2∑ₖ₌₀∞tₖ; Lₙ=2∑ₖ₌₀ⁿtₖ; Uₙ=Lₙ+4tₙ₊₁. Since tₖ=k!/(2k+1)!!, this is Euler's series π/2=∑ₖ k!/(2k+1)!!, the Euler transform of Gregory's series; the expansion above proves it from the integral.

0<tₖ₊₁/tₖ<1/2 ⇒ 0<π−Lₙ<4tₙ₊₁ ≤ 2·2⁻ⁿ.

Compiled in [QuinaryPi.lean](QuinaryPi.lean) (Lean 4.35, core library) and [QuinaryPi.v](QuinaryPi.v) (Coq 8.18, QArith), in exact rationals: 0<tₖ₊₁<tₖ/2; tₖ·(2k+1)!!=k!; Lₙ strictly increasing and Uₙ strictly decreasing; nested brackets [Lₘ,Uₘ]⊆[Lₙ,Uₙ] for m≥n; Lₘ<Uₙ for every m and n; the tail bound Lₘ−Lₙ<4tₙ₊₁; Uₙ−Lₙ=4tₙ₊₁; and 4tₙ₊₁·2ⁿ≤2. Every Coq theorem is closed under the global context; the Lean theorems use only propext, Classical.choice and Quot.sound. The identification 2∑tₖ=π is compiled in [QuinaryPiLimit.v](../nested/QuinaryPiLimit.v) (Coq 8.18, standard library Reals), with Lₙ<π<Uₙ for every n; it uses the standard library's classical real-number axioms.

All finite bounds are reduced rational numbers. The QVM extension performs the exact fraction recurrence entirely through linked-symbol base-five arithmetic; JS host controls and the numerical estimation panel are separate.

## Coherent estimation

a=(1+Sₙ/Hₙ)/2, πₙ=4Hₙ(2a−1). In good/bad coordinates the Grover rotation has angle 2θ, a=sin²θ. A uniform clock of size M controls powers Qʲ; the inverse Fourier transform gives the equal mixture of phase distributions for ±θ/π. Readout at y is sin²(πy/M).

Theorem 12 of Brassard, Høyer, Mosca and Tapp (https://arxiv.org/abs/quant-ph/0005055): error ≤ 2π√(a(1−a))/M+π²/M² with probability ≥8/π². Scale by 8Hₙ for πₙ. Query advantage O(1/ε) versus independent Bernoulli sampling O(1/ε²), for unknown interior probabilities at fixed confidence. This is not a speedup claim against exact classical π algorithms.

Across amplitudes a∈[0.05, 0.95] (901 values, [advantage_average.py](advantage_average.py)), the ratio of 80%-confidence errors at matched preparation calls has median 4.6×, 9.2×, 18.6× and 36.8× at 127, 511, 2,047 and 8,191 calls, doubling with each fourfold budget as the quadratic law requires; the bound alone guarantees 1.1×, 2.3×, 4.6× and 9.2×. Single amplitudes scatter around the median (6.7×–77× between the 10th and 90th percentiles at 2,047 calls) because the estimate is read on an M-point phase grid: at a≈0.616 (n=124) the error is 0.01098 at both 2,047 and 8,191 calls.

M−1 controlled Grover iterates require M forward and M−1 inverse preparations including the initial A. Compare independent samples at 2M−1 preparation calls; the quantum side additionally needs phase reflections, coherent controls and QFT. No physical gate counts or wall-clock advantage are inferred. The numerical simulation uses known probabilities and trigonometric functions to evaluate the circuit distribution.

For E47 occupancy replace the good projector with P47, so a=⟨ψ|P47|ψ⟩ and the marking reflection is I−2P47. The reflection is unitary only for the orthogonal projector: in the polynomial basis the exact projector is B/20020₅, self-adjoint for the weights w(a)=a!(4−a)!, so the reflection uses W^{1/2}(B/20020₅)W^{−1/2}, the matrix built in section 04 of the [QVM instrument](../../../qvm/). This extension supports arbitrary interior a in the browser; unknown physical-state preparation remains an implementation requirement.
