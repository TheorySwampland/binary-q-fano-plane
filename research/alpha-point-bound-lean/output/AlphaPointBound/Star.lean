import D5.S3.Geometry.FiniteGeometry.BinaryHyperplaneSections.SpanningFoci

/-!
# Four blocks containing further foci

In a six-dimensional binary section, consider a spanning cap of foci. At most four
of them lie on four or more blocks that also contain another point of the cap.

We use the alternating form from trureturing's `exists_focal_form`. The rank-four
case is eliminated by counting radical points on the blocks through one focus.
In rank six, the upstream spread parity and orthogonality results apply.
-/

open scoped Classical
open LinearMap (BilinForm)

namespace Kurz42.Section

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable (K : Section V) (hV : Module.finrank Binary V = 6)

include hV in
/-- The alternating form of a spanning focal set, transported from the top submodule.
This step of `SpanningFoci.exists_spanning_polarity` needs no size or rank bound. -/
private theorem star_polarity (hs : Submodule.span Binary (K.foci : Set V) = ⊤) :
    ∃ b : BilinForm Binary V, b.IsAlt ∧ K.FocalPolarity b := by
  obtain ⟨b, ha, hpol⟩ := K.exists_focal_form hV hs
  let e := LinearEquiv.ofTop (⊤ : Submodule Binary V) rfl
  refine ⟨BilinForm.congr e b, fun x => ha (e.symm x), ?_⟩
  intro F r hr
  ext x
  exact (hpol ⟨r, Submodule.mem_top⟩ F hr ⟨x, Submodule.mem_top⟩).symm

include hV in
/-- Foci have distinct rows. Five such rows already force rank at least four. -/
private theorem star_rank (hlarge : 5 ≤ K.foci.card)
    {b : BilinForm Binary V} (ha : b.IsAlt) (hp : K.FocalPolarity b) :
    dim b.ker = 2 ∨ b.Nondegenerate := by
  let f (p : K.foci) : b.range := ⟨b p, ⟨p, rfl⟩⟩
  have hf : Function.Injective f := by
    intro p q he
    obtain ⟨F, hF⟩ := K.mem_foci_iff.mp p.property
    obtain ⟨G, hG⟩ := K.mem_foci_iff.mp q.property
    have hrow : b p = b q := congrArg Subtype.val he
    have heq : F = G := by rw [hp hF, hp hG, hrow]
    exact Subtype.ext (K.focus_point_unique hV hF (heq.symm ▸ hG))
  let : Fintype b.range := Fintype.ofFinite _
  have hc := Fintype.card_le_of_injective f hf
  rw [Fintype.card_coe, Module.card_eq_pow_finrank (K := Binary), ZMod.card] at hc
  have hl : 3 ≤ dim b.range := by
    by_contra! hn
    have hu := Nat.pow_le_pow_right (n := 2) (by decide) (show dim b.range ≤ 2 by omega)
    change K.foci.card ≤ 2 ^ dim b.range at hc
    omega
  obtain ⟨n, hn⟩ := even_finrank_range_alternating ha
  have hr := b.finrank_range_add_finrank_ker
  change dim b.range + dim b.ker = Module.finrank Binary V at hr
  by_cases hk : dim b.ker = 2
  · exact Or.inl hk
  have hbot : b.ker = ⊥ := Submodule.finrank_eq_zero.mp (by omega : dim b.ker = 0)
  have hleft := LinearMap.separatingLeft_iff_ker_eq_bot.mpr hbot
  exact Or.inr ⟨hleft, fun x hx => hleft x (fun y => ha.eq_iff.mpr (hx y))⟩

