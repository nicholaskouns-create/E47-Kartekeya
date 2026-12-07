import GridBounds
namespace ConcreteE47
set_option maxRecDepth 100000
set_option maxHeartbeats 0

-- Packed product basis s = 25*a + 5*b + c, with binomial metric.
def digit (s d : Nat) : Nat := (s / d) % 5
def wt (s : Nat) : Nat := digit s 25 + digit s 5 + digit s 1
def basis (k : Nat) : List Nat := (List.range 125).filter (fun s => wt s == k)
def binom4 (a : Nat) : Int := ([1,4,6,4,1] : List Int).getD a 0
def metric (s : Nat) : Int := binom4 (digit s 25) * binom4 (digit s 5) * binom4 (digit s 1)
def lower (r s : Nat) : Int :=
  ([25,5,1] : List Nat).foldl (fun z d => z + if decide (digit s d < 4) && (r == s+d) then Int.ofNat (digit s d + 1) else 0) 0
def cas (r s : Nat) : Int :=
  let m : Int := 6 - Int.ofNat (wt s)
  (if r == s then m*(m+1) else 0) +
  ([25,5,1] : List Nat).foldl (fun z d =>
    z + if 0 < digit s d then Int.ofNat (5-digit s d) * lower r (s-d) else 0) 0

structure Mode where
  l : Int
  v : List Int
  g : Int
  scale : Int
deriving Repr

def dot (u v : List Int) : Int := (List.zipWith (· * ·) u v).foldl (· + ·) 0
def coord (m : Mode) (i : Nat) : Int := m.v.getD i 0
def nodes : List Int := [0,2,6,12,20,30,42]
def checkBlock (k : Nat) (D : Int) (ms : List Mode) : Bool :=
  let b := basis k
  let ix := List.range b.length
  let w := b.map metric
  let A := b.map (fun r => b.map (cas r))
  (ms.length == b.length) && decide (0 < D) &&
  ms.all (fun u => nodes.contains u.l && (u.v.length == b.length) &&
    decide (0 < u.g) && (u.scale*u.g == D) &&
    ix.all (fun i => dot (A.getD i []) u.v == u.l*coord u i) &&
    ms.all (fun v => dot (List.zipWith (· * ·) w u.v) v.v ==
      (if u.v == v.v then u.g else 0))) &&
  ix.all (fun i => ix.all (fun j =>
    ms.foldl (fun z u => z + u.scale*coord u i*coord u j*w.getD j 0) 0 ==
      (if i == j then D else 0)))

def block0 : List Mode := [
  ⟨42, [1], 1, 1⟩]
theorem block0_verified : checkBlock 0 1 block0 = true := by decide

def block1 : List Mode := [
  ⟨30, [(-2), 1, 1], 24, 1⟩,
  ⟨30, [0, (-1), 1], 8, 3⟩,
  ⟨42, [1, 1, 1], 12, 2⟩]
theorem block1_verified : checkBlock 1 24 block1 = true := by decide

def block2 : List Mode := [
  ⟨20, [56, (-21), 12, (-21), 12, 12], 36960, 1⟩,
  ⟨20, [0, 3, (-4), (-3), 0, 4], 480, 77⟩,
  ⟨20, [0, 0, 4, 0, (-3), 4], 336, 110⟩,
  ⟨30, [(-4), (-1), 2, (-1), 2, 2], 240, 154⟩,
  ⟨30, [0, (-1), (-2), 1, 0, 2], 80, 462⟩,
  ⟨42, [1, 1, 1, 1, 1, 1], 66, 560⟩]
theorem block2_verified : checkBlock 2 36960 block2 = true := by decide

def block3 : List Mode := [
  ⟨12, [(-28), 7, (-3), 2, 7, (-3), 2, (-3), 2, 2], 6720, 66⟩,
  ⟨12, [0, (-5), 5, (-6), 5, 0, (-2), (-5), 2, 6], 2880, 154⟩,
  ⟨12, [0, 0, (-4), 12, 0, 3, (-2), (-4), (-2), 12], 2688, 165⟩,
  ⟨12, [0, 0, 0, (-2), 0, 0, 1, 0, (-1), 2], 80, 5544⟩,
  ⟨20, [84, 7, (-15), 18, 7, (-15), 18, (-15), 18, 18], 73920, 6⟩,
  ⟨20, [0, 3, 1, (-6), (-3), 0, (-2), (-1), 2, 6], 960, 462⟩,
  ⟨20, [0, 0, 4, 12, 0, (-3), (-2), 4, (-2), 12], 2688, 165⟩,
  ⟨30, [(-2), (-1), 0, 1, (-1), 0, 1, 0, 1, 1], 120, 3696⟩,
  ⟨30, [0, (-1), (-2), (-3), 1, 0, (-1), 2, 1, 3], 360, 1232⟩,
  ⟨42, [1, 1, 1, 1, 1, 1, 1, 1, 1, 1], 220, 2016⟩]
theorem block3_verified : checkBlock 3 443520 block3 = true := by decide

