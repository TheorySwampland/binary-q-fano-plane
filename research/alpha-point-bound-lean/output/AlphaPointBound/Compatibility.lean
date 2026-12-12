import AlphaPointBound.Mass
import AlphaPointBound.Profile

/-!
# Equal differences in a spanning section

If four chosen points p,q,x,y have p+q=x+y, the two focal rows at p,q
agree on an internal block containing x and y. This relation uses the
linearity of the focal polarity on the span of the section.
-/

open Kurz42
open scoped Classical
open LinearMap (BilinForm)

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {D : Finset (Submodule Binary V)} {X : Finset V} {p q x y u : V}
variable {H F G J B C : Submodule Binary V}

theorem Beta.block_le (hf : Beta D p F) (hD : Design D)
    (hH : dim H = 6) (hfh : F ≤ H) (hb : B ∈ D) (hpb : p ∈ B) (hbh : B ≤ H) : B ≤ F := by
  have hm : B ∈ inside D F := by
    rw [hf.star_eq hD hH hfh]
    exact Finset.mem_filter.mpr ⟨mem_star.mpr ⟨hb, hpb⟩, hbh⟩
  exact (mem_inside.mp hm).2

theorem Design.equal_rows (hD : Design D) (hX : X ⊆ alphas D)
    (hh : dim H = 6) (hspan : Spans X H)
    (hx : x ∈ X) (hy : y ∈ X)
    (hs : p + q = x + y) (hc : C ∈ D) (hch : C ≤ H)
    (hxc : x ∈ C) (hyc : y ∈ C) (huc : u ∈ C)
    (hg : Beta D p G) (hj : Beta D q J) (hgh : G ≤ H) (hjh : J ≤ H) :
    u ∈ G ↔ u ∈ J := by
  let K := hD.toSection H hh
  have htop : Submodule.span Binary (K.foci : Set H) = ⊤ := by
    apply top_unique
    change Submodule.span Binary (slice X H : Set H) = ⊤ at hspan
    rw [← hspan]
    exact Submodule.span_mono (Finset.coe_subset.mpr (hD.slice_focal hX hh))
  obtain ⟨b, _, hpol⟩ := K.star_polarity hh htop
  let v : H := ⟨u, hch huc⟩
  have test {r : V} {E : Submodule Binary V} (hr : Beta D r E) (he : E ≤ H) :
      u ∈ E ↔ b (⟨r, he hr.2.2.1⟩ : H) v = 0 := by
    change v ∈ E.comap H.subtype ↔ _
    rw [hpol (hr.focus hD hh he), LinearMap.mem_ker]
  have hz {r : V} (hr : r ∈ X) (hrc : r ∈ C) : b (⟨r, hch hrc⟩ : H) v = 0 := by
    obtain ⟨E, he, heh⟩ := (mem_alphas.mp (hX hr)).exists_beta hD hh (hch hrc)
    exact (test he heh).mp (he.block_le hD hh heh hc hrc hch huc)
  have he : (⟨p, hgh hg.2.2.1⟩ : H) + ⟨q, hjh hj.2.2.1⟩ =
      (⟨x, hch hxc⟩ : H) + ⟨y, hch hyc⟩ := Subtype.ext hs
  have h := congrArg (fun z : H => b z v) he
  simp only [map_add, LinearMap.add_apply, hz hx hxc, hz hy hyc, zero_add] at h
  rw [test hg hgh, test hj hjh]
  have heq := add_right_cancel (h.trans
    (binary_add_self (b (⟨q, hjh hj.2.2.1⟩ : H) v)).symm)
  rw [heq]

/-- The mass on a β-flat counts its chosen points, with the center included. -/
theorem Beta.card_marks (hf : Beta D p F) (hD : Design D) (hX : X ⊆ alphas D)
    (hp : p ∈ X) : (X.filter (· ∈ F)).card = mass X p (inside D F) := by
  obtain ⟨H, hfh, hh⟩ := extend F (n := 6) (by rw [hf.1]; decide)
    (by rw [hD.finrank_eq]; decide)
  have he : pencil D p H = inside D F := (hf.star_eq hD hh hfh).symm
  have hm : markedPoints D X p H = X.filter (· ∈ F) := by
    ext x
    rw [markedPoints, he, Finset.mem_insert, Finset.mem_filter]
    constructor
    · rintro (rfl | h)
      · exact ⟨hp, hf.2.2.1⟩
      obtain ⟨B, hb, hxb⟩ := Finset.mem_biUnion.mp h
      obtain ⟨hx, hxb⟩ := Finset.mem_filter.mp hxb
      exact ⟨(Finset.mem_erase.mp hx).2, (mem_inside.mp hb).2 hxb⟩
    · rintro ⟨hx, hxf⟩
      by_cases hxp : x = p
      · exact .inl hxp
      have hx0 := (mem_alphas.mp (hX hx)).1
      obtain ⟨B, ⟨hb, hpb, hxb⟩, _⟩ := hD.owner hf.2.1 hx0 hxp
      have hbf := hf.owns hD (mem_star.mpr ⟨hb, hpb⟩) hxf hxb hx0 hxp
      exact .inr (Finset.mem_biUnion.mpr ⟨B, mem_inside.mpr ⟨hb, hbf⟩,
        Finset.mem_filter.mpr ⟨Finset.mem_erase.mpr ⟨hxp, hx⟩, hxb⟩⟩)
  rw [← hm, hD.markedPoints_card hX hp, onPencil, he]

theorem Beta.eleven (hf : Beta D p F) (hD : Design D) (hX : X ⊆ alphas D)
    (hs : Submodule.span Binary (X : Set V) = ⊤) (hp : p ∈ X) :
    (X.filter (· ∈ F)).card ≤ 11 := by
  have h := Finset.sum_le_sum (s := inside D F) fun _ hb =>
    hD.marks_le_two hX hs hp (hf.inside_star hb)
  rw [Finset.sum_const, smul_eq_mul, hD.card_inside hf.1] at h
  rw [hf.card_marks hD hX hp, mass]
  omega

/-- A useful rank computation for two different five-spaces above a four-space. -/
theorem between_eq (hW : dim F = 4) (hg : dim G = 5) (hj : dim J = 5)
    (hfg : F ≤ G) (hfj : F ≤ J) (hne : G ≠ J) : G ⊓ J = F := by
  have hlt : G ⊓ J < G := lt_of_le_of_ne inf_le_left (fun he =>
    hne (Submodule.eq_of_le_of_finrank_eq (he ▸ inf_le_right) (hg.trans hj.symm)))
  have ld : dim (G ⊓ J) < dim G := Submodule.finrank_lt_finrank_of_lt hlt
  have lo : dim F ≤ dim (G ⊓ J) := Submodule.finrank_mono (le_inf hfg hfj)
  exact (Submodule.eq_of_le_of_finrank_eq (le_inf hfg hfj) (by
    change dim F = dim (G ⊓ J)
    omega)).symm

end BinaryFano
