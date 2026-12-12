import AlphaPointBound.Profile
import AlphaPointBound.Mass

/-!
# Finding spanning hyperplanes through a five-space

The three hyperplanes over a five-space count points on it three times
and all remaining points once. For a 27-point cap of α points each
nonspanning slice has size at most eleven. These two facts give a short
test for a spanning hyperplane, including when one hyperplane is excluded.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {D : Finset (Submodule Binary V)} {X : Finset V}
variable {W F G J H : Submodule Binary V}

/-- If both other slices over `F` fail to span, their upper bounds force a
lower bound on the distinguished slice. This holds for any cap of α points. -/
theorem Design.two_nonspanning (hD : Design D) (hX : X ⊆ alphas D) (hcap : Cap X)
    (hf : dim F = 5) (hh : dim H = 6) (hfh : F ≤ H)
    (hns : ∀ H' : Submodule Binary V, dim H' = 6 → F ≤ H' → H' ≠ H → ¬ Spans X H') :
    3 * X.card + 2 * (X.filter (· ∈ F)).card ≤ 76 + (X.filter (· ∈ H)).card := by
  let U := (hypers V).filter (F ≤ ·)
  have hm : H ∈ U := Finset.mem_filter.mpr ⟨mem_hypers.mpr hh, hfh⟩
  have hu : U.card = 3 := card_hypers_over hD.finrank_eq F hf
  have hbound (H' : Submodule Binary V) (hm' : H' ∈ U.erase H) :
      X.card + (X.filter (· ∈ H')).card ≤ 38 := by
    obtain ⟨hne, hH'⟩ := Finset.mem_erase.mp hm'
    obtain ⟨hH', hFH'⟩ := Finset.mem_filter.mp hH'
    have hd := mem_hypers.mp hH'
    exact hD.small_slice hX hcap hd (hns H' hd hFH' hne)
  have hc := Finset.sum_le_sum hbound
  rw [Finset.sum_add_distrib, Finset.sum_const, smul_eq_mul, Finset.sum_const, smul_eq_mul,
    Finset.card_erase_of_mem hm, hu] at hc
  have hs := sum_over hD.finrank_eq X F (by omega)
  rw [← Finset.sum_erase_add _ _ hm, hf] at hs
  omega

/-- Any five-space containing at least five of 27 α points lies in a
hyperplane spanned by the selected points on it. -/
theorem Design.spanning_over (hD : Design D) (hX : X ⊆ alphas D) (hc : X.card = 27)
    (hf : dim F = 5) (hl : 5 ≤ (X.filter (· ∈ F)).card) :
    ∃ H : Submodule Binary V, dim H = 6 ∧ F ≤ H ∧ Spans X H := by
  have hcap := hD.cap hX (hD.span_of_gt_21 hX (by omega))
  by_contra hn
  obtain ⟨H, hfh, hh⟩ := extend F (n := 6) (by omega) (by rw [hD.finrank_eq]; decide)
  have hns (Y : Submodule Binary V) (hy : dim Y = 6) (hfy : F ≤ Y) : ¬ Spans X Y :=
    fun hs => hn ⟨Y, hy, hfy, hs⟩
  have hhigh := hD.two_nonspanning hX hcap hf hh hfh (fun Y hy hfy _ => hns Y hy hfy)
  have hlow := hD.small_slice hX hcap hh (hns H hh hfh)
  omega

/-- Five cap points in a four-space force every subspace containing those
points to contain the four-space. -/
theorem Cap.four_le (hcap : Cap X) (hw : dim W = 4)
    (hl : 5 ≤ (X.filter (· ∈ W)).card) (ht : ∀ x ∈ X, x ∈ W → x ∈ F) : W ≤ F := by
  have hs : Cap (X.filter (· ∈ W)) := by
    intro p hp q hq h
    exact hcap p (Finset.mem_filter.mp hp).1 q (Finset.mem_filter.mp hq).1
      (Finset.mem_filter.mp h).1
  obtain ⟨p, hp⟩ := Finset.card_pos.mp (show 0 < (X.filter (· ∈ W)).card by omega)
  have hc := hs.twice (F := W ⊓ F) hp (fun x hx => by
    obtain ⟨hxX, hxW⟩ := Finset.mem_filter.mp hx
    exact ⟨hxW, ht x hxX hxW⟩)
  by_contra hn
  have hd : dim (W ⊓ F) < dim W := Submodule.finrank_lt_finrank_of_lt (inf_lt_left.mpr hn)
  have := Nat.pow_le_pow_right (n := 2) (by decide) (show dim (W ⊓ F) ≤ 3 by omega)
  omega

/-- Two distinct five-spaces through a common four-space intersect exactly in it. -/
private theorem five_inf (hw : dim W = 4) (hf : dim F = 5) (hg : dim G = 5)
    (hwf : W ≤ F) (hwg : W ≤ G) (hfg : F ≠ G) : F ⊓ G = W := by
  have hn : ¬ F ≤ G := fun h => hfg (Submodule.eq_of_le_of_finrank_eq h (hf.trans hg.symm))
  have hd : dim (F ⊓ G) < dim F := Submodule.finrank_lt_finrank_of_lt (inf_lt_left.mpr hn)
  exact (Submodule.eq_of_le_of_finrank_le (le_inf hwf hwg)
    (show dim (F ⊓ G) ≤ dim W by omega)).symm

/-- The three different intermediate five-spaces cover the whole six-space. -/
theorem cover_six (hw : dim W = 4) (hh : dim H = 6)
    (hf : dim F = 5) (hg : dim G = 5) (hj : dim J = 5)
    (hwf : W ≤ F) (hwg : W ≤ G) (hwj : W ≤ J)
    (hfh : F ≤ H) (hgh : G ≤ H) (hjh : J ≤ H)
    (hfg : F ≠ G) (hfj : F ≠ J) (hgj : G ≠ J) :
    points H = points F ∪ points G ∪ points J := by
  have h₁ := Finset.card_union_add_card_inter (points F) (points G)
  have h₂ := Finset.card_union_add_card_inter (points F ∪ points G) (points J)
  rw [← points_inf, five_inf hw hf hg hwf hwg hfg, card_points, card_points, card_points,
    hf, hg, hw] at h₁
  rw [Finset.union_inter_distrib_right, ← points_inf, ← points_inf,
    five_inf hw hf hj hwf hwj hfj, five_inf hw hg hj hwg hwj hgj, Finset.union_idempotent,
    card_points J, card_points W, hj, hw] at h₂
  symm
  refine Finset.eq_of_subset_of_card_le (Finset.union_subset
    (Finset.union_subset (points_mono hfh) (points_mono hgh)) (points_mono hjh)) ?_
  rw [card_points, hh]
  omega

/-- If a point outside `H` gives a nonspanning extension of `F`, the common
four-space already accounts for all the selected points of `F`. -/
private theorem no_further_points (hcap : Cap X) (hw : dim W = 4)
    (hl : 5 ≤ (X.filter (· ∈ W)).card) (hf : dim F = 5) (hwf : W ≤ F) (hfh : F ≤ H)
    (hns : ∀ H' : Submodule Binary V, dim H' = 6 → F ≤ H' → H' ≠ H → ¬ Spans X H')
    {a : V} (ha : a ∈ X) (hah : a ∉ H) :
    ∀ x ∈ X, x ∈ F → x ∈ W := by
  let Y := F ⊔ pt a
  have hfy : F ≤ Y := le_sup_left
  have hay : a ∈ Y := pt_le.mp (show pt a ≤ Y from le_sup_right)
  have haf : a ∉ F := fun h => hah (hfh h)
  have hy : dim Y = 6 := by rw [show Y = F ⊔ pt a from rfl, dim_snoc haf, hf]
  have hne : Y ≠ H := fun e => hah (e ▸ hay)
  obtain ⟨T, _, hd, hin⟩ := small_span hy (hns Y hy hfy hne)
  have hwt := hcap.four_le hw hl (F := T) (fun x hx hxw => hin x hx (hfy (hwf hxw)))
  have hlt : F ⊓ T < T := inf_lt_right.mpr (fun h => haf (h (hin a ha hay)))
  have hdim : dim (F ⊓ T) < dim T := Submodule.finrank_lt_finrank_of_lt hlt
  have he : W = F ⊓ T := Submodule.eq_of_le_of_finrank_le (le_inf hwf hwt)
    (show dim (F ⊓ T) ≤ dim W by omega)
  intro x hx hxf
  rw [he]
  exact ⟨hxf, hin x hx (hfy hxf)⟩

/-- Over a four-space with at least six chosen α points, one may exclude
the indicated hyperplane when both other five-spaces in it have size at most
eleven on the chosen set. -/
theorem Design.spanning_other (hD : Design D) (hX : X ⊆ alphas D) (hc : X.card = 27)
    (hw : dim W = 4) (hl : 6 ≤ (X.filter (· ∈ W)).card) (hh : dim H = 6)
    (hf : dim F = 5) (hg : dim G = 5) (hj : dim J = 5)
    (hwf : W ≤ F) (hwg : W ≤ G) (hwj : W ≤ J) (hfh : F ≤ H) (hgh : G ≤ H) (hjh : J ≤ H)
    (hfg : F ≠ G) (hfj : F ≠ J) (hgj : G ≠ J)
    (hxg : (X.filter (· ∈ G)).card ≤ 11) (hxj : (X.filter (· ∈ J)).card ≤ 11) :
    ∃ H' : Submodule Binary V, dim H' = 6 ∧ F ≤ H' ∧ H' ≠ H ∧ Spans X H' := by
  have hcap := hD.cap hX (hD.span_of_gt_21 hX (by omega))
  by_contra hn
  have hns (Y : Submodule Binary V) (hy : dim Y = 6) (hfy : F ≤ Y) (hne : Y ≠ H) :
      ¬ Spans X Y := fun hs => hn ⟨Y, hy, hfy, hne, hs⟩
  have hhigh := hD.two_nonspanning hX hcap hf hh hfh hns
  have hWF : (X.filter (· ∈ W)).card ≤ (X.filter (· ∈ F)).card :=
    Finset.card_le_card (Finset.monotone_filter_right X fun _ _ h => hwf h)
  obtain ⟨a, ha, hah⟩ : ∃ a ∈ X, a ∉ H := by
    by_contra! hall
    have h := hD.alpha_slice_le_21 hX H hh
    rw [Finset.filter_true_of_mem hall] at h
    omega
  have hwonly := no_further_points hcap hw (by omega) hf hwf hfh hns ha hah
  have hcover := cover_six hw hh hf hg hj hwf hwg hwj hfh hgh hjh hfg hfj hgj
  have hsub : X.filter (· ∈ H) ⊆ X.filter (· ∈ G) ∪ X.filter (· ∈ J) := by
    intro x hx
    obtain ⟨hxX, hxH⟩ := Finset.mem_filter.mp hx
    have hxp : x ∈ points H := mem_points.mpr ⟨(mem_alphas.mp (hX hxX)).1, hxH⟩
    rw [hcover, Finset.mem_union, Finset.mem_union] at hxp
    apply Finset.mem_union.mpr
    rcases hxp with (h | h) | h
    · exact .inl (Finset.mem_filter.mpr ⟨hxX, hwg (hwonly x hxX (mem_points.mp h).2)⟩)
    · exact .inl (Finset.mem_filter.mpr ⟨hxX, (mem_points.mp h).2⟩)
    · exact .inr (Finset.mem_filter.mpr ⟨hxX, (mem_points.mp h).2⟩)
  have hmeet : X.filter (· ∈ W) ⊆ X.filter (· ∈ G) ∩ X.filter (· ∈ J) := by
    intro x hx
    obtain ⟨hxX, hxW⟩ := Finset.mem_filter.mp hx
    exact Finset.mem_inter.mpr ⟨Finset.mem_filter.mpr ⟨hxX, hwg hxW⟩,
      Finset.mem_filter.mpr ⟨hxX, hwj hxW⟩⟩
  have hu := Finset.card_le_card hsub
  have hi := Finset.card_le_card hmeet
  have he := Finset.card_union_add_card_inter (X.filter (· ∈ G)) (X.filter (· ∈ J))
  omega

end BinaryFano
