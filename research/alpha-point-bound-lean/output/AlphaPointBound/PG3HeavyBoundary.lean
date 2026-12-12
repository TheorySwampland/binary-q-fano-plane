import AlphaPointBound.PG3HeavyBoundaryDef
import AlphaPointBound.PG3HeavyDecision
import AlphaPointBound.PG3HeavyGeometry
import AlphaPointBound.PG3Encoding
import AlphaPointBound.PG3Plane
import AlphaPointBound.Geometry

/-!
# Coordinates adapted to three noncoplanar lines

A point and one other point from each of its three incident lines form a
basis. This normalization permits a finite check with just eight candidate
spreads for each prescribed first line.
-/

namespace BinaryFano.PG3

open Kurz42

variable {W : Type*} [AddCommGroup W] [Module Binary W] [DecidableEq W]
variable {x a b c : W} {A B C : Finset W}

namespace Boundary

private theorem line_in (h : Incident x a A) {E : Submodule Binary W}
    (hx : x ∈ E) (ha : a ∈ E) : ∀ y ∈ A, y ∈ E := by
  rw [h.line.eq_triple h.first h.second h.ne]
  simp [hx, ha, E.add_mem hx ha]

/-- The reverse implication needed to rule out coplanarity via the table. -/
theorem coplanar_of_sum (hW : Module.finrank Binary W = 4)
    (ha : Incident x a A) (hb : Incident x b B) (hc : Incident x c C)
    (h : a + b = c ∨ a + b = c + x) : Coplanar A B C := by
  classical
  let : FiniteDimensional Binary W := .of_finrank_pos (by omega)
  let F := Submodule.span Binary ({x, a, b} : Set W)
  have hd : dim F ≤ 3 := by
    apply (finrank_span_le_card (R := Binary) ({x, a, b} : Set W)).trans
    simpa using (Finset.card_le_three (a := x) (b := a) (c := b))
  obtain ⟨E, hle, hdim⟩ := BinaryFano.extend F hd (by omega)
  have hx : x ∈ E := hle (Submodule.subset_span (by simp))
  have h₁ : a ∈ E := hle (Submodule.subset_span (by simp))
  have h₂ : b ∈ E := hle (Submodule.subset_span (by simp))
  have h₃ : c ∈ E := by
    rcases h with he | he
    · exact he ▸ E.add_mem h₁ h₂
    · simpa [he, add_assoc, binary_add_self] using E.add_mem (E.add_mem h₁ h₂) hx
  exact ⟨E, hdim, line_in ha hx h₁, line_in hb hx h₂, line_in hc hx h₃⟩

private def term (u : Bool) (x : W) := if u then x else 0

omit [DecidableEq W] in
private theorem term_add (x : W) (i j : Bool) : term (i ^^ j) x = term i x + term j x := by
  cases i <;> cases j <;> simp [term, binary_add_self]

private def value (x a b c : W) (i : ℕ) :=
  term (i.testBit 0) x + term (i.testBit 1) a + term (i.testBit 2) b + term (i.testBit 3) c

omit [DecidableEq W] in
private theorem value_add (x a b c : W) (i j : ℕ) :
    value x a b c (i ^^^ j) = value x a b c i + value x a b c j := by
  simp only [value, Nat.testBit_xor, term_add]
  abel

omit [DecidableEq W] [Module Binary W] in
private theorem value_zero (x a b c : W) : value x a b c 0 = 0 := by
  simp [value, term]

private def valueSpace (x a b c : W) : Submodule Binary W where
  carrier := {v | ∃ i < 16, value x a b c i = v}
  zero_mem' := ⟨0, by decide, value_zero _ _ _ _⟩
  add_mem' := by
    rintro _ _ ⟨i, hi, rfl⟩ ⟨j, hj, rfl⟩
    exact ⟨i ^^^ j, Nat.xor_lt_two_pow (n := 4) hi hj, value_add _ _ _ _ i j⟩
  smul_mem' := by
    intro r y hy
    rcases binary_cases r with rfl | rfl
    · exact ⟨0, by decide, (value_zero _ _ _ _).trans (zero_smul _ _).symm⟩
    · exact (one_smul Binary y).symm ▸ hy

