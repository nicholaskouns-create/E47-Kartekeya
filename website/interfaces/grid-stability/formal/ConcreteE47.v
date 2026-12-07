From Coq Require Import ZArith List Bool Reals Lra Psatz.
Require Import GridBounds.
Import ListNotations.
Open Scope Z_scope.
Module ConcreteE47.
Definition digit (s d:nat) := Nat.modulo (Nat.div s d) 5.
Definition wt (s:nat) := (digit s 25 + digit s 5 + digit s 1)%nat.
Definition basis (k:nat) := filter (fun s => Nat.eqb (wt s) k) (seq 0 125).
Definition binom4 (a:nat) : Z := nth a [1;4;6;4;1] 0.
Definition metric (s:nat) := binom4 (digit s 25)*binom4 (digit s 5)*binom4 (digit s 1).
Definition lower (r s:nat) : Z :=
 fold_left (fun z d => z + if Nat.ltb (digit s d) 4 && Nat.eqb r (s+d) then Z.of_nat (digit s d+1) else 0) [25%nat;5%nat;1%nat] 0.
Definition cas (r s:nat) : Z :=
 let m := 6-Z.of_nat (wt s) in
 (if Nat.eqb r s then m*(m+1) else 0) +
 fold_left (fun z d => z + if Nat.ltb 0 (digit s d) then Z.of_nat (5-digit s d)*lower r (s-d)%nat else 0) [25%nat;5%nat;1%nat] 0.
Record Mode := mode { l:Z; v:list Z; g:Z; scale:Z }.
Definition dot (u v:list Z) : Z := fold_left Z.add (map (fun p => fst p * snd p) (combine u v)) 0.
Definition coord (m:Mode) (i:nat) := nth i (v m) 0.
Definition nodes : list Z := [0;2;6;12;20;30;42].
Definition eqvec (u v:list Z) := if list_eq_dec Z.eq_dec u v then true else false.
Definition checkBlock (k:nat) (D:Z) (ms:list Mode) : bool :=
 let b := basis k in let ix := seq 0 (length b) in let w := map metric b in
 let A := map (fun r => map (cas r) b) b in
 Nat.eqb (length ms) (length b) && Z.ltb 0 D &&
 forallb (fun u => existsb (Z.eqb (l u)) nodes && Nat.eqb (length (v u)) (length b) &&
 Z.ltb 0 (g u) && Z.eqb (scale u*g u) D &&
 forallb (fun i => Z.eqb (dot (nth i A []) (v u)) (l u*coord u i)) ix &&
 forallb (fun a => Z.eqb (dot (map (fun p=>fst p*snd p) (combine w (v u))) (v a))
 (if eqvec (v u) (v a) then g u else 0)) ms) ms &&
 forallb (fun i => forallb (fun j =>
 Z.eqb (fold_left (fun z u => z+scale u*coord u i*coord u j*nth j w 0) ms 0)
 (if Nat.eqb i j then D else 0)) ix) ix.

Definition block0 : list Mode := [
  mode 42 [1] 1 1].
Theorem block0_verified : checkBlock 0%nat 1 block0 = true.
Proof. vm_compute. reflexivity. Qed.

Definition block1 : list Mode := [
  mode 30 [(-2); 1; 1] 24 1;
  mode 30 [0; (-1); 1] 8 3;
  mode 42 [1; 1; 1] 12 2].
Theorem block1_verified : checkBlock 1%nat 24 block1 = true.
Proof. vm_compute. reflexivity. Qed.

Definition block2 : list Mode := [
  mode 20 [56; (-21); 12; (-21); 12; 12] 36960 1;
  mode 20 [0; 3; (-4); (-3); 0; 4] 480 77;
  mode 20 [0; 0; 4; 0; (-3); 4] 336 110;
  mode 30 [(-4); (-1); 2; (-1); 2; 2] 240 154;
  mode 30 [0; (-1); (-2); 1; 0; 2] 80 462;
  mode 42 [1; 1; 1; 1; 1; 1] 66 560].
Theorem block2_verified : checkBlock 2%nat 36960 block2 = true.
Proof. vm_compute. reflexivity. Qed.

Definition block3 : list Mode := [
  mode 12 [(-28); 7; (-3); 2; 7; (-3); 2; (-3); 2; 2] 6720 66;
  mode 12 [0; (-5); 5; (-6); 5; 0; (-2); (-5); 2; 6] 2880 154;
  mode 12 [0; 0; (-4); 12; 0; 3; (-2); (-4); (-2); 12] 2688 165;
  mode 12 [0; 0; 0; (-2); 0; 0; 1; 0; (-1); 2] 80 5544;
  mode 20 [84; 7; (-15); 18; 7; (-15); 18; (-15); 18; 18] 73920 6;
  mode 20 [0; 3; 1; (-6); (-3); 0; (-2); (-1); 2; 6] 960 462;
  mode 20 [0; 0; 4; 12; 0; (-3); (-2); 4; (-2); 12] 2688 165;
  mode 30 [(-2); (-1); 0; 1; (-1); 0; 1; 0; 1; 1] 120 3696;
  mode 30 [0; (-1); (-2); (-3); 1; 0; (-1); 2; 1; 3] 360 1232;
  mode 42 [1; 1; 1; 1; 1; 1; 1; 1; 1; 1] 220 2016].
