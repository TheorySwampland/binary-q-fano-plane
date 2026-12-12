import AlphaPointBound.Quotient

/-!
# The test at an exterior α point

Let p, q, r be three different α points on a block B and let x be an α
point off B. In the quotient V/B the three spread lines through the image
of x are coplanar exactly when p + q = r. Both implications use the actual
blocks in the star of x.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {D : Finset (Submodule Binary V)} {p q r x : V} {B P Q R : Submodule Binary V}

theorem coplanar_iff (hD : Design D) (hB : B ∈ D) (ha : IsAlpha D x) (hx : x ∉ B)
    (hp : p ≠ 0) (hq : q ≠ 0) (hr : r ≠ 0)
    (hpq : p ≠ q) (hpr : p ≠ r) (hqr : q ≠ r)
    (hpb : p ∈ B) (hqb : q ∈ B) (hrb : r ∈ B)
    (hP : P ∈ star D x) (hQ : Q ∈ star D x) (hR : R ∈ star D x)
    (hpP : p ∈ P) (hqQ : q ∈ Q) (hrR : r ∈ R) :
    PG3.Coplanar (quotientLine B (B ⊔ P)) (quotientLine B (B ⊔ Q))
      (quotientLine B (B ⊔ R)) ↔ p + q = r := by
  have hne : P ≠ Q := by
    intro he
    have heq := hD.unique hB (mem_star.mp hP).1 hp hq hpq.symm hpb hpP hqb (he.symm ▸ hqQ)
    exact hx (heq.symm ▸ (mem_star.mp hP).2)
  have hf := ha.beta hD hP hQ hne
  have hpf : p ∈ P ⊔ Q := Submodule.mem_sup_left hpP
  have hqf : q ∈ P ⊔ Q := Submodule.mem_sup_right hqQ
  have hdim : dim B = 3 := hD.finrank_block hB
  constructor
  · intro hc
    obtain ⟨H, hH, _, hph, hqh, hrh⟩ := coplanar_lift hdim hc
    have hfh : P ⊔ Q ≤ H := sup_le (le_sup_right.trans hph) (le_sup_right.trans hqh)
    have hri : R ∈ inside D (P ⊔ Q) := by
      rw [hf.star_eq hD hH hfh]
      exact Finset.mem_filter.mpr ⟨hR, le_sup_right.trans hrh⟩
    have hrf := (mem_inside.mp hri).2 hrR
    by_contra hn
    have hbf := block_le_of_three hdim hp hq hr hpq hpr hqr hn hpb hqb hrb hpf hqf hrf
    exact hx (hf.2.2.2 B (mem_inside.mpr ⟨hB, hbf⟩))
  · intro he
    have hrf : r ∈ P ⊔ Q := he ▸ (P ⊔ Q).add_mem hpf hqf
    have hrl := hf.owns hD hR hrf hrR hr (fun he => hx (he ▸ hrb))
    obtain ⟨H, hH, hbh, hfh⟩ := hD.common_hyper hB hf.1 hp hq hpq hpb hqb hpf hqf
    exact coplanar_project hdim hH hbh (sup_le hbh (le_sup_left.trans hfh))
      (sup_le hbh (le_sup_right.trans hfh)) (sup_le hbh (hrl.trans hfh))

theorem ray_test (hD : Design D) (hB : B ∈ D) (ha : IsAlpha D x) (hx : x ∉ B)
    (hp : p ≠ 0) (hq : q ≠ 0) (hr : r ≠ 0)
    (hpq : p ≠ q) (hpr : p ≠ r) (hqr : q ≠ r)
    (hpb : p ∈ B) (hqb : q ∈ B) (hrb : r ∈ B)
    {l m n : Finset (V ⧸ B)}
    (hl : l ∈ rays D B p) (hxl : B.mkQ x ∈ l)
    (hm : m ∈ rays D B q) (hxm : B.mkQ x ∈ m)
    (hn : n ∈ rays D B r) (hxn : B.mkQ x ∈ n) :
    PG3.Coplanar l m n ↔ p + q = r := by
  obtain ⟨P, hP, hpP, rfl⟩ := ray_through hD hB hpb hl hxl
  obtain ⟨Q, hQ, hqQ, rfl⟩ := ray_through hD hB hqb hm hxm
  obtain ⟨R, hR, hrR, rfl⟩ := ray_through hD hB hrb hn hxn
  exact coplanar_iff hD hB ha hx hp hq hr hpq hpr hqr hpb hqb hrb hP hQ hR hpP hqQ hrR

end BinaryFano
