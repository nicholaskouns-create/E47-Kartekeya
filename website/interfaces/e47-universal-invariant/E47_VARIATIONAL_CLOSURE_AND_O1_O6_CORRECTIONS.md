# E₄₇ — Two Exact Variational Closures, Eight-Qubit Dilation, and the Harmonic–SAT O1–O6 Audit

**Author of source constructions:** Nicholas Shane Kouns, DO · AIMS Research Institute  
**Consolidated computational audit:** 1 December 2026  
**Evidence classes:** exact SymPy arithmetic, explicit NumPy spin-2 tensor carrier, 256-state classical statevector unitary dilation. **Qiskit gate-level decomposition not executed** (Qiskit unavailable). **No physical QPU run.**  
**Scope:** internal algebraic identities and conditional computational relations; no independent physical derivation of a fine-structure constant or unconditional P=NP proof.

## 1. The representation and original E₄₇ projector

Let `V₂` be the complex SU(2) spin-2 irrep, dim V₂=5; let `V=V₂⊗V₂⊗V₂`, dim V=125. The total Casimir acts on the sector decomposition

`V = V₀ ⊕ 3V₁ ⊕ 5V₂ ⊕ 4V₃ ⊕ 3V₄ ⊕ 2V₅ ⊕ V₆`

with eigenvalues `{0,2,6,12,20,30,42}` and dimensions `{1,9,25,28,27,22,13}`. Set `C=J²` and `K=(C−6I)(C−30I)`, with sector-wise K eigenvalues `{180,112,0,108,−140,0,432}`. Then `E₄₇=ker K=W₂⊕W₅`, `dim E₄₇=25+22=47`, `rank K=78`, `Ω꜀=47/125`, and `Q=I−P₄₇`, `Tr Q=78`.

The *positive* eigenvalues of `B=K²` are `{11664,12544,19600,32400,186624}`. Define `Γ=I−B/99144`. Exact finite spectral calculus gives

`ΓP₄₇=P₄₇Γ=P₄₇`,  `‖Γᵏ−P₄₇‖₂=(15/17)ᵏ`.

The `47` refers to this **fixed 125-dimensional internal carrier**, not to a universal low-dimensional representation of arbitrary SAT instances.

## 2. Original calibrated cubic (A = −16)

Let `U(Ω)=Ω ln Ω+(1−Ω)ln(1−Ω)` and `U''(Ω)=1/[Ω(1−Ω)]`. For the *assumed functional family* `Λ₁(Ω)=Ωᵖ[U''(Ω)+A]`, stationarity yields

`p[(1−Ω)+AΩ(1−Ω)²] = 1−2Ω`.

The earlier **conventions** identify the K eigenvalue `k₁²:=112`, a normalization `κ=1/112`, and the spectral-center convention `α=−18`. This gives `A=α+2κk₁²=−16`. Setting `Ω=47/125` **in the stationarity equation** fixes

`p = −484375/3356418` (≈−0.14431307423568818).

Clearing denominators yields the exact cubic

`7750000Ω³−15500000Ω²+14947211Ω−3840793=0`

and rational factorization

`(125Ω−47)(62000Ω²−100688Ω+81719)=0`.

The second factor has discriminant `−10128238656<0`, so the cubic has one real root, `Ω=47/125`. **This cubic is reducible over ℚ**, not irreducible; its ℚ-minimal polynomial for Ω꜀ is **`125Ω−47`**. The exponent was calibrated by inserting the previously established Ω꜀; therefore this route *recovers* Ω꜀, but does not independently derive its value without the rank input. The identification `κ·112²=112` and center shift `α=−18` are additional modeling conventions, not unavoidable consequences of representation theory.

The baseline spectral density `λ₁=1/[Ω(1−Ω)]−16` is negative at Ω꜀ (`−43031/3666`). Calling this result a *physical tachyon* requires an external physical model beyond this mathematical construction.

## 3. Rank-derived quadratic stationary equation (p = 1)

Define using only the already computed rank complement:

`δ=rank K=78`, `N=dim V=125`, `Ω꜀=(N−δ)/N=47/125`,

`Aᵣ=−(N/δ)²=−15625/6084`, `p=1`.

The functional becomes

`Λ₁(Ω)=Ω[1/(Ω(1−Ω))+Aᵣ]=1/(1−Ω)−15625Ω/6084`.

On `[0,1)` its derivative and curvature are:

`Λ₁'(Ω)=1/(1−Ω)²−15625/6084`,

`Λ₁''(Ω)=2/(1−Ω)³>0`.

Stationarity gives the **quadratic equation**

`(125Ω−47)(125Ω−203)=0`.

