import AlphaPointBound.Compatibility
import AlphaPointBound.PG3HeavyDef

/-!
# A second coplanarity test along a difference line

A block C through two α points x,y meets a block B at the point
t = x + y = p + q. The five-space F = B + C determines a quotient
line K. In a spanning extension of F the focal rows at p,q agree on C.
This gives coplanarity at a second point of K.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {D : Finset (Submodule Binary V)} {X : Finset V} {p q x y u : V}
variable {H H₀ H₁ F G J B C P Q : Submodule Binary V}

/-- Two blocks sharing a pair of points with a five-space can be tested
against two of the three containing hyperplanes. -/
theorem Design.choose_third (hD : Design D) (hf : dim F = 5)
    (h₀ : dim H₀ = 6) (h₁ : dim H₁ = 6) (hne : H₁ ≠ H₀) (hf₀ : F ≤ H₀) (hf₁ : F ≤ H₁)
    (hp : ∃ Y : Submodule Binary V, dim Y = 6 ∧ P ≤ Y ∧ F ≤ Y)
    (hq : ∃ Y : Submodule Binary V, dim Y = 6 ∧ Q ≤ Y ∧ F ≤ Y)
    (hp₀ : ¬P ≤ H₀) (hq₀ : ¬Q ≤ H₀) (h : P ≤ H₁ ↔ Q ≤ H₁) :
    ∃ Y : Submodule Binary V, dim Y = 6 ∧ F ≤ Y ∧ P ≤ Y ∧ Q ≤ Y := by
  by_cases hph : P ≤ H₁
  · exact ⟨H₁, h₁, hf₁, hph, h.mp hph⟩
  obtain ⟨Y, hy, hpy, hfy⟩ := hp
  obtain ⟨Z, hz, hqz, hfz⟩ := hq
  let T := (hypers V).filter (F ≤ ·)
  have hcard : T.card = 3 := card_hypers_over hD.finrank_eq F hf
  have hi₀ : H₀ ∈ T := Finset.mem_filter.mpr ⟨mem_hypers.mpr h₀, hf₀⟩
  have hi₁ : H₁ ∈ T.erase H₀ := Finset.mem_erase.mpr
    ⟨hne, Finset.mem_filter.mpr ⟨mem_hypers.mpr h₁, hf₁⟩⟩
  have hu : ((T.erase H₀).erase H₁).card ≤ 1 := by
    rw [Finset.card_erase_of_mem hi₁, Finset.card_erase_of_mem hi₀, hcard]
  have he : Z = Y := Finset.card_le_one.mp hu Z
    (Finset.mem_erase.mpr ⟨fun e => hph (h.mpr (e ▸ hqz)),
      Finset.mem_erase.mpr ⟨fun e => hq₀ (e ▸ hqz),
        Finset.mem_filter.mpr ⟨mem_hypers.mpr hz, hfz⟩⟩⟩)
    Y (Finset.mem_erase.mpr ⟨fun e => hph (e ▸ hpy),
      Finset.mem_erase.mpr ⟨fun e => hp₀ (e ▸ hpy),
        Finset.mem_filter.mpr ⟨mem_hypers.mpr hy, hfy⟩⟩⟩)
  exact ⟨Y, hy, hfy, hpy, he ▸ hqz⟩

/-- If a hyperplane contains B, P, Q and F, the corresponding three
quotient lines through the image of u lie on one plane. -/
theorem Design.through_pair (hD : Design D) (hb : B ∈ D) (hap : IsAlpha D p)
    (haq : IsAlpha D q) (hpb : p ∈ B) (hqb : q ∈ B)
    (hp : P ∈ star D u) (hq : Q ∈ star D u) (hpp : p ∈ P) (hqq : q ∈ Q)
    (hub : u ∉ B) (hh : dim H = 6) (hbh : B ≤ H) (hfh : F ≤ H)
    (hph : P ≤ H) (hqh : Q ≤ H) :
    PG3.ThroughPair (rays D B p) (rays D B q) (quotientLine B F) (B.mkQ u) := by
  obtain ⟨hp, hup⟩ := mem_star.mp hp
  obtain ⟨hq, huq⟩ := mem_star.mp hq
  have hgp := hap.beta hD (mem_star.mpr ⟨hb, hpb⟩) (mem_star.mpr ⟨hp, hpp⟩)
    (fun e => hub (e.symm ▸ hup))
  have hgq := haq.beta hD (mem_star.mpr ⟨hb, hqb⟩) (mem_star.mpr ⟨hq, hqq⟩)
    (fun e => hub (e.symm ▸ huq))
  refine ⟨quotientLine B (B ⊔ P), mem_rays.mpr ⟨_, hgp, le_sup_left, rfl⟩,
    (quotientLine_mem le_sup_left).mpr ⟨hub, Submodule.mem_sup_right hup⟩,
    quotientLine B (B ⊔ Q), mem_rays.mpr ⟨_, hgq, le_sup_left, rfl⟩,
    (quotientLine_mem le_sup_left).mpr ⟨hub, Submodule.mem_sup_right huq⟩, ?_⟩
  exact coplanar_project (hD.finrank_block hb) hh hbh hfh (sup_le hbh hph) (sup_le hbh hqh)

