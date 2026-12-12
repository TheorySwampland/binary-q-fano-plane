import Init

/-!
# An incidence check on four distinguished binary points

The four points are the basis vectors with labels 1, 2, 4, 8. A spread is
recorded by its set of lines and, for each basis vector, one other point on
its incident line. `rows` takes the first unused label p, chooses the smaller
of the two remaining labels q, r on its line and continues on the complement.
Completeness for actual spreads is proved in `PG3Encoding`.

At a basis point p, a line is specified by a nonzero coset modulo ⟨p⟩.
For each single spread and each pair of disjoint spreads, record the sums
of those cosets at the four basis points. The finite check says that two
such records with equal sums must have a common line. This excludes both
a triple with zero sum and a quartet with zero sum at all four points.
-/

namespace BinaryFano.PG3.Table

/-- One bit at 16p+q records the line with ordered labels p < q < p XOR q.
The last four fields give secondary points at the four basis points. -/
structure Row where
  mask : Nat
  a : Nat
  b : Nat
  c : Nat
  d : Nat

def blank : Row := ⟨0, 0, 0, 0, 0⟩

def other (p q r x rest : Nat) : Nat :=
  if x = p then q else if x = q ∨ x = r then p else rest

def push (p q r : Nat) (u : Row) : Row :=
  ⟨1 <<< (16 * p + q) ||| u.mask, other p q r 1 u.a, other p q r 2 u.b,
    other p q r 4 u.c, other p q r 8 u.d⟩

def remove (xs : List Nat) (q r : Nat) : List Nat := xs.filter (fun x => x != q && x != r)

def rows : Nat → List Nat → List Row
  | 0, _ => [blank]
  | _ + 1, [] => [blank]
  | n + 1, p :: ps => ps.flatMap fun q =>
    let r := p ^^^ q
    if q < r ∧ r ∈ ps then (rows n (remove ps q r)).map (push p q r)
    else []

def points : List Nat := [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]

def catalog := rows 15 points

/-- Canonical representative of the coset modulo the point p. -/
def pick (p x : Nat) := min x (x ^^^ p)

/-- Pack the four sums into four hexadecimal digits.
Only equality of sums implying equality of keys is needed. -/
def key (u v : Row) : Nat :=
  pick 1 (u.a ^^^ v.a) + 16 * (pick 2 (u.b ^^^ v.b) + 16 *
    (pick 4 (u.c ^^^ v.c) + 16 * pick 8 (u.d ^^^ v.d)))

/-- The first field records a key, the second the union of the line sets. -/
abbrev Entry := Nat × Nat

def entries : List Entry :=
  catalog.map (fun u => (key u blank, u.mask)) ++
  catalog.flatMap (fun u => catalog.filterMap (fun v =>
    if u.mask &&& v.mask = 0 then some (key u v, u.mask ||| v.mask)
    else none))

/-- Partition by successive bits of the key, then compare the line sets
within each class. Equal keys stay together through every split. -/
def check : Nat → List Entry → Bool
  | 0, es => es.all fun u => es.all fun v => u.2 &&& v.2 != 0
  | n + 1, es => if es.isEmpty then true else
      check n (es.filter fun u => !(u.1.testBit n)) &&
      check n (es.filter fun u => u.1.testBit n)

theorem check_sound {n : Nat} {es : List Entry} (h : check n es = true)
    {u v : Entry} (hu : u ∈ es) (hv : v ∈ es) (hk : u.1 = v.1) :
    u.2 &&& v.2 ≠ 0 := by
  induction n generalizing es with
  | zero =>
    rw [check] at h
    simpa using (List.all_eq_true.mp (List.all_eq_true.mp h _ hu) _ hv)
  | succ n ih =>
    have hn : es.isEmpty = false := by cases es <;> simp_all
    rw [check, hn, ite_eq_right (by decide), Bool.and_eq_true] at h
    cases hb : v.1.testBit n with
    | false =>
      exact ih h.1 (List.mem_filter.mpr ⟨hu, by simp [hk, hb]⟩)
        (List.mem_filter.mpr ⟨hv, by simp [hb]⟩)
    | true =>
      exact ih h.2 (List.mem_filter.mpr ⟨hu, by simp [hk, hb]⟩)
        (List.mem_filter.mpr ⟨hv, hb⟩)

set_option maxRecDepth 10000 in
set_option maxHeartbeats 600000 in
private theorem checked : check 16 entries = true := by decide +kernel

theorem singleton {u : Row} (hu : u ∈ catalog) : (key u blank, u.mask) ∈ entries :=
  List.mem_append_left _ (List.mem_map.mpr ⟨u, hu, rfl⟩)

theorem pair {u v : Row} (hu : u ∈ catalog) (hv : v ∈ catalog) (hd : u.mask &&& v.mask = 0) :
    (key u v, u.mask ||| v.mask) ∈ entries :=
  List.mem_append_right _ (List.mem_flatMap.mpr ⟨u, hu, List.mem_filterMap.mpr
    ⟨v, hv, by simp [hd]⟩⟩)

theorem collide {a b c d : Nat} (hu : (a, b) ∈ entries) (hv : (c, d) ∈ entries)
    (hk : a = c) : b &&& d ≠ 0 :=
  check_sound checked hu hv hk

end BinaryFano.PG3.Table