/-- An off-plane point becomes label 1, with prescribed opposite points
at 2, 4 and 8. -/
theorem label (hW : Module.finrank Binary W = 4)
    (ha : Incident x a A) (hb : Incident x b B) (hc : Incident x c C)
    (hn : ¬ Coplanar A B C) :
    ∃ f : Label W, f.vec 1 = x ∧ f.vec 2 = a ∧ f.vec 4 = b ∧ f.vec 8 = c := by
  let : FiniteDimensional Binary W := .of_finrank_pos (by omega)
  let : Finite W := Module.finite_of_finite Binary
  let : Fintype W := Fintype.ofFinite W
  have h₁ : value x a b c 1 = x := by simp [value, term, Nat.testBit]
  have h₂ : value x a b c 2 = a := by simp [value, term, Nat.testBit]
  have h₄ : value x a b c 4 = b := by simp [value, term, Nat.testBit]
  have h₈ : value x a b c 8 = c := by simp [value, term, Nat.testBit]
  have he : valueSpace x a b c = ⊤ := by
    by_contra hne
    have hlt : dim (valueSpace x a b c) < dim (⊤ : Submodule Binary W) :=
      Submodule.finrank_lt_finrank_of_lt (lt_of_le_of_ne le_top hne)
    have ht : dim (⊤ : Submodule Binary W) = 4 := (finrank_top Binary W).trans hW
    obtain ⟨E, hle, hdim⟩ := BinaryFano.extend (valueSpace x a b c)
      (show dim (valueSpace x a b c) ≤ 3 by omega) (by omega)
    have hx : x ∈ E := hle ⟨1, by decide, h₁⟩
    exact hn ⟨E, hdim, line_in ha hx (hle ⟨2, by decide, h₂⟩),
      line_in hb hx (hle ⟨4, by decide, h₄⟩), line_in hc hx (hle ⟨8, by decide, h₈⟩)⟩
  have hs (y : W) : ∃ i < 16, value x a b c i = y :=
    show y ∈ valueSpace x a b c from he.symm ▸ Submodule.mem_top
  have hi : Function.Injective (fun i : Fin 16 => value x a b c i) := by
    apply ((Fintype.bijective_iff_surjective_and_card _).mpr ?_).1
    refine ⟨?_, by rw [Fintype.card_fin, Module.card_eq_pow_finrank (K := Binary), ZMod.card, hW]; rfl⟩
    intro y
    obtain ⟨i, hil, hiy⟩ := hs y
    exact ⟨⟨i, hil⟩, hiy⟩
  refine ⟨⟨value x a b c, value_zero _ _ _ _, value_add _ _ _ _, ?_, hs⟩, h₁, h₂, h₄, h₈⟩
  intro i j hi₀ hj₀ heq
  exact congrArg Fin.val (hi (a₁ := ⟨i, hi₀⟩) (a₂ := ⟨j, hj₀⟩) heq)

end Boundary

end BinaryFano.PG3

/-!
# Interpreting the checked planes in an abstract four-space

The nonzero four-bit mask h represents a linear functional. Its zero set
is a plane. We only need a proof that this test gives genuine planes, as
the finite check itself produces an admissible h.
-/

namespace BinaryFano.PG3.Boundary

open Kurz42 Decision

theorem index_mem {i : ℕ} : i ∈ Table.points ↔ i < 16 ∧ i ≠ 0 := by
  simp [Table.points]
  omega

private theorem distrib (a b c : Bool) : (a && (b ^^ c)) = ((a && b) ^^ (a && c)) := by
  cases a <;> rfl

private theorem out_xor (h p q : ℕ) : out h (p ^^^ q) = (out h p ^^ out h q) := by
  simp only [out, Nat.testBit_and, Nat.testBit_xor, distrib]
  let : Std.Associative Bool.xor := ⟨Bool.xor_assoc⟩
  let : Std.Commutative Bool.xor := ⟨Bool.xor_comm⟩
  ac_rfl

private theorem out_zero (h : ℕ) : out h 0 = false := by simp [out]

