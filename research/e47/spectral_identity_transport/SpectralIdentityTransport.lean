import Lean

namespace SpectralIdentityTransport

-- Pointwise algebra; the only premises are left inverses of the encodings.
-- For Hilbert-space isometries these decoders are the adjoints.
def encode {L A : Type} (e : L → A) (d : A → L) (r : L → L) : A → A :=
  fun x => e (r (d x))
def move {L A B : Type} (eB : L → B) (dA : A → L) : A → B :=
  fun x => eB (dA x)
def projector {L A : Type} (e : L → A) (d : A → L) : A → A :=
  fun x => e (d x)

section
variable {L A B C : Type}
variable (eA : L → A) (dA : A → L) (eB : L → B) (dB : B → L)
variable (eC : L → C) (dC : C → L)
variable (hA : ∀ x, dA (eA x) = x) (hB : ∀ x, dB (eB x) = x)

include hA in
theorem projector_idempotent (x : A) :
    projector eA dA (projector eA dA x) = projector eA dA x := by
  simp [projector, hA]

include hA in
theorem source_support (r : L → L) (a : A) :
    projector eA dA (encode eA dA r a) = encode eA dA r a := by
  simp [projector, encode, hA]

include hA in
theorem transfer_operator (r : L → L) (b : B) :
    move eB dA (encode eA dA r (move eA dB b)) = encode eB dB r b := by
  simp [move, encode, hA]

include hB in
theorem recover_logical (r : L → L) (x : L) :
    dB (encode eB dB r (eB x)) = r x := by
  simp [encode, hB]

include hA hB in
theorem exact_identity_transport (r : L → L) (x : L) :
    dB (move eB dA (encode eA dA r (move eA dB (eB x)))) = r x := by
  simp [move, encode, hA, hB]

include hB in
theorem source_partial_inverse (a : A) :
    move eA dB (move eB dA a) = projector eA dA a := by
  simp [move, projector, hB]

include hA in
theorem destination_partial_inverse (b : B) :
    move eB dA (move eA dB b) = projector eB dB b := by
  simp [move, projector, hA]

include hB in
theorem compose_transport (a : A) :
    move eC dB (move eB dA a) = move eC dA a := by
  simp [move, hB]

include hA hB in
theorem observable_intertwines (o : L → L) (a : A) :
    encode eB dB o (move eB dA a) = move eB dA (encode eA dA o a) := by
  simp [move, encode, hA, hB]
end

-- Exact finite spectrum certificate, with cleared denominators.
def spectrum : List (Int × Int) := [(0,1),(2,9),(6,25),(12,28),(20,27),(30,22),(42,13)]
def numerator (x : Int) := x*(x-2)*(x-12)*(x-20)*(x-31)*(x-42)
def gammaNumerator (x : Int) := 99144 - ((x-6)*(x-30))*((x-6)*(x-30))
theorem finite_indicator :
  spectrum.all (fun p => decide (numerator p.1 = if p.1 = 6 ∨ p.1 = 30 then 1814400 else 0)) = true := by decide
theorem rank_47 :
  (spectrum.map (fun p => if p.1 = 6 ∨ p.1 = 30 then p.2 else 0)).sum = 47 := by decide
theorem carrier_125 : (spectrum.map Prod.snd).sum = 125 := by decide
theorem contraction_bound :
  spectrum.all (fun p => decide (if p.1 = 6 ∨ p.1 = 30 then gammaNumerator p.1 = 99144 else
    17 * (gammaNumerator p.1).natAbs ≤ 15 * 99144)) = true := by decide
theorem contraction_sharp :
  17 * (gammaNumerator 42).natAbs = 15 * 99144 := by decide

#print axioms projector_idempotent
#print axioms source_support
#print axioms transfer_operator
#print axioms recover_logical
#print axioms exact_identity_transport
#print axioms source_partial_inverse
#print axioms destination_partial_inverse
#print axioms compose_transport
#print axioms observable_intertwines
#print axioms finite_indicator
#print axioms rank_47
#print axioms carrier_125
#print axioms contraction_bound
#print axioms contraction_sharp
end SpectralIdentityTransport
