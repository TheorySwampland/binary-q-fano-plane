import AlphaPointBound.Projection
import AlphaPointBound.PG3
import AlphaPointBound.Maximum
import D5.S3.Geometry.FiniteGeometry.BinaryHyperplaneSections.Bound42

/-!
# The cap and block bounds

If the α points span the ambient space, no three are collinear, and no
block contains four of them. In the nonspanning case the upstream bound
for an arbitrary hyperplane section already gives at most 21 α points.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V]

/-- For nonzero vectors over the binary field this is the cap condition. -/
def Cap (X : Finset V) : Prop := ∀ p ∈ X, ∀ q ∈ X, p + q ∉ X

variable [Fintype V] {D : Finset (Submodule Binary V)} {X : Finset V} {B : Submodule Binary V}
variable {p q r s : V}

theorem Design.alpha_slice_le_21 (hD : Design D) (hX : X ⊆ alphas D)
    (H : Submodule Binary V) (hH : dim H = 6) : (X.filter (· ∈ H)).card ≤ 21 := by
  let K := hD.toSection H hH
  have hc := K.card_foci_add_nonfocal hH
  have hl := Section.abstract_section_bound42 (V := H) hH K
  rw [← card_slice]
  have hb : K.foci.card ≤ 21 := by omega
  exact (Finset.card_le_card (hD.slice_focal hX hH)).trans hb

theorem Design.span_of_gt_21 (hD : Design D) (hX : X ⊆ alphas D) (hc : 21 < X.card) :
    Submodule.span Binary (X : Set V) = ⊤ := by
  by_contra hn
  let S := Submodule.span Binary (X : Set V)
  have hd : dim S < dim (⊤ : Submodule Binary V) :=
    Submodule.finrank_lt_finrank_of_lt (lt_of_le_of_ne le_top hn)
  have ht : dim (⊤ : Submodule Binary V) = 7 := (finrank_top Binary V).trans hD.finrank_eq
  obtain ⟨H, hSH, hH⟩ := extend S (n := 6) (by omega) (by rw [hD.finrank_eq]; decide)
  have hu := hD.alpha_slice_le_21 hX H hH
  rw [Finset.filter_true_of_mem (fun _ h => hSH (Submodule.subset_span h))] at hu
  omega

omit [Fintype V] in
theorem span_quotient (B : Submodule Binary V) (hs : Submodule.span Binary (X : Set V) = ⊤) :
    Submodule.span Binary (B.mkQ '' (X : Set V)) = ⊤ := by
  rw [← Submodule.map_span, hs, Submodule.map_top, Submodule.range_mkQ]

theorem Design.cap (hD : Design D) (hX : X ⊆ alphas D)
    (hs : Submodule.span Binary (X : Set V) = ⊤) : Cap X := by
  intro p hp q hq hr
  have ha := mem_alphas.mp (hX hp)
  have hb := mem_alphas.mp (hX hq)
  have hc := mem_alphas.mp (hX hr)
  have hpq : p ≠ q := by rintro rfl; exact hc.1 (binary_add_self _)
  have hpr : p ≠ p + q := fun he => hb.1 (add_left_cancel (he.symm.trans (add_zero p).symm))
  have hqr : q ≠ p + q := fun he => ha.1 (add_right_cancel (he.symm.trans (zero_add q).symm))
  obtain ⟨B, ⟨hB, hpb, hqb⟩, _⟩ := hD.owner ha.1 hb.1 hpq.symm
  have hrb := B.add_mem hpb hqb
  apply PG3.triple (hD.dim_block_quotient hB) (ha.rays_spread hD hB hpb)
    (hb.rays_spread hD hB hqb) (hc.rays_spread hD hB hrb) (rays_disjoint hD B hpq)
    (rays_disjoint hD B hpr) (rays_disjoint hD B hqr) _ (span_quotient B hs)
  rintro _ ⟨x, hx, rfl⟩ h0 l hl hxl m hm hxm n hn hxn
  exact (ray_test hD hB (mem_alphas.mp (hX hx)) (mt mkQ_eq_zero.mpr h0)
    ha.1 hb.1 hc.1 hpq hpr hqr hpb hqb hrb hl hxl hm hxm hn hxn).mpr rfl

