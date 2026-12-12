import AlphaPointBound.Geometry

/-!
# Hyperplane sections of an actual design

No regularity is assumed. Counting the other points on the blocks at a point
gives 21 blocks. Restricting the count to a hyperplane gives 5 internal blocks
through that point. This supplies the regularity field of `Kurz42.Section`.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {D : Finset (Submodule Binary V)} {p : V} {B C F H : Submodule Binary V}

namespace Design

/-- Other points are partitioned by the blocks through `p`. -/
theorem sum_star (hD : Design D) (hp : p ≠ 0) (X : Finset V) (h0 : 0 ∉ X) (hx : p ∉ X) :
    ∑ B ∈ star D p, (X.filter (· ∈ B)).card = X.card := by
  have one (x : V) (h : x ∈ X) : ((star D p).filter (x ∈ ·)).card = 1 := by
    have hx0 : x ≠ 0 := fun he => h0 (he ▸ h)
    have hxp : x ≠ p := fun he => hx (he ▸ h)
    obtain ⟨B, ⟨hb, hpb, hxb⟩, hu⟩ := hD.owner hp hx0 hxp
    apply Finset.card_eq_one.mpr
    refine ⟨B, ?_⟩
    ext C
    simp only [Finset.mem_filter, mem_star, Finset.mem_singleton]
    exact ⟨fun hC => hu C ⟨hC.1.1, hC.1.2, hC.2⟩, by rintro rfl; exact ⟨⟨hb, hpb⟩, hxb⟩⟩
  calc
    _ = ∑ x ∈ X, ((star D p).filter (x ∈ ·)).card := by
      simp_rw [Finset.card_eq_sum_ones, Finset.sum_filter]
      exact Finset.sum_comm
    _ = X.card := by rw [Finset.sum_congr rfl one]; simp

/-- The contribution of one block to the star count within a subspace. -/
theorem star_summand (hp : p ≠ 0) (hpF : p ∈ F) (hpB : p ∈ B) :
    (((points F).erase p).filter (· ∈ B)).card = 2 ^ dim (B ⊓ F) - 2 := by
  have he : ((points F).erase p).filter (· ∈ B) = (points (B ⊓ F)).erase p := by
    ext x
    simp only [Finset.mem_filter, Finset.mem_erase, mem_points, Submodule.mem_inf]
    tauto
  rw [he, Finset.card_erase_of_mem (show p ∈ points (B ⊓ F) from mem_points.mpr ⟨hp, hpB, hpF⟩), card_points]
  omega

theorem card_star (hD : Design D) (hp : p ≠ 0) : (star D p).card = 21 := by
  let U : Submodule Binary V := ⊤
  have hc := hD.sum_star hp ((points U).erase p) (by simp) (by simp)
  have hU : dim U = 7 := (finrank_top Binary V).trans hD.finrank_eq
  have hf (B : Submodule Binary V) (hb : B ∈ star D p) :
      (((points U).erase p).filter (· ∈ B)).card = 6 := by
    obtain ⟨hb, hpB⟩ := mem_star.mp hb
    rw [star_summand hp (show p ∈ U from Submodule.mem_top) hpB,
      inf_of_le_left (show B ≤ U from le_top), show dim B = 3 from hD.finrank_block hb]
    decide
  rw [Finset.sum_congr rfl hf, Finset.sum_const, smul_eq_mul,
    Finset.card_erase_of_mem (mem_points.mpr ⟨hp, Submodule.mem_top⟩), card_points, hU] at hc
  omega

theorem card_star_in (hD : Design D) (hp : p ≠ 0) (hH : dim H = 6) (hpH : p ∈ H) :
    ((star D p).filter (· ≤ H)).card = 5 := by
  have hc := hD.sum_star hp ((points H).erase p) (by simp) (by simp)
  have hf (B : Submodule Binary V) (hb : B ∈ star D p) :
      (((points H).erase p).filter (· ∈ B)).card = 2 + (if B ≤ H then 4 else 0) := by
    obtain ⟨hb, hpB⟩ := mem_star.mp hb
    have hd : dim B = 3 := hD.finrank_block hb
    rw [star_summand hp hpH hpB]
    split
    next h => rw [inf_of_le_left h, hd]; decide
    next h =>
      have he := dim_inf_hyperplane hD.finrank_eq hH h
      rw [show dim (B ⊓ H) = 2 by omega]
      decide
  rw [Finset.sum_congr rfl hf, Finset.sum_add_distrib, ← Finset.sum_filter,
    Finset.sum_const, Finset.sum_const, smul_eq_mul, smul_eq_mul, hD.card_star hp,
    Finset.card_erase_of_mem (mem_points.mpr ⟨hp, hpH⟩), card_points, hH] at hc
  omega

end Design

/-- Restriction to the subtype makes the ambient dimension in the local theorem exact. -/
noncomputable def restricted (D : Finset (Submodule Binary V)) (H : Submodule Binary V) :
    Finset (Submodule Binary H) :=
  (inside D H).image (fun B => B.comap H.subtype)

