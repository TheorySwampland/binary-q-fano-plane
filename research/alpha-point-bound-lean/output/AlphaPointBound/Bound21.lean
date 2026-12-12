import AlphaPointBound.Bound22
import AlphaPointBound.CapSection15

/-!
# At most 21 α points

The six-point complement and the cap bound of 15 in a section
are used only when the chosen α points span the ambient space.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]

theorem alpha_le_21 (D : Finset (Submodule Binary V))
    (hD : Submodule.IsSubspaceDesign 2 7 3 1 D) : (alphas D).card ≤ 21 := by
  by_contra! hn
  have hs := Design.span_of_gt_21 hD (Finset.Subset.refl _) hn
  obtain ⟨H, hh, h⟩ := Design.six_outside hD (Finset.Subset.refl _) hn
  have := Design.spanning_slice_le_15 hD (Finset.Subset.refl _) hs hh
  omega

theorem nonAlpha_ge_106 (D : Finset (Submodule Binary V))
    (hD : Submodule.IsSubspaceDesign 2 7 3 1 D) : 106 ≤ (nonAlphas D).card := by
  have := alpha_le_21 D hD
  have := alpha_partition D hD
  omega

theorem binary_q_fano_21 (D : Finset (Submodule (ZMod 2) (Fin 7 → ZMod 2)))
    (hD : Submodule.IsSubspaceDesign 2 7 3 1 D) :
    (alphas D).card ≤ 21 ∧ 106 ≤ (nonAlphas D).card :=
  ⟨alpha_le_21 D hD, nonAlpha_ge_106 D hD⟩

/-- Coordinate statement with the three conjuncts of the design definition exposed. -/
theorem binary_q_fano_21_explicit (D : Finset (Submodule (ZMod 2) (Fin 7 → ZMod 2)))
    (hv : Module.finrank (ZMod 2) (Fin 7 → ZMod 2) = 7)
    (hk : ∀ B ∈ D, Module.finrank (ZMod 2) B = 3)
    (hl : ∀ T : Submodule (ZMod 2) (Fin 7 → ZMod 2), Module.finrank (ZMod 2) T = 2 →
      (D.filter (T ≤ ·)).card = 1) :
    (alphas D).card ≤ 21 ∧ 106 ≤ (nonAlphas D).card :=
  binary_q_fano_21 D ⟨hv, hk, hl⟩

end BinaryFano