include hV in
/-- In rank four every isotropic plane contains a nonzero radical vector. -/
private theorem star_meets_radical {b : BilinForm Binary V} (ha : b.IsAlt)
    (hk : dim b.ker = 2) {B : Submodule Binary V} (hd : dim B = 3)
    (hi : b.restrict B = 0) :
    ∃ x ∈ points b.ker, x ∈ B := by
  have hle : B ⊔ b.ker ≤ b.orthogonal B := by
    refine sup_le ?_ ?_
    · intro x hx y hy
      exact DFunLike.congr_fun (DFunLike.congr_fun hi ⟨y, hy⟩) ⟨x, hx⟩
    · rw [← b.orthogonal_top_eq_ker ha.isRefl]
      exact b.orthogonal_le le_top
  have hl : dim (B ⊔ b.ker) ≤ dim (b.orthogonal B) := Submodule.finrank_mono hle
  have hs := Submodule.finrank_sup_add_finrank_inf_eq B b.ker
  have ho := b.finrank_add_finrank_orthogonal' B
  change dim (B ⊔ b.ker) + dim (B ⊓ b.ker) = dim B + dim b.ker at hs
  change dim B + dim (b.orthogonal B) = Module.finrank Binary V + dim (B ⊓ b.ker) at ho
  have hpos : 0 < (points (B ⊓ b.ker)).card := by
    rw [card_points]
    have hpow := Nat.pow_le_pow_right (n := 2) (by decide)
      (show 1 ≤ dim (B ⊓ b.ker) by omega)
    omega
  obtain ⟨x, hx⟩ := Finset.card_pos.mp hpos
  obtain ⟨hne, hB, hker⟩ := mem_points.mp hx
  exact ⟨x, mem_points.mpr ⟨hne, hker⟩, hB⟩

include hV in
/-- Four isotropic blocks through a focus would need four different radical
points in rank four. There are only three. -/
private theorem star_nondegenerate (hlarge : 5 ≤ K.foci.card)
    {b : BilinForm Binary V} (ha : b.IsAlt) (hp : K.FocalPolarity b)
    {p : V} (hf : p ∈ K.foci) (D : Finset (Submodule Binary V))
    (hc : 4 ≤ D.card) (hD : ∀ B ∈ D, B ∈ K.blocks ∧ p ∈ B ∧ b.restrict B = 0) :
    b.Nondegenerate := by
  rcases K.star_rank hV hlarge ha hp with hk | hnd
  · obtain ⟨F, hF⟩ := K.mem_foci_iff.mp hf
    have hpker : p ∉ b.ker := by
      intro h
      have hd := hF.1
      rw [hp hF, LinearMap.mem_ker.mp h, LinearMap.ker_zero] at hd
      have ht : dim (⊤ : Submodule Binary V) = 6 := (finrank_top Binary V).trans hV
      omega
    have hex (B : D) : ∃ x ∈ points b.ker, x ∈ (B : Submodule Binary V) := by
      obtain ⟨hB, _, hi⟩ := hD _ B.property
      exact star_meets_radical hV ha hk (K.block_dim _ hB) hi
    let f (B : D) : points b.ker := ⟨(hex B).choose, (hex B).choose_spec.1⟩
    have hf : Function.Injective f := by
      intro B C he
      by_contra hne
      have hBC : B.val ≠ C.val := fun h => hne (Subtype.ext h)
      obtain ⟨hb, hpb, _⟩ := hD _ B.property
      obtain ⟨hc, hpc, _⟩ := hD _ C.property
      have hrB : (f B : V) ∈ B.val := (hex B).choose_spec.2
      have hrC : (f B : V) ∈ C.val := by rw [he]; exact (hex C).choose_spec.2
      obtain ⟨hr, hrk⟩ := mem_points.mp (f B).property
      have heq := eq_of_two_points_of_inf_dim_le_one (K.packing _ hb _ hc hBC)
        hr hF.2.1 hrB hrC hpb hpc
      exact hpker (heq ▸ hrk)
    have hu := Finset.card_le_card_of_injective hf
    rw [card_points, hk] at hu
    omega
  · exact hnd

include hV in
/-- Four shared blocks are isotropic. In full rank the fifth is forced by parity. -/
private theorem star_all_isotropic {b : BilinForm Binary V} (ha : b.IsAlt)
    (hp : K.FocalPolarity b) (hnd : b.Nondegenerate)
    {p : V} (hf : p ∈ K.foci) (D : Finset (Submodule Binary V))
    (hc : 4 ≤ D.card) (hD : ∀ B ∈ D, B ∈ K.blocks ∧ p ∈ B ∧ b.restrict B = 0) :
    p ∈ K.zeroFoci b := by
  obtain ⟨F, hF⟩ := K.mem_foci_iff.mp hf
  let N := K.nonIsotropicThrough b p
  have hdis : Disjoint D N := by
    apply Finset.disjoint_left.mpr
    intro B hB hN
    exact (Finset.mem_filter.mp (Finset.mem_filter.mp hN).1).2 (hD B hB).2.2
  have hsub : D ∪ N ⊆ K.blocks.filter (p ∈ ·) := by
    intro B hB
    rcases Finset.mem_union.mp hB with hB | hB
    · exact Finset.mem_filter.mpr ⟨(hD B hB).1, (hD B hB).2.1⟩
    · obtain ⟨hBk, hpB⟩ := Finset.mem_filter.mp hB
      exact Finset.mem_filter.mpr ⟨(Finset.mem_filter.mp hBk).1, hpB⟩
  have hle := Finset.card_le_card hsub
  rw [Finset.card_union_of_disjoint hdis, K.regular p hF.2.1] at hle
  obtain ⟨n, hn⟩ := K.even_nonIsotropicThrough hV ha hnd hp hF
  change N.card = n + n at hn
  refine Finset.mem_filter.mpr ⟨hf, ?_⟩
  intro B hB hpB
  by_contra hi
  have hpos : 0 < N.card := Finset.card_pos.mpr
    ⟨B, Finset.mem_filter.mpr ⟨Finset.mem_filter.mpr ⟨hB, hi⟩, hpB⟩⟩
  omega

