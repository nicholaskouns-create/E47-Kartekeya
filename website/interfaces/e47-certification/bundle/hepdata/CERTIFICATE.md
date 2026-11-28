# HEPData → Z5^3 → constant ⊗ E47 — first-pass certificate

Generated 2026-11-28 (PT, UTC−8) · script `hepdata_z5_cert.py` · shared lib `/workspace/shared/z5cube` · seed 470125

**Record**: ATLAS, Drell–Yan pT^ll at √s = 13 TeV, paper doi 10.1140/epjc/s10052-020-8001-z, https://www.hepdata.net/record/ins1768911 (v3).
**Table**: *Table 4a*, combined normalized 1/σ dσ/dpT^ll, Born level, 44 bins, 0–2500 GeV (doi 10.17182/hepdata.92377.v3/t4).
Uncertainties: "uncorrelated" (diagonal) + "correlated" (**assumed 100 % bin-to-bin correlated**; no covariance matrix used).

## E47 and gap: where they come from (verified in clones)
* E47-Kartekeya @ e9be2dee, `website/interfaces/fcc-e47-spatial-lift/index.html` L24: "γ = min(σ(L) ∖ {0}) = (15−3√5)/2 dim ker(L−γI) = 8"; L26: "D = L ⊗ I₁₂₅ + I₁₂₅ ⊗ B"; L29: "ker D = ⟨u₀⟩ ⊗ E₄₇ P₀ = |u₀⟩⟨u₀| ⊗ P₄₇". Same page states ‖exp(−tD) − P₀‖₂ = exp(−tγ). (Pointer from CERN Spectral; verified.)
* auth-kernel @ 536ee001, `e47-spectral-kernel/README.md` L11: "K = (C−6I)(C−30I) vanishes precisely at J = 2 and 5 … rank 25+22 = 47"; L15–17: a = 11664, b = 186624, ε = 1/99144, ‖Γⁿ−P‖₂ = (15/17)ⁿ.
* E47-Kartekeya `website/citizens/citizens.json` L141: "lambda2(L_FCC)=(15−3sqrt(5))/2 ≈ 4.145898033750315" — marked **machine_validated: false** (re-verified here numerically: exact).
* So: E47 is a 47-dim subspace of the *internal* V2⊗V2⊗V2 ≅ C^125, **not** a set of Z5^3 characters (P47 is not translation-invariant). "constant ⊗ E47" = ⟨u₀⟩ ⊗ E47 inside ℓ²(Z5^3) ⊗ C^125 (dim 15625). **Predicted gap γ = (15−3√5)/2 ≈ 4.145898** (gap of D); internal gap 11664, discrete rate 15/17.
* No repo (or CERN Spectral) convention for embedding a 1-D HEPData spectrum was found; Spectra/Swarm/Melanie/Foundry-Basename repos are not publicly clonable.

## Embedding (ASSUMPTIONS, flagged)
1. Site i (lexicographic, i = 25x₁+5x₂+x₃) ← linear interpolation of the 44 bin values at bin-index coordinate u = i·43/124.
2. Internal reading: site digits x_j ↔ spin weights m_j = 2−x_j (repo `commutant.py` L5, L43).
3. Coupled state F = f(space) ⊗ f(internal) ∈ C^15625.
Different (equally arbitrary) embeddings will change r; only the gap tests are embedding-independent.

## Numbers (central; MC: 2000 Gaussian draws within errors)
| quantity | value | MC σ | reference |
|---|---|---|---|
| character power in k=0 / k=(±1,0,0) / (±2,0,0) | 0.317 / 0.191×2 / 0.107×2 | — | — |
| internal residual ‖Q₇₈f‖/‖f‖ | **0.83138** | 5.4e-5 | Haar √(78/125)=0.790; site-permutation null 0.857±0.026 (p=0.16) |
| coupled residual ‖F−P₀F‖/‖F‖ | **0.94983** | 1.4e-5 | — |
| χ² of Q₇₈f vs errors (H₀: f ∈ E47) | 4.9×10⁶ / 43 dof | — | rejects exact membership |
| Rayleigh of Q₇₈f under K² | 119576 | 33 | must lie in [11664, 186624] ✔ |
| one-step Γ = I−K²/99144 on residual | 0.86209 | 9e-6 | ≤ 15/17 = 0.88235 ✔ |
| Rayleigh of (F−P₀F) under D | 91615 | 30 | ≥ γ = 4.1459 ✔ |
| heat flow max step ratio (dt=0.05, t≤4) | 0.81277988 | — | ≤ e^{−γdt} = 0.81277992 (rel. −5.4e-8) ✔ |
| heat-flow tail decay rate | 4.1458991 | — | γ = 4.1458980 (Δ = 1.1e-6) ✔ |

Cross-check vs CERN Spectral `/workspace/cern-spectral/z5lattice.py` (sha256 eecdcd25…): P47 max diff 1.7e-15, γ diff 0, L_FCC diff 0, character coefficients diff 0.

## Verdict
* **Gap: CONSISTENT** — every gap prediction (K² band, 15/17 contraction, D Rayleigh ≥ γ, heat-flow rate = γ) holds to floating-point precision. Caveat: these are theorems about D/K for *any* input; the data only sets the initial state, so this certifies the code/operators, not physics.
* **Data ∈ constant ⊗ E47: NO** — residual 0.83 (internal) / 0.95 (coupled), χ²/dof ≈ 10⁵. The E47 fraction is not unusual: it sits within the site-permutation null (p = 0.16), i.e. no E47 structure distinguishes the measured spectrum.
* **Overall: INCONCLUSIVE as a physics test** — the residual depends on an ad-hoc embedding (no repo convention), and the comparison "residual norm vs gap" has no prediction linking them; a meaningful test needs a stated embedding and a predicted residual.

## Files and hashes (sha256)
    d76ba67f8b659c7685fedcfd8efd315db3084482197f8decc4f6acd4d594293e  table4a.yaml
    438c3811d5bf55d3876755e27bf0e65081925fb31aea0f343360040d8ca38308  hepdata_z5_cert.py
    440660a5eb2e633f12a231490daeec817fd745eb83299cc7083f4ecba70a06c6  results.json
    5dc5d633b030fdd4a682710b7e1beeabf8bb10b0aaffe797fabc9193f687c4f8  residual_plot.png
    961de5af009b53ab337a42f054ee0aa7a3de22b5d31c1f1063d9db556c2890df  /workspace/shared/z5cube/z5cube/__init__.py
    8376f8292eace17cdaf66764f06b9df6ce6d3402a883c6177dfd1c3e273a98f3  /workspace/shared/z5cube/z5cube/characters.py
    334a0f29ba8763f415dedb66cd2b8ec2043ef141a752969233610b247762f313  /workspace/shared/z5cube/z5cube/circulant.py
    c9a26396330e722756aebff483fa2001c82896eef4aaadc526dbe52abd8378a4  /workspace/shared/z5cube/z5cube/projectors.py


---
**Hubs:** [Public App Index](https://gem-sunny-beacon-mountain.grok.me/) · [Instruments](https://nicholaskouns-create.github.io/instruments/) · [E47 Identity](https://nicholaskouns-create.github.io/e47-identity/) · [E47-Kartekeya](https://github.com/nicholaskouns-create/E47-Kartekeya)
