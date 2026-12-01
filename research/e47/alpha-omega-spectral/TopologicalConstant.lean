import Mathlib
namespace TopologicalConstant
def harmonic : ℕ → ℚ
  | 0 => 0
  | n+1 => harmonic n + 1 / ((n+1 : ℕ) : ℚ)
def coeff (n : ℕ) : ℚ :=
  (n : ℚ)^2 * (harmonic (2*n) - harmonic n) + (n : ℚ)/8
def coupling (n : ℕ) : ℚ := (78/125 : ℚ) * coeff n
theorem per_state : (5/8 : ℚ)/125 = 1/200 := by norm_num
theorem base : coupling 1 = 39/100 := by native_decide
theorem winding_two : coeff 2 = 31/12 := by native_decide
theorem winding_three : coeff 3 = 237/40 := by native_decide
theorem winding_four : coeff 4 = 2237/210 := by native_decide
theorem winding_five : coeff 5 = 4225/252 := by native_decide
theorem winding_six : coeff 6 = 37369/1540 := by native_decide
end TopologicalConstant
