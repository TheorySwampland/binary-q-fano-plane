import AlphaPointBound.Cap

/-!
# Multiple α points in one quotient fiber

Three chosen points outside a block in one coset have a pair with any
prescribed difference p+q between two of the chosen points inside the block.
Only the cap condition and the two-dimensional binary line are needed.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V]
variable {X : Finset V} {B F : Submodule Binary V} {p q x y z : V}

noncomputable def fiber (X : Finset V) (B : Submodule Binary V) (o : V ⧸ B) :=
  X.filter (fun x => B.mkQ x = o)

variable {o : V ⧸ B}

@[simp] theorem mem_fiber : x ∈ fiber X B o ↔ x ∈ X ∧ B.mkQ x = o := Finset.mem_filter

theorem add_fiber (hx : x ∈ fiber X B o) (hy : y ∈ fiber X B o) : x + y ∈ B := by
  rw [← mkQ_eq_zero, map_add, (mem_fiber.mp hx).2, (mem_fiber.mp hy).2, binary_add_self]

theorem fiber_outside (ho : o ≠ 0) (hx : x ∈ fiber X B o) : x ∉ B :=
  fun h => ho ((mem_fiber.mp hx).2.symm.trans (mkQ_eq_zero.mpr h))

theorem fiber_le_four_space (hx : x ∈ fiber X B o) (hy : y ∈ fiber X B o) :
    y ∈ B ⊔ pt x := by
  have h : x + y ∈ B ⊔ pt x := Submodule.mem_sup_left (add_fiber hx hy)
  have hh := (B ⊔ pt x).add_mem
    (Submodule.mem_sup_right (Submodule.mem_span_singleton_self x)) h
  rwa [← add_assoc, binary_add_self, zero_add] at hh

/-- Three points in a fiber and three on the block give six in the four-space. -/
theorem six_in_four (hb : 3 ≤ (X.filter (· ∈ B)).card)
    (ho : o ≠ 0) (hm : 3 ≤ (fiber X B o).card) (hx : x ∈ fiber X B o) :
    6 ≤ (X.filter (· ∈ B ⊔ pt x)).card := by
  have hd : Disjoint (X.filter (· ∈ B)) (fiber X B o) := by
    apply Finset.disjoint_left.mpr
    intro y hy hz
    exact fiber_outside ho hz (Finset.mem_filter.mp hy).2
  have hs : X.filter (· ∈ B) ∪ fiber X B o ⊆ X.filter (· ∈ B ⊔ pt x) := by
    intro y hy
    rcases Finset.mem_union.mp hy with hy | hy
    · obtain ⟨h, hb⟩ := Finset.mem_filter.mp hy
      exact Finset.mem_filter.mpr ⟨h, Submodule.mem_sup_left hb⟩
    · exact Finset.mem_filter.mpr ⟨(mem_fiber.mp hy).1, fiber_le_four_space hx hy⟩
  have h := Finset.card_le_card hs
  rw [Finset.card_union_of_disjoint hd] at h
  omega

variable [Fintype V]

/-- The line spanned by two members of the cap has just one nonzero
point that can be a difference of other members of the cap. -/
theorem Cap.diff (hcap : Cap X) (hp : p ∈ X) (hq : q ∈ X) (hpq : p ≠ q)
    (hx : x ∈ X) (hy : y ∈ X) (hne : x ≠ y)
    (hl : x + y ∈ pt p ⊔ pt q) : x + y = p + q := by
  have h0 : 0 ∉ X := fun h => hcap 0 h 0 h (by simpa using h)
  have hp0 : p ≠ 0 := fun he => h0 (he ▸ hp)
  have hq0 : q ≠ 0 := fun he => h0 (he ▸ hq)
  have hn : x + y ≠ 0 := fun h => hne (add_right_cancel (h.trans (binary_add_self y).symm))
  have H := isLine_points _ (line_dim hp0 hq0 hpq.symm)
  have he := H.eq_triple (mem_points.mpr ⟨hp0, Submodule.mem_sup_left
    (Submodule.mem_span_singleton_self p)⟩) (mem_points.mpr ⟨hq0,
      Submodule.mem_sup_right (Submodule.mem_span_singleton_self q)⟩) hpq
  have hm : x + y ∈ points (pt p ⊔ pt q) := mem_points.mpr ⟨hn, hl⟩
  rw [he, Finset.mem_insert, Finset.mem_insert, Finset.mem_singleton] at hm
  rcases hm with h | h | h
  · exact (hcap x hx y hy (h.symm ▸ hp)).elim
  · exact (hcap x hx y hy (h.symm ▸ hq)).elim
  · exact h

