import AlphaPointBound.CapSection16
import AlphaPointBound.Code32

/-!
# From section estimates to cardinal bounds on α points

This file separates the effects of two different inputs. The general
nonfocal bound of 42 gives 39 by Griesmer. When there are over 21 α
points they form a cap. Bounding a cap of foci by 18 then allows the
independent 32-point code argument. The three-per-block bound on global
α points then improves the intersection size to 16, giving 28 by the
shorter residual and sphere-packing argument.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]

/-- Formal deduction of the 39 bound in §4 of the Codex–Zakharov manuscript,
using the abstract theorem as verified in trureturing. -/
theorem alpha_le_39 (D : Finset (Submodule Binary V))
    (hD : Submodule.IsSubspaceDesign 2 7 3 1 D) : (alphas D).card ≤ 39 := by
  by_contra! hn
  obtain ⟨X, hs, hc⟩ := Finset.exists_subset_card_eq (show 40 ≤ (alphas D).card by omega)
  have hm := minWeight_eval hD.finrank_eq X (d := 19)
    (Design.alpha_slice_le_21 hD hs) (by omega)
  have hg := Code.griesmer (dual_dim_seven hD.finrank_eq) hm
  rw [hc] at hg
  exact (by decide : ¬ Code.bound 7 19 ≤ 40) hg

/-- A distinct proof of the 32 bound using an actual local 18 estimate
for caps of foci and the code bound. -/
theorem alpha_le_32_via_code (D : Finset (Submodule Binary V))
    (hD : Submodule.IsSubspaceDesign 2 7 3 1 D) : (alphas D).card ≤ 32 := by
  by_cases h : 21 < (alphas D).card
  · have hs := Design.span_of_gt_21 hD (Finset.Subset.refl _) h
    have hc := Design.cap hD (Finset.Subset.refl _) hs
    exact card_le_32 hD.finrank_eq (alphas D) (zero_notMem_alphas D)
      (fun H hH => Design.cap_slice_le_18 hD (Finset.Subset.refl _) hc hH)
  · omega

/-- The two-step residual and sphere-packing proof of 28 points. Both
hypotheses on a cap of foci come from the block quotients of the design. -/
theorem alpha_le_28_via_code (D : Finset (Submodule Binary V))
    (hD : Submodule.IsSubspaceDesign 2 7 3 1 D) : (alphas D).card ≤ 28 := by
  by_cases h : 21 < (alphas D).card
  · have hs := Design.span_of_gt_21 hD (Finset.Subset.refl _) h
    exact card_le_28 hD.finrank_eq (alphas D) (zero_notMem_alphas D)
      (fun H hH => Design.spanning_slice_le_16 hD (Finset.Subset.refl _) hs hH)
  · omega

end BinaryFano
