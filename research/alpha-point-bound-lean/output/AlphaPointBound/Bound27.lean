import AlphaPointBound.Profile
import AlphaPointBound.WeightUpper
import AlphaPointBound.Bound28

/-!
# Excluding 28 points by weighting incidences

Fix 28 α points. A marked center has weight one plus the number of the
other chosen points on its internal blocks. At every center the total
weight over selected hyperplanes is at least 165. At each hyperplane the
upper bound is twice its slice size plus eight. These give 4620 and 4544.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {D : Finset (Submodule Binary V)} {X : Finset V} {p : V}

/-- Good lines are credited in all three overlying hyperplanes. -/
theorem Design.credit_good (hD : Design D) (hX : X ⊆ alphas D) (hp : p ∈ X) :
    (∑ l ∈ (planeLines D p).filter (Good X p), mass X p l) * 3 ≤ credit D X p := by
  have ha := mem_alphas.mp (hX hp)
  rw [← ha.weight_transfer hD (Good X p) (mass X p)]
  apply Finset.sum_le_sum_of_subset
  intro H hh
  obtain ⟨hh, hph, hg⟩ := Finset.mem_filter.mp hh
  exact Finset.mem_filter.mpr ⟨hh, mem_selected.mpr ⟨hp, hph, hg.1, .inr hg⟩⟩

/-- The exceptional case where all 21 blocks at p contain another chosen
point. At least 30 of the 63 slices through p must span, by their first
moment and the nonspanning bound of ten. -/
theorem Design.credit_full (hD : Design D) (hX : X ⊆ alphas D) (hc : X.card = 28)
    (hp : p ∈ X) (hall : ∀ B ∈ star D p, marks X p B ≠ 0) : 180 ≤ credit D X p := by
  have hcap := hD.cap hX (hD.span_of_gt_21 hX (by omega))
  have ha := mem_alphas.mp (hX hp)
  let T := (hypers V).filter (p ∈ ·)
  have ht : T.card = 63 := card_through hD.finrank_eq ha.1
  have hi (H : Submodule Binary V) (hh : H ∈ T) :
      (X.filter (· ∈ H)).card ≤ 10 + (if Spans X H then 9 else 0) := by
    have hd := mem_hypers.mp (Finset.mem_filter.mp hh).1
    split
    next _ => exact hD.cap_slice_le_19 hX hcap hd
    next hn =>
      have := hD.small_slice hX hcap hd hn
      omega
  have hu := Finset.sum_le_sum hi
  have hm : ∑ H ∈ T, (X.filter (· ∈ H)).card = X.card * 31 + 32 :=
    sum_through hD.finrank_eq X hp ha.1 (fun h => zero_notMem_alphas D (hX h))
  rw [hm, hc, Finset.sum_add_distrib, ← Finset.sum_filter, Finset.sum_const,
    Finset.sum_const, smul_eq_mul, smul_eq_mul, ht] at hu
  have ht' : 30 ≤ (T.filter (fun H => Spans X H)).card := by omega
  have hs (H : Submodule Binary V) (hh : H ∈ T.filter (fun H => Spans X H)) :
      p ∈ selected D X H ∧ 6 ≤ onPencil D X p H := by
    obtain ⟨hh, hspan⟩ := Finset.mem_filter.mp hh
    obtain ⟨hh, hph⟩ := Finset.mem_filter.mp hh
    have hd : (pencil D p H).card = 5 := hD.card_star_in ha.1 (mem_hypers.mp hh) hph
    have hpos (B : Submodule Binary V) (hb : B ∈ pencil D p H) : 0 < marks X p B :=
      Nat.pos_of_ne_zero (hall B (Finset.mem_filter.mp hb).1)
    constructor
    · refine mem_selected.mpr ⟨hp, hph, ?_, .inl hspan⟩
      rw [Rich, Finset.filter_true_of_mem hpos, hd]
      decide
    · have hl := Finset.sum_le_sum (s := pencil D p H)
        (fun B hb => show 1 ≤ marks X p B from hpos B hb)
      rw [Finset.sum_const, smul_eq_mul, hd] at hl
      unfold onPencil mass
      omega
  have hlo := Finset.sum_le_sum (s := T.filter (fun H => Spans X H)) (fun H hh => (hs H hh).2)
  rw [Finset.sum_const, smul_eq_mul] at hlo
  refine le_trans (show 180 ≤ (T.filter (fun H => Spans X H)).card * 6 by omega)
    (hlo.trans (Finset.sum_le_sum_of_subset ?_))
  intro H hh
  exact Finset.mem_filter.mpr ⟨(Finset.mem_filter.mp (Finset.mem_filter.mp hh).1).1,
    (hs H hh).1⟩