Theorem block3_verified : checkBlock 3%nat 443520 block3 = true.
Proof. vm_compute. reflexivity. Qed.

Definition block4 : list Mode := [
  mode 6 [280; (-35); 10; (-5); 4; (-35); 10; (-5); 4; 10; (-5); 4; (-5); 4; 4] 141120 22;
  mode 6 [0; 15; (-10); 9; (-12); (-15); 0; 3; (-6); 10; (-3); 0; (-9); 6; 12] 20160 154;
  mode 6 [0; 0; 8; (-18); 48; 0; (-6); 3; 6; 8; 3; (-8); (-18); 6; 48] 28224 110;
  mode 6 [0; 0; 0; 2; (-16); 0; 0; (-1); 2; 0; 1; 0; (-2); (-2); 16] 960 3234;
  mode 6 [0; 0; 0; 0; 12; 0; 0; 0; (-3); 0; 0; 2; 0; (-3); 12] 720 4312;
  mode 12 [(-112); (-7); 8; (-7); 8; (-7); 8; (-7); 8; 8; (-7); 8; (-7); 8; 8] 40320 77;
  mode 12 [0; (-5); 0; 3; (-8); 5; 0; 1; (-4); 0; (-1); 0; (-3); 4; 8] 1920 1617;
  mode 12 [0; 0; (-4); 0; 24; 0; 3; 0; 3; (-4); 0; (-4); 0; 3; 24] 4032 770;
  mode 12 [0; 0; 0; (-2); (-8); 0; 0; 1; 1; 0; (-1); 0; 2; (-1); 8] 480 6468;
  mode 20 [336; 105; (-16); (-27); 72; 105; (-16); (-27); 72; (-16); (-27); 72; (-27); 72; 72] 1034880 3;
  mode 20 [0; 9; 8; (-3); (-24); (-9); 0; (-1); (-12); (-8); 1; 0; 3; 12; 24] 13440 231;
  mode 20 [0; 0; 4; 12; 24; 0; (-3); (-2); 3; 4; (-2); (-4); 12; 3; 24] 9408 330;
  mode 30 [(-8); (-5); (-2); 1; 4; (-5); (-2); 1; 4; (-2); 1; 4; 1; 4; 4] 2880 1078;
  mode 30 [0; (-1); (-2); (-3); (-4); 1; 0; (-1); (-2); 2; 1; 0; 3; 2; 4] 960 3234;
  mode 42 [1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1] 495 6272].
Theorem block4_verified : checkBlock 4%nat 3104640 block4 = true.
Proof. vm_compute. reflexivity. Qed.

Definition block5 : list Mode := [
  mode 2 [(-30); 10; (-6); 6; 30; 0; (-2); 3; (-6); (-10); 2; 0; (-2); 6; (-3); 2; (-6); 6] 16800 118095120;
  mode 2 [0; (-8); 12; (-24); 0; 6; (-2); (-3); 24; (-8); (-2); 4; (-4); 12; (-3); (-4); (-24); 24] 26880 73809450;
  mode 2 [0; 0; (-4); 24; 0; 0; 2; (-3); (-24); 0; (-2); 0; 12; 4; 3; (-12); (-24); 24] 19200 103333230;
  mode 6 [80; (-10); (-4); 14; (-10); (-10); 2; 5; (-22); (-10); 8; (-4); (-4); 14; (-13); 14; (-22); 32] 80640 24603150;
  mode 6 [0; 18; (-12); (-6); (-30); (-6); (-2); 3; 30; 18; 0; 4; (-12); (-6); (-3); (-6); (-18); 48] 48384 41005250;
  mode 6 [0; 0; 48; (-108); 60; (-15); (-14); 0; (-36); 0; 24; (-2); 48; (-48); (-9); (-48); 84; 96] 483840 4100525;
  mode 6 [0; 0; 0; 60; (-12); 3; (-2); (-12); (-12); 0; 0; 10; 0; 0; (-15); 0; 60; 0] 69120 28703675;
  mode 6 [0; 0; 0; 0; 12; (-3); 2; (-3); 12; 0; 0; 0; 0; 0; 0; 0; 0; 0] 2880 688888200;
  mode 12 [(-100); (-10); 14; (-4); (-40); 5; 8; (-7); (-16); 20; 2; (-10); 8; (-4); (-13); 32; (-16); 56] 144000 13777764;
  mode 12 [0; (-20); (-4); 24; 40; 5; 2; 7; (-4); 0; (-2); 0; (-18); (-16); 3; (-2); 16; 44] 48000 41333292;
  mode 12 [0; 0; (-44); (-56); (-60); 15; 12; 7; 76; (-30); (-2); (-10); 22; 14; (-7); (-22); 116; 44] 264000 7515144;
  mode 12 [0; 0; 0; (-24); 12; (-3); 2; 3; (-24); 6; (-4); 2; 0; 6; (-3); 0; 12; 0] 12672 156565500;
  mode 20 [444; 158; (-18); (-84); 312; 81; (-40); (-51); 48; 4; (-62); (-18); 136; (-84); 15; 224; 48; 312] 5470080 362700;
  mode 20 [0; 124; 132; 24; (-216); (-39); 22; (-33); (-204); (-128); (-14); (-16); (-134); 24; 75; 10; 240; 228] 3083136 643500;
  mode 20 [0; 0; 40; 120; 36; (-9); (-14); 21; 96; 42; (-8); (-18); 12; 58; 3; (-12); 84; 24] 416640 4761900;
  mode 30 [(-26); (-17); (-8); 1; (-23); (-14); (-5); 4; 13; (-11); (-2); 7; 16; 1; 10; 19; 13; 22] 65520 30280800;
  mode 30 [0; (-5); (-10); (-15); 7; 2; (-3); (-8); (-13); 9; 4; (-1); (-6); 11; 6; 1; 13; 8] 21840 90842400;
  mode 42 [1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1] 792 2505048000].
