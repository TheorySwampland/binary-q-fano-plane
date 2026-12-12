import AlphaPointBound.Maximum
import AlphaPointBound.Code

/-!
# A global bound from the spanning branch alone

The input is exactly the subspace design predicate. In particular neither a
section bound, nor the existence of a focus, nor a spanning assumption on the
α points is an input.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]

/-- Complement among projective points, represented by their nonzero vectors. -/
noncomputable def nonAlphas (D : Finset (Submodule Binary V)) : Finset V :=
  points ⊤ \ alphas D

theorem alpha_partition (D : Finset (Submodule Binary V))
    (hD : Submodule.IsSubspaceDesign 2 7 3 1 D) :
    (alphas D).card + (nonAlphas D).card = 127 := by
  have hs : alphas D ⊆ points (⊤ : Submodule Binary V) :=
    fun _ h => mem_points.mpr ⟨(mem_alphas.mp h).1, Submodule.mem_top⟩
  have ht : (points (⊤ : Submodule Binary V)).card = 127 := by
    rw [card_points, show dim (⊤ : Submodule Binary V) = 7 from
      (finrank_top Binary V).trans hD.finrank_eq]
    decide
  have hc := Finset.card_le_card hs
  rw [nonAlphas, Finset.card_sdiff_of_subset hs]
  omega

/-- Every binary q-Fano plane has at most 35 α points. -/
theorem alpha_le_35 (D : Finset (Submodule Binary V))
    (hD : Submodule.IsSubspaceDesign 2 7 3 1 D) : (alphas D).card ≤ 35 := by
  by_cases h : 31 < (alphas D).card
  · exact card_le_35 hD.finrank_eq (alphas D) (zero_notMem_alphas D)
      (Design.alpha_intersections hD (Finset.Subset.refl _) h)
  · omega

theorem nonAlpha_ge_92 (D : Finset (Submodule Binary V))
    (hD : Submodule.IsSubspaceDesign 2 7 3 1 D) : 92 ≤ (nonAlphas D).card := by
  have := alpha_le_35 D hD
  have := alpha_partition D hD
  omega

/-- The literal coordinate-space specialization. -/
theorem binary_q_fano_35 (D : Finset (Submodule (ZMod 2) (Fin 7 → ZMod 2)))
    (hD : Submodule.IsSubspaceDesign 2 7 3 1 D) :
    (alphas D).card ≤ 35 ∧ 92 ≤ (nonAlphas D).card :=
  ⟨alpha_le_35 D hD, nonAlpha_ge_92 D hD⟩

end BinaryFano