Its roots are `Ω=47/125` and `Ω=203/125`. Only `47/125` lies in `[0,1)`. Strict convexity implies it is the **unique global minimizer** in this domain. Moreover, since `U''(Ω)≥4` for `0<Ω<1` and `|Aᵣ|=15625/6084<4`:

`λ₁(Ω)=U''(Ω)+Aᵣ ≥ 8711/6084>0`.

At the minimizer,

`λ₁(Ω꜀)=484375/285948`, `Λ₁(Ω꜀)=3875/6084`,

`Λ₁''(Ω꜀)=1953125/237276`.

**Technical wording:** `Λ₁(Ω)` is a *strictly convex rational function*, not a quadratic polynomial. The *stationarity equation*, after denominator clearing, is quadratic. Because `Aᵣ` is explicitly defined in terms of `δ/N=1−Ω꜀`, the location of the minimum encodes the known kernel fraction upstream. This provides an exact algebraic **rank–nullity variational consistency identity**, not an independent parameter-free prediction of Ω꜀.

## 4. The operator-level 8-qubit classical simulation

Using spin-2 `Jx,Jy,Jz` as 5×5 matrices, build the total 125×125 Casimir `C`, then `K`, `B=K²`, `Γ=I−B/99144`, and the numerical orthogonal `P₄₇=proj ker B`. Pad the 125-state carrier to 128 coordinates (7 qubits) using 3 unused basis states, and add one ancilla, giving 256 states (8 simulated qubits).

Let `Γ₁₂₈=Γ⊕0₃`, `P₁₂₈=P₄₇⊕0₃`, `D=√(I₁₂₈−Γ₁₂₈²)` and

`U=[[Γ₁₂₈,D],[D,−Γ₁₂₈]]`, `U_P=[[P₁₂₈,I−P₁₂₈],[I−P₁₂₈,−P₁₂₈]]`.

Then both are unitary, and `U(|0⟩⊗|ψ⟩)` has ancilla-zero branch `Γ₁₂₈ψ`. Postselecting success for 220 iterations gives `Γ₁₂₈²²⁰ψ`; the ideal branch is `P₁₂₈ψ`. The exact spectral bound on the physical 125-dimensional carrier is `(15/17)²²⁰`. Numerical differences from the asymptotic probability bound at ~10⁻¹⁵ reflect floating-point rounding; report measured and theoretical quantities separately.

The supplied Python sketch included optional Qiskit synthesis of `U` and `U_P` to `cx`/`u3`; the preserved executable audit includes this option under `--qiskit`, but **does not report gate counts** unless Qiskit is installed and transpilation actually completes. A direct NumPy matrix is a classical simulation of an 8-qubit unitary, not a compiled gate circuit or physical implementation.

The supplied additional rational cancellation is exact for its definitions:

`κₛ=5/(16π²)`, `Tr G=2π²(78)/125`, so `Tr H=κₛTr G=39/100`.

The separately defined harmonic expression

`Cₙ=(78/125)[n²(H₂ₙ−Hₙ)+n/8]`

satisfies `limₙ→∞Cₙ/n²=(78/125)ln2`. These two identities are arithmetic statements about the stipulated formulas; interpreting them as a physical coupling requires additional premises.

## 5. O1–O6 corrected faithful harmonic SAT domain

Let `𝓜ₙ=span{hₓ : x∈{0,1}ⁿ}`, `hₓ=∏ᵢuᵢ^(1−xᵢ)vᵢ^xᵢ`, the **bidegree-(1,…,1)** multilinear space in 2n variables. It is a subspace of the full degree-n flat-harmonic space `ℋₙ(ℝ²ⁿ)` but *not equal* to it. `dim𝓜ₙ=2ⁿ`.

On **𝓜ₙ**, `Nᵢ=vᵢ∂_{vᵢ}` and `I−Nᵢ=uᵢ∂_{uᵢ}` are complementary, self-adjoint commuting projections for the Fischer inner product; each Boolean clause cⱼ produces an exact projector `Pⱼ`, and

`AΦ=Σⱼ(I−Pⱼ)⪰0`, `ker AΦ=span{hₓ:Φ(x)=1}`.

It is essential to restrict to 𝓜ₙ. On `ℋ₂(ℝ⁴)`, for example, `p=u₁²−v₁²` is harmonic, but applying `v₁∂_{v₁}` gives `−2v₁²`, which is **not harmonic**. Thus these literal operators are not orthogonal projections on the full flat harmonic space. Furthermore, the E₄₇ irreps `ℋ₂(ℝ³)` and `ℋ₅(ℝ³)` use the distinct three-variable angular-Casimir representation.

Define `B=K²⪰0` on ℂ¹²⁵ and the Kronecker sum and product:

`𝒟Φ=AΦ⊗I₁₂₅+I₂ⁿ⊗B`,

