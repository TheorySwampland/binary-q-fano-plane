import AlphaPointBound.Mass
import AlphaPointBound.StarWeight

/-!
# Upper bound on the weighted incidence sum

For a spanning slice count the actual marked points in the star, using
the orthogonal-complement bound. Otherwise at most one center contributes.
The same upper estimate works for any cap of chosen α points.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {D : Finset (Submodule Binary V)} {X : Finset V} {H : Submodule Binary V}

theorem Design.onPencil_le_companions (hD : Design D) (hX : X ⊆ alphas D)
    (hH : dim H = 6) (x : H) (hx : x.val ∈ X) :
    onPencil D X x.val H ≤ ((hD.toSection H hH).companions (slice X H) x).card := by
  let K := hD.toSection H hH
  let C := K.companions (slice X H) x
  have hsub : markedPoints D X x.val H ⊆ C.image H.subtype := by
    intro y hy
    obtain ⟨hyX, hyH⟩ := Finset.mem_filter.mp (markedPoints_subset hx x.property hy)
    refine Finset.mem_image.mpr ⟨⟨y, hyH⟩, Section.mem_companions.mpr
      ⟨mem_slice.mpr hyX, ?_⟩, rfl⟩
    rcases Finset.mem_insert.mp hy with he | hy
    · have hx0 : x ≠ 0 := fun h => (mem_alphas.mp (hX hx)).1 (congrArg Subtype.val h)
      obtain ⟨B, hB⟩ := Finset.card_pos.mp (show 0 < (K.blocks.filter (x ∈ ·)).card by
        rw [K.regular x hx0]; decide)
      obtain ⟨hb, hxb⟩ := Finset.mem_filter.mp hB
      have heq : (⟨y, hyH⟩ : H) = x := Subtype.ext he
      exact ⟨B, hb, hxb, heq.symm ▸ hxb⟩
    · obtain ⟨B, hB, hy⟩ := Finset.mem_biUnion.mp hy
      obtain ⟨hb, hbh⟩ := Finset.mem_filter.mp hB
      obtain ⟨hb, hxb⟩ := mem_star.mp hb
      refine ⟨B.comap H.subtype, mem_restricted.mpr ?_, hxb, (Finset.mem_filter.mp hy).2⟩
      rw [map_back hbh]
      exact hb
  have hc := Finset.card_le_card hsub
  rw [hD.markedPoints_card hX hx, Finset.card_image_of_injective _ H.subtype_injective] at hc
  exact hc

theorem Design.weight_slice (hD : Design D) (hX : X ⊆ alphas D) (hcap : Cap X)
    (hH : dim H = 6) :
    ∑ p ∈ selected D X H, onPencil D X p H ≤ 2 * (X.filter (· ∈ H)).card + 8 := by
  let S := selected D X H
  have hsub (p : V) (hp : p ∈ S) : p ∈ X ∧ p ∈ H ∧ Rich X p (pencil D p H) := by
    obtain ⟨hx, hh, hr, _⟩ := mem_selected.mp hp
    exact ⟨hx, hh, hr⟩
  by_cases hs : Spans X H
  · let K := hD.toSection H hH
    let T := slice S H
    have hi : T.image H.subtype = S :=
      (slice_image S H).trans (Finset.filter_true_of_mem (fun x hx => (hsub x hx).2.1))
    have hm : ∑ p ∈ T, (K.companions (slice X H) p).card ≤ 2 * (slice X H).card + 8 := by
      apply K.star_weight hH (slice X H) T (hD.slice_focal hX hH) hs
      · intro x hx y hy hm
        exact hcap _ (mem_slice.mp hx) _ (mem_slice.mp hy) (mem_slice.mp hm)
      · exact fun x hx => mem_slice.mpr (hsub x (mem_slice.mp hx)).1
      · intro x hx
        exact rich_restrict (X := X) hD hH x (hsub x.val (mem_slice.mp hx)).2.2
    rw [card_slice] at hm
    refine le_trans ?_ hm
    change ∑ p ∈ S, onPencil D X p H ≤ _
    conv_lhs => rw [← hi, Finset.sum_image H.subtype_injective.injOn]
    exact Finset.sum_le_sum (fun x hx => hD.onPencil_le_companions hX hH x
      (hsub x.val (mem_slice.mp hx)).1)
  · obtain ⟨F, _, hd, hin⟩ := small_span hH hs
    have hf (p : V) (hp : p ∈ S) : Beta D p F := by
      obtain ⟨hx, hh, _, h⟩ := mem_selected.mp hp
      exact center_beta hD hX hcap hd hin (mem_centers.mpr ⟨hx, hh, h.resolve_left hs⟩)
    have hu : S.card ≤ 1 := Finset.card_le_one.mpr
      (fun p hp q hq => (hf p hp).center_unique (hf q hq) hD)
    have hl := Finset.sum_le_sum (s := S) (fun p hp =>
      hD.pencil_le hX (hsub p hp).1 (hsub p hp).2.1)
    rw [Finset.sum_const, smul_eq_mul] at hl
    exact hl.trans ((Nat.mul_le_mul_right _ hu).trans (by omega))