omit [Fintype V] in
theorem map_back (h : B ≤ H) : (B.comap H.subtype).map H.subtype = B := by
  rw [Submodule.map_comap_subtype, inf_of_le_right h]

omit [Fintype V] in
theorem map_subtype_le (U : Submodule Binary H) : U.map H.subtype ≤ H := by
  rintro _ ⟨x, _, rfl⟩
  exact x.property

omit [Fintype V] in
theorem mem_map_subtype {U : Submodule Binary H} {x : H} :
    (x : V) ∈ U.map H.subtype ↔ x ∈ U := by
  change H.subtype x ∈ U.map H.subtype ↔ _
  rw [← Submodule.mem_comap, Submodule.comap_map_eq_of_injective H.subtype_injective]

omit [Fintype V] in
theorem mem_restricted {U : Submodule Binary H} :
    U ∈ restricted D H ↔ U.map H.subtype ∈ D := by
  constructor
  · intro h
    obtain ⟨B, hB, rfl⟩ := Finset.mem_image.mp h
    rw [map_back (mem_inside.mp hB).2]
    exact (mem_inside.mp hB).1
  · intro h
    exact Finset.mem_image.mpr ⟨_, mem_inside.mpr ⟨h, map_subtype_le U⟩,
      Submodule.comap_map_eq_of_injective H.subtype_injective U⟩

omit [Fintype V] in
theorem restricted_image (D : Finset (Submodule Binary V)) (H : Submodule Binary V) :
    (restricted D H).image (Submodule.map H.subtype) = inside D H := by
  ext B
  constructor
  · intro h
    obtain ⟨U, hu, rfl⟩ := Finset.mem_image.mp h
    exact mem_inside.mpr ⟨mem_restricted.mp hu, map_subtype_le U⟩
  · intro h
    have he := map_back (mem_inside.mp h).2
    exact Finset.mem_image.mpr ⟨B.comap H.subtype,
      mem_restricted.mpr (he.symm ▸ (mem_inside.mp h).1), he⟩

namespace Design

/-- A genuine section, with the three local axioms proved from the design. -/
noncomputable def toSection (hD : Design D) (H : Submodule Binary V) (hH : dim H = 6) :
    Section H where
  blocks := restricted D H
  block_dim := by
    intro U hU
    exact (Submodule.finrank_map_subtype_eq H U).symm.trans
      (hD.finrank_block (mem_restricted.mp hU))
  packing := by
    intro U hU W hW hne
    have h := hD.packing (mem_restricted.mp hU) (mem_restricted.mp hW)
      (fun he => hne (Submodule.map_injective_of_injective H.subtype_injective he))
    rw [← Submodule.map_inf _ H.subtype_injective] at h
    exact (Submodule.finrank_map_subtype_eq H _).symm.trans_le h
  regular := by
    intro x hx
    have hx0 : (x : V) ≠ 0 := fun he => hx (Subtype.ext he)
    have he : (star (restricted D H) x).image (Submodule.map H.subtype) =
        (star D x.val).filter (· ≤ H) := by
      have he' : (star D x.val).filter (· ≤ H) = (inside D H).filter (x.val ∈ ·) := by
        ext B
        simp only [Finset.mem_filter, mem_inside, mem_star]
        tauto
      rw [he', ← restricted_image, Finset.filter_image]
      congr 1
      exact Finset.filter_congr fun _ _ => mem_map_subtype.symm
    have hc := congrArg Finset.card he
    rw [Finset.card_image_of_injective _
      (Submodule.map_injective_of_injective H.subtype_injective), hD.card_star_in hx0 hH x.property] at hc
    exact hc

/-- Transport the upstream count of five inner blocks to the original ambient space. -/
theorem card_inside (hD : Design D) (hF : dim F = 5) : (inside D F).card = 5 := by
  obtain ⟨H, hFH, hH⟩ := extend F (n := 6) (by omega) (by rw [hD.finrank_eq]; decide)
  let K := hD.toSection H hH
  let U := F.comap H.subtype
  have hu : U.map H.subtype = F := map_back hFH
  have hdu : dim U = 5 :=
    (Submodule.finrank_map_subtype_eq H U).symm.trans (by rw [hu]; exact hF)
  have he : (K.inner U).image (Submodule.map H.subtype) = inside D F := by
    ext B
    constructor
    · intro h
      obtain ⟨W, hw, rfl⟩ := Finset.mem_image.mp h
      obtain ⟨hw, hwu⟩ := K.mem_inner.mp hw
      exact mem_inside.mpr ⟨mem_restricted.mp hw, (Submodule.map_mono hwu).trans_eq hu⟩
    · intro h
      obtain ⟨hB, hBF⟩ := mem_inside.mp h
      have hb := map_back (hBF.trans hFH)
      refine Finset.mem_image.mpr ⟨B.comap H.subtype, K.mem_inner.mpr ⟨?_, ?_⟩, hb⟩
      · exact mem_restricted.mpr (hb.symm ▸ hB)
      · exact Submodule.comap_mono hBF
  rw [← he, Finset.card_image_of_injective _
    (Submodule.map_injective_of_injective H.subtype_injective)]
  exact (K.card_inner_outer hH hdu).1

end Design

end BinaryFano