def block4 : List Mode := [
  ⟨6, [280, (-35), 10, (-5), 4, (-35), 10, (-5), 4, 10, (-5), 4, (-5), 4, 4], 141120, 22⟩,
  ⟨6, [0, 15, (-10), 9, (-12), (-15), 0, 3, (-6), 10, (-3), 0, (-9), 6, 12], 20160, 154⟩,
  ⟨6, [0, 0, 8, (-18), 48, 0, (-6), 3, 6, 8, 3, (-8), (-18), 6, 48], 28224, 110⟩,
  ⟨6, [0, 0, 0, 2, (-16), 0, 0, (-1), 2, 0, 1, 0, (-2), (-2), 16], 960, 3234⟩,
  ⟨6, [0, 0, 0, 0, 12, 0, 0, 0, (-3), 0, 0, 2, 0, (-3), 12], 720, 4312⟩,
  ⟨12, [(-112), (-7), 8, (-7), 8, (-7), 8, (-7), 8, 8, (-7), 8, (-7), 8, 8], 40320, 77⟩,
  ⟨12, [0, (-5), 0, 3, (-8), 5, 0, 1, (-4), 0, (-1), 0, (-3), 4, 8], 1920, 1617⟩,
  ⟨12, [0, 0, (-4), 0, 24, 0, 3, 0, 3, (-4), 0, (-4), 0, 3, 24], 4032, 770⟩,
  ⟨12, [0, 0, 0, (-2), (-8), 0, 0, 1, 1, 0, (-1), 0, 2, (-1), 8], 480, 6468⟩,
  ⟨20, [336, 105, (-16), (-27), 72, 105, (-16), (-27), 72, (-16), (-27), 72, (-27), 72, 72], 1034880, 3⟩,
  ⟨20, [0, 9, 8, (-3), (-24), (-9), 0, (-1), (-12), (-8), 1, 0, 3, 12, 24], 13440, 231⟩,
  ⟨20, [0, 0, 4, 12, 24, 0, (-3), (-2), 3, 4, (-2), (-4), 12, 3, 24], 9408, 330⟩,
  ⟨30, [(-8), (-5), (-2), 1, 4, (-5), (-2), 1, 4, (-2), 1, 4, 1, 4, 4], 2880, 1078⟩,
  ⟨30, [0, (-1), (-2), (-3), (-4), 1, 0, (-1), (-2), 2, 1, 0, 3, 2, 4], 960, 3234⟩,
  ⟨42, [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1], 495, 6272⟩]
theorem block4_verified : checkBlock 4 3104640 block4 = true := by decide

def block5 : List Mode := [
  ⟨2, [(-30), 10, (-6), 6, 30, 0, (-2), 3, (-6), (-10), 2, 0, (-2), 6, (-3), 2, (-6), 6], 16800, 118095120⟩,
  ⟨2, [0, (-8), 12, (-24), 0, 6, (-2), (-3), 24, (-8), (-2), 4, (-4), 12, (-3), (-4), (-24), 24], 26880, 73809450⟩,
  ⟨2, [0, 0, (-4), 24, 0, 0, 2, (-3), (-24), 0, (-2), 0, 12, 4, 3, (-12), (-24), 24], 19200, 103333230⟩,
  ⟨6, [80, (-10), (-4), 14, (-10), (-10), 2, 5, (-22), (-10), 8, (-4), (-4), 14, (-13), 14, (-22), 32], 80640, 24603150⟩,
  ⟨6, [0, 18, (-12), (-6), (-30), (-6), (-2), 3, 30, 18, 0, 4, (-12), (-6), (-3), (-6), (-18), 48], 48384, 41005250⟩,
  ⟨6, [0, 0, 48, (-108), 60, (-15), (-14), 0, (-36), 0, 24, (-2), 48, (-48), (-9), (-48), 84, 96], 483840, 4100525⟩,
  ⟨6, [0, 0, 0, 60, (-12), 3, (-2), (-12), (-12), 0, 0, 10, 0, 0, (-15), 0, 60, 0], 69120, 28703675⟩,
  ⟨6, [0, 0, 0, 0, 12, (-3), 2, (-3), 12, 0, 0, 0, 0, 0, 0, 0, 0, 0], 2880, 688888200⟩,
  ⟨12, [(-100), (-10), 14, (-4), (-40), 5, 8, (-7), (-16), 20, 2, (-10), 8, (-4), (-13), 32, (-16), 56], 144000, 13777764⟩,
  ⟨12, [0, (-20), (-4), 24, 40, 5, 2, 7, (-4), 0, (-2), 0, (-18), (-16), 3, (-2), 16, 44], 48000, 41333292⟩,
  ⟨12, [0, 0, (-44), (-56), (-60), 15, 12, 7, 76, (-30), (-2), (-10), 22, 14, (-7), (-22), 116, 44], 264000, 7515144⟩,
  ⟨12, [0, 0, 0, (-24), 12, (-3), 2, 3, (-24), 6, (-4), 2, 0, 6, (-3), 0, 12, 0], 12672, 156565500⟩,
  ⟨20, [444, 158, (-18), (-84), 312, 81, (-40), (-51), 48, 4, (-62), (-18), 136, (-84), 15, 224, 48, 312], 5470080, 362700⟩,
  ⟨20, [0, 124, 132, 24, (-216), (-39), 22, (-33), (-204), (-128), (-14), (-16), (-134), 24, 75, 10, 240, 228], 3083136, 643500⟩,
  ⟨20, [0, 0, 40, 120, 36, (-9), (-14), 21, 96, 42, (-8), (-18), 12, 58, 3, (-12), 84, 24], 416640, 4761900⟩,
  ⟨30, [(-26), (-17), (-8), 1, (-23), (-14), (-5), 4, 13, (-11), (-2), 7, 16, 1, 10, 19, 13, 22], 65520, 30280800⟩,
  ⟨30, [0, (-5), (-10), (-15), 7, 2, (-3), (-8), (-13), 9, 4, (-1), (-6), 11, 6, 1, 13, 8], 21840, 90842400⟩,
  ⟨42, [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1], 792, 2505048000⟩]
