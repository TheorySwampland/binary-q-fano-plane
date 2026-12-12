import AlphaPointBound.Definition

/-!
# Basic binary geometry

A point is its unique nonzero vector. First convert the exact containment
count for a two-space to a unique owner for every pair of distinct points.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V]
variable {p q x : V} {B C F : Submodule Binary V}

theorem mem_pt : x ∈ pt p ↔ x = 0 ∨ x = p := by
  rw [pt, Submodule.mem_span_singleton]
  constructor
  · rintro ⟨a, rfl⟩
    rcases binary_cases a with rfl | rfl <;> simp
  · rintro (rfl | rfl)
    · exact ⟨0, zero_smul _ _⟩
    · exact ⟨1, one_smul _ _⟩

theorem pt_le : pt p ≤ B ↔ p ∈ B := Submodule.span_singleton_le_iff_mem _ _

theorem dim_pt (hp : p ≠ 0) : dim (pt p) = 1 := finrank_span_singleton hp

theorem dim_snoc [FiniteDimensional Binary V] (hx : x ∉ F) :
    dim (F ⊔ pt x) = dim F + 1 := Submodule.finrank_sup_span_singleton hx

theorem extend [FiniteDimensional Binary V] (F : Submodule Binary V) {n : ℕ}
    (h : dim F ≤ n) (hv : n ≤ Module.finrank Binary V) :
    ∃ H : Submodule Binary V, F ≤ H ∧ dim H = n := by
  induction n, h using Nat.le_induction with
  | base => exact ⟨F, le_rfl, rfl⟩
  | succ n _ ih =>
    obtain ⟨H, hFH, hd⟩ := ih (by omega)
    obtain ⟨v, hv⟩ := H.exists_of_finrank_lt (hd.trans_lt (by omega))
    have hv' : v ∉ H := by simpa using hv 1 one_ne_zero
    exact ⟨H ⊔ pt v, hFH.trans le_sup_left, (dim_snoc hv').trans (congrArg (· + 1) hd)⟩

theorem dim_inf_hyperplane [FiniteDimensional Binary V] {n : ℕ}
    (hv : Module.finrank Binary V = n + 1) (hF : dim F = n) (hn : ¬ B ≤ F) :
    dim (B ⊓ F) + 1 = dim B := by
  have hlt : F < B ⊔ F := lt_of_le_of_ne le_sup_right
    (fun he => hn (he.symm ▸ le_sup_left))
  have hl : dim F < dim (B ⊔ F) := Submodule.finrank_lt_finrank_of_lt hlt
  have hu : dim (B ⊔ F) ≤ Module.finrank Binary V := Submodule.finrank_le _
  have hs : dim (B ⊔ F) + dim (B ⊓ F) = dim B + dim F :=
    Submodule.finrank_sup_add_finrank_inf_eq _ _
  omega

/-- Dimension bookkeeping for quotients, including quotients by blocks. -/
theorem dim_image_mkQ [FiniteDimensional Binary V] (h : F ≤ B) :
    dim (B.map F.mkQ) + dim F = dim B := by
  have hd := (F.mkQ.comp B.subtype).finrank_range_add_finrank_ker
  rw [LinearMap.range_comp, Submodule.range_subtype, LinearMap.ker_comp,
    Submodule.ker_mkQ, ← Submodule.finrank_map_subtype_eq B,
    Submodule.map_comap_subtype, inf_of_le_right h] at hd
  exact hd

theorem comap_mkQ_map (h : F ≤ B) :
    (B.map F.mkQ).comap F.mkQ = B :=
  Submodule.comap_map_eq_self (F.ker_mkQ.symm ▸ h)

theorem mkQ_mem_image (h : F ≤ B) : F.mkQ x ∈ B.map F.mkQ ↔ x ∈ B := by
  rw [← Submodule.mem_comap, comap_mkQ_map h]

theorem mkQ_image_le (h : F ≤ C) : B.map F.mkQ ≤ C.map F.mkQ ↔ B ≤ C := by
  rw [Submodule.map_le_iff_le_comap, comap_mkQ_map h]

theorem mkQ_eq_zero : F.mkQ x = 0 ↔ x ∈ F := by
  rw [← LinearMap.mem_ker, Submodule.ker_mkQ]

variable [Fintype V] {D : Finset (Submodule Binary V)}

theorem line_dim (hp : p ≠ 0) (hq : q ≠ 0) (hne : q ≠ p) :
    dim (pt p ⊔ pt q) = 2 := by
  rw [dim_snoc (show q ∉ pt p by simp [mem_pt, hq, hne]), dim_pt hp]

namespace Design

theorem owner (hD : Design D) (hp : p ≠ 0) (hq : q ≠ 0) (hne : q ≠ p) :
    ∃! B, B ∈ D ∧ p ∈ B ∧ q ∈ B := by
  have hc := hD.card_filter_le_eq (line_dim hp hq hne)
  obtain ⟨B, hb⟩ := Finset.card_eq_one.mp hc
  have hi (C : Submodule Binary V) : C ∈ D ∧ p ∈ C ∧ q ∈ C ↔ C = B := by
    rw [← Finset.mem_singleton, ← hb, Finset.mem_filter, sup_le_iff, pt_le, pt_le]
  exact ⟨B, (hi B).mpr rfl, fun C hC => (hi C).mp hC⟩

theorem unique (hD : Design D) (hB : B ∈ D) (hC : C ∈ D) (hp : p ≠ 0) (hq : q ≠ 0)
    (hne : q ≠ p) (hpB : p ∈ B) (hpC : p ∈ C) (hqB : q ∈ B) (hqC : q ∈ C) :
    B = C :=
  (hD.owner hp hq hne).unique ⟨hB, hpB, hqB⟩ ⟨hC, hpC, hqC⟩

theorem packing (hD : Design D) (hB : B ∈ D) (hC : C ∈ D) (hne : B ≠ C) :
    dim (B ⊓ C) ≤ 1 := by
  have hc : (points (B ⊓ C)).card ≤ 1 := by
    apply Finset.card_le_one.mpr
    intro p hp q hq
    obtain ⟨hp, hpB, hpC⟩ := mem_points.mp hp
    obtain ⟨hq, hqB, hqC⟩ := mem_points.mp hq
    exact Classical.byContradiction fun he => hne
      (hD.unique hB hC hp hq (Ne.symm he) hpB hpC hqB hqC)
  rw [card_points] at hc
  by_contra! hh
  have := Nat.pow_le_pow_right (n := 2) (by decide)
    (show 2 ≤ dim (B ⊓ C) by omega)
  omega

theorem join_dim (hD : Design D) (hB : B ∈ D) (hC : C ∈ D) (hne : B ≠ C)
    (hp : p ≠ 0) (hpB : p ∈ B) (hpC : p ∈ C) : dim (B ⊔ C) = 5 := by
  have hlo : dim (pt p) ≤ dim (B ⊓ C) :=
    Submodule.finrank_mono (pt_le.mpr ⟨hpB, hpC⟩)
  rw [dim_pt hp] at hlo
  have hhi := hD.packing hB hC hne
  have hs : dim (B ⊔ C) + dim (B ⊓ C) = dim B + dim C :=
    Submodule.finrank_sup_add_finrank_inf_eq B C
  have hb : dim B = 3 := hD.finrank_block hB
  have hc : dim C = 3 := hD.finrank_block hC
  omega

/-- The members of the derived design are lines and cover each quotient point once. -/
theorem derived_spread (hD : Design D) (hp : p ≠ 0) :
    Projectivization.IsSpread 2 (derived D p) := by
  refine ⟨⟨?_, ?_⟩, ?_⟩
  · rintro _ ⟨B, hB, hpB, rfl⟩
    have hd := dim_image_mkQ (pt_le.mpr hpB)
    rw [dim_pt hp, show dim B = 3 from hD.finrank_block hB] at hd
    change dim (B.map (pt p).mkQ) = 2
    omega
  · rintro _ ⟨B, hB, hpB, rfl⟩ _ ⟨C, hC, hpC, rfl⟩ hne
    apply Submodule.disjoint_def.mpr
    intro y hyB hyC
    obtain ⟨x, rfl⟩ := (pt p).mkQ_surjective y
    by_contra hn
    have hx := mt mkQ_eq_zero.mpr hn
    have hx' := mt mem_pt.mpr hx
    exact hne (congrArg (Submodule.map (pt p).mkQ) (hD.unique hB hC hp
      (fun h => hx' (.inl h)) (fun h => hx' (.inr h)) hpB hpC
      ((mkQ_mem_image (pt_le.mpr hpB)).mp hyB) ((mkQ_mem_image (pt_le.mpr hpC)).mp hyC)))
  · intro y hy
    obtain ⟨x, rfl⟩ := (pt p).mkQ_surjective y
    have hx := mt mem_pt.mpr (mt mkQ_eq_zero.mpr hy)
    obtain ⟨B, ⟨hB, hpB, hxB⟩, _⟩ :=
      hD.owner hp (show x ≠ 0 from fun h => hx (.inl h)) (fun h => hx (.inr h))
    exact ⟨B.map (pt p).mkQ, ⟨B, hB, hpB, rfl⟩, Submodule.mem_map.mpr ⟨x, hxB, rfl⟩⟩

end Design

end BinaryFano