/-- Over the binary field, two vectors of a three-space outside a given
two-space sum to a vector of that two-space. -/
theorem outside_sum (hb : dim B = 3) (hf : dim F = 2) (hle : F ≤ B)
    (hx : x ∈ B) (hy : y ∈ B) (hn : x ∉ F) (hm : y ∉ F) : x + y ∈ F := by
  have he : F ⊔ pt x = B := Submodule.eq_of_le_of_finrank_eq
    (sup_le hle (pt_le.mpr hx)) ((dim_snoc hn).trans (by rw [hf]; exact hb.symm))
  have hh : y ∈ F ⊔ pt x := he.symm ▸ hy
  obtain ⟨a, ha, b, hb', rfl⟩ := Submodule.mem_sup.mp hh
  rcases mem_pt.mp hb' with h | h
  · exact (hm (by rw [h, add_zero]; exact ha)).elim
  · rw [h, add_comm a x, ← add_assoc, binary_add_self, zero_add]
    exact ha

theorem Cap.fiber_pair (hcap : Cap X) (hb : dim B = 3)
    (hp : p ∈ X) (hq : q ∈ X) (hpq : p ≠ q) (hpb : p ∈ B) (hqb : q ∈ B)
    (hm : 3 ≤ (fiber X B o).card) :
    ∃ x ∈ fiber X B o, ∃ y ∈ fiber X B o, x ≠ y ∧ p + q = x + y := by
  have h0 : 0 ∉ X := fun h => hcap 0 h 0 h (by simpa using h)
  have hp0 : p ≠ 0 := fun he => h0 (he ▸ hp)
  have hq0 : q ≠ 0 := fun he => h0 (he ▸ hq)
  obtain ⟨x, hx, y, hy, z, hz, hxy, hxz, hyz⟩ := Finset.two_lt_card.mp hm
  let L := pt p ⊔ pt q
  have hL : L ≤ B := sup_le (pt_le.mpr hpb) (pt_le.mpr hqb)
  have aux {a b : V} (ha : a ∈ fiber X B o) (hb : b ∈ fiber X B o)
      (hne : a ≠ b) (hl : a + b ∈ L) : p + q = a + b :=
    (hcap.diff hp hq hpq (mem_fiber.mp ha).1 (mem_fiber.mp hb).1 hne hl).symm
  by_cases h : x + y ∈ L
  · exact ⟨x, hx, y, hy, hxy, aux hx hy hxy h⟩
  by_cases h' : y + z ∈ L
  · exact ⟨y, hy, z, hz, hyz, aux hy hz hyz h'⟩
  have h'' := outside_sum hb (line_dim hp0 hq0 hpq.symm) hL
    (add_fiber hx hy) (add_fiber hy hz) h h'
  rw [add_assoc, ← add_assoc y y z, binary_add_self, zero_add] at h''
  exact ⟨x, hx, z, hz, hxz, aux hx hz hxz h''⟩

/-- A five-space with ten chosen points and only three on B must have a
quotient point with at least three lifts among the chosen points. -/
theorem exists_large_fiber (hb : dim B = 3) (hf : dim F = 5) (hle : B ≤ F)
    (hsmall : (X.filter (· ∈ B)).card ≤ 3) (hbig : 10 ≤ (X.filter (· ∈ F)).card) :
    ∃ o ∈ quotientLine B F, 3 ≤ (fiber X B o).card := by
  by_contra! hn
  have hdim := dim_image_mkQ hle
  rw [hb, hf] at hdim
  have hq : (quotientLine B F).card = 3 := by
    rw [quotientLine, card_points, show dim (F.map B.mkQ) = 2 by omega]
    decide
  have hu := Finset.sum_le_sum (s := quotientLine B F)
    (fun o ho => show (fiber X B o).card ≤ 2 by have := hn o ho; omega)
  rw [Finset.sum_const, smul_eq_mul, hq] at hu
  let T := (quotientLine B F).biUnion (fiber X B)
  have ht : T.card ≤ 6 := Finset.card_biUnion_le.trans hu
  have hsub : X.filter (· ∈ F) ⊆ (X.filter (· ∈ B)) ∪ T := by
    intro x hx
    obtain ⟨hx, hxf⟩ := Finset.mem_filter.mp hx
    by_cases hxb : x ∈ B
    · exact Finset.mem_union.mpr (.inl (Finset.mem_filter.mpr ⟨hx, hxb⟩))
    · exact Finset.mem_union.mpr (.inr (Finset.mem_biUnion.mpr
        ⟨B.mkQ x, (quotientLine_mem hle).mpr ⟨hxb, hxf⟩, mem_fiber.mpr ⟨hx, rfl⟩⟩))
  have h := (Finset.card_le_card hsub).trans (Finset.card_union_le _ _)
  omega

end BinaryFano