Theorem block5_verified : checkBlock 5%nat 1983998016000 block5 = true.
Proof. vm_compute. reflexivity. Qed.

Definition block6 : list Mode := [
  mode 0 [24; (-18); 24; (-18); 3; 3; (-18); 24; 3; (-4); 3; 24; (-18); 3; 3; (-18); 24; (-18); 24] 60480 19283550;
  mode 2 [(-26); 12; (-6); 12; 1; (-3); 0; (-6); (-3); 0; 3; 6; 0; 3; (-1); (-12); 6; (-12); 26] 21840 53400600;
  mode 2 [0; (-60); 160; 18; 21; (-11); (-78); (-48); (-24); 0; 24; 48; 78; 11; (-21); (-18); (-160); 60; 0] 873600 1335015;
  mode 2 [0; 0; 0; (-6); 3; (-3); 6; 16; (-2); 0; 2; (-16); (-6); 3; (-3); 6; 0; 0; 0] 9600 121486365;
  mode 6 [24; (-3); (-6); (-3); (-3); 0; 6; (-6); 0; 2; 0; (-6); 6; 0; (-3); (-3); (-6); (-3); 24] 12096 96417750;
  mode 6 [0; 45; (-30); (-27); (-9); (-6); (-18); 42; 12; 2; 12; 42; (-18); (-6); (-9); (-27); (-30); 45; 0] 181440 6427850;
  mode 6 [0; 0; 120; 18; (-9); (-21); (-18); (-24); 6; 16; 6; (-24); (-18); (-21); (-9); 18; 120; 0; 0] 362880 3213925;
  mode 6 [0; 0; 0; 2; (-1); 1; (-2); 0; 0; 0; 0; 0; (-2); 1; (-1); 2; 0; 0; 0] 640 1822295475;
  mode 6 [0; 0; 0; 0; 0; 0; 0; 12; (-3); 2; (-3); 12; 0; 0; 0; 0; 0; 0; 0] 4320 269969700;
  mode 12 [(-16); (-3); 4; (-3); 1; 2; 0; 4; 2; 0; (-2); (-4); 0; (-2); (-1); 3; (-4); 3; 16] 5760 202477275;
  mode 12 [0; (-25); (-20); 19; 3; 2; 16; (-4); (-2); 0; 2; 4; (-16); (-2); (-3); (-19); 20; 25; 0] 48000 24297273;
  mode 12 [0; 0; (-20); (-6); 3; 2; (-9); (-4); (-2); 0; 2; 4; 9; (-2); (-3); 6; 20; 0; 0] 12000 97189092;
  mode 12 [0; 0; 0; (-2); 1; (-1); 2; (-8); 1; 0; (-1); 8; (-2); 1; (-1); 2; 0; 0; 0] 1600 728918190;
  mode 20 [232; 111; 12; 111; 34; (-21); (-54); 12; (-21); (-32); (-21); 12; (-54); (-21); 34; 111; 12; 111; 232] 2143680 544050;
  mode 20 [0; 93; 148; (-81); (-6); 31; 30; (-84); (-27); (-8); (-27); (-84); 30; 31; (-6); (-81); 148; 93; 0] 1208256 965250;
  mode 20 [0; 0; 12; 6; (-3); 0; 15; 20; 2; (-4); 2; 20; 15; 0; (-3); 6; 12; 0; 0] 20832 55984500;
  mode 30 [(-4); (-3); (-2); (-3); (-2); (-1); 0; (-2); (-1); 0; 1; 2; 0; 1; 2; 3; 2; 3; 4] 2016 578506500;
  mode 30 [0; (-1); (-2); 1; 0; (-1); (-2); 2; 1; 0; (-1); (-2); 2; 1; 0; (-1); 2; 1; 0] 672 1735519500;
  mode 42 [1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1] 924 1262196000].