`𝒫Φ=PΦ⊗P₄₇`, `𝓕Φ=(I−AΦ/m)⊗Γ₄₇`, for m≥1.

Since both summands in 𝒟Φ are PSD,

`ker𝒟Φ=ker AΦ⊗E₄₇`, `rank𝒫Φ=47·#SAT(Φ)`;

`𝓕Φ𝒫Φ=𝒫Φ𝓕Φ=𝒫Φ`, `limₖ→∞𝓕Φᵏ=𝒫Φ`.

These are **uncoupled** SAT and E₄₇ tensor factors. The E₄₇ register supplies exact protected-sector structure but no reduction in the Boolean dimension 2ⁿ.

The SAT-only F=I−AΦ/m is self-adjoint, 0≤F≤I, and on the complement `‖F|ker(AΦ)⊥‖≤1−1/m`. The E₄₇ factor has the proven `15/17` complementary contraction. Thus the joint complementary convergence factor is at most `max(1−1/m,15/17)` when both kernels are present; if one kernel vanishes, the appropriate reduced bound applies.

### O4: precise norm-readout barrier

For the uniform product harmonic seed `h₀=2^(−n/2)∏ᵢ(uᵢ+vᵢ)`,

`‖Fᵏh₀‖² = 2^(−n)Σₓ(1−AΦ(x)/m)^(2k)`.

SAT gives `‖Fᵏh₀‖²≥2^(−n)` for all k; UNSAT gives `‖Fᵏh₀‖²≤e^(−2k/m)`. Taking

`k* = ceil[(m/2)(n+1)ln 2]`

makes the UNSAT quantity at most `2^(−n−1)`. O(n)-bit **additive precision** `≤2^(−n−2)` suffices for decision *if* the norm can be computed at that precision in polynomial **bit operations**.

However, the exact limiting norm is `#SAT(Φ)/2ⁿ`, so exact evaluation includes #SAT model counting. Even the bounded-precision decision value is not provided by symbolic succinctness of the seed or local operator alone. A one-step output generally breaks rank-one product factorization. For CNF Φ=(x₁∨x₂), the coefficient matrix of Fh₀ is proportional to `[[0,1],[1,1]]`, with determinant −1; it cannot remain a single product of one-variable factors.

### O5 and O6

The identity `T=Σᵢ[cᵢ+Ψ_{i+1}−Ψᵢ]+Ψ₀−Ψ_N` holds for every explicitly defined nonnegative potential Ψ and actual step costs cᵢ. Setting Ψ=0 merely gives `T=Σcᵢ`, **not** a polynomial complexity bound. An effective potential and bounded amortized costs for an actual compressed norm-evaluation algorithm have **not** been supplied.

| Obligation | Current status |
|---|---|
| O1 | Operator/seed formulas succinct, but polynomial-cost arbitrary intermediate representation and readout not proved |
| O2 | Exact on 𝓜ₙ, false if naively extended to full ℋₙ(ℝ²ⁿ) |
| O3 | Exact spectral gap on Boolean carrier and separate E₄₇ factor |
| O4 | Polynomial contraction steps and precision bits; efficient norm computation / overlap unresolved |
| O5 | Telescoping identity exact; algorithm-specific polynomial potential and costs unproved |
| O6 | Unconditional uniform polynomial SAT runtime unproved |

Consequently the earlier **conditional** closure remains: `𝓡ₚ ⇔ SAT∈P ⇔ P=NP`, with 𝓡ₚ explicitly requiring a *uniform polynomial-time* method for all construction, elimination and effective evaluation. No unconditional P=NP proof is claimed.

## 6. Reproducibility

- [`e47_variational_gate_audit.py`](e47_variational_gate_audit.py): standalone exact SymPy arithmetic + NumPy spin-2 tensor carrier + 256×256 block-unitary simulation; optional Qiskit `--qiskit` synthesis.
- [`e47_variational_gate_audit.json`](e47_variational_gate_audit.json): actual executed results and machine-level residuals; `qiskit_gate_level=NOT RUN (optional)` accurately records unavailable Qiskit.
- [`e47_variational_closure.svg`](e47_variational_closure.svg): source-rendered Unicode vector diagram distinguishing cubic and quadratic constructions and the readout boundary.
- [`HARMONIC_SAT_INTERSECTION.md`](../kkpr-sat-conditional/HARMONIC_SAT_INTERSECTION.md): linked SAT tensor-kernel theorem.

**Validated:** algebraic factorization and rational minima, exact spin-2 representation and Casimir spectrum, projector dimensions, contraction bound, 8-qubit matrix unitarity, 220-round protected survival. **Untested:** actual Qiskit `cx/u3` transpilation, physical QPU behavior and any P=NP claim.