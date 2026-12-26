# Count the Rest

Nicholas Shane Kouns, DO · AIMS Research Institute · 25 December 2026

Validated in Python ([`validation/validate.py`](validation/validate.py), 9/9; [receipt](validation/results.json)).
Page: [interfaces/count-the-rest](https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/count-the-rest/)

---

## The rule

Whole = Selected + Rest. For a check A, Selected = ker A, and dim(Whole) = dim(ker A) + rank A. Since A vanishes on what is selected, A(selected + rest) = A(rest): the check reads the rest and nothing else.

| System | Whole | Selected = ker A | Rest | Check A |
|---|---:|---:|---:|---|
| Two wires | 2 | 1, the difference | 1, the shared hum | I + S, S swaps the wires |
| Memory, Hamming (7,4) | 7 bits | 4 | 3 | H over F₂ |
| Socorro | 2 | 1, vertical | 1, horizontal | I − R, R = diag(−1, 1) |
| E₄₇ | 125 | 47 | 78 | K = (C − 6I)(C − 30I) |

The wire swap is the Socorro reflection turned 45° clockwise: S = W R Wᵀ with W the rotation by −45°.

## Two wires

x₁ = h + s⁄2, x₂ = h − s⁄2. Then x₁ − x₂ = s for every hum h.

## Memory

Column i of H is i in binary. A single break at position i gives H(c + eᵢ) = Heᵢ = i. All 16 × 7 = 112 single breaks are located and healed.

## Lineage

R. W. Hamming, Error detecting and error correcting codes, *Bell System Technical Journal* 29(2) (1950), 147–160.
B. B. Winter and J. G. Webster, Driven-right-leg circuit design, *IEEE Transactions on Biomedical Engineering* BME-30(1) (1983), 62–66.
