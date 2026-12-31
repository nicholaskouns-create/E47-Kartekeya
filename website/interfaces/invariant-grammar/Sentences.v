(* Worked sentences: E47 and pi, read by the same grammar.
   Nicholas Shane Kouns, DO - AIMS Research Institute. Coq 8.18, standard library only. *)
From Coq Require Import Reals Lra Lia String List ZArith FunctionalExtensionality Eqdep_dec Bool Arith.
Require Import InvariantGrammar. Require QuinaryPiLimit.
Import ListNotations. Open Scope R_scope. Open Scope string_scope.

(* ---------- how sentences are written ---------- *)
Definition a1 {a b} (c : con (a ~> b)) x := App (K_ c) x.
Definition a2 {a b d} (c : con (a ~> b ~> d)) x y := App (App (K_ c) x) y.
Definition num z := K_ (Lit z).
Definition minus1 x y := a2 Add x (a2 Scale (num (-1)) y).
Definition norm2 v := a2 Ip v v.
Notation "f @ x" := (App f x) (at level 11, left associativity).
Definition Op := St ~> St.

(* SETTLE s v c q : every step of s is within c * q^n of v, in squared distance *)
Definition SETTLE : raw := Lam "s" (Ix ~> St) (Lam "v" St (Lam "c" Num (Lam "q" Num
  (a1 AllIx (Lam "n" Ix (a2 Le (norm2 (minus1 (V "s" @ V "n") (V "v"))) (a2 Times (V "c") (a2 Pow (V "q") (V "n"))))))))).

(* The canonical sentence. Free symbols: C (the operator), Λ (the projector), e (the reference frame). *)
Definition LAW (C K : string) (body : raw) : raw :=   (* K := (C-6)(C-30) *)
  App (Lam K Op body) (Lam "x" St
    (App (Lam "y" St (minus1 (V C @ V "y") (a2 Scale (num 6) (V "y")))) (minus1 (V C @ V "x") (a2 Scale (num 30) (V "x"))))).
Definition STEP (K G : string) (body : raw) : raw :=  (* G := I - K^2/99144 *)
  App (Lam G Op body) (Lam "x" St (minus1 (V "x") (a2 Scale (a2 Div (num 1) (num 99144)) (V K @ (V K @ V "x"))))).
Definition share (P e : string) : raw :=              (* trace of P over the frame, divided by 125 *)
  a2 Div (a2 Sum (K_ (NatLit 125)) (Lam "i" Ix (a2 Ip (V e @ V "i") (V P @ (V e @ V "i"))))) (num 125).
Definition CANON (C K G P e : string) : raw := LAW C K (STEP K G
  (a2 And (a1 AllSt (Lam "x" St (a2 And                       (* P keeps exactly what the law annihilates *)
              (a2 Imp (a2 EqSt (V K @ V "x") (K_ Zero)) (a2 EqSt (V P @ V "x") (V "x")))
              (a2 Imp (a2 EqSt (V P @ V "x") (V "x")) (a2 EqSt (V K @ V "x") (K_ Zero))))))
  (a2 And (a1 AllSt (Lam "x" St (a2 EqSt (V P @ (V P @ V "x")) (V P @ V "x"))))
  (a2 And (a1 AllSt (Lam "x" St (App (App (App (App SETTLE     (* repeating G settles on P, at rate 15/17 *)
              (Lam "n" Ix (K_ Iter @ V G @ V "n" @ V "x"))) (V P @ V "x")) (norm2 (V "x"))) (a2 Div (num 225) (num 289)))))
          (a2 EqNum (share P e) (a2 Div (num 47) (num 125))))))).
Definition names := ["C"; "Λ"; "e"]. Definition types := [Op; Op; Ix ~> St].
Definition E47 := CANON "C" "K" "Γ" "Λ" "e".
Definition SHARE := share "Λ" "e".

(* ---------- the 125-state space, sorted by level ---------- *)
Definition I125 := {i : nat | (i <? 125)%nat = true}.
Definition at_ (f : I125 -> R) (n : nat) : R :=
  match bool_dec (n <? 125)%nat true with left p => f (exist _ n p) | right _ => 0 end.
Definition W : space := {| X := I125 -> R; s0 := fun _ => 0; sadd := fun f g i => f i + g i;
  smul := fun a f i => a * f i; sip := fun f g => rsum 125 (fun n => at_ f n * at_ g n) |}.
