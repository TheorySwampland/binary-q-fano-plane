import AlphaPointBound.PG3Encoding
import AlphaPointBound.PG3Plane

/-!
# Coplanarity obstructions for pairwise disjoint spreads of PG(3,2)

For three spreads, take points where their incident lines are coplanar.
For four spreads, take points where no three of their incident lines are
coplanar. Neither point set can span the ambient four-space.

The proof chooses a basis from a putative spanning set. At each of the four
basis points the incident directions sum to zero, contradicting the finite
incidence check in `PG3Table`.
-/

namespace BinaryFano.PG3

open Kurz42 Table

private theorem pick_xor (p x : ℕ) : pick p (x ^^^ p) = pick p x := by
  simp [pick, Nat.xor_assoc, min_comm]

variable {W : Type*} [AddCommGroup W]

private theorem pick_eq (f : Label W) {p a b c d : ℕ}
    (hp : p < 16) (ha : a < 16) (hb : b < 16) (hc : c < 16) (hd : d < 16)
    (he : f.vec a + f.vec b = f.vec c + f.vec d ∨
      f.vec a + f.vec b = f.vec c + f.vec d + f.vec p) :
    pick p (a ^^^ b) = pick p (c ^^^ d) := by
  have hab : a ^^^ b < 16 := Nat.xor_lt_two_pow (n := 4) ha hb
  have hcd : c ^^^ d < 16 := Nat.xor_lt_two_pow (n := 4) hc hd
  rcases he with he | he
  · rw [f.inj hab hcd (by simpa only [f.add] using he)]
  · have hcdp : c ^^^ d ^^^ p < 16 := Nat.xor_lt_two_pow (n := 4) hcd hp
    rw [f.inj hab hcdp (by simpa only [f.add] using he), pick_xor]

private theorem key_eq {u v w z : Row}
    (h : ∀ i, Distinguished i →
      pick i (u.get i ^^^ v.get i) = pick i (w.get i ^^^ z.get i)) :
    key u v = key w z := by
  have h₁ : pick 1 (u.a ^^^ v.a) = pick 1 (w.a ^^^ z.a) := h 1 (by left; rfl)
  have h₂ : pick 2 (u.b ^^^ v.b) = pick 2 (w.b ^^^ z.b) := h 2 (by right; left; rfl)
  have h₄ : pick 4 (u.c ^^^ v.c) = pick 4 (w.c ^^^ z.c) := h 4 (by right; right; left; rfl)
  have h₈ : pick 8 (u.d ^^^ v.d) = pick 8 (w.d ^^^ z.d) := h 8 (by right; right; right; rfl)
  rw [key, key, h₁, h₂, h₄, h₈]

variable [Module Binary W] [DecidableEq W]

omit [AddCommGroup W] [Module Binary W] [DecidableEq W] in
private theorem line_ne {S T : Finset (Finset W)} {A B : Finset W}
    (hd : Disjoint S T) (hA : A ∈ S) (hB : B ∈ T) : A ≠ B :=
  fun h => Finset.disjoint_left.mp hd hA (h.symm ▸ hB)

