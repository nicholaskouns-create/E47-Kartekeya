# E₄₇ × Harmonic-Polynomial × SAT — Exact Tensor-Kernel Intersection

**Author:** Nicholas Shane Kouns, DO · AIMS Research Institute  
**Source:** *E47 Harmonic-Polynomial Realization*, 17 October 2026, supplied three-page PDF (source archive kept separately).  
**Extension and executable audit:** 1 December 2026.  
**Evidence:** algebraic proof + classical operator/statevector simulation. No physical QPU run. No proof of P = NP.

## I. Original harmonic-polynomial realization

For ℓ≥0 let ℙℓ be the homogeneous real polynomials of degree ℓ in variables (x,y,z), and ℋℓ=ker(Δ:ℙℓ→ℙℓ₋₂), Δ=∂ₓ²+∂ᵧ²+∂𝓏². In the positive factorial-weighted inner product ⟨xᵅ,xᵝ⟩=α! δαβ,

dim ℋℓ=2ℓ+1.

With D=x∂ₓ+y∂ᵧ+z∂𝓏 and Rₓ=y∂𝓏−z∂ᵧ, etc.,

C=−(Rₓ²+Rᵧ²+R𝓏²)=D(D+1)−(x²+y²+z²)Δ.

Hence C|ℋℓ=ℓ(ℓ+1)I. The complexified SU(2) carrier decomposes as

V₂⊗³ = V₀ ⊕ 3V₁ ⊕ 5V₂ ⊕ 4V₃ ⊕ 3V₄ ⊕ 2V₅ ⊕ V₆,

E₄₇≅(ℂ⁵⊗ℋ₂ℂ)⊕(ℂ²⊗ℋ₅ℂ),  dimℂ E₄₇=5·5+2·11=47.

K=(C−6I)(C−30I), B=K²⪰0, P₄₇=proj ker B. Its positive spectrum is {11664,12544,19600,32400,186624}. Γ₄₇=I−B/99144 has

Γ₄₇P₄₇=P₄₇Γ₄₇=P₄₇,  ‖Γ₄₇ᵏ−P₄₇‖₂=(15/17)ᵏ.

This matches the attached E₄₇ PDF's exact mathematical statements. The original PDF reports 15 exact-computation checks and 2 numerical simulation checks. These are **source-reported** historical checks, not newly rerun by the current extension.

## II. Faithful harmonic lift of Boolean satisfiability

For an n-variable CNF Φ=∧ⱼcⱼ, form the degree-n multilinear subspace

Wₙ=span{hₓ : x∈{0,1}ⁿ}⊆ℋₙ(ℝ²ⁿ),

hₓ(u,v)=∏ᵢuᵢ^(1−xᵢ)vᵢ^(xᵢ).

Every hₓ is harmonic because each coordinate has degree 0 or 1, and the factorial-weighted polynomial inner product satisfies ⟨hₓ,hᵧ⟩=δₓᵧ. **dim Wₙ=2ⁿ** despite the compact monomial notation.

Set Nᵢ=vᵢ∂_{vᵢ} on Wₙ, so Nᵢhₓ=xᵢhₓ. For a positive literal xᵢ use Nᵢ; for ¬xᵢ use I−Nᵢ. Given clause cⱼ, let Vⱼ be the product of the failure operators of its literals and define Pⱼ=I−Vⱼ. Then:

Pⱼhₓ=cⱼ(x)hₓ;  Pⱼ²=Pⱼ=Pⱼ†.

Set AΦ=Σⱼ(I−Pⱼ)⪰0 and PΦ=proj ker AΦ. Then

ker AΦ=span{hₓ:Φ(x)=1},
rank PΦ=#SAT(Φ).

For m≥1, FΦ=I−AΦ/m is a self-adjoint contraction with FΦPΦ=PΦ and ‖FΦ|ker(AΦ)⊥‖≤1−1/m.

This is an exact representation, **not** a polynomial-dimensional compression or an efficient general-purpose SAT decider.