Theorem block6_verified : checkBlock 6%nat 1166269104000 block6 = true.
Proof. vm_compute. reflexivity. Qed.

Definition block7 : list Mode := [
  mode 2 [(-30); 30; 10; 0; (-10); (-6); (-2); 2; 6; 6; 3; 0; (-3); (-6); (-6); (-2); 2; 6] 16800 4444440;
  mode 2 [0; 0; (-8); 6; (-8); 12; (-2); (-2); 12; (-24); (-3); 4; (-3); (-24); 24; (-4); (-4); 24] 26880 2777775;
  mode 2 [0; 0; 0; 0; 0; (-4); 2; (-2); 4; 24; (-3); 0; 3; (-24); (-24); 12; (-12); 24] 19200 3888885;
  mode 6 [80; (-10); (-10); (-10); (-10); (-4); 2; 8; 14; 14; 5; (-4); (-13); (-22); (-22); (-4); 14; 32] 80640 925925;
  mode 6 [0; 210; (-30); (-30); (-30); 36; 22; 8; (-6); (-54); (-33); (-12); 9; 30; 78; 36; (-6); (-48)] 564480 132275;
  mode 6 [0; 0; 24; (-18); 24; (-12); 2; 2; (-12); (-24); (-3); 4; (-3); (-24); 72; (-12); (-12); 72] 112896 661375;
  mode 6 [0; 0; 0; 0; 0; 4; (-2); 2; (-4); (-8); 1; 0; (-1); 8; (-8); 4; (-4); 8] 3840 19444425;
  mode 6 [0; 0; 0; 0; 0; 0; 0; 0; 0; 12; (-3); 2; (-3); 12; 0; 0; 0; 0] 2880 25925900;
  mode 12 [(-100); (-40); (-10); 5; 20; 14; 8; 2; (-4); (-4); (-7); (-10); (-13); (-16); (-16); 8; 32; 56] 144000 518518;
  mode 12 [0; (-140); 40; 5; (-30); (-16); (-2); 12; 26; (-24); (-17); (-10); (-3); 4; 104; 48; (-8); (-64)] 336000 222222;
  mode 12 [0; 0; (-12); 9; (-12); (-12); 2; 2; (-12); 24; 3; (-4); 3; 24; 36; (-6); (-6); 36] 40320 1851850;
  mode 12 [0; 0; 0; 0; 0; (-2); 1; (-1); 2; (-8); 1; 0; (-1); 8; (-2); 1; (-1); 2] 1200 62222160;
  mode 20 [444; 312; 158; 81; 4; (-18); (-40); (-62); (-84); (-84); (-51); (-18); 15; 48; 48; 136; 224; 312] 5470080 13650;
  mode 20 [0; 252; (-120); 27; 174; (-80); (-38); 4; 46; 120; 57; (-6); (-69); (-132); 312; 144; (-24); (-192)] 3480960 21450;
  mode 20 [0; 0; 4; (-3); 4; 12; (-2); (-2); 12; 24; 3; (-4); 3; 24; 12; (-2); (-2); 12] 18816 3968250;
  mode 30 [(-26); (-23); (-17); (-14); (-11); (-8); (-5); (-2); 1; 1; 4; 7; 10; 13; 13; 16; 19; 22] 65520 1139600;
  mode 30 [0; (-7); 5; (-2); (-9); 10; 3; (-4); (-11); 15; 8; 1; (-6); (-13); 13; 6; (-1); (-8)] 21840 3418800;
  mode 42 [1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1] 792 94276000].
Theorem block7_verified : checkBlock 7%nat 74666592000 block7 = true.
Proof. vm_compute. reflexivity. Qed.

Definition block8 : list Mode := [
  mode 6 [280; (-35); (-35); 10; 10; 10; (-5); (-5); (-5); (-5); 4; 4; 4; 4; 4] 141120 22;
  mode 6 [0; 15; (-15); (-10); 0; 10; 9; 3; (-3); (-9); (-12); (-6); 0; 6; 12] 20160 154;
  mode 6 [0; 0; 0; 8; (-6); 8; (-18); 3; 3; (-18); 48; 6; (-8); 6; 48] 28224 110;
  mode 6 [0; 0; 0; 0; 0; 0; 2; (-1); 1; (-2); (-16); 2; 0; (-2); 16] 960 3234;
  mode 6 [0; 0; 0; 0; 0; 0; 0; 0; 0; 0; 12; (-3); 2; (-3); 12] 720 4312;
  mode 12 [(-112); (-7); (-7); 8; 8; 8; (-7); (-7); (-7); (-7); 8; 8; 8; 8; 8] 40320 77;
  mode 12 [0; (-5); 5; 0; 0; 0; 3; 1; (-1); (-3); (-8); (-4); 0; 4; 8] 1920 1617;
  mode 12 [0; 0; 0; (-4); 3; (-4); 0; 0; 0; 0; 24; 3; (-4); 3; 24] 4032 770;
  mode 12 [0; 0; 0; 0; 0; 0; (-2); 1; (-1); 2; (-8); 1; 0; (-1); 8] 480 6468;
  mode 20 [336; 105; 105; (-16); (-16); (-16); (-27); (-27); (-27); (-27); 72; 72; 72; 72; 72] 1034880 3;
  mode 20 [0; 9; (-9); 8; 0; (-8); (-3); (-1); 1; 3; (-24); (-12); 0; 12; 24] 13440 231;
  mode 20 [0; 0; 0; 4; (-3); 4; 12; (-2); (-2); 12; 24; 3; (-4); 3; 24] 9408 330;
  mode 30 [(-8); (-5); (-5); (-2); (-2); (-2); 1; 1; 1; 1; 4; 4; 4; 4; 4] 2880 1078;
  mode 30 [0; (-1); 1; (-2); 0; 2; (-3); (-1); 1; 3; (-4); (-2); 0; 2; 4] 960 3234;
  mode 42 [1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1; 1] 495 6272].
