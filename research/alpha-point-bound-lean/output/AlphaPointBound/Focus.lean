import AlphaPointBound.Section

/-!
# From the geometric spread at a point to a focus

The quotient condition is used on the sum of two incident blocks. Every
other point in that sum then has an owner through the center inside the sum.
A block missing the center would need seven different such owners, impossible
because there are only five internal blocks. Only the forward implication
from global α point to local focus is used.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V]
variable {D : Finset (Submodule Binary V)} {p q x : V} {B C E F H : Submodule Binary V}

/-- The preimage formulation of the covering property on a pair of derived lines. -/
theorem IsAlpha.covers (ha : IsAlpha D p) (hB : B ∈ star D p) (hC : C ∈ star D p)
    (hne : B ≠ C) (hx : x ∈ B ⊔ C) (hx0 : x ≠ 0) (hxp : x ≠ p) :
    ∃ E ∈ star D p, E ≤ B ⊔ C ∧ x ∈ E := by
  obtain ⟨hB, hpB⟩ := mem_star.mp hB
  obtain ⟨hC, hpC⟩ := mem_star.mp hC
  have hpb := pt_le.mpr hpB
  have hpc := pt_le.mpr hpC
  have hne' : B.map (pt p).mkQ ≠ C.map (pt p).mkQ := by
    intro he
    exact hne (le_antisymm ((mkQ_image_le hpc).mp he.le) ((mkQ_image_le hpb).mp he.ge))
  have hy : (pt p).mkQ x ≠ 0 :=
    mt mkQ_eq_zero.mp (by simp [mem_pt, hx0, hxp])
  have hxu : (pt p).mkQ x ∈ B.map (pt p).mkQ ⊔ C.map (pt p).mkQ := by
    rw [← Submodule.map_sup]
    exact Submodule.mem_map.mpr ⟨x, hx, rfl⟩
  obtain ⟨_, ⟨E, hE, hpE, rfl⟩, he, hm⟩ :=
    ha.2.2 _ ⟨B, hB, hpB, rfl⟩ _ ⟨C, hC, hpC, rfl⟩ hne' _ hy hxu
  rw [← Submodule.map_sup] at he
  exact ⟨E, mem_star.mpr ⟨hE, hpE⟩, (mkQ_image_le (hpb.trans le_sup_left)).mp he,
    (mkQ_mem_image (pt_le.mpr hpE)).mp hm⟩

variable [Fintype V]

/-- Closure of the geometric spread under joins, pulled back to the design. -/
theorem IsAlpha.closed (ha : IsAlpha D p) (hD : Design D)
    (hB : B ∈ star D p) (hC : C ∈ star D p) (hne : B ≠ C)
    (hE : E ∈ star D p) (hx : x ∈ B ⊔ C) (hxe : x ∈ E) (hx0 : x ≠ 0) (hxp : x ≠ p) :
    E ≤ B ⊔ C := by
  obtain ⟨G, hg, hle, hxg⟩ := ha.covers hB hC hne hx hx0 hxp
  obtain ⟨he, hpe⟩ := mem_star.mp hE
  obtain ⟨hg, hpg⟩ := mem_star.mp hg
  rw [hD.unique he hg ha.1 hx0 hxp hpe hpg hxe hxg]
  exact hle

theorem IsAlpha.beta (ha : IsAlpha D p) (hD : Design D)
    (hB : B ∈ star D p) (hC : C ∈ star D p) (hne : B ≠ C) : Beta D p (B ⊔ C) := by
  obtain ⟨hb, hpb⟩ := mem_star.mp hB
  obtain ⟨hc, hpc⟩ := mem_star.mp hC
  have hd := hD.join_dim hb hc hne ha.1 hpb hpc
  refine ⟨hd, ha.1, Submodule.mem_sup_left hpb, ?_⟩
  intro E hE
  obtain ⟨he, hle⟩ := mem_inside.mp hE
  by_contra hn
  have cover (x : points E) : ∃ G ∈ inside D (B ⊔ C), p ∈ G ∧ x.val ∈ G := by
    obtain ⟨hx, hxE⟩ := mem_points.mp x.property
    obtain ⟨G, hg, hgl, hxg⟩ :=
      ha.covers hB hC hne (hle hxE) hx (fun heq => hn (heq ▸ hxE))
    obtain ⟨hg, hpg⟩ := mem_star.mp hg
    exact ⟨G, mem_inside.mpr ⟨hg, hgl⟩, hpg, hxg⟩
  let owner (x : points E) : inside D (B ⊔ C) :=
    ⟨(cover x).choose, (cover x).choose_spec.1⟩
  have inj : Function.Injective owner := by
    intro x y hxy
    by_contra hne'
    have hne'' : y.val ≠ x.val := fun h => hne' (Subtype.ext h.symm)
    have hxg : x.val ∈ (owner x).val := (cover x).choose_spec.2.2
    have hyg : y.val ∈ (owner x).val := by rw [hxy]; exact (cover y).choose_spec.2.2
    have hpg : p ∈ (owner x).val := (cover x).choose_spec.2.1
    obtain ⟨hx, hxE⟩ := mem_points.mp x.property
    obtain ⟨hy, hyE⟩ := mem_points.mp y.property
    exact hn ((hD.unique he (mem_inside.mp (owner x).property).1 hx hy hne''
      hxE hxg hyE hyg).symm ▸ hpg)
  have hc := Finset.card_le_card_of_injective inj
  rw [card_points, show dim E = 3 from hD.finrank_block he, hD.card_inside hd] at hc
  exact (by decide : ¬ 2 ^ 3 - 1 ≤ (5 : ℕ)) hc

