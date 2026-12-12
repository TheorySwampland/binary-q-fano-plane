import AlphaPointBound.PG3HeavyGeometry

/-!
# Uniqueness of a point with two compatible pairs

Take two disjoint spreads S, T. A line K with two coplanarity witnesses
meets three lines in S and three in T. Among these two triples only the
corresponding lines intersect. The other two lines of each spread meet
all three of the opposite triple. These incidence counts determine K
uniquely, without a classification of the spreads.

For three spreads, two witness lines at a point with noncoplanar incident
lines must differ. Hence that point is the only one with both pairs.
-/

namespace BinaryFano.PG3

open Kurz42 Finset

variable {W : Type*} [AddCommGroup W] [Module Binary W] [DecidableEq W]
variable {K L A B : Finset W} {S T U : Finset (Finset W)}

namespace Heavy

private def hits (S : Finset (Finset W)) (K : Finset W) :=
  S.filter fun A => ¬ Disjoint A K

omit [AddCommGroup W] [Module Binary W] in
private theorem mem_hits : A ∈ hits S K ↔ A ∈ S ∧ ¬ Disjoint A K :=
  mem_filter

private theorem spread_card (hW : Module.finrank Binary W = 4) (hS : BinarySpread S) :
    S.card = 5 := by
  let : FiniteDimensional Binary W := .of_finrank_pos (by omega)
  let : Finite W := Module.finite_of_finite Binary
  let : Fintype W := Fintype.ofFinite W
  have he : S.biUnion id = univ.erase (0 : W) := by
    ext x
    simp [hS.2.2 x]
  have h := card_biUnion hS.2.1
  rw [he, card_erase_of_mem (mem_univ _), card_univ, Module.card_eq_pow_finrank (K := Binary),
    ZMod.card, hW] at h
  simp only [id_eq] at h
  rw [sum_eq_card_nsmul (fun A ha => (hS.1 A ha).card), smul_eq_mul] at h
  omega

omit [Module Binary W] in
private theorem hits_card (hS : BinarySpread S) (hk : IsLine K) (hks : K ∉ S) :
    (hits S K).card = 3 := by
  have he : S.biUnion (fun A => A ∩ K) = K := by
    ext x
    constructor
    · intro hx
      obtain ⟨A, _, hm⟩ := mem_biUnion.mp hx
      exact (mem_inter.mp hm).2
    · intro hx
      obtain ⟨A, hA, hm⟩ := mem_biUnion.mp ((hS.2.2 x).mpr
        (fun he => hk.zero_not_mem (he ▸ hx)))
      exact mem_biUnion.mpr ⟨A, hA, mem_inter.mpr ⟨hm, hx⟩⟩
  have hd : (S : Set (Finset W)).PairwiseDisjoint (fun A => A ∩ K) := by
    intro A ha B hb hne
    exact (hS.2.1 ha hb hne).mono inter_subset_left inter_subset_left
  calc
    _ = ∑ A ∈ S, (A ∩ K).card := by
      rw [hits, card_filter]
      refine sum_congr rfl fun A hA => ?_
      by_cases h : Disjoint A K
      · simp [h, disjoint_iff_inter_eq_empty.mp h]
      obtain ⟨x, hx, hxk⟩ := not_disjoint_iff.mp h
      have hsingle : A ∩ K = {x} := by
        ext y
        rw [mem_inter, mem_singleton]
        constructor
        · rintro ⟨hy, hyk⟩
          by_contra hn
          exact hks (((hS.1 _ hA).eq_of_two hk hy hx hyk hxk hn) ▸ hA)
        · rintro rfl
          exact ⟨hx, hxk⟩
      simp [h, hsingle]
    _ = 3 := by rw [← card_biUnion hd, he, hk.card]

omit [Module Binary W] in
private theorem on_line (hS : BinarySpread S) (hk : IsLine K) {x : W} (hx : x ∈ K) :
    ∃ A ∈ S, x ∈ A :=
  mem_biUnion.mp ((hS.2.2 x).mpr (fun he => hk.zero_not_mem (he ▸ hx)))

