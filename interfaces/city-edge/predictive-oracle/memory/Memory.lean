import Lean
namespace E47Memory
abbrev Vec (n : Nat) := Fin n → Int
def zero (n : Nat) : Vec n := fun _ => 0
def add {n : Nat} (u v : Vec n) : Vec n := fun i => u i + v i
def scale {n : Nat} (c : Int) (u : Vec n) : Vec n := fun i => c * u i
def orbit {n : Nat} (D : Vec n → Vec n) : Nat → Vec n → Vec n
  | 0, x => x
  | k+1, x => orbit D k (D x)
def poly {n : Nat} (D : Vec n → Vec n) : List Int → Vec n → Vec n
  | [], _ => zero n
  | c::cs, x => add (scale c x) (poly D cs (D x))
def readPoly {m n : Nat} (D : Vec n → Vec n) (B : Vec n → Vec m) :
    List Int → Vec n → Vec m
  | [], _ => zero m
  | c::cs, x => add (scale c (B x)) (readPoly D B cs (D x))
theorem commute {m n : Nat} (D : Vec n → Vec n) (B : Vec n → Vec m)
    (hz : B (zero n) = zero m)
    (ha : ∀ u v, B (add u v) = add (B u) (B v))
    (hs : ∀ c u, B (scale c u) = scale c (B u))
    (cs : List Int) (x : Vec n) :
    B (poly D cs x) = readPoly D B cs x := by
  induction cs generalizing x with
  | nil => exact hz
  | cons c cs ih =>
    simp only [poly, readPoly, ha, hs, ih]
theorem memory_annihilator {m n : Nat} (D : Vec n → Vec n)
    (B : Vec n → Vec m) (G : Vec m → Vec n)
    (hz : B (zero n) = zero m)
    (ha : ∀ u v, B (add u v) = add (B u) (B v))
    (hs : ∀ c u, B (scale c u) = scale c (B u))
    (cs : List Int) (hD : ∀ x, poly D cs x = zero n)
    (k : Nat) (y : Vec m) :
    readPoly D B cs (orbit D k (G y)) = zero m := by
  rw [← commute D B hz ha hs, hD, hz]
theorem det_oracle (p : Int) (h : p*p=p) :
    (1-2*p)*(1-2*p)=1 := by grind
#print axioms commute
#print axioms memory_annihilator
#print axioms det_oracle
end E47Memory
