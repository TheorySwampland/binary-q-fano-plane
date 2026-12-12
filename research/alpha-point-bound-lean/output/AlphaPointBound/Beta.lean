import AlphaPointBound.Focus
import AlphaPointBound.Hyperplane

/-!
# β-flats at a fixed center

Two different star blocks determine their five-space. A star block meeting a
β-flat in a second point is internal to it. These facts describe how β-flats
fit together in the seven-dimensional design.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {D : Finset (Submodule Binary V)} {p q r x : V} {B C E F H : Submodule Binary V}

/-- All β-flats with a prescribed center. -/
noncomputable def flats (D : Finset (Submodule Binary V)) (p : V) :=
  Finset.univ.filter (Beta D p)

@[simp] theorem mem_flats : F ∈ flats D p ↔ Beta D p F := by simp [flats]

/-- In a binary three-space, three distinct noncollinear points span. -/
theorem block_le_of_three (hB : dim B = 3)
    (hp : p ≠ 0) (hq : q ≠ 0) (hr : r ≠ 0)
    (hpq : p ≠ q) (hpr : p ≠ r) (hqr : q ≠ r) (hr' : p + q ≠ r)
    (hpB : p ∈ B) (hqB : q ∈ B) (hrB : r ∈ B)
    (hpF : p ∈ F) (hqF : q ∈ F) (hrF : r ∈ F) : B ≤ F := by
  have hl := line_dim hp hq hpq.symm
  have hh : r ∉ pt p ⊔ pt q := by
    intro hin
    have hm := mem_points.mpr (show r ≠ 0 ∧ r ∈ pt p ⊔ pt q from ⟨hr, hin⟩)
    have ht := (isLine_points _ hl).eq_triple
      (mem_points.mpr ⟨hp, Submodule.mem_sup_left (Submodule.mem_span_singleton_self p)⟩)
      (mem_points.mpr ⟨hq, Submodule.mem_sup_right (Submodule.mem_span_singleton_self q)⟩) hpq
    rw [ht] at hm
    simp [Ne.symm hpr, Ne.symm hqr, Ne.symm hr'] at hm
  have he : (pt p ⊔ pt q) ⊔ pt r = B := by
    refine Submodule.eq_of_le_of_finrank_eq
      (sup_le (sup_le (pt_le.mpr hpB) (pt_le.mpr hqB)) (pt_le.mpr hrB)) ?_
    exact (dim_snoc hh).trans (by rw [hl]; exact hB.symm)
  exact he ▸ (sup_le (sup_le (pt_le.mpr hpF) (pt_le.mpr hqF)) (pt_le.mpr hrF))

namespace Design

/-- A block and a five-space sharing two points lie in a common hyperplane. -/
theorem common_hyper (hD : Design D) (hB : B ∈ D) (hF : dim F = 5)
    (hp : p ≠ 0) (hq : q ≠ 0) (hpq : p ≠ q)
    (hpb : p ∈ B) (hqb : q ∈ B) (hpf : p ∈ F) (hqf : q ∈ F) :
    ∃ H : Submodule Binary V, dim H = 6 ∧ B ≤ H ∧ F ≤ H := by
  have hle : pt p ⊔ pt q ≤ B ⊓ F :=
    sup_le (pt_le.mpr ⟨hpb, hpf⟩) (pt_le.mpr ⟨hqb, hqf⟩)
  have hdim : dim (pt p ⊔ pt q) ≤ dim (B ⊓ F) := Submodule.finrank_mono hle
  rw [line_dim hp hq hpq.symm] at hdim
  have hsum : dim (B ⊔ F) + dim (B ⊓ F) = dim B + dim F :=
    Submodule.finrank_sup_add_finrank_inf_eq B F
  have hb : dim B = 3 := hD.finrank_block hB
  obtain ⟨H, hh, hd⟩ := extend (B ⊔ F) (n := 6) (by omega)
    (by rw [hD.finrank_eq]; decide)
  exact ⟨H, hd, le_sup_left.trans hh, le_sup_right.trans hh⟩

end Design

namespace Beta

omit [Fintype V] in
theorem inside_star (hf : Beta D p F) : inside D F ⊆ star D p :=
  fun B hB => mem_star.mpr ⟨(mem_inside.mp hB).1, hf.2.2.2 B hB⟩

theorem join_eq (hf : Beta D p F) (hD : Design D)
    (hB : B ∈ inside D F) (hC : C ∈ inside D F) (hne : B ≠ C) : B ⊔ C = F := by
  have hd := hD.join_dim (mem_inside.mp hB).1 (mem_inside.mp hC).1 hne hf.2.1
    (hf.2.2.2 B hB) (hf.2.2.2 C hC)
  exact Submodule.eq_of_le_of_finrank_eq
    (sup_le (mem_inside.mp hB).2 (mem_inside.mp hC).2) (hd.trans hf.1.symm)

theorem owns (hf : Beta D p F) (hD : Design D)
    (hB : B ∈ star D p) (hx : x ∈ F) (hxb : x ∈ B) (hx0 : x ≠ 0) (hxp : x ≠ p) :
    B ≤ F := by
  obtain ⟨hb, hpb⟩ := mem_star.mp hB
  obtain ⟨H, hH, hBH, hFH⟩ :=
    hD.common_hyper hb hf.1 hf.2.1 hx0 hxp.symm hpb hxb hf.2.2.1 hx
  have hm : B ∈ inside D F := by
    rw [hf.star_eq hD hH hFH]
    exact Finset.mem_filter.mpr ⟨hB, hBH⟩
  exact (mem_inside.mp hm).2

theorem eq_of_two (hf : Beta D p F) (he : Beta D p E) (hD : Design D)
    (hB : B ∈ inside D F) (hC : C ∈ inside D F) (hne : B ≠ C)
    (hb : B ∈ inside D E) (hc : C ∈ inside D E) : F = E :=
  (hf.join_eq hD hB hC hne).symm.trans (he.join_eq hD hb hc hne)

theorem eq_of_inside (hf : Beta D p F) (he : Beta D p E) (hD : Design D)
    (h : inside D F = inside D E) : F = E := by
  obtain ⟨B, hb, C, hc, hne⟩ := Finset.one_lt_card.mp
    (show 1 < (inside D F).card by rw [hD.card_inside hf.1]; decide)
  exact hf.eq_of_two he hD hb hc hne (h ▸ hb) (h ▸ hc)

end Beta

/-- Hyperplanes through different β-flats at the same center are disjoint families. -/
theorem over_disjoint (hD : Design D) {S : Finset (Submodule Binary V)}
    (hS : S ⊆ flats D p) :
    (S : Set (Submodule Binary V)).PairwiseDisjoint
      (fun F => (hypers V).filter (F ≤ ·)) := by
  intro F hf E he hne
  apply Finset.disjoint_left.mpr
  intro H hfh heh
  obtain ⟨hh, hfh⟩ := Finset.mem_filter.mp hfh
  exact hne ((mem_flats.mp (hS hf)).eq_of_le (mem_flats.mp (hS he)) hD
    (mem_hypers.mp hh) hfh (Finset.mem_filter.mp heh).2)

theorem card_over (hD : Design D) {S : Finset (Submodule Binary V)}
    (hS : S ⊆ flats D p) :
    (S.biUnion (fun F => (hypers V).filter (F ≤ ·))).card = S.card * 3 := by
  rw [Finset.card_biUnion (over_disjoint hD hS),
    Finset.sum_congr rfl (fun F hf => card_hypers_over hD.finrank_eq F (mem_flats.mp (hS hf)).1)]
  simp

theorem IsAlpha.card_flats (ha : IsAlpha D p) (hD : Design D) :
    (flats D p).card = 21 := by
  have he : (flats D p).biUnion (fun F => (hypers V).filter (F ≤ ·)) =
      (hypers V).filter (p ∈ ·) := by
    ext H
    constructor
    · intro h
      obtain ⟨F, hf, hh⟩ := Finset.mem_biUnion.mp h
      obtain ⟨hh, hfh⟩ := Finset.mem_filter.mp hh
      exact Finset.mem_filter.mpr ⟨hh, hfh (mem_flats.mp hf).2.2.1⟩
    · intro h
      obtain ⟨hh, hpH⟩ := Finset.mem_filter.mp h
      obtain ⟨F, hf, hfh⟩ := ha.exists_beta hD (mem_hypers.mp hh) hpH
      exact Finset.mem_biUnion.mpr ⟨F, mem_flats.mpr hf, Finset.mem_filter.mpr ⟨hh, hfh⟩⟩
  have hs : (hypers V).filter (p ∈ ·) = (hypers V).filter (pt p ≤ ·) :=
    Finset.filter_congr fun _ _ => pt_le.symm
  have hc := congrArg Finset.card he
  rw [card_over hD (Finset.Subset.refl _), hs, card_hypers_containing hD.finrank_eq, dim_pt ha.1] at hc
  omega

end BinaryFano