Theorem block8_verified : checkBlock 8%nat 3104640 block8 = true.
Proof. vm_compute. reflexivity. Qed.

Definition block9 : list Mode := [
  mode 12 [(-28); 7; 7; (-3); (-3); (-3); 2; 2; 2; 2] 6720 66;
  mode 12 [0; (-5); 5; 5; 0; (-5); (-6); (-2); 2; 6] 2880 154;
  mode 12 [0; 0; 0; (-4); 3; (-4); 12; (-2); (-2); 12] 2688 165;
  mode 12 [0; 0; 0; 0; 0; 0; (-2); 1; (-1); 2] 80 5544;
  mode 20 [84; 7; 7; (-15); (-15); (-15); 18; 18; 18; 18] 73920 6;
  mode 20 [0; 3; (-3); 1; 0; (-1); (-6); (-2); 2; 6] 960 462;
  mode 20 [0; 0; 0; 4; (-3); 4; 12; (-2); (-2); 12] 2688 165;
  mode 30 [(-2); (-1); (-1); 0; 0; 0; 1; 1; 1; 1] 120 3696;
  mode 30 [0; (-1); 1; (-2); 0; 2; (-3); (-1); 1; 3] 360 1232;
  mode 42 [1; 1; 1; 1; 1; 1; 1; 1; 1; 1] 220 2016].
Theorem block9_verified : checkBlock 9%nat 443520 block9 = true.
Proof. vm_compute. reflexivity. Qed.

Definition block10 : list Mode := [
  mode 20 [56; (-21); (-21); 12; 12; 12] 36960 1;
  mode 20 [0; 3; (-3); (-4); 0; 4] 480 77;
  mode 20 [0; 0; 0; 4; (-3); 4] 336 110;
  mode 30 [(-4); (-1); (-1); 2; 2; 2] 240 154;
  mode 30 [0; (-1); 1; (-2); 0; 2] 80 462;
  mode 42 [1; 1; 1; 1; 1; 1] 66 560].
Theorem block10_verified : checkBlock 10%nat 36960 block10 = true.
Proof. vm_compute. reflexivity. Qed.

Definition block11 : list Mode := [
  mode 30 [(-2); 1; 1] 24 1;
  mode 30 [0; (-1); 1] 8 3;
  mode 42 [1; 1; 1] 12 2].
Theorem block11_verified : checkBlock 11%nat 24 block11 = true.
Proof. vm_compute. reflexivity. Qed.

Definition block12 : list Mode := [
  mode 42 [1] 1 1].
Theorem block12_verified : checkBlock 12%nat 1 block12 = true.
Proof. vm_compute. reflexivity. Qed.

Definition allModes := block0 ++ block1 ++ block2 ++ block3 ++ block4 ++ block5 ++ block6 ++ block7 ++ block8 ++ block9 ++ block10 ++ block11 ++ block12.
Definition multiplicity (a:Z) := length (filter (fun m => Z.eqb (l m) a) allModes).
Theorem census : map multiplicity nodes = [1%nat;9%nat;25%nat;28%nat;27%nat;22%nat;13%nat].
Proof. vm_compute. reflexivity. Qed.
Theorem carrier_dimension : length allModes = 125%nat.
Proof. vm_compute. reflexivity. Qed.
Theorem protected_rank : length (filter (fun m => Z.eqb (l m) 6 || Z.eqb (l m) 30) allModes) = 47%nat.
Proof. vm_compute. reflexivity. Qed.
Theorem complementary_rank : length (filter (fun m => negb (Z.eqb (l m) 6 || Z.eqb (l m) 30)) allModes) = 78%nat.
Proof. vm_compute. reflexivity. Qed.
Theorem basis_partition : map (fun k => length (basis k)) (seq 0 13) = [1%nat;3%nat;6%nat;10%nat;15%nat;18%nat;19%nat;18%nat;15%nat;10%nat;6%nat;3%nat;1%nat].
Proof. vm_compute. reflexivity. Qed.
Definition ksq (c:Z) := (c-6)*(c-6)*(c-30)*(c-30).
Definition numerator (c:Z) := 99144-ksq c.
Theorem exact_factors : map numerator nodes = [66744;86600;99144;87480;79544;99144;-87480].
Proof. vm_compute. reflexivity. Qed.
Theorem minimax_endpoint_balance : 99144*2 = 11664+186624 /\ 87480*17 = 99144*15.
Proof. split; reflexivity. Qed.
Theorem concrete_factor_bound : forallb (fun c => Z.leb (Z.abs (numerator c)) 87480) (filter (fun c => negb (Z.eqb c 6 || Z.eqb c 30)) nodes) = true.
Proof. vm_compute. reflexivity. Qed.