private theorem nonzero_functional (h : ℕ) (hh : h ∈ Table.points) :
    ∃ i < 16, out h i = true := by
  have hc : Table.points.all (fun k => Table.points.any (out k)) = true := by decide +kernel
  obtain ⟨i, hi, hi'⟩ := List.any_eq_true.mp (List.all_eq_true.mp hc h hh)
  exact ⟨i, (index_mem.mp hi).1, hi'⟩

variable {W : Type*} [AddCommGroup W] [Module Binary W]

private def kernel (f : Label W) (h : ℕ) : Submodule Binary W where
  carrier := {x | ∃ i < 16, out h i = false ∧ f.vec i = x}
  zero_mem' := ⟨0, by decide, out_zero h, f.zero⟩
  add_mem' := by
    rintro _ _ ⟨i, hi, hio, rfl⟩ ⟨j, hj, hjo, rfl⟩
    exact ⟨i ^^^ j, Nat.xor_lt_two_pow (n := 4) hi hj, by rw [out_xor, hio, hjo]; rfl,
      f.add _ _⟩
  smul_mem' := by
    intro r x hx
    rcases binary_cases r with rfl | rfl
    · exact ⟨0, by decide, out_zero h, f.zero.trans (zero_smul _ _).symm⟩
    · exact (one_smul Binary x).symm ▸ hx

private theorem member (f : Label W) (h : ℕ) {i : ℕ} (hi : i < 16) :
    f.vec i ∈ kernel f h ↔ out h i = false := by
  constructor
  · rintro ⟨j, hj, ho, he⟩
    exact f.inj hj hi he ▸ ho
  · intro ho
    exact ⟨i, hi, ho, rfl⟩

private theorem kernel_dim (hW : Module.finrank Binary W = 4) (f : Label W) {h : ℕ}
    (hh : h ∈ Table.points) : dim (kernel f h) = 3 := by
  let : FiniteDimensional Binary W := .of_finrank_pos (by omega)
  obtain ⟨i, hi, hio⟩ := nonzero_functional h hh
  have hi' : f.vec i ∉ kernel f h := by simp [member f h hi, hio]
  have he : kernel f h ⊔ pt (f.vec i) = ⊤ := by
    apply top_unique
    intro x _
    obtain ⟨j, hj, rfl⟩ := f.surj x
    cases hjo : out h j with
    | false => exact Submodule.mem_sup_left ((member f h hj).mpr hjo)
    | true =>
      have hji : j ^^^ i < 16 := Nat.xor_lt_two_pow (n := 4) hj hi
      have hm : f.vec (j ^^^ i) ∈ kernel f h :=
        (member f h hji).mpr (by rw [out_xor, hjo, hio]; rfl)
      exact Submodule.mem_sup.mpr ⟨_, hm, f.vec i, mem_pt.mpr (Or.inr rfl),
        by rw [f.add, add_assoc, binary_add_self, add_zero]⟩
  have hd := dim_snoc hi'
  rw [he, show dim (⊤ : Submodule Binary W) = 4 from (finrank_top Binary W).trans hW] at hd
  omega

variable [DecidableEq W] {S T U : Finset (Finset W)}

