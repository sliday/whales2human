import Std

/-! Rational calibration bounds. The inputs are abstract masses, not actual click counts.
    No probabilistic independence, model fit or physical path is supplied by this file. -/
namespace Arrival

/-- Early mass E, outside mass O, and total weight of the available alternatives
    G after reweighting, before re-normalization. -/
structure Cell where
  e : Rat
  o : Rat
  r : Rat
  he : 0 ≤ e
  ho : 0 ≤ o
  hr : 0 ≤ r
  hz : 0 < e + o + r

def norm (x : Cell) := x.e + x.o + x.r

def early (x : Cell) := x.e / norm x

def outside (x : Cell) := x.o / norm x

def cap (x : Cell) := if x.e + x.o = 0 then 0 else x.e / (x.e + x.o)

theorem early_mass (x : Cell) : early x * norm x = x.e :=
  Rat.div_mul_cancel (Rat.ne_of_gt x.hz)

theorem outside_mass (x : Cell) : outside x * norm x = x.o :=
  Rat.div_mul_cancel (Rat.ne_of_gt x.hz)

/-- No gate multiplier can change E:O odds. Cross multiplication also covers zeros. -/
theorem odds (x : Cell) : early x * x.o = outside x * x.e := by
  conv => lhs; rhs; rw [← outside_mass x]
  conv => rhs; rhs; rw [← early_mass x]
  grind

theorem early_nonneg (x : Cell) : 0 ≤ early x := by
  have positive : 0 < norm x := x.hz
  apply Rat.le_of_mul_le_mul_right _ positive
  rw [early_mass]
  have := x.he
  grind

theorem upper (x : Cell) : early x ≤ cap x := by
  have eq := early_mass x
  have hp : 0 < norm x := x.hz
  have he := x.he
  have ho := x.ho
  have hr := x.hr
  unfold cap
  split
  next z =>
    apply Rat.le_of_mul_le_mul_right _ hp
    grind
  next nz =>
    apply Rat.le_of_mul_le_mul_right _ (show 0 < x.e + x.o by grind)
    rw [Rat.div_mul_cancel nz]
    have prod := Rat.mul_nonneg (early_nonneg x) hr
    unfold norm at eq
    grind

theorem attain (x : Cell) (h : x.r = 0) : early x = cap x := by
  have p := x.hz
  have ne : x.e + x.o ≠ 0 := by grind
  simp [early, cap, norm, h, ne, Rat.add_zero]

theorem global (xs : List Cell) : (xs.map early).sum ≤ (xs.map cap).sum := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    have h := upper x
    simp only [List.map_cons, List.sum_cons]
    grind

/-- A failed moment match is a statement about model probabilities, not the sample law. -/
theorem deficit (xs : List Cell) (observed excess : Rat)
    (h : excess ≤ 2 * (observed - (xs.map cap).sum)) :
    excess ≤ 2 * (observed - (xs.map early).sum) := by
  have := global xs
  grind

/-- A common scale within a group suffices to trace out the mass tradeoff. -/
theorem line (x : Cell) (v : Rat) (hv : 1 - v = 1 / norm x) :
    (1 - outside x) - (1 - x.o) = x.o * v ∧
    early x - x.e = -(x.e * v) := by
  have hp : 0 < norm x := x.hz
  have h : (1 - v) * norm x = 1 := by
    rw [hv]
    exact Rat.div_mul_cancel (Rat.ne_of_gt hp)
  have e : early x = x.e * (1-v) := by
    apply Rat.le_antisymm
    · apply Rat.le_of_mul_le_mul_right _ hp
      rw [early_mass, Rat.mul_assoc, h]
      grind
    · apply Rat.le_of_mul_le_mul_right _ hp
      rw [early_mass, Rat.mul_assoc, h]
      grind
  have o : outside x = x.o * (1-v) := by
    apply Rat.le_antisymm
    · apply Rat.le_of_mul_le_mul_right _ hp
      rw [outside_mass, Rat.mul_assoc, h]
      grind
    · apply Rat.le_of_mul_le_mul_right _ hp
      rw [outside_mass, Rat.mul_assoc, h]
      grind
  rw [e, o]
  grind

