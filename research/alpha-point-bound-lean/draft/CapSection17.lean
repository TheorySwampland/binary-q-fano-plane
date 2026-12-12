import AlphaPointBound.CapSectionPair

/-!
# Draft on excluding eighteen chosen foci in a cap

This auxiliary file has not been rechecked since its last edit.
The formal library does not import it.

At equality the selected full stars have three or four centers. Their
common polar has dimension three. Outside it there are at most two
orthogonal centers. On it, a four-point cap pairs up under translation
by any outside-cap vector of the common polar. This saves enough ordered
pairs in the incidence count to exclude equality.
-/

open scoped Classical BigOperators
open LinearMap (BilinForm)
open BinaryFano

namespace Kurz42.Section

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {A S : Finset V} {b : BilinForm Binary V} {p x : V}
variable {E J : Submodule Binary V}

/-- The four points of a binary cap in a three-space form a coset. -/
theorem four_cap_add (hcap : Cap S) (hs : S.card = 4) (he : dim E = 3)
    (hse : ∀ y ∈ S, y ∈ E) (hp : p ∈ S) (hx : x ∈ E) (hn : x ∉ S) : p + x ∈ S := by
  let T := S.image (p + ·)
  have hd : Disjoint S T := by
    apply Finset.disjoint_left.mpr
    intro y hy hyT
    obtain ⟨z, hz, rfl⟩ := Finset.mem_image.mp hyT
    exact hcap p hp z hz hy
  have hc : T.card = S.card := Finset.card_image_of_injective S
    (show Function.Injective (p + ·) from fun _ _ h => add_left_cancel h)
  have hu : S ∪ T = insert 0 (points E) := by
    apply Finset.eq_of_subset_of_card_le
    · intro y hy
      by_cases h : y = 0
      · exact Finset.mem_insert.mpr (.inl h)
      refine Finset.mem_insert.mpr (.inr (mem_points.mpr ⟨h, ?_⟩))
      rcases Finset.mem_union.mp hy with hyS | hyT
      · exact hse y hyS
      · obtain ⟨z, hz, rfl⟩ := Finset.mem_image.mp hyT
        exact E.add_mem (hse p hp) (hse z hz)
    · rw [Finset.card_union_of_disjoint hd, hc, hs, Finset.card_insert_of_notMem (by simp),
        card_points, he]
      decide
  have hxm : x ∈ S ∪ T := by
    rw [hu]
    by_cases h : x = 0
    · exact Finset.mem_insert.mpr (.inl h)
    · exact Finset.mem_insert.mpr (.inr (mem_points.mpr ⟨h, hx⟩))
  obtain ⟨q, hq, rfl⟩ := Finset.mem_image.mp ((Finset.mem_union.mp hxm).resolve_left hn)
  rw [← add_assoc, binary_add_self, zero_add]
  exact hq

variable (K : Section V) (hV : Module.finrank Binary V = 6)

include hV in
/-- Three independent centers give a three-dimensional common polar.
Every full-star center belongs to it by pairwise orthogonality. -/
theorem center_space (hcap : Cap S) (hS : 3 ≤ S.card) (hz : S ⊆ K.zeroFoci b)
    (ha : b.IsAlt) (hnd : b.Nondegenerate) (hp : K.FocalPolarity b) :
    ∃ J : Submodule Binary V, dim J = 3 ∧ dim (b.orthogonal J) = 3 ∧
      (∀ p ∈ S, p ∈ J) ∧ ∀ p ∈ S, p ∈ b.orthogonal J := by
  let J := Submodule.span Binary (S : Set V)
  have hj (p : V) (h : p ∈ S) : p ∈ J := Submodule.subset_span h
  have hd : dim J = 3 := by
    have hlo := hcap.twice (F := J) (Finset.card_pos.mp (show 0 < S.card by omega)).choose_spec hj
    have hhi : dim J ≤ 3 := (Submodule.finrank_mono
      (Submodule.span_mono (Finset.coe_subset.mpr hz))).trans
        (K.dim_span_zero_foci_le_three hV ha hnd hp)
    by_contra hn
    have := Nat.pow_le_pow_right (n := 2) (by decide) (show dim J ≤ 2 by omega)
    omega
  refine ⟨J, hd, ?_, hj, ?_⟩
  · change Module.finrank Binary (b.orthogonal J) = 3
    rw [b.finrank_orthogonal hnd, hV, show Module.finrank Binary J = 3 from hd]
  · intro p hps x hx
    have hker : J ≤ (b p).ker := Submodule.span_le.mpr (fun y hy =>
      K.zero_foci_orthogonal hV ha hnd hp p (hz hps) y (hz hy))
    exact ha.eq_iff.mp (LinearMap.mem_ker.mp (hker hx))