theorem block5_verified : checkBlock 5 1983998016000 block5 = true := by decide

def block6 : List Mode := [
  ⟨0, [24, (-18), 24, (-18), 3, 3, (-18), 24, 3, (-4), 3, 24, (-18), 3, 3, (-18), 24, (-18), 24], 60480, 19283550⟩,
  ⟨2, [(-26), 12, (-6), 12, 1, (-3), 0, (-6), (-3), 0, 3, 6, 0, 3, (-1), (-12), 6, (-12), 26], 21840, 53400600⟩,
  ⟨2, [0, (-60), 160, 18, 21, (-11), (-78), (-48), (-24), 0, 24, 48, 78, 11, (-21), (-18), (-160), 60, 0], 873600, 1335015⟩,
  ⟨2, [0, 0, 0, (-6), 3, (-3), 6, 16, (-2), 0, 2, (-16), (-6), 3, (-3), 6, 0, 0, 0], 9600, 121486365⟩,
  ⟨6, [24, (-3), (-6), (-3), (-3), 0, 6, (-6), 0, 2, 0, (-6), 6, 0, (-3), (-3), (-6), (-3), 24], 12096, 96417750⟩,
  ⟨6, [0, 45, (-30), (-27), (-9), (-6), (-18), 42, 12, 2, 12, 42, (-18), (-6), (-9), (-27), (-30), 45, 0], 181440, 6427850⟩,
  ⟨6, [0, 0, 120, 18, (-9), (-21), (-18), (-24), 6, 16, 6, (-24), (-18), (-21), (-9), 18, 120, 0, 0], 362880, 3213925⟩,
  ⟨6, [0, 0, 0, 2, (-1), 1, (-2), 0, 0, 0, 0, 0, (-2), 1, (-1), 2, 0, 0, 0], 640, 1822295475⟩,
  ⟨6, [0, 0, 0, 0, 0, 0, 0, 12, (-3), 2, (-3), 12, 0, 0, 0, 0, 0, 0, 0], 4320, 269969700⟩,
  ⟨12, [(-16), (-3), 4, (-3), 1, 2, 0, 4, 2, 0, (-2), (-4), 0, (-2), (-1), 3, (-4), 3, 16], 5760, 202477275⟩,
  ⟨12, [0, (-25), (-20), 19, 3, 2, 16, (-4), (-2), 0, 2, 4, (-16), (-2), (-3), (-19), 20, 25, 0], 48000, 24297273⟩,
  ⟨12, [0, 0, (-20), (-6), 3, 2, (-9), (-4), (-2), 0, 2, 4, 9, (-2), (-3), 6, 20, 0, 0], 12000, 97189092⟩,
  ⟨12, [0, 0, 0, (-2), 1, (-1), 2, (-8), 1, 0, (-1), 8, (-2), 1, (-1), 2, 0, 0, 0], 1600, 728918190⟩,
  ⟨20, [232, 111, 12, 111, 34, (-21), (-54), 12, (-21), (-32), (-21), 12, (-54), (-21), 34, 111, 12, 111, 232], 2143680, 544050⟩,
  ⟨20, [0, 93, 148, (-81), (-6), 31, 30, (-84), (-27), (-8), (-27), (-84), 30, 31, (-6), (-81), 148, 93, 0], 1208256, 965250⟩,
  ⟨20, [0, 0, 12, 6, (-3), 0, 15, 20, 2, (-4), 2, 20, 15, 0, (-3), 6, 12, 0, 0], 20832, 55984500⟩,
  ⟨30, [(-4), (-3), (-2), (-3), (-2), (-1), 0, (-2), (-1), 0, 1, 2, 0, 1, 2, 3, 2, 3, 4], 2016, 578506500⟩,
  ⟨30, [0, (-1), (-2), 1, 0, (-1), (-2), 2, 1, 0, (-1), (-2), 2, 1, 0, (-1), 2, 1, 0], 672, 1735519500⟩,
  ⟨42, [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1], 924, 1262196000⟩]
theorem block6_verified : checkBlock 6 1166269104000 block6 = true := by decide

