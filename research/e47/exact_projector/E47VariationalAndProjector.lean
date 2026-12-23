-- E47VariationalAndProjector.lean
-- Lean 4 core-only: no Mathlib, no custom axioms.
import Lean
namespace E47Certificate

theorem variational_bound (a b e : Int) (_ha : 0 ≤ a) (_hb : 0 ≤ b)
    (he : 11664 * b ≤ e) :
    5832 * (a + b) ≤ e + 5832 * (a - b) := by omega

theorem variational_unique (a b e : Int) (ha : 0 ≤ a) (hb : 0 ≤ b)
    (he : 11664 * b ≤ e) (hz : e + 5832 * (a - b) = 0) :
    a = 0 ∧ b = 0 := by omega

theorem minimum_value : (-(5832 : Int) * 47) = -274104 := by decide
def N_P (x : Int) : Int :=
  x * (x - 2) * (x - 12) * (x - 20) * (x - 31) * (x - 42)
def K_poly (x : Int) : Int := (x - 6) * (x - 30)
def R_quot (x : Int) : Int :=
  -x*x*x*x + 71*x*x*x - 1352*x*x + 5488*x + 10080

def fact : Nat → Nat
  | 0 => 1
  | n + 1 => (n + 1) * fact n
theorem normalizer_eq :
    (1814400 : Int) = ((fact 10 / 2 : Nat) : Int) := by decide

-- Pure coefficient certificate: the polynomial identity is universally
-- valid in every commutative ring because all coefficients agree.
abbrev Poly := List Int
def padd : Poly → Poly → Poly
  | [], ys => ys
  | xs, [] => xs
  | x :: xs, y :: ys => (x+y) :: padd xs ys
def pscale (n : Int) (p : Poly) : Poly := p.map (fun y => n*y)
def pmul : Poly → Poly → Poly
  | [], _ => []
  | x :: xs, ys => padd (pscale x ys) (0 :: pmul xs ys)
def pfactor (n : Int) : Poly := [-n, 1]
def pN : Poly := pmul (pmul (pmul (pmul (pmul [0,1] (pfactor 2))
  (pfactor 12)) (pfactor 20)) (pfactor 31)) (pfactor 42)
def pK : Poly := pmul (pfactor 6) (pfactor 30)
def pR : Poly := [10080,5488,-1352,71,-1]
def pDen : Poly := [1814400,0,0,0,0,0,0]
def pIdentity : Poly := padd pN (pmul pK pR)
theorem projector_complement_coefficients : pIdentity = pDen := by decide

-- Direct integer implication obtained from the fact that K(x)=0 forces
-- x=6 or x=30 over the integers.
theorem ker_K_implies_im_P (x : Int) (hK : K_poly x = 0) :
    N_P x = 1814400 := by
  unfold K_poly at hK
  rcases Int.mul_eq_zero.mp hK with h6 | h30
  · have hx : x = 6 := by omega
    subst x
    decide
  · have hx : x = 30 := by omega
    subst x
    decide

theorem projector_spectrum_idempotent :
    ([0,2,6,12,20,30,42] : List Int).all
      (fun x => decide (N_P x * N_P x = 1814400 * N_P x)) = true := by
  decide

theorem normalization_at_6 : N_P 6 = 1814400 := by decide
theorem normalization_at_30 : N_P 30 = 1814400 := by decide
end E47Certificate

#print axioms E47Certificate.variational_bound
#print axioms E47Certificate.variational_unique
#print axioms E47Certificate.projector_complement_coefficients
#print axioms E47Certificate.ker_K_implies_im_P
#print axioms E47Certificate.projector_spectrum_idempotent
