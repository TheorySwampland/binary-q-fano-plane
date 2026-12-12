import AlphaPointBound.Focus
import AlphaPointBound.Hyperplane
import D5.S3.Geometry.FiniteGeometry.BinaryHyperplaneSections.SpanningFoci

/-!
# Maximum hyperplane sections

Only a maximizer must span. For a set that is itself contained in the
hyperplane, failure to span the hyperplane already implies the 31-point
bound. Maximality then transfers an intersection bound to every hyperplane.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]

/-- The points of `X` on `H`, as vectors of `H`. -/
noncomputable def slice (X : Finset V) (H : Submodule Binary V) : Finset H :=
  Finset.univ.filter fun x : H => (x : V) ∈ X

variable {D : Finset (Submodule Binary V)} {X : Finset V} {H : Submodule Binary V}

@[simp] theorem mem_slice {p : H} : p ∈ slice X H ↔ p.val ∈ X := by
  simp [slice]

theorem slice_image (X : Finset V) (H : Submodule Binary V) :
    (slice X H).image H.subtype = X.filter (· ∈ H) := by
  ext x
  constructor
  · intro h
    obtain ⟨y, hy, rfl⟩ := Finset.mem_image.mp h
    exact Finset.mem_filter.mpr ⟨mem_slice.mp hy, y.property⟩
  · intro h
    obtain ⟨hx, hh⟩ := Finset.mem_filter.mp h
    exact Finset.mem_image.mpr ⟨⟨x, hh⟩, mem_slice.mpr hx, rfl⟩

theorem card_slice (X : Finset V) (H : Submodule Binary V) :
    (slice X H).card = (X.filter (· ∈ H)).card := by
  rw [← slice_image, Finset.card_image_of_injective _ H.subtype_injective]

theorem Design.slice_focal (hD : Design D) (hX : X ⊆ alphas D) (hH : dim H = 6) :
    slice X H ⊆ (hD.toSection H hH).foci := by
  intro p hp
  exact (mem_alphas.mp (hX (mem_slice.mp hp))).focal hD hH p.property

/-- An ambient witness to a proper span in a section. -/
theorem small_span (hH : dim H = 6)
    (hs : Submodule.span Binary (slice X H : Set H) ≠ ⊤) :
    ∃ F : Submodule Binary V, F ≤ H ∧ dim F ≤ 5 ∧ ∀ x ∈ X, x ∈ H → x ∈ F := by
  let W := Submodule.span Binary (slice X H : Set H)
  have hd : dim W < dim (⊤ : Submodule Binary H) :=
    Submodule.finrank_lt_finrank_of_lt (lt_of_le_of_ne le_top hs)
  have ht : dim (⊤ : Submodule Binary H) = 6 := (finrank_top Binary H).trans hH
  refine ⟨W.map H.subtype, map_subtype_le _, ?_, ?_⟩
  · have hm : dim (W.map H.subtype) = dim W := Submodule.finrank_map_subtype_eq _ _
    omega
  · intro x hx hxH
    exact Submodule.mem_map.mpr ⟨⟨x, hxH⟩, Submodule.subset_span (mem_slice.mpr hx), rfl⟩

/-- A maximizer of intersection size spans if the whole set has over 31 points. -/
theorem maximum_spans (hV : Module.finrank Binary V = 7) (h0 : 0 ∉ X)
    (hbig : 31 < X.card) (hH : dim H = 6)
    (hmax : ∀ G : Submodule Binary V, dim G = 6 →
      (X.filter (· ∈ G)).card ≤ (X.filter (· ∈ H)).card) :
    Submodule.span Binary (slice X H : Set H) = ⊤ := by
  by_contra hs
  obtain ⟨F, hFH, hF, hin⟩ := small_span hH hs
  by_cases hall : ∀ x ∈ X, x ∈ H
  · have hsub : X ⊆ points F := fun x hx =>
      mem_points.mpr ⟨fun he => h0 (he ▸ hx), hin x hx (hall x hx)⟩
    have hc := Finset.card_le_card hsub
    rw [card_points] at hc
    have := Nat.pow_le_pow_right (n := 2) (by decide) hF
    omega
  · push Not at hall
    obtain ⟨x, hx, hxh⟩ := hall
    have hxF : x ∉ F := by
      -- Choosing a point outside H strictly enlarges the intersection.
      exact fun hxF => hxh (hFH hxF)
    have hd : dim (F ⊔ pt x) ≤ 6 := by rw [dim_snoc hxF]; omega
    obtain ⟨G, hle, hg⟩ := extend _ hd (by omega)
    have hFG : F ≤ G := le_sup_left.trans hle
    have hxg := pt_le.mp (show pt x ≤ G from le_sup_right.trans hle)
    have hlt : X.filter (· ∈ H) ⊂ X.filter (· ∈ G) := by
      refine ⟨?_, ?_⟩
      · intro y hy
        obtain ⟨hY, hyh⟩ := Finset.mem_filter.mp hy
        exact Finset.mem_filter.mpr ⟨hY, hFG (hin y hY hyh)⟩
      · intro hrev
        exact hxh (Finset.mem_filter.mp (hrev (Finset.mem_filter.mpr ⟨hx, hxg⟩))).2
    exact (Finset.card_lt_card hlt).not_ge (hmax G hg)

/-- The upstream spanning branch is used only for the maximizer. -/
theorem Design.alpha_intersections (hD : Design D) (hX : X ⊆ alphas D)
    (hbig : 31 < X.card) (G : Submodule Binary V) (hG : dim G = 6) :
    (X.filter (· ∈ G)).card ≤ 19 := by
  obtain ⟨H, hh, hmax⟩ := (hypers V).exists_max_image
    (fun H => (X.filter (· ∈ H)).card) ⟨G, mem_hypers.mpr hG⟩
  have hH := mem_hypers.mp hh
  have hs := maximum_spans hD.finrank_eq (fun h => zero_notMem_alphas D (hX h))
    hbig hH (fun H' h => hmax H' (mem_hypers.mpr h))
  let K := hD.toSection H hH
  have hsub : slice X H ⊆ K.foci := hD.slice_focal hX hH
  have hf : Submodule.span Binary (K.foci : Set H) = ⊤ := by
    apply top_unique
    rw [← hs]
    exact Submodule.span_mono (Finset.coe_subset.mpr hsub)
  have h₁ := K.nonfocal_ge_44_of_spanning hH hf
  have h₂ := K.card_foci_add_nonfocal hH
  apply (hmax G (mem_hypers.mpr hG)).trans
  rw [← card_slice]
  exact (Finset.card_le_card hsub).trans (by omega)

end BinaryFano
