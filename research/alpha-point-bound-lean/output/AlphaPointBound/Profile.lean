import AlphaPointBound.Cap

/-!
# Hyperplane counts for caps of α points

A cap in a proper subspace of a six-space has size at most 16. Thus on
a spanning set of α points the local 19 bound applies without a maximizer:
either the slice spans, or the elementary cap bound suffices. We also
count the points of the slices through a fixed lower-dimensional space.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {D : Finset (Submodule Binary V)} {X : Finset V} {F H : Submodule Binary V}
variable {p : V}

/-- A set disjoint from its translate by any of its elements takes at most
half of the vectors of a positive-dimensional subspace. -/
theorem Cap.twice (h : Cap X) (hp : p ∈ X) (hf : ∀ x ∈ X, x ∈ F) :
    2 * X.card ≤ 2 ^ dim F := by
  have hdis : Disjoint X (X.image (p + ·)) := by
    apply Finset.disjoint_left.mpr
    intro x hx hm
    obtain ⟨y, hy, rfl⟩ := Finset.mem_image.mp hm
    exact h p hp y hy hx
  have hsub : X ∪ X.image (p + ·) ⊆ insert 0 (points F) := by
    intro x hx
    have hmem : x ∈ F := by
      rcases Finset.mem_union.mp hx with h | h
      · exact hf x h
      · obtain ⟨y, hy, rfl⟩ := Finset.mem_image.mp h
        exact F.add_mem (hf p hp) (hf y hy)
    by_cases hx0 : x = 0
    · exact Finset.mem_insert.mpr (.inl hx0)
    · exact Finset.mem_insert.mpr (.inr (mem_points.mpr ⟨hx0, hmem⟩))
  have hc := Finset.card_le_card hsub
  rw [Finset.card_union_of_disjoint hdis, Finset.card_image_of_injective _
    (show Function.Injective (fun x => p + x) from fun _ _ he => add_left_cancel he),
    Finset.card_insert_of_notMem (by simp), card_points] at hc
  have hpw : 0 < (2 : ℕ) ^ dim F := Nat.pow_pos (by decide)
  omega

theorem Design.cap_slice_le_19 (hD : Design D) (hX : X ⊆ alphas D)
    (hcap : Cap X) (hH : dim H = 6) : (X.filter (· ∈ H)).card ≤ 19 := by
  by_cases hs : Submodule.span Binary (slice X H : Set H) = ⊤
  · let K := hD.toSection H hH
    have hsub : slice X H ⊆ K.foci := hD.slice_focal hX hH
    have hf : Submodule.span Binary (K.foci : Set H) = ⊤ := by
      apply top_unique
      rw [← hs]
      exact Submodule.span_mono (Finset.coe_subset.mpr hsub)
    have h₁ := K.nonfocal_ge_44_of_spanning hH hf
    have h₂ := K.card_foci_add_nonfocal hH
    rw [← card_slice]
    exact (Finset.card_le_card hsub).trans (by omega)
  · obtain ⟨F, _, hd, hin⟩ := small_span hH hs
    by_contra! hn
    have hc : Cap (X.filter (· ∈ H)) := by
      intro x hx y hy hm
      exact hcap _ (Finset.mem_filter.mp hx).1 _ (Finset.mem_filter.mp hy).1
        (Finset.mem_filter.mp hm).1
    obtain ⟨p, hp⟩ := Finset.card_pos.mp (show 0 < (X.filter (· ∈ H)).card by omega)
    have hb := hc.twice (F := F) hp (fun x hx =>
      hin x (Finset.mem_filter.mp hx).1 (Finset.mem_filter.mp hx).2)
    have := Nat.pow_le_pow_right (n := 2) (by decide) hd
    omega