theorem card_through (hV : Module.finrank Binary V = 7) {p : V} (hp : p ≠ 0) :
    ((hypers V).filter (p ∈ ·)).card = 63 := by
  have hi : (hypers V).filter (p ∈ ·) = (hypers V).filter (pt p ≤ ·) :=
    Finset.filter_congr fun _ _ => pt_le.symm
  rw [hi, card_hypers_containing hV, dim_pt hp]
  decide

theorem sum_slices (hV : Module.finrank Binary V = 7) (h0 : 0 ∉ X) :
    ∑ H ∈ hypers V, (X.filter (· ∈ H)).card = X.card * 63 := by
  calc
    _ = ∑ p ∈ X, ((hypers V).filter (p ∈ ·)).card := by
      simp_rw [Finset.card_eq_sum_ones, Finset.sum_filter]
      exact Finset.sum_comm
    _ = _ := by
      rw [Finset.sum_congr rfl (fun p hp => card_through hV (p := p)
        (fun he => h0 (he ▸ hp))), Finset.sum_const, smul_eq_mul]

/-- The total mass credited to a fixed center over all its selected hyperplanes. -/
noncomputable def credit (D : Finset (Submodule Binary V)) (X : Finset V) (p : V) :=
  ∑ H ∈ (hypers V).filter (fun H => p ∈ selected D X H), onPencil D X p H

theorem Design.weight_total (hD : Design D) (hX : X ⊆ alphas D) (hcap : Cap X) :
    ∑ p ∈ X, credit D X p ≤ 2 * (X.card * 63) + 127 * 8 := by
  have he (H : Submodule Binary V) : selected D X H = X.filter (· ∈ selected D X H) := by
    ext p
    simp only [Finset.mem_filter, mem_selected]
    tauto
  calc
    _ = ∑ H ∈ hypers V, ∑ p ∈ selected D X H, onPencil D X p H := by
      unfold credit
      simp_rw [Finset.sum_filter]
      rw [Finset.sum_comm]
      apply Finset.sum_congr rfl
      intro H _
      rw [← Finset.sum_filter, ← he]
    _ ≤ ∑ H ∈ hypers V, (2 * (X.filter (· ∈ H)).card + 8) :=
      Finset.sum_le_sum (fun H hh => hD.weight_slice hX hcap (mem_hypers.mp hh))
    _ = _ := by
      rw [Finset.sum_add_distrib, ← Finset.mul_sum, sum_slices hD.finrank_eq
        (fun hz => zero_notMem_alphas D (hX hz)), Finset.sum_const, smul_eq_mul,
        card_hypers hD.finrank_eq]

end BinaryFano