Definition level (n : nat) : R :=   (* multiplicities 1, 9, 25, 28, 27, 22, 13 *)
  if (n <? 1)%nat then 0 else if (n <? 10)%nat then 2 else if (n <? 35)%nat then 6 else if (n <? 63)%nat then 12
  else if (n <? 90)%nat then 20 else if (n <? 112)%nat then 30 else 42.
Definition keep (n : nat) : R := if ((10 <=? n) && (n <? 35) || (90 <=? n) && (n <? 112))%nat then 1 else 0.
Definition diag (d : nat -> R) : W -> W := fun f i => d (proj1_sig i) * f i.
Definition frame (n : nat) : W := fun i => if Nat.eqb (proj1_sig i) n then 1 else 0.
Definition wenv : env W types := (diag level, (diag keep, (frame, tt))).

Lemma at_diag : forall d f n, at_ (diag d f) n = d n * at_ f n.
Proof. intros. unfold at_, diag. destruct bool_dec; simpl; lra. Qed.
Lemma rsum_le : forall n f g, (forall k, (k < n)%nat -> f k <= g k) -> rsum n f <= rsum n g.
Proof. induction n; simpl; intros; [lra|]. pose proof (IHn f g ltac:(auto)). pose proof (H n ltac:(lia)). lra. Qed.
Lemma rsum_ext : forall n f g, (forall k, (k < n)%nat -> f k = g k) -> rsum n f = rsum n g.
Proof. induction n; simpl; intros; auto. rewrite (IHn f g), H; auto. Qed.
Lemma rsum_mul : forall n f c, rsum n f * c = rsum n (fun k => f k * c).
Proof. induction n; simpl; intros; [lra|]. rewrite <- IHn. lra. Qed.
Definition kv (n : nat) := (level n - 6) * (level n - 30).
Definition gv (n : nat) := 1 - kv n * kv n / 99144.
Ltac lv := unfold gv, kv, level, keep; repeat match goal with |- context[(?a <? ?b)%nat] => destruct (Nat.ltb_spec a b) end;
  repeat match goal with |- context[(?a <=? ?b)%nat] => destruct (Nat.leb_spec a b) end; simpl; try (exfalso; lia).
Lemma keep_cases : forall n, (keep n = 1 /\ kv n = 0 /\ gv n = 1) \/ (keep n = 0 /\ kv n <> 0 /\ gv n * gv n <= 225/289).
Proof. intro n; lv; (left; repeat split; lra) || (right; repeat split; lra). Qed.

Definition Kop : W -> W := diag kv. Definition Gop : W -> W := diag gv.
Lemma iter_diag : forall d n f, iter (diag d) n f = diag (fun k => d k ^ n) f.
Proof. induction n; intros; simpl; apply functional_extensionality; intro i; [unfold diag; lra|]. rewrite IHn. unfold diag. ring. Qed.
Lemma pow_sq : forall a n, a ^ n * a ^ n = (a * a) ^ n. Proof. intros. now rewrite Rpow_mult_distr. Qed.

Lemma share_value : rsum 125 (fun n => sip W (frame n) (diag keep (frame n))) = 47.
Proof.
  assert (O : forall n, (n < 125)%nat -> sip W (frame n) (diag keep (frame n)) = keep n).
  { intros n Hn. cbn [sip W]. rewrite (rsum_ext _ _ (fun k => if Nat.eqb k n then keep n else 0)).
    - clear -Hn. assert (Z : forall m, (m <= n)%nat -> rsum m (fun k => if Nat.eqb k n then keep n else 0) = 0).
      { induction m; simpl; intros; auto. rewrite IHm by lia. destruct (Nat.eqb_spec m n); [lia|lra]. }
      assert (Y : forall m, (n < m)%nat -> rsum m (fun k => if Nat.eqb k n then keep n else 0) = keep n).
      { induction m; intros; [lia|]. cbn [rsum]. destruct (Nat.eqb_spec m n). - subst. rewrite Z by lia. lra. - rewrite IHm by lia. lra. }
      now apply Y.
    - intros k Hk. rewrite at_diag. unfold at_, frame. destruct bool_dec as [p|p].
      + cbn [proj1_sig]. destruct (Nat.eqb_spec k n); subst; lra. + apply Nat.ltb_lt in Hk. congruence. }
  rewrite (rsum_ext _ _ keep O). cbv [rsum keep Nat.leb Nat.ltb andb orb]. lra.
