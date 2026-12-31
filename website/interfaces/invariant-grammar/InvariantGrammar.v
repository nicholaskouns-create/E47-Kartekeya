(* Invariant Grammar: a small typed language whose sentences keep their meaning
   when their symbols are renamed or their space is re-expressed.
   Nicholas Shane Kouns, DO - AIMS Research Institute. Coq 8.18, standard library only. *)
From Coq Require Import Reals Lra Lia String List ZArith FunctionalExtensionality Eqdep_dec Bool.
Import ListNotations.
Open Scope R_scope.

(* ================= 1. TYPES AND CONSTANTS ================= *)
Inductive ty := St | Num | Ix | Prp | Arr (a b : ty).
Infix "~>" := Arr (at level 60, right associativity).
Definition ty_eq (a b : ty) : {a = b} + {a <> b}. Proof. decide equality. Defined.

Inductive con : ty -> Type :=
| Zero : con St | Add : con (St ~> St ~> St) | Scale : con (Num ~> St ~> St)
| Ip : con (St ~> St ~> Num)
| Lit (z : Z) : con Num | Plus : con (Num ~> Num ~> Num) | Times : con (Num ~> Num ~> Num)
| Div : con (Num ~> Num ~> Num) | Pow : con (Num ~> Ix ~> Num)
| NatLit (n : nat) : con Ix | Sum : con (Ix ~> (Ix ~> Num) ~> Num)
| Iter : con ((St ~> St) ~> Ix ~> St ~> St)
| EqSt : con (St ~> St ~> Prp) | EqNum : con (Num ~> Num ~> Prp) | Le : con (Num ~> Num ~> Prp)
| LtIx : con (Ix ~> Ix ~> Prp) | EqIx : con (Ix ~> Ix ~> Prp)
| And : con (Prp ~> Prp ~> Prp) | Imp : con (Prp ~> Prp ~> Prp) | Not : con (Prp ~> Prp)
| AllSt : con ((St ~> Prp) ~> Prp) | AllNum : con ((Num ~> Prp) ~> Prp) | AllIx : con ((Ix ~> Prp) ~> Prp)
| ExSt : con ((St ~> Prp) ~> Prp).

(* ================= 2. SENTENCES AS WRITTEN, WITH NAMES ================= *)
Inductive raw :=
| V (x : string) | K_ {t} (c : con t) | App (f a : raw) | Lam (x : string) (t : ty) (b : raw).

(* the grammar beneath the letters: no names, only positions and types *)
Inductive var : list ty -> ty -> Type :=
| VZ {G t} : var (t :: G) t | VS {G t u} (v : var G t) : var (u :: G) t.
Inductive core : list ty -> ty -> Type :=
| CV {G t} (v : var G t) : core G t | CK {G t} (c : con t) : core G t
| CApp {G a b} (f : core G (a ~> b)) (x : core G a) : core G b
| CLam {G a b} (e : core (a :: G) b) : core G (a ~> b).

Definition some_core G := {t : ty & core G t}.
Definition some_var G := {t : ty & var G t}.
Fixpoint lookup (ns : list string) (G : list ty) (x : string) : option (some_var G) :=
  match ns, G return option (some_var G) with
  | n :: ns', t :: G' => if String.eqb n x then Some (existT _ t VZ)
      else match lookup ns' G' x with Some (existT _ u v) => Some (existT _ u (VS v)) | None => None end
  | _, _ => None end.

Definition apply {G} (f a : some_core G) : option (some_core G) :=
  match f with existT _ tf cf =>
    match tf return core G tf -> option (some_core G) with
    | p ~> q => fun cf => match a with existT _ ta ca =>
        match ty_eq ta p with left e => Some (existT _ q (CApp cf (eq_rect ta (core G) ca p e))) | right _ => None end end
    | _ => fun _ => None end cf end.

(* the parser: None means the sentence is malformed *)
Fixpoint parse (ns : list string) (G : list ty) (s : raw) : option (some_core G) :=
  match s with
  | V x => match lookup ns G x with Some (existT _ t v) => Some (existT _ t (CV v)) | None => None end
  | K_ c => Some (existT _ _ (CK c))
  | App f a => match parse ns G f, parse ns G a with Some f', Some a' => apply f' a' | _, _ => None end
  | Lam x t b => match parse (x :: ns) (t :: G) b with
      Some (existT _ u e) => Some (existT _ (t ~> u) (CLam e)) | None => None end end.

(* ================= 3. MEANING ================= *)
Record space := { X :> Type; s0 : X; sadd : X -> X -> X; smul : R -> X -> X; sip : X -> X -> R }.
Fixpoint den (S : space) (t : ty) : Type :=
  match t with St => X S | Num => R | Ix => nat | Prp => Prop | a ~> b => den S a -> den S b end.