/-- The quartet obstruction on one actual block, written with four named points. -/
theorem Design.no_four (hD : Design D) (hX : X ⊆ alphas D)
    (hs : Submodule.span Binary (X : Set V) = ⊤) (hB : B ∈ D)
    (hp : p ∈ X) (hq : q ∈ X) (hr : r ∈ X) (ht : s ∈ X)
    (hpq : p ≠ q) (hpr : p ≠ r) (hps : p ≠ s) (hqr : q ≠ r) (hqs : q ≠ s) (hrs : r ≠ s)
    (hpb : p ∈ B) (hqb : q ∈ B) (hrb : r ∈ B) (hsb : s ∈ B) : False := by
  have ha := mem_alphas.mp (hX hp)
  have hb := mem_alphas.mp (hX hq)
  have hc := mem_alphas.mp (hX hr)
  have hd := mem_alphas.mp (hX ht)
  have hcap := hD.cap hX hs
  apply PG3.quartet (hD.dim_block_quotient hB) (ha.rays_spread hD hB hpb)
    (hb.rays_spread hD hB hqb) (hc.rays_spread hD hB hrb) (hd.rays_spread hD hB hsb)
    (rays_disjoint hD B hpq) (rays_disjoint hD B hpr) (rays_disjoint hD B hps)
    (rays_disjoint hD B hqr) (rays_disjoint hD B hqs) (rays_disjoint hD B hrs)
    _ (span_quotient B hs)
  rintro _ ⟨x, hx, rfl⟩ h0 l hl hxl m hm hxm n hn hxn t ht' hxt
  have hax := mem_alphas.mp (hX hx)
  have hxb := mt mkQ_eq_zero.mpr h0
  refine ⟨?_, ?_, ?_, ?_⟩
  · rw [ray_test hD hB hax hxb ha.1 hb.1 hc.1 hpq hpr hqr hpb hqb hrb hl hxl hm hxm hn hxn]
    exact fun he => hcap p hp q hq (he.symm ▸ hr)
  · rw [ray_test hD hB hax hxb ha.1 hb.1 hd.1 hpq hps hqs hpb hqb hsb hl hxl hm hxm ht' hxt]
    exact fun he => hcap p hp q hq (he.symm ▸ ht)
  · rw [ray_test hD hB hax hxb ha.1 hc.1 hd.1 hpr hps hrs hpb hrb hsb hl hxl hn hxn ht' hxt]
    exact fun he => hcap p hp r hr (he.symm ▸ ht)
  · rw [ray_test hD hB hax hxb hb.1 hc.1 hd.1 hqr hqs hrs hqb hrb hsb hm hxm hn hxn ht' hxt]
    exact fun he => hcap q hq r hr (he.symm ▸ ht)

/-- The weight of B at p counts *other* chosen α points in B. -/
noncomputable def marks (X : Finset V) (p : V) (B : Submodule Binary V) :=
  ((X.erase p).filter (· ∈ B)).card

theorem Design.marks_le_two (hD : Design D) (hX : X ⊆ alphas D)
    (hs : Submodule.span Binary (X : Set V) = ⊤) (hp : p ∈ X) (hB : B ∈ star D p) :
    marks X p B ≤ 2 := by
  by_contra! hn
  obtain ⟨q, hq, r, hr, s, ht, hqr, hqs, hrs⟩ := Finset.two_lt_card.mp hn
  obtain ⟨hb, hpb⟩ := mem_star.mp hB
  obtain ⟨hq, hqb⟩ := Finset.mem_filter.mp hq
  obtain ⟨hr, hrb⟩ := Finset.mem_filter.mp hr
  obtain ⟨ht, hsb⟩ := Finset.mem_filter.mp ht
  obtain ⟨hqp, hq⟩ := Finset.mem_erase.mp hq
  obtain ⟨hrp, hr⟩ := Finset.mem_erase.mp hr
  obtain ⟨hsp, ht⟩ := Finset.mem_erase.mp ht
  exact hD.no_four hX hs hb hp hq hr ht hqp.symm hrp.symm hsp.symm hqr hqs hrs hpb hqb hrb hsb

theorem Design.block_cap (hD : Design D) (hX : X ⊆ alphas D)
    (hs : Submodule.span Binary (X : Set V) = ⊤) (hB : B ∈ D) :
    (X.filter (· ∈ B)).card ≤ 3 := by
  by_contra! hn
  obtain ⟨p, hp⟩ := Finset.card_pos.mp (show 0 < (X.filter (· ∈ B)).card by omega)
  obtain ⟨hpx, hpb⟩ := Finset.mem_filter.mp hp
  have hh := hD.marks_le_two hX hs hpx (mem_star.mpr ⟨hB, hpb⟩)
  have he : (X.erase p).filter (· ∈ B) = (X.filter (· ∈ B)).erase p := by
    ext x
    simp only [Finset.mem_filter, Finset.mem_erase, and_assoc]
  rw [marks, he, Finset.card_erase_of_mem hp] at hh
  omega

end BinaryFano