theorem interpret (hW : Module.finrank Binary W = 4) (f : Label W)
    {r s t : Table.Row} (hc : result r s t = true)
    (hbad : ∀ p ∈ Table.points, forbidden r s t p = true → ¬ OffPlane S T U (f.vec p))
    (hgood : ∀ p ∈ Table.points, OffPlane S T U (f.vec p) → DoublePoint S T U (f.vec p) →
      double r s t p = true) :
    PG3.Boundary S T U := by
  unfold result at hc
  obtain ⟨h, hh, htest⟩ := List.any_eq_true.mp hc
  have hdim := kernel_dim hW f hh
  rcases Bool.or_eq_true_iff.mp htest with ha | hb
  · left
    refine ⟨kernel f h, hdim, ?_⟩
    rintro _ ⟨i, hi, hio, rfl⟩ hne
    have hip : i ∈ Table.points :=
      index_mem.mpr ⟨hi, fun he => hne (he.symm ▸ f.zero)⟩
    have hc := List.all_eq_true.mp ha i hip
    exact hbad i hip (by simpa [hio] using hc)
  · right
    obtain ⟨ha, hb'⟩ := Bool.and_eq_true_iff.mp hb
    refine ⟨kernel f h, hdim, ?_, ?_⟩
    · intro x hx hop hd
      obtain ⟨i, hi, rfl⟩ := f.surj x
      have hip : i ∈ Table.points :=
        index_mem.mpr ⟨hi, fun he => hx (he.symm ▸ f.zero)⟩
      have hn : forbidden r s t i = false := by
        cases he : forbidden r s t i with
        | false => rfl
        | true => exact (hbad i hip he hop).elim
      have hm := List.all_eq_true.mp ha i (List.mem_filter.mpr
        ⟨hip, by simp [hn, hgood i hip hop hd]⟩)
      exact (member f h hi).mpr (by simpa using hm)
    · obtain ⟨a, ha, hsa⟩ := List.any_eq_true.mp hb'
      obtain ⟨hap, haf⟩ := List.mem_filter.mp ha
      obtain ⟨hao, hsb⟩ := Bool.and_eq_true_iff.mp hsa
      obtain ⟨b, hbm, hbo'⟩ := List.any_eq_true.mp hsb
      obtain ⟨hbp, hbf⟩ := List.mem_filter.mp hbm
      obtain ⟨hbo, hne⟩ := Bool.and_eq_true_iff.mp hbo'
      have ha16 := (index_mem.mp hap).1
      have hb16 := (index_mem.mp hbp).1
      exact ⟨f.vec a, f.vec b, by simp [member f h ha16, hao], by simp [member f h hb16, hbo],
        fun he => (show a ≠ b by simpa using hne) (f.inj ha16 hb16 he),
        hbad a hap haf, hbad b hbp hbf⟩

end BinaryFano.PG3.Boundary

/-!
# Recovering spread incidences from line masks

The old catalog stored just four distinguished secondary points. A mask bit
names a line by two labels, so all fifteen secondary points can be recovered
from it. A successful lookup must give a point on an actual line.
-/

namespace BinaryFano.PG3.Boundary

open Kurz42 Decision

variable {W : Type*} [AddCommGroup W] [DecidableEq W]
variable {f : Label W} {S : Finset (Finset W)} {r : Table.Row}

/-- The lookup table supplies a second point on the actual incident line. -/
def Reads (f : Label W) (S : Finset (Finset W)) (r : Table.Row) : Prop :=
  ∀ p ∈ Table.points, atP r p < 16 ∧ ∃ A ∈ S, Incident (f.vec p) (f.vec (atP r p)) A

private theorem mask_incident (hS : BinarySpread S) (hr : Records f S Table.points r)
    {p q : ℕ} (hq : q < 16) (h : r.mask.testBit (16 * p + q) = true) :
    ∃ A ∈ S, Incident (f.vec p) (f.vec q) A := by
  obtain ⟨a, b, hab, hb, hne, A, hA, ha', hb'⟩ := hr.bit _ h
  have he₁ : a = p := by omega
  have he₂ : b = q := by omega
  subst a b
  exact ⟨A, hA, hS.1 _ hA, ha', hb', hne⟩

private theorem arc_incident (hS : BinarySpread S) (hr : Records f S Table.points r)
    {p q : ℕ} (hp : p < 16) (hq : q < 16) (h : arc r p q = true) :
    ∃ A ∈ S, Incident (f.vec p) (f.vec q) A := by
  rcases Bool.or_eq_true_iff.mp h with h | h
  · exact mask_incident hS hr hq h
  · obtain ⟨A, hA, ha⟩ := mask_incident hS hr hp h
    exact ⟨A, hA, ha.line, ha.second, ha.first, ha.ne.symm⟩

