import AlphaPointBound.PG3HeavyDef

/-!
# A line with two coplanarity witnesses

A line K meets three lines of each of two spreads. If at two points of K
the two incident spread lines are coplanar with K, spread lines from
different points of K are disjoint. The proof uses only projective planes:
two distinct lines in one plane always meet.
-/

namespace BinaryFano.PG3

open Kurz42 Finset

variable {W : Type*} [AddCommGroup W] [Module Binary W] [DecidableEq W]
variable {K A B : Finset W} {S T : Finset (Finset W)}

omit [DecidableEq W] in
theorem ThroughPair.swap {x : W} (h : ThroughPair S T K x) : ThroughPair T S K x := by
  obtain ⟨A, hA, hxa, B, hB, hxb, E, he, hk, ha, hb⟩ := h
  exact ⟨B, hB, hxb, A, hA, hxa, E, he, hk, hb, ha⟩

namespace Heavy

omit [Module Binary W] in
theorem same {x : W} (hS : BinarySpread S)
    (hA : A ∈ S) (hB : B ∈ S) (ha : x ∈ A) (hb : x ∈ B) : A = B := by
  by_contra h
  exact disjoint_left.mp (hS.2.1 hA hB h) ha hb

private def space (h : IsLine A) : Submodule Binary W where
  carrier := {x | x = 0 ∨ x ∈ A}
  zero_mem' := Or.inl rfl
  add_mem' := by
    rintro x y (rfl | hx) (rfl | hy)
    · exact Or.inl (zero_add _)
    · exact Or.inr ((zero_add y).symm ▸ hy)
    · exact Or.inr ((add_zero x).symm ▸ hx)
    · by_cases he : x = y
      · subst y
        exact Or.inl (binary_add_self _)
      · exact Or.inr (h.add_mem hx hy he)
  smul_mem' := by
    intro r x hx
    rcases binary_cases r with rfl | rfl
    · exact Or.inl (zero_smul _ _)
    · exact (one_smul Binary x).symm ▸ hx

private theorem space_le {E : Submodule Binary W} (h : IsLine A)
    (he : ∀ x ∈ A, x ∈ E) : space h ≤ E := by
  rintro x (rfl | hx)
  · exact E.zero_mem
  · exact he x hx

variable [FiniteDimensional Binary W]

private theorem line_dim (h : IsLine A) : dim (space h) = 2 := by
  let : Finite W := Module.finite_of_finite Binary
  let : Fintype W := Fintype.ofFinite W
  have hpoints : points (space h) = A := by
    ext x
    rw [mem_points]
    change x ≠ 0 ∧ (x = 0 ∨ x ∈ A) ↔ x ∈ A
    exact ⟨fun hx => hx.2.resolve_left hx.1, fun hx =>
      ⟨fun he => h.zero_not_mem (he ▸ hx), Or.inr hx⟩⟩
  have hc := card_points (space h)
  rw [hpoints, h.card] at hc
  have hb : dim (space h) < 3 := by
    by_contra! hn
    have := Nat.pow_le_pow_right (n := 2) (by decide) hn
    omega
  interval_cases dim (space h) <;> first | rfl | contradiction