/-- The locus of points at which three incident lines are coplanar cannot
contain a basis. The zero vector may also belong to X. -/
theorem triple (hW : Module.finrank Binary W = 4) {S T U : Finset (Finset W)}
    (hS : BinarySpread S) (hT : BinarySpread T) (hU : BinarySpread U)
    (hST : Disjoint S T) (hSU : Disjoint S U) (hTU : Disjoint T U) {X : Set W}
    (hx : TripleCondition S T U X) : Submodule.span Binary X ≠ ⊤ := by
  intro hX
  let : FiniteDimensional Binary W := .of_finrank_pos (by omega)
  obtain ⟨f, hf⟩ := exists_label hW hX
  obtain ⟨u, hu, ru⟩ := catalog_complete f hS
  obtain ⟨v, hv, rv⟩ := catalog_complete f hT
  obtain ⟨w, hw, rw'⟩ := catalog_complete f hU
  have he : key u v = key w blank := by
    apply key_eq
    intro i hi
    obtain ⟨ha, hna, A, hA, hxa, haa⟩ := ru.basis hi
    obtain ⟨hb, hnb, B, hB, hxb, hbb⟩ := rv.basis hi
    obtain ⟨hc, hnc, C, hC, hxc, hcc⟩ := rw'.basis hi
    have h := hx _ (hf _ hi) (f.ne_zero hi.bound.1 hi.bound.2)
      A hA hxa B hB hxb C hC hxc
    have hs := triple_sum ⟨hS.1 _ hA, hxa, haa, hna⟩ ⟨hT.1 _ hB, hxb, hbb, hnb⟩
      ⟨hU.1 _ hC, hxc, hcc, hnc⟩ (line_ne hST hA hB) (line_ne hSU hA hC) (line_ne hTU hB hC) h
    have hz : blank.get i = 0 := by simp [Row.get, blank]
    rw [hz]
    exact pick_eq f hi.bound.1 ha hb hc (by decide) (by simpa [f.zero] using hs)
  apply collide (pair hu hv (ru.disjoint rv hS hT hST)) (Table.singleton hw) he
  rw [Nat.and_or_distrib_right, ru.disjoint rw' hS hU hSU, rv.disjoint rw' hT hU hTU]
  rfl

/-- The locus of points at which four incident lines have no coplanar triple
cannot contain a basis. The zero vector may also belong to X. -/
theorem quartet (hW : Module.finrank Binary W = 4) {S T U R : Finset (Finset W)}
    (hS : BinarySpread S) (hT : BinarySpread T) (hU : BinarySpread U) (hR : BinarySpread R)
    (hST : Disjoint S T) (hSU : Disjoint S U) (hSR : Disjoint S R)
    (hTU : Disjoint T U) (hTR : Disjoint T R) (hUR : Disjoint U R) {X : Set W}
    (hx : QuartetCondition S T U R X) : Submodule.span Binary X ≠ ⊤ := by
  intro hX
  let : FiniteDimensional Binary W := .of_finrank_pos (by omega)
  obtain ⟨f, hf⟩ := exists_label hW hX
  obtain ⟨u, hu, ru⟩ := catalog_complete f hS
  obtain ⟨v, hv, rv⟩ := catalog_complete f hT
  obtain ⟨w, hw, rw'⟩ := catalog_complete f hU
  obtain ⟨z, hz, rz⟩ := catalog_complete f hR
  have he : key u v = key w z := by
    apply key_eq
    intro i hi
    obtain ⟨ha, hna, A, hA, hxa, haa⟩ := ru.basis hi
    obtain ⟨hb, hnb, B, hB, hxb, hbb⟩ := rv.basis hi
    obtain ⟨hc, hnc, C, hC, hxc, hcc⟩ := rw'.basis hi
    obtain ⟨hd, hnd, D, hD, hxd, hdd⟩ := rz.basis hi
    obtain ⟨h₁, h₂, h₃, h₄⟩ := hx _ (hf _ hi) (f.ne_zero hi.bound.1 hi.bound.2)
      A hA hxa B hB hxb C hC hxc D hD hxd
    have hs := quartet_sum hW ⟨hS.1 _ hA, hxa, haa, hna⟩ ⟨hT.1 _ hB, hxb, hbb, hnb⟩
      ⟨hU.1 _ hC, hxc, hcc, hnc⟩ ⟨hR.1 _ hD, hxd, hdd, hnd⟩
      (line_ne hST hA hB) (line_ne hSU hA hC) (line_ne hTU hB hC) h₁ h₂ h₃ h₄
    exact pick_eq f hi.bound.1 ha hb hc hd hs
  apply collide (pair hu hv (ru.disjoint rv hS hT hST)) (pair hw hz (rw'.disjoint rz hU hR hUR)) he
  rw [Nat.and_or_distrib_right, Nat.and_or_distrib_left, Nat.and_or_distrib_left,
    ru.disjoint rw' hS hU hSU, ru.disjoint rz hS hR hSR, rv.disjoint rw' hT hU hTU,
    rv.disjoint rz hT hR hTR]
  rfl

end BinaryFano.PG3
