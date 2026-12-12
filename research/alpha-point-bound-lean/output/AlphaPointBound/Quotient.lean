import AlphaPointBound.Beta
import AlphaPointBound.PG3Def

/-!
# Spreads in the quotient by an actual block

At an α point p of a block B the β-flats centered at p and containing B
induce a line spread of V/B. Distinct centers on B give disjoint spreads.
This is where the β-flats in the different hyperplanes are coupled.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {D : Finset (Submodule Binary V)} {p q x : V} {B C E F H : Submodule Binary V}

noncomputable def quotientLine (B F : Submodule Binary V) : Finset (V ⧸ B) :=
  points (F.map B.mkQ)

noncomputable def rays (D : Finset (Submodule Binary V)) (B : Submodule Binary V) (p : V) :
    Finset (Finset (V ⧸ B)) :=
  ((flats D p).filter (B ≤ ·)).image (quotientLine B)

theorem mem_rays {l : Finset (V ⧸ B)} :
    l ∈ rays D B p ↔ ∃ F, Beta D p F ∧ B ≤ F ∧ quotientLine B F = l := by
  simp only [rays, Finset.mem_image, Finset.mem_filter, mem_flats, and_assoc]

theorem quotientLine_mem (h : B ≤ F) :
    B.mkQ x ∈ quotientLine B F ↔ x ∉ B ∧ x ∈ F := by
  rw [quotientLine, mem_points, ne_eq, mkQ_eq_zero, mkQ_mem_image h]

theorem quotientLine_injective (hF : B ≤ F) (hE : B ≤ E)
    (he : quotientLine B F = quotientLine B E) : F = E := by
  ext x
  by_cases hx : x ∈ B
  · exact iff_of_true (hF hx) (hE hx)
  · have h := (quotientLine_mem (x := x) hF).symm.trans
      (he ▸ (quotientLine_mem (x := x) hE) : B.mkQ x ∈ quotientLine B F ↔ x ∉ B ∧ x ∈ E)
    simpa [hx] using h

