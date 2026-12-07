# GridBounds — formal layer for the grid-stability bounds (core Lean 4 + Coq)

Source: `/workspace/grid-stability/source/grid_bounds.pdf` (5 pages,
"𝓟 — ∀ 𝓘₁,…,𝓘₈ : 𝓗ᵢ ⇒ 𝓘ᵢ"). Read with `pdftotext`; several subscript glyphs are
missing from the PDF's embedded fonts (rendered as boxes), so the subscripts
"max", "loss", "crit", "clear", "acc", "eff", "min", "sync", "virt" are read from
the surviving subscript letters (e.g. "□ax" = max, "c□ear" = clear, "e□□" = eff).

## Files
| file | what |
|---|---|
| `GridBounds.lean` | Lean 4.36.0 core only (`import Init`), scalars = core `Rat` |
| `GridBounds.v` | Coq 8.20.1 stdlib only (`Reals`, `Lra`, `Psatz`, `SeqProp`, `Rfunctions`, `List`), scalars = classical reals `R` |
| `build_lean.log`, `build_coq.log` | compiler version, full output incl. axiom receipts, and a grep for sorry/admit (0 matches) |
| `SHA256SUMS` | hashes of the files above |

Style follows `FlowCore.lean` (core-only) and `FlowBounds.v` (stdlib Reals) of the
FlowBounds pack. `FlowBounds.lean` itself imports Mathlib, so it was not copied;
its lemmas 6/6′ are re-proved over `Rat` here as `lemma6` / `lemma6prime`.

## Bound → theorem map

