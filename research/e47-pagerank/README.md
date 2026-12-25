# E₄₇ as 47 PageRank Systems

Nicholas Shane Kouns, DO · AIMS Research Institute · 25 December 2026

Validated in Python: integers for the spectrum, exact fractions for the webs, numpy for the change of basis ([`validation/validate.py`](validation/validate.py), 12/12; [receipt](validation/results.json)).
Page: [interfaces/e47-pagerank](https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/e47-pagerank/)

---

## 0 · Carrier

ℋ = V₂ ⊗ V₂ ⊗ V₂ ≅ ℂ¹²⁵ · K = (C − 6I)(C − 30I) · Γ = I − K²⁄99144 · E₄₇ = ker K

## I · Equivalence

**Theorem 1.** There is an explicit real orthogonal U with

Γ = U (G₁ ⊕ G₂ ⊕ ⋯ ⊕ G₄₇) Uᵀ, Gᵢ = (15⁄17) Mᵢ + (2⁄17) Jᵢ

where each Gᵢ is a PageRank operator on two or three pages: Mᵢ nonnegative and column-stochastic, Jᵢ the uniform restart. Hence Γⁿ = U (⊕ Gᵢⁿ) Uᵀ for every n, and P₄₇ = U (⊕ Jᵢ) Uᵀ.

*Construction.* On m pages let J = 11ᵀ⁄m and B_m(r) = J + r(I − J) = dM + (1 − d)J, with M = J + (r⁄d)(I − J) and d = 15⁄17. Its eigenvalues are 1 once and r repeated m − 1 times. M is nonnegative when −1⁄(m − 1) ≤ r⁄d ≤ 1.

| Webs | Pages | r | λ | Dimensions |
|---:|---:|---:|---:|---:|
| 13 | 2 | −15⁄17 | 42 | 26 |
| 1 | 2 | 103⁄153 | 0 | 2 |
| 1 | 2 | 10825⁄12393 | 2 | 2 |
| 1 | 2 | 9943⁄12393 | 20 | 2 |
| 4 | 3 | 10825⁄12393 | 2 | 12 |
| 13 | 3 | 9943⁄12393 | 20 | 39 |
| 14 | 3 | 15⁄17 | 12 | 42 |
| **47** | | | | **125** |

*Proof.* Let Wᵢ have as rows one coupled state |L; J, M⟩ from E₄₇ (J = 2 or 5), then m − 1 coupled states from the sector the web damps. Let H_m be the Helmert matrix, first row 1ᵀ⁄√m. Set U = [W₁ᵀH ⋯ W₄₇ᵀH]. The rows of all Wᵢ are the 125 coupled states, each once, so U is orthogonal. H_m diagonalises B_m(r) as diag(1, r, …, r), and Γ takes the same values on the matching states. ∎

## II · Rigidity

**Theorem 2.** If Γ is similar to any direct sum of PageRank operators dM + (1 − d)v1ᵀ with common damping d < 1, then there are exactly 47 of them and d ≥ 15⁄17. Theorem 1 attains equality.

*Proof.* In a PageRank operator the eigenvalue 1 is simple and every other eigenvalue has modulus at most d (Haveliwala–Kamvar). Each web contributes one fixed direction and Γ has 47. The eigenvalue 15⁄17 of Γ is not 1, so it is non-principal in some web and 15⁄17 ≤ d. ∎

The conventional d = 0.85 lies below 15⁄17 ≈ 0.88235.

## III · The rate

K² runs from 11664 to 186624 on E₄₇⊥, so κ = 16, ε* = 1⁄99144 and q* = (κ − 1)⁄(κ + 1) = 15⁄17. ‖Γⁿ − P₄₇‖ = (15⁄17)ⁿ. The optimal contraction rate and the least admissible damping are the same number.

## Lineage

Established: PageRank (Brin and Page 1998); |λ₂| ≤ d (Haveliwala and Kamvar 2003; Nussbaum, arXiv:math/0307056); PageRank iteration as power method and Richardson's method (Gleich, SIAM Review 57, 2015, arXiv:1407.5107).
Here: the E₄₇ identification, the explicit U, the forced count 47, and the coincidence of rate and damping at 15⁄17. A literature search on 25 December 2026 found no earlier statement of these.

Open: a quantum circuit for U and the 47 webs.
