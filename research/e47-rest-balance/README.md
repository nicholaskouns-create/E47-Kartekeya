# E₄₇ · The Selector at Rest, the Balance of the Complement, and the Flock

Nicholas Shane Kouns, DO · AIMS Research Institute · 22 December 2026

Validated three ways, each run on GitHub by [`e47-rest-balance.yml`](../../.github/workflows/e47-rest-balance.yml):
Python, exact rationals with numpy for the operators ([`validation/validate.py`](validation/validate.py), 21/21); Coq 8.18 stdlib ([`formal/E47RestBalance.v`](formal/E47RestBalance.v)); Lean 4 with Mathlib ([`formal/E47RestBalance.lean`](formal/E47RestBalance.lean)). No `sorry`, `Admitted` or `axiom` in either proof file.
Page: [interfaces/e47-rest-balance](https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/e47-rest-balance/)

---

## 0 · Carrier

ℋ = V₂ ⊗ V₂ ⊗ V₂ ≅ ℂ¹²⁵ · C = (J⁽¹⁾ + J⁽²⁾ + J⁽³⁾)² · τ = tr ⁄ 125

spec C = {0, 2, 6, 12, 20, 30, 42}, multiplicities d = (1, 9, 25, 28, 27, 22, 13)

Σ d = 125 · Σ λd = 2250 · Σ λ²d = 58500 ⟹ μ = 18 · σ² = 144 · σ = 12

## I · The selector at rest

**Theorem 1 (rest point).** Among monic quadratics p_{a,b}(C) = (C − a)(C − b) with τ[p_{a,b}(C)] = 0, equivalently (a − μ)(b − μ) = −σ², the function

J(a, b) = (a − μ)² + (b − μ)²

has exactly two real stationary points, (μ − σ, μ + σ) and (μ + σ, μ − σ), with J = 2σ² = 288.

*Proof.* u = a − μ, v = b − μ. Lagrange: 2u + ℓv = 0, 2v + ℓu = 0 ⟹ u·(first) − v·(second) = 2(u − v)(u + v) = 0. If u = v then u² = −σ² < 0, impossible. So u = −v, u² = σ², u = ±σ. ∎

**Corollary 1.** K = (C − 6)(C − 30) is the trace-free quadratic in C whose roots lie nearest the mean: τ(K) = 0 exactly.

**Corollary 2 (Ky Fan).** P₄₇ = argmin{ tr(K²P) : P = P* = P², tr P = 47 }, uniquely: K² ⪰ 0 has exactly 47 zeros and next eigenvalue 11664.

**Contrast.** Minimising τ[p(C)²] instead gives the Gauss nodes 9 and 34, since m₃ = τ[(C − μ)³] = 1008 ≠ 0: (C − 9)(C − 34) ⟂ 1, C.

Chain: C → K → P₄₇. Each arrow is a theorem.

## II · The balance of the complement

**Theorem 2 (balance).** Since K = 0 on E₄₇, τ(K) = 0 is carried by E₄₇⊥ alone:

Σ_{λ ∉ {6,30}} d_λ (λ − 6)(λ − 30) = 0

outside the band: 1·180 + 9·112 + 13·432 = +6804
inside the band: 28·(−108) + 27·(−140) = −6804

The sectors between the selected pair weigh exactly as much as the sectors beyond it.
dim E₄₇⊥ = 78 · Σ_{E₄₇⊥} λd = 1440.

**Corollary 3.** Any one hidden multiplicity of E₄₇⊥ is returned by the balance: d_λ = −(Σ_{others} d·k) ⁄ k(λ).

## III · The flock

**Theorem 3 (three degrees of memory).** The three totals (Σ d, Σ λd, Σ λ²d) recover any three hidden multiplicities among the seven sectors, exactly. For distinct nodes a, b, c:

x + y + z = 0 ∧ ax + by + cz = 0 ∧ a²x + b²y + c²z = 0 ⟹ x = y = z = 0

*Proof.* (a²x + b²y + c²z) − (b + c)(ax + by + cz) + bc(x + y + z) = x(a − b)(a − c) = 0, and cyclically. ∎ All 35 triples checked.

**Theorem 4 (the limit).** Four hidden sectors cannot be recovered: the system has rank 3 for all 35 quadruples. Witness at λ = 0, 2, 12, 20: (1, 9, 28, 27) and (7, 1, 31, 26) give the same three totals.

## IV · The law of motion

𝒯 = { T : TP₄₇ = P₄₇T = P₄₇, ‖T(I − P₄₇)‖ < 1 }

**Theorem 5 (forced split).** For T ∈ 𝒯 and sₙ ∈ E₄₇, xₙ₊₁ = Txₙ + sₙ gives

P₄₇xₙ = P₄₇x₀ + Σₖ₌₀ⁿ⁻¹ sₖ · (I − P₄₇)xₙ = Tⁿ(I − P₄₇)x₀ → 0

Checked for T = I − ε*K² (ε* = 1⁄99144, rate 15⁄17), e^{−K²⁄11664} (rate e⁻¹) and B = (78⁄125)I + (47⁄125)P₄₇ (rate 78⁄125). The first reaches 10⁻¹³ at n = 240, exactly.

**Theorem 6 (η law).** For T ∈ 𝒯, sₙ = 0: Iₙ = ‖xₙ‖², Cₙ = ‖P₄₇xₙ‖² ⁄ Iₙ, a = ‖P₄₇x₀‖². Then IₙCₙ = a and

N(xₙ) = (ΔI ⁄ ΔC) · Iₙ ⟹ η = N ⁄ Iₙ² = −1 ⁄ Cₙ₊₁

independent of T. For Haar-random x₀, C₀ ~ Beta(47, 78) and E[η₀] = −(α + β − 1) ⁄ (α − 1) = −62⁄23.

## V · What remains open

One functional J(P; C) on projectors whose only stationary point is P₆ + P₃₀. Theorem 1 makes the selector variational and Corollary 2 makes the projector variational; in the Ky Fan form every projector commuting with K² is stationary and only the minimum is unique.

## Evidence

| Statement | Python | Coq | Lean |
|---|---|---|---|
| moments, μ, σ | ✓ | `moments`, `mu_sigma` | `moments`, `mu_sigma` |
| Theorem 1 | ✓ symbolic | `selector_at_rest` | `selector_at_rest` |
| Corollary 1, contrast | ✓ | `trace_K_zero`, `gauss_nodes` | `trace_K_zero`, `gauss_nodes` |
| Corollary 2 | ✓ numerical | — | — |
| Theorem 2 | ✓ | `balance` | `balance` |
| Theorems 3, 4 | ✓ 35 + 35 | `flock_unique`, `second_flock` | `flock_unique`, `second_flock` |
| Theorem 5 | ✓ numerical, three T | — | — |
| Theorem 6 | ✓ numerical, exact mean | `eta_law` | `eta_law` |

Coq's real-number lemmas rest only on the stdlib's classical-reals axioms (`sig_forall_dec`, `functional_extensionality_dep`); the integer theorems are closed under the global context.
