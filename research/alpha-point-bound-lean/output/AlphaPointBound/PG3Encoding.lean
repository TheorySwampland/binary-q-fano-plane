import AlphaPointBound.PG3Label
import AlphaPointBound.PG3Table

/-!
# Completeness of the binary spread table

For a genuine spread, the unused labels remain a union of whole lines.
At each step its line on the first unused label is one of the branches in
`Table.rows`. The resulting mask only records lines of that spread, and the
four secondary points lie on the required lines.
-/

namespace BinaryFano.PG3

open Kurz42 Table

def Table.Row.get (u : Row) (i : ℕ) : ℕ :=
  if i = 1 then u.a else if i = 2 then u.b else if i = 4 then u.c else u.d

private theorem get_push (p q r : ℕ) (u : Row) {i : ℕ} (hi : Distinguished i) :
    (push p q r u).get i = other p q r i (u.get i) := by
  rcases hi with rfl | rfl | rfl | rfl <;> rfl

variable {W : Type*} [AddCommGroup W] (f : Label W) (S : Finset (Finset W))

/-- The two distinct points with labels p and q occur on a line of S. -/
def OnLine (p q : ℕ) : Prop :=
  q < 16 ∧ f.vec p ≠ f.vec q ∧ ∃ L ∈ S, f.vec p ∈ L ∧ f.vec q ∈ L

structure Records (xs : List ℕ) (u : Row) : Prop where
  bit : ∀ i, u.mask.testBit i = true → ∃ p q, i = 16 * p + q ∧ OnLine f S p q
  through : ∀ i, Distinguished i → i ∈ xs → OnLine f S i (u.get i)

private structure Residual (xs : List ℕ) : Prop where
  unique : xs.Nodup
  bound : ∀ i ∈ xs, i < 16 ∧ i ≠ 0
  whole : ∀ i ∈ xs, ∀ L ∈ S, f.vec i ∈ L → ∀ j < 16, f.vec j ∈ L → j ∈ xs

variable {f S} [DecidableEq W]

theorem Records.disjoint {T : Finset (Finset W)} {xs ys : List ℕ} {u v : Row}
    (hu : Records f S xs u) (hv : Records f T ys v)
    (hS : BinarySpread S) (hT : BinarySpread T) (hd : Disjoint S T) :
    u.mask &&& v.mask = 0 := by
  apply Nat.eq_of_testBit_eq
  intro i
  rw [Nat.testBit_and, Nat.zero_testBit]
  cases hs : u.mask.testBit i <;> cases ht : v.mask.testBit i <;> try rfl
  obtain ⟨p, q, hpq, hq, hne, A, hA, hpa, hqa⟩ := hu.bit _ hs
  obtain ⟨r, s, hrs, hs', _, B, hB, hrb, hsb⟩ := hv.bit _ ht
  obtain rfl : r = p := by omega
  obtain rfl : s = q := by omega
  have he := (hS.1 _ hA).eq_of_two (hT.1 _ hB) hpa hqa hrb hsb hne
  exact (Finset.disjoint_left.mp hd hA (he.symm ▸ hB)).elim

