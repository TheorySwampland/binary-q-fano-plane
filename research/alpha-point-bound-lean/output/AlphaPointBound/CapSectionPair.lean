import AlphaPointBound.CapSection
import Mathlib.Data.Finset.Prod

/-!
# Ordered pairs of centers seen on different blocks

Two full isotropic stars have orthogonal centers. Their polar hyperplanes
meet in at least fifteen points. Removing the common block leaves at least
eight points, of which at least four are outside the chosen cap.

Conversely each such incidence at an outside point uses two distinct
isotropic blocks there. Count these incidences at all outside points.
-/

open scoped Classical BigOperators
open LinearMap (BilinForm)
open BinaryFano

namespace Kurz42.Section

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable (K : Section V) (hV : Module.finrank Binary V = 6)
variable {A S : Finset V} {b : BilinForm Binary V} {p q x : V}

/-- Ordered pairs of distinct centers whose polars contain `x`, but which
do not lie in a single block together with `x`. -/
noncomputable def separatePairs (S : Finset V) (b : BilinForm Binary V) (x : V) :=
  S.offDiag.filter fun u => b u.1 x = 0 ∧ b u.2 x = 0 ∧
    ¬∃ B ∈ K.blocks, u.1 ∈ B ∧ u.2 ∈ B ∧ x ∈ B

theorem mem_separatePairs :
    (p, q) ∈ K.separatePairs S b x ↔ (p, q) ∈ S.offDiag ∧ b p x = 0 ∧ b q x = 0 ∧
      ¬∃ B ∈ K.blocks, p ∈ B ∧ q ∈ B ∧ x ∈ B :=
  Finset.mem_filter

include hV in
theorem polar_dim_five (hnd : b.Nondegenerate) (hx : x ≠ 0) : dim (b x).ker = 5 := by
  have hn : b x ≠ 0 := fun h => hx (hnd.1 x (by simp [h]))
  have hr : dim (b x).ker + 1 = Module.finrank Binary V :=
    Module.Dual.finrank_ker_add_one_of_ne_zero hn
  omega

