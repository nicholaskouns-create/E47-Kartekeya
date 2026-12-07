import Init
namespace SU3E47
set_option maxRecDepth 100000
set_option maxHeartbeats 0
abbrev Mat := List Int
def rng := List.range 3
def zero : Mat := List.replicate 9 0
def scale (a : Int) (x : Mat) : Mat := x.map (a * ·)
def add (x y : Mat) : Mat := List.zipWith (· + ·) x y
def mul (a b : Mat) : Mat := rng.flatMap (fun i => rng.map (fun j =>
  rng.foldl (fun z k => z + a.getD (3*i+k) 0 * b.getD (3*k+j) 0) 0))
def br (a b : Mat) : Mat := add (mul a b) (scale (-1) (mul b a))
def H : Mat := [2,0,0,0,0,0,0,0,(-2)]
def E : Mat := [0,2,0,0,0,1,0,0,0]
def F : Mat := [0,0,0,1,0,0,0,2,0]
def B : List Mat := [[0,0,1,0,0,0,0,0,0],[0,(-2),0,0,0,1,0,0,0],[1,0,0,0,(-2),0,0,0,1],[0,0,0,1,0,0,0,(-2),0],[0,0,0,0,0,0,1,0,0]]
def R : List Mat := [[0,0,0,0,0,(-1),0,1,0],[0,0,1,0,0,0,(-1),0,0],[0,(-1),0,1,0,0,0,0,0]]
def S : List Mat := [[0,1,0,1,0,0,0,0,0],[0,0,1,0,0,0,1,0,0],[0,0,0,0,0,1,0,1,0],[1,0,0,0,(-1),0,0,0,0],[1,0,0,0,1,0,0,0,(-2)]]
def leftInv : List Mat := [[12,0,0,0,6,0,0,0],[0,6,0,0,0,12,0,0],[0,0,0,12,0,0,0,6],[0,0,24,0,0,0,0,0],[0,(-6),0,0,0,12,0,0],[0,0,0,0,(-12),0,0,0],[0,0,0,12,0,0,0,(-6)],[0,0,0,0,0,0,24,0]]
def basis : List Mat := [H,E,F] ++ B
def dot (x y : Mat) : Int := (List.zipWith (· * ·) x y).foldl (· + ·) 0
def checkBasis : Bool := (List.range 8).all (fun i => (List.range 8).all (fun j =>
  dot (leftInv.getD i []) (basis.getD j []) == if i == j then 24 else 0))
def checkSpin2 : Bool := (List.range 5).all (fun j =>
  let b := B.getD j []
  br H b == scale (4-2*Int.ofNat j) b &&
  br E b == (if j == 0 then zero else scale (5-Int.ofNat j) (B.getD (j-1) [])) &&
  br F b == (if j == 4 then zero else scale (Int.ofNat (j+1)) (B.getD (j+1) [])))
def compactCas (x : Mat) : Mat := scale (-1) (R.foldl (fun acc r => add acc (br r (br r x))) zero)
def trace (x : Mat) : Int := x.getD 0 0 + x.getD 4 0 + x.getD 8 0
theorem principal_sl2 : br H E = scale 2 E ∧ br H F = scale (-2) F ∧ br E F = H := by decide
theorem compact_so3 : br (R.getD 0 []) (R.getD 1 []) = R.getD 2 [] ∧ br (R.getD 1 []) (R.getD 2 []) = R.getD 0 [] ∧ br (R.getD 2 []) (R.getD 0 []) = R.getD 1 [] := by decide
theorem trace_free_basis : basis.all (fun x => trace x == 0) = true := by decide
theorem independent_basis_certificate : checkBasis = true := by decide
theorem spin2_intertwiner : checkSpin2 = true := by decide
theorem compact_adjoint_casimir : R.all (fun x => compactCas x == scale 2 x) = true ∧ S.all (fun x => compactCas x == scale 6 x) = true := by decide
def weights (m : Nat) : Nat := ((List.range 125).filter (fun n => n/25+n/5%5+n%5 == m)).length
def mult (j : Nat) : Nat := weights (6-j) - (if j == 6 then 0 else weights (5-j))
def census := (List.range 7).map (fun j => mult j * (2*j+1))
theorem tensor_census : census = [1,9,25,28,27,22,13] := by decide
theorem rank47 : mult 2 * 5 + mult 5 * 11 = 47 := by decide
theorem rank78 : 125 - (mult 2 * 5 + mult 5 * 11) = 78 := by decide
def ksq (j : Int) : Int := let c := j*(j+1); (c-6)*(c-30)*(c-6)*(c-30)
theorem exact_spectrum : ([0,1,2,3,4,5,6] : List Int).map ksq = [32400,12544,0,11664,19600,0,186624] := by decide
theorem minimax_balance : (99144 : Int)*2 = 11664+186624 ∧ 17*(99144-11664)=15*99144 ∧ 17*(99144-186624)= -15*99144 := by decide
#print axioms SU3E47.principal_sl2
#print axioms SU3E47.independent_basis_certificate
#print axioms SU3E47.spin2_intertwiner
#print axioms SU3E47.compact_adjoint_casimir
#print axioms SU3E47.tensor_census
#print axioms SU3E47.minimax_balance
end SU3E47