private theorem linked_incident (hS : BinarySpread S) (hr : Records f S Table.points r)
    {p q : ℕ} (hp : p < 16) (hq : q < 16) (h : linked r p q = true) :
    ∃ A ∈ S, Incident (f.vec p) (f.vec q) A := by
  obtain ⟨hne, h⟩ := Bool.and_eq_true_iff.mp h
  have hn : f.vec p ≠ f.vec q := fun he => (show p ≠ q by simpa using hne) (f.inj hp hq he)
  have hxor : p ^^^ q < 16 := Nat.xor_lt_two_pow (n := 4) hp hq
  rcases Bool.or_eq_true_iff.mp h with h | h
  · rcases Bool.or_eq_true_iff.mp h with h | h
    · exact arc_incident hS hr hp hq h
    · obtain ⟨A, hA, ha⟩ := arc_incident hS hr hp hxor h
      have ht := ha.line.add_mem ha.first ha.second ha.ne
      rw [← f.add, ← Nat.xor_assoc, Nat.xor_self, Nat.zero_xor] at ht
      exact ⟨A, hA, ha.line, ha.first, ht, hn⟩
  · obtain ⟨A, hA, ha⟩ := arc_incident hS hr hq hxor h
    have ht := ha.line.add_mem ha.second ha.first ha.ne.symm
    rw [← f.add, Nat.xor_assoc, Nat.xor_self, Nat.xor_zero] at ht
    exact ⟨A, hA, ha.line, ht, ha.first, hn⟩

theorem reads (hS : BinarySpread S) (hr : Records f S Table.points r)
    (hu : r ∈ Table.catalog) : Reads f S r := by
  intro p hp
  obtain ⟨hq, he⟩ := atP_spec hu hp
  exact ⟨hq, linked_incident hS hr (index_mem.mp hp).1 hq he⟩

/-- Test the prescribed line through 1 using the original stored field of
the spread record. Either choice of secondary point gives the same coset. -/
theorem normalized_of_incident (hS : BinarySpread S) (hr : Records f S Table.points r)
    (hu : r ∈ Table.catalog) {A : Finset W} (hA : A ∈ S)
    {i : ℕ} (hi : i < 16) (hpick : Table.pick 1 i = i)
    (ha : Incident (f.vec 1) (f.vec i) A) : r ∈ normalized i := by
  have hm : OnLine f S 1 r.a := hr.basis (i := 1) (Or.inl rfl)
  obtain ⟨hb, hne, B, hB, h1b, h2b⟩ := hm
  have hBA := Heavy.same hS hB hA h1b ha.first
  subst B
  rw [ha.line.eq_triple ha.first ha.second ha.ne] at h2b
  simp only [Finset.mem_insert, Finset.mem_singleton] at h2b
  refine List.mem_filter.mpr ⟨hu, beq_iff_eq.mpr ?_⟩
  rcases h2b with he | he | he
  · exact (hne he.symm).elim
  · rw [f.inj hb hi he, hpick]
  · rw [← f.add] at he
    have hx : 1 ^^^ i < 16 := Nat.xor_lt_two_pow (n := 4) (by decide) hi
    rw [f.inj hb hx he, Nat.xor_comm 1 i]
    calc
      _ = Table.pick 1 i := by simp [Table.pick, Nat.xor_assoc, min_comm]
      _ = _ := hpick

omit [DecidableEq W] in
theorem coset_iff {p i j k : ℕ} (f : Label W) (hp : p < 16)
    (hi : i < 16) (hj : j < 16) (hk : k < 16) :
    inCoset p (i ^^^ j) k = true ↔
      f.vec i + f.vec j = f.vec k ∨ f.vec i + f.vec j = f.vec k + f.vec p := by
  have hij : i ^^^ j < 16 := Nat.xor_lt_two_pow (n := 4) hi hj
  have hkp : k ^^^ p < 16 := Nat.xor_lt_two_pow (n := 4) hk hp
  rw [← f.add, ← f.add]
  simp only [inCoset, Bool.or_eq_true, beq_iff_eq]
  exact or_congr ⟨congrArg f.vec, f.inj hij hk⟩ ⟨congrArg f.vec, f.inj hij hkp⟩

/-- An equality modulo p leaves two possible labels for q. -/
theorem alternatives {p q t : ℕ} (h : inCoset p t q = true) :
    q = t ∨ q = t ^^^ p := by
  simp only [inCoset, Bool.or_eq_true, beq_iff_eq] at h
  rcases h with he | he
  · exact Or.inl he.symm
  · right
    rw [he, Nat.xor_assoc, Nat.xor_self, Nat.xor_zero]

