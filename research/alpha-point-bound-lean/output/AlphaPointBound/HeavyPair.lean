import AlphaPointBound.RayTransfer
import AlphaPointBound.Fiber
import AlphaPointBound.Extension

/-!
# A repeated quotient direction forces a pair of aligned spreads

The first coplanarity comes from the geometric spread at x. For the
second, we use the spanning extension through the difference line, the
focal polarity there, and the three hyperplanes through a five-space.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {D : Finset (Submodule Binary V)} {X : Finset V} {p q x y u : V}
variable {B C W F G J H P Q : Submodule Binary V}

/-- A pair of blocks sharing a point cannot be contained in a four-space. -/
theorem Design.block_outside (hD : Design D) (hb : B ∈ D) (hc : C ∈ D)
    (hne : B ≠ C) (hw : dim W = 4) (hbw : B ≤ W) :
    ∃ u ∈ C, u ∉ W := by
  by_contra! hn
  have hh : dim (B ⊔ C) ≤ dim W :=
    Submodule.finrank_mono (sup_le hbw (show C ≤ W from fun u => hn u))
  have hs : dim (B ⊔ C) + dim (B ⊓ C) = dim B + dim C :=
    Submodule.finrank_sup_add_finrank_inf_eq _ _
  rw [show dim B = 3 from hD.finrank_block hb, show dim C = 3 from hD.finrank_block hc] at hs
  have hl := hD.packing hb hc hne
  omega

theorem ray_excluded (hbf : B ≤ F) (hc : C ∈ D) (hcf : C ≤ F)
    (hpc : p ∉ C) : quotientLine B F ∉ rays D B p := by
  intro h
  obtain ⟨G, hg, hbg, he⟩ := mem_rays.mp h
  have heq := quotientLine_injective hbg hbf he
  exact hpc (hg.2.2.2 C (mem_inside.mpr ⟨hc, hcf.trans_eq heq.symm⟩))

