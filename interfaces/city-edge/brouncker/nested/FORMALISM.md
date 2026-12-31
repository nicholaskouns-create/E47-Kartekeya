# π — Nested integer fractions
Nicholas Shane Kouns, DO · AIMS Research Institute

Brouncker: π=4/(1+1²/(2+3²/(2+5²/(2+…)))). For depth n, A₋₁=A₀=1, B₋₁=0, B₀=1; Aₙ=2Aₙ₋₁+(2n−1)²Aₙ₋₂ and B follows the same recurrence. Induction gives Aₙ=(2n+1)!!; determinant Δₙ=BₙAₙ₋₁−Bₙ₋₁Aₙ=(−1)ⁿ[(2n−1)!!]². Thus Bₙ/Aₙ=∑ₖ₌₀ⁿ(−1)ᵏ/(2k+1). Integration of the geometric series on [0,1] gives π/4 and error ≤1/(2n+3).

Accelerated nesting: 1/(1+x²)=½∑ₖ≥₀((1−x²)/2)ᵏ uniformly on [0,1]. Let Iₖ=∫₀¹(1−x²)ᵏ dx. Integration by parts gives (2k+1)Iₖ=2kIₖ₋₁. tₖ=Iₖ/2ᵏ, t₀=1, tₖ₊₁=(k+1)tₖ/(2k+3). π=2∑tₖ=2(1+⅓(1+⅖(1+3/7(1+4/9(1+5/11(1+…)))))). For depth n, set Rₙ₊₁=1; Rₖ=1+kRₖ₊₁/(2k+1) for k=n,…,1. Lₙ=2R₁ (n=0: L₀=2). Uₙ=Lₙ+4tₙ₊₁. Since 0<tₖ₊₁/tₖ<1/2, Lₙ<π<Uₙ and Uₙ−Lₙ≤2^(1−n). Each finite evaluation reduces to coprime integer numerator and denominator. Infinite nesting is exact, not a finite rational equality.

Base five: 2(1+1/3(1+2/10(1+3/12(1+4/14(1+10/21(1+…)))))) with every numeral in base five. Actual symbolic arithmetic: ../advantage/.

Independent rational validation: Machin identity π=16 arctan(1/5)−4 arctan(1/239). Tangent addition gives tan(4arctan(1/5))=120/119 and tan(4arctan(1/5)−arctan(1/239))=1; the angle lies in (0,π/2). Alternating series with consecutive partial sums give rational lower and upper bounds, combined with correct signs. The validator tests exact nesting equality, independent enclosure, exponential bound and Brouncker/Gregory equality for n=0,…,256. 1,028 assertions passed locally. Existing quantum and dual-prover receipts are linked; The full chain to π is compiled in [QuinaryPiLimit.v](QuinaryPiLimit.v) (Coq 8.18, standard library): Lₙ<π<Uₙ for every n; Uₙ−Lₙ=4tₙ₊₁≤2^(1−n); 2∑tₖ and the infinite nesting converge to π; Brouncker's fraction converges to π; both integrals; Aₙ=(2n+1)!!; the determinant; and Machin's identity. It uses only the standard library's classical real-number axioms.