Fixpoint rsum (n : nat) (f : nat -> R) : R := match n with O => 0 | S k => rsum k f + f k end.
Fixpoint iter {A} (f : A -> A) (n : nat) (x : A) : A := match n with O => x | S k => f (iter f k x) end.

Definition dcon (S : space) {t} (c : con t) : den S t :=
  match c in con t return den S t with
  | Zero => s0 S | Add => sadd S | Scale => smul S | Ip => sip S
  | Lit z => IZR z | Plus => Rplus | Times => Rmult | Div => Rdiv | Pow => pow
  | NatLit n => n | Sum => rsum | Iter => iter
  | EqSt => @eq (X S) | EqNum => @eq R | Le => Rle | LtIx => lt | EqIx => @eq nat
  | And => and | Imp => fun p q : Prop => p -> q | Not => not
  | AllSt => fun P : X S -> Prop => forall x, P x | AllNum => fun P : R -> Prop => forall x, P x
  | AllIx => fun P : nat -> Prop => forall x, P x | ExSt => fun P : X S -> Prop => exists x, P x end.

Fixpoint env (S : space) (G : list ty) : Type := match G with [] => unit | t :: G' => (den S t * env S G')%type end.
Fixpoint dvar {S G t} (v : var G t) : env S G -> den S t :=
  match v with VZ => fun r => fst r | VS v => fun r => dvar v (snd r) end.
Fixpoint mean {S G t} (e : core G t) : env S G -> den S t :=
  match e with CV v => dvar v | CK c => fun _ => dcon S c
  | CApp f x => fun r => mean f r (mean x r) | CLam b => fun r x => mean b (x, r) end.

(* ================= 4. FIRST HALF: RENAMING ================= *)
(* two names point to the same place *)
Inductive same_place : list string -> list string -> string -> string -> Prop :=
| sp_here x y ns ms : same_place (x :: ns) (y :: ms) x y
| sp_next a b x y ns ms : a <> x -> b <> y -> same_place ns ms x y -> same_place (a :: ns) (b :: ms) x y.
Inductive renamed : list string -> list string -> raw -> raw -> Prop :=
| rn_v ns ms x y : same_place ns ms x y -> renamed ns ms (V x) (V y)
| rn_k ns ms t (c : con t) : renamed ns ms (K_ c) (K_ c)
| rn_app ns ms f g a b : renamed ns ms f g -> renamed ns ms a b -> renamed ns ms (App f a) (App g b)
| rn_lam ns ms x y t a b : renamed (x :: ns) (y :: ms) a b -> renamed ns ms (Lam x t a) (Lam y t b).

Lemma lookup_same : forall ns ms x y, same_place ns ms x y -> forall G, lookup ns G x = lookup ms G y.
Proof.
  induction 1; intros [|t G]; simpl; auto.
  - now rewrite !String.eqb_refl.
  - apply String.eqb_neq in H, H0. rewrite H, H0, IHsame_place. reflexivity.
Qed.
Theorem renaming : forall ns ms s s', renamed ns ms s s' -> forall G, parse ns G s = parse ms G s'.
Proof.
  induction 1; intros G; simpl.
  - now rewrite (lookup_same _ _ _ _ H).
  - reflexivity.
  - now rewrite IHrenamed1, IHrenamed2.
  - now rewrite IHrenamed.
Qed.

Fixpoint ren (r : string -> string) (s : raw) : raw :=
  match s with V x => V (r x) | K_ c => K_ c | App f a => App (ren r f) (ren r a) | Lam x t b => Lam (r x) t (ren r b) end.
Theorem alphabet_change : forall r, (forall a b, r a = r b -> a = b) ->
  forall s ns G, parse (map r ns) G (ren r s) = parse ns G s.
Proof.
  intros r inj. assert (L : forall ns G x, lookup (map r ns) G (r x) = lookup ns G x).
  { induction ns as [|n ns IH]; intros [|t G] x; simpl; auto.
    destruct (String.eqb_spec n x), (String.eqb_spec (r n) (r x)); subst; auto; try congruence.
    - exfalso; auto. - now rewrite IH. }
  induction s; intros ns G; simpl; auto.
  - now rewrite L. - now rewrite IHs1, IHs2.
  - now rewrite <- (IHs (x :: ns)).
Qed.

