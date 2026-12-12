import AlphaPointBound.Plane26Count
import AlphaPointBound.Plane26Line

/-!
# Line charges in a plane carrying 26 marks

Each point carries up to two marks. The only extra hypothesis says that
two distinct lines with at least nine marks cannot share a doubly marked point.
-/

open Finset

namespace BinaryFano.Plane

variable {P : Type*} [DecidableEq P] {U : Finset P} {L : Finset (Finset P)}

/-- With eight empty points there are no single marks. Bound the charge using
the first two moments and the fact that each extreme intersection size
(zero and five) occurs at most once. -/
private theorem eight_total (hL : L.card = 21) (hsub : ∀ l ∈ L, l ⊆ U)
    (hsize : ∀ l ∈ L, l.card = 5) (hdeg : ∀ p ∈ U, (L.filter (p ∈ ·)).card = 5)
    (hpair : ∀ p ∈ U, ∀ q ∈ U, p ≠ q → ∃! l, l ∈ L ∧ p ∈ l ∧ q ∈ l)
    (f : P → Prop) [DecidablePred f] (hk : (U.filter f).card = 8)
    (hzero : (L.filter fun l => (l.filter f).card = 0).card ≤ 1) :
    165 ≤ ∑ l ∈ L, (27 * (if (l.filter f).card ≤ 1 then 1 else 0) +
      6 * (if (l.filter f).card = 0 then 1 else 0)) := by
  have hf := five_empty_le_one hsub hsize hpair f hk
  have hab := card_le_card (show (L.filter fun l => 4 ≤ (l.filter f).card) ⊆
      (L.filter fun l => 3 ≤ (l.filter f).card) from fun _ h =>
        mem_filter.mpr ⟨(mem_filter.mp h).1, (show 3 ≤ 4 by decide).trans (mem_filter.mp h).2⟩)
  have hi (i : ℕ) (h : i ≤ 5) :
      i + (if i ≤ 1 then 1 else 0) + (if i = 0 then 1 else 0) =
        2 + (if 3 ≤ i then 1 else 0) + (if 4 ≤ i then 1 else 0) +
          (if i = 5 then 1 else 0) := by
    interval_cases i <;> decide
  have hj (i : ℕ) (h : i ≤ 5) :
      i * (i - 1) + 2 * (if i ≤ 1 then 1 else 0) =
        2 + 4 * (if 3 ≤ i then 1 else 0) + 6 * (if 4 ≤ i then 1 else 0) +
          8 * (if i = 5 then 1 else 0) := by
    interval_cases i <;> decide
  have h5 (l : Finset P) (hl : l ∈ L) : (l.filter f).card ≤ 5 :=
    (card_filter_le l f).trans_eq (hsize l hl)
  have h₁ := sum_congr (s₁ := L) rfl (fun l hl => hi _ (h5 l hl))
  have h₂ := sum_congr (s₁ := L) rfl (fun l hl => hj _ (h5 l hl))
  simp only [sum_add_distrib, sum_const, smul_eq_mul, ← mul_sum, ← card_filter,
    first hsub hdeg f, pairs hsub hpair f, hk, hL] at h₁ h₂ ⊢
  by_cases hz : (L.filter fun l => (l.filter f).card = 0).card = 0 <;> omega

