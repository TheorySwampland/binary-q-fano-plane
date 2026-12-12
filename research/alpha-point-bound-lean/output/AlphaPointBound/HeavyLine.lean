import AlphaPointBound.HeavyPair
import AlphaPointBound.PG3Heavy

/-!
# At most one large quotient fiber

A common block of two distinct lines of mass at least ten cannot itself
contain three chosen α points. Otherwise each quotient line of the same
spread would contain the unique point with three or more lifts.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {D : Finset (Submodule Binary V)} {X : Finset V} {p q r : V}
variable {B F G : Submodule Binary V} {o o' : V ⧸ B}

/-- A large fiber supplies a pair of points with prescribed difference. -/
theorem Design.heavy_pair_with (hD : Design D) (hX : X ⊆ alphas D) (hspan : Submodule.span Binary (X : Set V) = ⊤)
    (halt : Alternatives X 6)
    (hp : p ∈ X) (hq : q ∈ X) (hpq : p ≠ q) (hb : B ∈ D)
    (hpb : p ∈ B) (hqb : q ∈ B) (hthree : 3 ≤ (X.filter (· ∈ B)).card)
    (ho : o ≠ 0) (hm : 3 ≤ (fiber X B o).card) :
    PG3.HeavyPair (rays D B p) (rays D B q) o := by
  have hcap := hD.cap hX hspan
  obtain ⟨x, hx, y, hy, hxy, hs⟩ :=
    hcap.fiber_pair (hD.finrank_block hb) hp hq hpq hpb hqb hm
  have hw := six_in_four hthree ho hm hx
  have hxb := fiber_outside ho hx
  obtain ⟨hx, hxo⟩ := mem_fiber.mp hx
  rw [← hxo]
  exact hD.heavy_with hX hspan halt hp hq hx (mem_fiber.mp hy).1 hpq hxy hs hb hpb hqb hxb hw

/-- In the quotient by a block carrying three chosen points, a nonzero
direction with three chosen lifts is unique, if it exists. -/
theorem Design.unique_large_fiber_with (hD : Design D) (hX : X ⊆ alphas D) (hspan : Submodule.span Binary (X : Set V) = ⊤)
    (halt : Alternatives X 6)
    (hb : B ∈ D) (hthree : 3 ≤ (X.filter (· ∈ B)).card)
    (ho : o ≠ 0) (hm : 3 ≤ (fiber X B o).card)
    (ho' : o' ≠ 0) (hm' : 3 ≤ (fiber X B o').card) : o = o' := by
  obtain ⟨p, hp, q, hq, r, hr, hpq, hpr, hqr⟩ := Finset.two_lt_card.mp hthree
  obtain ⟨hp, hpb⟩ := Finset.mem_filter.mp hp
  obtain ⟨hq, hqb⟩ := Finset.mem_filter.mp hq
  obtain ⟨hr, hrb⟩ := Finset.mem_filter.mp hr
  have ha := mem_alphas.mp (hX hp)
  have ha' := mem_alphas.mp (hX hq)
  have ha'' := mem_alphas.mp (hX hr)
  have hcap := hD.cap hX hspan
  refine PG3.heavy_unique (hD.dim_block_quotient hb)
    (ha.rays_spread hD hb hpb) (ha'.rays_spread hD hb hqb)
    (ha''.rays_spread hD hb hrb) (rays_disjoint hD B hpq) (rays_disjoint hD B hpr) ?_
    (hD.heavy_pair_with hX hspan halt hp hq hpq hb hpb hqb hthree ho hm)
    (hD.heavy_pair_with hX hspan halt hp hr hpr hb hpb hrb hthree ho hm)
    (hD.heavy_pair_with hX hspan halt hp hq hpq hb hpb hqb hthree ho' hm')
    (hD.heavy_pair_with hX hspan halt hp hr hpr hb hpb hrb hthree ho' hm')
  obtain ⟨x, hx⟩ := Finset.card_pos.mp (show 0 < (fiber X B o).card by omega)
  have hxb := fiber_outside ho hx
  obtain ⟨hxX, hxo⟩ := mem_fiber.mp hx
  subst o
  intro l hl hxl m hm hxm n hn hxn hc
  have he := (ray_test hD hb (mem_alphas.mp (hX hxX)) hxb ha.1 ha'.1 ha''.1 hpq hpr hqr
    hpb hqb hrb hl hxl hm hxm hn hxn).mp hc
  exact hcap p hp q hq (he.symm ▸ hr)

/-- A large fiber supplies a pair of points with prescribed difference. -/
theorem Design.heavy_pair (hD : Design D) (hX : X ⊆ alphas D) (hxcard : X.card = 27)
    (hp : p ∈ X) (hq : q ∈ X) (hpq : p ≠ q) (hb : B ∈ D)
    (hpb : p ∈ B) (hqb : q ∈ B) (hthree : 3 ≤ (X.filter (· ∈ B)).card)
    (ho : o ≠ 0) (hm : 3 ≤ (fiber X B o).card) :
    PG3.HeavyPair (rays D B p) (rays D B q) o :=
  hD.heavy_pair_with hX (hD.span_of_gt_21 hX (by omega)) (hD.alternatives_27 hX hxcard)
    hp hq hpq hb hpb hqb hthree ho hm

/-- In the quotient by a block carrying three chosen points, a nonzero
direction with three chosen lifts is unique, if it exists. -/
theorem Design.unique_large_fiber (hD : Design D) (hX : X ⊆ alphas D) (hxcard : X.card = 27)
    (hb : B ∈ D) (hthree : 3 ≤ (X.filter (· ∈ B)).card)
    (ho : o ≠ 0) (hm : 3 ≤ (fiber X B o).card)
    (ho' : o' ≠ 0) (hm' : 3 ≤ (fiber X B o').card) : o = o' :=
  hD.unique_large_fiber_with hX (hD.span_of_gt_21 hX (by omega)) (hD.alternatives_27 hX hxcard)
    hb hthree ho hm ho' hm'