Open Scope R_scope.
Definition q : R := 15/17.
Fixpoint energy (xs:list (R*R)) : R :=
 match xs with [] => 0 | z::zs => snd z*snd z+energy zs end.
Definition step (xs:list (R*R)) : list (R*R) := map (fun z => (fst z,fst z*snd z)) xs.
Fixpoint orbit (xs:list (R*R)) (n:nat) : list (R*R) :=
 match n with O => xs | S k => step (orbit xs k) end.
Definition Valid (xs:list (R*R)) := forall z, In z xs -> Rabs (fst z) <= q.
Lemma energy_nonnegative xs : 0 <= energy xs.
Proof. induction xs as [|[g x] xs IH]; simpl; nra. Qed.
Lemma step_bound xs : Valid xs -> energy (step xs) <= (q*q)*energy xs.
Proof.
 induction xs as [|[g x] xs IH]; intro H; simpl; [lra|].
 assert (Hg : Rabs g <= q) by (apply (H (g,x)); simpl; auto).
 assert (Htail:Valid xs) by (intros z Hz; apply H; simpl; auto).
 specialize (IH Htail).
 apply (proj1 (abs_interval g q)) in Hg. unfold q in *. 
 assert (Hsq : g*g <= (15/17)*(15/17)) by nra.
 assert (Hmul : (g*g)*(x*x) <= ((15/17)*(15/17))*(x*x)).
 { apply Rmult_le_compat_r; nra. }
 nra.
Qed.
Lemma valid_step xs : Valid xs -> Valid (step xs).
Proof.
 intros H z Hz. unfold step in Hz. apply in_map_iff in Hz.
 destruct Hz as [a [<- Ha]]. simpl. apply H; exact Ha.
Qed.
Lemma valid_orbit xs : Valid xs -> forall n, Valid (orbit xs n).
Proof. intros H n; induction n; simpl; auto using valid_step. Qed.
Theorem squared_operator_bound xs : Valid xs -> forall n, energy (orbit xs n) <= (q*q)^n*energy xs.
Proof.
 intro H. apply (geometric_bound (fun n=>energy (orbit xs n)) (q*q)).
 - unfold q; lra.
 - intro n; simpl orbit; apply step_bound; apply valid_orbit; exact H.
Qed.
Theorem residual_energy_limit xs : Valid xs -> Un_cv (fun n=>energy (orbit xs n)) 0.
Proof.
 intro H. apply (geometric_limit (fun n=>energy (orbit xs n)) (q*q)).
 - unfold q; lra.
 - unfold q; lra.
 - intro n; apply energy_nonnegative.
 - intro n; simpl orbit; apply step_bound; apply valid_orbit; exact H.
Qed.
Theorem uniform_operator_limit :
 forall delta:R, 0<delta -> exists N:nat, forall n:nat, (N<=n)%nat ->
 forall xs:list (R*R), Valid xs -> energy xs<=1 -> energy (orbit xs n)<delta.
Proof.
 intros delta Hd.
 destruct (pow_cv_0 (q*q) ltac:(unfold q; split; lra) delta Hd) as [N HN].
 exists N. intros n Hn xs Hv Hu.
 specialize (HN n Hn). unfold Rdist in HN. rewrite Rminus_0_r in HN.
 assert (Hp:0 <= (q*q)^n) by (apply pow_le; unfold q; lra).
 rewrite Rabs_right in HN by lra.
 pose proof (squared_operator_bound xs Hv n) as HB.
 assert (HM:(q*q)^n*energy xs <= (q*q)^n*1) by (apply Rmult_le_compat_l; lra).
 lra.
Qed.
Theorem sharp_endpoint : energy (step [(q,1)]) = q*q /\ energy [(q,1)] = 1.
Proof. simpl; split; ring. Qed.
Theorem optimal_minimax (eps:R) : q <= Rabs (1-eps*11664) \/ q <= Rabs (1-eps*186624).
Proof.
 destruct (Rle_dec eps (1/99144)) as [H|H].
 - left. pose proof (Rle_abs (1-eps*11664)). unfold q. lra.
 - right. assert (Ha : -(1-eps*186624) <= Rabs (1-eps*186624)) by (unfold Rabs; destruct Rcase_abs; lra). unfold q. lra.
Qed.
Print Assumptions census.
Print Assumptions protected_rank.
Print Assumptions squared_operator_bound.
Print Assumptions uniform_operator_limit.
Print Assumptions optimal_minimax.