/-- A plane with 26 marks contributes at least 165 to the weighted count.
In a derived plane the last hypothesis comes from the high-multiplicity
projection bound for the original design. -/
theorem weight_26 (U : Finset P) (L : Finset (Finset P)) (w : P → ℕ)
    (hU : U.card = 21) (hL : L.card = 21)
    (hsub : ∀ l ∈ L, l ⊆ U) (hsize : ∀ l ∈ L, l.card = 5)
    (hdeg : ∀ p ∈ U, (L.filter (p ∈ ·)).card = 5)
    (hpair : ∀ p ∈ U, ∀ q ∈ U, p ≠ q → ∃! l, l ∈ L ∧ p ∈ l ∧ q ∈ l)
    (hw : ∀ p ∈ U, w p ≤ 2) (hsum : ∑ p ∈ U, w p = 26)
    (hheavy : ∀ l ∈ L, ∀ m ∈ L, l ≠ m → 10 ≤ (1 + ∑ p ∈ l, w p) →
      10 ≤ (1 + ∑ p ∈ m, w p) → ∀ p ∈ l, p ∈ m → w p ≠ 2) :
    165 ≤ ∑ l ∈ L, bill w l := by
  let e := fun p => w p = 0
  let s := fun p => w p = 1
  let d := fun p => w p = 2
  let m := fun p => 0 < w p
  have census (l : Finset P) (hl : l ⊆ U) :
      (l.filter e).card + (l.filter s).card + (l.filter d).card = l.card := by
    conv_rhs => rw [card_eq_sum_ones]
    simp only [e, s, d, card_filter, ← sum_add_distrib]
    refine sum_congr rfl fun p hp => ?_
    have := hw p (hl hp)
    split_ifs <;> omega
  have marks (l : Finset P) (hl : l ⊆ U) :
      ∑ p ∈ l, w p = (l.filter s).card + 2 * (l.filter d).card := by
    simp only [s, d, card_filter, mul_sum, ← sum_add_distrib]
    refine sum_congr rfl fun p hp => ?_
    have := hw p (hl hp)
    split_ifs <;> omega
  have size (l : Finset P) (hl : l ∈ L) :
      (l.filter e).card + (l.filter s).card + (l.filter d).card = 5 :=
    (census l (hsub l hl)).trans (hsize l hl)
  have payment (l : Finset P) (hl : l ∈ L) :
      bill w l = charge (l.filter s).card (l.filter d).card := by
    have hv : (l.filter e).card + (l.filter m).card = 5 := by
      simpa only [e, m, ← Nat.pos_iff_ne_zero] using
        (card_filter_add_card_filter_not (s := l) (fun p => w p = 0)).trans (hsize l hl)
    have he : (l.filter m).card = (l.filter s).card + (l.filter d).card := by
      have := size l hl
      omega
    unfold bill charge
    rw [he, marks l (hsub l hl), add_assoc]
  rw [sum_congr rfl payment]
  have h₁ := census U (Subset.refl U)
  have h₂ := marks U (Subset.refl U)
  have ht : (U.filter s).card = 16 - 2 * (U.filter e).card := by omega
  have hd : (U.filter d).card = 5 + (U.filter e).card := by omega
  have hk : (U.filter e).card ≤ 8 := by omega
  by_cases h5 : (U.filter e).card ≤ 5
  · have hb := sum_le_sum (s := L) (fun l hl => charge_small (size l hl))
    simp only [sum_add_distrib, sum_const, smul_eq_mul, ← mul_sum, hL,
      first hsub hdeg e, first hsub hdeg s, pairs hsub hpair e, pairs hsub hpair s,
      ht] at hb
    interval_cases (U.filter e).card <;> omega
  rcases show (U.filter e).card = 6 ∨ (U.filter e).card = 7 ∨ (U.filter e).card = 8 by
    omega with h | h | h
  · let H (l : Finset P) := 10 ≤ 1 + (l.filter s).card + 2 * (l.filter d).card
    have hH (l : Finset P) (hl : l ∈ L) (hh : H l) : 10 ≤ 1 + ∑ p ∈ l, w p := by
      rw [marks l (hsub l hl), ← add_assoc]
      exact hh
    have hu := heavy_incidence hsub w H hH hheavy
    have hm := mixed hsub hpair e s (fun p hp => by unfold e at hp; unfold s; omega)
    have hb := sum_le_sum (s := L) (fun l hl => charge_six (size l hl))
    simp only [sum_add_distrib, sum_const, smul_eq_mul, ← mul_sum, hL, hm,
      first hsub hdeg e, first hsub hdeg s, pairs hsub hpair e, ht, h] at hb
    change ∑ l ∈ L, (l.filter d).card * (if H l then 1 else 0) ≤ (U.filter d).card at hu
    unfold H at hu
    omega
  · have h2 (l : Finset P) (hl : l ∈ L) : (l.filter s).card ≤ 2 :=
      (card_le_card (filter_subset_filter s (hsub l hl))).trans (by omega)
    have hb := sum_le_sum (s := L) (fun l hl => charge_seven (size l hl) (h2 l hl))
    simp only [sum_add_distrib, sum_const, smul_eq_mul, ← mul_sum, ← card_filter,
      first hsub hdeg e, pairs hsub hpair s, hL, ht, h] at hb
    have hc := seven_cover hsub hsize hdeg hpair e h
    have hg := few_secants hL hsub hsize hdeg hpair e (by omega) (by omega)
    omega
  · have hs (l : Finset P) (hl : l ∈ L) : (l.filter s).card = 0 := by
      have := card_le_card (filter_subset_filter s (hsub l hl))
      omega
    have ht₀ (l : Finset P) (hl : l ∈ L) (he : (l.filter e).card = 0) :
        l.filter d = l := by
      apply eq_of_subset_of_card_le (filter_subset _ _)
      have := size l hl
      rw [hsize l hl]
      have := hs l hl
      omega
    have hv (l : Finset P) (hl : l ∈ L) (he : (l.filter e).card = 0) :
        10 ≤ 1 + ∑ p ∈ l, w p := by
      rw [marks l (hsub l hl), ht₀ l hl he, hsize l hl]
      omega
    have hz : (L.filter fun l => (l.filter e).card = 0).card ≤ 1 := by
      refine card_le_one.mpr fun l hl b hb => ?_
      obtain ⟨hlL, hel⟩ := mem_filter.mp hl
      obtain ⟨hbL, heb⟩ := mem_filter.mp hb
      obtain ⟨p, hpl, hpb⟩ := meet hsub hsize hdeg hpair hlL hbL
      by_contra hne
      apply hheavy l hlL b hbL hne (hv l hlL hel) (hv b hbL heb) p hpl hpb
      exact (mem_filter.mp (show p ∈ l.filter d by rw [ht₀ l hlL hel]; exact hpl)).2
    refine (eight_total hL hsub hsize hdeg hpair e h hz).trans_eq ?_
    refine sum_congr rfl fun l hl => ?_
    rw [hs l hl]
    have hi := size l hl
    rw [hs l hl, add_zero] at hi
    exact (charge_eight hi).symm

end BinaryFano.Plane
