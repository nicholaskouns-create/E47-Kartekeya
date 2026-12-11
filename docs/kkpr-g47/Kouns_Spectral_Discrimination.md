# The Kouns Spectral Discrimination Theorem
Nicholas Shane Kouns, DO · AIMS Research Institute · 2026-12-11

## ① Lie algebra and representation theory
𝓗 = V₂⊗V₂⊗V₂; dim 𝓗 = 125.
[Jₐ,Jᵦ] = iεₐᵦ𝒸J𝒸; C = Σₐ(Jₐ⊗I⊗I+I⊗Jₐ⊗I+I⊗I⊗Jₐ)².
χ₂(z) = z⁻²+z⁻¹+1+z+z²; mⱼ = [zʲ]χ₂³ − [zʲ⁺¹]χ₂³.
𝓗 ≅ V₀⊕3V₁⊕5V₂⊕4V₃⊕3V₄⊕2V₅⊕V₆.
σ(C) = (0,2,6,12,20,30,42); d = (1,9,25,28,27,22,13).

## ② Selector, projector, category and arithmetic
K=(C−6I)(C−30I); A=K²; E₄₇=ker A≅5V₂⊕2V₅.
p(X)=X(X−2)(X−12)(X−20)(X−31)(X−42)/1814400; P=p(C); Q=I−P.
P²=P=P†; KP=0; rank P=47; Ωc=47/125; 𝓗=E₄₇⊕E₇₈.
In Repℂ(SU(2)), the split inclusion/retraction satisfy π∘ι=id and ι∘π=P; End(E₄₇)≅M₅(ℂ)⊕M₂(ℂ), dimension 29. Every equivariant endomorphism commutes with C, A and P.
σ↑(A)=(0,11664,12544,19600,32400,186624); d↑=(47,28,9,27,1,13).
gcd σ↑(A)=16; σ↑(A/16)=(0²,27²,28²,35²,45²,108²).
For S=σ↑(A/16), f(X)=∏ₐ∈S(X−a), ℚ[X]/(f)≅ℚ⁶. eₐ(X)=∏ᵦ≠ₐ(X−b)/(a−b); Πₐ=eₐ(A/16); ΠₐΠᵦ=δₐᵦΠₐ; ΣΠₐ=I.
γ=11664; Λ=186624=16γ; Γ⋆=I−A/99144; ‖Γ⋆ⁿ−P‖₂=(15/17)ⁿ.

## ③ Conditional physical realization
ℒ₄₇=−½(∇χ)ᵀ∇χ−½χᵀ𝓜²(Φ)χ; 𝓜²=M²(Φ)I+b(Φ)A.
δχ𝒮=0 ⇒ □gχ−𝓜²χ=0. Stationary Φ₀, flat background, M₀²≥0, b₀>0: ωᵢ²=|k|²+mᵢ²; Δ=11664b₀; mᵢ²=M₀²+Δβᵢ.
β=(0,1,784/729,1225/729,25/9,16).
Φ=Φ₀+φ; ℒint=−½Σᵢgᵢφ‖χᵢ‖²; gᵢ=(M²)′+b′Aᵢ at Φ₀.
For quantized real internal fields, leading absorptive scalar self-energy magnitude 𝒜(s)=Σᵢdᵢgᵢ²√(1−4mᵢ²/s)Θ(s−4mᵢ²)/(32π), evaluated only above threshold for each term. This is a one-loop kinematic response using tree-level masses; not a radiatively corrected spectrum. All six channels require nonzero couplings and experimental access.
Eᵢ=2mᵢ ⇒ (Eᵢ²−E₀²)/(E₁²−E₀²)=βᵢ.
729E₂²−784E₁²+55E₀²=0.
729E₃²−1225E₁²+496E₀²=0.
9E₄²−25E₁²+16E₀²=0.
E₅²−16E₁²+15E₀²=0.
Ordinary single-scalar gravity does not require this fingerprint; other multi-field models may reproduce it. Mass scale, couplings, radiative stability and empirical detection remain open. Degeneracies are not measured intensities without coupling calibration.

## ④ Quantum-state realization
B=A/γ; B̃=B⊕0₃ on 7 qubits. Physical support excludes 3 padding states.
U(τ)=exp(−iτB̃); |Ψ₀⟩=125⁻½Σₙ₌₀¹²⁴|n,n⟩ on 14 qubits; |Ψτ⟩=(U⊗I)|Ψ₀⟩.
ρ₁=(I₁₂₅⊕0₃)/125; pᵢ=dᵢ/125; 𝒢(τ)=Σᵢdᵢexp(−iτβᵢ)/125.

## ⑤ Executed independent validation
16/16 check groups, including 36 CRT products, exact rational thresholds, spin-2 matrix spectrum, Lie commutators, and 14-qubit CPU statevector (τ=0.73). Frobenius Lie residual 1.6521073609377512e−14; Frobenius unitarity residual 7.319822749252427e−14; state norm residual 4.440892098500626e−16; overlap and probability residuals 1.1102230246251565e−16. Category claims established by the split representation and checked algebraic identities, not a category proof assistant. No physical QPU, empirical or radiative mass-correction validation.
Reproduce: OPENBLAS_NUM_THREADS=1 python kouns_spectral_discrimination.py (NumPy, SciPy, SymPy).
Companion: https://nicholaskouns-create.github.io/e47-formalism/#kouns-field-equations