/-- A point inside F is counted by all hyperplanes through F. Every other
point is counted by the hyperplanes through the one-step extension. -/
theorem sum_over (hV : Module.finrank Binary V = 7) (X : Finset V)
    (F : Submodule Binary V) (hd : dim F ≤ 6) :
    ∑ H ∈ (hypers V).filter (F ≤ ·), (X.filter (· ∈ H)).card =
      X.card * (2 ^ (6 - dim F) - 1) + (X.filter (· ∈ F)).card * 2 ^ (6 - dim F) := by
  let U := (hypers V).filter (F ≤ ·)
  have hc (x : V) : (U.filter (x ∈ ·)).card =
      2 ^ (6 - dim F) - 1 + (if x ∈ F then 2 ^ (6 - dim F) else 0) := by
    have he : U.filter (x ∈ ·) = (hypers V).filter (F ⊔ pt x ≤ ·) := by
      ext G
      simp only [U, Finset.mem_filter, sup_le_iff, pt_le, and_assoc]
    rw [he, card_hypers_containing hV]
    split
    next hx =>
      rw [sup_of_le_left (pt_le.mpr hx), show 7 - dim F = 6 - dim F + 1 by omega, pow_succ]
      have : 0 < (2 : ℕ) ^ (6 - dim F) := Nat.pow_pos (by decide)
      omega
    next hx =>
      rw [dim_snoc hx, show 7 - (dim F + 1) = 6 - dim F by omega, add_zero]
  calc
    _ = ∑ x ∈ X, (U.filter (x ∈ ·)).card := by
      change (∑ H ∈ U, (X.filter (· ∈ H)).card) = _
      simp_rw [Finset.card_eq_sum_ones, Finset.sum_filter]
      exact Finset.sum_comm
    _ = _ := by
      rw [Finset.sum_congr rfl (fun x _ => hc x), Finset.sum_add_distrib,
        ← Finset.sum_filter, Finset.sum_const, Finset.sum_const, smul_eq_mul, smul_eq_mul]

theorem sum_through (hV : Module.finrank Binary V = 7) (X : Finset V) (hp : p ∈ X)
    (hp0 : p ≠ 0) (h0 : 0 ∉ X) :
    ∑ H ∈ (hypers V).filter (p ∈ ·), (X.filter (· ∈ H)).card = X.card * 31 + 32 := by
  have he : (hypers V).filter (p ∈ ·) = (hypers V).filter (pt p ≤ ·) :=
    Finset.filter_congr fun _ _ => pt_le.symm
  have hu : X.filter (· ∈ pt p) = {p} := by
    ext x
    rw [Finset.mem_filter, mem_pt, Finset.mem_singleton]
    exact ⟨fun h => h.2.resolve_left (fun hx => h0 (hx ▸ h.1)), by
      rintro rfl; exact ⟨hp, .inr rfl⟩⟩
  rw [he, sum_over hV X _ (by rw [dim_pt hp0]; decide), hu, dim_pt hp0, Finset.card_singleton]
  rfl

/-- A nonspanning slice of a cap of α points of size 28 has at most ten points. -/
theorem Design.small_slice (hD : Design D) (hX : X ⊆ alphas D) (hcap : Cap X)
    (hH : dim H = 6) (hs : Submodule.span Binary (slice X H : Set H) ≠ ⊤) :
    X.card + (X.filter (· ∈ H)).card ≤ 38 := by
  obtain ⟨W, hwh, hd, hin⟩ := small_span hH hs
  let W' := W.comap H.subtype
  have hw' : dim W' ≤ 5 := by
    have he : dim W' = dim W := (Submodule.finrank_map_subtype_eq H _).symm.trans
      (by rw [map_back hwh])
    omega
  obtain ⟨F', hwf, hf'⟩ := extend W' hw' (show 5 ≤ Module.finrank Binary H from (by decide : 5 ≤ 6).trans hH.ge)
  let F := F'.map H.subtype
  have hf : dim F = 5 := (Submodule.finrank_map_subtype_eq H _).trans hf'
  have hfh : F ≤ H := map_subtype_le _
  have hw : W ≤ F := (map_back hwh).symm.le.trans (Submodule.map_mono hwf)
  have he : X.filter (· ∈ F) = X.filter (· ∈ H) :=
    Finset.filter_congr fun x hx => ⟨fun h => hfh h, fun h => hw (hin x hx h)⟩
  let U := (hypers V).filter (F ≤ ·)
  have hh : H ∈ U := Finset.mem_filter.mpr ⟨mem_hypers.mpr hH, hfh⟩
  have hcard : U.card = 3 := card_hypers_over hD.finrank_eq F hf
  have hl := Finset.sum_le_sum (s := U.erase H) (fun G hG =>
    hD.cap_slice_le_19 hX hcap (mem_hypers.mp (Finset.mem_filter.mp
      (Finset.mem_erase.mp hG).2).1))
  rw [Finset.sum_const, smul_eq_mul, Finset.card_erase_of_mem hh, hcard] at hl
  have hsum := sum_over hD.finrank_eq X F (by omega)
  rw [← Finset.sum_erase_add _ _ hh, he, hf] at hsum
  omega

end BinaryFano
