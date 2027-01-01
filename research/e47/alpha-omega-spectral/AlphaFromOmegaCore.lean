/- Alpha from Omega: the algebra, with no imports.
   Nicholas Shane Kouns, DO - AIMS Research Institute. Lean 4 core only. -/
namespace AlphaFromOmegaCore

/-! ## 1. su(2) on spin 2, in integers -/
abbrev Mat := List (List Int)
def rng : List Nat := [0,1,2,3,4]
def at' (a : Mat) (i j : Nat) : Int := (a.getD i []).getD j 0
def mk (f : Nat → Nat → Int) : Mat := rng.map fun i => rng.map fun j => f i j
def mul (a b : Mat) : Mat := mk fun i j => (rng.map fun k => at' a i k * at' b k j).foldl (· + ·) 0
def add (a b : Mat) : Mat := mk fun i j => at' a i j + at' b i j
def scale (c : Int) (a : Mat) : Mat := mk fun i j => c * at' a i j
def br (a b : Mat) : Mat := add (mul a b) (scale (-1) (mul b a))
def one : Mat := mk fun i j => if i = j then 1 else 0
def H : Mat := [[4,0,0,0,0],[0,2,0,0,0],[0,0,0,0,0],[0,0,0,-2,0],[0,0,0,0,-4]]
def E : Mat := [[0,4,0,0,0],[0,0,3,0,0],[0,0,0,2,0],[0,0,0,0,1],[0,0,0,0,0]]
def F : Mat := [[0,0,0,0,0],[1,0,0,0,0],[0,2,0,0,0],[0,0,3,0,0],[0,0,0,4,0]]
theorem bracket_HE : br H E = scale 2 E := by decide
theorem bracket_HF : br H F = scale (-2) F := by decide
theorem bracket_EF : br E F = H := by decide
/-- 4C = H² + 2H + 4FE, with C = j(j+1) = 6 at j = 2. -/
theorem spin2_casimir : add (add (mul H H) (scale 2 H)) (scale 4 (mul F E)) = scale 24 one := by decide

/-! ## 2. The three-spin census, counted from weights -/
def states : List Nat := List.range 125
def weight (s : Nat) : Nat := s / 25 + s / 5 % 5 + s % 5
def count (w : Nat) : Nat := (states.filter fun s => weight s == w).length
def copies (j : Nat) : Nat := count (6 - j) - (if j = 6 then 0 else count (5 - j))
def size (j : Nat) : Nat := copies j * (2 * j + 1)
set_option maxRecDepth 100000 in
theorem census : [0,1,2,3,4,5,6].map size = [1,9,25,28,27,22,13] := by decide

/-! ## 3. Moments, selector, kernel -/
def levels : List (Int × Int) := [(0,1),(2,9),(6,25),(12,28),(20,27),(30,22),(42,13)]
def total (f : Int → Int) : Int := (levels.map fun p => p.2 * f p.1).foldl (· + ·) 0
theorem carrier : total (fun _ => 1) = 125 := by decide
theorem mean_18 : total (fun c => c) = 18 * 125 := by decide
theorem variance_144 : total (fun c => (c - 18) * (c - 18)) = 12 * 12 * 125 := by decide
theorem selector : (18 : Int) - 12 = 6 ∧ (18 : Int) + 12 = 30 := by decide
theorem kept : total (fun c => if (c - 6) * (c - 30) = 0 then 1 else 0) = 47 := by decide
theorem lost : total (fun c => if (c - 6) * (c - 30) = 0 then 0 else 1) = 78 := by decide

/-! ## 4. The count behind the coupling, for every load v
   Scaled by 125: 47 states carry 125, and 78 carry 125 + v. With v = 2π² this is 125/α. -/
theorem two_sector (v : Int) : 47 * 125 + 78 * (125 + v) = 125 * 125 + (125 - 47) * v := by omega

#print axioms census
#print axioms spin2_casimir
#print axioms two_sector
end AlphaFromOmegaCore
