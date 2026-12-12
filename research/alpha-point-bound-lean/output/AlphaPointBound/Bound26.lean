import AlphaPointBound.Bound27
import AlphaPointBound.HeavyLine
import AlphaPointBound.Plane26

/-!
# At most 26 α points

The extra geometry is a restriction on which pairs of large β-flats
can have a doubly marked block in common. The first and second moments
in the marked plane then give a lower bound on the credit at each point.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {D : Finset (Submodule Binary V)} {X : Finset V} {p : V}

/-- Each rich line is counted at least once. Each good line is counted
three times. Other lines contribute zero. -/
theorem Design.line_payment (hD : Design D) (hX : X ⊆ alphas D) (hc : X.card = 27)
    (hp : p ∈ X) (l : Finset (Submodule Binary V)) (hl : l ∈ planeLines D p) :
    Plane.bill (marks X p) l ≤
      ∑ H ∈ ((hypers V).filter fun H => p ∈ selected D X H).filter
        (fun H => pencil D p H = l), onPencil D X p H := by
  let T := ((hypers V).filter fun H => p ∈ selected D X H).filter
    (fun H => pencil D p H = l)
  have he (H : Submodule Binary V) (hh : H ∈ T) : onPencil D X p H = mass X p l := by
    rw [onPencil, (Finset.mem_filter.mp hh).2]
  rw [Finset.sum_congr rfl he, Finset.sum_const, smul_eq_mul, Plane.bill]
  split
  next hr =>
    apply Nat.mul_le_mul_right
    obtain ⟨F, hf, hfl⟩ := mem_planeLines.mp hl
    have hin (H : Submodule Binary V) (hh : dim H = 6) (hfh : F ≤ H)
        (ht : Spans X H ∨ Good X p l) : H ∈ T := by
      have heq : pencil D p H = l := (hf.star_eq hD hh hfh).symm.trans hfl
      refine Finset.mem_filter.mpr ⟨Finset.mem_filter.mpr ⟨mem_hypers.mpr hh,
        mem_selected.mpr ⟨hp, hfh hf.2.2.1, ?_⟩⟩, heq⟩
      rw [heq]
      exact ⟨hr, ht⟩
    split
    next hd =>
      rw [← card_hypers_over hD.finrank_eq F hf.1]
      apply Finset.card_le_card
      intro H hh
      obtain ⟨hh, hfh⟩ := Finset.mem_filter.mp hh
      exact hin H (mem_hypers.mp hh) hfh (.inr ⟨hr, hd⟩)
    next _ =>
      have hsum : 4 ≤ ∑ B ∈ l, marks X p B := by
        apply le_trans hr
        rw [Finset.card_filter]
        apply Finset.sum_le_sum
        intro B _
        split <;> omega
      have hlower : 5 ≤ (X.filter (· ∈ F)).card := by
        rw [hf.card_marks hD hX hp, hfl, mass]
        omega
      obtain ⟨H, hh, hfh, hs⟩ := hD.spanning_over hX hc hf.1 hlower
      exact Finset.card_pos.mpr ⟨H, hin H hh hfh (.inl hs)⟩
  next _ => exact Nat.zero_le _

theorem Design.credit_27 (hD : Design D) (hX : X ⊆ alphas D) (hc : X.card = 27)
    (hp : p ∈ X) : 165 ≤ credit D X p := by
  have ha := mem_alphas.mp (hX hp)
  have hs := hD.span_of_gt_21 hX (by omega)
  have hm := hD.sum_star ha.1 (X.erase p)
    (fun h => zero_notMem_alphas D (hX (Finset.mem_erase.mp h).2)) (by simp)
  rw [Finset.card_erase_of_mem hp, hc] at hm
  have h := Plane.weight_26 (star D p) (planeLines D p) (marks X p)
    (hD.card_star ha.1) (ha.line_count hD) (fun _ => line_subset)
    (fun _ => hD.line_size) (fun _ => ha.line_degree hD)
    (fun _ h _ h' => ha.line_unique hD h h') (fun _ => hD.marks_le_two hX hs hp) hm
    (hD.heavy_lines hX hc hp)
  refine h.trans ((Finset.sum_le_sum (hD.line_payment hX hc hp)).trans_eq ?_)
  let T := (hypers V).filter fun H => p ∈ selected D X H
  change (∑ l ∈ planeLines D p, ∑ H ∈ T.filter (fun H => pencil D p H = l),
    onPencil D X p H) = ∑ H ∈ T, onPencil D X p H
  simp_rw [Finset.sum_filter]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun H hH => ?_
  obtain ⟨hh, hm⟩ := Finset.mem_filter.mp hH
  obtain ⟨F, hf, hfh⟩ := ha.exists_beta hD (mem_hypers.mp hh) (mem_selected.mp hm).2.1
  have hl : pencil D p H ∈ planeLines D p :=
    mem_planeLines.mpr ⟨F, hf, hf.star_eq hD (mem_hypers.mp hh) hfh⟩
  simp [hl]

theorem Design.no_27 (hD : Design D) (hX : X ⊆ alphas D) (hc : X.card = 27) : False := by
  have hcap := hD.cap hX (hD.span_of_gt_21 hX (by omega))
  have hl := Finset.sum_le_sum (s := X) (fun _ hp => hD.credit_27 hX hc hp)
  have hu := hD.weight_total hX hcap
  rw [Finset.sum_const, smul_eq_mul, hc] at hl
  rw [hc] at hu
  exact (by decide : ¬ 27 * 165 ≤ (2 : ℕ) * (27 * 63) + 127 * 8) (hl.trans hu)

theorem alpha_le_26 (D : Finset (Submodule Binary V))
    (hD : Submodule.IsSubspaceDesign 2 7 3 1 D) : (alphas D).card ≤ 26 := by
  by_contra! hn
  obtain ⟨X, hX, hc⟩ := Finset.exists_subset_card_eq (show 27 ≤ (alphas D).card by omega)
  exact Design.no_27 hD hX hc

theorem nonAlpha_ge_101 (D : Finset (Submodule Binary V))
    (hD : Submodule.IsSubspaceDesign 2 7 3 1 D) : 101 ≤ (nonAlphas D).card := by
  have := alpha_le_26 D hD
  have := alpha_partition D hD
  omega

theorem binary_q_fano_26 (D : Finset (Submodule (ZMod 2) (Fin 7 → ZMod 2)))
    (hD : Submodule.IsSubspaceDesign 2 7 3 1 D) :
    (alphas D).card ≤ 26 ∧ 101 ≤ (nonAlphas D).card :=
  ⟨alpha_le_26 D hD, nonAlpha_ge_101 D hD⟩

end BinaryFano
