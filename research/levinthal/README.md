# ℛ for real protein structures

22 December 2026 · extends [Levinthal’s Paradox: Recursive Spectral Contraction](../levinthal-recursive-contraction.md) and the [visualizer](https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/levinthal/)

ℛ = λmax/λmin⁺ sets the contraction depth. Here it is bounded for every contact network and measured on real structures.

## Theorem: contact networks never have exponential spread

Let L be the graph Laplacian of a protein's residue contacts, with every consecutive pair in contact and no residue in contact with more than d others. Then

**ℛ ≤ d·N²/2.**

*Proof.* Contacts beyond the backbone only add positive terms, so L ⪰ L_path and λmin⁺ ≥ 4 sin²(π/2N) ≥ 4/N². For any graph λmax ≤ 2d. Divide. ∎

Residues have a minimum separation, so d is bounded by packing and does not grow with N. The depth D(δ) is then at most of order N² ln(1/δ), while the number of conformations grows as bᴺ.

## Measured: 16 distinct proteins, 46 to 597 residues

Cα contacts within 7.3 Å, one chain per protein ([data](contact_network_spread.json), [script](contact_network_spread.py)).

- **ℛ ≈ 0.41·N^1.05**, exponent ± 0.13 (standard error), R² = 0.82. Values run from 20 to 682.
- Every nonzero eigenvalue is distinct in all 16. The sectors that let E₄₇ finish in five steps have no counterpart here.
- So the exact schedule needs N − 1 steps, and Chebyshev is faster in all 16: 44 against 75 for ubiquitin, 119 against 596 for ACE2, at 10⁻⁶. For E₄₇ it is the reverse, 5 against 29.

## Measured: every atom, real force field

amber14 with implicit solvent, Hessian at the relaxed structure ([data](all_atom_spread.json), [script](all_atom_spread.py)).

| structure | residues | atoms | ℛ | distinct | fixed step | Chebyshev | conjugate gradient |
|---|---|---|---|---|---|---|---|
| ubiquitin 23–34, helix | 12 | 206 | 120,442 | 612 of 612 | 831,983 | 2,518 | 1,392 |
| ubiquitin 1–17, hairpin | 17 | 287 | 183,534 | 855 of 855 | 1,267,810 | 3,108 | 1,755 |
| crambin, whole protein | 46 | 642 | 184,971 | 1,920 of 1,920 | 1,277,732 | 3,120 | 2,070 |

All three have six rigid-body zero modes and no negative eigenvalue. Bond stiffness fixes λmax near 1.5 million, so ℛ is large but barely changes between 17 and 46 residues. Three structures do not make a scaling law. A repeat minimisation of the helix gave ℛ = 118,950, so read these to about 1%.

## What this does and does not settle

| statement | status |
|---|---|
| ℛ ≤ d·N²/2 for contact networks | proved |
| the fit, the distinct counts, the depths | computed |
| fold depth from an unfolded start | untested: all of this is relaxation near a known native structure |
| ℛ of folding rate matrices (Markov state models) | untested |

Structures come from the ProDy 2.6.1 and Biopython 1.89 test data; the source file is listed for each chain. The bound's backbone condition fails for three chains with missing residues (1R19, 2NWL, 2XHE); they are in the fit. Leaving out the amyloid-fibril chain 2BEG and repeat entries moved the exponent from a first estimate of 0.87 to 1.05.