Qed.

(* the sentence is well formed, and true of the 125-state space *)
Definition get (o : option (some_core types)) : option {e : core types Prp | True} :=
  match o with Some (existT _ Prp e) => Some (exist _ e I) | _ => None end.
Definition canon_core : core types Prp.
Proof. let o := eval vm_compute in (parse names types E47) in match o with Some (existT _ _ ?e) => exact e end. Defined.
Theorem E47_well_formed : parse names types E47 = Some (existT _ Prp canon_core).
Proof. vm_compute. reflexivity. Qed.
Definition share_core : core types Num.
Proof. let o := eval vm_compute in (parse names types SHARE) in match o with Some (existT _ _ ?e) => exact e end. Defined.
Theorem SHARE_well_formed : parse names types SHARE = Some (existT _ Num share_core).
Proof. vm_compute. reflexivity. Qed.

Lemma settle : forall x n, let d := sadd W (iter Gop n x) (smul W (-1) (diag keep x)) in sip W d d <= sip W x x * (225 / 289) ^ n.
Proof.
  intros x n d; unfold d; clear d.
    cbn [sip W]. rewrite rsum_mul. apply rsum_le. intros j _. change Gop with (diag gv). rewrite !iter_diag.
    match goal with |- at_ ?u j * _ <= _ => assert (E : at_ u j = (gv j ^ n - keep j) * at_ x j) end.
    { unfold at_. destruct bool_dec; simpl; unfold diag; simpl; lra. }
    rewrite E. assert (P0 : 0 <= at_ x j * at_ x j) by (apply Rle_0_sqr).
    replace ((gv j ^ n - keep j) * at_ x j * ((gv j ^ n - keep j) * at_ x j)) with ((at_ x j * at_ x j) * ((gv j ^ n - keep j) * (gv j ^ n - keep j))) by ring.
    apply Rmult_le_compat_l; auto. destruct (keep_cases j) as [[E1 [_ E3]]|[E1 [_ E3]]]; rewrite E1.
    + rewrite E3, pow1. replace ((1-1)*(1-1)) with 0 by ring. apply pow_le. lra.
    + rewrite Rminus_0_r, pow_sq. apply pow_incr. split; [apply Rle_0_sqr|exact E3].
Qed.

Theorem E47_true : (mean canon_core wenv : Prop).
Proof.
  cbv [canon_core]. cbn [mean dcon dvar fst snd den wenv].
  assert (KX : forall x : W, sadd W (diag level (sadd W (diag level x) (smul W (-1) (smul W 30 x))))
      (smul W (-1) (smul W 6 (sadd W (diag level x) (smul W (-1) (smul W 30 x))))) = Kop x).
  { intro x; apply functional_extensionality; intro i. unfold Kop, diag, kv. simpl. ring. }
  assert (GX : forall x : W, sadd W x (smul W (-1) (smul W (1 / 99144) (Kop (Kop x)))) = Gop x).
  { intro x; apply functional_extensionality; intro i. unfold Gop, Kop, diag, gv. simpl. field. }
  split; [intro x; rewrite KX; split|split; [|split]].
  - intro H. apply functional_extensionality; intro i. apply (f_equal (fun f => f i)) in H. unfold Kop, diag in *. simpl in H.
    destruct (keep_cases (proj1_sig i)) as [[E1 [E2 _]]|[E1 [E2 _]]]; rewrite E1; [lra|].
    apply Rmult_integral in H. destruct H as [H|H]; [contradiction|]. rewrite H. lra.
  - intro H. apply functional_extensionality; intro i. apply (f_equal (fun f => f i)) in H. unfold Kop, diag in *. simpl.
    destruct (keep_cases (proj1_sig i)) as [[E1 [E2 _]]|[E1 [E2 _]]]; rewrite E1 in H; [rewrite E2; lra|]. rewrite <- H. lra.
  - intro x. apply functional_extensionality; intro i. unfold diag.
    destruct (keep_cases (proj1_sig i)) as [[E1 _]|[E1 _]]; rewrite E1; lra.
  - intros x n.
    match goal with |- context[iter ?g n x] => assert (E0 : g = Gop) by
      (apply functional_extensionality; intro y; rewrite !KX; apply GX); rewrite E0; clear E0 end.
    exact (settle x n).
  - pose proof share_value as Q. cbn [sip W] in Q |- *. rewrite Q. reflexivity.
