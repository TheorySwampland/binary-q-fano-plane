import AlphaPointBound.CapSection

/-!
# Sixteen chosen foci when blocks contain at most three

The block condition in this local lemma is proved for a spanning set of
α points of a genuine design by the four-spread obstruction. The cap
hypothesis enters separately in the bound on the full isotropic stars.
-/

open scoped Classical BigOperators
open LinearMap (BilinForm)
open BinaryFano

namespace Kurz42.Section

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable (K : Section V) (hV : Module.finrank Binary V = 6)
variable {A : Finset V} {b : BilinForm Binary V}

include hV in
/-- Every nonisotropic block accounts for at most one chosen focus and
every other block for at most three. The total point degree is five. -/
theorem cap_block_budget (hA : A ⊆ K.foci)
    (hblocks : ∀ B ∈ K.blocks, (A.filter (· ∈ B)).card ≤ 3)
    (ha : b.IsAlt) (hp : K.FocalPolarity b) :
    5 * A.card + 2 * (K.nonIsotropic b).card ≤ 135 := by
  have htotal : ∑ B ∈ K.blocks, (A.filter (· ∈ B)).card = A.card * 5 := by
    rw [← block_degree_sum]
    exact Finset.sum_const_nat (fun x hx =>
      K.regular x (mem_points.mp (K.foci_are_points hA hx)).1)
  have hlocal (B : Submodule Binary V) (hb : B ∈ K.blocks) :
      (A.filter (· ∈ B)).card + (if b.restrict B ≠ 0 then 2 else 0) ≤ 3 := by
    split
    next hi =>
      have hu : (A.filter (· ∈ B)).card ≤ 1 :=
        (Finset.card_le_card (Finset.filter_subset_filter _ hA)).trans
          (K.card_foci_in_nonIsotropic_le_one hV ha hp (Finset.mem_filter.mpr ⟨hb, hi⟩))
      omega
    next => exact (Nat.add_zero _).trans_le (hblocks B hb)
  have hu := Finset.sum_le_sum hlocal
  rw [Finset.sum_add_distrib, htotal, ← Finset.sum_filter, Finset.sum_const, smul_eq_mul,
    Finset.sum_const, smul_eq_mul, K.card_blocks hV] at hu
  change A.card * 5 + (K.nonIsotropic b).card * 2 ≤ 45 * 3 at hu
  omega

include hV in
/-- A local bound with both geometric hypotheses on the selected foci
explicit. It does not assert a bound on the entire focal set. -/
theorem cap_foci_le_16 (A : Finset V) (hA : A ⊆ K.foci) (hcap : Cap A)
    (hblocks : ∀ B ∈ K.blocks, (A.filter (· ∈ B)).card ≤ 3) : A.card ≤ 16 := by
  by_contra! hbig
  obtain ⟨b, ha, hnd, hp⟩ := K.cap_polarity hV hA hcap hbig
  have hfull := K.full_cap_le_four hV hcap ha hnd hp
  have hl := K.rootBlocks_lower hV hA ha hnd hp
  have hsub : (K.rootBlocks A b).card ≤ (K.nonIsotropic b).card := Finset.card_filter_le _ _
  have hu := K.cap_block_budget hV hA hblocks ha hp
  omega

end Kurz42.Section

namespace BinaryFano

open Kurz42

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {D : Finset (Submodule Binary V)} {X : Finset V} {H : Submodule Binary V}

/-- A spanning set of α points has at most sixteen points in each hyperplane.
Only the ambient set needs to span. -/
theorem Design.spanning_slice_le_16 (hD : Design D) (hX : X ⊆ alphas D)
    (hs : Submodule.span Binary (X : Set V) = ⊤) (hH : dim H = 6) :
    (X.filter (· ∈ H)).card ≤ 16 := by
  rw [← card_slice]
  apply (hD.toSection H hH).cap_foci_le_16 hH _ (hD.slice_focal hX hH)
  · intro p hp q hq h
    exact hD.cap hX hs _ (mem_slice.mp hp) _ (mem_slice.mp hq) (mem_slice.mp h)
  · intro U hU
    refine le_trans ?_ (hD.block_cap hX hs (mem_restricted.mp hU))
    refine Finset.card_le_card_of_injOn H.subtype ?_ H.subtype_injective.injOn
    intro x hx
    obtain ⟨hxS, hxU⟩ := Finset.mem_filter.mp hx
    exact Finset.mem_filter.mpr ⟨mem_slice.mp hxS, mem_map_subtype.mpr hxU⟩

end BinaryFano
