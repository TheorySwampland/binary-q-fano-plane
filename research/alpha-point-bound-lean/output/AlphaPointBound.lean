import AlphaPointBound.Bound21
import AlphaPointBound.Bound26
import AlphaPointBound.CodeApplication

/-!
# Reconciling geometric spreads with focal points

In a full design, being an α point is equivalent to being the center
of the join of every pair of distinct blocks on the point. Equivalently
it is a focus in every hyperplane on it. This last quantifier is essential.
The global bounds use only the forward implications.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {D : Finset (Submodule Binary V)} {p : V} {H : Submodule Binary V}

/-- The pair condition supplies the geometric closure of the derived spread. -/
theorem Design.alpha_iff_joins (hD : Design D) (p : V) :
    IsAlpha D p ↔ p ≠ 0 ∧
      ∀ B ∈ star D p, ∀ C ∈ star D p, B ≠ C → Beta D p (B ⊔ C) := by
  constructor
  · exact fun ha => ⟨ha.1, fun _ hb _ hc hn => ha.beta hD hb hc hn⟩
  rintro ⟨hp, h⟩
  refine ⟨hp, hD.derived_spread hp, ?_⟩
  rintro _ ⟨B, hb, hpb, rfl⟩ _ ⟨C, hc, hpc, rfl⟩ hne y hy hym
  have hf := h B (mem_star.mpr ⟨hb, hpb⟩) C (mem_star.mpr ⟨hc, hpc⟩)
    (fun e => hne (congrArg (Submodule.map (pt p).mkQ) e))
  obtain ⟨x, rfl⟩ := (pt p).mkQ_surjective y
  have hx := mt mem_pt.mpr (mt mkQ_eq_zero.mpr hy)
  have hx0 : x ≠ 0 := fun e => hx (.inl e)
  have hxp : x ≠ p := fun e => hx (.inr e)
  rw [← Submodule.map_sup] at hym
  have hxf := (mkQ_mem_image (pt_le.mpr hf.2.2.1)).mp hym
  obtain ⟨E, ⟨he, hpe, hxe⟩, _⟩ := hD.owner hp hx0 hxp
  have hef := hf.owns hD (mem_star.mpr ⟨he, hpe⟩) hxf hxe hx0 hxp
  refine ⟨E.map (pt p).mkQ, ⟨E, he, hpe, rfl⟩, ?_, Submodule.mem_map.mpr ⟨x, hxe, rfl⟩⟩
  rw [← Submodule.map_sup]
  exact Submodule.map_mono hef

/-- An abstract focal flat in a section gives an ambient β-flat with the
same center, since the entire family of internal blocks was restricted. -/
theorem Design.beta_of_focal (hD : Design D) (hh : dim H = 6) (hp : p ≠ 0) (hph : p ∈ H)
    (hm : (⟨p, hph⟩ : H) ∈ (hD.toSection H hh).foci) :
    ∃ F, Beta D p F ∧ F ≤ H := by
  let K := hD.toSection H hh
  obtain ⟨U, hu⟩ := K.mem_foci_iff.mp hm
  refine ⟨U.map H.subtype, ⟨(Submodule.finrank_map_subtype_eq H U).trans hu.1, hp,
    Submodule.mem_map.mpr ⟨⟨p, hph⟩, hu.2.2.1, rfl⟩, ?_⟩, map_subtype_le _⟩
  intro B hb
  obtain ⟨hb, hbu⟩ := mem_inside.mp hb
  have he := map_back (hbu.trans (map_subtype_le U))
  have hsub : B.comap H.subtype ≤ U := by
    rw [← Submodule.map_le_map_iff_of_injective H.subtype_injective, he]
    exact hbu
  have h := hu.2.2.2 (B.comap H.subtype) (K.mem_inner.mpr
    ⟨mem_restricted.mpr (he.symm ▸ hb), hsub⟩)
  exact h

theorem Design.alpha_iff_all_focal (hD : Design D) (p : V) :
    IsAlpha D p ↔ p ≠ 0 ∧ ∀ (H : Submodule Binary V) (hh : dim H = 6) (hpH : p ∈ H),
      (⟨p, hpH⟩ : H) ∈ (hD.toSection H hh).foci := by
  constructor
  · exact fun ha => ⟨ha.1, fun _ hh hpH => ha.focal hD hh hpH⟩
  rintro ⟨hp, hall⟩
  refine (hD.alpha_iff_joins p).mpr ⟨hp, ?_⟩
  intro B hb C hc hn
  obtain ⟨hB, hpb⟩ := mem_star.mp hb
  obtain ⟨hC, hpc⟩ := mem_star.mp hc
  have hd := hD.join_dim hB hC hn hp hpb hpc
  obtain ⟨H, hj, hh⟩ := extend (B ⊔ C) (n := 6) (by omega)
    (by rw [hD.finrank_eq]; decide)
  have hph := hj (Submodule.mem_sup_left hpb)
  obtain ⟨F, hf, hfh⟩ := hD.beta_of_focal hh hp hph (hall H hh hph)
  have hbe : B ∈ inside D F := by
    rw [hf.star_eq hD hh hfh]
    exact Finset.mem_filter.mpr ⟨hb, le_sup_left.trans hj⟩
  have hce : C ∈ inside D F := by
    rw [hf.star_eq hD hh hfh]
    exact Finset.mem_filter.mpr ⟨hc, le_sup_right.trans hj⟩
  rw [hf.join_eq hD hbe hce hn]
  exact hf

/-- Coordinate specialization of the code proof, including the complement count. -/
theorem binary_q_fano_32 (D : Finset (Submodule (ZMod 2) (Fin 7 → ZMod 2)))
    (hD : Submodule.IsSubspaceDesign 2 7 3 1 D) :
    (alphas D).card ≤ 32 ∧ 95 ≤ (nonAlphas D).card := by
  have h := alpha_le_32_via_code D hD
  have := alpha_partition D hD
  exact ⟨h, by omega⟩

end BinaryFano
