# Alpha from Omega · Accordant/E₄₇ — integrated derivation and execution ledger
Research date: 2026-11-30. Scope: E47 operator theorem, selected Skyrmion geometry, defined spectral–geometric U(1) candidate, computational validation, physical identification boundary.

## 1. Source formalism and boundary

Original UFRME includes Einstein–Hilbert, Bohmian, Landau, Skyrme, continuity-field, and recursive-identity sectors. The original Recursive Impedance theorem describes a geometric factor, coherence susceptibility φ, and the proposed chain Ωc → Z_KKP → α.

Sources:
- [UFRME original Google Doc](https://docs.google.com/document/d/1SAg87IpKDlleJDXnBHUqwR56Fz9uj4S_144TMA4Y1NI/edit)
- [Recursive Impedance Theorem](https://docs.google.com/document/d/1a40ZhsTj7TXqzntaM1-gVXuwxiFuY5G5NeCSGDb5CxY/edit)

The later E₄₇ projector fixes Ωc exactly at 47/125; the older variational value 0.376412 is not identical to 47/125=0.376. Do not conflate these.

## 2. Exact spin-2 triple carrier

ℋ = V₂⊗V₂⊗V₂, dim ℋ = 125; C=Jₓ²+Jᵧ²+J𝓏², Jₐ=Jₐ¹+Jₐ²+Jₐ³.
σ(C)=(0,2,6,12,20,30,42); multiplicities=(1,9,25,28,27,22,13).
K=(C−6I)(C−30I), A=K²⪰0, E₄₇=ker K.
P₄₇=C(C−2I)(C−12I)(C−20I)(C−31I)(C−42I)/1814400.
P²=P=P†, Q=I−P, PQ=0, Tr(P)=47, Tr(Q)=78.
Ωc=Tr(P)/125=47/125; νc=Tr(Q)/125=78/125.

## 3. Exact contraction

γ=min σ₊(A)=11664; Λ=max σ(A)=186624; κ=16.
ε*=2/(γ+Λ)=1/99144; Γ=I−ε*A; ρ*=(Λ−γ)/(Λ+γ)=15/17.
PΓⁿ=ΓⁿP=P; limₙ→∞Γⁿ=P=limₜ→∞exp(−tA)=p(C).
‖Γⁿ−P‖₂=(15/17)ⁿ in the orthonormal spin representation.

## 4. Conditional Skyrmion geometry

For the degree-one inverse-stereographic map U_R: ℝ³→S³:
|∇U_R|²=12R²/(r²+R²)².
∫ℝ³|∇U_R|²d³x=12π²R; Vol(S³)=2π²; geometric factor G=1/(6R).
The chosen quartic integral ∫3[2R/(r²+R²)]⁴d³x=6π²/R.
A selected static Skyrme energy convention gives E(R)=(3π² fπ²/2)R+3π²/(eₛ²R) and variational R*=√2/(eₛfπ).
These expressions rely on the explicit map, metric and energy convention.

## 5. Linear response and units

For stable locking −η(ψ_C−I)², a=V″(ψ₀)>0, b=V_RI″(I₀)>0:
H(s)=[[s+a+2η,−2η],[−2η,s+b+2η]].
For ψ-only unit source, φ(s)=(s+b+2η)/[(s+a)(s+b)+2η(2s+a+b)].
lim η→∞φ(0)=1/(a+b). In natural units [a]=[b]=mass², [eₛ]=1, [fπ]=mass. Thus (a+b)/(eₛ fπ) is dimensionful; a mass/source normalization M₀ or cancellation is necessary before identifying a dimensionless gauge impedance.

## 6. Explicit candidate spectral–geometric response and coupling

Define (not derive from UFRME) the response operator:
𝒵 ≔ [I+(Vol(S³)/125)Q]/(4π)=[I+(2π²/125)Q]/(4π).
[K,𝒵]=[Γ,𝒵]=0.
Propose dimensionless gauge coefficient Z_KKP≔Tr(𝒵) with a fixed unit-charge convention, and F(Z)=1/(4πZ).
Then α_model⁻¹ ≔ 4πTr(𝒵)=125+2π²Tr(Q)/125=125+156π²/125;
α_model=125/(15625+156π²).

**Two sectors.** Since I=P+Q, 𝒵 = P/(4π) + [(125+2π²)/(500π)]Q = I/(4π) + (π/250)Q. So 𝒵 has exactly two eigenvalues: z_P=1/(4π) on the 47 protected states and z_Q=1/(4π)+π/250 on the 78 others, and f(𝒵)=f(z_P)P+f(z_Q)Q for every function f. Read as a count, α_model⁻¹ = 4πTr(𝒵) = 47·1 + 78·(1+2π²/125): each protected state contributes exactly 1, and each complement state 1+2π²/125 ≈ 1.1579137.

**Transcendence.** α_model⁻¹ = 125+(156/125)π² lies in ℚ(π²) with a nonzero π² coefficient. π² is transcendental (Lindemann, 1882), so α_model⁻¹ and α_model are transcendental and ℚ(α_model)=ℚ(π²).

**The coupling trace under recursion.** [𝒵,Γ]=0, and Γ=I−K²/99144 has eigenvalue 1 on E₄₇ and 103/153, 10825/12393, 15/17, 9943/12393, −15/17 on the complement levels C=0, 2, 12, 20, 42 (multiplicities 1, 9, 28, 27, 13). Hence
4πTr(Γⁿ𝒵) = 47 + (1+2π²/125)[(103/153)ⁿ + 9(10825/12393)ⁿ + 28(15/17)ⁿ + 27(9943/12393)ⁿ + 13(−15/17)ⁿ],
which runs 137.317, 97.291, 112.561 at n=0, 1, 2, then 66.751 at n=10 and 47.000188 at n=100, and tends to 47. The recursion removes the whole geometric share and keeps exactly the protected count: limₙ Γⁿ𝒵 = P/(4π). The odd–even swing comes from the 13 states where Γ = −15/17.

This is a *closed-form conditional model*, not a first-principles physical fine-structure prediction, because the UFRME action does not establish the specific trace weighting or charged U(1) kinetic normalization.

If the separately proposed Z=φ̂/(6R̂) is used, the missing bridge is:
φ̂/R̂ = [3/(2π)]·[125+156π²/125].
This identity has not been derived from the original scalar action. It must not be presented as an established lemma.

## 7. Independent numerical comparison

α_model⁻¹ = 137.3172662925595195563…
CODATA-2022 comparison α_exp⁻¹ = 137.035999177
signed Δα⁻¹ ≈ +0.28126711555951956
relative |Δ|/α_exp⁻¹ ≈ 0.205250530699%.
No measured α is used to construct 𝒵. The discrepancy is a model residual, **not** a demonstrated QED radiative dressing contribution.

**Residual budget, inferred from the comparator (not predicted).** CODATA 2022 quotes 137.035999177(21), so the discrepancy is 1.34 × 10⁷ standard uncertainties. Writing α⁻¹(δ)=125+2π²(1−Ωc)(1−δ) or α⁻¹(R)=125+2π²(1−Ωc)R³, the comparator requires δ⋆=0.02283518995845891 or R⋆=0.9923295851806383. Equivalently, each complement state must carry 0.1543076817564 instead of 2π²/125=0.1579136704174. These are targets for a derivation from the action, not parameters of the model. A guessed rational dressing δ=3/128 gives 137.0285803638, still 0.0074188 below the comparator. At R=1 any radius slider must read 137.317266293; the value 128.920707632 is 125+2π(1−Ωc), which drops a factor of π.

## 8. Quantum simulation

Embed Γ in a seven-qubit system register: Γ̃=Γ⊕I₃ on ℂ¹²⁸.
Add one ancilla qubit and D=√(I−Γ̃²). Define U=[[Γ̃,D],[D,−Γ̃]], a 256×256 unitary.
⟨0|U|0⟩=Γ̃. On the successful ancilla-0 branch, n iterations yield Γ̃ⁿx.
For initial states with Px ≠ 0, the conditional state converges to normalized Px, with success probability approaching ‖Px‖². For the seed-47 state used here (complex Gaussian, numpy default_rng(47)), ‖Px‖²=0.329700278729789. The certification bundle's coherence certificate starts from the real Gaussian seed-47 state, for which ‖Px‖²=0.2588326047691745. Each value is correct for its own state; over uniformly random unit states the mean is Tr P/125 = 47/125 in both cases, with laws Beta(47, 78) for complex states and Beta(23.5, 39) for real ones. An independent re-run supplied on 30 November 2026 reproduced 0.329700278729787 with residuals of the same order (recorded in validation_results.json).
This classical statevector simulation validates the recursive contraction, not the electromagnetic coupling. No physical quantum hardware is involved.

## 9. Executable evidence and status

- [Python full validator](validate.py)
- [Numerical validation ledger](validation_results.json)
- [Interactive research page](https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/alpha-omega-spectral/)
- [Formalism Atlas](https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/formalism-atlas/)
- [E47 certification](https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/e47-certification/)

**Proved:** interpolation identities and spectral rates; the two-sector form of 𝒵 and its functional calculus; the recursion limit 4πTr(Γⁿ𝒵) → 47; transcendence of α_model (by Lindemann); every implication of the variational route in §10, in Coq.
**Computed:** explicit 125×125 Casimir, numerical residuals, 256×256 quantum dilation, geometric candidate and CODATA residual; the residual budget δ⋆, R⋆ (inferred from the comparator).
**Conditional:** static Skyrmion model, Z operator definition, Maxwell normalization.
**Open:** derivation of the U(1) gauge coefficient from the parent UFRME action.

The original alpha demonstration that typed the CODATA value and printed agreement did not compute α; this project does not repeat that circular test.

## 10. Variational route (1 December 2026)

The radius in 𝒵 can be fixed by stationarity of the action instead of by the measured value. The chain is

δS = 0 → Rₛₖ → r₀ = (1 + w′(r₀))^(−1/2) → 𝒵(R̂₀) → α⁻¹.

**Skyrme sector.** With A = 3π²fπ²/2 = fπ²I₂/(8R) and B = 3π²/eₛ² = R·I₄/(2eₛ²), where I₂ and I₄ are the integrals of §4, the energy E(R) = AR + B/R satisfies E(R) − E(Rₛₖ) = A(R − Rₛₖ)²/R ≥ 0. So Rₛₖ = √(B/A) = √2/(eₛfπ) is the unique minimiser, and E′(R) = A − B/R².

**Backreaction.** Let the remaining sectors add a radial energy W(R). With r = R/Rₛₖ and w(r) = W(rRₛₖ)/(ARₛₖ), the normalised energy is ℰ(r) = r + 1/r + w(r) and ℰ′(r) = 1 − 1/r² + w′(r). A stationary point satisfies r₀²(1 + w′(r₀)) = 1, that is r₀ = (1 + w′(r₀))^(−1/2), a fixed-point equation unless w′ is constant. Two shapes are explicit. A tension W = λAR gives r₀ = (1 + λ)^(−1/2), the same as A → A(1 + λ). A self-energy W = −μB/R gives r₀ = √(1 − μ), the same as B → B(1 − μ).

**Coupling.** The radius family of the response operator is 𝒵(R̂) = [I + (2π²R̂³/125)Q]/(4π), with 1/(4π) multiplying both sectors, so 4πTr 𝒵(R̂) = 125 + 156π²R̂³/125. At the stationary point R̂ = R₀/ℓ₀ = r₀/χ, where χ = ℓ₀/Rₛₖ = eₛfπℓ₀/√2 compares the reference length with the Skyrme radius, and α⁻¹ = 125 + S(r₀/χ)³ with S = 156π²/125. Taking the reference length to be the Skyrme radius (χ = 1) gives α⁻¹ = 125 + S(1 + w′)^(−3/2). If the coupling carries the gradient energy (∝ R) or the geometric factor 1/(6R) instead of the volume (∝ R³), the exponent becomes k = 1 or k = −1, and α⁻¹ = 125 + S(1 + w′)^(−k/2).

**Uniqueness and sign.** For every k ≠ 0, α⁻¹ is strictly monotone in w′ and takes every value above 125 exactly once. For a target T > 125 put q = (T − 125)/S; the one backreaction that meets it is w′ = q^(−2/k) − 1. If 125 < T < 125 + S then 0 < q < 1, and w′ has the sign of k: compressive (w′ > 0) for a coupling that grows with the radius, expansive (w′ < 0) for one that shrinks with it. The measured value fixes only r₀/χ = q^(1/k); for every reference length some w′ meets it.

**At the CODATA 2022 value.** π > 3.135, from Machin's formula, gives 125 < 137.035999177 < 125 + S, so q = 0.97716481004154108931 lies in (0, 1). The targets below are inferred from the comparator, with w′⋆ certified by 40-digit interval arithmetic:

| k | The coupling carries | r⋆ | w′⋆ |
|---|---|---|---|
| 3 | volume, 2π²R³ | 0.992329585181 | +0.0155191580614252035906 |
| 1 | gradient energy, 12π²R | 0.977164810042 | +0.0472837446853288675125 |
| −1 | geometric factor, 1/(6R) | 1.023368821435 | −0.0451489340164789187195 |

For the volume reading with w ≡ 0, the same shift is eₛfπ raised by 0.7730%, or A raised by 1.5519% at fixed B, or B lowered by 1.5282% at fixed A.

**The simplest source of W(R).** In the Lagrangian as listed in the variational note, U appears only in ℒ_Skyrme. A massless scalar sourced by the baryon density, ℒ ⊃ −gψB⁰ with B⁰ = (1/2π²)(2R/(r² + R²))³ (total charge 1), gives W(R) = −(g²/2)∬B⁰(x)B⁰(y)/(4π|x − y|) = −5g²/(16π²R). The coefficient 5/(16π²) is exact (SymPy, confirmed by quadrature), so μ = 5g²eₛ²/(48π⁴). The volume reading needs μ = 1 − r⋆² = 0.0152819944, that is g·eₛ = 3.7802923. Scalar exchange is attractive for either sign of g, which is the direction the volume reading needs. This is an example of the missing coupling, not a term of the action as listed; a massive ψ changes the shape of W(R).

**Recursion.** For every R̂, 4πTr(Γⁿ𝒵(R̂)) = 47 + (1 + 2π²R̂³/125)Σ m_q g_qⁿ → 47. Through the eight-qubit dilation, R̂ = 0.9, 1 and 1.1 give 133.979287127, 137.317266293 and 141.394281435 at n = 0, and 47.000000000051, 47.000000000053 and 47.000000000056 at n = 220. The radius changes the starting coupling and never the attractor.

**Status of §10.**
- **Proved in Coq** ([AlphaVariational.v](AlphaVariational.v): 30 results, none admitted, standard real-number axioms only; [receipt](coqc_receipt.txt), regenerated by [coq_receipt.sh](coq_receipt.sh)). Every implication above; the CODATA bracket and the positive sign of the volume-reading backreaction; the recursion limit, from the Γ spectrum; the freedom of the U(1) normalisation.
- **Symbolic** (SymPy, [validate.py](validate.py)). Stationarity, the inverse map, the two explicit shapes and the self-energy coefficient.
- **Computed** (mpmath at 30 digits, with certified 40-digit interval enclosures). q, r⋆, w′⋆, the coupling shifts and g·eₛ.
- **Simulated** (8-qubit statevector). The radius family through Γ²²⁰.
- **Open.** The value of w′(r₀) from the action, which needs W(R) from a term coupling U to ψ, I or the metric; the exponent k; and the U(1) normalisation behind α⁻¹ = 4πTr 𝒵.

Results: key `variational_route` in [validation_results.json](validation_results.json).

## 11. Alpha as a sentence (31 December 2026)

**Lie algebra.** On V₂ take H = diag(4,2,0,−2,−4), F v_k = (k+1)v_{k+1}, E v_{k+1} = (4−k)v_k. Then [H,E]=2E, [H,F]=−2F, [E,F]=H, and C = H²/4 + H/2 + FE is an integer matrix on V₂⊗V₂⊗V₂. The seven traces Tr Cᵏ give the multiplicities, mean 18 and variance 144, so μ∓σ = 6 and 30.

**Volume.** V(x) = 2π(x − sin x cos x) has V′ = 4π sin²x, V(0)=0 and V(π)=2π². This is Vol(SU(2)) by class angle, so the geometric factor belongs to the same group as the carrier.

**Coupling.** 4πTr 𝒵 = Σᵢ⟨eᵢ,(I + (2π²/125)(I−P))eᵢ⟩ = 125 + 2π²(1−Ω꜀).

**Grammar.** ALPHA(Λ,e,π) := Σ_(i<125) ⟨eᵢ, eᵢ + (2π²/125)(eᵢ − Λeᵢ)⟩ has free symbols Λ : St→St, e : Ix→St, π : Num, and type Num. Coq proves that it is well formed (`ALPHA_well_formed`), has value 125 + 156π²/125 (`ALPHA_value`), and keeps that value under every renaming and every re-expression (`ALPHA_everywhere`, from `number_survives`).

**Status.** Proved: every step above. Defined: 𝒵 and the closure α⁻¹ = 4πTr 𝒵. Open: 𝒵, the radius power and w′ from the action.

Σ → Γ → Λ → Ψ → Ω꜀ → 𝒵 → α
