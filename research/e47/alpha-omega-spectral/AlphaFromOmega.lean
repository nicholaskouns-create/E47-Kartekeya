/- Alpha from Omega. Nicholas Shane Kouns, DO - AIMS Research Institute.
   Lean 4 with Mathlib. Lie algebra, census, moments, volume of SU(2), coupling, variation. -/
import Mathlib

namespace AlphaFromOmega
open Real

/-! ## 1. The Lie algebra, in integers -/
abbrev M5 := Matrix (Fin 5) (Fin 5) ℤ
def H : M5 := !![4,0,0,0,0; 0,2,0,0,0; 0,0,0,0,0; 0,0,0,-2,0; 0,0,0,0,-4]
def E : M5 := !![0,4,0,0,0; 0,0,3,0,0; 0,0,0,2,0; 0,0,0,0,1; 0,0,0,0,0]
def F : M5 := !![0,0,0,0,0; 1,0,0,0,0; 0,2,0,0,0; 0,0,3,0,0; 0,0,0,4,0]

set_option maxRecDepth 20000 in
theorem bracket_HE : H * E - E * H = (2 : ℤ) • E := by decide
set_option maxRecDepth 20000 in
theorem bracket_HF : H * F - F * H = (-2 : ℤ) • F := by decide
set_option maxRecDepth 20000 in
theorem bracket_EF : E * F - F * E = H := by decide
set_option maxRecDepth 20000 in
/-- 4C = H² + 2H + 4FE, with C = j(j+1) = 6 at j = 2. -/
theorem spin2_casimir : H * H + (2 : ℤ) • H + (4 : ℤ) • (F * E) = (24 : ℤ) • (1 : M5) := by decide

/-! ## 2. Census, moments, selector -/
def census : List (ℤ × ℤ) := [(0,1),(2,9),(6,25),(12,28),(20,27),(30,22),(42,13)]
def total (f : ℤ → ℤ) : ℤ := (census.map fun p => p.2 * f p.1).sum
theorem carrier : total (fun _ => 1) = 125 := by decide
theorem mean_18 : total (fun c => c) = 18 * 125 := by decide
theorem variance_144 : total (fun c => (c - 18) * (c - 18)) = 12 * 12 * 125 := by decide
theorem selector : (18 : ℤ) - 12 = 6 ∧ (18 : ℤ) + 12 = 30 := by decide
theorem kept : total (fun c => if (c - 6) * (c - 30) = 0 then 1 else 0) = 47 := by decide
theorem lost : total (fun c => if (c - 6) * (c - 30) = 0 then 0 else 1) = 78 := by decide

/-! ## 3. The volume of SU(2) -/
noncomputable def Vcap (x : ℝ) : ℝ := 2 * π * (x - sin x * cos x)
theorem Vcap_deriv (x : ℝ) : HasDerivAt Vcap (4 * π * (sin x * sin x)) x := by
  have h := ((hasDerivAt_id x).sub ((hasDerivAt_sin x).mul (hasDerivAt_cos x))).const_mul (2 * π)
  have e : 4 * π * (sin x * sin x) = 2 * π * (1 - (cos x * cos x + sin x * -sin x)) := by
    have s := sin_sq_add_cos_sq x
    linear_combination (2 * π) * s
  rw [e]; exact h
theorem volume_SU2 : Vcap 0 = 0 ∧ Vcap π = 2 * π ^ 2 := by
  constructor
  · simp [Vcap]
  · simp only [Vcap, sin_pi]; ring

/-! ## 4. The coupling -/
theorem two_sector_count :
    4 * π * (47 * (1 / (4 * π)) + 78 * ((1 + 2 * π ^ 2 / 125) / (4 * π))) = 125 + 156 * π ^ 2 / 125 := by
  have h : π ≠ 0 := pi_ne_zero
  field_simp; ring
theorem alpha_from_omega : 125 + Vcap π * (1 - 47 / 125) = 125 + 156 * π ^ 2 / 125 := by
  rw [volume_SU2.2]; ring
/-- L = -(z/4)F² with unit charge has e² = 1/z and α = e²/(4π). -/
theorem maxwell (z : ℝ) (hz : 0 < z) : ((z⁻¹) / (4 * π))⁻¹ = 4 * π * z := by
  have h : π ≠ 0 := pi_ne_zero
  have h' : z ≠ 0 := hz.ne'
  field_simp
  ring

/-! ## 5. The stationary radius -/
theorem stationary_radius (r w : ℝ) (hr : 0 < r) (h : 1 - 1 / r ^ 2 + w = 0) : r ^ 2 * (1 + w) = 1 := by
  have h' : w = 1 / r ^ 2 - 1 := by linarith
  have hr' : r ≠ 0 := hr.ne'
  rw [h']; field_simp

#print axioms volume_SU2
#print axioms maxwell
#print axioms stationary_radius
#print axioms alpha_from_omega
end AlphaFromOmega