def block7 : List Mode := [
  ⟨2, [(-30), 30, 10, 0, (-10), (-6), (-2), 2, 6, 6, 3, 0, (-3), (-6), (-6), (-2), 2, 6], 16800, 4444440⟩,
  ⟨2, [0, 0, (-8), 6, (-8), 12, (-2), (-2), 12, (-24), (-3), 4, (-3), (-24), 24, (-4), (-4), 24], 26880, 2777775⟩,
  ⟨2, [0, 0, 0, 0, 0, (-4), 2, (-2), 4, 24, (-3), 0, 3, (-24), (-24), 12, (-12), 24], 19200, 3888885⟩,
  ⟨6, [80, (-10), (-10), (-10), (-10), (-4), 2, 8, 14, 14, 5, (-4), (-13), (-22), (-22), (-4), 14, 32], 80640, 925925⟩,
  ⟨6, [0, 210, (-30), (-30), (-30), 36, 22, 8, (-6), (-54), (-33), (-12), 9, 30, 78, 36, (-6), (-48)], 564480, 132275⟩,
  ⟨6, [0, 0, 24, (-18), 24, (-12), 2, 2, (-12), (-24), (-3), 4, (-3), (-24), 72, (-12), (-12), 72], 112896, 661375⟩,
  ⟨6, [0, 0, 0, 0, 0, 4, (-2), 2, (-4), (-8), 1, 0, (-1), 8, (-8), 4, (-4), 8], 3840, 19444425⟩,
  ⟨6, [0, 0, 0, 0, 0, 0, 0, 0, 0, 12, (-3), 2, (-3), 12, 0, 0, 0, 0], 2880, 25925900⟩,
  ⟨12, [(-100), (-40), (-10), 5, 20, 14, 8, 2, (-4), (-4), (-7), (-10), (-13), (-16), (-16), 8, 32, 56], 144000, 518518⟩,
  ⟨12, [0, (-140), 40, 5, (-30), (-16), (-2), 12, 26, (-24), (-17), (-10), (-3), 4, 104, 48, (-8), (-64)], 336000, 222222⟩,
  ⟨12, [0, 0, (-12), 9, (-12), (-12), 2, 2, (-12), 24, 3, (-4), 3, 24, 36, (-6), (-6), 36], 40320, 1851850⟩,
  ⟨12, [0, 0, 0, 0, 0, (-2), 1, (-1), 2, (-8), 1, 0, (-1), 8, (-2), 1, (-1), 2], 1200, 62222160⟩,
  ⟨20, [444, 312, 158, 81, 4, (-18), (-40), (-62), (-84), (-84), (-51), (-18), 15, 48, 48, 136, 224, 312], 5470080, 13650⟩,
  ⟨20, [0, 252, (-120), 27, 174, (-80), (-38), 4, 46, 120, 57, (-6), (-69), (-132), 312, 144, (-24), (-192)], 3480960, 21450⟩,
  ⟨20, [0, 0, 4, (-3), 4, 12, (-2), (-2), 12, 24, 3, (-4), 3, 24, 12, (-2), (-2), 12], 18816, 3968250⟩,
  ⟨30, [(-26), (-23), (-17), (-14), (-11), (-8), (-5), (-2), 1, 1, 4, 7, 10, 13, 13, 16, 19, 22], 65520, 1139600⟩,
  ⟨30, [0, (-7), 5, (-2), (-9), 10, 3, (-4), (-11), 15, 8, 1, (-6), (-13), 13, 6, (-1), (-8)], 21840, 3418800⟩,
  ⟨42, [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1], 792, 94276000⟩]
theorem block7_verified : checkBlock 7 74666592000 block7 = true := by decide

def block8 : List Mode := [
  ⟨6, [280, (-35), (-35), 10, 10, 10, (-5), (-5), (-5), (-5), 4, 4, 4, 4, 4], 141120, 22⟩,
  ⟨6, [0, 15, (-15), (-10), 0, 10, 9, 3, (-3), (-9), (-12), (-6), 0, 6, 12], 20160, 154⟩,
  ⟨6, [0, 0, 0, 8, (-6), 8, (-18), 3, 3, (-18), 48, 6, (-8), 6, 48], 28224, 110⟩,
  ⟨6, [0, 0, 0, 0, 0, 0, 2, (-1), 1, (-2), (-16), 2, 0, (-2), 16], 960, 3234⟩,
  ⟨6, [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 12, (-3), 2, (-3), 12], 720, 4312⟩,
  ⟨12, [(-112), (-7), (-7), 8, 8, 8, (-7), (-7), (-7), (-7), 8, 8, 8, 8, 8], 40320, 77⟩,
  ⟨12, [0, (-5), 5, 0, 0, 0, 3, 1, (-1), (-3), (-8), (-4), 0, 4, 8], 1920, 1617⟩,
  ⟨12, [0, 0, 0, (-4), 3, (-4), 0, 0, 0, 0, 24, 3, (-4), 3, 24], 4032, 770⟩,
  ⟨12, [0, 0, 0, 0, 0, 0, (-2), 1, (-1), 2, (-8), 1, 0, (-1), 8], 480, 6468⟩,
  ⟨20, [336, 105, 105, (-16), (-16), (-16), (-27), (-27), (-27), (-27), 72, 72, 72, 72, 72], 1034880, 3⟩,
  ⟨20, [0, 9, (-9), 8, 0, (-8), (-3), (-1), 1, 3, (-24), (-12), 0, 12, 24], 13440, 231⟩,
  ⟨20, [0, 0, 0, 4, (-3), 4, 12, (-2), (-2), 12, 24, 3, (-4), 3, 24], 9408, 330⟩,
  ⟨30, [(-8), (-5), (-5), (-2), (-2), (-2), 1, 1, 1, 1, 4, 4, 4, 4, 4], 2880, 1078⟩,
  ⟨30, [0, (-1), 1, (-2), 0, 2, (-3), (-1), 1, 3, (-4), (-2), 0, 2, 4], 960, 3234⟩,
  ⟨42, [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1], 495, 6272⟩]
