# E₄₇ Reciprocal–Newton–Polynomial Invariant Identity
2026-12-02 · Mathematical City

ℋ = V₂⊗V₂⊗V₂, dim ℋ = 125.
C = (J₁+J₂+J₃)²; K = (C−6I)(C−30I); B = K².
σ(C) = {0,2,6,12,20,30,42}; multiplicities = {1,9,25,28,27,22,13}.
S = {11664,12544,19600,32400,186624} = σ(B)∖{0}.
P = projector onto ker B, Q = I−P. P²=P, Q²=Q, PQ=QP=0.
T(a) = P+aQ; T(a)T(b)=P+abQ=T(ab); T(a)ⁿ=P+aⁿQ.
T(1/5)T(5)=I. The real limit of T(1/5)ⁿ and 5-adic limit of T(5)ⁿ both equal P (different norms).
Γ=I−B/99144; ‖Γⁿ−P‖₂=(15/17)ⁿ by the self-adjoint spectral theorem.
A=I−2B/11664; X₀=A; Xₖ₊₁=(Xₖ+Xₖ⁻¹)/2.
For each eigenvalue x₀, s=sign(x₀), c₀=(x₀−s)/(x₀+s); cₖ₊₁=cₖ², |c₀|≤15/16.
xₖ=s(1+c₀^(2^k))/(1−c₀^(2^k)); denominator and numerator are nonzero.
sign(A)=P−Q. ‖(I+Xₖ)/2−P‖₂=(15/16)^(2^k)/(1−(15/16)^(2^k)).
p(B)=∏_{λ∈S}(I−B/λ); p(0)=1 and p(λ)=0 on S.

**P₄₇ = lim Γⁿ = lim (I+Xₖ)/2 = limℝ T(1/5)ⁿ = limℚ₅ T(5)ⁿ = p(B).**
P²=P; KP=0; Tr P=25+22=47; Ωc=47/125.

## Evidence
[Python source](validate.py) · [local execution receipt](results.json) · [Lean source](../formal/ReciprocalContraction.lean).
Full rational 125×125 Casimir reconstruction; seven Lagrange projectors; exact Newton rational residual; 256-dimensional statevector dilation in orthonormal spectral basis, seed 47, 3 zero-padded states. At k=9 error 4.459575456939759e−15; state error 1.2323097476993542e−15; unitarity residual 0 at float precision; postselection 0.3422557203755841. No gate compilation or hardware execution. Early Newton iterates may not be contractions; dilation uses k=9. Stationary iterations: 240; Newton: 9; exact polynomial: five factors. Counts are not runtime comparisons.
Lean scalar and algebraic certificates: compiler status independently reported by [Actions](https://github.com/nicholaskouns-create/E47-Kartekeya/actions/workflows/reciprocal-contraction.yml). No local Lean executable available; full analytic operator-level proof not mechanized.