theorem rays_disjoint (hD : Design D) (B : Submodule Binary V) (hpq : p ≠ q) :
    Disjoint (rays D B p) (rays D B q) := by
  apply Finset.disjoint_left.mpr
  intro l hl hl'
  obtain ⟨F, hf, hbf, rfl⟩ := mem_rays.mp hl
  obtain ⟨E, he, hbe, heq⟩ := mem_rays.mp hl'
  have he' := quotientLine_injective hbe hbf heq
  exact hpq (hf.center_unique (he' ▸ he) hD)

theorem Design.dim_block_quotient (hD : Design D) (hB : B ∈ D) :
    Module.finrank Binary (V ⧸ B) = 4 := by
  have h := B.finrank_quotient_add_finrank
  rw [hD.finrank_eq, hD.finrank_block hB] at h
  omega

/-- An external vector x and the center p select one internal block of each
β-flat through B containing x. Together with B that block spans the β-flat. -/
theorem Beta.through (hf : Beta D p F) (hD : Design D) (hB : B ∈ D)
    (hb : B ≤ F) (hp : p ∈ B) (hx : x ∉ B) (hxf : x ∈ F)
    (hC : C ∈ D) (hpc : p ∈ C) (hxc : x ∈ C) : B ⊔ C = F := by
  have h0 : x ≠ 0 := fun he => hx (he.symm ▸ B.zero_mem)
  have hne : x ≠ p := fun he => hx (he.symm ▸ hp)
  have hcf := hf.owns hD (mem_star.mpr ⟨hC, hpc⟩) hxf hxc h0 hne
  exact hf.join_eq hD (mem_inside.mpr ⟨hB, hb⟩) (mem_inside.mpr ⟨hC, hcf⟩)
    (fun he => hx (he.symm ▸ hxc))

theorem IsAlpha.rays_spread (ha : IsAlpha D p) (hD : Design D)
    (hB : B ∈ D) (hp : p ∈ B) : BinarySpread (rays D B p) := by
  refine ⟨?_, ?_, ?_⟩
  · intro l hl
    obtain ⟨F, hf, hbf, rfl⟩ := mem_rays.mp hl
    apply isLine_points
    have he := dim_image_mkQ hbf
    rw [hf.1, show dim B = 3 from hD.finrank_block hB] at he
    omega
  · intro l hl m hm hne
    apply Finset.disjoint_left.mpr
    intro y hyl hym
    obtain ⟨F, hf, hbf, rfl⟩ := mem_rays.mp hl
    obtain ⟨E, he, hbe, rfl⟩ := mem_rays.mp hm
    obtain ⟨x, rfl⟩ := B.mkQ_surjective y
    obtain ⟨hx, hxf⟩ := (quotientLine_mem hbf).mp hyl
    obtain ⟨_, hxe⟩ := (quotientLine_mem hbe).mp hym
    have h0 : x ≠ 0 := fun h => hx (h.symm ▸ B.zero_mem)
    have hxp : x ≠ p := fun h => hx (h.symm ▸ hp)
    obtain ⟨P, ⟨hP, hpp, hxp'⟩, _⟩ := hD.owner ha.1 h0 hxp
    have ef := hf.through hD hB hbf hp hx hxf hP hpp hxp'
    have ee := he.through hD hB hbe hp hx hxe hP hpp hxp'
    exact hne (congrArg (quotientLine B) (ef.symm.trans ee))
  · intro y
    obtain ⟨x, rfl⟩ := B.mkQ_surjective y
    constructor
    · intro h
      obtain ⟨l, hl, hxl⟩ := Finset.mem_biUnion.mp h
      obtain ⟨F, _, hbf, rfl⟩ := mem_rays.mp hl
      exact (mem_points.mp hxl).1
    · intro hn
      have hx := mt mkQ_eq_zero.mpr hn
      have h0 : x ≠ 0 := fun h => hx (h.symm ▸ B.zero_mem)
      have hxp : x ≠ p := fun h => hx (h.symm ▸ hp)
      obtain ⟨P, ⟨hP, hpp, hxp'⟩, _⟩ := hD.owner ha.1 h0 hxp
      have hf := ha.beta hD (mem_star.mpr ⟨hB, hp⟩) (mem_star.mpr ⟨hP, hpp⟩)
        (fun he => hx (he.symm ▸ hxp'))
      have hl : B ≤ B ⊔ P := le_sup_left
      exact Finset.mem_biUnion.mpr ⟨quotientLine B (B ⊔ P),
        mem_rays.mpr ⟨_, hf, hl, rfl⟩,
        (quotientLine_mem hl).mpr ⟨hx, Submodule.mem_sup_right hxp'⟩⟩

/-- Description of the ray at `p` through the image of `x`. -/
theorem ray_through (hD : Design D) (hB : B ∈ D) (hp : p ∈ B)
    {l : Finset (V ⧸ B)} (hl : l ∈ rays D B p) (hx : B.mkQ x ∈ l) :
    ∃ P ∈ star D x, p ∈ P ∧ l = quotientLine B (B ⊔ P) := by
  obtain ⟨F, hf, hbf, rfl⟩ := mem_rays.mp hl
  obtain ⟨hne, hxf⟩ := (quotientLine_mem hbf).mp hx
  have h0 : x ≠ 0 := fun he => hne (he.symm ▸ B.zero_mem)
  have hxp : x ≠ p := fun he => hne (he.symm ▸ hp)
  obtain ⟨P, ⟨hP, hpp, hxP⟩, _⟩ := hD.owner hf.2.1 h0 hxp
  exact ⟨P, mem_star.mpr ⟨hP, hxP⟩, hpp, congrArg (quotientLine B)
    (hf.through hD hB hbf hp hne hxf hP hpp hxP).symm⟩

/-- A plane in the quotient lifts to a hyperplane containing B. -/
theorem coplanar_lift (hB : dim B = 3)
    (h : PG3.Coplanar (quotientLine B C) (quotientLine B E) (quotientLine B F)) :
    ∃ H : Submodule Binary V, dim H = 6 ∧ B ≤ H ∧ C ≤ H ∧ E ≤ H ∧ F ≤ H := by
  obtain ⟨W, hd, hc, he, hf⟩ := h
  let H := W.comap B.mkQ
  have hb : B ≤ H := by
    intro x hx
    change B.mkQ x ∈ W
    rw [mkQ_eq_zero.mpr hx]
    exact W.zero_mem
  have hm : H.map B.mkQ = W := Submodule.map_comap_eq_self (by rw [B.range_mkQ]; exact le_top)
  have hs := dim_image_mkQ hb
  rw [hm, hB, hd] at hs
  have lift (T : Submodule Binary V) (ht : ∀ a ∈ quotientLine B T, a ∈ W) : T ≤ H := by
    apply Submodule.map_le_iff_le_comap.mp
    intro y hy
    by_cases h0 : y = 0
    · exact h0.symm ▸ W.zero_mem
    exact ht y (mem_points.mpr ⟨h0, hy⟩)
  exact ⟨H, hs.symm, hb, lift C hc, lift E he, lift F hf⟩

theorem coplanar_project (hB : dim B = 3) (hH : dim H = 6)
    (hb : B ≤ H) (hc : C ≤ H) (he : E ≤ H) (hf : F ≤ H) :
    PG3.Coplanar (quotientLine B C) (quotientLine B E) (quotientLine B F) := by
  have hs := dim_image_mkQ hb
  rw [hB, hH] at hs
  have lift (T : Submodule Binary V) (ht : T ≤ H) :
      ∀ a ∈ quotientLine B T, a ∈ H.map B.mkQ :=
    fun _ ha => (mem_points.mp (points_mono (Submodule.map_mono ht) ha)).2
  exact ⟨H.map B.mkQ, by omega, lift C hc, lift E he, lift F hf⟩

end BinaryFano
