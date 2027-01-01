(* Alpha from Omega: the coupling as a sentence of the invariant grammar.
   Nicholas Shane Kouns, DO - AIMS Research Institute. Coq 8.18, standard library only.
   Depends on InvariantGrammar.v, QuinaryPiLimit.v and Sentences.v
   in website/interfaces/invariant-grammar/. Build: bash alpha_from_omega_receipts.sh *)
From Coq Require Import Reals Lra Lia String List ZArith FunctionalExtensionality Bool Arith.
Require Import InvariantGrammar Sentences.
Import ListNotations.

(* ================= 1. THE LIE ALGEBRA, IN INTEGERS ================= *)
Module Lie.
Open Scope Z_scope.
Definition Mat := list Z.
Definition rng := seq 0 5.
Definition mul (a b : Mat) : Mat := flat_map (fun i => map (fun j =>
  fold_left (fun z k => z + nth (5*i+k)%nat a 0 * nth (5*k+j)%nat b 0) rng 0) rng) rng.
Definition scale (c : Z) (x : Mat) := map (Z.mul c) x.
Definition add (x y : Mat) := map (fun p => fst p + snd p) (combine x y).
Definition br (a b : Mat) := add (mul a b) (scale (-1) (mul b a)).
Definition Id : Mat := [1;0;0;0;0; 0;1;0;0;0; 0;0;1;0;0; 0;0;0;1;0; 0;0;0;0;1].
Definition H : Mat := [4;0;0;0;0; 0;2;0;0;0; 0;0;0;0;0; 0;0;0;-2;0; 0;0;0;0;-4].
Definition E : Mat := [0;4;0;0;0; 0;0;3;0;0; 0;0;0;2;0; 0;0;0;0;1; 0;0;0;0;0].
Definition F : Mat := [0;0;0;0;0; 1;0;0;0;0; 0;2;0;0;0; 0;0;3;0;0; 0;0;0;4;0].
Theorem su2_brackets : br H E = scale 2 E /\ br H F = scale (-2) F /\ br E F = H.
Proof. lazy. repeat split. Qed.
(* 4C = H^2 + 2H + 4FE, and C = j(j+1) = 6 at j = 2 *)
Theorem spin2_casimir : add (add (mul H H) (scale 2 H)) (scale 4 (mul F E)) = scale 24 Id.
Proof. lazy. reflexivity. Qed.

Definition nodes : list Z := [0;2;6;12;20;30;42].
Definition mult  : list Z := [1;9;25;28;27;22;13].
Definition total (f : Z -> Z) := fold_left Z.add (map (fun p => snd p * f (fst p)) (combine nodes mult)) 0.
Theorem carrier : total (fun _ => 1) = 125.                       Proof. reflexivity. Qed.
Theorem mean_18 : total (fun c => c) = 18 * 125.                  Proof. reflexivity. Qed.
Theorem variance_144 : total (fun c => (c - 18) * (c - 18)) = 12 * 12 * 125. Proof. reflexivity. Qed.
Theorem selector : 18 - 12 = 6 /\ 18 + 12 = 30.                   Proof. split; reflexivity. Qed.
Theorem kept : total (fun c => if (c - 6) * (c - 30) =? 0 then 1 else 0) = 47. Proof. reflexivity. Qed.
Theorem lost : total (fun c => if (c - 6) * (c - 30) =? 0 then 0 else 1) = 78. Proof. reflexivity. Qed.
End Lie.

Open Scope R_scope. Open Scope string_scope.

