import AlphaPointBound.Star

/-!
# Incidences of marked centers with a spanning cap of foci

We count a center itself as a companion. Outside the orthogonal complement
of the span of all full isotropic stars, a point belongs to the focal
hyperplanes of at most two marked centers. At most four points of the cap
can lie in that complement when the span has dimension three.
-/

open scoped Classical BigOperators
open LinearMap (BilinForm)

namespace Kurz42.Section

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]

/-- Points of the specified set sharing a block with the given center,
including the center itself if it is in the set. -/
noncomputable def companions (K : Section V) (A : Finset V) (p : V) : Finset V :=
  A.filter fun q => ∃ B ∈ K.blocks, p ∈ B ∧ q ∈ B

@[simp] theorem mem_companions {K : Section V} {A : Finset V} {p q : V} :
    q ∈ K.companions A p ↔ q ∈ A ∧ ∃ B ∈ K.blocks, p ∈ B ∧ q ∈ B :=
  Finset.mem_filter

/-- A cap in a subspace and its translate by one of its elements are disjoint. -/
private theorem cap_double_le {A T : Finset V} (hcap : ∀ p ∈ A, ∀ q ∈ A, p + q ∉ A)
    (hT : T ⊆ A) (W : Submodule Binary V) (hW : ∀ x ∈ T, x ∈ W) :
    2 * T.card ≤ 2 ^ dim W := by
  by_cases h : T.Nonempty
  · obtain ⟨p, hp⟩ := h
    have hdis : Disjoint T (T.image (p + ·)) := by
      apply Finset.disjoint_left.mpr
      intro x hx ht
      obtain ⟨q, hq, rfl⟩ := Finset.mem_image.mp ht
      exact hcap p (hT hp) q (hT hq) (hT hx)
    have hsub : T ∪ T.image (p + ·) ⊆ Finset.univ.filter (· ∈ W) := by
      intro x hx
      refine Finset.mem_filter.mpr ⟨Finset.mem_univ _, ?_⟩
      rcases Finset.mem_union.mp hx with ht | ht
      · exact hW x ht
      · obtain ⟨q, hq, rfl⟩ := Finset.mem_image.mp ht
        exact W.add_mem (hW p hp) (hW q hq)
    have hc := Finset.card_le_card hsub
    let : Fintype W := Fintype.ofFinite _
    rw [Finset.card_union_of_disjoint hdis, Finset.card_image_of_injective T
      (show Function.Injective (p + ·) from fun _ _ he => add_left_cancel he),
      ← Fintype.card_subtype (· ∈ W), Module.card_eq_pow_finrank (K := Binary), ZMod.card] at hc
    rw [two_mul]
    exact hc
  · simp [Finset.not_nonempty_iff_eq_empty.mp h]

variable (K : Section V) (hV : Module.finrank Binary V = 6)

include hV in
/-- The marked centers lie in a subspace of dimension at most three. Retain
the nondegenerate polarity, since the count also needs its orthogonal spaces. -/
private theorem star_weight_space (A S : Finset V) (hA : A ⊆ K.foci)
    (hspan : Submodule.span Binary (A : Set V) = ⊤) (hS : S ⊆ A) (hne : S.Nonempty)
    (hstar : ∀ p ∈ S, 4 ≤ (K.blocks.filter fun B =>
      p ∈ B ∧ ∃ q ∈ A, q ≠ p ∧ q ∈ B).card) :
    ∃ (b : BilinForm Binary V) (J : Submodule Binary V),
      b.IsAlt ∧ b.Nondegenerate ∧ K.FocalPolarity b ∧ dim J ≤ 3 ∧ ∀ p ∈ S, p ∈ J := by
  have hs : Submodule.span Binary (K.foci : Set V) = ⊤ := by
    apply top_unique
    rw [← hspan]
    exact Submodule.span_mono (Finset.coe_subset.mpr hA)
  have hlarge : 5 ≤ K.foci.card := by
    have hc : dim (Submodule.span Binary (K.foci : Set V)) ≤ K.foci.card :=
      finrank_span_finset_le_card K.foci
    rw [hs, show dim (⊤ : Submodule Binary V) = 6 from (finrank_top Binary V).trans hV] at hc
    omega
  obtain ⟨b, ha, hpol⟩ := K.star_polarity hV hs
  let D (p : V) := K.blocks.filter fun B => p ∈ B ∧ ∃ q ∈ A, q ≠ p ∧ q ∈ B
  have hD (p : V) (hp : p ∈ S) (B : Submodule Binary V) (hB : B ∈ D p) :
      B ∈ K.blocks ∧ p ∈ B ∧ b.restrict B = 0 := by
    obtain ⟨hb, hpb, q, hq, hne, hqb⟩ := Finset.mem_filter.mp hB
    refine ⟨hb, hpb, ?_⟩
    by_contra hi
    have hle := K.card_foci_in_nonIsotropic_le_one hV ha hpol (B := B)
      (Finset.mem_filter.mpr ⟨hb, hi⟩)
    exact hne (Finset.card_le_one.mp hle q (Finset.mem_filter.mpr ⟨hA hq, hqb⟩)
      p (Finset.mem_filter.mpr ⟨hA (hS hp), hpb⟩))
  obtain ⟨p, hp⟩ := hne
  have hnd := K.star_nondegenerate hV hlarge ha hpol (hA (hS hp))
    (D p) (hstar p hp) (hD p hp)
  refine ⟨b, _, ha, hnd, hpol, K.dim_span_zero_foci_le_three hV ha hnd hpol, ?_⟩
  intro x hx
  exact Submodule.subset_span
    (K.star_all_isotropic hV ha hpol hnd (hA (hS hx)) (D x) (hstar x hx) (hD x hx))