(* ================= 5. SECOND HALF: RE-EXPRESSION ================= *)
Record reexpress (S T : space) := {
  to : X S -> X T; fro : X T -> X S;
  fro_to : forall x, fro (to x) = x; to_fro : forall y, to (fro y) = y;
  to_0 : to (s0 S) = s0 T; to_add : forall x y, to (sadd S x y) = sadd T (to x) (to y);
  to_mul : forall a x, to (smul S a x) = smul T a (to x);
  to_ip : forall x y, sip T (to x) (to y) = sip S x y }.
Arguments to {S T}. Arguments fro {S T}.

Fixpoint rel {S T} (B : reexpress S T) (t : ty) : den S t -> den T t -> Prop :=
  match t with St => fun x y => to B x = y | Num => fun a b => a = b | Ix => fun a b => a = b
  | Prp => fun p q => p <-> q | a ~> b => fun f g => forall x y, rel B a x y -> rel B b (f x) (g y) end.
Fixpoint rel_env {S T} (B : reexpress S T) (G : list ty) : env S G -> env T G -> Prop :=
  match G with [] => fun _ _ => True | t :: G' => fun r s => rel B t (fst r) (fst s) /\ rel_env B G' (snd r) (snd s) end.

Lemma con_rel : forall S T (B : reexpress S T) t (c : con t), rel B t (dcon S c) (dcon T c).
Proof.
  intros S T B t c; destruct c; cbn [rel dcon]; try (intros; subst; tauto); try (intros; subst; reflexivity).
  - apply to_0.
  - intros; subst; apply to_add.
  - intros; subst; apply to_mul.
  - intros; subst; symmetry; apply to_ip.
  - intros n m E f g H; subst m. induction n as [|k IH]; [reflexivity|]. simpl in *. rewrite IH, (H k k eq_refl). reflexivity.
  - intros f g H n m E x y Hx; subst m. induction n as [|k IH]; [exact Hx|]. exact (H _ _ IH).
  - intros x y Hx x' y' Hx'; subst. split; [congruence|]. intro E.
    rewrite <- (fro_to _ _ B x), <- (fro_to _ _ B x'). now rewrite E.
  - intros P Q H; split; intros H1 z.
    + rewrite <- (to_fro _ _ B z). apply (H (fro B z) _ eq_refl), H1.
    + apply (H z _ eq_refl), H1.
  - intros P Q H; split; intros H1 z; apply (H z z eq_refl), H1.
  - intros P Q H; split; intros H1 z; apply (H z z eq_refl), H1.
  - intros P Q H; split; intros [z Hz].
    + exists (to B z). now apply (H z _ eq_refl).
    + exists (fro B z). apply (H _ _ eq_refl). now rewrite to_fro.
Qed.
Theorem re_expression : forall S T (B : reexpress S T) G t (e : core G t) r s,
  rel_env B G r s -> rel B t (mean e r) (mean e s).
Proof.
  intros S T B G t e; induction e; intros r s H; simpl.
  - induction v; simpl in *; [apply H | apply IHv, H].
  - apply con_rel.
  - exact (IHe1 r s H _ _ (IHe2 r s H)).
  - intros x y Hxy. apply IHe. split; auto.
Qed.

(* ================= 6. THE JOINING THEOREM ================= *)
Theorem invariant_grammar :
  forall ns ms s s', renamed ns ms s s' ->
  forall S T (B : reexpress S T) G r r', rel_env B G r r' ->
  forall t (e : core G t), parse ns G s = Some (existT _ t e) ->
  exists e', parse ms G s' = Some (existT _ t e') /\ rel B t (mean e r) (mean e' r').
Proof.
  intros ns ms s s' H S T B G r r' Hr t e He. exists e. split.
  - now rewrite <- (renaming _ _ _ _ H). - now apply re_expression.
Qed.
(* read at a statement: true in one form exactly when true in the other *)
Corollary truth_survives : forall ns ms s s', renamed ns ms s s' ->
  forall S T (B : reexpress S T) G r r', rel_env B G r r' ->
  forall e, parse ns G s = Some (existT _ Prp e) ->
  exists e', parse ms G s' = Some (existT _ Prp e') /\ ((mean e r : Prop) <-> (mean e' r' : Prop)).
Proof. intros. exact (invariant_grammar _ _ _ _ H _ _ B _ _ _ H0 _ _ H1). Qed.
(* read at a number: the same number *)
Corollary number_survives : forall ns ms s s', renamed ns ms s s' ->
  forall S T (B : reexpress S T) G r r', rel_env B G r r' ->
  forall e, parse ns G s = Some (existT _ Num e) ->
  exists e', parse ms G s' = Some (existT _ Num e') /\ (mean e r : R) = mean e' r'.
Proof. intros. exact (invariant_grammar _ _ _ _ H _ _ B _ _ _ H0 _ _ H1). Qed.