| PDF item | PDF statement (hypotheses ⇒ conclusion) | Lean (`GridBounds.lean`) | Coq (`GridBounds.v`) | status |
|---|---|---|---|---|
| ① RoCoF | H>0, f₀>0, \|ΔP\|≤ΔP_max, 2H·ḟ=f₀·ΔP ⇒ \|ḟ\|≤f₀·ΔP_max/(2H) | `rocof` | `rocof` | proved (ḟ is a scalar; no derivative) |
| ② Δf∞ | K>0, −K·Δf∞=ΔP_loss, ΔP_loss<K·Δf_crit ⇒ Δf∞>−Δf_crit | `steady_state` | `steady_state` | proved |
| ② caveat | Δf∞>−Δf_crit ⇏ inf_t Δf(t)>−Δf_crit | `steady_state_not_nadir` (discrete witness df=(−2,0,0,…)→0>−1) | `steady_state_not_nadir` | proved (discrete-time witness) |
| ③ E_kin | M≥0, \|ω\|≤ω_max ⇒ 0≤½Mω²≤½Mω_max² | `sq_le_sq_of_abs_le`, `kinetic` | `kinetic` | proved |
| ④ ΔV≤0 step | V_{k+1}−V_k=−Dω_k²+r_k, r_k≤Dω_k² ⇒ V_{k+1}≤V_k | `lyapunov_step` | `lyapunov_step` | proved |
| ④ chain | ∀k V_k≥0 ⇒ V₀≥V₁≥⋯≥Vₙ≥0 | `antitone_of_succ_le`, `le_of_antitone_succ`, `lyapunov_chain` | `antitone_le`, `lyapunov_chain` | proved |
| ④ limit | ⇒ ∃V∞≥0 lim Vₙ=V∞ | `lyapunov_limit_bounds` (antitone, ≥0, and any ε–N limit L satisfies 0≤L≤Vₙ ∀n) | `lyapunov_limit` (existence via `SeqProp.decreasing_cv`) | Lean: algebraic surrogate only (Rat not complete); Coq: proved |
| ⑤ t_clear→Δω | H>0, f₀≥0, P_acc≥0, t_clear≤t_crit, 2H·Δω=f₀P_acc t_clear, f₀P_acc t_crit≤2H·Δω_crit ⇒ Δω≤Δω_crit | `clearing` | `clearing` | proved |
| ⑥ N−1 | D>0, \|L\|≤D, F_out≥0, F_pre+F_out≤F_max, D·F_post=D·F_pre+L·F_out ⇒ F_post≤F_max | `ratio_bound`, `lemma6`, `n1_flow` | `ratio_bound`, `lemma6`, `n1_flow` | proved |
| ⑥′ | D>0, \|L\|≤D, \|F_pre\|+\|F_out\|≤F_max ⇒ \|F_post\|≤F_max | `lemma6prime`, `n1_flow_magnitude` | `lemma6prime`, `n1_flow_magnitude` | proved |
| ⑦ H_eff→R_max | H_eff≡H_sync+H_virt≥H_min>0, ḟ≥0, 2H_eff·ḟ=f₀·ΔP_max, f₀·ΔP_max≤2H_min·R_max ⇒ ḟ≤R_max | `heff_rmax` | `heff_rmax` | proved (⑦ is an implication, not a limit) |
| ⑧ e_{k+1}<e_k | 0≤α<β, e_k>0, βe_{k+1}≤αe_k ⇒ e_{k+1}<e_k | `strict_step` | `strict_step` | proved |
| ⑧′ step from ⑧ | βe_{k+1}≤αe_k, β>0, e_{k+1}≥0 ⇒ 0≤e_{k+1}≤(α/β)e_k | `step_of_scaled` | `step_of_scaled` | proved |
| ⑧′ finite bound | 0≤e_{k+1}≤q e_k, q≥0 ⇒ e_n≤qⁿe₀ | `geometric_bound`, `geometric_bound_omega` | `geometric_bound`, `geometric_bound_omega` | proved |
| ⑧′ limit | q∈[0,1) ⇒ lim qⁿ=0, lim e_n=0 | `pow_seq_lim_zero`, `geometric_limit` (ε–N `SeqLim`) | `pow_cv_0`, `geometric_limit` (`Un_cv`) | proved in both (Bernoulli + Archimedean over Rat in Lean; `pow_lt_1_zero` in Coq) |
| 𝓘 ΓP=P, PΓ=P | KP₄₇=0 ⇒ ΓP₄₇=P₄₇Γ=P₄₇ | `Algebra.Gam_mul_P`, `Algebra.P_mul_Gam` | `Gam_mul_P`, `P_mul_Gam` | proved in abstract algebra; PΓ=P needs P₄₇K=0 (see caveats) |
| 𝓘 invariance | P ρ_n = P ρ₀; ρ_n−Pρ₀ = Qρ_n; Qρ_{n+1}=Γ(Qρ_n) | `Algebra.P_iter`, `Algebra.residual_eq_Q_iter`, `Algebra.Q_iter_succ` | same names | proved in abstract algebra |
| 𝓘 q<1 | 0<ε<2/λ_max(K²) ⇒ q=max\|1−ελ\|<1 | `spectral_factor_lt_one`, `spectral_q_lt_one` (finite list of eigenvalues) | same names | proved for each eigenvalue / finite list |
| 𝓘 residual bound | ‖Qρ_{n+1}‖≤q‖Qρ_n‖ ⇒ ‖ρ_n−Pρ₀‖≤qⁿ‖Qρ₀‖ | `e47_residual_bound` | `e47_residual_bound` | proved (scalar stand-ins d_n, r_n for the norms; contraction is a hypothesis) |
| 𝓘 residual limit | ⇒ lim Γⁿ=P₄₇ (operator limit) | `e47_residual_limit` (ε–N) | `e47_residual_limit` (`Un_cv`) | proved for the residual of each ρ₀; the operator-norm limit lim Γⁿ=P₄₇ is not formalized |
| 𝓘 Λρ₀∈E₄₇ | KΛρ₀=0 | `Lambda_in_E47` | `Lambda_in_E47` | proved (Λ:=P₄₇) |
| 𝓘 Λ²=Λ, Ω_c=47/125 | restatements | — | — | not theorems: Λ²=Λ is the hypothesis P₄₇²=P₄₇; Ω_c≡47/125 is a definition |
| ⑧′/𝓘 caveat | rank(P₄₇)/125=Ω_c ⇏ q=Ω_c | `rank_ratio_not_q` | `rank_ratio_not_q` | formalized only as a witness that some q≠47/125 exists (weak) |
| 𝓘 dims | dim 𝓗=125, dim E₄₇=47, ker K = ker K², P=P† | — | — | not formalized (needs linear algebra; treated as inputs) |

## Abstracted content (plain statement)
* **Derivatives / continuous time.** ḟ (①, ⑦) and the continuous inf_t in the ②
  caveat are replaced by scalars / discrete sequences. The swing equation is an
  algebraic relation between scalars.
* **Limits.** Lean: `SeqLim u L := ∀ε>0 ∃N ∀n≥N |u n − L|<ε`. Over `Rat` the
  monotone convergence theorem is false, so ④'s limit is only given in the
  surrogate form `lyapunov_limit_bounds`. Coq's stdlib reals are complete, so
  `lyapunov_limit` proves existence. The geometric limit qⁿ→0 (⑧′) is proved in
  both.
* **Operators (𝓘).** `Algebra` (Lean `structure`, Coq `Record`) is an abstract
  unital associative algebra over the scalar field with a scalar action. Its
  laws are *fields of the structure*, not global axioms; every theorem is
  quantified over an arbitrary `R : Algebra`. Vectors ρ are elements of the
  same algebra, and "x ∈ E₄₇ = ker K" is "K·x = 0". Norms ‖·‖₂ are replaced by
  scalar sequences.
* **Spectrum.** "max over σ(K²)∖0" is replaced by "for every λ in a finite list
  of positive eigenvalues ≤ λ_max".