include hV in
/-- Weighted star bound for a spanning cap of foci. For each marked center
we count all points of the cap on blocks through it, including that center. -/
theorem star_weight (A S : Finset V) (hA : A ⊆ K.foci)
    (hspan : Submodule.span Binary (A : Set V) = ⊤)
    (hcap : ∀ p ∈ A, ∀ q ∈ A, p + q ∉ A) (hS : S ⊆ A)
    (hstar : ∀ p ∈ S, 4 ≤ (K.blocks.filter fun B =>
      p ∈ B ∧ ∃ q ∈ A, q ≠ p ∧ q ∈ B).card) :
    ∑ p ∈ S, (K.companions A p).card ≤ 2 * A.card + 8 := by
  let T (q : V) := S.filter fun p => ∃ B ∈ K.blocks, p ∈ B ∧ q ∈ B
  have hswap : ∑ p ∈ S, (K.companions A p).card = ∑ q ∈ A, (T q).card := by
    simp_rw [companions, T, Finset.card_eq_sum_ones, Finset.sum_filter]
    exact Finset.sum_comm
  rw [hswap]
  by_cases hsmall : S.card ≤ 2
  · have hu := Finset.sum_le_sum (s := A) (fun q _ =>
      (show (T q).card ≤ S.card from Finset.card_filter_le _ _).trans hsmall)
    rw [Finset.sum_const, smul_eq_mul] at hu
    omega
  obtain ⟨b, J, ha, hnd, hpol, hd, hJ⟩ := K.star_weight_space hV A S hA hspan hS
    (Finset.card_pos.mp (by omega)) hstar
  have hc := cap_double_le hcap hS J hJ
  have he : dim J = 3 := by
    by_contra hn
    have := Nat.pow_le_pow_right (n := 2) (by decide) (show dim J ≤ 2 by omega)
    omega
  rw [he] at hc
  let E := b.orthogonal J
  have hE : dim E = 3 := by
    change Module.finrank Binary (b.orthogonal J) = 3
    rw [b.finrank_orthogonal hnd, hV, show Module.finrank Binary J = 3 from he]
  have hm := cap_double_le hcap (Finset.filter_subset (· ∈ E) A) E
    (fun _ hx => (Finset.mem_filter.mp hx).2)
  rw [hE] at hm
  have hout (q : V) (hq : q ∈ A) (hqe : q ∉ E) : (T q).card ≤ 2 := by
    have hlt : J ⊓ (b q).ker < J := by
      apply lt_of_le_of_ne inf_le_left
      intro heq
      apply hqe
      intro x hx
      have hx' : x ∈ J ⊓ (b q).ker := heq.symm ▸ hx
      exact ha.eq_iff.mp (LinearMap.mem_ker.mp hx'.2)
    have hdim : dim (J ⊓ (b q).ker) < dim J := Submodule.finrank_lt_finrank_of_lt hlt
    have hsub (p : V) (hp : p ∈ T q) : p ∈ J ⊓ (b q).ker := by
      obtain ⟨hpS, B, hB, hpb, hqb⟩ := Finset.mem_filter.mp hp
      obtain ⟨F, hf⟩ := K.mem_foci_iff.mp (hA hq)
      obtain ⟨G, hg⟩ := K.mem_foci_iff.mp (hA (hS hpS))
      refine ⟨hJ p hpS, ?_⟩
      rw [← hpol hf]
      exact (K.mem_focus_iff_common_block hV hf hg.2.1).mpr ⟨B, hB, hqb, hpb⟩
    have hcard := cap_double_le (T := T q) hcap ((Finset.filter_subset _ S).trans hS)
      (J ⊓ (b q).ker) hsub
    have := Nat.pow_le_pow_right (n := 2) (by decide)
      (show dim (J ⊓ (b q).ker) ≤ 2 by omega)
    omega
  have hweight (q : V) (hq : q ∈ A) : (T q).card ≤ 2 + if q ∈ E then 2 else 0 := by
    by_cases hqe : q ∈ E
    · rw [ite_eq_left hqe]
      have : (T q).card ≤ S.card := Finset.card_filter_le _ _
      omega
    · rw [ite_eq_right hqe, add_zero]
      exact hout q hq hqe
  have hu := Finset.sum_le_sum hweight
  rw [Finset.sum_add_distrib, ← Finset.sum_filter, Finset.sum_const, Finset.sum_const,
    smul_eq_mul, smul_eq_mul] at hu
  omega

end Kurz42.Section
