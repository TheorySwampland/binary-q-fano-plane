import AlphaPointBound.PG3Table

/-!
# A finite check on normalized triples of binary line spreads

Start with the complete catalog in `PG3Table`. Recover the line on an
arbitrary point p by testing its three pairs against the line mask. Check
the recovered secondary labels and the plane alternatives in the kernel.

The three spreads contain respectively the lines through 1 and 2, 1 and 4,
and 1 and 8. There are eight candidates in each group. The disjointness
test retains 120 ordered triples. All computed implications are transferred
to actual spreads in the geometric part of the proof.
-/

namespace BinaryFano.PG3.Decision

open Table

def arc (r : Row) (p q : Nat) : Bool :=
  r.mask.testBit (16 * p + q) || r.mask.testBit (16 * q + p)

def linked (r : Row) (p q : Nat) : Bool :=
  p != q && (arc r p q || arc r p (p ^^^ q) || arc r q (p ^^^ q))

def rep (r : Row) (p : Nat) : Nat := (points.find? (linked r p)).getD 0

/-- The secondary labels fit in four bits each. The check of `valid` below
ensures that looking them up gives genuine incidences. -/
def packed (r : Row) : Nat :=
  points.foldr (fun i a => a ||| (rep r i <<< (4 * i))) 0

def atP (r : Row) (p : Nat) : Nat := (packed r >>> (4 * p)) &&& 15

def valid : Bool :=
  catalog.all fun r => points.all fun p => atP r p < 16 && linked r p (atP r p)

def sum (u v : Row) (p : Nat) : Nat := atP u p ^^^ atP v p

def inCoset (p a b : Nat) : Bool := a == b || a == (b ^^^ p)

def forbidden (u v w : Row) (p : Nat) : Bool := inCoset p (sum u v p) (atP w p)

/-- Two coplanarity witnesses. Given the first two directions at p, there
are only two representatives for the point on the third line. -/
def pair (u v : Row) (p : Nat) : Bool :=
  let q := sum u v p
  inCoset q (sum u v q) p || inCoset (q ^^^ p) (sum u v (q ^^^ p)) p

def apart (u v w : Row) (p q : Nat) : Bool :=
  !(inCoset q (sum u v q) p || inCoset q (sum u w q) p || inCoset q (sum v w q) p)

/-- The three-term relation also gives just two candidates for the other
point of the witness line. -/
def third (u v w : Row) (p : Nat) : Bool :=
  let q := sum u v p ^^^ atP w p
  apart u v w p q || apart u v w p (q ^^^ p)

def double (u v w : Row) (p : Nat) : Bool :=
  pair u v p || pair u w p || pair v w p || third u v w p

def out (h p : Nat) : Bool :=
  let x := h &&& p
  x.testBit 0 ^^ x.testBit 1 ^^ x.testBit 2 ^^ x.testBit 3

def result (u v w : Row) : Bool :=
  let bad := points.filter (forbidden u v w)
  let many := points.filter (fun p => !(forbidden u v w p) && double u v w p)
  points.any fun h =>
    (points.all fun p => out h p || forbidden u v w p) ||
      ((many.all fun p => !(out h p)) &&
        bad.any fun a => out h a && bad.any fun b => out h b && a != b)

def normalized (p : Nat) := catalog.filter fun r => pick 1 r.a == p

def split (u v w : Row) : Bool :=
  u.mask &&& v.mask == 0 && u.mask &&& w.mask == 0 && v.mask &&& w.mask == 0

def check (r : Row) : Bool :=
  (normalized 4).all fun s => (normalized 8).all fun t => !(split r s t) || result r s t

set_option maxRecDepth 10000 in
set_option maxHeartbeats 1200000 in
private theorem checked : valid = true ∧ (normalized 2).all check = true := by decide +kernel

theorem atP_spec {r : Row} (hr : r ∈ catalog) {p : Nat} (hp : p ∈ points) :
    atP r p < 16 ∧ linked r p (atP r p) = true := by
  have h := List.all_eq_true.mp (List.all_eq_true.mp checked.1 _ hr) _ hp
  simpa using h

theorem result_of_normalized {u v w : Row} (hu : u ∈ normalized 2)
    (hv : v ∈ normalized 4) (hw : w ∈ normalized 8)
    (huv : u.mask &&& v.mask = 0) (huw : u.mask &&& w.mask = 0)
    (hvw : v.mask &&& w.mask = 0) : result u v w = true := by
  have h := List.all_eq_true.mp (List.all_eq_true.mp
    (List.all_eq_true.mp checked.2 _ hu) _ hv) _ hw
  simpa [split, huv, huw, hvw] using h

end BinaryFano.PG3.Decision
