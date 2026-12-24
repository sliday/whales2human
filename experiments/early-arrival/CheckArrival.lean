import Arrival

-- Type-check the full statements as well as reporting the dependencies.
-- In particular, a new premise must not silently weaken a timing bound.
section
open Arrival

example : ∀ x : Cell, early x * norm x = x.e := Arrival.early_mass
example : ∀ x : Cell, outside x * norm x = x.o := Arrival.outside_mass
example : ∀ x : Cell, early x * x.o = outside x * x.e := Arrival.odds
example : ∀ x : Cell, 0 ≤ early x := Arrival.early_nonneg
example : ∀ x : Cell, early x ≤ cap x := Arrival.upper
example : ∀ x : Cell, x.r = 0 → early x = cap x := Arrival.attain
example : ∀ xs : List Cell, (xs.map early).sum ≤ (xs.map cap).sum := Arrival.global
example : ∀ (xs : List Cell) (obs d : Rat), d ≤ 2 * (obs - (xs.map cap).sum) →
  d ≤ 2 * (obs - (xs.map early).sum) := Arrival.deficit
example : ∀ (x : Cell) (v : Rat), 1 - v = 1 / norm x →
  (1 - outside x) - (1 - x.o) = x.o * v ∧ early x - x.e = -(x.e * v) := Arrival.line
example : ∀ n d t : Rat, 0 < d → (0 ≤ n - t*d ↔ t ≤ n/d) := Arrival.joint
example : ∀ cue reply toB direct toR lag : Rat, direct ≤ toB + toR →
  cue + toB + lag ≤ reply → 0 ≤ lag → cue + direct ≤ reply + toR := Arrival.order
example : ∀ cue reply toB direct toR lag ma mb da db : Rat, direct ≤ toB + toR →
  0 ≤ lag → ma ≤ cue + direct + da → reply + toR ≤ mb + db →
  mb + db < ma - da → ¬ cue + toB + lag ≤ reply := Arrival.cannot_wait
example : ∀ e o x t : Rat, 0 ≤ x → t ≤ 1 → 0 < e + o → e + o ≤ 1 →
  envelope e o t ≤ envelope (e + x) (o - x) t := Arrival.preferEarly
example : ∀ e t lim a b c : Rat, 0 ≤ t → a ≤ b → b ≤ c → a < c →
  slack e t lim a ≤ 0 → slack e t lim c ≤ 0 → slack e t lim b ≤ 0 := Arrival.endpoints
example : ∀ e t lim o : Rat, 0 < e + o →
  (slack e t lim o ≤ 0 ↔ envelope e o t ≤ lim) := Arrival.slack_iff
example : ∀ e o u v : Rat, 0 < e + o → 0 ≤ u → 0 ≤ v → u + v ≤ e + o →
  u / (u + v) - e / (e + o) ≤ (o - v) / (e + o) := Arrival.missing
example : ∀ p q y t : Rat, (p-y)*(p-y) - (p+t*(q-p)-y)*(p+t*(q-p)-y) =
  t*(2*(y-p)*(q-p)-t*((q-p)*(q-p))) := Arrival.shrink
example : ∀ a b t : Rat, a ≤ 0 → 0 < b → 0 < t → t*(a-t*b) < 0 := Arrival.never_help
example : ∀ x : Repair, improvement x ≤ budget x := Arrival.selective_point
example : ∀ xs : List Repair, (xs.map improvement).sum ≤ (xs.map budget).sum :=
  Arrival.selective_total
example : ∀ a b d m : Rat, 0 < d → m ≤ a → b ≤ m → 0 ≤ (a-b)/d := Arrival.signed_bounds
end

#check Arrival.early_mass
#print axioms Arrival.early_mass
#check Arrival.outside_mass
#print axioms Arrival.outside_mass
#check Arrival.odds
#print axioms Arrival.odds
#check Arrival.early_nonneg
#print axioms Arrival.early_nonneg
#check Arrival.upper
#print axioms Arrival.upper
#check Arrival.attain
#print axioms Arrival.attain
#check Arrival.global
#print axioms Arrival.global
#check Arrival.deficit
#print axioms Arrival.deficit
#check Arrival.line
#print axioms Arrival.line
#check Arrival.joint
#print axioms Arrival.joint
#check Arrival.order
#print axioms Arrival.order
#check Arrival.cannot_wait
#print axioms Arrival.cannot_wait
#check Arrival.preferEarly
#print axioms Arrival.preferEarly
#check Arrival.endpoints
#print axioms Arrival.endpoints
#check Arrival.slack_iff
#print axioms Arrival.slack_iff
#check Arrival.missing
#print axioms Arrival.missing
#check Arrival.shrink
#print axioms Arrival.shrink
#check Arrival.never_help
#print axioms Arrival.never_help
#check Arrival.selective_point
#print axioms Arrival.selective_point
#check Arrival.selective_total
#print axioms Arrival.selective_total
#check Arrival.signed_bounds
#print axioms Arrival.signed_bounds