Qed.
Theorem SHARE_is_47_125 : (mean share_core wenv : R) = 47 / 125.
Proof. cbv [share_core]. cbn [mean dcon dvar fst snd den wenv]. pose proof share_value as Q. cbn [sip W] in Q |- *. rewrite Q. reflexivity. Qed.

(* ---------- it survives in every re-expression ---------- *)
Definition carry {T} (B : reexpress W T) : env T types :=
  ((fun y => to B (diag level (fro B y))), ((fun y => to B (diag keep (fro B y))), ((fun n => to B (frame n)), tt))).
Lemma carried : forall T (B : reexpress W T), rel_env B types wenv (carry B).
Proof. intros T B. repeat split; simpl; intros; subst; try rewrite fro_to; auto. Qed.
Theorem E47_everywhere : forall T (B : reexpress W T) ms s', renamed names ms E47 s' ->
  exists e', parse ms types s' = Some (existT _ Prp e') /\ (mean e' (carry B) : Prop).
Proof.
  intros T B ms s' H. destruct (truth_survives _ _ _ _ H _ _ B _ _ _ (carried T B) _ E47_well_formed) as [e' [P Q]].
  exists e'. split; auto. apply Q, E47_true.
Qed.
Theorem share_everywhere : forall T (B : reexpress W T) ms s', renamed names ms SHARE s' ->
  exists e', parse ms types s' = Some (existT _ Num e') /\ (mean e' (carry B) : R) = 47 / 125.
Proof.
  intros T B ms s' H. destruct (number_survives _ _ _ _ H _ _ B _ _ _ (carried T B) _ SHARE_well_formed) as [e' [P Q]].
  exists e'. split; auto. rewrite <- Q. apply SHARE_is_47_125.
Qed.

(* ---------- the seventh symbol: a steady reading sees only the projection ---------- *)
Definition gap2 (S : space) (y z : S) : R := let d := sadd S z (smul S (-1) y) in sip S d d.
Definition continuous (S : space) (f : S -> R) : Prop := forall y e, 0 < e -> exists d, 0 < d /\ forall z, gap2 S y z < d -> Rabs (f z - f y) < e.
Theorem reading_sees_only_projection : forall f : W -> R, continuous W f -> (forall x, f (Gop x) = f x) ->
  forall x, f x = f (diag keep x).
Proof.
  intros f Hc Hi x. assert (I0 : forall n, f (iter Gop n x) = f x) by (induction n; simpl; auto; now rewrite Hi).
  destruct (Req_dec (f x) (f (diag keep x))) as [|H]; auto. exfalso.
  set (e := Rabs (f x - f (diag keep x))). assert (He : 0 < e) by (apply Rabs_pos_lt; lra).
  destruct (Hc (diag keep x) e He) as [d [Hd Hz]]. set (c := sip W x x + 1).
  assert (Hx : 0 <= sip W x x). { cbn [sip W]. rewrite <- (Rmult_0_r 0). replace (0*0) with (rsum 125 (fun _ => 0)) by (cbn; lra). apply rsum_le. intros; apply Rle_0_sqr. }
  destruct (pow_lt_1_zero (225/289) ltac:(rewrite Rabs_right; lra) (d / c)) as [N HN]. { apply Rdiv_lt_0_compat; unfold c; lra. }
  specialize (HN N ltac:(lia)). assert (P0 : 0 <= (225/289)^N) by (apply pow_le; lra). rewrite Rabs_right in HN by lra.
  pose proof (settle x N) as S. cbv zeta in S. specialize (Hz (iter Gop N x)). rewrite I0 in Hz. fold e in Hz.
  apply (Rlt_irrefl e), Hz. unfold gap2. eapply Rle_lt_trans; [exact S|].
  apply Rle_lt_trans with (c * (225/289)^N). { apply Rmult_le_compat_r; unfold c; lra. }
  apply (Rmult_lt_compat_l c) in HN; [|unfold c; lra]. replace (c * (d / c)) with d in HN by (field; unfold c; lra). exact HN.
Qed.
Theorem reading_everywhere : forall T (B : reexpress W T) (f : T -> R), continuous T f ->
  (forall y, f (to B (Gop (fro B y))) = f y) -> forall y, f y = f (to B (diag keep (fro B y))).