## Caveats about the PDF
1. **𝓘, left identity P₄₇Γ = P₄₇.** The PDF lists only KP₄₇ = 0. ΓP₄₇ = P₄₇
   follows from KP₄₇ = 0, but P₄₇Γ = P₄₇ needs P₄₇K = 0 (true if K is
   self-adjoint and P₄₇ is the orthogonal projection on ker K, which is suggested
   by P₄₇ = P₄₇† but not stated). Both are separate hypotheses here.
2. **⑧′ step.** "q ≡ α/β ∈ [0,1) ⇒ 0 ≤ e_{k+1} ≤ q e_k" is not a consequence of
   q ∈ [0,1) alone; it needs ⑧'s β·e_{k+1} ≤ α·e_k and e_{k+1} ≥ 0
   (`step_of_scaled`). Also ⑧ assumes e_k > 0 while ⑧′ assumes e_k ≥ 0.
3. **⑦.** The swing relation is written 2H_eff·ḟ = f₀·ΔP_max with a *max*
   imbalance; taken literally ḟ = f₀ΔP_max/(2H_eff) is the worst-case RoCoF, so
   the conclusion ḟ ≤ R_max is a worst-case bound. The title arrow "H_eff → R_max"
   is implication, not a limit. f₀ > 0 is not listed in ⑦ (not needed).
4. **②.** The droop law is written −K·Δf∞ = ΔP_loss with K > 0, so a positive
   loss gives a negative Δf∞. Δf_crit is not assumed positive.
5. **⑤.** Δω and Δω_crit are not assumed non-negative; t_clear ≥ 0 is not
   assumed. The algebra is valid without them.
6. **⑥.** F_out ≥ 0 is essential for the one-sided ⑥ (it lets L·F_out ≤ D·F_out).
   ⑥′ doesn't list D > 0, |L| ≤ D but uses |L/D|, so they are inherited from ⑥.
7. **④.** D's sign is not stated; it is not needed because the hypothesis is
   r_k ≤ Dω_k² directly.
8. **𝓘, last line.** "∴ Ω_c = 47/125 = 0.376" does not follow from the operator
   statements above it; it restates the definition. The PDF itself notes
   rank(P₄₇)/125 = Ω_c ⇏ q = Ω_c.
9. **Missing glyphs.** See the top of this file: some subscript letters are
   missing in the PDF font; the readings above are the natural ones.

## Axioms
* Lean: every theorem depends only on `[propext, Classical.choice, Quot.sound]`
  (Lean core standard). No `sorry`, no `axiom` declarations.
* Coq: only the stdlib classical-real axioms
  `ClassicalDedekindReals.sig_forall_dec`, `ClassicalDedekindReals.sig_not_dec`
  and `FunctionalExtensionality.functional_extensionality_dep`. No `Admitted`.
* The algebra laws in `Algebra` are structure fields (hypotheses), listed in
  the source.

## Rebuild
```
cd /workspace/grid-stability/formal
lean GridBounds.lean
coqc GridBounds.v
sha256sum -c SHA256SUMS
```

## ⑨ Composed nonlinear Casimir–Lagrangian invariant

See [README_nonlinear.md](README_nonlinear.md) for the physical premise record, dissipative nonlinear stage, concrete Casimir filter, geometric error and flow readout envelope, and kernel-confinement theorem. The original ①–⑧ mapping above describes the original proof layer. Prior build logs are historical; the nonlinear receipt identifies the extended source revision. A calibrated physical lift and its per-step hypotheses are required before applying the theorem to measured telemetry.

## Sequential angular momentum reconstruction and public source index
[CG reconstruction](cg/README.md) · [Searchable index](cg/index.html) · [Exact matrices](cg/cg-matrices.json) · [Pinned compiler runs](https://github.com/nicholaskouns-create/E47-Kartekeya/actions/workflows/e47-cg-cascade.yml). This additive layer checks the Clebsch–Gordan census against ConcreteE47 and the five-stage exact polynomial mask. The radical-valued CG basis is checked independently in Python.

## Weyl and Casimir cohomology
[New research surface](cohomology/index.html) · [Exact homotopy and nonlinear witness](cohomology/README.md) · [Lean](cohomology/CohomologyE47.lean) · [Coq](cohomology/CohomologyE47.v). Finite d² and homotopy certificates, independent Weyl census and exact rational Euler witness. Inspect compiler status separately.

## Principal SU(3) → SU(2) → E₄₇
[Derivation and exact Python reconstruction](su3/README.md) · [Lean](su3/SU3E47.lean) · [Coq](su3/SU3E47.v) · [compiler run](https://github.com/nicholaskouns-create/E47-Kartekeya/actions/runs/47947862154). The principal subgroup supplies the same spin-2 module used in ConcreteE47. The physical coupling assumptions remain unchanged.