(* Actual checked modes, with independent amplitudes. *)
Definition complementModes := filter (fun m => negb (Z.eqb (l m) 6 || Z.eqb (l m) 30)) allModes.
Definition factor (m:Mode) : R := IZR (numerator (l m))/99144.
Theorem all_mode_factors : forallb (fun m => Z.leb (Z.abs (numerator (l m))) 87480) complementModes = true.
Proof. vm_compute. reflexivity. Qed.
Lemma factors_from_certificate m : In m complementModes -> Rabs (factor m) <= q.
Proof.
 intro H.
 pose proof all_mode_factors as Hb.
 apply forallb_forall with (x:=m) in Hb; [|exact H].
 apply Z.leb_le in Hb. apply Z.abs_le in Hb.
 destruct Hb as [Hl Hu].
 apply IZR_le in Hl. apply IZR_le in Hu.
 change (-87480 <= IZR (numerator (l m)))%R in Hl.
 change (IZR (numerator (l m)) <= 87480)%R in Hu.
 apply (proj2 (abs_interval _ _)).
 unfold q,factor. lra.
Qed.
Fixpoint coordinates (ms:list Mode) (a:list R) : list (R*R) :=
 match ms,a with m::mt,x::xt => (factor m,x)::coordinates mt xt | _,_ => [] end.
Lemma coordinates_valid ms a :
 (forall m, In m ms -> Rabs (factor m)<=q) -> Valid (coordinates ms a).
Proof.
 revert a. induction ms as [|m ms IH]; intros a H; destruct a as [|x xs]; simpl; try (intros z Hz; contradiction).
 intros z [<-|Hz]; simpl.
 - apply H; simpl; auto.
 - apply (IH xs); [intros w Hw; apply H; simpl; auto|exact Hz].
Qed.
Theorem concrete_squared_operator_bound a n :
 energy (orbit (coordinates complementModes a) n) <= (q*q)^n*energy (coordinates complementModes a).
Proof. apply squared_operator_bound. apply coordinates_valid. exact factors_from_certificate. Qed.
Theorem concrete_uniform_operator_limit :
 forall delta:R, 0<delta -> exists N:nat, forall n:nat, (N<=n)%nat ->
 forall a:list R, energy (coordinates complementModes a)<=1 ->
 energy (orbit (coordinates complementModes a) n)<delta.
Proof.
 intros d Hd. destruct (uniform_operator_limit d Hd) as [N HN].
 exists N. intros n Hn a Ha. apply HN; auto.
 apply coordinates_valid. exact factors_from_certificate.
Qed.
Close Scope R_scope.
Open Scope Z_scope.
Definition mask (c:Z) : Z := if Z.eqb c 6 || Z.eqb c 30 then 1 else 0.
Theorem projector_identities : forallb (fun c =>
 Z.eqb (mask c*mask c) (mask c) && Z.eqb (ksq c*mask c) 0 &&
 Z.eqb (numerator c*mask c) (99144*mask c)) nodes = true.
Proof. vm_compute. reflexivity. Qed.
Theorem extremal_sector_present : existsb (fun m => Z.eqb (l m) 12) complementModes = true.
Proof. vm_compute. reflexivity. Qed.
Print Assumptions concrete_squared_operator_bound.
Print Assumptions concrete_uniform_operator_limit.


Open Scope R_scope.
Definition gridEnergy (a:list R) : R := energy (coordinates complementModes a).
Theorem grid_filter_step a b :
 coordinates complementModes b = step (coordinates complementModes a) ->
 gridEnergy b <= (q*q)*gridEnergy a.
Proof.
 intro H. unfold gridEnergy. rewrite H.
 apply step_bound. apply coordinates_valid. exact factors_from_certificate.
Qed.

Theorem concrete_nonlinear_grid_bridge
 (g:nat->GridPoint) (a b:nat->list R) (r e target:nat->R) (D c:R) :
 (forall k, length(a k)=78%nat) -> (forall k, length(b k)=78%nat) ->
 (forall k, GridHyp(g k)) ->
 (forall k, 0<=e k) -> (forall k, gridEnergy(a k)=e k*e k) ->
 (forall k, gridEnergy(b k)-gridEnergy(a k)= -D*(gw(g k)*gw(g k))+r k) ->
 (forall k, r k<=D*(gw(g k)*gw(g k))) ->
 (forall k, coordinates complementModes(a(S k))=step(coordinates complementModes(b k))) ->
 0<=c -> (forall k, Rabs(gFpost(g k)-target k)<=c*e k) ->
 (forall k, GridSafe(g k) /\ gridEnergy(a(S k))<=gridEnergy(a k)) /\
 (forall n, gridEnergy(a n)<=(q*q)^n*gridEnergy(a O)) /\
 (forall n, e n<=q^n*e O) /\
 (forall n, Rabs(gFpost(g n)-target n)<=c*(q^n*e O)) /\
 Un_cv e 0 /\ (e O=0 -> forall n,e n=0).
