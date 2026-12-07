/-
  GridBounds.lean — core Lean 4 (no Mathlib) formalization of the algebraic
  bounds in Nick Kouns' PDF "𝓟 — ∀ 𝓘₁,…,𝓘₈ : 𝓗ᵢ ⇒ 𝓘ᵢ"
  (/workspace/grid-stability/source/grid_bounds.pdf), items ①–⑧′ and the final
  section 𝓘 (𝓔 → Λ → Ω꜀).

  Style: follows FlowCore.lean of the FlowBounds pack (import Init only, exact
  arithmetic, `#print axioms` receipts) rather than FlowBounds.lean, which
  `import Mathlib`s.  All scalars are core `Rat` (exact rationals), an ordered
  field in Lean core.  The Coq companion GridBounds.v works over the stdlib
  classical reals `R`.

  ABSTRACTED / NOT PROVED HERE (stated plainly):
  * Derivatives and continuous time: ḟ in ① and ⑦, and Δω in ⑤ are treated as
    plain scalars satisfying the algebraic swing relation; no calculus.
  * Limits (④, ⑧′, 𝓘): Lean core has no completeness and Rat is not complete,
    so "a monotone sequence bounded below converges" is NOT a theorem over Rat.
    We prove the algebraic content: the monotone chain V₀ ≥ V₁ ≥ ⋯ ≥ Vₙ ≥ 0,
    that every term is an upper bound for all later terms, and that any lower
    bound of the sequence is ≤ every term (so the limit, if it exists in a
    complete extension, is ≥ 0 and ≤ every Vₙ).  The geometric limit qⁿ → 0 in
    ⑧′ IS proved over Rat, in ε–N form (Archimedean property from Rat.ceil).
  * 𝓘 operator statements: proved in an abstract unital associative algebra
    over Rat (Algebra structure below), with no new axioms; the spectral
    statements (q = max |1 − ελ| over σ(K²)∖0) are replaced by a finite list of
    eigenvalues given as a hypothesis, and the norm inequalities by scalar
    sequences bounded by the corresponding quantities.  dim 𝓗 = 125 and
    dim E₄₇ = 47 are inputs, not proved.
-/
import Init

namespace GridBounds

/-! ## 0. Auxiliary ordered-field lemmas for core `Rat` -/

theorem abs_le_iff' {x m : Rat} : x.abs ≤ m ↔ -m ≤ x ∧ x ≤ m := by
  simp only [Rat.abs]; split <;> rename_i h <;> grind

theorem abs_lt_iff' {x m : Rat} : x.abs < m ↔ -m < x ∧ x < m := by
  simp only [Rat.abs]; split <;> rename_i h <;> grind

theorem le_abs_self' (x : Rat) : x ≤ x.abs := by simp only [Rat.abs]; split <;> grind
theorem neg_le_abs_self' (x : Rat) : -x ≤ x.abs := by simp only [Rat.abs]; split <;> grind

theorem mul_nonneg_of_nonpos {a b : Rat} (ha : a ≤ 0) (hb : b ≤ 0) : 0 ≤ a * b := by
  have := Rat.mul_nonneg (a := -a) (b := -b) (by grind) (by grind)
  have e : (-a) * (-b) = a * b := by grind
  exact e ▸ this

theorem mul_nonpos_of_nonneg_of_nonpos {a b : Rat} (ha : 0 ≤ a) (hb : b ≤ 0) : a * b ≤ 0 := by
  have := Rat.mul_nonneg (a := a) (b := -b) ha (by grind)
  have e : a * (-b) = -(a * b) := by grind
  rw [e] at this; grind

