import AlphaPointBound.Profile

/-!
# An 18-point bound for a cap of foci

Only the chosen set of foci must be a cap. Count the nonisotropic blocks
with a chosen focus as radical. Each such block contributes six incidences
outside the cap. A point supporting five such incidences would leave room
for only five chosen points inside its polar and twelve outside.
-/

open scoped Classical BigOperators
open LinearMap (BilinForm)
open BinaryFano

namespace Kurz42.Section

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable (K : Section V) (hV : Module.finrank Binary V = 6)
variable {A : Finset V} {b : BilinForm Binary V} {x : V} {B : Submodule Binary V}

/-- Nonisotropic blocks containing a point of the chosen focal set. -/
noncomputable def rootBlocks (A : Finset V) (b : BilinForm Binary V) :=
  (K.nonIsotropic b).filter (fun B => ∃ q ∈ A, q ∈ B)

theorem mem_rootBlocks :
    B ∈ K.rootBlocks A b ↔ B ∈ K.nonIsotropic b ∧ ∃ q ∈ A, q ∈ B :=
  Finset.mem_filter

theorem mem_zeroFoci_iff :
    x ∈ K.zeroFoci b ↔ x ∈ K.foci ∧ ∀ B ∈ K.blocks, x ∈ B → b.restrict B = 0 := by
  -- The upstream definition used a bounded-quantifier decision procedure.
  -- Extra finite-type instances here need not choose the same procedure.
  have aux (P : V → Prop) (d : DecidablePred P) :
      x ∈ @Finset.filter V P d K.foci ↔ x ∈ K.foci ∧ P x :=
    @Finset.mem_filter V P d K.foci x
  unfold zeroFoci
  exact aux _ _

theorem foci_are_points (hA : A ⊆ K.foci) : A ⊆ points ⊤ :=
  hA.trans (K.foci_subset_points_span.trans (points_mono le_top))

include hV in
/-- A binary cap of size at least seventeen spans a six-space. -/
theorem cap_polarity (hA : A ⊆ K.foci) (hcap : Cap A) (hm : 17 ≤ A.card) :
    ∃ b : BilinForm Binary V, b.IsAlt ∧ b.Nondegenerate ∧ K.FocalPolarity b := by
  apply K.exists_spanning_polarity hV _ (hm.trans (Finset.card_le_card hA))
  by_contra h
  let T := Submodule.span Binary (K.foci : Set V)
  have hlt : dim T < dim (⊤ : Submodule Binary V) :=
    Submodule.finrank_lt_finrank_of_lt (lt_of_le_of_ne le_top h)
  have ht : dim (⊤ : Submodule Binary V) = 6 := (finrank_top Binary V).trans hV
  obtain ⟨p, hp⟩ := Finset.card_pos.mp (show 0 < A.card by omega)
  have hu := hcap.twice (F := T) hp (fun _ hx => Submodule.subset_span (hA hx))
  have := Nat.pow_le_pow_right (n := 2) (by decide) (show dim T ≤ 5 by omega)
  omega

include hV in
/-- At most four chosen foci have a full isotropic star. -/
theorem full_cap_le_four (hcap : Cap A)
    (ha : b.IsAlt) (hnd : b.Nondegenerate) (hp : K.FocalPolarity b) :
    (A ∩ K.zeroFoci b).card ≤ 4 := by
  by_contra! hbig
  let T := A ∩ K.zeroFoci b
  have ht : Cap T := fun p hp q hq h => hcap p (Finset.mem_inter.mp hp).1
    q (Finset.mem_inter.mp hq).1 (Finset.mem_inter.mp h).1
  obtain ⟨p, hpt⟩ := Finset.card_pos.mp (show 0 < T.card from Nat.zero_lt_of_lt hbig)
  have hu := ht.twice (F := Submodule.span Binary (K.zeroFoci b : Set V)) hpt
    (fun _ hx => Submodule.subset_span (Finset.mem_inter.mp hx).2)
  have := Nat.pow_le_pow_right (n := 2) (by decide) (K.dim_span_zero_foci_le_three hV ha hnd hp)
  change 4 < T.card at hbig
  omega