private theorem meet {E : Submodule Binary W} (he : dim E = 3)
    (hA : IsLine A) (hB : IsLine B) (ha : ∀ x ∈ A, x ∈ E) (hb : ∀ x ∈ B, x ∈ E) :
    ¬ Disjoint A B := by
  intro hd
  have hz : space hA ⊓ space hB = ⊥ := by
    apply eq_bot_iff.mpr
    rintro x ⟨ha', hb'⟩
    rw [Submodule.mem_bot]
    by_contra hx
    exact disjoint_left.mp hd ((show x = 0 ∨ x ∈ A from ha').resolve_left hx)
      ((show x = 0 ∨ x ∈ B from hb').resolve_left hx)
  have hle : dim (space hA ⊔ space hB) ≤ dim E :=
    Submodule.finrank_mono (sup_le (space_le hA ha) (space_le hB hb))
  have hsum := Submodule.finrank_sup_add_finrank_inf_eq (space hA) (space hB)
  rw [hz, finrank_bot] at hsum
  have ha2 := line_dim hA
  have hb2 := line_dim hB
  unfold dim at hle he ha2 hb2
  omega

theorem plane_unique {E F : Submodule Binary W} (hE : dim E = 3) (hF : dim F = 3)
    (hK : IsLine K) (hA : IsLine A) (hne : K ≠ A)
    (hke : ∀ x ∈ K, x ∈ E) (hae : ∀ x ∈ A, x ∈ E)
    (hkf : ∀ x ∈ K, x ∈ F) (haf : ∀ x ∈ A, x ∈ F) : E = F := by
  have hs : space hA < space hK ⊔ space hA := by
    apply lt_of_le_of_ne le_sup_right
    intro he
    have hk : space hK ≤ space hA := he.symm ▸ le_sup_left
    apply hne
    refine eq_of_subset_of_card_le ?_ (by rw [hA.card, hK.card])
    intro x hx
    have hm : x = 0 ∨ x ∈ A := hk (show x ∈ space hK from Or.inr hx)
    exact hm.resolve_left (fun he' => hK.zero_not_mem (he' ▸ hx))
  have hd : dim (space hA) < dim (space hK ⊔ space hA) :=
    Submodule.finrank_lt_finrank_of_lt hs
  rw [line_dim hA] at hd
  have h₁ := Submodule.eq_of_le_of_finrank_le (sup_le (space_le hK hke) (space_le hA hae))
    (show dim E ≤ dim (space hK ⊔ space hA) by omega)
  have h₂ := Submodule.eq_of_le_of_finrank_le (sup_le (space_le hK hkf) (space_le hA haf))
    (show dim F ≤ dim (space hK ⊔ space hA) by omega)
  exact h₁.symm.trans h₂

private theorem apart_at {x y : W} (hS : BinarySpread S) (hT : BinarySpread T)
    (hK : IsLine K) (hks : K ∉ S) (hkt : K ∉ T)
    (hx : x ∈ K) (hy : y ∈ K) (hne : x ≠ y) (h : ThroughPair S T K x)
    (hA : A ∈ S) (hxa : x ∈ A) (hB : B ∈ T) (hyb : y ∈ B) : Disjoint A B := by
  obtain ⟨A', hA', hxa', C, hC, hxc, E, he, hk, ha, hc⟩ := h
  obtain rfl : A' = A := same hS hA' hA hxa' hxa
  by_contra hmeet
  obtain ⟨z, hza, hzb⟩ := not_disjoint_iff.mp hmeet
  have hyz : y ≠ z := by
    rintro rfl
    exact hks ((hK.eq_of_two (hS.1 _ hA) hx hy hxa hza hne).symm ▸ hA)
  have hb : ∀ v ∈ B, v ∈ E := by
    rw [(hT.1 _ hB).eq_triple hyb hzb hyz]
    simp [hk y hy, ha z hza, E.add_mem (hk y hy) (ha z hza)]
  have hneq : C ≠ B := by
    rintro rfl
    exact hkt ((hK.eq_of_two (hT.1 _ hC) hx hy hxc hyb hne).symm ▸ hC)
  exact meet he (hT.1 _ hC) (hT.1 _ hB) hc hb (hT.2.1 hC hB hneq)

/-- The lines of S and T through different points of K never meet. -/
structure Aligned (S T : Finset (Finset W)) (K : Finset W) : Prop where
  line : IsLine K
  left : K ∉ S
  right : K ∉ T
  apart : ∀ ⦃x⦄, x ∈ K → ∀ ⦃y⦄, y ∈ K → x ≠ y →
    ∀ ⦃A⦄, A ∈ S → x ∈ A → ∀ ⦃B⦄, B ∈ T → y ∈ B → Disjoint A B

omit [FiniteDimensional Binary W] [Module Binary W] in
theorem Aligned.swap (h : Aligned S T K) : Aligned T S K :=
  ⟨h.line, h.right, h.left, fun _ hx _ hy hn _ ha hxa _ hb hyb =>
    (h.apart hy hx hn.symm hb hyb ha hxa).symm⟩

theorem align {o u : W} (hS : BinarySpread S) (hT : BinarySpread T)
    (hK : IsLine K) (hks : K ∉ S) (hkt : K ∉ T)
    (ho : o ∈ K) (hu : u ∈ K) (hno : u ≠ o)
    (h₁ : ThroughPair S T K o) (h₂ : ThroughPair S T K u) : Aligned S T K := by
  refine ⟨hK, hks, hkt, ?_⟩
  intro x hx y hy hne A hA hxa B hB hyb
  have h : ThroughPair S T K x ∨ ThroughPair S T K y := by
    by_contra! hn
    have hxo : x ≠ o := fun e => hn.1 (e.symm ▸ h₁)
    have hxu : x ≠ u := fun e => hn.1 (e.symm ▸ h₂)
    have hyo : y ≠ o := fun e => hn.2 (e.symm ▸ h₁)
    have hyu : y ≠ u := fun e => hn.2 (e.symm ▸ h₂)
    have hsub : ({x, y, u, o} : Finset W) ⊆ K := by
      simp only [insert_subset_iff, singleton_subset_iff]
      exact ⟨hx, hy, hu, ho⟩
    have hc := card_le_card hsub
    simp [card_insert_of_notMem, hne, hxo, hxu, hyo, hyu, hno, hK.card] at hc
  rcases h with hx' | hy'
  · exact apart_at hS hT hK hks hkt hx hy hne hx' hA hxa hB hyb
  · exact (apart_at hT hS hK hkt hks hy hx hne.symm hy'.swap hB hyb hA hxa).symm

end Heavy

end BinaryFano.PG3
