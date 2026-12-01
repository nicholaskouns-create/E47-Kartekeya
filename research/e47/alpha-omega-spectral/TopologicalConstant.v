From Coq Require Import QArith.
Open Scope Q_scope.
Definition qnat (n : nat) : Q := inject_Z (Z.of_nat n).
Fixpoint harmonic (n : nat) : Q :=
  match n with O => 0 | S k => harmonic k + 1 / qnat (S k) end.
Definition coeff (n : nat) : Q :=
  qnat n * qnat n * (harmonic (2*n)%nat - harmonic n) + qnat n / 8.
Definition coupling (n : nat) : Q := (78/125) * coeff n.
Theorem per_state : (5/8)/125 == 1/200.
Proof. reflexivity. Qed.
Theorem base : coupling 1 == 39/100.
Proof. vm_compute. reflexivity. Qed.
Theorem winding_2 : coeff 2 == 31/12.
Proof. vm_compute. reflexivity. Qed.
Theorem winding_3 : coeff 3 == 237/40.
Proof. vm_compute. reflexivity. Qed.
Theorem winding_4 : coeff 4 == 2237/210.
Proof. vm_compute. reflexivity. Qed.
Theorem winding_5 : coeff 5 == 4225/252.
Proof. vm_compute. reflexivity. Qed.
Theorem winding_6 : coeff 6 == 37369/1540.
Proof. vm_compute. reflexivity. Qed.