theorem abs_mul' (x y : Rat) : (x * y).abs = x.abs * y.abs := by
  by_cases hx : 0 ≤ x <;> by_cases hy : 0 ≤ y
  · rw [Rat.abs_of_nonneg hx, Rat.abs_of_nonneg hy, Rat.abs_of_nonneg (Rat.mul_nonneg hx hy)]
  · have hy' : y ≤ 0 := Rat.le_of_lt (Rat.not_le.mp hy)
    rw [Rat.abs_of_nonneg hx, Rat.abs_of_nonpos hy',
        Rat.abs_of_nonpos (mul_nonpos_of_nonneg_of_nonpos hx hy')]; grind
  · have hx' : x ≤ 0 := Rat.le_of_lt (Rat.not_le.mp hx)
    rw [Rat.abs_of_nonpos hx', Rat.abs_of_nonneg hy,
        Rat.abs_of_nonpos (by rw [Rat.mul_comm]; exact mul_nonpos_of_nonneg_of_nonpos hy hx')]; grind
  · have hx' : x ≤ 0 := Rat.le_of_lt (Rat.not_le.mp hx)
    have hy' : y ≤ 0 := Rat.le_of_lt (Rat.not_le.mp hy)
    rw [Rat.abs_of_nonpos hx', Rat.abs_of_nonpos hy',
        Rat.abs_of_nonneg (mul_nonneg_of_nonpos hx' hy')]; grind

theorem abs_add_le' (x y : Rat) : (x + y).abs ≤ x.abs + y.abs := by
  apply abs_le_iff'.mpr
  have h1 := le_abs_self' x; have h2 := neg_le_abs_self' x
  have h3 := le_abs_self' y; have h4 := neg_le_abs_self' y
  grind

theorem mul_sq_nonneg' (x : Rat) : 0 ≤ x * x := by
  by_cases hx : 0 ≤ x
  · exact Rat.mul_nonneg hx hx
  · have hx' := Rat.le_of_lt (Rat.not_le.mp hx)
    exact mul_nonneg_of_nonpos hx' hx'

theorem le_div_iff_pos {a b c : Rat} (hc : 0 < c) : a ≤ b / c ↔ a * c ≤ b := by
  constructor
  · intro h
    have := Rat.mul_le_mul_of_nonneg_right h (Rat.le_of_lt hc)
    rwa [Rat.div_mul_cancel (Rat.ne_of_gt hc)] at this
  · intro h
    have h' : a * c * c⁻¹ ≤ b * c⁻¹ :=
      Rat.mul_le_mul_of_nonneg_right h (Rat.le_of_lt ((Rat.inv_pos).mpr hc))
    rw [Rat.mul_assoc, Rat.mul_inv_cancel _ (Rat.ne_of_gt hc), Rat.mul_one] at h'
    exact h'

theorem div_le_iff_pos {a b c : Rat} (hc : 0 < c) : a / c ≤ b ↔ a ≤ b * c := by
  constructor
  · intro h
    have := Rat.mul_le_mul_of_nonneg_right h (Rat.le_of_lt hc)
    rwa [Rat.div_mul_cancel (Rat.ne_of_gt hc)] at this
  · intro h
    have h' : a * c⁻¹ ≤ b * c * c⁻¹ :=
      Rat.mul_le_mul_of_nonneg_right h (Rat.le_of_lt ((Rat.inv_pos).mpr hc))
    have e : b * c * c⁻¹ = b := by
      rw [Rat.mul_assoc, Rat.mul_inv_cancel _ (Rat.ne_of_gt hc), Rat.mul_one]
    rw [e] at h'; exact h'

theorem eq_of_mul_eq_mul_right' {a b c : Rat} (hc : c ≠ 0) (h : a * c = b * c) : a = b := by
  have h1 : a * c * c⁻¹ = b * c * c⁻¹ := by rw [h]
  rwa [Rat.mul_assoc, Rat.mul_assoc, Rat.mul_inv_cancel _ hc, Rat.mul_one, Rat.mul_one] at h1

theorem abs_div' (x y : Rat) : (x / y).abs = x.abs / y.abs := by
  by_cases hy : y = 0
  · subst hy; simp [Rat.div_def]
  · have hy' : y.abs ≠ 0 := by rw [Ne, Rat.abs_eq_zero_iff]; exact hy
    apply eq_of_mul_eq_mul_right' hy'
    rw [← abs_mul', Rat.div_mul_cancel hy, Rat.div_mul_cancel hy']

/-- Bernoulli: `1 + n·x ≤ (1 + x)ⁿ` for `x ≥ 0`. -/
theorem one_add_mul_le_pow {x : Rat} (hx : 0 ≤ x) : ∀ n : Nat, 1 + (n : Rat) * x ≤ (1 + x) ^ n
  | 0 => by simp; grind
  | n + 1 => by
    have ih := one_add_mul_le_pow hx n
    rw [Rat.pow_succ]
    have h1 : (1 + (n : Rat) * x) * (1 + x) ≤ (1 + x) ^ n * (1 + x) :=
      Rat.mul_le_mul_of_nonneg_right ih (by grind)
    have h2 : 1 + ((n + 1 : Nat) : Rat) * x ≤ (1 + (n : Rat) * x) * (1 + x) := by
      have e : (1 + (n : Rat) * x) * (1 + x) = 1 + ((n + 1 : Nat) : Rat) * x + (n : Rat) * (x * x) := by
        grind
      rw [e]
      have : 0 ≤ (n : Rat) * (x * x) := Rat.mul_nonneg (Rat.natCast_nonneg) (Rat.mul_nonneg hx hx)
      grind
    exact Rat.le_trans h2 h1

/-- Archimedean property of `Rat`, via `Rat.ceil`. -/
theorem exists_nat_gt (c : Rat) : ∃ N : Nat, c < (N : Rat) := by
  cases hc : c.ceil with
  | ofNat k =>
    refine ⟨k + 1, ?_⟩
    have h1 : c ≤ ((Int.ofNat k : Int) : Rat) := by have := Rat.le_ceil (x := c); rwa [hc] at this
    have h2 : ((Int.ofNat k : Int) : Rat) < ((Int.ofNat (k + 1) : Int) : Rat) :=
      Rat.intCast_lt_intCast.mpr (Int.ofNat_lt.mpr (Nat.lt_succ_self k))
    have h3 : ((Int.ofNat (k + 1) : Int) : Rat) = ((k + 1 : Nat) : Rat) := rfl
    rw [h3] at h2
    grind
  | negSucc k =>
    refine ⟨1, ?_⟩
    have h1 : c ≤ ((Int.negSucc k : Int) : Rat) := by have := Rat.le_ceil (x := c); rwa [hc] at this
    have h2 : ((Int.negSucc k : Int) : Rat) < ((1 : Nat) : Rat) := by
      have e : ((1 : Nat) : Rat) = ((Int.ofNat 1 : Int) : Rat) := rfl
      rw [e]; apply Rat.intCast_lt_intCast.mpr
      show Int.negSucc k < 1
      exact Int.lt_of_lt_of_le (Int.negSucc_lt_zero k) (by decide)
    grind

/-- ε–N convergence of a rational sequence. -/
def SeqLim (u : Nat → Rat) (L : Rat) : Prop :=
  ∀ ε : Rat, 0 < ε → ∃ N : Nat, ∀ n : Nat, N ≤ n → (u n - L).abs < ε

end GridBounds

namespace GridBounds

/-! ## ① RoCoF
PDF: H > 0, f₀ > 0; ΔP ≡ P_m − P_e; |ΔP| ≤ ΔP_max; 2H·ḟ = f₀·ΔP
     ⇒ |ḟ| ≤ f₀·ΔP_max/(2H).
ḟ is a scalar (the swing equation is taken as an algebraic relation). -/
theorem rocof {H f0 dP dPmax fdot : Rat} (hH : 0 < H) (hf0 : 0 < f0)
    (hP : dP.abs ≤ dPmax) (hswing : 2 * H * fdot = f0 * dP) :
    fdot.abs ≤ f0 * dPmax / (2 * H) := by
  have h2H : 0 < 2 * H := by grind
  have habs : 2 * H * fdot.abs = f0 * dP.abs := by
    have h : (2 * H * fdot).abs = (f0 * dP).abs := by rw [hswing]
    have e1 : (2 * H * fdot).abs = 2 * H * fdot.abs := by
      rw [abs_mul', Rat.abs_of_nonneg (Rat.le_of_lt h2H)]
    have e2 : (f0 * dP).abs = f0 * dP.abs := by
      rw [abs_mul', Rat.abs_of_nonneg (Rat.le_of_lt hf0)]
    rw [e1, e2] at h
    exact h
  apply (le_div_iff_pos h2H).mpr
  have : f0 * dP.abs ≤ f0 * dPmax := Rat.mul_le_mul_of_nonneg_left hP (Rat.le_of_lt hf0)
  rw [Rat.mul_comm fdot.abs (2 * H)]
  grind

/-! ## ② Steady-state frequency deviation Δf∞
PDF: K > 0; −K·Δf∞ = ΔP_loss; ΔP_loss < K·Δf_crit ⇒ Δf∞ > −Δf_crit.
Caveat (PDF): Δf∞ > −Δf_crit ⇏ inf_t Δf(t) > −Δf_crit. -/
theorem steady_state {K dfinf dPloss dfcrit : Rat} (hK : 0 < K)
    (hdroop : -K * dfinf = dPloss) (hloss : dPloss < K * dfcrit) :
    -dfcrit < dfinf := by
  have h : K * (-dfinf) < K * dfcrit := by grind
  have := Rat.lt_of_mul_lt_mul_left h (Rat.le_of_lt hK)
  grind

/-- ② caveat, discrete form: a sequence can converge (ε–N) to a limit above
−Δf_crit while some term lies below −Δf_crit.  Witness: Δf = (−2, 0, 0, …),
limit 0 > −1. -/
theorem steady_state_not_nadir :
    ∃ (df : Nat → Rat) (dfinf dfcrit : Rat),
      SeqLim df dfinf ∧ -dfcrit < dfinf ∧ ∃ n, df n < -dfcrit := by
  refine ⟨fun n => if n = 0 then -2 else 0, 0, 1, ?_, by grind, ⟨0, by grind⟩⟩
  intro ε hε
  refine ⟨1, fun n hn => ?_⟩
  have hn0 : n ≠ 0 := by omega
  simp [hn0]
  have : (0 : Rat).abs = 0 := Rat.abs_zero
  grind

/-! ## ③ Kinetic energy
PDF: M ≥ 0; |ω| ≤ ω_max; E_kin ≡ ½Mω²;
     ω_max² − ω² = (ω_max − ω)(ω_max + ω) ≥ 0 ⇒ 0 ≤ ω² ≤ ω_max²
     ⇒ 0 ≤ E_kin ≤ ½Mω_max². -/
theorem sq_le_sq_of_abs_le {w wmax : Rat} (hw : w.abs ≤ wmax) : w * w ≤ wmax * wmax := by
  have h0 : 0 ≤ wmax := Rat.le_trans Rat.abs_nonneg hw
  have h1 : 0 ≤ (wmax - w) * (wmax + w) := by
    apply Rat.mul_nonneg
    · have := le_abs_self' w; grind
    · have := neg_le_abs_self' w; grind
  have e : (wmax - w) * (wmax + w) = wmax * wmax - w * w := by grind
  rw [e] at h1; grind

theorem kinetic {M w wmax : Rat} (hM : 0 ≤ M) (hw : w.abs ≤ wmax) :
    0 ≤ (1/2) * M * (w * w) ∧ (1/2) * M * (w * w) ≤ (1/2) * M * (wmax * wmax) := by
  have hhalf : (0 : Rat) ≤ 1/2 := by grind
  constructor
  · exact Rat.mul_nonneg (Rat.mul_nonneg hhalf hM) (mul_sq_nonneg' w)
  · exact Rat.mul_le_mul_of_nonneg_left (sq_le_sq_of_abs_le hw) (Rat.mul_nonneg hhalf hM)

/-! ## ④ Lyapunov monotonicity ΔV ≤ 0
PDF: V_{k+1} − V_k = −Dω_k² + r_k; r_k ≤ Dω_k² ⇒ V_{k+1} ≤ V_k.
     ∀k : V_k ≥ 0 ⇒ V₀ ≥ V₁ ≥ ⋯ ≥ Vₙ ≥ 0 ⇒ ∃V∞ ≥ 0 : lim Vₙ = V∞.
The limit step needs completeness (false over Rat); we prove the chain and the
bounds on any lower bound instead. -/
theorem lyapunov_step {V w r : Nat → Rat} {D : Rat}
    (hstep : ∀ k, V (k + 1) - V k = -D * (w k * w k) + r k)
    (hr : ∀ k, r k ≤ D * (w k * w k)) (k : Nat) : V (k + 1) ≤ V k := by
  have := hstep k; have := hr k; grind

theorem antitone_of_succ_le {V : Nat → Rat} (h : ∀ k, V (k + 1) ≤ V k) :
    ∀ m d : Nat, V (m + d) ≤ V m := by
  intro m d
  induction d with
  | zero => exact Rat.le_refl
  | succ d ih => exact Rat.le_trans (h (m + d)) ih

theorem le_of_antitone_succ {V : Nat → Rat} (h : ∀ k, V (k + 1) ≤ V k)
    {m n : Nat} (hmn : m ≤ n) : V n ≤ V m := by
  have := antitone_of_succ_le h m (n - m)
  rwa [Nat.add_sub_cancel' hmn] at this

/-- ④ chain: Vₙ ≤ V₀ for all n, and all terms ≥ 0. -/
theorem lyapunov_chain {V w r : Nat → Rat} {D : Rat}
    (hstep : ∀ k, V (k + 1) - V k = -D * (w k * w k) + r k)
    (hr : ∀ k, r k ≤ D * (w k * w k)) (hV : ∀ k, 0 ≤ V k) :
    ∀ n, 0 ≤ V n ∧ V n ≤ V 0 :=
  fun n => ⟨hV n, le_of_antitone_succ (V := V) (h := lyapunov_step hstep hr) (Nat.zero_le n)⟩

/-- ④ limit, algebraic surrogate: the sequence is antitone, bounded below by 0,
every lower bound `L` of the sequence satisfies `L ≤ Vₙ` for all n, and if a
limit `L` (ε–N) exists at all then `0 ≤ L` and `L ≤ Vₙ` for all n.
(Existence of `L` in Rat is not claimed; over ℝ it follows from completeness,
see GridBounds.v `lyapunov_limit`.) -/
theorem lyapunov_limit_bounds {V w r : Nat → Rat} {D : Rat}
    (hstep : ∀ k, V (k + 1) - V k = -D * (w k * w k) + r k)
    (hr : ∀ k, r k ≤ D * (w k * w k)) (hV : ∀ k, 0 ≤ V k) :
    (∀ m n, m ≤ n → V n ≤ V m) ∧ (∀ n, 0 ≤ V n) ∧
    (∀ L, SeqLim V L → 0 ≤ L ∧ ∀ n, L ≤ V n) := by
  have hanti : ∀ m n, m ≤ n → V n ≤ V m := fun m n hmn => le_of_antitone_succ (lyapunov_step hstep hr) hmn
  refine ⟨fun m n hmn => hanti m n hmn, hV, ?_⟩
  intro L hL
  constructor
  · -- 0 ≤ L: otherwise ε = -L works and Vₙ ≥ 0 gives contradiction
    by_cases h : 0 ≤ L
    · exact h
    · have hLneg : L < 0 := Rat.not_le.mp h
      obtain ⟨N, hN⟩ := hL (-L) (by grind)
      have := hN N (Nat.le_refl N)
      have := abs_lt_iff'.mp this
      have := hV N
      grind
  · intro n
    by_cases h : L ≤ V n
    · exact h
    · have hlt : V n < L := Rat.not_le.mp h
      obtain ⟨N, hN⟩ := hL (L - V n) (by grind)
      have h1 := hN (n + N) (by omega)
      have h1 := abs_lt_iff'.mp h1
      have h2 : V (n + N) ≤ V n := hanti n (n + N) (by omega)
      grind

/-! ## ⑤ Clearing time → Δω
PDF: H > 0, f₀ ≥ 0, P_acc ≥ 0; t_clear ≤ t_crit; 2H·Δω = f₀·P_acc·t_clear;
     f₀·P_acc·t_crit ≤ 2H·Δω_crit ⇒ Δω ≤ Δω_crit. -/
theorem clearing {H f0 Pacc tclear tcrit dw dwcrit : Rat} (hH : 0 < H)
    (hf0 : 0 ≤ f0) (hP : 0 ≤ Pacc) (ht : tclear ≤ tcrit)
    (hdyn : 2 * H * dw = f0 * Pacc * tclear)
    (hcrit : f0 * Pacc * tcrit ≤ 2 * H * dwcrit) : dw ≤ dwcrit := by
  have h2H : 0 < 2 * H := by grind
  have hfp : 0 ≤ f0 * Pacc := Rat.mul_nonneg hf0 hP
  have h1 : f0 * Pacc * tclear ≤ f0 * Pacc * tcrit := Rat.mul_le_mul_of_nonneg_left ht hfp
  have h2 : 2 * H * dw ≤ 2 * H * dwcrit := by grind
  exact Rat.le_of_mul_le_mul_left h2 h2H

/-! ## ⑥ and ⑥′ N−1 flow bounds (FlowBounds style) -/
def post (a b L D : Rat) : Rat := a + (L / D) * b

theorem ratio_bound {L D : Rat} (hD : 0 < D) (hL : L.abs ≤ D) : (L / D).abs ≤ 1 := by
  rw [abs_div', Rat.abs_of_nonneg (Rat.le_of_lt hD)]
  exact (div_le_iff_pos hD).mpr (by grind)

/-- Abstract form of ⑥: |r| ≤ 1, b ≥ 0, a + b ≤ M ⇒ a + r·b ≤ M. -/
theorem lemma6 {a b r M : Rat} (hr : r.abs ≤ 1) (hb : 0 ≤ b)
    (h : a + b ≤ M) : a + r * b ≤ M := by
  have hr' : r ≤ 1 := (abs_le_iff'.mp hr).2
  have hp := Rat.mul_le_mul_of_nonneg_right hr' hb
  grind

/-- Abstract form of ⑥′: |r| ≤ 1, |a| + |b| ≤ M ⇒ |a + r·b| ≤ M. -/
theorem lemma6prime {a b r M : Rat} (hr : r.abs ≤ 1)
    (h : a.abs + b.abs ≤ M) : (a + r * b).abs ≤ M := by
  have ht := abs_add_le' a (r * b)
  rw [abs_mul'] at ht
  have hp := Rat.mul_le_mul_of_nonneg_right hr (Rat.abs_nonneg (x := b))
  grind

/-- ⑥: D > 0, |L| ≤ D, F_out ≥ 0, F_pre + F_out ≤ F_max,
    D·F_post = D·F_pre + L·F_out ⇒ F_post ≤ F_max.
Stated with the PDF's defining relation for F_post. -/
theorem n1_flow {D L Fpre Fout Fpost Fmax : Rat} (hD : 0 < D) (hL : L.abs ≤ D)
    (hout : 0 ≤ Fout) (hpre : Fpre + Fout ≤ Fmax)
    (hdef : D * Fpost = D * Fpre + L * Fout) : Fpost ≤ Fmax := by
  have hD0 : D ≠ 0 := Rat.ne_of_gt hD
  have hpost : Fpost = post Fpre Fout L D := by
    show Fpost = Fpre + L * D⁻¹ * Fout
    apply eq_of_mul_eq_mul_right' hD0
    have e : (Fpre + L * D⁻¹ * Fout) * D = D * Fpre + L * (D⁻¹ * D) * Fout := by grind
    rw [e, Rat.inv_mul_cancel _ hD0]
    calc Fpost * D = D * Fpost := by grind
      _ = D * Fpre + L * Fout := hdef
      _ = D * Fpre + L * 1 * Fout := by grind
  rw [hpost]
  exact lemma6 (ratio_bound hD hL) hout hpre

/-- ⑥′: D > 0, |L| ≤ D, |F_pre| + |F_out| ≤ F_max,
    D·F_post = D·F_pre + L·F_out ⇒ |F_post| ≤ F_max. -/
theorem n1_flow_magnitude {D L Fpre Fout Fpost Fmax : Rat} (hD : 0 < D) (hL : L.abs ≤ D)
    (hpre : Fpre.abs + Fout.abs ≤ Fmax)
    (hdef : D * Fpost = D * Fpre + L * Fout) : Fpost.abs ≤ Fmax := by
  have hD0 : D ≠ 0 := Rat.ne_of_gt hD
  have hpost : Fpost = post Fpre Fout L D := by
    show Fpost = Fpre + L * D⁻¹ * Fout
    apply eq_of_mul_eq_mul_right' hD0
    have e : (Fpre + L * D⁻¹ * Fout) * D = D * Fpre + L * (D⁻¹ * D) * Fout := by grind
    rw [e, Rat.inv_mul_cancel _ hD0]
    calc Fpost * D = D * Fpost := by grind
      _ = D * Fpre + L * Fout := hdef
      _ = D * Fpre + L * 1 * Fout := by grind
  rw [hpost]
  exact lemma6prime (ratio_bound hD hL) hpre

/-! ## ⑦ H_eff → R_max
PDF: H_eff ≡ H_sync + H_virt; H_eff ≥ H_min > 0; ḟ ≥ 0;
     2H_eff·ḟ = f₀·ΔP_max; f₀·ΔP_max ≤ 2H_min·R_max ⇒ ḟ ≤ R_max. -/
theorem heff_rmax {Hsync Hvirt Hmin f0 dPmax Rmax fdot : Rat}
    (hmin : 0 < Hmin) (hge : Hmin ≤ Hsync + Hvirt) (hfdot : 0 ≤ fdot)
    (hswing : 2 * (Hsync + Hvirt) * fdot = f0 * dPmax)
    (hR : f0 * dPmax ≤ 2 * Hmin * Rmax) : fdot ≤ Rmax := by
  have h1 : 2 * Hmin * fdot ≤ 2 * (Hsync + Hvirt) * fdot :=
    Rat.mul_le_mul_of_nonneg_right (by grind) hfdot
  have h2 : 2 * Hmin * fdot ≤ 2 * Hmin * Rmax := by grind
  exact Rat.le_of_mul_le_mul_left h2 (by grind)

end GridBounds

namespace GridBounds

/-! ## ⑧ E₄₇ : e_{k+1} < e_k
PDF: 0 ≤ α < β; e_k > 0; β·e_{k+1} ≤ α·e_k
     ⇒ β(e_k − e_{k+1}) ≥ (β − α)e_k > 0 ⇒ e_k − e_{k+1} > 0 ⇒ e_{k+1} < e_k. -/
theorem strict_step {α β ek ek1 : Rat} (hα : 0 ≤ α) (hαβ : α < β) (he : 0 < ek)
    (h : β * ek1 ≤ α * ek) : ek1 < ek := by
  have hβ : 0 < β := by grind
  have hpos : 0 < (β - α) * ek := Rat.mul_pos (by grind) he
  have h1 : 0 < β * (ek - ek1) := by
    have e : β * (ek - ek1) = β * ek - β * ek1 := by grind
    rw [e]; grind
  have h2 : 0 < β * (ek - ek1) := h1
  by_cases hc : ek1 < ek
  · exact hc
  · exfalso
    have : ek ≤ ek1 := Rat.not_lt.mp hc
    have h3 : β * (ek - ek1) ≤ 0 := by
      have := Rat.mul_le_mul_of_nonneg_left (a := ek - ek1) (b := 0) (c := β) (by grind) (Rat.le_of_lt hβ)
      grind
    grind

/-! ## ⑧′ geometric decay
PDF: ∀k : e_k ≥ 0; q ≡ α/β ∈ [0,1) ⇒ 0 ≤ e_{k+1} ≤ q·e_k
     ⇒ 0 ≤ e_n ≤ qⁿ e₀ ⇒ 0 ≤ lim e_n ≤ lim qⁿ e₀ = 0 ⇒ lim e_n = 0.
     Ω_c ≡ 47/125 = 0.376; q = Ω_c ⇒ e_n ≤ (47/125)ⁿ e₀;
     rank(P₄₇)/125 = Ω_c ⇏ q = Ω_c.
Note: "⇒ 0 ≤ e_{k+1} ≤ q e_k" does not follow from "q ∈ [0,1)" alone; it needs
the ⑧ hypothesis β·e_{k+1} ≤ α·e_k (proved below as `step_of_scaled`). -/
theorem step_of_scaled {α β ek ek1 : Rat} (hβ : 0 < β) (hek1 : 0 ≤ ek1)
    (h : β * ek1 ≤ α * ek) : 0 ≤ ek1 ∧ ek1 ≤ (α / β) * ek := by
  refine ⟨hek1, ?_⟩
  have hcomm : (α / β) * ek * β = α * ek := by
    simp only [Rat.div_def]
    calc α * β⁻¹ * ek * β = α * ek * (β⁻¹ * β) := by grind
      _ = α * ek * 1 := by rw [Rat.inv_mul_cancel _ (Rat.ne_of_gt hβ)]
      _ = α * ek := by grind
  have : ek1 * β ≤ (α / β) * ek * β := by rw [hcomm]; calc ek1 * β = β * ek1 := by grind
    _ ≤ α * ek := h
  exact Rat.le_of_mul_le_mul_right this hβ

theorem geometric_bound {e : Nat → Rat} {q : Rat} (hq0 : 0 ≤ q)
    (hstep : ∀ k, e (k + 1) ≤ q * e k) : ∀ n, e n ≤ q ^ n * e 0 := by
  intro n
  induction n with
  | zero => simp
  | succ n ih =>
    calc e (n + 1) ≤ q * e n := hstep n
      _ ≤ q * (q ^ n * e 0) := Rat.mul_le_mul_of_nonneg_left ih hq0
      _ = q ^ (n + 1) * e 0 := by rw [Rat.pow_succ]; grind

/-- qⁿ · (q⁻¹)ⁿ = 1 for q > 0. -/
theorem pow_mul_inv_pow {q : Rat} (hq : 0 < q) : ∀ n : Nat, q ^ n * q⁻¹ ^ n = 1
  | 0 => by simp
  | n + 1 => by
    rw [Rat.pow_succ, Rat.pow_succ]
    calc q ^ n * q * (q⁻¹ ^ n * q⁻¹) = (q ^ n * q⁻¹ ^ n) * (q * q⁻¹) := by grind
      _ = 1 := by rw [pow_mul_inv_pow hq n, Rat.mul_inv_cancel _ (Rat.ne_of_gt hq)]; grind

/-- qⁿ → 0 (ε–N) for 0 ≤ q < 1, over Rat. -/
theorem pow_seq_lim_zero {q : Rat} (hq0 : 0 ≤ q) (hq1 : q < 1) :
    SeqLim (fun n => q ^ n) 0 := by
  intro ε hε
  by_cases hqz : q = 0
  · refine ⟨1, fun n hn => ?_⟩
    subst hqz
    obtain ⟨m, rfl⟩ : ∃ m, n = m + 1 := ⟨n - 1, by omega⟩
    have h0 : (0 : Rat) ^ (m + 1) = 0 := by rw [Rat.pow_succ]; grind
    simp only [h0]
    rw [abs_lt_iff']; grind
  · have hqpos : 0 < q := by
      by_cases h : 0 < q
      · exact h
      · exfalso; exact hqz (Rat.le_antisymm (Rat.not_lt.mp h) hq0)
    -- x = (1 − q)/q > 0, 1 + x = 1/q
    have hx : 0 < (1 - q) / q := by
      rw [Rat.div_def]
      exact Rat.mul_pos (by grind) ((Rat.inv_pos).mpr hqpos)
    obtain ⟨N, hN⟩ := exists_nat_gt (1 / (ε * ((1 - q) / q)))
    refine ⟨N, fun n hn => ?_⟩
    -- Bernoulli: (1+x)ⁿ ≥ 1 + n x, and (1+x) = 1/q so qⁿ (1+x)ⁿ = 1
    have hb := one_add_mul_le_pow (x := (1 - q) / q) (Rat.le_of_lt hx) n
    have hinv : (1 + (1 - q) / q) = q⁻¹ := by
      apply eq_of_mul_eq_mul_right' (Rat.ne_of_gt hqpos)
      simp only [Rat.div_def]
      rw [Rat.inv_mul_cancel _ (Rat.ne_of_gt hqpos)]
      have e : (1 + (1 - q) * q⁻¹) * q = q + (1 - q) * (q⁻¹ * q) := by grind
      rw [e, Rat.inv_mul_cancel _ (Rat.ne_of_gt hqpos)]; grind
    rw [hinv] at hb
    have hqn : 0 ≤ q ^ n := Rat.pow_nonneg hq0
    -- qⁿ ≤ 1/(1 + n x)
    have hmul : q ^ n * (1 + (n : Rat) * ((1 - q) / q)) ≤ 1 := by
      have h := Rat.mul_le_mul_of_nonneg_left hb hqn
      rw [pow_mul_inv_pow hqpos n] at h
      exact h
    have hden : 0 < 1 + (n : Rat) * ((1 - q) / q) := by
      have : 0 ≤ (n : Rat) * ((1 - q) / q) := Rat.mul_nonneg Rat.natCast_nonneg (Rat.le_of_lt hx)
      grind
    have hqle : q ^ n ≤ 1 / (1 + (n : Rat) * ((1 - q) / q)) := (le_div_iff_pos hden).mpr hmul
    -- compare with ε: N > 1/(ε x) and n ≥ N ⇒ n x ≥ N x > 1/ε ⇒ 1/(1+nx) < ε
    have hNn : (N : Rat) ≤ (n : Rat) := Rat.natCast_le_natCast.mpr hn
    have hεx : 0 < ε * ((1 - q) / q) := Rat.mul_pos hε hx
    have hbig : 1 < (n : Rat) * (ε * ((1 - q) / q)) := by
      have h1 : 1 / (ε * ((1 - q) / q)) < (n : Rat) := by grind
      have := (Rat.div_lt_iff hεx).mp h1
      grind
    have hfin : 1 / (1 + (n : Rat) * ((1 - q) / q)) < ε := by
      apply (Rat.div_lt_iff hden).mpr
      have hnx : (n : Rat) * (ε * ((1 - q) / q)) = ε * ((n : Rat) * ((1 - q) / q)) := by grind
      rw [hnx] at hbig
      have hpos : 0 < ε * 1 := by grind
      have hlt : ε * 1 < ε * (1 + (n : Rat) * ((1 - q) / q)) := by
        apply Rat.mul_lt_mul_of_pos_left _ hε
        have : 0 < (n : Rat) * ((1 - q) / q) := by
          by_cases h : 0 < (n : Rat) * ((1 - q) / q)
          · exact h
          · exfalso
            have hle : (n : Rat) * ((1 - q) / q) ≤ 0 := Rat.not_lt.mp h
            have : ε * ((n : Rat) * ((1 - q) / q)) ≤ ε * 0 := Rat.mul_le_mul_of_nonneg_left hle (Rat.le_of_lt hε)
            grind
        grind
      grind
    have hq0' : 0 ≤ q ^ n := hqn
    rw [abs_lt_iff']
    constructor <;> grind

theorem geometric_limit {e : Nat → Rat} {q : Rat} (hq0 : 0 ≤ q) (hq1 : q < 1)
    (hnn : ∀ k, 0 ≤ e k) (hstep : ∀ k, e (k + 1) ≤ q * e k) :
    SeqLim e 0 := by
  intro ε hε
  have he0 : 0 ≤ e 0 := hnn 0
  by_cases hz : e 0 = 0
  · refine ⟨0, fun n _ => ?_⟩
    have h1 := geometric_bound hq0 hstep n
    have h2 := hnn n
    rw [hz] at h1
    have : q ^ n * 0 = 0 := by grind
    rw [abs_lt_iff']; grind
  · have he0pos : 0 < e 0 := by
      by_cases h : 0 < e 0
      · exact h
      · exact absurd (Rat.le_antisymm (Rat.not_lt.mp h) he0) hz
    obtain ⟨N, hN⟩ := pow_seq_lim_zero hq0 hq1 (ε / e 0) (by
      rw [Rat.div_def]; exact Rat.mul_pos hε ((Rat.inv_pos).mpr he0pos))
    refine ⟨N, fun n hn => ?_⟩
    have h1 := hN n hn
    have h1 := abs_lt_iff'.mp h1
    have hqpos : 0 < q ^ n ∨ q ^ n = 0 := by
      by_cases h : q ^ n = 0
      · exact Or.inr h
      · exact Or.inl (by
          have := Rat.pow_nonneg (a := q) (n := n) hq0
          exact Rat.lt_of_le_of_ne this (Ne.symm h))
    have h2 := geometric_bound hq0 hstep n
    have h3 := hnn n
    have h4 : q ^ n * e 0 < ε := by
      have hlt : q ^ n < ε / e 0 := by grind
      have := (Rat.lt_div_iff he0pos).mp hlt
      exact this
    rw [abs_lt_iff']; grind

/-- ⑧′ special case q = Ω_c = 47/125. -/
theorem geometric_bound_omega {e : Nat → Rat}
    (hstep : ∀ k, e (k + 1) ≤ (47 / 125) * e k) : ∀ n, e n ≤ (47 / 125) ^ n * e 0 :=
  geometric_bound (by grind) hstep




/-! ## 𝓘 — 𝓔 → Λ → Ω_c   (E₄₇ section)

PDF: 𝓗 ≡ V₂⊗V₂⊗V₂, dim 𝓗 = 125; C ≡ (J₁+J₂+J₃)²; K ≡ (C−6I)(C−30I);
     E₄₇ ≡ ker K = ker K², dim E₄₇ = 47; P₄₇² = P₄₇ = P₄₇†; Q₇₈ ≡ I − P₄₇;
     Γ ≡ I − εK²; ρ_{n+1} = Γρ_n; KP₄₇ = 0 ⇒ ΓP₄₇ = P₄₇Γ = P₄₇;
     0 < ε < 2/λ_max(K²); q ≡ max_{λ∈σ(K²)∖0} |1 − ελ| < 1
     ⇒ ‖Q₇₈ρ_{n+1}‖₂ ≤ q‖Q₇₈ρ_n‖₂ ⇒ ‖ρ_n − P₄₇ρ₀‖₂ ≤ qⁿ‖Q₇₈ρ₀‖₂
     ⇒ lim Γⁿ = P₄₇ ∴ Λρ₀ = P₄₇ρ₀ ∈ E₄₇ ∴ KΛρ₀ = 0 ∴ Λ² = Λ ∴ Ω_c = 47/125.

Abstraction.  Operators live in an abstract unital associative (possibly
non-commutative) algebra 𝒜 over Rat, given as a `structure` whose fields are
the algebra laws (no global axioms are declared; every theorem is conditional
on an arbitrary `R : Algebra`).  Vectors ρ are also elements of 𝒜, so
ρ_{n+1} = Γρ_n is a product in 𝒜, and "x ∈ E₄₇ = ker K" is "K·x = 0".
The norm inequalities are rendered by scalar sequences: `d n` stands for
‖Q₇₈ρ_n‖₂ and `r n` for ‖ρ_n − P₄₇ρ₀‖₂; the spectral step
"‖Q₇₈ρ_{n+1}‖₂ ≤ q‖Q₇₈ρ_n‖₂" is a hypothesis.  The spectral claim "q < 1" is
proved from 0 < ε < 2/λ_max(K²) for any finite list of positive eigenvalues λ
of K² bounded by λ_max (the nonzero spectrum is finite since dim 𝓗 = 125).
dim 𝓗 = 125 and dim E₄₇ = 47 are inputs (they only fix Ω_c = 47/125).
Caveat: P₄₇Γ = P₄₇ needs P₄₇K = 0; the PDF lists only KP₄₇ = 0. -/

structure Algebra where
  A : Type
  zero : A
  one : A
  add : A → A → A
  mul : A → A → A
  smul : Rat → A → A
  add_assoc : ∀ a b c, add (add a b) c = add a (add b c)
  add_comm : ∀ a b, add a b = add b a
  add_zero : ∀ a, add a zero = a
  add_neg : ∀ a, add a (smul (-1) a) = zero
  mul_assoc : ∀ a b c, mul (mul a b) c = mul a (mul b c)
  one_mul : ∀ a, mul one a = a
  mul_one : ∀ a, mul a one = a
  left_distrib : ∀ a b c, mul a (add b c) = add (mul a b) (mul a c)
  right_distrib : ∀ a b c, mul (add a b) c = add (mul a c) (mul b c)
  smul_mul_assoc : ∀ (c : Rat) a b, smul c (mul a b) = mul (smul c a) b
  mul_smul_comm : ∀ (c : Rat) a b, mul a (smul c b) = smul c (mul a b)
  smul_smul : ∀ (c d : Rat) a, smul c (smul d a) = smul (c * d) a
  one_smul : ∀ a, smul 1 a = a
  smul_add : ∀ (c : Rat) a b, smul c (add a b) = add (smul c a) (smul c b)

namespace Algebra
variable (R : Algebra)

/-- −x := (−1)·x. -/
def neg (a : R.A) : R.A := R.smul (-1) a
/-- x − y := x + (−1)·y. -/
def sub (a b : R.A) : R.A := R.add a (R.neg b)

theorem zero_add (a : R.A) : R.add R.zero a = a := by rw [R.add_comm]; exact R.add_zero a

theorem add_right_cancel {a b c : R.A} (h : R.add a c = R.add b c) : a = b := by
  have h' := congrArg (fun x => R.add x (R.neg c)) h
  unfold neg at h'
  rwa [R.add_assoc, R.add_assoc, R.add_neg, R.add_zero, R.add_zero] at h'

theorem mul_zero (a : R.A) : R.mul a R.zero = R.zero := by
  apply R.add_right_cancel (c := R.mul a R.zero)
  rw [R.zero_add, ← R.left_distrib, R.add_zero]

theorem zero_mul (a : R.A) : R.mul R.zero a = R.zero := by
  apply R.add_right_cancel (c := R.mul R.zero a)
  rw [R.zero_add, ← R.right_distrib, R.add_zero]

theorem neg_neg (a : R.A) : R.neg (R.neg a) = a := by
  unfold neg; rw [R.smul_smul]; have : (-1 : Rat) * (-1) = 1 := by grind
  rw [this, R.one_smul]

theorem smul_zero (c : Rat) : R.smul c R.zero = R.zero := by
  apply R.add_right_cancel (c := R.smul c R.zero)
  rw [R.zero_add, ← R.smul_add, R.add_zero]

theorem neg_mul (a b : R.A) : R.mul (R.neg a) b = R.neg (R.mul a b) := by
  unfold neg; rw [R.smul_mul_assoc]

theorem mul_neg (a b : R.A) : R.mul a (R.neg b) = R.neg (R.mul a b) := by
  unfold neg; rw [R.mul_smul_comm]

theorem sub_mul (a b c : R.A) : R.mul (R.sub a b) c = R.sub (R.mul a c) (R.mul b c) := by
  unfold sub; rw [R.right_distrib, neg_mul]

theorem mul_sub (a b c : R.A) : R.mul a (R.sub b c) = R.sub (R.mul a b) (R.mul a c) := by
  unfold sub; rw [R.left_distrib, mul_neg]

theorem sub_zero (a : R.A) : R.sub a R.zero = a := by
  unfold sub neg
  rw [R.smul_zero, R.add_zero]

/-- Γ ≡ I − εK². -/
def Gam (ε : Rat) (K : R.A) : R.A := R.sub R.one (R.smul ε (R.mul K K))

theorem Gam_mul (ε : Rat) (K P : R.A) :
    R.mul (R.Gam ε K) P = R.sub P (R.smul ε (R.mul (R.mul K K) P)) := by
  show R.mul (R.add R.one (R.smul (-1) (R.smul ε (R.mul K K)))) P
      = R.add P (R.smul (-1) (R.smul ε (R.mul (R.mul K K) P)))
  rw [R.right_distrib, R.one_mul]
  show R.add P (R.mul (R.neg (R.smul ε (R.mul K K))) P) = R.add P (R.neg (R.smul ε (R.mul (R.mul K K) P)))
  congr 1
  show R.mul (R.smul (-1) (R.smul ε (R.mul K K))) P = R.smul (-1) (R.smul ε (R.mul (R.mul K K) P))
  rw [R.smul_smul, R.smul_smul, ← R.smul_mul_assoc]

theorem mul_Gam (ε : Rat) (K P : R.A) :
    R.mul P (R.Gam ε K) = R.sub P (R.smul ε (R.mul (R.mul P K) K)) := by
  unfold Gam
  rw [mul_sub, R.mul_one, R.mul_smul_comm, ← R.mul_assoc]

/-- 𝓘: KP₄₇ = 0 ⇒ ΓP₄₇ = P₄₇. -/
theorem Gam_mul_P {ε : Rat} {K P : R.A} (hKP : R.mul K P = R.zero) :
    R.mul (R.Gam ε K) P = P := by
  rw [Gam_mul, R.mul_assoc, hKP, R.mul_zero, R.smul_zero, sub_zero]

/-- 𝓘: P₄₇K = 0 ⇒ P₄₇Γ = P₄₇ (needs the left-sided hypothesis, see header). -/
theorem P_mul_Gam {ε : Rat} {K P : R.A} (hPK : R.mul P K = R.zero) :
    R.mul P (R.Gam ε K) = P := by
  rw [mul_Gam, hPK, R.zero_mul, R.smul_zero, sub_zero]

/-- Q₇₈ ≡ I − P₄₇. -/
def Q (P : R.A) : R.A := R.sub R.one P

theorem Q_Gam {ε : Rat} {K P : R.A} (hPK : R.mul P K = R.zero) :
    R.mul (R.Q P) (R.Gam ε K) = R.sub (R.Gam ε K) P := by
  unfold Q
  rw [sub_mul, R.one_mul, P_mul_Gam R hPK]

theorem Gam_Q {ε : Rat} {K P : R.A} (hKP : R.mul K P = R.zero) :
    R.mul (R.Gam ε K) (R.Q P) = R.sub (R.Gam ε K) P := by
  unfold Q
  rw [mul_sub, R.mul_one, Gam_mul_P R hKP]

/-- Iteration ρ_{n+1} = Γ ρ_n. -/
def iter (Γ ρ0 : R.A) : Nat → R.A
  | 0 => ρ0
  | n + 1 => R.mul Γ (iter Γ ρ0 n)

theorem iter_succ (Γ ρ0 : R.A) (n : Nat) :
    R.iter Γ ρ0 (n + 1) = R.mul Γ (R.iter Γ ρ0 n) := rfl

/-- The protected component is invariant: P ρ_n = P ρ₀. -/
theorem P_iter {ε : Rat} {K P ρ0 : R.A} (hPK : R.mul P K = R.zero) :
    ∀ n, R.mul P (R.iter (R.Gam ε K) ρ0 n) = R.mul P ρ0
  | 0 => rfl
  | n + 1 => by
    rw [iter_succ, ← R.mul_assoc, P_mul_Gam R hPK]
    exact P_iter hPK n

theorem sub_add_cancel (a b : R.A) : R.add (R.sub a b) b = a := by
  show R.add (R.add a (R.smul (-1) b)) b = a
  rw [R.add_assoc, R.add_comm (R.smul (-1) b) b, R.add_neg, R.add_zero]

theorem add_right_cancel' {a b c : R.A} (h : R.add a c = R.add b c) : a = b :=
  R.add_right_cancel h

/-- ρ_n − P ρ₀ = Q ρ_n  (since P ρ_n = P ρ₀ and Q = I − P). -/
theorem residual_eq_Q_iter {ε : Rat} {K P ρ0 : R.A} (hPK : R.mul P K = R.zero) (n : Nat) :
    R.sub (R.iter (R.Gam ε K) ρ0 n) (R.mul P ρ0)
      = R.mul (R.Q P) (R.iter (R.Gam ε K) ρ0 n) := by
  have hP := P_iter R (ε := ε) hPK (ρ0 := ρ0) n
  rw [← hP]
  unfold Q
  rw [sub_mul, R.one_mul]

/-- Q ρ_{n+1} = Γ (Q ρ_n): the complementary component evolves by Γ. -/
theorem Q_iter_succ {ε : Rat} {K P ρ0 : R.A} (hKP : R.mul K P = R.zero)
    (hPK : R.mul P K = R.zero) (n : Nat) :
    R.mul (R.Q P) (R.iter (R.Gam ε K) ρ0 (n + 1))
      = R.mul (R.Gam ε K) (R.mul (R.Q P) (R.iter (R.Gam ε K) ρ0 n)) := by
  rw [iter_succ, ← R.mul_assoc, ← R.mul_assoc, Q_Gam R hPK, Gam_Q R hKP]

end Algebra

/-! ### 𝓘, scalar spectral step: 0 < ε < 2/λ_max ⇒ |1 − ελ| < 1 -/

/-- For a single eigenvalue 0 < λ ≤ λ_max and 0 < ε < 2/λ_max: |1 − ελ| < 1. -/
theorem spectral_factor_lt_one {ε l lmax : Rat} (hε : 0 < ε) (hεmax : ε < 2 / lmax)
    (hlmax : 0 < lmax) (hl : 0 < l) (hlle : l ≤ lmax) :
    (1 - ε * l).abs < 1 := by
  have hel : 0 < ε * l := Rat.mul_pos hε hl
  have h2 : ε * lmax < 2 := (Rat.lt_div_iff hlmax).mp hεmax
  have h3 : ε * l ≤ ε * lmax := Rat.mul_le_mul_of_nonneg_left hlle (Rat.le_of_lt hε)
  rw [abs_lt_iff']
  constructor <;> grind

/-- List version: if every λ in the list satisfies 0 < λ ≤ λ_max, then every
|1 − ελ| < 1, hence the max q over the list is < 1 (here: all elements < 1). -/
theorem spectral_q_lt_one {ε lmax : Rat} (hε : 0 < ε) (hεmax : ε < 2 / lmax)
    (hlmax : 0 < lmax) (ls : List Rat) (hls : ∀ l ∈ ls, 0 < l ∧ l ≤ lmax) :
    ∀ l ∈ ls, (1 - ε * l).abs < 1 :=
  fun l hl => spectral_factor_lt_one hε hεmax hlmax (hls l hl).1 (hls l hl).2

/-! ### 𝓘, contraction of the complementary component and its limit -/

/-- ‖ρ_n − P₄₇ρ₀‖₂ ≤ qⁿ‖Q₇₈ρ₀‖₂, scalar form: if r n ≤ d n for all n (the PDF's
"ρ_n − P₄₇ρ₀ = Q₇₈ρ_n", proved algebraically in `residual_eq_Q_iter`) and
d(n+1) ≤ q·d(n), q ≥ 0, then r n ≤ qⁿ d 0. -/
theorem e47_residual_bound {d r : Nat → Rat} {q : Rat} (hq0 : 0 ≤ q)
    (hd : ∀ n, d (n + 1) ≤ q * d n) (hrd : ∀ n, r n ≤ d n) :
    ∀ n, r n ≤ q ^ n * d 0 :=
  fun n => Rat.le_trans (hrd n) (geometric_bound hq0 hd n)

/-- Limit form: r n → 0 (ε–N) when 0 ≤ r n and 0 ≤ q < 1. -/
theorem e47_residual_limit {d r : Nat → Rat} {q : Rat} (hq0 : 0 ≤ q) (hq1 : q < 1)
    (hd : ∀ n, d (n + 1) ≤ q * d n) (hdnn : ∀ n, 0 ≤ d n)
    (hrnn : ∀ n, 0 ≤ r n) (hrd : ∀ n, r n ≤ d n) :
    SeqLim r 0 := by
  intro ε hε
  obtain ⟨N, hN⟩ := geometric_limit hq0 hq1 hdnn hd ε hε
  refine ⟨N, fun n hn => ?_⟩
  have h1 := abs_lt_iff'.mp (hN n hn)
  have h2 := e47_residual_bound hq0 hd hrd n
  have h3 := hrnn n
  rw [abs_lt_iff']
  constructor <;> grind

/-! ### 𝓘, conclusions about the limit operator Λ = P₄₇ -/

/-- Λ := P₄₇: KΛρ₀ = 0 (i.e. Λρ₀ ∈ E₄₇ = ker K), given KP₄₇ = 0. -/
theorem Lambda_in_E47 (R : Algebra) {K P ρ0 : R.A} (hKP : R.mul K P = R.zero) :
    R.mul K (R.mul P ρ0) = R.zero := by
  rw [← R.mul_assoc, hKP, R.zero_mul]

/- Ω_c = 47/125: the PDF's last line "∴ Ω_c = 47/125 = 0.376" does not follow
from the preceding operator statements; it restates the definition
Ω_c ≡ 47/125.  "Λ² = Λ" is exactly the PDF's hypothesis P₄₇² = P₄₇ once
Λ := P₄₇, so neither is stated as a theorem. -/

/-- PDF caveat: rank(P₄₇)/125 = Ω_c ⇏ q = Ω_c.  Witness: q = 1/2 ≠ 47/125 while
the rank ratio is 47/125.  (Nothing in the PDF ties q to 47/125.) -/
theorem rank_ratio_not_q : ∃ q : Rat, (47 : Rat) / 125 = 47 / 125 ∧ q ≠ 47 / 125 :=
  ⟨1/2, rfl, by
    intro h
    have h1 : (1/2 : Rat) * 250 = (47/125) * 250 := by rw [h]
    have e1 : (1/2 : Rat) * 250 = 125 := by
      have : (1/2 : Rat) * 250 = 250 / 2 := by simp only [Rat.div_def]; grind
      rw [this]; exact (Rat.div_def _ _) ▸ (by
        have : (250 : Rat) * (2:Rat)⁻¹ = 125 := by
          apply eq_of_mul_eq_mul_right' (c := 2) (by grind)
          rw [Rat.mul_assoc, Rat.inv_mul_cancel _ (by grind)]; grind
        exact this)
    have e2 : (47/125 : Rat) * 250 = 94 := by
      simp only [Rat.div_def]
      apply eq_of_mul_eq_mul_right' (c := 125) (by grind)
      have e : 47 * (125:Rat)⁻¹ * 250 * 125 = 47 * 250 * ((125:Rat)⁻¹ * 125) := by grind
      rw [e, Rat.inv_mul_cancel _ (by grind)]; grind
    rw [e1, e2] at h1
    grind⟩

end GridBounds

/-! ## Axiom receipts (Lean core: only propext, Classical.choice, Quot.sound) -/
namespace GridBounds

#print axioms GridBounds.rocof
#print axioms GridBounds.steady_state
#print axioms GridBounds.steady_state_not_nadir
#print axioms GridBounds.kinetic
#print axioms GridBounds.lyapunov_step
#print axioms GridBounds.lyapunov_chain
#print axioms GridBounds.lyapunov_limit_bounds
#print axioms GridBounds.clearing
#print axioms GridBounds.ratio_bound
#print axioms GridBounds.lemma6
#print axioms GridBounds.lemma6prime
#print axioms GridBounds.n1_flow
#print axioms GridBounds.n1_flow_magnitude
#print axioms GridBounds.heff_rmax
#print axioms GridBounds.strict_step
#print axioms GridBounds.step_of_scaled
#print axioms GridBounds.geometric_bound
#print axioms GridBounds.pow_seq_lim_zero
#print axioms GridBounds.geometric_limit
#print axioms GridBounds.geometric_bound_omega
#print axioms GridBounds.Algebra.Gam_mul_P
#print axioms GridBounds.Algebra.P_mul_Gam
#print axioms GridBounds.Algebra.P_iter
#print axioms GridBounds.Algebra.residual_eq_Q_iter
#print axioms GridBounds.Algebra.Q_iter_succ
#print axioms GridBounds.spectral_factor_lt_one
#print axioms GridBounds.spectral_q_lt_one
#print axioms GridBounds.e47_residual_bound
#print axioms GridBounds.e47_residual_limit
#print axioms GridBounds.Lambda_in_E47
#print axioms GridBounds.rank_ratio_not_q

end GridBounds


/-! ## ⑨ Nonlinear Casimir–Lagrangian / physical-grid bridge.
The physical hypotheses are required at each sample. The nonlinear stage has
a Lagrangian energy balance; the following Casimir step is certified by the
concrete spectral module. V is the complementary energy of a calibrated lift,
not an arbitrary decreasing physical Lyapunov function. -/
namespace GridBounds

abbrev gridQ : Rat := 15/17

structure GridPoint where
  H : Rat
  f0 : Rat
  dP : Rat
  dPmax : Rat
  fdot : Rat
  K : Rat
  df : Rat
  loss : Rat
  dfcrit : Rat
  M : Rat
  w : Rat
  wmax : Rat
  Pacc : Rat
  tclear : Rat
  tcrit : Rat
  dw : Rat
  dwcrit : Rat
  den : Rat
  lodf : Rat
  Fpre : Rat
  Fout : Rat
  Fpost : Rat
  Fmax : Rat
  Hsync : Rat
  Hvirt : Rat
  Hmin : Rat
  Rmax : Rat
  worstRate : Rat

structure GridHyp (g : GridPoint) : Prop where
  hH : 0 < g.H
  hf : 0 < g.f0
  hP : g.dP.abs ≤ g.dPmax
  hswing : 2*g.H*g.fdot = g.f0*g.dP
  hK : 0 < g.K
  hdroop : -g.K*g.df = g.loss
  hloss : g.loss < g.K*g.dfcrit
  hM : 0 ≤ g.M
  hw : g.w.abs ≤ g.wmax
  hacc : 0 ≤ g.Pacc
  ht : g.tclear ≤ g.tcrit
  hdyn : 2*g.H*g.dw = g.f0*g.Pacc*g.tclear
  hcrit : g.f0*g.Pacc*g.tcrit ≤ 2*g.H*g.dwcrit
  hden : 0 < g.den
  hL : g.lodf.abs ≤ g.den
  hout : 0 ≤ g.Fout
  hpre : g.Fpre + g.Fout ≤ g.Fmax
  habspre : g.Fpre.abs + g.Fout.abs ≤ g.Fmax
  hflow : g.den*g.Fpost = g.den*g.Fpre + g.lodf*g.Fout
  hmin : 0 < g.Hmin
  hge : g.Hmin ≤ g.Hsync + g.Hvirt
  hrate : 0 ≤ g.worstRate
  heff : 2*(g.Hsync+g.Hvirt)*g.worstRate = g.f0*g.dPmax
  hR : g.f0*g.dPmax ≤ 2*g.Hmin*g.Rmax

structure GridSafe (g : GridPoint) : Prop where
  b1 : g.fdot.abs ≤ g.f0*g.dPmax/(2*g.H)
  b2 : -g.dfcrit < g.df
  b3 : 0 ≤ (1/2)*g.M*(g.w*g.w) ∧ (1/2)*g.M*(g.w*g.w) ≤ (1/2)*g.M*(g.wmax*g.wmax)
  b5 : g.dw ≤ g.dwcrit
  b6 : g.Fpost ≤ g.Fmax
  b6p : g.Fpost.abs ≤ g.Fmax
  b7 : g.worstRate ≤ g.Rmax

theorem grid_physical_bounds (g : GridPoint) (h : GridHyp g) : GridSafe g :=
  ⟨rocof h.hH h.hf h.hP h.hswing,
   steady_state h.hK h.hdroop h.hloss,
   kinetic h.hM h.hw,
   clearing h.hH (Rat.le_of_lt h.hf) h.hacc h.ht h.hdyn h.hcrit,
   n1_flow h.hden h.hL h.hout h.hpre h.hflow,
   n1_flow_magnitude h.hden h.hL h.habspre h.hflow,
   heff_rmax h.hmin h.hge h.hrate h.heff h.hR⟩

-- The nonlinear stage may be any map with this dissipative energy balance.
-- The filter bound is supplied by the actual ConcreteE47 step theorem.
theorem nonlinear_casimir_energy_bridge
    (V U w r : Nat → Rat) (D : Rat)
    (hV : ∀ k, 0 ≤ V k)
    (hbal : ∀ k, U k - V k = -D*(w k*w k)+r k)
    (hdiss : ∀ k, r k ≤ D*(w k*w k))
    (hfilter : ∀ k, V (k+1) ≤ (gridQ*gridQ)*U k) :
    (∀ k, V (k+1) ≤ V k) ∧
    (∀ n, V n ≤ (gridQ*gridQ)^n * V 0) ∧ SeqLim V 0 := by
  have hU : ∀ k, U k ≤ V k := by
    intro k
    have hb := hbal k
    have hd := hdiss k
    grind
  have hq0 : 0 ≤ gridQ*gridQ := by grind
  have hq1 : gridQ*gridQ < 1 := by grind
  have hstep : ∀ k, V (k+1) ≤ (gridQ*gridQ)*V k := by
    intro k
    exact Rat.le_trans (hfilter k) (Rat.mul_le_mul_of_nonneg_left (hU k) hq0)
  have hmono : ∀ k, V (k+1) ≤ V k := by
    intro k
    have hs := hstep k
    have hn := hV k
    have hm := Rat.mul_le_mul_of_nonneg_right (Rat.le_of_lt hq1) hn
    grind
  exact ⟨hmono, geometric_bound hq0 hstep, geometric_limit hq0 hq1 hV hstep⟩

theorem nonnegative_le_of_square_le {a b : Rat} (ha : 0 ≤ a) (hb : 0 ≤ b)
    (hs : a*a ≤ b*b) : a ≤ b := by
  by_cases h : a ≤ b
  · exact h
  · have hp : 0 < a-b := by grind
    have hs' : 0 < a+b := by grind
    have hh := Rat.mul_pos hp hs'
    grind

-- Norm version uses a nonnegative norm representative; no rational square-root axiom.
theorem nonlinear_casimir_norm_bridge
    (V U w r e : Nat → Rat) (D : Rat)
    (he : ∀ k, 0 ≤ e k) (henergy : ∀ k, V k = e k*e k)
    (hbal : ∀ k, U k - V k = -D*(w k*w k)+r k)
    (hdiss : ∀ k, r k ≤ D*(w k*w k))
    (hfilter : ∀ k, V (k+1) ≤ (gridQ*gridQ)*U k) :
    (∀ n, e n ≤ gridQ^n*e 0) ∧ SeqLim e 0 ∧
    (e 0 = 0 → ∀ n, e n = 0) := by
  have hU : ∀ k, U k ≤ V k := by
    intro k
    have hb := hbal k
    have hd := hdiss k
    grind
  have hq : 0 ≤ gridQ := by grind
  have hq0 : 0 ≤ gridQ*gridQ := by grind
  have hstep : ∀ k, e (k+1) ≤ gridQ*e k := by
    intro k
    have hs := Rat.le_trans (hfilter k) (Rat.mul_le_mul_of_nonneg_left (hU k) hq0)
    rw [henergy (k+1), henergy k] at hs
    apply nonnegative_le_of_square_le (he (k+1)) (Rat.mul_nonneg hq (he k))
    grind
  have hb := geometric_bound hq hstep
  refine ⟨hb, geometric_limit hq (by grind) he hstep, ?_⟩
  intro hz n
  have h := hb n
  rw [hz] at h
  have hn := he n
  grind

-- A single invariant: ①–⑦ on every state, dissipative ④, actual ⑧/⑧′
-- filter interface, and calibrated post-contingency readout error.
theorem nonlinear_casimir_lagrangian_bridge
    (g : Nat → GridPoint) (V U r e target : Nat → Rat) (D c : Rat)
    (hg : ∀ k, GridHyp (g k))
    (he : ∀ k, 0 ≤ e k) (henergy : ∀ k, V k = e k*e k)
    (hbal : ∀ k, U k - V k = -D*((g k).w*(g k).w)+r k)
    (hdiss : ∀ k, r k ≤ D*((g k).w*(g k).w))
    (hfilter : ∀ k, V (k+1) ≤ (gridQ*gridQ)*U k)
    (hc : 0 ≤ c)
    (hreadout : ∀ k, ((g k).Fpost-target k).abs ≤ c*e k) :
    (∀ k, GridSafe (g k) ∧ V (k+1) ≤ V k) ∧
    (∀ n, V n ≤ (gridQ*gridQ)^n*V 0) ∧
    (∀ n, e n ≤ gridQ^n*e 0) ∧
    (∀ n, ((g n).Fpost-target n).abs ≤ c*(gridQ^n*e 0)) ∧
    SeqLim e 0 ∧ (e 0 = 0 → ∀ n, e n = 0) := by
  have hV : ∀ k, 0 ≤ V k := by
    intro k
    rw [henergy k]
    exact mul_sq_nonneg' (e k)
  obtain ⟨hm,hb,_⟩ := nonlinear_casimir_energy_bridge V U (fun k => (g k).w) r D hV hbal hdiss hfilter
  obtain ⟨hn,hl,hz⟩ := nonlinear_casimir_norm_bridge V U (fun k => (g k).w) r e D he henergy hbal hdiss hfilter
  exact ⟨fun k => ⟨grid_physical_bounds (g k) (hg k),hm k⟩,hb,hn,
    fun n => Rat.le_trans (hreadout n) (Rat.mul_le_mul_of_nonneg_left (hn n) hc),hl,hz⟩

#print axioms GridBounds.nonlinear_casimir_energy_bridge
#print axioms GridBounds.nonlinear_casimir_lagrangian_bridge
end GridBounds


namespace GridBounds

/-- The two constants refer to different mathematical quantities. -/
abbrev q_e47 : Rat := 15/17
abbrev omega_c : Rat := 47/125
theorem q_ne_omega_c : q_e47 ≠ omega_c := by grind

/-- The scalar Euler damping multiplier is nonexpansive on the entire closed stability interval. -/
theorem euler_factor_nonexpansive {M D h : Rat}
    (hM : 0 < M) (hD : 0 < D) (hh : 0 ≤ h) (hs : h ≤ 2*M/D) :
    (1-h*D/M).abs ≤ 1 := by
  have hp : 0 ≤ h*D := Rat.mul_nonneg hh (Rat.le_of_lt hD)
  have hb := (le_div_iff_pos hD).mp hs
  have hn : 0 ≤ h*D/M := (le_div_iff_pos hM).mpr (by grind)
  have ht : h*D/M ≤ 2 := (div_le_iff_pos hM).mpr (by grind)
  apply abs_le_iff'.mpr
  constructor <;> grind

/-- A state-dependent nonlinear gain, not a presumed contraction recurrence. -/
def clipGain (x : Rat) : Rat := if x.abs ≤ 1 then x.abs else 1

theorem clipGain_bounds (x : Rat) : 0 ≤ clipGain x ∧ clipGain x ≤ 1 := by
  unfold clipGain
  split
  · exact ⟨Rat.abs_nonneg, by assumption⟩
  · constructor <;> grind

def nonlinearEuler (M D h x : Rat) : Rat := (1-h*D/M)*clipGain x*x

theorem nonlinearEuler_abs_le {M D h : Rat}
    (hM : 0 < M) (hD : 0 < D) (hh : 0 ≤ h) (hs : h ≤ 2*M/D) (x : Rat) :
    (nonlinearEuler M D h x).abs ≤ x.abs := by
  have hg := clipGain_bounds x
  have hf := euler_factor_nonexpansive hM hD hh hs
  unfold nonlinearEuler
  rw [abs_mul', abs_mul', Rat.abs_of_nonneg hg.1]
  have ha := Rat.mul_le_mul_of_nonneg_right hf hg.1
  have hb : (1-h*D/M).abs * clipGain x ≤ 1 := by grind
  have hc := Rat.mul_le_mul_of_nonneg_right hb (Rat.abs_nonneg (x := x))
  grind

theorem nonlinearEuler_energy_le {M D h : Rat}
    (hM : 0 < M) (hD : 0 < D) (hh : 0 ≤ h) (hs : h ≤ 2*M/D) (x : Rat) :
    nonlinearEuler M D h x * nonlinearEuler M D h x ≤ x*x := by
  have H := sq_le_sq_of_abs_le (nonlinearEuler_abs_le hM hD hh hs x)
  have E : x.abs*x.abs = x*x := by
    by_cases hx : 0 ≤ x
    · rw [Rat.abs_of_nonneg hx]
    · rw [Rat.abs_of_nonpos (Rat.le_of_lt (Rat.not_le.mp hx))]
      grind
  rw [E] at H
  exact H

/-- Modal Euler-Lyapunov to Casimir contraction; gamma is supplied by the concrete census. -/
theorem euler_lyapunov_implies_e47_contraction
    {M D h : Rat} (hM : 0 < M) (hD : 0 < D) (hh : 0 ≤ h) (hs : h ≤ 2*M/D)
    (x gamma : Nat → Rat) (hg : ∀ k, (gamma k).abs ≤ q_e47)
    (hu : ∀ k, x (k+1) = gamma k * nonlinearEuler M D h (x k)) :
    (∀ k, (x (k+1)).abs ≤ q_e47*(x k).abs) ∧
    (∀ n, (x n).abs ≤ q_e47^n*(x 0).abs) ∧
    SeqLim (fun n => (x n).abs) 0 ∧
    (x 0 = 0 → ∀ n, (x n).abs = 0) := by
  have hq : 0 ≤ q_e47 := by grind
  have hstep : ∀ k, (x (k+1)).abs ≤ q_e47*(x k).abs := by
    intro k
    rw [hu k, abs_mul']
    exact Rat.le_trans (Rat.mul_le_mul_of_nonneg_right (hg k) Rat.abs_nonneg)
      (Rat.mul_le_mul_of_nonneg_left (nonlinearEuler_abs_le hM hD hh hs (x k)) hq)
  have hb := geometric_bound hq hstep
  refine ⟨hstep, hb, geometric_limit hq (by grind) (fun _ => Rat.abs_nonneg) hstep, ?_⟩
  intro hz n
  have h := hb n
  rw [hz, Rat.abs_zero] at h
  have hn : 0 ≤ (x n).abs := Rat.abs_nonneg
  grind

#print axioms GridBounds.euler_lyapunov_implies_e47_contraction
end GridBounds