Proof.
  intros T B f Hc Hi y. rewrite <- (to_fro _ _ B y) at 1. apply (reading_sees_only_projection (fun x => f (to B x))).
  - intros a e He. destruct (Hc (to B a) e He) as [d [Hd Hz]]. exists d; split; auto. intros z Hg. apply Hz.
    unfold gap2 in *. rewrite <- to_mul, <- to_add, to_ip. exact Hg.
  - intro x. rewrite <- (fro_to _ _ B x) at 1. apply Hi.
Qed.

(* ---------- Greek letters and Latin letters ---------- *)
Theorem greek_is_latin : parse names types E47 = parse ["C";"P";"b"] types (CANON "C" "A" "T" "P" "b").
Proof. vm_compute. reflexivity. Qed.

(* ---------- a real change of form: a reflection that mixes a kept state with a lost one ---------- *)
Definition i0 : I125 := exist _ 0%nat eq_refl. Definition i10 : I125 := exist _ 10%nat eq_refl.
Definition mir (f : W) : W := fun i => if Nat.eqb (proj1_sig i) 0 then 3/5 * f i0 + 4/5 * f i10
  else if Nat.eqb (proj1_sig i) 10 then 4/5 * f i0 - 3/5 * f i10 else f i.
Lemma idx : forall (i j : I125), proj1_sig i = proj1_sig j -> i = j.
Proof. intros [i p] [j q] H. simpl in H. subst. f_equal. apply UIP_dec, bool_dec. Qed.
Lemma mir_mir : forall f, mir (mir f) = f.
Proof.
  intro f. apply functional_extensionality; intro i. unfold mir. cbn [i0 i10 proj1_sig Nat.eqb].
  destruct (Nat.eqb_spec (proj1_sig i) 0) as [E|E]. { rewrite (idx i i0 E). lra. }
  destruct (Nat.eqb_spec (proj1_sig i) 10) as [F|F]; [rewrite (idx i i10 F); lra|reflexivity].
Qed.
Lemma rsum_two : forall h a b n, (a < b)%nat -> (b < n)%nat -> (forall k, k <> a -> k <> b -> h k = 0) -> rsum n h = h a + h b.
Proof.
  intros h a b n Hab Hbn H.
  assert (A : forall m, (m <= a)%nat -> rsum m h = 0). { induction m; simpl; intros; auto. rewrite IHm, H by lia. lra. }
  assert (B : forall m, (a < m)%nat -> (m <= b)%nat -> rsum m h = h a).
  { induction m; intros; [lia|]. simpl. destruct (Nat.eq_dec m a). - subst. rewrite A by lia. lra. - rewrite IHm, (H m) by lia. lra. }
  induction n; [lia|]. simpl. destruct (Nat.eq_dec n b). - subst. rewrite B by lia. lra. - rewrite IHn, (H n) by lia. lra.
Qed.
Lemma rsum_minus : forall n f g, rsum n f - rsum n g = rsum n (fun k => f k - g k).
Proof. induction n; simpl; intros; [lra|]. rewrite <- IHn. lra. Qed.
Lemma at0 : forall f, at_ f 0 = f i0. Proof. intro. unfold at_. destruct bool_dec as [p|p]; [f_equal; now apply idx|exfalso; now apply p]. Qed.
Lemma at10 : forall f, at_ f 10 = f i10. Proof. intro. unfold at_. destruct bool_dec as [p|p]; [f_equal; now apply idx|exfalso; now apply p]. Qed.
Definition Mirror : reexpress W W.
Proof.
  refine {| to := mir; fro := mir; fro_to := mir_mir; to_fro := mir_mir |}.
  - apply functional_extensionality; intro i. unfold mir; simpl. destruct (Nat.eqb (proj1_sig i) 0), (Nat.eqb (proj1_sig i) 10); lra.
  - intros; apply functional_extensionality; intro i. unfold mir; simpl. destruct (Nat.eqb (proj1_sig i) 0), (Nat.eqb (proj1_sig i) 10); lra.
  - intros; apply functional_extensionality; intro i. unfold mir; simpl. destruct (Nat.eqb (proj1_sig i) 0), (Nat.eqb (proj1_sig i) 10); lra.
  - intros x y. cbn [sip W]. apply Rminus_diag_uniq. rewrite rsum_minus, (rsum_two _ 0 10); try lia.
    + rewrite !at0, !at10. unfold mir. cbn [i0 i10 proj1_sig Nat.eqb]. field.
    + intros k H0 H1. unfold at_. destruct bool_dec; [|lra]. unfold mir. cbn [proj1_sig].
      apply Nat.eqb_neq in H0, H1. rewrite H0, H1. lra.
