import AlphaPointBound.Cap
import AlphaPointBound.DerivedPlane
import AlphaPointBound.Star

/-!
# Marked lines and marked centers

A line in the plane of a chosen α point is good if at least four blocks
carry another chosen point, with at least two carrying two other points.
The second test controls hyperplanes on which the chosen points fail to span.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {D : Finset (Submodule Binary V)} {X S : Finset V}
variable {B F H : Submodule Binary V} {p : V}

def Rich (X : Finset V) (p : V) (l : Finset (Submodule Binary V)) : Prop :=
  4 ≤ (l.filter fun B => 0 < marks X p B).card

def Good (X : Finset V) (p : V) (l : Finset (Submodule Binary V)) : Prop :=
  Rich X p l ∧ 2 ≤ (l.filter fun B => marks X p B = 2).card

noncomputable def centers (D : Finset (Submodule Binary V)) (X : Finset V)
    (H : Submodule Binary V) : Finset V :=
  X.filter fun p => p ∈ H ∧ Good X p (pencil D p H)

omit [Fintype V] in
@[simp] theorem mem_centers :
    p ∈ centers D X H ↔ p ∈ X ∧ p ∈ H ∧ Good X p (pencil D p H) := Finset.mem_filter

/-- The other 28 points give exactly 28 marks, each block receiving at most two. -/
theorem Design.good_lines (hD : Design D) (hX : X ⊆ alphas D)
    (hc : X.card = 29) (hp : p ∈ X) :
    6 ≤ ((planeLines D p).filter (Good X p)).card := by
  have hs := hD.span_of_gt_21 hX (by omega)
  have ha := mem_alphas.mp (hX hp)
  have hm := hD.sum_star ha.1 (X.erase p)
    (fun h => zero_notMem_alphas D (hX (Finset.mem_erase.mp h).2)) (by simp)
  rw [Finset.card_erase_of_mem hp, hc] at hm
  have hg := Plane.six_good (star D p) (planeLines D p) (marks X p) (hD.card_star ha.1)
    (ha.line_count hD) (fun _ => line_subset) (fun _ => hD.line_size)
    (fun _ => ha.line_degree hD) (fun _ h _ h' => ha.line_unique hD h h')
    (fun _ => hD.marks_le_two hX hs hp) hm
  refine hg.trans (Finset.card_le_card ?_)
  intro l hl
  obtain ⟨hl, hm, hd⟩ := Finset.mem_filter.mp hl
  exact Finset.mem_filter.mpr ⟨hl, hm, hd⟩

theorem Design.many_sections (hD : Design D) (hX : X ⊆ alphas D)
    (hc : X.card = 29) (hp : p ∈ X) :
    18 ≤ ((hypers V).filter fun H => p ∈ centers D X H).card := by
  have ha := mem_alphas.mp (hX hp)
  have he : (hypers V).filter (fun H => p ∈ centers D X H) =
      (hypers V).filter (fun H => p ∈ H ∧ Good X p (pencil D p H)) :=
    Finset.filter_congr fun _ _ => by simp [hp]
  rw [he, ha.transfer hD (Good X p)]
  have := hD.good_lines hX hc hp
  omega

/-- Package the block filter at the ambient type of the abstract section.
This keeps the same equality decision procedure when passing to a subtype. -/
noncomputable def shared (K : Section V) (A : Finset V) (x : V) :=
  K.blocks.filter fun B => x ∈ B ∧ ∃ q ∈ A, q ≠ x ∧ q ∈ B

theorem mem_shared {K : Section V} {A : Finset V} {x : V} :
    B ∈ shared K A x ↔ B ∈ K.blocks ∧ x ∈ B ∧ ∃ q ∈ A, q ≠ x ∧ q ∈ B :=
  Finset.mem_filter

/-- Restrict each of the marked incident blocks to H. Distinct internal blocks
remain distinct, and each positive mark supplies a second point of the slice. -/
theorem rich_restrict (hD : Design D) (hH : dim H = 6) (x : H)
    (hr : Rich X x.val (pencil D x.val H)) :
    4 ≤ (shared (hD.toSection H hH) (slice X H) x).card := by
  refine hr.trans (Finset.card_le_card_of_injOn (fun B => B.comap H.subtype) ?_ ?_)
  · intro B hB
    obtain ⟨hb, hpos⟩ := Finset.mem_filter.mp hB
    obtain ⟨hb, hbh⟩ := Finset.mem_filter.mp hb
    obtain ⟨hb, hxb⟩ := mem_star.mp hb
    obtain ⟨q, hq⟩ := Finset.card_pos.mp hpos
    obtain ⟨hq, hqb⟩ := Finset.mem_filter.mp hq
    obtain ⟨hneq, hq⟩ := Finset.mem_erase.mp hq
    refine mem_shared.mpr ⟨mem_restricted.mpr ?_, hxb, ⟨q, hbh hqb⟩,
      mem_slice.mpr hq, fun he => hneq (congrArg Subtype.val he), hqb⟩
    rw [map_back hbh]
    exact hb
  · intro B hb C hc h
    have hbh : B ≤ H := (Finset.mem_filter.mp (Finset.mem_filter.mp hb).1).2
    have hch : C ≤ H := (Finset.mem_filter.mp (Finset.mem_filter.mp hc).1).2
    exact (map_back hbh).symm.trans ((congrArg (Submodule.map H.subtype) h).trans (map_back hch))

