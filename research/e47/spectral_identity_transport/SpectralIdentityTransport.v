From Coq Require Import ZArith List.
Import ListNotations.
Open Scope Z_scope.
Module SpectralIdentityTransport.

Definition encode {L A : Type} (e : L -> A) (d : A -> L) (r : L -> L) : A -> A :=
  fun x => e (r (d x)).
Definition move {L A B : Type} (eB : L -> B) (dA : A -> L) : A -> B :=
  fun x => eB (dA x).
Definition projector {L A : Type} (e : L -> A) (d : A -> L) : A -> A :=
  fun x => e (d x).

Section Transport.
Context {L A B C : Type}.
Variables (eA : L -> A) (dA : A -> L) (eB : L -> B) (dB : B -> L).
Variables (eC : L -> C) (dC : C -> L).
Hypotheses (hA : forall x, dA (eA x) = x) (hB : forall x, dB (eB x) = x).

Theorem projector_idempotent : forall x : A,
    projector eA dA (projector eA dA x) = projector eA dA x.
Proof. intro; unfold projector; rewrite hA; reflexivity. Qed.
Theorem source_support : forall (r : L -> L) (a : A),
    projector eA dA (encode eA dA r a) = encode eA dA r a.
Proof. intros; unfold projector, encode; rewrite hA; reflexivity. Qed.
Theorem transfer_operator : forall (r : L -> L) (b : B),
    move eB dA (encode eA dA r (move eA dB b)) = encode eB dB r b.
Proof. intros; unfold move, encode; repeat rewrite hA; reflexivity. Qed.
Theorem recover_logical : forall (r : L -> L) (x : L),
    dB (encode eB dB r (eB x)) = r x.
Proof. intros; unfold encode; repeat rewrite hB; reflexivity. Qed.
Theorem exact_identity_transport : forall (r : L -> L) (x : L),
    dB (move eB dA (encode eA dA r (move eA dB (eB x)))) = r x.
Proof. intros; unfold move, encode; repeat rewrite hA; repeat rewrite hB; reflexivity. Qed.
Theorem source_partial_inverse : forall a : A,
    move eA dB (move eB dA a) = projector eA dA a.
Proof. intro; unfold move, projector; rewrite hB; reflexivity. Qed.
Theorem destination_partial_inverse : forall b : B,
    move eB dA (move eA dB b) = projector eB dB b.
Proof. intro; unfold move, projector; rewrite hA; reflexivity. Qed.
Theorem compose_transport : forall a : A,
    move eC dB (move eB dA a) = move eC dA a.
Proof. intro; unfold move; rewrite hB; reflexivity. Qed.
Theorem observable_intertwines : forall (o : L -> L) (a : A),
    encode eB dB o (move eB dA a) = move eB dA (encode eA dA o a).
Proof. intros; unfold move, encode; rewrite hA, hB; reflexivity. Qed.
End Transport.

Definition spectrum : list (Z*Z) := [(0,1);(2,9);(6,25);(12,28);(20,27);(30,22);(42,13)].
Definition numerator (x : Z) := x*(x-2)*(x-12)*(x-20)*(x-31)*(x-42).
Definition selected (x : Z) : bool := (Z.eqb x 6 || Z.eqb x 30)%bool.
Definition gammaNumerator (x : Z) := 99144-((x-6)*(x-30))*((x-6)*(x-30)).
Theorem finite_indicator :
  forallb (fun p => Z.eqb (numerator (fst p)) (if selected (fst p) then 1814400 else 0)) spectrum = true.
Proof. vm_compute. reflexivity. Qed.
Theorem rank_47 :
  fold_right Z.add 0 (map (fun p => if selected (fst p) then snd p else 0) spectrum) = 47.
Proof. vm_compute. reflexivity. Qed.
Theorem carrier_125 : fold_right Z.add 0 (map snd spectrum) = 125.
Proof. vm_compute. reflexivity. Qed.
Theorem contraction_bound :
  forallb (fun p => if selected (fst p) then Z.eqb (gammaNumerator (fst p)) 99144
    else Z.leb (17 * Z.abs (gammaNumerator (fst p))) (15*99144)) spectrum = true.
Proof. vm_compute. reflexivity. Qed.
Theorem contraction_sharp : 17 * Z.abs (gammaNumerator 42) = 15 * 99144.
Proof. vm_compute. reflexivity. Qed.

Print Assumptions projector_idempotent.
Print Assumptions source_support.
Print Assumptions transfer_operator.
Print Assumptions recover_logical.
Print Assumptions exact_identity_transport.
Print Assumptions source_partial_inverse.
Print Assumptions destination_partial_inverse.
Print Assumptions compose_transport.
Print Assumptions observable_intertwines.
Print Assumptions finite_indicator.
Print Assumptions rank_47.
Print Assumptions carrier_125.
Print Assumptions contraction_bound.
Print Assumptions contraction_sharp.
End SpectralIdentityTransport.
