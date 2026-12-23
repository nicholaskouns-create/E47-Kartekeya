import Mathlib

/-!
# E₄₇ · The selector at rest, the balance of the complement, and the flock

Casimir spectrum of V₂⊗V₂⊗V₂: λ = 0, 2, 6, 12, 20, 30, 42 with
multiplicities 1, 9, 25, 28, 27, 22, 13. Every statement is closed by a proof;
no placeholder and no new axiom is used.
-/

namespace E47RestBalance

/-- the selector polynomial evaluated on a Casimir eigenvalue -/
def k (l : ℤ) : ℤ := (l - 6) * (l - 30)

/-- the Gauss two-point polynomial (x − 9)(x − 34) -/
def g (l : ℤ) : ℤ := l * l - 43 * l + 306

/-! ## I · moments -/

theorem moments :
    (1 + 9 + 25 + 28 + 27 + 22 + 13 : ℤ) = 125 ∧
    (0*1 + 2*9 + 6*25 + 12*28 + 20*27 + 30*22 + 42*13 : ℤ) = 2250 ∧
    (0*1 + 4*9 + 36*25 + 144*28 + 400*27 + 900*22 + 1764*13 : ℤ) = 58500 := by
  norm_num

theorem mu_sigma : (2250 : ℤ) = 18 * 125 ∧ (58500 : ℤ) * 125 - 2250 * 2250 = 144 * 125 * 125 := by
  norm_num

/-! ## II · the selector is trace-free, and least squares picks other nodes -/

theorem trace_K_zero :
    1 * k 0 + 9 * k 2 + 25 * k 6 + 28 * k 12 + 27 * k 20 + 22 * k 30 + 13 * k 42 = 0 := by
  unfold k; norm_num

theorem gauss_nodes :
    1 * g 0 + 9 * g 2 + 25 * g 6 + 28 * g 12 + 27 * g 20 + 22 * g 30 + 13 * g 42 = 0 ∧
    1*0 * g 0 + 9*2 * g 2 + 25*6 * g 6 + 28*12 * g 12 + 27*20 * g 20 + 22*30 * g 30
      + 13*42 * g 42 = 0 := by
  unfold g; norm_num

/-- Theorem 6A · the selector at rest. In u = a − μ, v = b − μ the real stationary points of
(a−μ)² + (b−μ)² on the trace-free set (a−μ)(b−μ) = −σ² are exactly (σ, −σ) and (−σ, σ). -/
theorem selector_at_rest (s u v l : ℝ) (hs : 0 < s)
    (h1 : 2 * u + l * v = 0) (h2 : 2 * v + l * u = 0) (hc : u * v = -s ^ 2) :
    (u = s ∧ v = -s) ∨ (u = -s ∧ v = s) := by
  have hsq : (u - v) * (u + v) = 0 := by linear_combination (u * h1 - v * h2) / 2
  rcases mul_eq_zero.mp hsq with h | h
  · have hv : v = u := by linarith
    rw [hv] at hc
    exfalso
    nlinarith [sq_nonneg u, pow_pos hs 2]
  · have hv : v = -u := by linarith
    rw [hv] at hc
    have hq : (u - s) * (u + s) = 0 := by linear_combination -hc
    rcases mul_eq_zero.mp hq with h' | h'
    · left; constructor <;> linarith
    · right; constructor <;> linarith

/-! ## III · the balance of the complement -/

theorem balance :
    1 * k 0 + 9 * k 2 + 13 * k 42 = 6804 ∧ 28 * k 12 + 27 * k 20 = -6804 ∧
    k 6 = 0 ∧ k 30 = 0 := by
  unfold k; norm_num

/-! ## IV · the flock -/

/-- three distinct nodes determine three multiplicities -/
theorem flock_unique (a b c x y z : ℝ) (hab : a ≠ b) (hac : a ≠ c) (hbc : b ≠ c)
    (h0 : x + y + z = 0) (h1 : a * x + b * y + c * z = 0)
    (h2 : a ^ 2 * x + b ^ 2 * y + c ^ 2 * z = 0) :
    x = 0 ∧ y = 0 ∧ z = 0 := by
  have ex : x * ((a - b) * (a - c)) = 0 := by
    linear_combination h2 - (b + c) * h1 + b * c * h0
  have ey : y * ((b - a) * (b - c)) = 0 := by
    linear_combination h2 - (a + c) * h1 + a * c * h0
  have ez : z * ((c - a) * (c - b)) = 0 := by
    linear_combination h2 - (a + b) * h1 + a * b * h0
  refine ⟨?_, ?_, ?_⟩
  · exact (mul_eq_zero.mp ex).resolve_right
      (mul_ne_zero (sub_ne_zero.mpr hab) (sub_ne_zero.mpr hac))
  · exact (mul_eq_zero.mp ey).resolve_right
      (mul_ne_zero (sub_ne_zero.mpr hab.symm) (sub_ne_zero.mpr hbc))
  · exact (mul_eq_zero.mp ez).resolve_right
      (mul_ne_zero (sub_ne_zero.mpr hac.symm) (sub_ne_zero.mpr hbc.symm))

/-- four hidden sectors cannot be recovered: a second flock with the same three totals -/
theorem second_flock :
    (7 + 1 + 31 + 26 : ℤ) = 1 + 9 + 28 + 27 ∧
    (0*7 + 2*1 + 12*31 + 20*26 : ℤ) = 0*1 + 2*9 + 12*28 + 20*27 ∧
    (0*7 + 4*1 + 144*31 + 400*26 : ℤ) = 0*1 + 4*9 + 144*28 + 400*27 := by
  norm_num

/-! ## V · the η law -/

/-- along any kernel-preserving step, I·C = a gives η = N/I² = −1/C₁ -/
theorem eta_law (a c0 c1 : ℝ) (ha : a ≠ 0) (h0 : c0 ≠ 0) (h1 : c1 ≠ 0) (hne : c1 ≠ c0) :
    ((a / c1 - a / c0) / (c1 - c0)) * (a / c0) / ((a / c0) * (a / c0)) = -(1 / c1) := by
  have hd : c1 - c0 ≠ 0 := sub_ne_zero.mpr hne
  field_simp
  ring

end E47RestBalance