/-- The half-excess rule requires one denominator for the two terms. -/
theorem joint (n d t : Rat) (hd : 0 < d) :
    0 ≤ n - t*d ↔ t ≤ n/d := by
  have h := Rat.div_mul_cancel (a := n) (Rat.ne_of_gt hd)
  constructor
  · intro nonneg
    apply Rat.le_of_mul_le_mul_right _ hd
    grind
  · intro hle
    have := Rat.mul_le_mul_of_nonneg_right hle (Rat.le_of_lt hd)
    grind

/-- Under a path inequality an initiated response cannot arrive before its cue. -/
theorem order (cue reply toB direct toR lag : Rat)
    (path : direct ≤ toB + toR) (reaction : cue + toB + lag ≤ reply)
    (nonneg : 0 ≤ lag) : cue + direct ≤ reply + toR := by
  grind

/-- Observed order still rules out waiting when the margin beats the two error bars. -/
theorem cannot_wait (cue reply toB direct toR lag ma mb da db : Rat)
    (path : direct ≤ toB + toR) (nonneg : 0 ≤ lag)
    (a : ma ≤ cue + direct + da) (b : reply + toR ≤ mb + db)
    (gap : mb + db < ma - da) : ¬ cue + toB + lag ≤ reply := by
  intro wait
  have earlyOrder := order cue reply toB direct toR lag path wait nonneg
  grind

/-- The maximand for the early-mass term at a trial ratio t. -/
def envelope (e o t : Rat) := e / (e+o) + t*o

/-- A nonwinning outside mass can be reassigned to E at no loss in the maximand. -/
theorem preferEarly (e o x t : Rat) (hx : 0 ≤ x) (ht : t ≤ 1)
    (lo : 0 < e+o) (hi : e+o ≤ 1) :
    envelope e o t ≤ envelope (e+x) (o-x) t := by
  unfold envelope
  have norm : e+x+(o-x)=e+o := by grind
  rw [norm]
  have cap1 := Rat.mul_le_mul_of_nonneg_right ht (Rat.le_of_lt lo)
  have cap2 := Rat.mul_le_mul_of_nonneg_left
    (show t*(e+o) ≤ 1 by grind) hx
  have f := Rat.div_mul_cancel (a := e) (Rat.ne_of_gt lo)
  have g := Rat.div_mul_cancel (a := e+x) (Rat.ne_of_gt lo)
  apply Rat.le_of_mul_le_mul_right _ lo
  grind

/-- Cross-multiplied upper certificate for varying O with E fixed. -/
def slack (e t limit o : Rat) := e + (t*o-limit)*(e+o)

/-- If both endpoints obey the bound, no intermediate allocation can violate it. -/
theorem endpoints (e t limit a b c : Rat)
    (ht : 0 ≤ t) (left : a ≤ b) (right : b ≤ c) (span : a < c)
    (ha : slack e t limit a ≤ 0) (hc : slack e t limit c ≤ 0) :
    slack e t limit b ≤ 0 := by
  have h1 := Rat.mul_le_mul_of_nonneg_left ha (show 0 ≤ c-b by grind)
  have h2 := Rat.mul_le_mul_of_nonneg_left hc (show 0 ≤ b-a by grind)
  have h3 := Rat.mul_nonneg (Rat.mul_nonneg ht (show 0 ≤ c-b by grind))
    (Rat.mul_nonneg (show 0 ≤ b-a by grind) (show 0 ≤ c-a by grind))
  have id : (c-a)*slack e t limit b =
      (c-b)*slack e t limit a + (b-a)*slack e t limit c - t*(c-b)*((b-a)*(c-a)) := by
    unfold slack
    grind
  apply Rat.le_of_mul_le_mul_left _ (show 0 < c-a by grind)
  grind