/-- If A in S meets K, both lines in T disjoint from A must also meet K. -/
private theorem hit_of_disjoint (hW : Module.finrank Binary W = 4)
    (hS : BinarySpread S) (hT : BinarySpread T) (hd : Disjoint S T) (h : Aligned S T K)
    (ha : A ∈ hits S K) (hb : B ∈ T) (hab : Disjoint A B) : B ∈ hits T K := by
  obtain ⟨hA, hAK⟩ := mem_hits.mp ha
  obtain ⟨x, hxa, hx⟩ := not_disjoint_iff.mp hAK
  obtain ⟨C, hC, hxc⟩ := on_line hT h.line hx
  have hm : C ∈ hits T K := mem_hits.mpr ⟨hC, not_disjoint_iff.mpr ⟨x, hxc, hx⟩⟩
  have hsub : (hits T K).erase C ⊆ T.filter (fun D => Disjoint D A) := by
    intro D hD
    obtain ⟨hn, hmD⟩ := mem_erase.mp hD
    obtain ⟨hdt, hdk⟩ := mem_hits.mp hmD
    obtain ⟨y, hyd, hy⟩ := not_disjoint_iff.mp hdk
    have hne : x ≠ y := by
      rintro rfl
      exact hn (same hT hdt hC hyd hxc)
    exact mem_filter.mpr ⟨hdt, (h.apart hx hy hne hA hxa hdt hyd).symm⟩
  have hc := card_filter_add_card_filter_not (s := T) (fun D => Disjoint D A)
  have hnt : A ∉ T := fun ha' => disjoint_left.mp hd hA ha'
  change _ + (hits T A).card = _ at hc
  rw [hits_card hT (hS.1 _ hA) hnt, spread_card hW hT] at hc
  have he := eq_of_subset_of_card_le hsub (by
    rw [card_erase_of_mem hm, hits_card hT h.line h.right]
    omega)
  exact (mem_erase.mp (he.symm ▸ (mem_filter.mpr ⟨hb, hab.symm⟩ :
    B ∈ T.filter (fun D => Disjoint D A)))).2

private theorem hits_mono (hW : Module.finrank Binary W = 4)
    (hS : BinarySpread S) (hT : BinarySpread T) (hd : Disjoint S T)
    (hk : Aligned S T K) (hl : Aligned S T L) : hits S K ⊆ hits S L := by
  have hsub : hits S K ∪ hits S L ⊆ S :=
    union_subset (filter_subset _ _) (filter_subset _ _)
  have hcommon : (hits S K ∩ hits S L).Nonempty := by
    have h₁ := card_le_card hsub
    have h₂ := card_union_add_card_inter (hits S K) (hits S L)
    rw [hits_card hS hk.line hk.left, hits_card hS hl.line hl.left] at h₂
    rw [spread_card hW hS] at h₁
    exact card_pos.mp (by omega)
  obtain ⟨A, ha⟩ := hcommon
  obtain ⟨haK, haL⟩ := mem_inter.mp ha
  obtain ⟨hA, hAK⟩ := mem_hits.mp haK
  obtain ⟨x, hxa, hx⟩ := not_disjoint_iff.mp hAK
  intro C hc
  obtain ⟨hC, hCK⟩ := mem_hits.mp hc
  obtain ⟨z, hzc, hz⟩ := not_disjoint_iff.mp hCK
  obtain ⟨y, hy, hyx, hyz⟩ : ∃ y ∈ K, y ≠ x ∧ y ≠ z := by
    by_contra! hn
    have hsub' : K ⊆ {x, z} := by
      intro y hy
      by_cases h : y = x
      · simp [h]
      · simp [hn y hy h]
    have hes := card_le_card hsub'
    have hu : ({x, z} : Finset W).card ≤ 2 := card_le_two
    rw [hk.line.card] at hes
    omega
  obtain ⟨B, hB, hyb⟩ := on_line hT hk.line hy
  have hb := hit_of_disjoint hW hS hT hd hl haL hB
    (hk.apart hx hy hyx.symm hA hxa hB hyb)
  exact hit_of_disjoint hW hT hS hd.symm hl.swap hb hC
    (hk.apart hz hy hyz.symm hC hzc hB hyb).symm