include hV in
/-- Polar membership of a nonzero vector means sharing a block with the focus. -/
theorem focal_pairing (hp : K.FocalPolarity b) {p : V} (hf : p ∈ K.foci) (hx : x ≠ 0) :
    b p x = 0 ↔ ∃ B ∈ K.blocks, p ∈ B ∧ x ∈ B := by
  obtain ⟨F, hF⟩ := K.mem_foci_iff.mp hf
  rw [← LinearMap.mem_ker, ← hp hF]
  exact K.mem_focus_iff_common_block hV hF hx

include hV in
/-- The polar of a point other than the radical cuts the block properly. -/
theorem rootBlock_cut (hA : A ⊆ K.foci) (ha : b.IsAlt) (hp : K.FocalPolarity b)
    (hx : x ≠ 0) (hxa : x ∉ A) (hB : B ∈ K.rootBlocks A b) (hxb : x ∈ B) :
    ¬ B ≤ (b x).ker := by
  intro hle
  obtain ⟨hb, q, hq, hqb⟩ := (K.mem_rootBlocks).mp hB
  obtain ⟨hbk, hni⟩ := Finset.mem_filter.mp hb
  obtain ⟨F, hf⟩ := K.mem_foci_iff.mp (hA hq)
  have hqb' : B ∈ K.blocks.filter (q ∈ ·) := Finset.mem_filter.mpr ⟨hbk, hqb⟩
  rw [K.focus_blocks_inner hV hf] at hqb'
  have hqle : B ≤ (b q).ker := (K.mem_inner.mp hqb').2.trans_eq (hp hf)
  let : Fintype B := Fintype.ofFinite B
  let R := (b.restrict B).ker
  have hd : dim R ≤ 1 :=
    dim_restrict_ker_le_one_of_not_alt_zero b ha B (K.block_dim B hbk) hni
  have hr : (points R).card ≤ 1 := by
    rw [card_points]
    have := Nat.pow_le_pow_right (n := 2) (by decide) hd
    omega
  have hxR : (⟨x, hxb⟩ : B) ∈ points R := mem_points.mpr
    ⟨fun he => hx (congrArg Subtype.val he),
      LinearMap.mem_ker.mpr (LinearMap.ext fun y => hle y.property)⟩
  have hqR : (⟨q, hqb⟩ : B) ∈ points R := mem_points.mpr
    ⟨fun he => hf.2.1 (congrArg Subtype.val he),
      LinearMap.mem_ker.mpr (LinearMap.ext fun y => hqle y.property)⟩
  have he : x = q := congrArg Subtype.val (Finset.card_le_one.mp hr _ hxR _ hqR)
  exact hxa (he.symm ▸ hq)

omit [Fintype V] in
/-- The two orders of point-block incidence summation. -/
theorem block_degree_sum (X : Finset V) (D : Finset (Submodule Binary V)) :
    ∑ x ∈ X, (D.filter (x ∈ ·)).card = ∑ B ∈ D, (X.filter (· ∈ B)).card := by
  simp_rw [Finset.card_eq_sum_ones, Finset.sum_filter]
  exact Finset.sum_comm

include hV in
/-- Each chosen focus outside the full-star set accounts for at least two
different blocks. A nonisotropic block cannot serve two foci. -/
theorem rootBlocks_lower (hA : A ⊆ K.foci) (ha : b.IsAlt)
    (hnd : b.Nondegenerate) (hp : K.FocalPolarity b) :
    2 * (A.card - (A ∩ K.zeroFoci b).card) ≤ (K.rootBlocks A b).card := by
  let Z := A \ K.zeroFoci b
  let R := K.rootBlocks A b
  have hl (p : V) (hz : p ∈ Z) : 2 ≤ (R.filter (p ∈ ·)).card := by
    obtain ⟨hx, hno⟩ := Finset.mem_sdiff.mp hz
    obtain ⟨F, hf⟩ := K.mem_foci_iff.mp (hA hx)
    obtain ⟨n, hn⟩ := K.even_nonIsotropicThrough hV ha hnd hp hf
    have hpos : 0 < (K.nonIsotropicThrough b p).card := by
      by_contra! he
      apply hno
      refine K.mem_zeroFoci_iff.mpr ⟨hA hx, ?_⟩
      intro B hB hpb
      by_contra hi
      exact (Finset.card_pos.mpr ⟨B, Finset.mem_filter.mpr
        ⟨Finset.mem_filter.mpr ⟨hB, hi⟩, hpb⟩⟩).not_ge he
    have hsub : K.nonIsotropicThrough b p ⊆ R.filter (p ∈ ·) := by
      intro B hB
      obtain ⟨hb, hpb⟩ := Finset.mem_filter.mp hB
      exact Finset.mem_filter.mpr ⟨K.mem_rootBlocks.mpr ⟨hb, p, hx, hpb⟩, hpb⟩
    exact le_trans (by omega) (Finset.card_le_card hsub)
  have hu (B : Submodule Binary V) (hb : B ∈ R) : (Z.filter (· ∈ B)).card ≤ 1 := by
    have hsub : Z ⊆ K.foci := Finset.sdiff_subset.trans hA
    exact (Finset.card_le_card (Finset.filter_subset_filter _ hsub)).trans
      (K.card_foci_in_nonIsotropic_le_one hV ha hp (K.mem_rootBlocks.mp hb).1)
  have hsum := (Finset.sum_le_sum hl).trans
    ((block_degree_sum Z R).trans_le (Finset.sum_le_sum hu))
  rw [Finset.sum_const, smul_eq_mul, Finset.sum_const, smul_eq_mul, mul_one] at hsum
  change (A \ K.zeroFoci b).card * 2 ≤ (K.rootBlocks A b).card at hsum
  rw [Finset.card_sdiff, Finset.inter_comm, Nat.mul_comm] at hsum
  exact hsum

include hV in
/-- Each of these blocks contains six points outside the chosen set. -/
theorem rootBlocks_external (hA : A ⊆ K.foci) (ha : b.IsAlt) (hp : K.FocalPolarity b) :
    ∑ x ∈ points ⊤ \ A, ((K.rootBlocks A b).filter (x ∈ ·)).card =
      (K.rootBlocks A b).card * 6 := by
  rw [block_degree_sum]
  apply Finset.sum_const_nat
  intro B hB
  obtain ⟨hb, q, hq, hqb⟩ := K.mem_rootBlocks.mp hB
  have hm : (points ⊤ \ A).filter (· ∈ B) = points B \ (A.filter (· ∈ B)) := by
    ext x
    simp only [Finset.mem_filter, Finset.mem_sdiff, mem_points, Submodule.mem_top, and_true]
    tauto
  have hs : A.filter (· ∈ B) ⊆ points B := by
    intro x hx
    obtain ⟨hxa, hxb⟩ := Finset.mem_filter.mp hx
    exact mem_points.mpr ⟨(mem_points.mp (K.foci_are_points hA hxa)).1, hxb⟩
  have hl : 0 < (A.filter (· ∈ B)).card :=
    Finset.card_pos.mpr ⟨q, Finset.mem_filter.mpr ⟨hq, hqb⟩⟩
  have hu : (A.filter (· ∈ B)).card ≤ 1 :=
    (Finset.card_le_card (Finset.filter_subset_filter _ hA)).trans
      (K.card_foci_in_nonIsotropic_le_one hV ha hp hb)
  rw [hm, Finset.card_sdiff_of_subset hs, card_points, K.block_dim B (Finset.mem_filter.mp hb).1]
  omega

include hV in
/-- At a point outside the cap, five incident blocks of the indicated kind
force at most five chosen foci on the polar and twelve outside it. -/
theorem five_rootBlocks (hA : A ⊆ K.foci) (ha : b.IsAlt)
    (hnd : b.Nondegenerate) (hp : K.FocalPolarity b)
    (hx : x ∈ points ⊤ \ A) (hfive : 5 ≤ ((K.rootBlocks A b).filter (x ∈ ·)).card) :
    (A ∩ points (b x).ker).card ≤ 5 ∧ (A \ points (b x).ker).card ≤ 12 := by
  let P := (b x).ker
  let D := K.blocks.filter (x ∈ ·)
  obtain ⟨hxt, hxa⟩ := Finset.mem_sdiff.mp hx
  have hx0 := (mem_points.mp hxt).1
  have hxP : x ∈ points P := mem_points.mpr ⟨hx0, ha x⟩
  have hreg : D.card = 5 := K.regular x hx0
  have hPx : b x ≠ 0 := by
    intro he
    apply hx0
    exact hnd.1 x (by simp [he])
  have hdim : dim P = 5 := by
    have he : dim P + 1 = Module.finrank Binary V :=
      Module.Dual.finrank_ker_add_one_of_ne_zero hPx
    omega
  have hsub : (K.rootBlocks A b).filter (x ∈ ·) ⊆ D := by
    intro B hB
    obtain ⟨hB, hxb⟩ := Finset.mem_filter.mp hB
    exact Finset.mem_filter.mpr
      ⟨(Finset.mem_filter.mp (K.mem_rootBlocks.mp hB).1).1, hxb⟩
  have heq := Finset.eq_of_subset_of_card_le hsub (hreg.trans_le hfive)
  have hall {B : Submodule Binary V} (hB : B ∈ D) : B ∈ K.rootBlocks A b :=
    (Finset.mem_filter.mp (heq.symm ▸ hB)).1
  have hpair (q : V) (hq : q ∈ A) :
      q ∈ P ↔ ∃ B ∈ K.blocks, q ∈ B ∧ x ∈ B :=
    ha.eq_iff.trans (K.focal_pairing hV hp (hA hq) hx0)
  constructor
  · have hin : A ∩ points P ⊆ D.biUnion (fun B => K.foci.filter (· ∈ B)) := by
      intro q hq
      obtain ⟨hqa, hqp⟩ := Finset.mem_inter.mp hq
      obtain ⟨B, hb, hqb, hxb⟩ := (hpair q hqa).mp (mem_points.mp hqp).2
      exact Finset.mem_biUnion.mpr ⟨B, Finset.mem_filter.mpr ⟨hb, hxb⟩,
        Finset.mem_filter.mpr ⟨hA hqa, hqb⟩⟩
    have hu := (Finset.card_le_card hin).trans Finset.card_biUnion_le
    have hl := hu.trans (Finset.sum_le_sum fun B hB =>
      K.card_foci_in_nonIsotropic_le_one hV ha hp (K.mem_rootBlocks.mp (hall hB)).1)
    rw [Finset.sum_const, smul_eq_mul, mul_one, hreg] at hl
    exact hl
  · let U := D.biUnion (fun B => points B \ points P)
    have hdis : (D : Set (Submodule Binary V)).PairwiseDisjoint
        (fun B => points B \ points P) := by
      intro B hb C hc hne
      obtain ⟨hb, hxb⟩ := Finset.mem_filter.mp hb
      obtain ⟨hc, hxc⟩ := Finset.mem_filter.mp hc
      apply Finset.disjoint_left.mpr
      intro y hyB hyC
      obtain ⟨hyb, hn⟩ := Finset.mem_sdiff.mp hyB
      obtain ⟨hy0, hyb⟩ := mem_points.mp hyb
      have hyc := (mem_points.mp (Finset.mem_sdiff.mp hyC).1).2
      have e := eq_of_two_points_of_inf_dim_le_one (K.packing _ hb _ hc hne)
        hy0 hx0 hyb hyc hxb hxc
      exact hn (e.symm ▸ hxP)
    have hcount (B : Submodule Binary V) (hB : B ∈ D) : (points B \ points P).card = 4 := by
      obtain ⟨hb, hxb⟩ := Finset.mem_filter.mp hB
      have hn := K.rootBlock_cut hV hA ha hp hx0 hxa (hall hB) hxb
      rw [Finset.card_sdiff, ← points_inf, inf_comm P B, card_points, card_points,
        K.block_dim B hb, K.inf_dim_outer hV hdim (K.mem_outer.mpr ⟨hb, hn⟩)]
      decide
    have hu : U.card = 20 := by
      unfold U
      rw [Finset.card_biUnion hdis, Finset.sum_const_nat hcount, hreg]
    have hd : Disjoint U (A \ points P) := by
      apply Finset.disjoint_left.mpr
      intro q hq hqa
      obtain ⟨B, hb, hqb⟩ := Finset.mem_biUnion.mp hq
      obtain ⟨hbk, hxb⟩ := Finset.mem_filter.mp hb
      obtain ⟨hqa, hn⟩ := Finset.mem_sdiff.mp hqa
      have hqP := (hpair q hqa).mpr ⟨B, hbk, (mem_points.mp (Finset.mem_sdiff.mp hqb).1).2, hxb⟩
      exact hn (mem_points.mpr ⟨(mem_points.mp (K.foci_are_points hA hqa)).1, hqP⟩)
    have hsub' : U ∪ (A \ points P) ⊆ outside P := by
      intro q hq
      rcases Finset.mem_union.mp hq with hu | hu
      · obtain ⟨B, _, hB⟩ := Finset.mem_biUnion.mp hu
        obtain ⟨hb, hn⟩ := Finset.mem_sdiff.mp hB
        exact Finset.mem_sdiff.mpr ⟨points_mono le_top hb, hn⟩
      · obtain ⟨hqa, hn⟩ := Finset.mem_sdiff.mp hu
        exact Finset.mem_sdiff.mpr ⟨K.foci_are_points hA hqa, hn⟩
    have htotal := Finset.card_le_card hsub'
    rw [Finset.card_union_of_disjoint hd, card_outside hV hdim, hu] at htotal
    change (A \ points P).card ≤ 12
    omega

include hV in
theorem rootBlocks_degree_le_four (hA : A ⊆ K.foci) (ha : b.IsAlt)
    (hnd : b.Nondegenerate) (hp : K.FocalPolarity b) (hm : 18 ≤ A.card)
    (hx : x ∈ points ⊤ \ A) :
    ((K.rootBlocks A b).filter (x ∈ ·)).card ≤ 4 := by
  by_contra! hn
  obtain ⟨hi, ho⟩ := K.five_rootBlocks hV hA ha hnd hp hx hn
  have he := Finset.card_inter_add_card_sdiff A (points (b x).ker)
  omega

include hV in
/-- An incidence inequality, retaining the dependence on the number of
chosen foci with full isotropic stars. -/
theorem cap_root_budget (hA : A ⊆ K.foci) (ha : b.IsAlt)
    (hnd : b.Nondegenerate) (hp : K.FocalPolarity b) (hm : 18 ≤ A.card) :
    12 * (A.card - (A ∩ K.zeroFoci b).card) ≤ 4 * (63 - A.card) := by
  have hu := Finset.sum_le_sum (s := points ⊤ \ A) (fun _ hx =>
    K.rootBlocks_degree_le_four hV hA ha hnd hp hm hx)
  rw [K.rootBlocks_external hV hA ha hp, Finset.sum_const, smul_eq_mul,
    Finset.card_sdiff_of_subset (K.foci_are_points hA), card_points,
    show dim (⊤ : Submodule Binary V) = 6 from (finrank_top Binary V).trans hV] at hu
  have hl := K.rootBlocks_lower hV hA ha hnd hp
  have htop := Finset.card_le_card (K.foci_are_points hA)
  rw [card_points, show dim (⊤ : Submodule Binary V) = 6 from (finrank_top Binary V).trans hV]
    at htop
  omega

include hV in
/-- Every cap contained in the focal set of an abstract binary section has
at most 18 points. No hypothesis on the remaining foci is used. -/
theorem cap_foci_le_18 (A : Finset V) (hA : A ⊆ K.foci) (hcap : Cap A) :
    A.card ≤ 18 := by
  by_contra! hn
  obtain ⟨b, ha, hnd, hp⟩ := K.cap_polarity hV hA hcap (by omega)
  have hu := K.full_cap_le_four hV hcap ha hnd hp
  have hl := K.cap_root_budget hV hA ha hnd hp (by omega)
  omega

end Kurz42.Section

namespace BinaryFano

open Kurz42

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {D : Finset (Submodule Binary V)} {X : Finset V} {H : Submodule Binary V}

/-- Restrict the cap of chosen α points to a hyperplane of a genuine design. -/
theorem Design.cap_slice_le_18 (hD : Design D) (hX : X ⊆ alphas D)
    (hcap : Cap X) (hH : dim H = 6) : (X.filter (· ∈ H)).card ≤ 18 := by
  rw [← card_slice]
  apply (hD.toSection H hH).cap_foci_le_18 hH _ (hD.slice_focal hX hH)
  intro p hp q hq h
  exact hcap _ (mem_slice.mp hp) _ (mem_slice.mp hq) (mem_slice.mp h)

end BinaryFano