private theorem line_labels {p : ℕ} (hp : p < 16) {A : Finset W} (hA : IsLine A)
    (hpa : f.vec p ∈ A) :
    ∃ q r, q < 16 ∧ r < 16 ∧ p ≠ q ∧ p ≠ r ∧ q < r ∧ p ^^^ q = r ∧
      f.vec q ∈ A ∧ f.vec r ∈ A := by
  obtain ⟨y, hy, hne⟩ := hA.exists_ne (f.vec p)
  obtain ⟨q, hq, rfl⟩ := f.surj y
  let r := p ^^^ q
  have hr : r < 16 := Nat.xor_lt_two_pow (n := 4) hp hq
  have hr' : f.vec r = f.vec p + f.vec q := f.add p q
  have hra : f.vec r ∈ A := hr'.symm ▸ hA.add_mem hpa hy hne.symm
  have hp₀ : f.vec p ≠ 0 := fun h => hA.zero_not_mem (h ▸ hpa)
  have hq₀ : f.vec q ≠ 0 := fun h => hA.zero_not_mem (h ▸ hy)
  have hpq : p ≠ q := fun h => hne (congrArg f.vec h.symm)
  have hpr : p ≠ r := by
    intro h
    rw [← h] at hr'
    exact hq₀ (add_left_cancel (hr'.symm.trans (add_zero _).symm))
  have hqr : q ≠ r := by
    intro h
    rw [← h] at hr'
    exact hp₀ (add_right_cancel (hr'.symm.trans (zero_add _).symm))
  rcases lt_or_gt_of_ne hqr with h | h
  · exact ⟨q, r, hq, hr, hpq, hpr, h, rfl, hy, hra⟩
  · have he : p ^^^ r = q := by simp [r, ← Nat.xor_assoc]
    exact ⟨r, q, hr, hq, hpr, hpq, h, he, hra, hy⟩

private theorem mem_remove {i q r : ℕ} {xs : List ℕ} :
    i ∈ remove xs q r ↔ i ∈ xs ∧ i ≠ q ∧ i ≠ r := by
  simp [remove]

private theorem Residual.drop {p q r : ℕ} {ps : List ℕ}
    (h : Residual f S (p :: ps)) (hS : BinarySpread S)
    {A : Finset W} (hA : A ∈ S) (he : A = {f.vec p, f.vec q, f.vec r})
    (hq : q < 16) (hr : r < 16) :
    Residual f S (remove ps q r) := by
  have hp := (h.bound p (by simp)).1
  have hn := List.nodup_cons.mp h.unique
  refine ⟨List.Nodup.filter _ hn.2, ?_, ?_⟩
  · intro i hi
    exact h.bound i (List.mem_cons_of_mem _ (mem_remove.mp hi).1)
  intro i hi B hB hib j hj hjb
  obtain ⟨hip, hiq, hir⟩ := mem_remove.mp hi
  have hi' := List.mem_cons_of_mem p hip
  have hi16 := (h.bound i hi').1
  have hia : f.vec i ∉ A := by
    rw [he]
    simp only [Finset.mem_insert, Finset.mem_singleton]
    rintro (h₁ | h₂ | h₃)
    · exact hn.1 (f.inj hi16 hp h₁ ▸ hip)
    · exact hiq (f.inj hi16 hq h₂)
    · exact hir (f.inj hi16 hr h₃)
  have hja : f.vec j ∉ A :=
    fun h' => Finset.disjoint_left.mp
      (hS.2.1 hA hB (fun he' => hia (he'.symm ▸ hib))) h' hjb
  have hj' := h.whole i hi' B hB hib j hj hjb
  rw [he] at hja
  simp only [Finset.mem_insert, Finset.mem_singleton, not_or] at hja
  refine mem_remove.mpr ⟨(List.mem_cons.mp hj').resolve_left ?_, ?_, ?_⟩
  · exact fun h' => hja.1 (congrArg f.vec h')
  · exact fun h' => hja.2.1 (congrArg f.vec h')
  · exact fun h' => hja.2.2 (congrArg f.vec h')

omit [DecidableEq W] in
private theorem records_blank : Records f S [] blank := by
  constructor
  · simp [blank]
  · simp

omit [DecidableEq W] in
private theorem Records.push {p q r : ℕ} {ps : List ℕ} {u : Row}
    (rec : Records f S (remove ps q r) u)
    (hp : p < 16) (hq : q < 16) (hpq : f.vec p ≠ f.vec q) (hpr : f.vec p ≠ f.vec r)
    {A : Finset W} (hA : A ∈ S) (hpa : f.vec p ∈ A) (hqa : f.vec q ∈ A) (hra : f.vec r ∈ A) :
    Records f S (p :: ps) (Table.push p q r u) := by
  have hpq' : OnLine f S p q := ⟨hq, hpq, A, hA, hpa, hqa⟩
  constructor
  · intro i hi
    simp only [Table.push, Nat.testBit_or, Nat.shiftLeft_eq, one_mul, Nat.testBit_two_pow,
      Bool.or_eq_true, decide_eq_true_eq] at hi
    rcases hi with he | hi'
    · exact ⟨p, q, he.symm, hpq'⟩
    · exact rec.bit i hi'
  · intro i hi him
    rw [get_push _ _ _ _ hi, other]
    by_cases hip : i = p
    · subst i
      simpa using hpq'
    rw [ite_eq_right hip]
    by_cases hiqr : i = q ∨ i = r
    · rw [ite_eq_left hiqr]
      rcases hiqr with rfl | rfl
      · exact ⟨hp, hpq.symm, A, hA, hqa, hpa⟩
      · exact ⟨hp, hpr.symm, A, hA, hra, hpa⟩
    rw [ite_eq_right hiqr]
    exact rec.through i hi (mem_remove.mpr
      ⟨(List.mem_cons.mp him).resolve_left hip, not_or.mp hiqr⟩)

private theorem exists_record (hS : BinarySpread S) {n : ℕ} {xs : List ℕ}
    (h : Residual f S xs) (hn : xs.length ≤ n) :
    ∃ u ∈ rows n xs, Records f S xs u := by
  induction n generalizing xs with
  | zero =>
    obtain rfl : xs = [] := by simpa using hn
    exact ⟨blank, by simp [rows], records_blank⟩
  | succ n ih =>
    cases xs with
    | nil => exact ⟨blank, by simp [rows], records_blank⟩
    | cons p ps =>
      have hpm : p ∈ p :: ps := by simp
      obtain ⟨hp, hp₀⟩ := h.bound _ hpm
      obtain ⟨A, hA, hpa⟩ := Finset.mem_biUnion.mp ((hS.2.2 _).mpr (f.ne_zero hp hp₀))
      obtain ⟨q, r, hq, hr, hpq, hpr, hqr, he, hqa, hra⟩ :=
        line_labels hp (hS.1 _ hA) hpa
      have hqp : q ∈ ps := (List.mem_cons.mp (h.whole p hpm A hA hpa _ hq hqa)).resolve_left hpq.symm
      have hrp : r ∈ ps := (List.mem_cons.mp (h.whole p hpm A hA hpa _ hr hra)).resolve_left hpr.symm
      have hne : f.vec p ≠ f.vec q := fun he' => hpq (f.inj hp hq he')
      have hne' : f.vec p ≠ f.vec r := fun he' => hpr (f.inj hp hr he')
      have htr := (hS.1 _ hA).eq_triple hpa hqa hne
      rw [← f.add, he] at htr
      have hlen : (remove ps q r).length ≤ n :=
        (List.length_filter_le _ _).trans (by simpa using hn)
      obtain ⟨u, hu, hrec⟩ := ih (h.drop hS hA htr hq hr) hlen
      refine ⟨push p q r u, ?_, hrec.push hp hq hne hne' hA hpa hqa hra⟩
      rw [rows]
      refine List.mem_flatMap.mpr ⟨q, hqp, ?_⟩
      simp only [he, hqr, hrp, and_self, ite_true]
      exact List.mem_map.mpr ⟨u, hu, rfl⟩

private theorem mem_points {i : ℕ} : i ∈ Table.points ↔ i < 16 ∧ i ≠ 0 := by
  simp [Table.points]
  omega

theorem catalog_complete (f : Label W) (hS : BinarySpread S) :
    ∃ u ∈ catalog, Records f S Table.points u := by
  refine exists_record hS ⟨by decide, fun _ h => mem_points.mp h, ?_⟩ (by decide)
  intro i hi A hA hia j hj hja
  exact mem_points.mpr ⟨hj, fun h => (hS.1 _ hA).zero_not_mem (by simpa [h, f.zero] using hja)⟩

omit [DecidableEq W] in
theorem Records.basis {u : Row} (h : Records f S Table.points u)
    {i : ℕ} (hi : Distinguished i) : OnLine f S i (u.get i) :=
  h.through i hi (mem_points.mpr hi.bound)

end BinaryFano.PG3