/-- A point outside the common polar sees at most one unordered pair. -/
theorem separatePairs_outside (hcap : Cap S) (ha : b.IsAlt)
    (hj : dim J = 3) (hs : ∀ p ∈ S, p ∈ J) (hx : x ∉ b.orthogonal J) :
    (K.separatePairs S b x).card ≤ 2 := by
  let T := S.filter fun p => b p x = 0
  have ht : T.card ≤ 2 := by
    by_contra! hbig
    have hsub : T ⊆ S := Finset.filter_subset _ _
    have hc : Cap T := fun p hp q hq h => hcap p (hsub hp) q (hsub hq) (hsub h)
    obtain ⟨y, hy⟩ := Finset.card_pos.mp (show 0 < T.card by omega)
    have hle := hc.twice (F := J ⊓ (b x).ker) hy (fun p hp =>
      ⟨hs p (hsub hp), ha.eq_iff.mp (Finset.mem_filter.mp hp).2⟩)
    have hn : ¬ J ≤ (b x).ker := fun h => hx (fun p hJ =>
      ha.eq_iff.mp (LinearMap.mem_ker.mp (h hJ)))
    have hd : dim (J ⊓ (b x).ker) < dim J :=
      Submodule.finrank_lt_finrank_of_lt (inf_lt_left.mpr hn)
    have := Nat.pow_le_pow_right (n := 2) (by decide) (show dim (J ⊓ (b x).ker) ≤ 2 by omega)
    omega
  have hsub : K.separatePairs S b x ⊆ T.offDiag := by
    rintro ⟨p, q⟩ h
    obtain ⟨hS, hp, hq, _⟩ := K.mem_separatePairs.mp h
    obtain ⟨hps, hqs, hn⟩ := Finset.mem_offDiag.mp hS
    exact Finset.mem_offDiag.mpr ⟨Finset.mem_filter.mpr ⟨hps, hp⟩,
      Finset.mem_filter.mpr ⟨hqs, hq⟩, hn⟩
  apply (Finset.card_le_card hsub).trans
  rw [Finset.offDiag_card]
  interval_cases T.card <;> decide

include hV in
/-- At a point of the common polar, four centers give at most eight ordered
pairs. In fact, each center and its translate are on one block with the point. -/
theorem separatePairs_inside (hcap : Cap S) (hz : S ⊆ K.zeroFoci b)
    (h₃ : 3 ≤ S.card) (h₄ : S.card ≤ 4) (hp : K.FocalPolarity b)
    (he : dim E = 3) (hs : ∀ p ∈ S, p ∈ E) (hx : x ∈ E) (hx0 : x ≠ 0) (hxs : x ∉ S) :
    (K.separatePairs S b x).card ≤ 2 * S.card := by
  by_cases h : S.card = 4
  · let U := S.image fun p => (p, p + x)
    have hc : U.card = S.card := Finset.card_image_of_injective S
      (show Function.Injective (fun p : V => (p, p + x)) from fun _ _ he => congrArg Prod.fst he)
    have hu : U ⊆ S.offDiag := by
      intro t ht
      obtain ⟨p, hps, rfl⟩ := Finset.mem_image.mp ht
      exact Finset.mem_offDiag.mpr ⟨hps, four_cap_add hcap h he hs hps hx hxs,
        fun e => hx0 (add_left_cancel (e.symm.trans (add_zero p).symm))⟩
    have hsub : K.separatePairs S b x ⊆ S.offDiag \ U := by
      intro t ht
      refine Finset.mem_sdiff.mpr ⟨(Finset.mem_filter.mp ht).1, ?_⟩
      intro ht'
      obtain ⟨p, hps, rfl⟩ := Finset.mem_image.mp ht'
      obtain ⟨_, hpx, _, hn⟩ := K.mem_separatePairs.mp ht
      obtain ⟨B, hb, hpb, hxb⟩ := (K.focal_pairing hV hp (K.mem_zeroFoci_iff.mp
        (hz hps)).1 hx0).mp hpx
      exact hn ⟨B, hb, hpb, B.add_mem hpb hxb, hxb⟩
    apply (Finset.card_le_card hsub).trans
    rw [Finset.card_sdiff_of_subset hu, hc, Finset.offDiag_card, h]
  · have h3 : S.card = 3 := by omega
    have hsub : K.separatePairs S b x ⊆ S.offDiag := Finset.filter_subset _ _
    apply (Finset.card_le_card hsub).trans
    rw [Finset.offDiag_card, h3]

