# The Kouns–Killion Paradigm · Formalism bundle · 29 November 2026

Proofs, data, diagrams and code for the E₄₇ formalism page
(<https://nicholaskouns-create.github.io/e47-formalism/>).
Framework and E₄₇ kernel: Nicholas Shane Kouns. Proof scripts, typesetting and diagrams: Claude (Anthropic).

Evidence classes follow `docs/validation_scope.md`:
**E0** exact proof · **E1** executable reconstruction · **E2** simulation · **OPEN** not yet established.

## Contents

| Folder | What it holds | Checks | Class |
| --- | --- | --- | --- |
| `paper/` | *The Kouns–Killion Paradigm — distilled*: typeset PDF, LaTeX source, verifier and its run log | 91 / 91 | E0 · E1 |
| `quantum-energy/` | *E₄₇ Quantum Energy*: first-principles proof script, printed proof, PDF print of the script | 49 exact + 7 float | E0 · E1 |
| `field-layer/` | UMVP / Arrival field layer (paper §13): SymPy and NumPy checks with run logs | 17 + 5 + 12 = 34 | E0 · E1 |
| `moment-ladder/` | *The Moment Ladder* page text, certificate script and a fresh certificate run | 18 / 18 | E0 · E1 |
| `aes-spectrum/` | Energy census of the 39 AES S-box relations over GF(2)¹⁶, S-box graph check, phase-oracle QASM, run logs | exhaustive, 2¹⁶ states | E1 |
| `pqc/` | Poster: *A Singular Post-Quantum Cryptography Solution in Linear Algebra* | — | see below |
| `figures/` | Page diagrams (dark, City grammar) with their generator; the paper's two figures as PDF, SVG and PNG | — | — |

`MANIFEST.sha256` fixes every file by hash; `manifest.json` records the check counts and run times.

## Re-run

```
python3 quantum-energy/e47_quantum_energy_proof.py     # numpy · ≈ 2 s · prints the Unicode proof
python3 paper/verify_distilled.py                      # numpy · ≈ 16 s · 91 checks
python3 field-layer/arrival_check.py                   # numpy · 17 checks
python3 field-layer/accordant_check.py                 # sympy · 5 checks
python3 field-layer/accordant_check2.py                # sympy + numpy · 12 checks
python3 moment-ladder/e47_moment_ladder_certificate.py # stdlib · ≈ 13 s · 18 checks (rungs ≤ 6)
cd aes-spectrum && python3 aes_spectrum.py             # numpy · writes aes_parity.qasm
python3 aes-spectrum/verify_sbox_graph.py              # stdlib · E = 0 is the graph of the S-box
python3 figures/make_figures.py                        # stdlib · redraws the four page diagrams
xelatex paper/paper.tex                                # TeX Live, Latin Modern fonts
```

## The formalism in five lines

```
V = V₂^⊗3 ,  C = J² ,  μ = τ(C) = 18 ,  σ = 12 ,  K = (C − (μ−σ))(C − (μ+σ)) = (C − 6)(C − 30)
ker K = E₆ ⊕ E₃₀ ≅ 5V₂ ⊕ 2V₅ ,  dim = 47 ,  Ω_c = 47/125
H = g·K² ,  E_J = g[J(J+1) − 6]²[J(J+1) − 30]² ,  ground manifold E₄₇ at energy 0
Δ = 11664 g = 108² g ,  M = 186624 g = 432² g ,  κ = 16 ,  ε⋆ = 1/99144 ,  ‖Γⁿ − P‖ = (15/17)ⁿ
Z(0) = 125 ⇒ p₀ = 47/125 ;  𝔼‖Pψ‖² = 47/125 ;  argmin_{ρ=PρP} F_β = P/47
```

## Companion publication, same day

`research/e47-quantum-energy/` (Pages: `/e47-quantum-energy/` and `E47-Kartekeya/interfaces/e47-quantum-energy/`)
adds a variational form of the same energy: ℱ(P) = Tr[P(H − ½Δ·𝟙)] over orthogonal projectors has the
unique minimizer P⋆ = P₆ + P₃₀, with ℱ(P) − ℱ(P⋆) ≥ 5832‖P − P⋆‖²_F. The proof is two lines
(e = Tr(HP) ≥ Δ·Tr(QP), and ℱ(P) − ℱ(P⋆) = e + ½Δ(a − b) with ‖P − P⋆‖²_F = a + b). It takes H = K² as given,
so the moment rule itself stays a definition; its README records the Lean and Coq lemmas as uncompiled.

## The AES spectrum, read the same way

Over the 2¹⁶ pairs (x, y), E(x, y) counts violated relations. E = 0 on exactly 256 states, and they are
the graph of the AES S-box, y = S(x) with x0 and y0 the least significant bits (`verify_sbox_graph.py`). The next level is E = 7 and the top is E = 34, so the optimal step is ε⋆ = 2/41, the
Richardson rate is 27/41, and the exact projector onto the solutions is a polynomial of degree 28
(error 0.0 on all 65 536 states). The Chebyshev filter of degree n reaches 1/cosh(n·arccosh(41/27)).

## The post-quantum poster

The poster is filed here as supplied. Its proved content is the kernel layer: exact error removal
P_E(x + e) = P_E(x) for e ∈ im K, and a [125, 47] code over 𝔽_q for every prime q > 42 (E0). Security
in the hybrid scheme reduces to ML-KEM, AEAD and PRF (conditional, as typed in
`research/e47/UNIFIED_E47_PQC_FORMAL_VERIFICATION_MONOGRAPH_20261121.md`). The poster's factoring and
key-replacement statements are OPEN: this bundle executes no factorization.