theorem Design.credit_28 (hD : Design D) (hX : X ⊆ alphas D) (hc : X.card = 28)
    (hp : p ∈ X) : 165 ≤ credit D X p := by
  by_cases hz : ∃ B ∈ star D p, marks X p B = 0
  · have ha := mem_alphas.mp (hX hp)
    have hs := hD.span_of_gt_21 hX (by omega)
    have hm := hD.sum_star ha.1 (X.erase p)
      (fun h => zero_notMem_alphas D (hX (Finset.mem_erase.mp h).2)) (by simp)
    rw [Finset.card_erase_of_mem hp, hc] at hm
    obtain ⟨B, hb, he⟩ := hz
    have hk : 1 ≤ ((star D p).filter (fun C => marks X p C = 0)).card :=
      Finset.card_pos.mpr ⟨B, Finset.mem_filter.mpr ⟨hb, he⟩⟩
    have h := Plane.weight_good_of_one (star D p) (planeLines D p) (marks X p)
      (hD.card_star ha.1) (ha.line_count hD) (fun _ => line_subset)
      (fun _ => hD.line_size) (fun _ => ha.line_degree hD)
      (fun _ h _ h' => ha.line_unique hD h h') (fun _ => hD.marks_le_two hX hs hp) hm hk
    have hl : 55 ≤ ∑ l ∈ (planeLines D p).filter (Good X p), mass X p l := by
      refine h.trans (Finset.sum_le_sum_of_subset ?_)
      intro l hl
      obtain ⟨hl, hm, hd⟩ := Finset.mem_filter.mp hl
      exact Finset.mem_filter.mpr ⟨hl, hm, hd⟩
    exact (Nat.mul_le_mul_right 3 hl).trans (hD.credit_good hX hp)
  · push Not at hz
    exact (by decide : 165 ≤ 180).trans (hD.credit_full hX hc hp hz)

/-- No subset of 28 α points exists. -/
theorem Design.no_28 (hD : Design D) (hX : X ⊆ alphas D) (hc : X.card = 28) : False := by
  have hcap := hD.cap hX (hD.span_of_gt_21 hX (by omega))
  have hl := Finset.sum_le_sum (s := X) (fun _ hp => hD.credit_28 hX hc hp)
  have hu := hD.weight_total hX hcap
  rw [Finset.sum_const, smul_eq_mul, hc] at hl
  rw [hc] at hu
  exact (by decide : ¬ 28 * 165 ≤ (2 : ℕ) * (28 * 63) + 127 * 8) (hl.trans hu)

theorem alpha_le_27 (D : Finset (Submodule Binary V))
    (hD : Submodule.IsSubspaceDesign 2 7 3 1 D) : (alphas D).card ≤ 27 := by
  by_contra! hn
  obtain ⟨X, hX, hc⟩ := Finset.exists_subset_card_eq (show 28 ≤ (alphas D).card by omega)
  exact Design.no_28 hD hX hc

theorem nonAlpha_ge_100 (D : Finset (Submodule Binary V))
    (hD : Submodule.IsSubspaceDesign 2 7 3 1 D) : 100 ≤ (nonAlphas D).card := by
  have := alpha_le_27 D hD
  have := alpha_partition D hD
  omega

theorem binary_q_fano_27 (D : Finset (Submodule (ZMod 2) (Fin 7 → ZMod 2)))
    (hD : Submodule.IsSubspaceDesign 2 7 3 1 D) :
    (alphas D).card ≤ 27 ∧ 100 ≤ (nonAlphas D).card :=
  ⟨alpha_le_27 D hD, nonAlpha_ge_100 D hD⟩

end BinaryFano