end BinaryFano.PG3.Boundary

/-!
# Geometry implies the finite point tests

For a double class we only need a necessary test. In the two-term case
use the sum of the first two line directions. In the three-term case use
the quartet sum at the first point and exclude each pair sum at the other.
-/

namespace BinaryFano.PG3.Boundary

open Kurz42 Decision

variable {W : Type*} [AddCommGroup W] [Module Binary W] [DecidableEq W]
variable {f : Label W} {S T U : Finset (Finset W)} {r s t : Table.Row}
variable {p q : ℕ} {K A B C : Finset W}

omit [AddCommGroup W] [Module Binary W] [DecidableEq W] in
private theorem different (hd : Disjoint S T) (ha : A ∈ S) (hb : B ∈ T) : A ≠ B :=
  fun he => Finset.disjoint_left.mp hd ha (he.symm ▸ hb)

omit [DecidableEq W] in
private theorem rotate (h : Coplanar A B K) : Coplanar K A B := by
  obtain ⟨E, he, ha, hb, hk⟩ := h
  exact ⟨E, he, hk, ha, hb⟩

theorem forbidden_correct (hW : Module.finrank Binary W = 4)
    (hr : Reads f S r) (hs : Reads f T s) (ht : Reads f U t) (hp : p ∈ Table.points)
    (hc : forbidden r s t p = true) : ¬ OffPlane S T U (f.vec p) := by
  obtain ⟨ha, A, hA, ia⟩ := hr p hp
  obtain ⟨hb, B, hB, ib⟩ := hs p hp
  obtain ⟨hz, C, hC, ic⟩ := ht p hp
  exact fun hn => hn _ hA ia.first _ hB ib.first _ hC ic.first
    (coplanar_of_sum hW ia ib ic ((coset_iff f (index_mem.mp hp).1 ha hb hz).mp hc))

private theorem test_pair (hS : BinarySpread S) (hT : BinarySpread T) (hd : Disjoint S T)
    (hr : Reads f S r) (hs : Reads f T s) (hp : p ∈ Table.points) (hq : q ∈ Table.points)
    (hk : Incident (f.vec p) (f.vec q) K) (hks : K ∉ S) (hkt : K ∉ T)
    (hm : ThroughPair S T K (f.vec p)) (hW : Module.finrank Binary W = 4) :
    inCoset p (Decision.sum r s p) q = true := by
  let : FiniteDimensional Binary W := .of_finrank_pos (by omega)
  obtain ⟨ha, A, hA, ia⟩ := hr p hp
  obtain ⟨hb, B, hB, ib⟩ := hs p hp
  obtain ⟨A', hA', hpA, B', hB', hpB, he⟩ := hm
  have heA := Heavy.same hS hA' hA hpA ia.first
  have heB := Heavy.same hT hB' hB hpB ib.first
  subst A' B'
  apply (coset_iff f (index_mem.mp hp).1 ha hb (index_mem.mp hq).1).mpr
  exact triple_sum ia ib hk (different hd hA hB) (fun h => hks (h ▸ hA))
    (fun h => hkt (h ▸ hB)) (rotate (rotate he))

private theorem test_heavy (hW : Module.finrank Binary W = 4)
    (hS : BinarySpread S) (hT : BinarySpread T) (hd : Disjoint S T)
    (hr : Reads f S r) (hs : Reads f T s) (hp : p ∈ Table.points)
    (h : HeavyPair S T (f.vec p)) : Decision.pair r s p = true := by
  obtain ⟨K, hk, hpk, hks, hkt, x, hx, hn, h₁, h₂⟩ := h
  obtain ⟨q, hq, rfl⟩ := f.surj x
  have hq' : q ∈ Table.points := index_mem.mpr
    ⟨hq, fun e => hk.zero_not_mem (by simpa [e, f.zero] using hx)⟩
  have hpos := test_pair hS hT hd hr hs hp hq' ⟨hk, hpk, hx, hn.symm⟩ hks hkt h₁ hW
  have hhit := test_pair hS hT hd hr hs hq' hp ⟨hk, hx, hpk, hn⟩ hks hkt h₂ hW
  apply Bool.or_eq_true_iff.mpr
  rcases alternatives hpos with hq | hq
  · exact Or.inl (hq ▸ hhit)
  · exact Or.inr (hq ▸ hhit)