/-- The rank-six cap bound. The cap consists of chosen α points, not
necessarily the entire local focal set. -/
theorem Design.rich_le_four (hD : Design D) (hX : X ⊆ alphas D)
    (hcap : Cap X) (hH : dim H = 6)
    (hspan : Submodule.span Binary (slice X H : Set H) = ⊤)
    (hS : ∀ p ∈ S, p ∈ X ∧ p ∈ H ∧ Rich X p (pencil D p H)) : S.card ≤ 4 := by
  have he : (slice S H).card = S.card := by
    rw [card_slice, Finset.filter_true_of_mem (fun x hx => (hS x hx).2.1)]
  rw [← he]
  apply (hD.toSection H hH).star_card_le_four hH (slice X H) _ (hD.slice_focal hX hH) hspan
  · intro x hx y hy hm
    exact hcap _ (mem_slice.mp hx) _ (mem_slice.mp hy) (mem_slice.mp hm)
  · exact fun x hx => mem_slice.mpr (hS x (mem_slice.mp hx)).1
  · intro x hx
    exact rich_restrict (X := X) hD hH x (hS x.val (mem_slice.mp hx)).2.2

/-- A doubly marked block contains three independent points of the cap. -/
theorem double_le (hD : Design D) (hX : X ⊆ alphas D)
    (hcap : Cap X) (hp : p ∈ X) (hpH : p ∈ H)
    (hF : ∀ x ∈ X, x ∈ H → x ∈ F) (hb : B ∈ pencil D p H)
    (hd : marks X p B = 2) : B ≤ F := by
  obtain ⟨hb, hbh⟩ := Finset.mem_filter.mp hb
  obtain ⟨hb, hpb⟩ := mem_star.mp hb
  obtain ⟨q, hq, r, hr, hqr⟩ := Finset.one_lt_card.mp (show 1 < marks X p B by omega)
  obtain ⟨hq, hqb⟩ := Finset.mem_filter.mp hq
  obtain ⟨hr, hrb⟩ := Finset.mem_filter.mp hr
  obtain ⟨hqp, hq⟩ := Finset.mem_erase.mp hq
  obtain ⟨hrp, hr⟩ := Finset.mem_erase.mp hr
  have hn : p + q ≠ r := fun he => hcap p hp q hq (he.symm ▸ hr)
  exact block_le_of_three (hD.finrank_block hb) (mem_alphas.mp (hX hp)).1
    (mem_alphas.mp (hX hq)).1 (mem_alphas.mp (hX hr)).1 hqp.symm hrp.symm hqr hn
    hpb hqb hrb (hF p hp hpH) (hF q hq (hbh hqb)) (hF r hr (hbh hrb))

/-- On a nonspanning slice, any counted center forces the same small span to
be its β-flat. In particular there is at most one counted center. -/
theorem center_beta (hD : Design D) (hX : X ⊆ alphas D) (hcap : Cap X)
    (hd : dim F ≤ 5) (hF : ∀ x ∈ X, x ∈ H → x ∈ F)
    (hp : p ∈ centers D X H) : Beta D p F := by
  obtain ⟨hp, hpH, _, htwo⟩ := mem_centers.mp hp
  obtain ⟨B, hb, C, hc, hne⟩ := Finset.one_lt_card.mp htwo
  obtain ⟨hb, hmb⟩ := Finset.mem_filter.mp hb
  obtain ⟨hc, hmc⟩ := Finset.mem_filter.mp hc
  have hbf := double_le hD hX hcap hp hpH hF hb hmb
  have hcf := double_le hD hX hcap hp hpH hF hc hmc
  have hbe := (mem_alphas.mp (hX hp)).beta hD (Finset.mem_filter.mp hb).1
    (Finset.mem_filter.mp hc).1 hne
  have hle : B ⊔ C ≤ F := sup_le hbf hcf
  have hk : dim (B ⊔ C) ≤ dim F := Submodule.finrank_mono hle
  have he := Submodule.eq_of_le_of_finrank_eq hle
    (le_antisymm hk (hd.trans_eq hbe.1.symm))
  exact he ▸ hbe

theorem Design.centers_le_four (hD : Design D) (hX : X ⊆ alphas D)
    (hcap : Cap X) (hH : dim H = 6) : (centers D X H).card ≤ 4 := by
  by_cases hs : Submodule.span Binary (slice X H : Set H) = ⊤
  · apply hD.rich_le_four hX hcap hH hs
    intro p hp
    obtain ⟨hx, hh, hr, _⟩ := mem_centers.mp hp
    exact ⟨hx, hh, hr⟩
  · obtain ⟨F, _, hd, hin⟩ := small_span hH hs
    have h (p : V) (hp : p ∈ centers D X H) : Beta D p F :=
      center_beta hD hX hcap hd hin hp
    have hu : (centers D X H).card ≤ 1 := Finset.card_le_one.mpr
      (fun p hp q hq => (h p hp).center_unique (h q hq) hD)
    omega

end BinaryFano
