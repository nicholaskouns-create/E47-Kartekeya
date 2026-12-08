/-
  Accelerated π brackets — the rational half of the theorem published at
  website/interfaces/city-edge/brouncker/advantage/ (FORMALISM.md).

    t₀ = 1,   tₖ₊₁ = tₖ·(k+1)/(2k+3),   Lₙ = 2∑ₖ₌₀ⁿ tₖ,   Uₙ = Lₙ + 4tₙ₊₁.

  Proved here in exact rationals (core Lean, no Mathlib): positivity,
  0 < tₖ₊₁ < tₖ/2, the closed form tₖ·(2k+1)!! = k!, Lₙ strictly increasing,
  Uₙ strictly decreasing, nested brackets, every Lₘ below every Uₙ, the
  finite tail bound Lₘ − Lₙ < 4tₙ₊₁, the exact width Uₙ − Lₙ = 4tₙ₊₁, and
  4tₙ₊₁·2ⁿ ≤ 2 (width ≤ 2·2⁻ⁿ). The identification 2∑tₖ = π is the integral
  argument in FORMALISM.md (Euler's series π/2 = ∑ k!/(2k+1)!!).
-/
namespace QuinaryPi

/-- The step ratio rₖ = (k+1)/(2k+3). -/
def r (k : Nat) : Rat := ((k : Rat) + 1) / (2 * (k : Rat) + 3)

def t : Nat → Rat
  | 0 => 1
  | k + 1 => t k * r k

def L : Nat → Rat
  | 0 => 2
  | n + 1 => L n + 2 * t (n + 1)

def U (n : Nat) : Rat := L n + 4 * t (n + 1)

def fact : Nat → Nat
  | 0 => 1
  | k + 1 => (k + 1) * fact k

/-- (2k+1)!! = 1·3·5⋯(2k+1). -/
def oddfact : Nat → Nat
  | 0 => 1
  | k + 1 => (2 * k + 3) * oddfact k

theorem den_pos (k : Nat) : (0 : Rat) < 2 * (k : Rat) + 3 := by
  have := @Rat.natCast_nonneg k; grind

theorem r_pos (k : Nat) : 0 < r k := by
  unfold r
  rw [Rat.lt_div_iff (den_pos k)]
  have := @Rat.natCast_nonneg k; grind

theorem r_lt_half (k : Nat) : r k < 1 / 2 := by
  unfold r
  rw [Rat.div_lt_iff (den_pos k)]
  grind

theorem r_mul_den (k : Nat) : r k * (2 * (k : Rat) + 3) = (k : Rat) + 1 := by
  unfold r
  exact Rat.div_mul_cancel (by have := den_pos k; grind)

theorem t_pos (k : Nat) : 0 < t k := by
  induction k with
  | zero => simp only [t]; decide
  | succ k ih => simp only [t]; exact Rat.mul_pos ih (r_pos k)

/-- 0 < tₖ₊₁ < tₖ/2: each term is less than half the one before. -/
theorem t_ratio (k : Nat) : 0 < t (k + 1) ∧ 2 * t (k + 1) < t k := by
  refine ⟨t_pos (k + 1), ?_⟩
  have h := Rat.mul_lt_mul_of_pos_left (r_lt_half k) (t_pos k)
  simp only [t]
  grind

/-- Closed form tₖ = k!/(2k+1)!!, cross-multiplied. -/
theorem t_closed (k : Nat) : t k * (oddfact k : Rat) = (fact k : Rat) := by
  induction k with
  | zero => simp [t, oddfact, fact]
  | succ k ih =>
    have hr := r_mul_den k
    simp only [t, oddfact, fact, Rat.natCast_mul, Rat.natCast_add]
    have e : t k * r k * ((2 : Nat) * (k : Rat) + (3 : Nat) : Rat) * (oddfact k : Rat)
        = (t k * (oddfact k : Rat)) * (r k * (2 * (k : Rat) + 3)) := by grind
    grind

theorem width (n : Nat) : U n - L n = 4 * t (n + 1) := by
  simp only [U]; grind

theorem L_step (n : Nat) : L n < L (n + 1) := by
  have := t_pos (n + 1); simp only [L]; grind

theorem U_step (n : Nat) : U (n + 1) < U n := by
  have := (t_ratio (n + 1)).2
  simp only [U, L]; grind

theorem L_lt_U (n : Nat) : L n < U n := by
  have := t_pos (n + 1); simp only [U]; grind

/-- Nested brackets: for n ≤ m, [Lₘ, Uₘ] ⊆ [Lₙ, Uₙ]. -/
theorem nested (n d : Nat) : L n ≤ L (n + d) ∧ U (n + d) ≤ U n := by
  induction d with
  | zero => simp
  | succ d ih =>
    have h1 := L_step (n + d)
    have h2 := U_step (n + d)
    rw [← Nat.add_assoc]
    grind

/-- Every lower bound lies below every upper bound. -/
theorem bracket (n m : Nat) : L m < U n := by
  rcases Nat.le_total n m with h | h
  · obtain ⟨d, rfl⟩ := Nat.exists_eq_add_of_le h
    have := nested n d; have := L_lt_U (n + d); grind
  · obtain ⟨d, rfl⟩ := Nat.exists_eq_add_of_le h
    have := nested m d; have := L_lt_U (m + d); grind

/-- Finite tail bound: 2∑ₖ₌ₙ₊₁ᵐ tₖ = Lₘ − Lₙ < 4tₙ₊₁ for every m ≥ n. -/
theorem tail (n d : Nat) : L (n + d) - L n < 4 * t (n + 1) := by
  have := bracket n (n + d); simp only [U] at this; grind

theorem pow_pos (k : Nat) : (0 : Rat) < (2 : Rat) ^ k := by
  induction k with
  | zero => decide
  | succ k ih => rw [Rat.pow_succ]; grind

/-- tₖ ≤ 2⁻ᵏ, written tₖ·2ᵏ ≤ 1. -/
theorem t_le_pow (k : Nat) : t k * (2 : Rat) ^ k ≤ 1 := by
  induction k with
  | zero => simp [t]
  | succ k ih =>
    have h := Rat.mul_lt_mul_of_pos_right (t_ratio k).2 (pow_pos k)
    rw [Rat.pow_succ]
    grind

/-- Width bound: Uₙ − Lₙ = 4tₙ₊₁ ≤ 2·2⁻ⁿ, written 4tₙ₊₁·2ⁿ ≤ 2. -/
theorem width_le (n : Nat) : 4 * t (n + 1) * (2 : Rat) ^ n ≤ 2 := by
  have h := t_le_pow (n + 1)
  rw [Rat.pow_succ] at h
  grind

#print axioms t_ratio
#print axioms t_closed
#print axioms nested
#print axioms bracket
#print axioms tail
#print axioms width
#print axioms width_le
end QuinaryPi