private theorem exclude_pair (hW : Module.finrank Binary W = 4)
    (hr : Reads f S r) (hs : Reads f T s) (hp : p ∈ Table.points) (hq : q ∈ Table.points)
    (hk : Incident (f.vec q) (f.vec p) K) (hn : ¬ ThroughPair S T K (f.vec q)) :
    inCoset q (Decision.sum r s q) p = false := by
  obtain ⟨ha, A, hA, ia⟩ := hr q hq
  obtain ⟨hb, B, hB, ib⟩ := hs q hq
  cases hc : inCoset q (Decision.sum r s q) p with
  | false => rfl
  | true =>
    have he := (coset_iff f (index_mem.mp hq).1 ha hb (index_mem.mp hp).1).mp hc
    exact (hn ⟨A, hA, ia.first, B, hB, ib.first, rotate (coplanar_of_sum hW ia ib hk he)⟩).elim

private theorem test_third (hW : Module.finrank Binary W = 4)
    (hST : Disjoint S T) (hSU : Disjoint S U) (hTU : Disjoint T U)
    (hr : Reads f S r) (hs : Reads f T s) (ht : Reads f U t) (hp : p ∈ Table.points)
    (hoff : OffPlane S T U (f.vec p)) (h : ThreeTerm S T U (f.vec p)) : third r s t p = true := by
  let : FiniteDimensional Binary W := .of_finrank_pos (by omega)
  obtain ⟨K, hk, hpk, x, hx, hn, h₁, h₂⟩ := h
  obtain ⟨q, hq, rfl⟩ := f.surj x
  have hq' : q ∈ Table.points := index_mem.mpr
    ⟨hq, fun e => hk.zero_not_mem (by simpa [e, f.zero] using hx)⟩
  obtain ⟨ha, A, hA, ia⟩ := hr p hp
  obtain ⟨hb, B, hB, ib⟩ := hs p hp
  obtain ⟨hc, C, hC, ic⟩ := ht p hp
  have ik : Incident (f.vec p) (f.vec q) K := ⟨hk, hpk, hx, hn.symm⟩
  have he := quartet_sum hW ia ib ic ik (different hST hA hB)
    (different hSU hA hC) (different hTU hB hC) (hoff _ hA ia.first _ hB ib.first _ hC ic.first)
    (fun h => h₁.1 ⟨A, hA, ia.first, B, hB, ib.first, rotate h⟩)
    (fun h => h₁.2.1 ⟨A, hA, ia.first, C, hC, ic.first, rotate h⟩)
    (fun h => h₁.2.2 ⟨B, hB, ib.first, C, hC, ic.first, rotate h⟩)
  have hab : Decision.sum r s p < 16 := Nat.xor_lt_two_pow (n := 4) ha hb
  have hpos : inCoset p (Decision.sum r s p ^^^ atP t p) q = true := by
    apply (coset_iff f (index_mem.mp hp).1 hab hc hq).mpr
    rw [Decision.sum, f.add]
    rcases he with he | he
    · left
      rw [he, add_right_comm, binary_add_self, zero_add]
    · right
      rw [he, add_assoc (f.vec (atP t p)) (f.vec q) (f.vec p), add_right_comm,
        binary_add_self, zero_add]
  have ik' : Incident (f.vec q) (f.vec p) K := ⟨hk, hx, hpk, hn⟩
  have halt : apart r s t p q = true := by
    rw [apart, exclude_pair hW hr hs hp hq' ik' h₂.1, exclude_pair hW hr ht hp hq' ik' h₂.2.1,
      exclude_pair hW hs ht hp hq' ik' h₂.2.2]
    rfl
  apply Bool.or_eq_true_iff.mpr
  rcases alternatives hpos with he | he
  · exact Or.inl (he ▸ halt)
  · exact Or.inr (he ▸ halt)