theorem block8_verified : checkBlock 8 3104640 block8 = true := by decide

def block9 : List Mode := [
  ⟨12, [(-28), 7, 7, (-3), (-3), (-3), 2, 2, 2, 2], 6720, 66⟩,
  ⟨12, [0, (-5), 5, 5, 0, (-5), (-6), (-2), 2, 6], 2880, 154⟩,
  ⟨12, [0, 0, 0, (-4), 3, (-4), 12, (-2), (-2), 12], 2688, 165⟩,
  ⟨12, [0, 0, 0, 0, 0, 0, (-2), 1, (-1), 2], 80, 5544⟩,
  ⟨20, [84, 7, 7, (-15), (-15), (-15), 18, 18, 18, 18], 73920, 6⟩,
  ⟨20, [0, 3, (-3), 1, 0, (-1), (-6), (-2), 2, 6], 960, 462⟩,
  ⟨20, [0, 0, 0, 4, (-3), 4, 12, (-2), (-2), 12], 2688, 165⟩,
  ⟨30, [(-2), (-1), (-1), 0, 0, 0, 1, 1, 1, 1], 120, 3696⟩,
  ⟨30, [0, (-1), 1, (-2), 0, 2, (-3), (-1), 1, 3], 360, 1232⟩,
  ⟨42, [1, 1, 1, 1, 1, 1, 1, 1, 1, 1], 220, 2016⟩]
theorem block9_verified : checkBlock 9 443520 block9 = true := by decide

def block10 : List Mode := [
  ⟨20, [56, (-21), (-21), 12, 12, 12], 36960, 1⟩,
  ⟨20, [0, 3, (-3), (-4), 0, 4], 480, 77⟩,
  ⟨20, [0, 0, 0, 4, (-3), 4], 336, 110⟩,
  ⟨30, [(-4), (-1), (-1), 2, 2, 2], 240, 154⟩,
  ⟨30, [0, (-1), 1, (-2), 0, 2], 80, 462⟩,
  ⟨42, [1, 1, 1, 1, 1, 1], 66, 560⟩]
theorem block10_verified : checkBlock 10 36960 block10 = true := by decide

def block11 : List Mode := [
  ⟨30, [(-2), 1, 1], 24, 1⟩,
  ⟨30, [0, (-1), 1], 8, 3⟩,
  ⟨42, [1, 1, 1], 12, 2⟩]
theorem block11_verified : checkBlock 11 24 block11 = true := by decide

def block12 : List Mode := [
  ⟨42, [1], 1, 1⟩]
theorem block12_verified : checkBlock 12 1 block12 = true := by decide

def allModes : List Mode := block0 ++ block1 ++ block2 ++ block3 ++ block4 ++ block5 ++ block6 ++ block7 ++ block8 ++ block9 ++ block10 ++ block11 ++ block12
def multiplicity (a : Int) : Nat := (allModes.filter (fun m => m.l == a)).length
theorem census : nodes.map multiplicity = [1,9,25,28,27,22,13] := by decide
theorem carrier_dimension : allModes.length = 125 := by decide
theorem protected_rank : (allModes.filter (fun m => m.l == 6 || m.l == 30)).length = 47 := by decide
theorem complementary_rank : (allModes.filter (fun m => !(m.l == 6 || m.l == 30))).length = 78 := by decide
theorem basis_partition : (List.range 13).map (fun k => (basis k).length) = [1,3,6,10,15,18,19,18,15,10,6,3,1] := by decide
def ksq (c : Int) : Int := (c-6)*(c-6)*(c-30)*(c-30)
def numerator (c : Int) : Int := 99144 - ksq c
theorem exact_factors : nodes.map numerator = [66744,86600,99144,87480,79544,99144,-87480] := by decide
theorem minimax_endpoint_balance : (99144 : Int) * 2 = 11664 + 186624 ∧ 87480 * 17 = (99144 : Int) * 15 := by decide
theorem concrete_factor_bound : (nodes.filter (fun c => !(c == 6 || c == 30))).all (fun c => decide ((numerator c).natAbs ≤ 87480)) = true := by decide

-- Exact squared norm in orthonormal spectral coordinates (Rat).
abbrev q : Rat := 15/17
def energy : List (Rat × Rat) → Rat
  | [] => 0
  | z::zs => z.2*z.2 + energy zs
def step : List (Rat × Rat) → List (Rat × Rat) := List.map (fun z => (z.1,z.1*z.2))
def orbit (xs : List (Rat × Rat)) : Nat → List (Rat × Rat)
  | 0 => xs
  | n+1 => step (orbit xs n)
def Valid (xs : List (Rat × Rat)) : Prop := ∀ z ∈ xs, z.1.abs ≤ q

theorem energy_nonnegative (xs : List (Rat × Rat)) : 0 ≤ energy xs := by
  induction xs with
  | nil => decide
  | cons z zs ih =>
    have hz := GridBounds.mul_sq_nonneg' z.2
    simp only [energy]
    grind