namespace Beta

theorem star_eq (hf : Beta D p F) (hD : Design D) (hH : dim H = 6) (hFH : F ≤ H) :
    inside D F = (star D p).filter (· ≤ H) := by
  apply Finset.eq_of_subset_of_card_le
  · intro B hB
    obtain ⟨hb, hbf⟩ := mem_inside.mp hB
    exact Finset.mem_filter.mpr ⟨mem_star.mpr ⟨hb, hf.2.2.2 B hB⟩, hbf.trans hFH⟩
  · rw [hD.card_inside hf.1, hD.card_star_in hf.2.1 hH (hFH hf.2.2.1)]

/-- Each center has just one β-flat within a specified hyperplane. -/
theorem eq_of_le (hf : Beta D p F) (he : Beta D p E) (hD : Design D)
    (hH : dim H = 6) (hFH : F ≤ H) (hEH : E ≤ H) : F = E := by
  have heq := (hf.star_eq hD hH hFH).trans (he.star_eq hD hH hEH).symm
  obtain ⟨B, hB, C, hC, hne⟩ := Finset.one_lt_card.mp
    (show 1 < (inside D F).card by rw [hD.card_inside hf.1]; decide)
  have hd := hD.join_dim (mem_inside.mp hB).1 (mem_inside.mp hC).1 hne hf.2.1
    (hf.2.2.2 B hB) (hf.2.2.2 C hC)
  have h₁ : B ⊔ C = F := Submodule.eq_of_le_of_finrank_eq
    (sup_le (mem_inside.mp hB).2 (mem_inside.mp hC).2) (hd.trans hf.1.symm)
  rw [heq] at hB hC
  exact h₁.symm.trans (Submodule.eq_of_le_of_finrank_eq
    (sup_le (mem_inside.mp hB).2 (mem_inside.mp hC).2) (hd.trans he.1.symm))

theorem center_unique (hf : Beta D p F) (hg : Beta D q F) (hD : Design D) : p = q := by
  obtain ⟨B, hB, C, hC, hne⟩ := Finset.one_lt_card.mp
    (show 1 < (inside D F).card by rw [hD.card_inside hf.1]; decide)
  by_contra hn
  exact hne (hD.unique (mem_inside.mp hB).1 (mem_inside.mp hC).1 hf.2.1 hg.2.1
    (Ne.symm hn) (hf.2.2.2 B hB) (hf.2.2.2 C hC) (hg.2.2.2 B hB) (hg.2.2.2 C hC))

theorem focus (hf : Beta D p F) (hD : Design D) (hH : dim H = 6) (hFH : F ≤ H) :
    (hD.toSection H hH).Focus (F.comap H.subtype) ⟨p, hFH hf.2.2.1⟩ := by
  have hd : dim (F.comap H.subtype) = 5 :=
    (Submodule.finrank_map_subtype_eq H _).symm.trans (by rw [map_back hFH]; exact hf.1)
  refine ⟨hd, fun he => hf.2.1 (congrArg Subtype.val he), hf.2.2.1, ?_⟩
  intro U hU
  obtain ⟨hb, hle⟩ := (hD.toSection H hH).mem_inner.mp hU
  have hu : U.map H.subtype ≤ F := Submodule.map_le_iff_le_comap.mpr hle
  exact mem_map_subtype.mp (hf.2.2.2 _ (mem_inside.mpr ⟨mem_restricted.mp hb, hu⟩))

end Beta

theorem IsAlpha.exists_beta (ha : IsAlpha D p) (hD : Design D)
    (hH : dim H = 6) (hpH : p ∈ H) : ∃ F, Beta D p F ∧ F ≤ H := by
  obtain ⟨B, hB, C, hC, hne⟩ := Finset.one_lt_card.mp
    (show 1 < ((star D p).filter (· ≤ H)).card by rw [hD.card_star_in ha.1 hH hpH]; decide)
  obtain ⟨hb, hbh⟩ := Finset.mem_filter.mp hB
  obtain ⟨hc, hch⟩ := Finset.mem_filter.mp hC
  exact ⟨B ⊔ C, ha.beta hD hb hc hne, sup_le hbh hch⟩

theorem IsAlpha.focal (ha : IsAlpha D p) (hD : Design D)
    (hH : dim H = 6) (hpH : p ∈ H) : (⟨p, hpH⟩ : H) ∈ (hD.toSection H hH).foci := by
  obtain ⟨F, hf, hfh⟩ := ha.exists_beta hD hH hpH
  exact (hD.toSection H hH).mem_foci_iff.mpr ⟨_, hf.focus hD hH hfh⟩

end BinaryFano