theorem double_correct (hW : Module.finrank Binary W = 4)
    (hS : BinarySpread S) (hT : BinarySpread T) (hU : BinarySpread U)
    (hST : Disjoint S T) (hSU : Disjoint S U) (hTU : Disjoint T U)
    (hr : Reads f S r) (hs : Reads f T s) (ht : Reads f U t)
    (hp : p ∈ Table.points) (hoff : OffPlane S T U (f.vec p))
    (hd : DoublePoint S T U (f.vec p)) : double r s t p = true := by
  simp only [double, Bool.or_eq_true]
  rcases hd with h | h | h | h
  · exact Or.inl (Or.inl (Or.inl (test_heavy hW hS hT hST hr hs hp h)))
  · exact Or.inl (Or.inl (Or.inr (test_heavy hW hS hU hSU hr ht hp h)))
  · exact Or.inl (Or.inr (test_heavy hW hT hU hTU hs ht hp h))
  · exact Or.inr (test_third hW hST hSU hTU hr hs ht hp hoff h)

end BinaryFano.PG3.Boundary

namespace BinaryFano.PG3

open Kurz42 Decision Boundary

variable {W : Type*} [AddCommGroup W] [Module Binary W] [DecidableEq W]
variable {S T U : Finset (Finset W)}

/-- In a normalized triple of spreads either one plane is forbidden in
its entirety, or all possible double points lie on a plane, with at
least two forbidden points outside. -/
theorem boundary (hW : Module.finrank Binary W = 4)
    (hS : BinarySpread S) (hT : BinarySpread T) (hU : BinarySpread U)
    (hST : Disjoint S T) (hSU : Disjoint S U) (hTU : Disjoint T U)
    {o : W} (ho : o ≠ 0) (hn : OffPlane S T U o) : Boundary S T U := by
  obtain ⟨A, hA, hoA⟩ := Finset.mem_biUnion.mp ((hS.2.2 o).mpr ho)
  obtain ⟨B, hB, hoB⟩ := Finset.mem_biUnion.mp ((hT.2.2 o).mpr ho)
  obtain ⟨C, hC, hoC⟩ := Finset.mem_biUnion.mp ((hU.2.2 o).mpr ho)
  obtain ⟨a, ha, hao⟩ := (hS.1 _ hA).exists_ne o
  obtain ⟨b, hb, hbo⟩ := (hT.1 _ hB).exists_ne o
  obtain ⟨c, hc, hco⟩ := (hU.1 _ hC).exists_ne o
  have ia : Incident o a A := ⟨hS.1 _ hA, hoA, ha, hao.symm⟩
  have ib : Incident o b B := ⟨hT.1 _ hB, hoB, hb, hbo.symm⟩
  have ic : Incident o c C := ⟨hU.1 _ hC, hoC, hc, hco.symm⟩
  obtain ⟨f, h₁, h₂, h₄, h₈⟩ := label hW ia ib ic (hn _ hA hoA _ hB hoB _ hC hoC)
  obtain ⟨r, hr, hr'⟩ := catalog_complete f hS
  obtain ⟨s, hs, hs'⟩ := catalog_complete f hT
  obtain ⟨t, ht, ht'⟩ := catalog_complete f hU
  have hrn : r ∈ normalized 2 := normalized_of_incident hS hr' hr hA
    (by decide) (by decide) (by rw [h₁, h₂]; exact ia)
  have hsn : s ∈ normalized 4 := normalized_of_incident hT hs' hs hB
    (by decide) (by decide) (by rw [h₁, h₄]; exact ib)
  have htn : t ∈ normalized 8 := normalized_of_incident hU ht' ht hC
    (by decide) (by decide) (by rw [h₁, h₈]; exact ic)
  have he := result_of_normalized hrn hsn htn (hr'.disjoint hs' hS hT hST)
    (hr'.disjoint ht' hS hU hSU) (hs'.disjoint ht' hT hU hTU)
  have rr := reads hS hr' hr
  have rs := reads hT hs' hs
  have rt := reads hU ht' ht
  exact interpret hW f he (fun _ hp => forbidden_correct hW rr rs rt hp)
    (fun _ hp => double_correct hW hS hT hU hST hSU hTU rr rs rt hp)

end BinaryFano.PG3
