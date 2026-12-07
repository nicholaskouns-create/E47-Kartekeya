import ConcreteE47
namespace CohomologyE47
set_option maxRecDepth 100000
set_option maxHeartbeats 0
-- Generator H=2Jz, E=J+, F=J- in the integer binomial basis.
-- Sparse entries are (cochain component, weight index, coefficient).
abbrev Entry := Nat × Nat × Int
abbrev Op := Nat × Nat × Nat × Int
def act (j op i : Nat) : List (Nat × Int) :=
  if op == 0 then [(i,2*(Int.ofNat j-Int.ofNat i))]
  else if op == 1 then (if 0 < i then [(i-1,Int.ofNat (2*j-i+1))] else [])
  else if op == 2 then (if i < 2*j then [(i+1,Int.ofNat (i+1))] else [])
  else [(i,1)]
-- (output block, input block, generator ID, multiplier).
def d (p : Nat) : List Op :=
  if p == 0 then [(0,0,0,1),(1,0,1,1),(2,0,2,1)]
  else if p == 1 then [(0,0,1,-1),(0,1,0,1),(0,1,3,-2),(1,0,2,-1),(1,2,0,1),(1,2,3,2),(2,0,3,-1),(2,1,2,-1),(2,2,1,1)]
  else if p == 2 then [(0,0,2,1),(0,1,1,-1),(0,2,0,1)]
  else []
-- h = 4 times the Casimir contracting homotopy.
def hom (p : Nat) : List Op :=
  if p == 1 then [(0,0,0,1),(0,1,2,2),(0,2,1,2)]
  else if p == 2 then [(0,0,2,-2),(0,1,1,-2),(1,0,0,1),(1,2,1,-2),(2,1,0,1),(2,2,2,2)]
  else if p == 3 then [(0,0,1,2),(1,0,2,-2),(2,0,0,1)]
  else []
def applyOp (j : Nat) (ops : List Op) (xs : List Entry) : List Entry :=
  xs.flatMap (fun (b,i,c) => ops.flatMap (fun (out,src,g,a) =>
    if b == src then (act j g i).map (fun (k,v) => (out,k,c*a*v)) else []))
def coeff (b i : Nat) (xs : List Entry) : Int :=
  xs.foldl (fun z (c,k,v) => z + if b == c && i == k then v else 0) 0
def blocks (p : Nat) : Nat := if p == 0 || p == 3 then 1 else 3
def checkZero (j p : Nat) (xs : List Entry) : Bool :=
  (List.range (blocks p)).all (fun b => (List.range (2*j+1)).all (fun i => coeff b i xs == 0))
def checkD (j p : Nat) : Bool :=
  (List.range (blocks p)).all (fun b => (List.range (2*j+1)).all (fun i =>
    checkZero j (p+2) (applyOp j (d (p+1)) (applyOp j (d p) [(b,i,1)]))))
def checkHom (j p : Nat) : Bool :=
  (List.range (blocks p)).all (fun b => (List.range (2*j+1)).all (fun i =>
    let x := [(b,i,1)]
    let a := (if p == 0 then [] else applyOp j (d (p-1)) (applyOp j (hom p) x)) ++
      (if p == 3 then [] else applyOp j (hom (p+1)) (applyOp j (d p) x))
    (List.range (blocks p)).all (fun c => (List.range (2*j+1)).all (fun k =>
      coeff c k a == if b == c && i == k then Int.ofNat (4*j*(j+1)) else 0))))
def checkSector (j : Nat) : Bool :=
  (List.range 2).all (checkD j) && (List.range 4).all (checkHom j)
theorem sector0 : checkSector 0 = true := by decide
theorem sector1 : checkSector 1 = true := by decide
theorem sector2 : checkSector 2 = true := by decide
theorem sector3 : checkSector 3 = true := by decide
theorem sector4 : checkSector 4 = true := by decide
theorem sector5 : checkSector 5 = true := by decide
theorem sector6 : checkSector 6 = true := by decide
theorem sector7 : checkSector 7 = true := by decide
theorem sector8 : checkSector 8 = true := by decide
theorem sector9 : checkSector 9 = true := by decide
theorem sector10 : checkSector 10 = true := by decide
def weightCount (w : Nat) : Nat := (ConcreteE47.basis (6-w)).length
def weylMult (j : Nat) : Nat := weightCount j - (if j == 6 then 0 else weightCount (j+1))
theorem weyl_census : (List.range 7).map weylMult = [1,3,5,4,3,2,1] := by decide
theorem weyl_concrete_match : (List.range 7).map (fun j => weylMult j*(2*j+1)) = ConcreteE47.nodes.map ConcreteE47.multiplicity := by decide
def endMult (j : Nat) : Nat := ([2,5] : List Nat).foldl (fun n a =>
  n + ([2,5] : List Nat).foldl (fun m b =>
    m + if a ≤ b+j ∧ b ≤ a+j ∧ j ≤ a+b then
      (if a == 2 then 5 else 2)*(if b == 2 then 5 else 2) else 0) 0) 0
theorem end_census : (List.range 11).map endMult = [29,29,29,49,49,24,24,24,4,4,4] := by decide
theorem end_dimension : ((List.range 11).map (fun j => endMult j*(2*j+1))).foldl (· + ·) 0 = 2209 := by decide
theorem commutant_dimension : endMult 0 = 29 := by decide
-- Algebraic implication of a contracting homotopy on a closed cochain.
-- The equation is coordinatewise; the matrix certificates verify it on basis vectors.
theorem closed_cochain_exact_coordinate {c x y : Rat} (hc : c ≠ 0) (h : y = c*x) : (1/c)*y = x := by
  grind
#print axioms CohomologyE47.sector2
#print axioms CohomologyE47.sector5
#print axioms CohomologyE47.sector10
#print axioms CohomologyE47.weyl_concrete_match
#print axioms CohomologyE47.commutant_dimension
end CohomologyE47