## III. E₄₇ tensor lift and the joint kernel

On Wₙ⊗ℂ¹²⁵ define

𝒟Φ=AΦ⊗I₁₂₅+I₂ⁿ⊗B.

Since both summands are positive semidefinite and commute,

ker 𝒟Φ=ker AΦ ⊗ ker B = ker AΦ ⊗ E₄₇.

Thus

**rank(proj ker 𝒟Φ)=47·#SAT(Φ)**,

and the kernel is nonzero iff Φ is satisfiable. Set 𝒫Φ=PΦ⊗P₄₇, and 𝓕Φ=FΦ⊗Γ₄₇. Then

𝓕Φ𝒫Φ=𝒫Φ𝓕Φ=𝒫Φ,   limₖ→∞𝓕Φᵏ=𝒫Φ.

When the protected-complement gap is nontrivial, the contraction factor is bounded by max(1−1/m,15/17) (nonzero SAT eigenvalues and complementary E₄₇ sectors); for an unsatisfiable Φ, PΦ=0 and FΦ is strictly contractive. The statement does not require a constant-dimensional SAT lift.

## IV. QITE/ancilla dilation

For any self-adjoint contraction 𝓕 with ‖𝓕‖≤1, a postselection dilation for 𝓕ᵏ is

Uₖ=[[𝓕ᵏ,√(I−𝓕²ᵏ)],[√(I−𝓕²ᵏ),−𝓕ᵏ]].

Uₖ†Uₖ=I, with protected weight on the ancilla-zero branch preserved because 𝓕ᵏ𝒫=𝒫𝓕ᵏ=𝒫.

The newly executed validator tests the equivalent diagonal statevector operation without assembling the full 2(2ⁿ·128)-dimensional unitary. The internal 125-dimensional carrier is padded to 128 coordinates.

## V. Execution results

Command: `OPENBLAS_NUM_THREADS=1 python harmonic_sat_audit.py`.

- 160 seeded CNF instances, n=1,…,8, with 20 per n.
- 1,123 assertion groups (including 2 symbolic Laplacian-nullspace and 1 E₄₇ rank check).
- 480 joint contraction/dilation statevector checks.
- Maximum measured numerical residual: 2.6645352591003757e−15.
- Maximum simulated qubit count: 16 (8 Boolean + 7 carrier + 1 ancilla).
- Hardware: none. Universal polynomial-time closure: not established.

Source: [harmonic_sat_audit.py](harmonic_sat_audit.py) · [harmonic_sat_audit.json](harmonic_sat_audit.json).

## VI. Exact computational boundary

The harmonic representation is a useful **algebraic lift** but still has a 2ⁿ-dimensional Boolean subspace. Compact notation for h₀=2^(−n/2)∏ᵢ(uᵢ+vᵢ) does not establish that arbitrary evolved states or the terminal norm can be evaluated in polynomial time.

The protected seed overlap is ‖PΦh₀‖=√(#SAT(Φ)/2ⁿ). In particular, unique-SAT has exponentially small overlap 2^(−n/2).

The P-versus-NP conditional theorem remains

**ℛₚ ⇔ SAT∈P ⇔ P=NP**,

where ℛₚ must include uniform polynomial-time state operations, exact relational elimination and bit-complexity-accounted readout. Neither the harmonic lift nor tensoring with E₄₇ provides those bounds unconditionally.

## Cross-platform connections

[Canonical conditional SAT theorem](https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/kkpr-sat-conditional/) · [Identity research mirror](https://nicholaskouns-create.github.io/Identity/research/kkpr-sat-conditional/) · [Original E₄₇ universal invariant](https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/e47-universal-invariant/).

**Proven:** E₄₇ harmonic decomposition; exact Boolean harmonic kernel; tensor kernel/rank; contraction invariance.  
**Executed:** seeded finite cases and classical quantum-style dilation checks.  
**Open:** O1 effective polynomial compression, O4 inverse-polynomial general overlap/readout, O6 uniform polynomial SAT runtime.
