import AlphaPointBound.Marked
import AlphaPointBound.Bound35

/-!
# At most 28 α points

The strengthened argument counts incidences of marked centers with
hyperplanes. It uses no assumption of a 16-focus bound, and no coding
bound on an auxiliary set. All incidence conditions come from the design.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]

/-- Two counts of the same marked-center incidences on a 29-point subset. -/
theorem Design.no_29 {D : Finset (Submodule Binary V)} (hD : Design D)
    {X : Finset V} (hX : X ⊆ alphas D) (hc : X.card = 29) : False := by
  have hcap := hD.cap hX (hD.span_of_gt_21 hX (by omega))
  have total :
      ∑ p ∈ X, ((hypers V).filter fun H => p ∈ centers D X H).card =
        ∑ H ∈ hypers V, (centers D X H).card := by
    have he (H : Submodule Binary V) : centers D X H = X.filter (· ∈ centers D X H) := by
      ext p
      simp only [Finset.mem_filter, mem_centers]
      tauto
    calc
      _ = ∑ H ∈ hypers V, (X.filter (· ∈ centers D X H)).card := by
        simp_rw [Finset.card_eq_sum_ones, Finset.sum_filter]
        exact Finset.sum_comm
      _ = _ := Finset.sum_congr rfl (fun H _ => congrArg Finset.card (he H).symm)
  have lower := Finset.sum_le_sum (s := X) fun _ hp => hD.many_sections hX hc hp
  have upper := Finset.sum_le_sum (s := hypers V) fun _ hh =>
    hD.centers_le_four hX hcap (mem_hypers.mp hh)
  rw [Finset.sum_const, smul_eq_mul, hc, total] at lower
  rw [Finset.sum_const, smul_eq_mul, card_hypers hD.finrank_eq] at upper
  exact (by decide : ¬ (29 : ℕ) * 18 ≤ 127 * 4) (lower.trans upper)

/-- Every binary q-Fano plane has at most 28 α points. -/
theorem alpha_le_28 (D : Finset (Submodule Binary V))
    (hD : Submodule.IsSubspaceDesign 2 7 3 1 D) : (alphas D).card ≤ 28 := by
  by_contra! hn
  obtain ⟨X, hX, hc⟩ := Finset.exists_subset_card_eq (show 29 ≤ (alphas D).card by omega)
  exact Design.no_29 hD hX hc

theorem nonAlpha_ge_99 (D : Finset (Submodule Binary V))
    (hD : Submodule.IsSubspaceDesign 2 7 3 1 D) : 99 ≤ (nonAlphas D).card := by
  have := alpha_le_28 D hD
  have := alpha_partition D hD
  omega

/-- The intermediate 32 bound is also a consequence of the incidence argument. -/
theorem alpha_le_32 (D : Finset (Submodule Binary V))
    (hD : Submodule.IsSubspaceDesign 2 7 3 1 D) : (alphas D).card ≤ 32 :=
  (alpha_le_28 D hD).trans (by decide)

theorem nonAlpha_ge_95 (D : Finset (Submodule Binary V))
    (hD : Submodule.IsSubspaceDesign 2 7 3 1 D) : 95 ≤ (nonAlphas D).card :=
  le_trans (by decide : 95 ≤ 99) (nonAlpha_ge_99 D hD)

theorem binary_q_fano_28 (D : Finset (Submodule (ZMod 2) (Fin 7 → ZMod 2)))
    (hD : Submodule.IsSubspaceDesign 2 7 3 1 D) :
    (alphas D).card ≤ 28 ∧ 99 ≤ (nonAlphas D).card :=
  ⟨alpha_le_28 D hD, nonAlpha_ge_99 D hD⟩

end BinaryFano