/-- The common quotient direction is determined by C. -/
theorem Design.heavy_of_spanning (hD : Design D) (hX : X ⊆ alphas D)
    (hp : p ∈ X) (hq : q ∈ X) (hx : x ∈ X) (hy : y ∈ X)
    (hs : p + q = x + y) (hb : B ∈ D) (hc : C ∈ D)
    (hpb : p ∈ B) (hqb : q ∈ B) (hxc : x ∈ C) (hyc : y ∈ C)
    (hxb : x ∉ B) (hpc : p ∉ C) (hqc : q ∉ C)
    (hP : P ∈ star D x) (hQ : Q ∈ star D x) (hpP : p ∈ P) (hqQ : q ∈ Q)
    (hf : dim (B ⊔ C) = 5) (hg : Beta D p (B ⊔ P)) (hj : Beta D q (B ⊔ Q))
    (hh : dim H = 6) (hbh : B ≤ H) (hch : C ≤ H) (hph : P ≤ H) (hqh : Q ≤ H)
    (hext : ∃ H' : Submodule Binary V, dim H' = 6 ∧ B ⊔ C ≤ H' ∧ H' ≠ H ∧ Spans X H') :
    PG3.HeavyPair (rays D B p) (rays D B q) (B.mkQ x) := by
  let W := B ⊔ pt x
  let F := B ⊔ C
  have hb3 : dim B = 3 := hD.finrank_block hb
  have hw : dim W = 4 := (dim_snoc hxb).trans (by rw [hb3])
  have hwf : W ≤ F := sup_le le_sup_left (pt_le.mpr (Submodule.mem_sup_right hxc))
  have hne : B ≠ C := fun e => hxb (e.symm ▸ hxc)
  obtain ⟨u, huc, hu⟩ := hD.block_outside hb hc hne hw le_sup_left
  have hub : u ∉ B := fun h => hu (Submodule.mem_sup_left h)
  have huf : u ∈ F := Submodule.mem_sup_right huc
  have havoid {r : V} {A : Submodule Binary V} (hr : r ∉ C) (ha : Beta D r A)
      (hwa : W ≤ A) : u ∉ A := by
    have hne : F ≠ A := fun e => hr (ha.2.2.2 C
      (mem_inside.mpr ⟨hc, (show C ≤ F from le_sup_right).trans_eq e⟩))
    intro hua
    have hmeet : u ∈ F ⊓ A := ⟨huf, hua⟩
    rw [between_eq hw hf ha.1 hwf hwa hne] at hmeet
    exact hu hmeet
  have hug := havoid hpc hg (sup_le le_sup_left (pt_le.mpr
    (Submodule.mem_sup_right (mem_star.mp hP).2)))
  have huj := havoid hqc hj (sup_le le_sup_left (pt_le.mpr
    (Submodule.mem_sup_right (mem_star.mp hQ).2)))
  have hbf : B ≤ F := le_sup_left
  have hcf : C ≤ F := le_sup_right
  have heq : B.mkQ u ≠ B.mkQ x := by
    intro he
    have hmw : B.mkQ u ∈ W.map B.mkQ := he.symm ▸
      Submodule.mem_map.mpr ⟨x, pt_le.mp (show pt x ≤ W from le_sup_right), rfl⟩
    exact hu ((mkQ_mem_image (show B ≤ W from le_sup_left)).mp hmw)
  obtain ⟨H', hh', hfh', hdiff, hsp⟩ := hext
  have hfh : F ≤ H := sup_le hbh hch
  refine ⟨quotientLine B F, isLine_points _ ?_,
    (quotientLine_mem hbf).mpr ⟨hxb, hcf hxc⟩, ray_excluded hbf hc hcf hpc,
    ray_excluded hbf hc hcf hqc, B.mkQ u, (quotientLine_mem hbf).mpr ⟨hub, huf⟩,
    heq, ?_, ?_⟩
  · have hd := dim_image_mkQ hbf
    rw [hb3, show dim F = 5 from hf] at hd
    omega
  · exact hD.through_pair hb (mem_alphas.mp (hX hp)) (mem_alphas.mp (hX hq))
      hpb hqb hP hQ hpP hqQ hxb hh hbh hfh hph hqh
  · exact hD.second_pair hX hp hq hx hy hs hb hc hpb hqb hxc hyc huc
      hf hbf hcf hh hfh hg hj (sup_le hbh hph) (sup_le hbh hqh) hug huj hh' hfh' hdiff hsp

/-- For a configuration of three distinct five-spaces over W in H,
choose a spanning hyperplane over the first one other than H. The other
two five-spaces will be β-flats, hence their intersection bounds of eleven. -/
def Alternatives (X : Finset V) (k : ℕ) : Prop :=
  ∀ {W F G J H : Submodule Binary V}, dim W = 4 → k ≤ (X.filter (· ∈ W)).card →
    dim H = 6 → dim F = 5 → dim G = 5 → dim J = 5 →
    W ≤ F → W ≤ G → W ≤ J → F ≤ H → G ≤ H → J ≤ H →
    F ≠ G → F ≠ J → G ≠ J →
    (X.filter (· ∈ G)).card ≤ 11 → (X.filter (· ∈ J)).card ≤ 11 →
    ∃ H' : Submodule Binary V, dim H' = 6 ∧ F ≤ H' ∧ H' ≠ H ∧ Spans X H'

theorem Design.alternatives_27 (hD : Design D) (hX : X ⊆ alphas D) (hc : X.card = 27) :
    Alternatives X 6 := by
  intro W F G J H
  exact hD.spanning_other hX hc

/-- The same projected pair argument works with any verified threshold
for the intervening four-space. -/
theorem Design.heavy_with (hD : Design D) (hX : X ⊆ alphas D)
    (hspan : Submodule.span Binary (X : Set V) = ⊤) {k : ℕ} (halt : Alternatives X k)
    (hp : p ∈ X) (hq : q ∈ X) (hx : x ∈ X) (hy : y ∈ X)
    (hpq : p ≠ q) (hxy : x ≠ y) (hs : p + q = x + y)
    (hb : B ∈ D) (hpb : p ∈ B) (hqb : q ∈ B) (hxb : x ∉ B)
    (hlarge : k ≤ (X.filter (· ∈ B ⊔ pt x)).card) :
    PG3.HeavyPair (rays D B p) (rays D B q) (B.mkQ x) := by
  have hp' := mem_alphas.mp (hX hp)
  have hq' := mem_alphas.mp (hX hq)
  have hx' := mem_alphas.mp (hX hx)
  have hy' := mem_alphas.mp (hX hy)
  have hxp : x ≠ p := fun e => hxb (e.symm ▸ hpb)
  have hxq : x ≠ q := fun e => hxb (e.symm ▸ hqb)
  obtain ⟨P, ⟨hP, hpP, hxP⟩, _⟩ := hD.owner hp'.1 hx'.1 hxp
  obtain ⟨Q, ⟨hQ, hqQ, hxQ⟩, _⟩ := hD.owner hq'.1 hx'.1 hxq
  obtain ⟨C, ⟨hc, hxc, hyc⟩, _⟩ := hD.owner hx'.1 hy'.1 hxy.symm
  have hn : B ≠ C := fun e => hxb (e.symm ▸ hxc)
  have ht : p + q ≠ 0 := fun h => hpq (add_right_cancel (h.trans (binary_add_self q).symm))
  have htb := B.add_mem hpb hqb
  have htc : p + q ∈ C := hs.symm ▸ C.add_mem hxc hyc
  have hpc : p ∉ C := fun h => hn (hD.unique hb hc hp'.1 ht
    (fun e => hq'.1 (add_left_cancel (e.trans (add_zero p).symm))) hpb h htb htc)
  have hqc : q ∉ C := fun h => hn (hD.unique hb hc hq'.1 ht
    (fun e => hp'.1 (add_right_cancel (e.trans (zero_add q).symm))) hqb h htb htc)
  have hf := hD.join_dim hb hc hn ht htb htc
  have hne : P ≠ Q := fun e => hxb ((hD.unique hb hP hp'.1 hq'.1 hpq.symm
    hpb hpP hqb (e.symm ▸ hqQ)).symm ▸ hxP)
  have he := hx'.beta hD (mem_star.mpr ⟨hP, hxP⟩) (mem_star.mpr ⟨hQ, hxQ⟩) hne
  have hpe : p ∈ P ⊔ Q := Submodule.mem_sup_left hpP
  have hqe : q ∈ P ⊔ Q := Submodule.mem_sup_right hqQ
  have hye : y ∈ P ⊔ Q := by
    have h := (P ⊔ Q).add_mem hpe hqe
    rw [hs] at h
    have h' := (P ⊔ Q).add_mem he.2.2.1 h
    rwa [← add_assoc, binary_add_self, zero_add] at h'
  have hce := he.owns hD (mem_star.mpr ⟨hc, hxc⟩) hye hyc hy'.1 hxy.symm
  obtain ⟨H, hh, hbh, heh⟩ := hD.common_hyper hb he.1 hp'.1 hq'.1 hpq hpb hqb hpe hqe
  have hg := hp'.beta hD (mem_star.mpr ⟨hb, hpb⟩) (mem_star.mpr ⟨hP, hpP⟩)
    (fun e => hxb (e.symm ▸ hxP))
  have hj := hq'.beta hD (mem_star.mpr ⟨hb, hqb⟩) (mem_star.mpr ⟨hQ, hqQ⟩)
    (fun e => hxb (e.symm ▸ hxQ))
  have hfne {r : V} {A : Submodule Binary V} (hr : r ∉ C) (ha : Beta D r A) :
      B ⊔ C ≠ A := fun e => hr (ha.2.2.2 C
        (mem_inside.mpr ⟨hc, (show C ≤ B ⊔ C from le_sup_right).trans_eq e⟩))
  have hgj : B ⊔ P ≠ B ⊔ Q :=
    fun e => hpq (hg.center_unique (e.symm ▸ hj) hD)
  have hw : dim (B ⊔ pt x) = 4 :=
    (dim_snoc hxb).trans (by rw [show dim B = 3 from hD.finrank_block hb])
  refine hD.heavy_of_spanning hX hp hq hx hy hs hb hc hpb hqb hxc hyc hxb hpc hqc
    (mem_star.mpr ⟨hP, hxP⟩) (mem_star.mpr ⟨hQ, hxQ⟩) hpP hqQ hf hg hj hh hbh
    (hce.trans heh) (le_sup_left.trans heh) (le_sup_right.trans heh) ?_
  exact halt hw hlarge hh hf hg.1 hj.1
    (sup_le le_sup_left (pt_le.mpr (Submodule.mem_sup_right hxc)))
    (sup_le le_sup_left (pt_le.mpr (Submodule.mem_sup_right hxP)))
    (sup_le le_sup_left (pt_le.mpr (Submodule.mem_sup_right hxQ)))
    (sup_le hbh (hce.trans heh)) (sup_le hbh (le_sup_left.trans heh))
    (sup_le hbh (le_sup_right.trans heh)) (hfne hpc hg) (hfne hqc hj) hgj
    (hg.eleven hD hX hspan hp) (hj.eleven hD hX hspan hq)

/-- Here the given common difference lies on B, and the fiber of x together
with B provides six chosen points in the intervening four-space. -/
theorem Design.heavy_of_pair (hD : Design D) (hX : X ⊆ alphas D) (hxcard : X.card = 27)
    (hp : p ∈ X) (hq : q ∈ X) (hx : x ∈ X) (hy : y ∈ X)
    (hpq : p ≠ q) (hxy : x ≠ y) (hs : p + q = x + y)
    (hb : B ∈ D) (hpb : p ∈ B) (hqb : q ∈ B) (hxb : x ∉ B)
    (hlarge : 6 ≤ (X.filter (· ∈ B ⊔ pt x)).card) :
    PG3.HeavyPair (rays D B p) (rays D B q) (B.mkQ x) :=
  hD.heavy_with hX (hD.span_of_gt_21 hX (by omega)) (hD.alternatives_27 hX hxcard)
    hp hq hx hy hpq hxy hs hb hpb hqb hxb hlarge

end BinaryFano