/-- Two heavy flats centered at p cannot share a triply occupied block. -/
theorem Design.heavy_flats (hD : Design D) (hX : X ⊆ alphas D) (hxcard : X.card = 27)
    (hp : p ∈ X) (hf : Beta D p F) (hg : Beta D p G) (hne : F ≠ G)
    (hfx : 10 ≤ (X.filter (· ∈ F)).card) (hgx : 10 ≤ (X.filter (· ∈ G)).card)
    (hbf : B ∈ inside D F) (hbg : B ∈ inside D G) (hthree : 3 ≤ (X.filter (· ∈ B)).card) :
    False := by
  obtain ⟨hb, hbf'⟩ := mem_inside.mp hbf
  have hbg' := (mem_inside.mp hbg).2
  have hs := hD.span_of_gt_21 hX (by omega)
  have hl := hD.block_cap hX hs hb
  obtain ⟨o, ho, hm⟩ := exists_large_fiber (hD.finrank_block hb) hf.1 hbf' hl hfx
  obtain ⟨o', ho', hm'⟩ := exists_large_fiber (hD.finrank_block hb) hg.1 hbg' hl hgx
  have he := hD.unique_large_fiber hX hxcard hb hthree (mem_points.mp ho).1 hm
    (mem_points.mp ho').1 hm'
  have hsp := (mem_alphas.mp (hX hp)).rays_spread hD hb (hf.2.2.2 B hbf)
  have h₁ : quotientLine B F ∈ rays D B p := mem_rays.mpr ⟨F, hf, hbf', rfl⟩
  have h₂ : quotientLine B G ∈ rays D B p := mem_rays.mpr ⟨G, hg, hbg', rfl⟩
  have hneq : quotientLine B F ≠ quotientLine B G :=
    fun h => hne (quotientLine_injective hbf' hbg' h)
  exact Finset.disjoint_left.mp (hsp.2.1 h₁ h₂ hneq) ho (he.symm ▸ ho')

omit [Fintype V] in
theorem card_filter_marks (hp : p ∈ X) (hpb : p ∈ B) :
    (X.filter (· ∈ B)).card = marks X p B + 1 := by
  have he : (X.erase p).filter (· ∈ B) = (X.filter (· ∈ B)).erase p := by
    ext x
    simp only [Finset.mem_filter, Finset.mem_erase, and_assoc]
  have hm : p ∈ X.filter (· ∈ B) := Finset.mem_filter.mpr ⟨hp, hpb⟩
  have hc := Finset.card_pos.mpr (show (X.filter (· ∈ B)).Nonempty from ⟨p, hm⟩)
  rw [marks, he, Finset.card_erase_of_mem hm]
  omega

theorem Design.heavy_lines (hD : Design D) (hX : X ⊆ alphas D) (hxcard : X.card = 27)
    (hp : p ∈ X) (l : Finset (Submodule Binary V)) (hl : l ∈ planeLines D p)
    (m : Finset (Submodule Binary V)) (hm : m ∈ planeLines D p)
    (hne : l ≠ m) (hlx : 10 ≤ mass X p l) (hmx : 10 ≤ mass X p m)
    (B : Submodule Binary V) (hbl : B ∈ l) (hbm : B ∈ m) : marks X p B ≠ 2 := by
  obtain ⟨F, hf, rfl⟩ := mem_planeLines.mp hl
  obtain ⟨G, hg, rfl⟩ := mem_planeLines.mp hm
  rw [← hf.card_marks hD hX hp] at hlx
  rw [← hg.card_marks hD hX hp] at hmx
  intro he
  apply hD.heavy_flats hX hxcard hp hf hg (fun e => hne (e ▸ rfl)) hlx hmx hbl hbm
  rw [card_filter_marks hp (hf.2.2.2 B hbl), he]

end BinaryFano