/-- The two compatible spreads determine the line uniquely. -/
theorem line_unique (hW : Module.finrank Binary W = 4)
    (hS : BinarySpread S) (hT : BinarySpread T) (hd : Disjoint S T)
    (hk : Aligned S T K) (hl : Aligned S T L) : K = L := by
  refine eq_of_subset_of_card_le ?_ (by rw [hk.line.card, hl.line.card])
  intro x hx
  obtain ⟨A, hA, hxa⟩ := on_line hS hk.line hx
  obtain ⟨B, hB, hxb⟩ := on_line hT hk.line hx
  obtain ⟨y, hya, hy⟩ := not_disjoint_iff.mp (mem_hits.mp (hits_mono hW hS hT hd hk hl
    (mem_hits.mpr ⟨hA, not_disjoint_iff.mpr ⟨x, hxa, hx⟩⟩))).2
  obtain ⟨z, hzb, hz⟩ := not_disjoint_iff.mp (mem_hits.mp (hits_mono hW hT hS hd.symm hk.swap hl.swap
    (mem_hits.mpr ⟨hB, not_disjoint_iff.mpr ⟨x, hxb, hx⟩⟩))).2
  have hzy : z = y := by
    by_contra hn
    exact disjoint_left.mp (hl.apart hy hz (Ne.symm hn) hA hya hB hzb) hxa hxb
  subst z
  by_cases h : x = y
  · exact h.symm ▸ hy
  · exact (disjoint_left.mp hd hA (((hS.1 _ hA).eq_of_two
      (hT.1 _ hB) hxa hya hxb hzb h).symm ▸ hB)).elim

end Heavy

open Heavy

/-- A noncoplanar triple of spread lines distinguishes the only possible
point witnessing both pair conditions. -/
theorem heavy_unique (hW : Module.finrank Binary W = 4)
    (hS : BinarySpread S) (hT : BinarySpread T) (hU : BinarySpread U)
    (hST : Disjoint S T) (hSU : Disjoint S U) {o o' : W}
    (hn : ∀ A ∈ S, o ∈ A → ∀ B ∈ T, o ∈ B → ∀ C ∈ U, o ∈ C → ¬ Coplanar A B C)
    (h₁ : HeavyPair S T o) (h₂ : HeavyPair S U o)
    (h₁' : HeavyPair S T o') (h₂' : HeavyPair S U o') : o = o' := by
  let : FiniteDimensional Binary W := .of_finrank_pos (by omega)
  obtain ⟨K, hk, ho, hks, hkt, x, hx, hxo, hpair, hxpair⟩ := h₁
  obtain ⟨L, hl, hoL, hls, hlu, y, hy, hyo, hpL, hypair⟩ := h₂
  have hKo : o' ∈ K := by
    obtain ⟨K', hk', ho', hks', hkt', x', hx', hxo', hp', hxp'⟩ := h₁'
    have he := line_unique hW hS hT hST (align hS hT hk hks hkt ho hx hxo hpair hxpair)
      (align hS hT hk' hks' hkt' ho' hx' hxo' hp' hxp')
    exact he.symm ▸ ho'
  have hLo : o' ∈ L := by
    obtain ⟨L', hl', ho', hls', hlu', y', hy', hyo', hp', hyp'⟩ := h₂'
    have he := line_unique hW hS hU hSU (align hS hU hl hls hlu hoL hy hyo hpL hypair)
      (align hS hU hl' hls' hlu' ho' hy' hyo' hp' hyp')
    exact he.symm ▸ ho'
  by_contra hne
  obtain rfl : L = K := hl.eq_of_two hk hoL hLo ho hKo hne
  obtain ⟨A, hA, hoa, B, hB, hob, E, he, hke, hae, hbe⟩ := hpair
  obtain ⟨A', hA', hoa', C, hC, hoc, F, hf, hkf, haf, hcf⟩ := hpL
  obtain rfl : A' = A := same hS hA' hA hoa' hoa
  have hEq := plane_unique he hf hk (hS.1 _ hA) (fun h => hks (h.symm ▸ hA)) hke hae hkf haf
  exact hn _ hA hoa _ hB hob _ hC hoc ⟨E, he, hae, hbe, hEq.symm ▸ hcf⟩

end BinaryFano.PG3