/-- Translating by a point of the cap preserves the difference of two
nested spaces containing the point, and sends cap points outside the cap. -/
theorem cap_difference (hcap : Cap A) (hp : p ∈ A) {B M : Submodule Binary V}
    (hpb : p ∈ B) (hle : B ≤ M) :
    ((points M \ points B) ∩ A).card ≤ ((points M \ points B) \ A).card := by
  apply Finset.card_le_card_of_injOn (p + ·) _ (fun _ _ _ _ he => add_left_cancel he)
  intro x hx
  obtain ⟨hxU, hxA⟩ := Finset.mem_inter.mp hx
  obtain ⟨hxM, hxB⟩ := Finset.mem_sdiff.mp hxU
  obtain ⟨hx0, hxm⟩ := mem_points.mp hxM
  have hn : p + x ∉ B := by
    intro h
    have h' := B.add_mem hpb h
    rw [← add_assoc, binary_add_self, zero_add] at h'
    exact hxB (mem_points.mpr ⟨hx0, h'⟩)
  exact Finset.mem_sdiff.mpr ⟨Finset.mem_sdiff.mpr
    ⟨mem_points.mpr ⟨fun h => hn ((show p + x = 0 from h).symm ▸ B.zero_mem), M.add_mem (hle hpb) hxm⟩,
      fun h => hn (mem_points.mp h).2⟩, hcap p hp x hxA⟩

include hV in
/-- At least four outside points see a fixed pair on different blocks. -/
theorem separatePairs_lower (hcap : Cap A) (hs : S ⊆ A) (hz : S ⊆ K.zeroFoci b)
    (ha : b.IsAlt) (hnd : b.Nondegenerate) (hp : K.FocalPolarity b)
    (u : V × V) (hu : u ∈ S.offDiag) :
    4 ≤ ((points ⊤ \ A).filter (fun x => u ∈ K.separatePairs S b x)).card := by
  rcases u with ⟨p, q⟩
  obtain ⟨hpS, hqS, hne⟩ := Finset.mem_offDiag.mp hu
  have hpf := (K.mem_zeroFoci_iff.mp (hz hpS)).1
  have hqf := (K.mem_zeroFoci_iff.mp (hz hqS)).1
  have hp0 := (mem_points.mp (K.foci_are_points (Finset.Subset.refl _) hpf)).1
  have hq0 := (mem_points.mp (K.foci_are_points (Finset.Subset.refl _) hqf)).1
  have hpq := K.zero_foci_orthogonal hV ha hnd hp p (hz hpS) q (hz hqS)
  obtain ⟨B, hB, hpb, hqb⟩ := (K.focal_pairing hV hp hpf hq0).mp hpq
  let M := (b p).ker ⊓ (b q).ker
  have hle : B ≤ M := by
    intro y hy
    by_cases hy0 : y = 0
    · exact hy0.symm ▸ M.zero_mem
    exact ⟨(K.focal_pairing hV hp hpf hy0).mpr ⟨B, hB, hpb, hy⟩,
      (K.focal_pairing hV hp hqf hy0).mpr ⟨B, hB, hqb, hy⟩⟩
  have hd : 4 ≤ dim M := by
    have hsum : dim ((b p).ker ⊔ (b q).ker) + dim M = dim (b p).ker + dim (b q).ker :=
      Submodule.finrank_sup_add_finrank_inf_eq _ _
    have hhi : dim ((b p).ker ⊔ (b q).ker) ≤ Module.finrank Binary V := Submodule.finrank_le _
    rw [polar_dim_five hV hnd hp0, polar_dim_five hV hnd hq0] at hsum
    omega
  have hsize : 8 ≤ (points M \ points B).card := by
    rw [Finset.card_sdiff_of_subset (points_mono hle), card_points, card_points, K.block_dim _ hB]
    have := Nat.pow_le_pow_right (n := 2) (by decide) hd
    omega
  have hs₁ := cap_difference hcap (hs hpS) hpb hle
  have hs₂ := Finset.card_inter_add_card_sdiff (points M \ points B) A
  apply le_trans (show 4 ≤ ((points M \ points B) \ A).card by omega)
  apply Finset.card_le_card
  intro x hx
  obtain ⟨hxU, hxA⟩ := Finset.mem_sdiff.mp hx
  obtain ⟨hxm, hxb⟩ := Finset.mem_sdiff.mp hxU
  obtain ⟨hx0, hxp, hxq⟩ := mem_points.mp hxm
  refine Finset.mem_filter.mpr ⟨Finset.mem_sdiff.mpr ⟨points_mono le_top hxm, hxA⟩,
    K.mem_separatePairs.mpr ⟨hu, hxp, hxq, ?_⟩⟩
  rintro ⟨C, hc, hpc, hqc, hxc⟩
  by_cases he : B = C
  · exact hxb (mem_points.mpr ⟨hx0, he.symm ▸ hxc⟩)
  · exact hne (eq_of_two_points_of_inf_dim_le_one (K.packing _ hB _ hc he)
      hp0 hq0 hpb hpc hqb hqc)

include hV in
theorem sum_separatePairs_lower (hcap : Cap A) (hs : S ⊆ A) (hz : S ⊆ K.zeroFoci b)
    (ha : b.IsAlt) (hnd : b.Nondegenerate) (hp : K.FocalPolarity b) :
    (S.card * S.card - S.card) * 4 ≤
      ∑ x ∈ points ⊤ \ A, (K.separatePairs S b x).card := by
  have hl := Finset.sum_le_sum (K.separatePairs_lower hV hcap hs hz ha hnd hp)
  rw [Finset.sum_const, smul_eq_mul, Finset.offDiag_card] at hl
  refine hl.trans_eq ?_
  calc
    _ = ∑ x ∈ points ⊤ \ A,
        (S.offDiag.filter (fun u => u ∈ K.separatePairs S b x)).card := by
      simp_rw [Finset.card_eq_sum_ones, Finset.sum_filter]
      exact Finset.sum_comm
    _ = _ := by
      refine Finset.sum_congr rfl fun x _ => congrArg Finset.card ?_
      ext u
      simp only [separatePairs, Finset.mem_filter]
      tauto

include hV in
/-- A pair on different blocks consumes two of the five places at a point,
leaving at most three for blocks with a chosen nonisotropic radical. -/
theorem degree_of_separatePair (hz : S ⊆ K.zeroFoci b) (hp : K.FocalPolarity b)
    (hx : x ≠ 0) (hpair : (K.separatePairs S b x).Nonempty) :
    ((K.rootBlocks A b).filter (x ∈ ·)).card ≤ 3 := by
  obtain ⟨⟨p, q⟩, hu⟩ := hpair
  obtain ⟨hs, hpx, hqx, hne⟩ := K.mem_separatePairs.mp hu
  obtain ⟨hpS, hqS, _⟩ := Finset.mem_offDiag.mp hs
  obtain ⟨hpf, hpi⟩ := K.mem_zeroFoci_iff.mp (hz hpS)
  obtain ⟨hqf, hqi⟩ := K.mem_zeroFoci_iff.mp (hz hqS)
  obtain ⟨B, hb, hpb, hxb⟩ := (K.focal_pairing hV hp hpf hx).mp hpx
  obtain ⟨C, hc, hqc, hxc⟩ := (K.focal_pairing hV hp hqf hx).mp hqx
  have hbc : B ≠ C := fun h => hne ⟨B, hb, hpb, h.symm ▸ hqc, hxb⟩
  let R := (K.rootBlocks A b).filter (x ∈ ·)
  have hsub : insert B (insert C R) ⊆ K.blocks.filter (x ∈ ·) := by
    intro U hu
    rcases Finset.mem_insert.mp hu with rfl | h
    · exact Finset.mem_filter.mpr ⟨hb, hxb⟩
    rcases Finset.mem_insert.mp h with rfl | hi
    · exact Finset.mem_filter.mpr ⟨hc, hxc⟩
    obtain ⟨hU, hxU⟩ := Finset.mem_filter.mp hi
    exact Finset.mem_filter.mpr ⟨(Finset.mem_filter.mp (K.mem_rootBlocks.mp hU).1).1, hxU⟩
  have hn (U : Submodule Binary V) (hi : b.restrict U = 0) : U ∉ R := by
    intro h
    exact (Finset.mem_filter.mp (K.mem_rootBlocks.mp (Finset.mem_filter.mp h).1).1).2 hi
  have hh := Finset.card_le_card hsub
  rw [Finset.card_insert_of_notMem (by simp [hbc, hn B (hpi B hb hpb)]),
    Finset.card_insert_of_notMem (hn C (hqi C hc hqc)), K.regular x hx] at hh
  change R.card ≤ 3
  omega

end Kurz42.Section