theorem slack_iff (e t limit o : Rat) (h : 0 < e+o) :
    slack e t limit o ≤ 0 ↔ envelope e o t ≤ limit := by
  have f := Rat.div_mul_cancel (a := e) (Rat.ne_of_gt h)
  unfold slack envelope
  constructor
  · intro
    apply Rat.le_of_mul_le_mul_right _ h
    grind
  · intro a
    have := Rat.mul_le_mul_of_nonneg_right a (Rat.le_of_lt h)
    grind


/-- Removing non-G mass can increase the early cap by at most the
    outside mass removed divided by the old non-G mass. -/
theorem missing (e o u v : Rat) (old : 0 < e+o)
    (hu : 0 ≤ u) (hv : 0 ≤ v) (smaller : u+v ≤ e+o) :
    u/(u+v) - e/(e+o) ≤ (o-v)/(e+o) := by
  apply Rat.le_of_mul_le_mul_right _ old
  have hf := Rat.div_mul_cancel (a := e) (Rat.ne_of_gt old)
  have hd := Rat.div_mul_cancel (a := o-v) (Rat.ne_of_gt old)
  by_cases fresh : u+v = 0
  · have : u = 0 := by grind
    rw [this]
    grind
  have pos : 0 < u+v := by grind
  have den := Rat.div_mul_cancel (a := u) fresh
  have cost := Rat.mul_nonneg hv (show 0 ≤ e+o-(u+v) by grind)
  have main : u/(u+v)*(e+o) ≤ e+o-v := by
    apply Rat.le_of_mul_le_mul_right _ pos
    have ringEq : u/(u+v)*(e+o)*(u+v) = u*(e+o) := by
      rw [Rat.mul_assoc, Rat.mul_comm (e+o) (u+v), ← Rat.mul_assoc, den]
    rw [ringEq]
    grind
  grind

/-- The correct sign of a common shrinkage step is determined by a linear margin. -/
theorem shrink (p q y t : Rat) :
    (p-y)*(p-y) - (p+t*(q-p)-y)*(p+t*(q-p)-y) =
      t*(2*(y-p)*(q-p)-t*((q-p)*(q-p))) := by
  grind

theorem never_help (a b t : Rat) (ha : a ≤ 0) (hb : 0 < b) (ht : 0 < t) :
    t*(a-t*b) < 0 := by
  have := Rat.mul_pos ht hb
  have := Rat.mul_pos ht (show 0 < t*b-a by grind)
  grind

structure Repair where
  p : Rat
  q : Rat
  y : Rat
  available : Bool
  unchanged : available = false → q = p

def improvement (u : Repair) :=
  (u.p-u.y)*(u.p-u.y)-(u.q-u.y)*(u.q-u.y)

def budget (u : Repair) := if u.available then (u.p-u.y)*(u.p-u.y) else 0

theorem selective_point (u : Repair) : improvement u ≤ budget u := by
  unfold improvement budget
  by_cases h : u.available = false
  · simp only [h, u.unchanged h, Bool.false_eq_true, ↓reduceIte]
    grind
  have : u.available = true := by cases h' : u.available <;> grind
  simp only [this, ↓reduceIte]
  by_cases hq : 0 ≤ u.q-u.y
  · have := Rat.mul_nonneg hq hq
    grind
  · have hn : 0 ≤ u.y-u.q := by grind
    have := Rat.mul_nonneg hn hn
    grind

theorem selective_total (xs : List Repair) :
    (xs.map improvement).sum ≤ (xs.map budget).sum := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    have := selective_point x
    simp only [List.map_cons, List.sum_cons]
    grind

theorem signed_bounds (A B D L : Rat) (n : 0 < D)
    (a : L ≤ A) (b : B ≤ L) :
    0 ≤ (A-B)/D := by
  have h := Rat.div_mul_cancel (a := A-B) (Rat.ne_of_gt n)
  apply Rat.le_of_mul_le_mul_right _ n
  grind

end Arrival
