(* E47 · The selector at rest, the balance of the complement, and the flock.
   Coq 8.18 stdlib only (ZArith, Reals, Lra, Psatz). No Admitted, no Axiom. *)

From Coq Require Import ZArith Reals Lra Psatz.
Open Scope Z_scope.

(* Casimir spectrum of V2⊗V2⊗V2 with multiplicities *)
Definition d0 := 1.  Definition d2 := 9.  Definition d6 := 25. Definition d12 := 28.
Definition d20 := 27. Definition d30 := 22. Definition d42 := 13.

Definition k (l : Z) := (l - 6) * (l - 30).

(* I · moments *)
Theorem moments :
  d0+d2+d6+d12+d20+d30+d42 = 125 /\
  0*d0+2*d2+6*d6+12*d12+20*d20+30*d30+42*d42 = 2250 /\
  0*d0+4*d2+36*d6+144*d12+400*d20+900*d30+1764*d42 = 58500.
Proof. vm_compute. repeat split; reflexivity. Qed.

Theorem mu_sigma : 2250 = 18 * 125 /\ 58500 * 125 - 2250 * 2250 = 144 * 125 * 125.
Proof. vm_compute. split; reflexivity. Qed.

(* II · the selector is trace-free *)
Theorem trace_K_zero :
  d0*k 0 + d2*k 2 + d6*k 6 + d12*k 12 + d20*k 20 + d30*k 30 + d42*k 42 = 0.
Proof. vm_compute. reflexivity. Qed.

(* least squares picks other nodes: (x−9)(x−34) is orthogonal to 1 and x *)
Definition g (l : Z) := l*l - 43*l + 306.
Theorem gauss_nodes :
  d0*g 0 + d2*g 2 + d6*g 6 + d12*g 12 + d20*g 20 + d30*g 30 + d42*g 42 = 0 /\
  d0*0*g 0 + d2*2*g 2 + d6*6*g 6 + d12*12*g 12 + d20*20*g 20 + d30*30*g 30 + d42*42*g 42 = 0.
Proof. vm_compute. split; reflexivity. Qed.

(* III · the balance of the complement *)
Theorem balance :
  d0*k 0 + d2*k 2 + d42*k 42 = 6804 /\ d12*k 12 + d20*k 20 = -6804 /\ k 6 = 0 /\ k 30 = 0.
Proof. vm_compute. repeat split; reflexivity. Qed.

(* IV · the flock: four hidden sectors cannot be told apart *)
Theorem second_flock :
  7+1+31+26 = d0+d2+d12+d20 /\
  0*7+2*1+12*31+20*26 = 0*d0+2*d2+12*d12+20*d20 /\
  0*7+4*1+144*31+400*26 = 0*d0+4*d2+144*d12+400*d20.
Proof. vm_compute. repeat split; reflexivity. Qed.

Close Scope Z_scope.
Open Scope R_scope.

(* Theorem 6A · the selector at rest: real stationary points of
   (a−μ)²+(b−μ)² on (a−μ)(b−μ) = −σ², written in u = a−μ, v = b−μ *)
Theorem selector_at_rest : forall s u v l : R,
  0 < s -> 2*u + l*v = 0 -> 2*v + l*u = 0 -> u*v = - s^2 ->
  (u = s /\ v = - s) \/ (u = - s /\ v = s).
Proof.
  intros s u v l Hs H1 H2 Hc.
  assert (Hsq : (u - v) * (u + v) = 0) by nra.
  destruct (Rmult_integral _ _ Hsq) as [Huv | Huv].
  - exfalso. assert (v = u) by lra. subst v. nra.
  - assert (Hv : v = - u) by lra. subst v.
    assert (Hu : (u - s) * (u + s) = 0) by nra.
    destruct (Rmult_integral _ _ Hu) as [Ha | Ha].
    + left. split; lra.
    + right. split; lra.
Qed.

(* the flock: three distinct nodes determine three multiplicities *)
Theorem flock_unique : forall a b c x y z : R,
  a <> b -> a <> c -> b <> c ->
  x + y + z = 0 -> a*x + b*y + c*z = 0 -> a^2*x + b^2*y + c^2*z = 0 ->
  x = 0 /\ y = 0 /\ z = 0.
Proof.
  intros a b c x y z Hab Hac Hbc H0 H1 H2.
  assert (Ex : x * ((a - b) * (a - c)) = 0).
  { replace (x * ((a - b) * (a - c))) with
      ((a^2*x + b^2*y + c^2*z) - (b + c)*(a*x + b*y + c*z) + b*c*(x + y + z)) by ring.
    rewrite H0, H1, H2. ring. }
  assert (Ey : y * ((b - a) * (b - c)) = 0).
  { replace (y * ((b - a) * (b - c))) with
      ((a^2*x + b^2*y + c^2*z) - (a + c)*(a*x + b*y + c*z) + a*c*(x + y + z)) by ring.
    rewrite H0, H1, H2. ring. }
  assert (Ez : z * ((c - a) * (c - b)) = 0).
  { replace (z * ((c - a) * (c - b))) with
      ((a^2*x + b^2*y + c^2*z) - (a + b)*(a*x + b*y + c*z) + a*b*(x + y + z)) by ring.
    rewrite H0, H1, H2. ring. }
  assert (Nab : a - b <> 0) by lra. assert (Nac : a - c <> 0) by lra.
  assert (Nbc : b - c <> 0) by lra.
  repeat split.
  - destruct (Rmult_integral _ _ Ex) as [H|H]; [exact H|].
    destruct (Rmult_integral _ _ H); contradiction.
  - destruct (Rmult_integral _ _ Ey) as [H|H]; [exact H|].
    destruct (Rmult_integral _ _ H); lra.
  - destruct (Rmult_integral _ _ Ez) as [H|H]; [exact H|].
    destruct (Rmult_integral _ _ H); lra.
Qed.

(* V · the η law: I·C = a along any kernel-preserving step gives η = −1/C₁ *)
Theorem eta_law : forall a c0 c1 : R,
  a <> 0 -> c0 <> 0 -> c1 <> 0 -> c1 <> c0 ->
  ((a/c1 - a/c0) / (c1 - c0)) * (a/c0) / ((a/c0) * (a/c0)) = - (1 / c1).
Proof.
  intros a c0 c1 Ha H0 H1 Hne.
  assert (c1 - c0 <> 0) by lra.
  field. repeat split; auto.
Qed.