/-- A cap in a binary subspace of dimension at most three and its translate
by one of its elements are disjoint subsets of a space of at most eight vectors. -/
private theorem star_cap_bound (S : Finset V) (p : V) (hp : p ∈ S)
    (hcap : ∀ x ∈ S, ∀ y ∈ S, x + y ∉ S)
    (W : Submodule Binary V) (hd : dim W ≤ 3) (hs : ∀ x ∈ S, x ∈ W) :
    S.card ≤ 4 := by
  let t (x : V) := p + x
  have hdis : Disjoint S (S.image t) := by
    apply Finset.disjoint_left.mpr
    intro x hx hy
    obtain ⟨y, hyS, rfl⟩ := Finset.mem_image.mp hy
    exact hcap p hp y hyS hx
  have hsub : S ∪ S.image t ⊆ insert 0 (points W) := by
    intro x hx
    have hxW : x ∈ W := by
      rcases Finset.mem_union.mp hx with h | h
      · exact hs x h
      · obtain ⟨y, hy, rfl⟩ := Finset.mem_image.mp h
        exact W.add_mem (hs p hp) (hs y hy)
    by_cases h : x = 0
    · exact Finset.mem_insert.mpr (Or.inl h)
    · exact Finset.mem_insert.mpr (Or.inr (mem_points.mpr ⟨h, hxW⟩))
  have hc := Finset.card_le_card hsub
  rw [Finset.card_union_of_disjoint hdis, Finset.card_image_of_injective S
    (show Function.Injective t from fun _ _ h => add_left_cancel h),
    Finset.card_insert_of_notMem (by simp), card_points] at hc
  have hpow := Nat.pow_le_pow_right (n := 2) (by decide) hd
  omega

include hV in
/-- In any spanning cap of foci at most four points are incident with at
least four blocks containing another point of the cap. -/
theorem star_card_le_four (A S : Finset V) (hA : A ⊆ K.foci)
    (hspan : Submodule.span Binary (A : Set V) = ⊤)
    (hcap : ∀ p ∈ A, ∀ q ∈ A, p + q ∉ A) (hS : S ⊆ A)
    (hstar : ∀ p ∈ S, 4 ≤ (K.blocks.filter fun B =>
      p ∈ B ∧ ∃ q ∈ A, q ≠ p ∧ q ∈ B).card) : S.card ≤ 4 := by
  by_contra! hbig
  have hlarge : 5 ≤ K.foci.card :=
    (show 5 ≤ S.card by omega).trans (Finset.card_le_card (hS.trans hA))
  have hs : Submodule.span Binary (K.foci : Set V) = ⊤ := by
    apply top_unique
    rw [← hspan]
    exact Submodule.span_mono (Finset.coe_subset.mpr hA)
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
  obtain ⟨p, hp⟩ := Finset.card_pos.mp (show 0 < S.card by omega)
  have hnd := K.star_nondegenerate hV hlarge ha hpol (hA (hS hp))
    (D p) (hstar p hp) (hD p hp)
  have hzero : S ⊆ K.zeroFoci b := fun x hx =>
    K.star_all_isotropic hV ha hpol hnd (hA (hS hx)) (D x) (hstar x hx) (hD x hx)
  have hd := K.dim_span_zero_foci_le_three hV ha hnd hpol
  have hle := star_cap_bound S p hp
    (fun x hx y hy h => hcap x (hS hx) y (hS hy) (hS h))
    _ hd (fun _ hx => Submodule.subset_span (hzero hx))
  omega

end Kurz42.Section
