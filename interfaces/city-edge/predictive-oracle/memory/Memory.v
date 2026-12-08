From Coq Require Import ZArith List Ring Lia.
Import ListNotations.
Open Scope Z_scope.
Section Memory.
Context {V W : Type}.
Variable zv : V.
Variable zw : W.
Variable av : V -> V -> V.
Variable aw : W -> W -> W.
Variable sv : Z -> V -> V.
Variable sw : Z -> W -> W.
Variable D : V -> V.
Variable B : V -> W.
Variable G : W -> V.
Hypothesis hz : B zv = zw.
Hypothesis ha : forall u v, B (av u v) = aw (B u) (B v).
Hypothesis hs : forall c u, B (sv c u) = sw c (B u).
Fixpoint orbit (k : nat) (x : V) : V :=
  match k with O => x | S j => orbit j (D x) end.
Fixpoint poly (cs : list Z) (x : V) : V :=
  match cs with [] => zv | c::rest => av (sv c x) (poly rest (D x)) end.
Fixpoint readPoly (cs : list Z) (x : V) : W :=
  match cs with [] => zw | c::rest => aw (sw c (B x)) (readPoly rest (D x)) end.
Theorem commute : forall cs x, B (poly cs x) = readPoly cs x.
Proof.
  induction cs as [|c rest IH]; intro x.
  - exact hz.
  - cbn [poly readPoly]. rewrite ha, hs, IH. reflexivity.
Qed.
Theorem memory_annihilator : forall cs, (forall x, poly cs x = zv) ->
  forall k y, readPoly cs (orbit k (G y)) = zw.
Proof. intros cs H k y. rewrite <- commute, H, hz. reflexivity. Qed.
End Memory.
Theorem det_oracle : forall p : Z, p*p=p -> (1-2*p)*(1-2*p)=1.
Proof. intros p H. nia. Qed.
Print Assumptions commute.
Print Assumptions memory_annihilator.
Print Assumptions det_oracle.