include hV in
/-- Count the ordered pairs and the six outside incidences of each chosen
nonisotropic root block together. -/
theorem separatePairs_budget (hA : A ⊆ K.foci) (hcap : Cap A)
    (ha : b.IsAlt) (hnd : b.Nondegenerate) (hp : K.FocalPolarity b)
    (hm : 18 ≤ A.card) (hs : S ⊆ A) (hz : S ⊆ K.zeroFoci b)
    (h₃ : 3 ≤ S.card) (h₄ : S.card ≤ 4) :
    (S.card * S.card - S.card) * 4 + 12 * (K.rootBlocks A b).card ≤
      8 * (63 - A.card) + (7 - S.card) * (2 * S.card - 2) := by
  have hcapS : Cap S := fun p h q h' hh => hcap p (hs h) q (hs h') (hs hh)
  obtain ⟨J, hj, he, hsJ, hsE⟩ := K.center_space hV hcapS h₃ hz ha hnd hp
  let E := b.orthogonal J
  let O := points (⊤ : Submodule Binary V) \ A
  let R (x : V) := ((K.rootBlocks A b).filter (x ∈ ·)).card
  let P (x : V) := (K.separatePairs S b x).card
  have hmE : (O.filter (· ∈ E)).card ≤ 7 - S.card := by
    have hsub : O.filter (· ∈ E) ⊆ points E \ S := by
      intro x hx
      obtain ⟨hxo, hxe⟩ := Finset.mem_filter.mp hx
      obtain ⟨hxt, hxa⟩ := Finset.mem_sdiff.mp hxo
      exact Finset.mem_sdiff.mpr ⟨mem_points.mpr ⟨(mem_points.mp hxt).1, hxe⟩,
        fun h => hxa (hs h)⟩
    have hsP : S ⊆ points E := fun p hps => mem_points.mpr
      ⟨(mem_points.mp (K.foci_are_points hA (hs hps))).1, hsE p hps⟩
    have hc := Finset.card_le_card hsub
    change dim E = 3 at he
    rw [Finset.card_sdiff_of_subset hsP, card_points, he] at hc
    exact hc
  have hlocal (x : V) (hx : x ∈ O) :
      P x + 2 * R x ≤ 8 + if x ∈ E then 2 * S.card - 2 else 0 := by
    have hr : R x ≤ 4 := K.rootBlocks_degree_le_four hV hA ha hnd hp hm hx
    by_cases hne : 0 < P x
    · obtain ⟨hxt, hxa⟩ := Finset.mem_sdiff.mp hx
      have hx0 := (mem_points.mp hxt).1
      have hr' : R x ≤ 3 := K.degree_of_separatePair hV hz hp hx0 (Finset.card_pos.mp hne)
      by_cases hxE : x ∈ E
      · have hu : P x ≤ 2 * S.card := K.separatePairs_inside hV hcapS hz h₃ h₄ hp he hsE
          hxE hx0 (fun h => hxa (hs h))
        rw [ite_eq_left hxE]
        omega
      · have hu : P x ≤ 2 := K.separatePairs_outside hcapS ha hj hsJ hxE
        rw [ite_eq_right hxE]
        omega
    · omega
  have hu := Finset.sum_le_sum hlocal
  have hsum : ∑ x ∈ O, R x = (K.rootBlocks A b).card * 6 :=
    K.rootBlocks_external hV hA ha hp
  have hlo : (S.card * S.card - S.card) * 4 ≤ ∑ x ∈ O, P x :=
    K.sum_separatePairs_lower hV hcap hs hz ha hnd hp
  have ho : O.card = 63 - A.card := by
    unfold O
    rw [Finset.card_sdiff_of_subset (K.foci_are_points hA), card_points,
      show dim (⊤ : Submodule Binary V) = 6 from (finrank_top Binary V).trans hV]
    rfl
  rw [Finset.sum_add_distrib, ← Finset.mul_sum, hsum, Finset.sum_add_distrib,
    ← Finset.sum_filter, Finset.sum_const, smul_eq_mul, Finset.sum_const, smul_eq_mul, ho] at hu
  have htail := Nat.mul_le_mul_right (2 * S.card - 2) hmE
  omega

include hV in
/-- A cap of foci in an abstract six-dimensional section has at most 17 points. -/
theorem cap_foci_le_17 (A : Finset V) (hA : A ⊆ K.foci) (hcap : Cap A) :
    A.card ≤ 17 := by
  by_contra! hbig
  obtain ⟨b, ha, hnd, hp⟩ := K.cap_polarity hV hA hcap (by omega)
  let S := A ∩ K.zeroFoci b
  have h₄ : S.card ≤ 4 := K.full_cap_le_four hV hcap ha hnd hp
  have hroot : 2 * (A.card - S.card) ≤ (K.rootBlocks A b).card :=
    K.rootBlocks_lower hV hA ha hnd hp
  have h₃ : 3 ≤ S.card := by
    have hl : 12 * (A.card - S.card) ≤ 4 * (63 - A.card) :=
      K.cap_root_budget hV hA ha hnd hp hbig
    omega
  have hu := K.separatePairs_budget hV hA hcap ha hnd hp hbig
    (show S ⊆ A from Finset.inter_subset_left) Finset.inter_subset_right h₃ h₄
  rcases (show S.card = 3 ∨ S.card = 4 by omega) with he | he <;> rw [he] at hu <;> omega

end Kurz42.Section

namespace BinaryFano

open Kurz42

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {D : Finset (Submodule Binary V)} {X : Finset V} {H : Submodule Binary V}

theorem Design.cap_slice_le_17 (hD : Design D) (hX : X ⊆ alphas D)
    (hcap : Cap X) (hH : dim H = 6) : (X.filter (· ∈ H)).card ≤ 17 := by
  rw [← card_slice]
  apply (hD.toSection H hH).cap_foci_le_17 hH _ (hD.slice_focal hX hH)
  intro p hp q hq h
  exact hcap _ (mem_slice.mp hp) _ (mem_slice.mp hq) (mem_slice.mp h)

end BinaryFano