(* ================= 2. THE VOLUME OF SU(2) ================= *)
(* V(x) is the volume of class angles up to x: V' = 4 pi sin^2, V(0) = 0, V(pi) = 2 pi^2 *)
Definition Vcap (x : R) : R := 2 * PI * (x - sin x * cos x).
Theorem Vcap_derivative : forall x, derivable_pt_lim Vcap x (4 * PI * (sin x * sin x)).
Proof.
  intro x. assert (S : sin x * sin x + cos x * cos x = 1) by (pose proof (sin2_cos2 x) as T; unfold Rsqr in T; exact T).
  replace (4 * PI * (sin x * sin x)) with (2 * PI * (1 - (cos x * cos x + sin x * - sin x)))
    by (rewrite <- S at 1; ring).
  change Vcap with (mult_real_fct (2 * PI) (minus_fct id (mult_fct sin cos))).
  apply derivable_pt_lim_scal. apply derivable_pt_lim_minus.
  - apply derivable_pt_lim_id.
  - apply derivable_pt_lim_mult; [apply derivable_pt_lim_sin | apply derivable_pt_lim_cos].
Qed.
Theorem volume_SU2 : Vcap 0 = 0 /\ Vcap PI = 2 * PI ^ 2.
Proof. unfold Vcap. rewrite sin_0, sin_PI. split; ring. Qed.

(* ================= 3. THE SENTENCE ================= *)
(* Free symbols: Λ (what is kept), e (the frame), π. In words: read every state,
   and where the state is not kept add the volume of SU(2) shared over 125. *)
Definition ALPHA (P e p i : string) : raw :=
  a2 Sum (K_ (NatLit 125)) (Lam i Ix (a2 Ip (V e @ V i)
    (a2 Add (V e @ V i) (a2 Scale (a2 Div (a2 Times (num 2) (a2 Pow (V p) (K_ (NatLit 2)))) (num 125))
                                  (minus1 (V e @ V i) (V P @ (V e @ V i))))))).
Definition anames := ["Λ"; "e"; "π"]. Definition atypes := [Op; Ix ~> St; Num].
Definition alpha_core : core atypes Num.
Proof. let o := eval lazy in (parse anames atypes (ALPHA "Λ" "e" "π" "i")) in
       match o with Some (existT _ _ ?e) => exact e end. Defined.
Theorem ALPHA_well_formed : parse anames atypes (ALPHA "Λ" "e" "π" "i") = Some (existT _ Num alpha_core).
Proof. lazy. reflexivity. Qed.
Theorem ALPHA_latin : parse ["P"; "b"; "p"] atypes (ALPHA "P" "b" "p" "m") = Some (existT _ Num alpha_core).
Proof. lazy. reflexivity. Qed.

(* ================= 4. ITS VALUE ================= *)
Lemma diag_entry : forall d n, (n < 125)%nat -> sip W (frame n) (diag d (frame n)) = d n.
Proof.
  intros d n Hn. cbn [sip W]. rewrite (rsum_ext _ _ (fun k => if Nat.eqb k n then d n else 0)).
  - assert (Z : forall m, (m <= n)%nat -> rsum m (fun k => if Nat.eqb k n then d n else 0) = 0).
    { induction m; intros; [reflexivity|]. cbn [rsum]. rewrite IHm by lia. destruct (Nat.eqb_spec m n); [lia|lra]. }
    assert (Y : forall m, (n < m)%nat -> rsum m (fun k => if Nat.eqb k n then d n else 0) = d n).
    { induction m; intros; [lia|]. cbn [rsum]. destruct (Nat.eqb_spec m n).
      - subst. rewrite Z by lia. lra. - rewrite IHm by lia. lra. }
    now apply Y.
  - intros k Hk. rewrite at_diag. unfold at_, frame. destruct bool_dec as [p|p].
    + cbn [proj1_sig]. destruct (Nat.eqb_spec k n); subst; lra. + apply Nat.ltb_lt in Hk. congruence.
Qed.
(* the kept states, counted in integers so that small machines and browsers can check it *)
Definition keepz (n : nat) : Z := if ((10 <=? n) && (n <? 35) || (90 <=? n) && (n <? 112))%nat then 1%Z else 0%Z.
Fixpoint zsum (n : nat) (f : nat -> Z) : Z := match n with O => 0%Z | S k => (zsum k f + f k)%Z end.
Lemma rsum_zsum : forall n, rsum n keep = IZR (zsum n keepz).
Proof.
  induction n as [|n IH]; [reflexivity|]. cbn [rsum zsum]. rewrite plus_IZR, IH. f_equal.
  unfold keep, keepz. destruct ((10 <=? n) && (n <? 35) || (90 <=? n) && (n <? 112))%nat; reflexivity.
Qed.
Lemma keep_count : zsum 125 keepz = 47%Z.
Proof. lazy. reflexivity. Qed.
Lemma keep_total : rsum 125 keep = 47.
Proof. rewrite rsum_zsum, keep_count. reflexivity. Qed.
Lemma rsum_affine : forall n c f, rsum n (fun k => 1 + c * (1 - f k)) = INR n + c * (INR n - rsum n f).
Proof. induction n; intros; [simpl; ring|]. cbn [rsum]. rewrite IHn, S_INR. ring. Qed.
Lemma INR_125 : INR 125 = 125.
Proof. rewrite INR_IZR_INZ. reflexivity. Qed.

Definition aenv : env W atypes := (diag keep, (frame, (PI, tt))).
Theorem ALPHA_value : (mean alpha_core aenv : R) = 125 + 156 * PI ^ 2 / 125.
Proof.
  cbv [alpha_core]. cbn [mean dcon dvar fst snd den aenv].
  set (c := 2 * PI ^ 2 / 125).
  transitivity (rsum 125 (fun n => 1 + c * (1 - keep n))).
  - apply rsum_ext. intros n Hn.
    rewrite <- (diag_entry (fun k => 1 + c * (1 - keep k)) n Hn).
    f_equal. apply functional_extensionality. intro i. unfold diag. cbn [sadd smul W]. ring.
  - rewrite rsum_affine, keep_total, INR_125. unfold c. field.
Qed.
(* the same number, written with Omega_c and the volume of the group *)
Theorem alpha_from_omega : (mean alpha_core aenv : R) = 125 + Vcap PI * (1 - 47 / 125).
Proof. rewrite ALPHA_value. destruct volume_SU2 as [_ ->]. field. Qed.

(* ================= 5. IT SURVIVES EVERY RE-EXPRESSION ================= *)
Definition acarry {T} (B : reexpress W T) : env T atypes :=
  ((fun y => to B (diag keep (fro B y))), ((fun n => to B (frame n)), (PI, tt))).
Lemma acarried : forall T (B : reexpress W T), rel_env B atypes aenv (acarry B).
Proof. intros T B. repeat split; simpl; intros; subst; try rewrite fro_to; auto. Qed.
Theorem ALPHA_everywhere : forall T (B : reexpress W T) ms s', renamed anames ms (ALPHA "Λ" "e" "π" "i") s' ->
  exists e', parse ms atypes s' = Some (existT _ Num e') /\ (mean e' (acarry B) : R) = 125 + 156 * PI ^ 2 / 125.
Proof.
  intros T B ms s' H.
  destruct (number_survives _ _ _ _ H _ _ B _ _ _ (acarried T B) _ ALPHA_well_formed) as [e' [P Q]].
  exists e'. split; [exact P|]. rewrite <- Q. apply ALPHA_value.
Qed.

(* ================= 6. FROM THE GAUGE TERM TO THE COUPLING ================= *)
(* L = -(z/4) F^2 with unit charge has e^2 = 1/z; alpha = e^2/(4 pi) *)
Theorem maxwell : forall z, 0 < z -> / ((/ z) / (4 * PI)) = 4 * PI * z.
Proof. intros z Hz. pose proof PI_RGT_0. field. split; lra. Qed.

Print Assumptions ALPHA_value.
Print Assumptions ALPHA_everywhere.