Proof.
 intros HA HB HG HE Henergy Hbal Hdiss Hupdate HC Hreadout.
 change q with gridQ.
 apply (nonlinear_casimir_lagrangian_bridge g (fun k=>gridEnergy(a k))
 (fun k=>gridEnergy(b k)) r e target D c); try assumption.
 intro k. apply grid_filter_step. apply Hupdate.
Qed.

Theorem concrete_nonlinear_energy_bridge
 (a b:nat->list R) (w r:nat->R) (D:R) :
 (forall k, length(a k)=78%nat) -> (forall k, length(b k)=78%nat) ->
 (forall k, gridEnergy(b k)-gridEnergy(a k)= -D*(w k*w k)+r k) ->
 (forall k, r k<=D*(w k*w k)) ->
 (forall k, coordinates complementModes(a(S k))=step(coordinates complementModes(b k))) ->
 (forall k, gridEnergy(a(S k))<=gridEnergy(a k)) /\
 (forall n, gridEnergy(a n)<=(q*q)^n*gridEnergy(a O)) /\
 Un_cv (fun k=>gridEnergy(a k)) 0.
Proof.
 intros HA HB Hbal Hdiss Hupdate.
 change q with gridQ.
 apply (nonlinear_casimir_energy_bridge (fun k=>gridEnergy(a k))
 (fun k=>gridEnergy(b k)) w r D); try assumption.
 - intro k. apply energy_nonnegative.
 - intro k. apply grid_filter_step. apply Hupdate.
Qed.
Print Assumptions concrete_nonlinear_grid_bridge.
Print Assumptions concrete_nonlinear_energy_bridge.


Definition eulerStage M D h (a:list R) := map (nonlinearEuler M D h) a.
Lemma coordinates_euler ms a M D h :
 coordinates ms (eulerStage M D h a) =
 map (fun z => (fst z,nonlinearEuler M D h (snd z))) (coordinates ms a).
Proof.
 revert a; induction ms as [|m ms IH]; intros [|x xs]; simpl; auto.
 unfold eulerStage in *. simpl. now rewrite IH.
Qed.
Lemma energy_euler_map xs M D h :
 0<M -> 0<D -> 0<=h -> h<=2*M/D ->
 energy (map (fun z => (fst z,nonlinearEuler M D h (snd z))) xs)<=energy xs.
Proof.
 intros HM HD HH HS.
 induction xs as [|[g x] xs IH]; simpl; [lra|].
 pose proof (nonlinearEuler_energy_le M D h x HM HD HH HS); lra.
Qed.
Theorem grid_euler_energy_le a M D h :
 0<M -> 0<D -> 0<=h -> h<=2*M/D ->
 gridEnergy(eulerStage M D h a)<=gridEnergy a.
Proof. intros. unfold gridEnergy. rewrite coordinates_euler. apply energy_euler_map; assumption. Qed.
Definition protectedStage (p:list R) M D h a :=
 (p,step(coordinates complementModes(eulerStage M D h a))).
Theorem protectedStage_preserves p a M D h : fst(protectedStage p M D h a)=p.
Proof. reflexivity. Qed.
Theorem explicit_euler_grid_bridge
 (g:nat->GridPoint) (a:nat->list R) (e target:nat->R) (M D h c:R) :
 0<M -> 0<D -> 0<=h -> h<=2*M/D ->
 (forall k,length(a k)=78%nat) ->
 (forall k,GridHyp(g k)) ->
 (forall k,0<=e k) -> (forall k,gridEnergy(a k)=e k*e k) ->
 (forall k,coordinates complementModes(a(S k))=step(coordinates complementModes(eulerStage M D h(a k)))) ->
 0<=c -> (forall k,Rabs(gFpost(g k)-target k)<=c*e k) ->
 (forall k,GridSafe(g k) /\ gridEnergy(a(S k))<=gridEnergy(a k)) /\
 (forall n,gridEnergy(a n)<=(q*q)^n*gridEnergy(a O)) /\
 (forall n,e n<=q^n*e O) /\
 (forall n,Rabs(gFpost(g n)-target n)<=c*(q^n*e O)) /\
 Un_cv e 0 /\ (e O=0 -> forall n,e n=0).
Proof.
 intros HM HD HH HS HA HG HE Henergy Hupdate HC HR.
 set (b:=fun k=>eulerStage M D h(a k)).
 set (r:=fun k=>gridEnergy(b k)-gridEnergy(a k)+D*(gw(g k)*gw(g k))).
 change q with gridQ.
 apply (nonlinear_casimir_lagrangian_bridge g (fun k=>gridEnergy(a k))
 (fun k=>gridEnergy(b k)) r e target D c); try assumption.
 - intro k. unfold r. ring.
 - intro k. unfold r,b. pose proof (grid_euler_energy_le (a k) M D h HM HD HH HS); lra.
 - intro k. apply grid_filter_step. apply Hupdate.
Qed.
Print Assumptions explicit_euler_grid_bridge.
Print Assumptions protectedStage_preserves.

End ConcreteE47.