Defined.
Theorem mirror_mixes : fst (carry Mirror) (frame 0) i10 = -(72/25) /\ fst wenv (frame 0) i10 = 0.
Proof. unfold carry, wenv, Mirror. cbn [fst to fro]. unfold mir, diag, frame, level. simpl. split; lra. Qed.

(* both changes at once: Latin letters, mirrored space, same truth *)
Theorem latin_in_the_mirror : parse ["C";"P";"b"] types (CANON "C" "A" "T" "P" "b") = Some (existT _ Prp canon_core)
  /\ (mean canon_core (carry Mirror) : Prop).
Proof.
  split. - rewrite <- greek_is_latin. exact E47_well_formed.
  - apply (re_expression _ _ Mirror _ _ canon_core _ _ (carried _ Mirror)), E47_true.
Qed.

(* ---------- pi, in the same words ---------- *)
Definition Line : space := {| X := R; s0 := 0; sadd := Rplus; smul := Rmult; sip := Rmult |}.
Definition PI_SENTENCE : raw := App (App (App (App SETTLE (V "L")) (V "π")) (num 4)) (a2 Div (num 1) (num 4)).
Definition pi_core : core [Ix ~> St; St] Prp.
Proof. let o := eval vm_compute in (parse ["L";"π"] [Ix ~> St; St] PI_SENTENCE) in match o with Some (existT _ _ ?e) => exact e end. Defined.
Theorem pi_well_formed : parse ["L";"π"] [Ix ~> St; St] PI_SENTENCE = Some (existT _ Prp pi_core).
Proof. vm_compute. reflexivity. Qed.
Theorem pi_true : (mean pi_core ((QuinaryPiLimit.L : den Line (Ix ~> St)), ((PI : den Line St), tt)) : Prop).
Proof.
  cbv [pi_core]. cbn [mean dcon dvar fst snd den]. intro n. cbn [sip sadd smul Line X].
  pose proof (QuinaryPiLimit.pi_bracket n) as [A B]. pose proof (QuinaryPiLimit.bracket_width n) as [_ D].
  set (l := QuinaryPiLimit.L n) in *. assert (H : 0 <= PI - l <= 2 * (/2)^n) by lra.
  replace ((1/4)^n) with ((/2)^n * (/2)^n) by (rewrite pow_sq; f_equal; field).
  replace ((l + -1 * PI) * (l + -1 * PI)) with ((PI - l) * (PI - l)) by ring.
  replace (4 * ((/ 2) ^ n * (/ 2) ^ n)) with ((2 * (/2)^n) * (2 * (/2)^n)) by ring. apply Rmult_le_compat; lra.
Qed.

(* ---------- controls: what the conditions are for ---------- *)
Example malformed : parse names types (App (V "Λ") (V "Λ")) = None. Proof. reflexivity. Qed.
Example unnamed : parse names types (V "Ψ") = None. Proof. reflexivity. Qed.
(* one letter given two jobs changes the sentence *)
Example collision : parse [] [] (Lam "x" Num (Lam "y" Num (V "x"))) <> parse [] [] (Lam "x" Num (Lam "x" Num (V "x"))).
Proof.
  intro H. apply (f_equal (fun o : option (some_core []) => match o with Some (existT _ (Num ~> (Num ~> Num)) e) =>
    (@mean Line [] (Num ~> Num ~> Num) e tt : R -> R -> R) 1 2 | _ => 0 end)) in H. simpl in H. lra.
Qed.
(* stretching the space, which does not keep lengths, changes what a sentence says *)
Example stretch : exists e, parse ["v"] [St] (a2 EqNum (norm2 (V "v")) (num 1)) = Some (existT _ Prp e) /\
  (mean e ((1 : den Line St), tt) : Prop) /\ ~ (mean e ((2 : den Line St), tt) : Prop).
Proof. eexists. split; [vm_compute; reflexivity|]. simpl. split; lra. Qed.

Print Assumptions invariant_grammar.
Print Assumptions E47_everywhere.
Print Assumptions pi_true.
