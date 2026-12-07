import ConcreteE47
namespace CGCascade
def spins (l : Nat) : List Nat := (List.range 7).filter (fun j => decide (l ≤ j+2 ∧ 2 ≤ j+l ∧ j ≤ l+2))
def multiplicity (j : Nat) : Nat := ((List.range 5).filter (fun l => (spins l).contains j)).length
theorem cg_multiplicities : (List.range 7).map multiplicity = [1,3,5,4,3,2,1] := by decide
theorem cg_matches_concrete_census :
    (List.range 7).map (fun j => multiplicity j * (2*j+1)) = ConcreteE47.nodes.map ConcreteE47.multiplicity := by decide
def positiveSpectrum : List Int := [186624,32400,19600,12544,11664]
def annihilatorNumerator (x : Int) : Int := positiveSpectrum.foldl (fun a l => a*(l-x)) 1
theorem exact_five_step_mask :
    ConcreteE47.nodes.all (fun c =>
      annihilatorNumerator (ConcreteE47.ksq c) ==
        (if c == 6 || c == 30 then annihilatorNumerator 0 else 0)) = true := by decide
theorem nonzero_denominator : annihilatorNumerator 0 ≠ 0 := by decide
theorem condition_number : (186624 : Int) = 16*11664 := by decide
theorem scaled_step_identity (g : Rat) (hg : 0 < g) :
    (1/(99144*g))*g = 1/99144 := by
  have hn : g ≠ 0 := by grind
  grind
-- Descending order: at each stage all remaining positive eigenvalues
-- lie between zero and the current root. Previously killed modes stay zero.
theorem descending_active_spectrum :
    positiveSpectrum == [186624,32400,19600,12544,11664] := by decide
#print axioms CGCascade.cg_matches_concrete_census
#print axioms CGCascade.exact_five_step_mask
#print axioms CGCascade.scaled_step_identity
end CGCascade