theorem Design.second_pair (hD : Design D) (hX : X ⊆ alphas D)
    (hp : p ∈ X) (hq : q ∈ X) (hx : x ∈ X) (hy : y ∈ X)
    (hs : p + q = x + y) (hb : B ∈ D) (hc : C ∈ D)
    (hpb : p ∈ B) (hqb : q ∈ B) (hxc : x ∈ C) (hyc : y ∈ C) (huc : u ∈ C)
    (hf : dim F = 5) (hbf : B ≤ F) (hcf : C ≤ F)
    (h₀ : dim H₀ = 6) (hf₀ : F ≤ H₀) (hg : Beta D p G) (hj : Beta D q J)
    (hg₀ : G ≤ H₀) (hj₀ : J ≤ H₀) (hug : u ∉ G) (huj : u ∉ J)
    (h₁ : dim H₁ = 6) (hf₁ : F ≤ H₁) (hne : H₁ ≠ H₀) (hsp : Spans X H₁) :
    PG3.ThroughPair (rays D B p) (rays D B q) (quotientLine B F) (B.mkQ u) := by
  have hap := mem_alphas.mp (hX hp)
  have haq := mem_alphas.mp (hX hq)
  have hub : u ∉ B := fun h => hug (hg.block_le hD h₀ hg₀ hb hpb (hbf.trans hf₀) h)
  have hu : u ≠ 0 := fun e => hub (e.symm ▸ B.zero_mem)
  have hup : u ≠ p := fun e => hub (e.symm ▸ hpb)
  have huq : u ≠ q := fun e => hub (e.symm ▸ hqb)
  obtain ⟨P, ⟨hP, hpP, huP⟩, _⟩ := hD.owner hap.1 hu hup
  obtain ⟨Q, ⟨hQ, hqQ, huQ⟩, _⟩ := hD.owner haq.1 hu huq
  obtain ⟨G', hg', hg₁⟩ := hap.exists_beta hD h₁ (hf₁ (hbf hpb))
  obtain ⟨J', hj', hj₁⟩ := haq.exists_beta hD h₁ (hf₁ (hbf hqb))
  have hpg : P ≤ H₁ ↔ u ∈ G' :=
    ⟨fun h => hg'.block_le hD h₁ hg₁ hP hpP h huP,
      fun h => (hg'.owns hD (mem_star.mpr ⟨hP, hpP⟩) h huP hu hup).trans hg₁⟩
  have hqj : Q ≤ H₁ ↔ u ∈ J' :=
    ⟨fun h => hj'.block_le hD h₁ hj₁ hQ hqQ h huQ,
      fun h => (hj'.owns hD (mem_star.mpr ⟨hQ, hqQ⟩) h huQ hu huq).trans hj₁⟩
  have hu' := hD.equal_rows hX h₁ hsp hx hy hs hc (hcf.trans hf₁) hxc hyc huc hg' hj' hg₁ hj₁
  have hp₀ : ¬P ≤ H₀ := fun h => hug (hg.block_le hD h₀ hg₀ hP hpP h huP)
  have hq₀ : ¬Q ≤ H₀ := fun h => huj (hj.block_le hD h₀ hj₀ hQ hqQ h huQ)
  obtain ⟨H, hh, hfh, hph, hqh⟩ := hD.choose_third hf h₀ h₁ hne hf₀ hf₁
    (hD.common_hyper hP hf hap.1 hu hup.symm hpP huP (hbf hpb) (hcf huc))
    (hD.common_hyper hQ hf haq.1 hu huq.symm hqQ huQ (hbf hqb) (hcf huc))
    hp₀ hq₀ (hpg.trans (hu'.trans hqj.symm))
  exact hD.through_pair hb hap haq hpb hqb (mem_star.mpr ⟨hP, huP⟩)
    (mem_star.mpr ⟨hQ, huQ⟩) hpP hqQ hub hh (hbf.trans hfh) hfh hph hqh

end BinaryFano