theorem step_bound (xs : List (Rat × Rat)) (h : Valid xs) :
    energy (step xs) ≤ (q*q)*energy xs := by
  induction xs with
  | nil => simp [step, energy]
  | cons z zs ih =>
    have hz := GridBounds.sq_le_sq_of_abs_le (h z (by simp))
    have hs := Rat.mul_le_mul_of_nonneg_right hz (GridBounds.mul_sq_nonneg' z.2)
    have hi := ih (fun a ha => h a (by simp [ha]))
    change (z.1*z.2)*(z.1*z.2) + energy (step zs) ≤ (q*q)*(z.2*z.2 + energy zs)
    have he : (z.1*z.2)*(z.1*z.2) = (z.1*z.1)*(z.2*z.2) := by grind
    rw [he]
    grind

theorem valid_step (xs : List (Rat × Rat)) (h : Valid xs) : Valid (step xs) := by
  intro z hz
  obtain ⟨a, ha, he⟩ := List.mem_map.mp hz
  rw [← he]
  exact h a ha

theorem valid_orbit (xs : List (Rat × Rat)) (h : Valid xs) (n : Nat) : Valid (orbit xs n) := by
  induction n with
  | zero => exact h
  | succ n ih => exact valid_step _ ih

theorem squared_operator_bound (xs : List (Rat × Rat)) (h : Valid xs) (n : Nat) :
    energy (orbit xs n) ≤ (q*q)^n * energy xs := by
  exact GridBounds.geometric_bound (q := q*q) (by grind)
    (fun k => step_bound _ (valid_orbit xs h k)) n

theorem residual_energy_limit (xs : List (Rat × Rat)) (h : Valid xs) :
    GridBounds.SeqLim (fun n => energy (orbit xs n)) 0 :=
  GridBounds.geometric_limit (q := q*q) (by grind) (by grind)
    (fun n => energy_nonnegative _) (fun n => step_bound _ (valid_orbit xs h n))

theorem uniform_operator_limit :
    ∀ δ : Rat, 0 < δ → ∃ N : Nat, ∀ n ≥ N, ∀ xs : List (Rat × Rat),
      Valid xs → energy xs ≤ 1 → energy (orbit xs n) < δ := by
  intro δ hδ
  obtain ⟨N,hN⟩ := GridBounds.pow_seq_lim_zero (q := q*q) (by grind) (by grind) δ hδ
  refine ⟨N, ?_⟩
  intro n hn xs hx hu
  have hb := squared_operator_bound xs hx n
  have hp : 0 ≤ (q*q)^n := Rat.pow_nonneg (a := q*q) (n := n) (by grind)
  have hm := Rat.mul_le_mul_of_nonneg_left hu hp
  have ht := hN n hn
  have ha := GridBounds.abs_lt_iff'.mp ht
  grind

theorem sharp_endpoint : energy (step [(q,1)]) = q*q ∧ energy [(q,1)] = 1 := by simp [step, energy]; grind

theorem optimal_minimax (eps : Rat) :
    q ≤ (1 - eps*11664).abs ∨ q ≤ (1 - eps*186624).abs := by
  by_cases h : eps ≤ (1:Rat)/99144
  · left
    have hm := Rat.mul_le_mul_of_nonneg_right h (by decide : 0 ≤ (11664:Rat))
    have ha := GridBounds.le_abs_self' (1-eps*11664)
    unfold q
    grind
  · right
    have he : (1:Rat)/99144 ≤ eps := by grind
    have hm := Rat.mul_le_mul_of_nonneg_right he (by decide : 0 ≤ (186624:Rat))
    have ha := GridBounds.neg_le_abs_self' (1-eps*186624)
    unfold q
    grind

#print axioms ConcreteE47.census
#print axioms ConcreteE47.protected_rank
#print axioms ConcreteE47.squared_operator_bound
#print axioms ConcreteE47.uniform_operator_limit
#print axioms ConcreteE47.optimal_minimax

-- Use the actual checked complementary modes, with independently supplied amplitudes.
def complementModes : List Mode := allModes.filter (fun m => !(m.l == 6 || m.l == 30))
def factor (m : Mode) : Rat := (Rat.ofInt (numerator m.l))/99144
theorem all_mode_factors :
    complementModes.all (fun m => m.l == 0 || m.l == 2 || m.l == 12 || m.l == 20 || m.l == 42) = true := by decide
theorem factors_from_certificate (m : Mode) (hm : m ∈ complementModes) : (factor m).abs ≤ q := by
  have hh := (List.all_eq_true.mp all_mode_factors) m hm
  simp at hh
  by_cases h0 : m.l = 0
  · rw [factor, h0]
    change ((66744 : Rat)/99144).abs ≤ (15:Rat)/17
    apply (GridBounds.abs_le_iff').mpr
    constructor <;> grind
  by_cases h2 : m.l = 2
  · rw [factor, h2]
    change ((86600 : Rat)/99144).abs ≤ (15:Rat)/17
    apply (GridBounds.abs_le_iff').mpr
    constructor <;> grind
  by_cases h12 : m.l = 12
  · rw [factor, h12]
    change ((87480 : Rat)/99144).abs ≤ (15:Rat)/17
    apply (GridBounds.abs_le_iff').mpr
    constructor <;> grind
  by_cases h20 : m.l = 20
  · rw [factor, h20]
    change ((79544 : Rat)/99144).abs ≤ (15:Rat)/17
    apply (GridBounds.abs_le_iff').mpr
    constructor <;> grind
  have h42 : m.l = 42 := by grind
  rw [factor, h42]
  change (((-87480) : Rat)/99144).abs ≤ (15:Rat)/17
  apply (GridBounds.abs_le_iff').mpr
  constructor <;> grind

def coordinates : List Mode → List Rat → List (Rat × Rat)
  | m::ms, a::as => (factor m,a)::coordinates ms as
  | _, _ => []
theorem coordinates_valid (ms : List Mode) (a : List Rat)
    (h : ∀ m ∈ ms, (factor m).abs ≤ q) : Valid (coordinates ms a) := by
  induction ms generalizing a with
  | nil => simp [coordinates, Valid]
  | cons m ms ih =>
    cases a with
    | nil => simp [coordinates, Valid]
    | cons x xs =>
      intro z hz
      simp only [coordinates, List.mem_cons] at hz
      cases hz with
      | inl he =>
        subst z
        exact h m (by simp)
      | inr ht =>
        exact ih xs (fun w hw => h w (by simp [hw])) z ht

theorem concrete_squared_operator_bound (a : List Rat) (n : Nat) :
    energy (orbit (coordinates complementModes a) n) ≤ (q*q)^n * energy (coordinates complementModes a) :=
  squared_operator_bound _ (coordinates_valid _ _ factors_from_certificate) n

theorem concrete_uniform_operator_limit :
    ∀ δ : Rat, 0 < δ → ∃ N : Nat, ∀ n ≥ N, ∀ a : List Rat,
      energy (coordinates complementModes a) ≤ 1 →
      energy (orbit (coordinates complementModes a) n) < δ := by
  intro δ hδ
  obtain ⟨N,hN⟩ := uniform_operator_limit δ hδ
  exact ⟨N, fun n hn a ha => hN n hn _ (coordinates_valid _ _ factors_from_certificate) ha⟩

def mask (c : Int) : Int := if c == 6 || c == 30 then 1 else 0
theorem projector_identities :
    nodes.all (fun c => (mask c * mask c == mask c) &&
      (ksq c * mask c == 0) &&
      (numerator c * mask c == 99144 * mask c)) = true := by decide
theorem extremal_sector_present : complementModes.any (fun m => m.l == 12) = true := by decide
#print axioms ConcreteE47.concrete_squared_operator_bound
#print axioms ConcreteE47.concrete_uniform_operator_limit


-- Concrete closure: no filter contraction hypothesis is exposed to the caller.
-- a and b are complementary spectral amplitudes before and after a nonlinear map.
def gridEnergy (a : List Rat) : Rat := energy (coordinates complementModes a)

theorem grid_filter_step (a b : List Rat)
    (h : coordinates complementModes b = step (coordinates complementModes a)) :
    gridEnergy b ≤ (q*q)*gridEnergy a := by
  unfold gridEnergy
  rw [h]
  exact step_bound _ (coordinates_valid _ _ factors_from_certificate)

theorem concrete_nonlinear_grid_bridge
    (g : Nat → GridBounds.GridPoint) (a b : Nat → List Rat)
    (r e target : Nat → Rat) (D c : Rat)
    (ha : ∀ k, (a k).length = 78) (hb : ∀ k, (b k).length = 78)
    (hg : ∀ k, GridBounds.GridHyp (g k))
    (he : ∀ k, 0 ≤ e k) (henergy : ∀ k, gridEnergy (a k) = e k*e k)
    (hbal : ∀ k, gridEnergy (b k) - gridEnergy (a k) = -D*((g k).w*(g k).w)+r k)
    (hdiss : ∀ k, r k ≤ D*((g k).w*(g k).w))
    (hupdate : ∀ k, coordinates complementModes (a (k+1)) = step (coordinates complementModes (b k)))
    (hc : 0 ≤ c) (hreadout : ∀ k, ((g k).Fpost-target k).abs ≤ c*e k) :
    (∀ k, GridBounds.GridSafe (g k) ∧ gridEnergy (a (k+1)) ≤ gridEnergy (a k)) ∧
    (∀ n, gridEnergy (a n) ≤ (q*q)^n*gridEnergy (a 0)) ∧
    (∀ n, e n ≤ q^n*e 0) ∧
    (∀ n, ((g n).Fpost-target n).abs ≤ c*(q^n*e 0)) ∧
    GridBounds.SeqLim e 0 ∧ (e 0 = 0 → ∀ n, e n = 0) := by
  exact GridBounds.nonlinear_casimir_lagrangian_bridge g
    (fun k => gridEnergy (a k)) (fun k => gridEnergy (b k)) r e target D c
    hg he henergy hbal hdiss (fun k => grid_filter_step (b k) (a (k+1)) (hupdate k)) hc hreadout

-- Unconditional squared-norm version does not require rational square roots.
theorem concrete_nonlinear_energy_bridge
    (a b : Nat → List Rat) (w r : Nat → Rat) (D : Rat)
    (ha : ∀ k, (a k).length = 78) (hb : ∀ k, (b k).length = 78)
    (hbal : ∀ k, gridEnergy (b k) - gridEnergy (a k) = -D*(w k*w k)+r k)
    (hdiss : ∀ k, r k ≤ D*(w k*w k))
    (hupdate : ∀ k, coordinates complementModes (a (k+1)) = step (coordinates complementModes (b k))) :
    (∀ k, gridEnergy (a (k+1)) ≤ gridEnergy (a k)) ∧
    (∀ n, gridEnergy (a n) ≤ (q*q)^n*gridEnergy (a 0)) ∧
    GridBounds.SeqLim (fun k => gridEnergy (a k)) 0 := by
  exact GridBounds.nonlinear_casimir_energy_bridge
    (fun k => gridEnergy (a k)) (fun k => gridEnergy (b k)) w r D
    (fun k => energy_nonnegative _) hbal hdiss
    (fun k => grid_filter_step (b k) (a (k+1)) (hupdate k))

#print axioms ConcreteE47.concrete_nonlinear_grid_bridge
#print axioms ConcreteE47.concrete_nonlinear_energy_bridge


-- Explicit nonlinear Euler stage on the concrete 78 complementary coordinates.
def eulerStage (M D h : Rat) (a : List Rat) : List Rat :=
  a.map (GridBounds.nonlinearEuler M D h)

theorem coordinates_euler (ms : List Mode) (a : List Rat) (M D h : Rat) :
    coordinates ms (eulerStage M D h a) =
      (coordinates ms a).map (fun z => (z.1, GridBounds.nonlinearEuler M D h z.2)) := by
  induction ms generalizing a with
  | nil => rfl
  | cons m ms ih =>
    cases a with
    | nil => rfl
    | cons x xs =>
      simp only [eulerStage, List.map_cons, coordinates]
      congr 1
      exact ih xs

theorem energy_euler_map (xs : List (Rat × Rat)) {M D h : Rat}
    (hM : 0 < M) (hD : 0 < D) (hh : 0 ≤ h) (hs : h ≤ 2*M/D) :
    energy (xs.map (fun z => (z.1, GridBounds.nonlinearEuler M D h z.2))) ≤ energy xs := by
  induction xs with
  | nil => exact Rat.le_refl
  | cons z zs ih =>
    have hz := GridBounds.nonlinearEuler_energy_le hM hD hh hs z.2
    simp only [List.map_cons, energy]
    grind

theorem grid_euler_energy_le (a : List Rat) {M D h : Rat}
    (hM : 0 < M) (hD : 0 < D) (hh : 0 ≤ h) (hs : h ≤ 2*M/D) :
    gridEnergy (eulerStage M D h a) ≤ gridEnergy a := by
  unfold gridEnergy
  rw [coordinates_euler]
  exact energy_euler_map _ hM hD hh hs

-- Protected coordinates are copied, not contracted. This is a concrete
-- block-preserving update, not a claim about arbitrary nonlinear dynamics.
def protectedStage (p : List Rat) (M D h : Rat) (a : List Rat) :
    List Rat × List (Rat × Rat) :=
  (p, step (coordinates complementModes (eulerStage M D h a)))

theorem protectedStage_preserves (p a : List Rat) (M D h : Rat) :
    (protectedStage p M D h a).1 = p := rfl

theorem explicit_euler_grid_bridge
    (g : Nat → GridBounds.GridPoint) (a : Nat → List Rat)
    (e target : Nat → Rat) (M D h c : Rat)
    (hM : 0 < M) (hD : 0 < D) (hh : 0 ≤ h) (hs : h ≤ 2*M/D)
    (ha : ∀ k, (a k).length = 78)
    (hg : ∀ k, GridBounds.GridHyp (g k))
    (he : ∀ k, 0 ≤ e k) (henergy : ∀ k, gridEnergy (a k) = e k*e k)
    (hupdate : ∀ k, coordinates complementModes (a (k+1)) =
        step (coordinates complementModes (eulerStage M D h (a k))))
    (hc : 0 ≤ c) (hreadout : ∀ k, ((g k).Fpost-target k).abs ≤ c*e k) :
    (∀ k, GridBounds.GridSafe (g k) ∧ gridEnergy (a (k+1)) ≤ gridEnergy (a k)) ∧
    (∀ n, gridEnergy (a n) ≤ (q*q)^n*gridEnergy (a 0)) ∧
    (∀ n, e n ≤ q^n*e 0) ∧
    (∀ n, ((g n).Fpost-target n).abs ≤ c*(q^n*e 0)) ∧
    GridBounds.SeqLim e 0 ∧ (e 0 = 0 → ∀ n, e n = 0) := by
  let b := fun k => eulerStage M D h (a k)
  let r := fun k => gridEnergy (b k) - gridEnergy (a k) + D*((g k).w*(g k).w)
  have hbal : ∀ k, gridEnergy (b k) - gridEnergy (a k) = -D*((g k).w*(g k).w)+r k := by
    intro k
    dsimp [r]
    grind
  have hdiss : ∀ k, r k ≤ D*((g k).w*(g k).w) := by
    intro k
    have H := grid_euler_energy_le (a k) hM hD hh hs
    dsimp [r,b]
    grind
  exact GridBounds.nonlinear_casimir_lagrangian_bridge g
    (fun k => gridEnergy (a k)) (fun k => gridEnergy (b k)) r e target D c
    hg he henergy hbal hdiss (fun k => grid_filter_step (b k) (a (k+1)) (hupdate k)) hc hreadout

#print axioms ConcreteE47.explicit_euler_grid_bridge
#print axioms ConcreteE47.protectedStage_preserves

end ConcreteE47
