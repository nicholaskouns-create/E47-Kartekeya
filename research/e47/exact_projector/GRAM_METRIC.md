# E₄₇ · Exact Gram metric and orthonormalization obstruction

Nicholas Shane Kouns, DO · AIMS Research Institute · 2026-12-15

Addendum to the [exact polynomial projector](README.md). Retains the existing invariant carrier and projection, with no additional physical assumptions.

## Construction

F = ℚ(√6), ℋ = V₂⊗V₂⊗V₂, C = J², K = (C−6I)(C−30I), P = p(C).

For d=(d₁,d₂,d₃), dᵢ∈{0,1,2,3,4}, set b_d=∏ᵢ binom(4,dᵢ), D=diag(1/√b_d), W=DᵀD. Every b_d is a product of 1,4,6, so D and D⁻¹ belong to F. With A⁺|d⟩=d|d−1⟩ and A⁻|d⟩=(4−d)|d+1⟩, C′=D⁻¹CD=J_z(J_z+I)+A⁻_t A⁺_t is integral. P′=p(C′) is rational and W-self-adjoint.

In each total weight m=6−Σdᵢ, select the independent columns of P′ at its rational RREF pivot indices, in lexicographic order of d. Write their assembled matrix as B′ and B=DB′. The exact Gram matrix G=BᵀB=B′ᵀWB′ is rational and positive definite. The executed script checks the projector identities and the Bézout identity, and independently verifies the Gram reconstruction in every weight block.

## Exact receipt

| Weight m | Rank | det G_m |
|---:|---:|---:|
| -6 | 0 | 1 |
| -5 | 2 | 1/48 |
| -4 | 2 | 1/1200 |
| -3 | 2 | 1/10800 |
| -2 | 7 | 1/409677004800 |
| -1 | 7 | 1/728314675200 |
| 0 | 7 | 1/2141245145088 |
| 1 | 7 | 1/1427496763392 |
| 2 | 7 | 1/409677004800 |
| 3 | 2 | 1/10800 |
| 4 | 2 | 1/1200 |
| 5 | 2 | 1/48 |
| 6 | 0 | 1 |

rank B=47. For this explicit basis det G=2⁻¹¹⁵·3⁻³⁵·5⁻¹⁴·7⁻¹⁹. Its rational square class is [42]; equivalently det G=42r² with r∈ℚ×. Determinants for different bases can differ by a square factor in F. This receipt fixes the basis convention rather than treating the magnitude of det G as intrinsic.

## Obstruction

Suppose U∈F^(125×47), UᵀU=I and UUᵀ=P. Then B=US for invertible S∈GL₄₇(F), so G=SᵀS and det G=(det S)². But 42 is not a square in F: (a+b√6)²=42 with a,b∈ℚ forces ab=0, hence a²=42 or b²=7, both impossible. Contradiction.

∄ U∈ℚ(√6)^(125×47): UᵀU=I₄₇ ∧ UUᵀ=P.

The conclusion is independent of the denominator bound 630 for P. Any real field extension of F admitting such U must contain √42 and therefore √7. This is a necessary condition, not a proof of sufficiency of F(√7).

## Exact alternative

P=B G⁻¹ Bᵀ, B⁺=G⁻¹Bᵀ, B⁺B=I₄₇.

In rational weight coordinates, P′=B′G⁻¹B′ᵀW. Encoding B′m and decoding G⁻¹B′ᵀW preserve exact rational arithmetic. The induced metric on protected coordinates is G, not I. Γ⋆ B=B and Γ⋆=I−K²/99144. The existing invariant and optimal fixed-step contraction are unchanged.

## Evidence and reproduction

[validate_gram.py](validate_gram.py) and [gram_receipt.json](gram_receipt.json) are the exact executed program and receipt. Run with Python 3 and SymPy: `python validate_gram.py`. No floating-point decisions. SHA-256 of script: e8084822daf27fd419a200d222465210f7a836688e723f6137c20fcaf9e7bcbc. Receipt: 0eca18375726336e3ec185089f0d0bc309ff472630e20ad724fde142708e6f57.

The determinant obstruction is an analytic deduction from the exact rational certificate. No new Lean/Coq compilation or hardware test is asserted. Existing [Coq concrete kernel certificate](https://github.com/nicholaskouns-create/Identity/actions/runs/44995508705), [Lean concrete matrix certificate](https://github.com/nicholaskouns-create/Identity/actions/runs/40100538743) (native_decide trust), [paired scalar selector](https://github.com/nicholaskouns-create/Identity/actions/runs/45885474642), and [eight-qubit gate synthesis](https://github.com/nicholaskouns-create/E47-Kartekeya/actions/runs/46739663494) concern their respective original scopes, not this new obstruction.

[Existing projector exhibit](https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/e47-exact-projector/#gram-metric) · [Identity universal invariant](https://nicholaskouns-create.github.io/Identity/leri/universal-invariant/).

Ω꜀ = 47/125 ∎
