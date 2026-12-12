import D5.S3.Geometry.FiniteGeometry.BinaryHyperplaneSections.SectionGeometry

/-!
# Marked lines of a plane of order four

The argument is combinatorial. We allow any incidence system on a finite ground set
with the displayed plane parameters. A weight at a point counts zero, one or two
marks. We seek lines meeting at least four marked points, at least two of which
are doubly marked.
-/

open Finset

namespace BinaryFano.Plane

variable {P : Type*} [DecidableEq P] {U : Finset P} {L : Finset (Finset P)}

theorem slice (f : P → Prop) [DecidablePred f] {l : Finset P} (hl : l ⊆ U) :
    (U.filter f).filter (· ∈ l) = l.filter f := by
  ext p
  simp only [mem_filter]
  exact ⟨fun h => ⟨h.2, h.1.2⟩, fun h => ⟨⟨hl h.1, h.2⟩, h.1⟩⟩

/-- Count incidences with a marked subset, weighted by line. -/
theorem incidence (hsub : ∀ l ∈ L, l ⊆ U)
    (f : P → Prop) [DecidablePred f] (a : Finset P → ℕ) :
    ∑ l ∈ L, (l.filter f).card * a l =
      ∑ p ∈ U.filter f, ∑ l ∈ L.filter (p ∈ ·), a l := by
  symm
  calc
    _ = ∑ p ∈ U.filter f, ∑ l ∈ L, if p ∈ l then a l else 0 :=
      sum_congr rfl fun p _ => sum_filter (p ∈ ·) a
    _ = ∑ l ∈ L, ∑ p ∈ U.filter f, if p ∈ l then a l else 0 := sum_comm
    _ = _ := by
      refine sum_congr rfl fun l hl => ?_
      rw [← sum_filter, slice f (hsub l hl), sum_const, smul_eq_mul]

/-- The other marked points occur just once among the lines through a marked point. -/
theorem pencil (hsub : ∀ l ∈ L, l ⊆ U)
    (hpair : ∀ p ∈ U, ∀ q ∈ U, p ≠ q → ∃! l, l ∈ L ∧ p ∈ l ∧ q ∈ l)
    (f : P → Prop) [DecidablePred f] {p : P} (hp : p ∈ U.filter f) :
    ∑ l ∈ L.filter (p ∈ ·), ((l.filter f).card - 1) = (U.filter f).card - 1 := by
  let X := (U.filter f).erase p
  let M := L.filter (p ∈ ·)
  have hi (l : Finset P) (hl : l ∈ M) :
      (l.filter f).card - 1 = (X.filter (· ∈ l)).card := by
    obtain ⟨hlL, hpl⟩ := mem_filter.mp hl
    unfold X
    rw [filter_erase, slice f (hsub l hlL), card_erase_of_mem]
    exact mem_filter.mpr ⟨hpl, (mem_filter.mp hp).2⟩
  have hu (q : P) (hq : q ∈ X) : (M.filter (q ∈ ·)).card = 1 := by
    obtain ⟨hne, hq'⟩ := mem_erase.mp hq
    obtain ⟨l, ⟨hl, hpl, hql⟩, huniq⟩ :=
      hpair p (mem_filter.mp hp).1 q (mem_filter.mp hq').1 hne.symm
    refine card_eq_one.mpr ⟨l, ?_⟩
    ext m
    simp only [M, mem_filter, mem_singleton]
    exact ⟨fun h => huniq m ⟨h.1.1, h.1.2, h.2⟩, by
      rintro rfl
      exact ⟨⟨hl, hpl⟩, hql⟩⟩
  calc
    _ = ∑ l ∈ M, (X.filter (· ∈ l)).card := sum_congr rfl hi
    _ = ∑ q ∈ X, (M.filter (q ∈ ·)).card := by
      simp_rw [card_filter]
      exact sum_comm
    _ = ∑ _ ∈ X, 1 := sum_congr rfl hu
    _ = _ := by rw [← card_eq_sum_ones, card_erase_of_mem hp]

/-- Ordered pair moment of the number of marked points on each line. -/
theorem pairs (hsub : ∀ l ∈ L, l ⊆ U)
    (hpair : ∀ p ∈ U, ∀ q ∈ U, p ≠ q → ∃! l, l ∈ L ∧ p ∈ l ∧ q ∈ l)
    (f : P → Prop) [DecidablePred f] :
    ∑ l ∈ L, (l.filter f).card * ((l.filter f).card - 1) =
      (U.filter f).card * ((U.filter f).card - 1) := by
  rw [incidence hsub f (fun l => (l.filter f).card - 1),
    sum_eq_card_nsmul (fun _ hp => pencil hsub hpair f hp), smul_eq_mul]

theorem first (hsub : ∀ l ∈ L, l ⊆ U)
    (hdeg : ∀ p ∈ U, (L.filter (p ∈ ·)).card = 5)
    (f : P → Prop) [DecidablePred f] :
    ∑ l ∈ L, (l.filter f).card = (U.filter f).card * 5 := by
  have h := incidence hsub f (fun _ => 1)
  simp only [mul_one, ← card_eq_sum_ones] at h
  rw [h, sum_eq_card_nsmul (fun p hp => hdeg p (mem_filter.mp hp).1), smul_eq_mul]

/-- Seven points are covered by their trisecants and longer secants. The five lines
through any such point have to accommodate the other six points. -/
theorem seven_cover (hsub : ∀ l ∈ L, l ⊆ U)
    (hsize : ∀ l ∈ L, l.card = 5) (hdeg : ∀ p ∈ U, (L.filter (p ∈ ·)).card = 5)
    (hpair : ∀ p ∈ U, ∀ q ∈ U, p ≠ q → ∃! l, l ∈ L ∧ p ∈ l ∧ q ∈ l)
    (f : P → Prop) [DecidablePred f] (h : (U.filter f).card = 7) :
    7 ≤ 3 * (L.filter fun l => 3 ≤ (l.filter f).card).card +
      2 * (L.filter fun l => 4 ≤ (l.filter f).card).card := by
  let S := L.filter fun l => 3 ≤ (l.filter f).card
  have cover : U.filter f ⊆ S.biUnion (fun l => l.filter f) := by
    intro p hp
    have hsum := pencil hsub hpair f hp
    obtain ⟨l, hl, h3⟩ : ∃ l ∈ L.filter (p ∈ ·), 3 ≤ (l.filter f).card := by
      by_contra! hn
      have hu := sum_le_card_nsmul (L.filter (p ∈ ·)) (fun l => (l.filter f).card - 1) 1
        (fun l hl => by have := hn l hl; omega)
      rw [hsum, h, hdeg p (mem_filter.mp hp).1, smul_eq_mul] at hu
      omega
    exact mem_biUnion.mpr ⟨l, mem_filter.mpr ⟨(mem_filter.mp hl).1, h3⟩,
      mem_filter.mpr ⟨(mem_filter.mp hl).2, (mem_filter.mp hp).2⟩⟩
  have ht := (card_le_card cover).trans card_biUnion_le
  have hu : ∑ l ∈ S, (l.filter f).card ≤
      ∑ l ∈ S, (3 + 2 * (if 4 ≤ (l.filter f).card then 1 else 0)) := by
    refine sum_le_sum fun l hl => ?_
    have := (card_filter_le l f).trans_eq (hsize l (mem_filter.mp hl).1)
    split <;> omega
  rw [sum_add_distrib, sum_const, smul_eq_mul, ← mul_sum, ← card_filter] at hu
  have hb := card_le_card (filter_subset_filter (fun l => 4 ≤ (l.filter f).card)
    (show S ⊆ L from filter_subset _ _))
  change 7 ≤ 3 * S.card + _
  omega

/-- Count an extra two units for a trisecant and another three for a longer secant
in the lower bound for the number of lines with zero or one marked point. -/
theorem few_secants (hL : L.card = 21) (hsub : ∀ l ∈ L, l ⊆ U)
    (hsize : ∀ l ∈ L, l.card = 5) (hdeg : ∀ p ∈ U, (L.filter (p ∈ ·)).card = 5)
    (hpair : ∀ p ∈ U, ∀ q ∈ U, p ≠ q → ∃! l, l ∈ L ∧ p ∈ l ∧ q ∈ l)
    (f : P → Prop) [DecidablePred f] (hlo : 6 ≤ (U.filter f).card)
    (hhi : (U.filter f).card ≤ 7) :
    6 ≤ (L.filter fun l => (l.filter f).card ≤ 1).card := by
  have hi (i : ℕ) (h : i ≤ 5) :
      2 + 4 * (if 3 ≤ i then 1 else 0) + 6 * (if 4 ≤ i then 1 else 0) ≤
        i * (i - 1) + 2 * (if i ≤ 1 then 1 else 0) := by
    interval_cases i <;> decide
  have hsum := sum_le_sum (s := L) (fun l hl =>
    hi (l.filter f).card ((card_filter_le l f).trans_eq (hsize l hl)))
  simp only [sum_add_distrib, sum_const, smul_eq_mul, ← mul_sum, ← card_filter,
    pairs hsub hpair f, hL] at hsum
  rcases show (U.filter f).card = 6 ∨ (U.filter f).card = 7 by omega with h | h
  · rw [h] at hsum
    omega
  · rw [h] at hsum
    have hcover := seven_cover hsub hsize hdeg hpair f h
    by_cases h4 : (L.filter fun l => 4 ≤ (l.filter f).card).card = 0 <;> omega

/-- For a line with `i` empty and `j` doubly marked points, charge one unit
for a good line and allow one lost unit per pair of empty points. -/
theorem line_inequality (i j : ℕ) (hj : j ≤ 5) :
    6 * j ≤ 6 + j * (j - 1) + 3 * (i * (i - 1)) +
      6 * (if i ≤ 1 ∧ 2 ≤ j then 1 else 0) := by
  by_cases hi : i ≤ 1
  · interval_cases j <;> split <;> omega
  · have h2 : 2 ≤ i * (i - 1) :=
      Nat.mul_le_mul (show 2 ≤ i by omega) (show 1 ≤ i - 1 by omega)
    interval_cases j <;> split <;> omega

private theorem many_doubles (hL : L.card = 21) (hsub : ∀ l ∈ L, l ⊆ U)
    (hsize : ∀ l ∈ L, l.card = 5) (hdeg : ∀ p ∈ U, (L.filter (p ∈ ·)).card = 5)
    (hpair : ∀ p ∈ U, ∀ q ∈ U, p ≠ q → ∃! l, l ∈ L ∧ p ∈ l ∧ q ∈ l)
    (f g : P → Prop) [DecidablePred f] [DecidablePred g]
    (hk : (U.filter f).card ≤ 5) (ht : (U.filter g).card = 7 + (U.filter f).card) :
    7 ≤ (L.filter fun l => (l.filter f).card ≤ 1 ∧ 2 ≤ (l.filter g).card).card := by
  have hsum := sum_le_sum (s := L) (fun l hl =>
    line_inequality (l.filter f).card (l.filter g).card
      ((card_filter_le l g).trans_eq (hsize l hl)))
  simp only [sum_add_distrib, sum_const, smul_eq_mul, ← mul_sum, ← card_filter,
    first hsub hdeg g, pairs hsub hpair f, pairs hsub hpair g, hL, ht] at hsum
  interval_cases (U.filter f).card <;> omega

/-- In a plane of order four with 28 marks, at most two per point, at least six
lines contain four or more marked points and two or more doubly marked points. -/
theorem six_good (U : Finset P) (L : Finset (Finset P)) (w : P → ℕ)
    (hU : U.card = 21) (hL : L.card = 21)
    (hsub : ∀ l ∈ L, l ⊆ U) (hsize : ∀ l ∈ L, l.card = 5)
    (hdeg : ∀ p ∈ U, (L.filter (p ∈ ·)).card = 5)
    (hpair : ∀ p ∈ U, ∀ q ∈ U, p ≠ q → ∃! l, l ∈ L ∧ p ∈ l ∧ q ∈ l)
    (hw : ∀ p ∈ U, w p ≤ 2) (hsum : ∑ p ∈ U, w p = 28) :
    6 ≤ (L.filter fun l => 4 ≤ (l.filter fun p => 0 < w p).card ∧
      2 ≤ (l.filter fun p => w p = 2).card).card := by
  let e := fun p => w p = 0
  let d := fun p => w p = 2
  let s := fun p => w p = 1
  let m := fun p => 0 < w p
  have empty_marked (l : Finset P) : (l.filter e).card + (l.filter m).card = l.card := by
    simpa only [e, m, ← Nat.pos_iff_ne_zero] using
      card_filter_add_card_filter_not (s := l) (fun p => w p = 0)
  have single_double (l : Finset P) (hl : l ⊆ U) :
      (l.filter s).card + (l.filter d).card = (l.filter m).card := by
    simp only [s, d, m, card_filter, ← sum_add_distrib]
    refine sum_congr rfl fun p hp => ?_
    have := hw p (hl hp)
    split_ifs <;> omega
  have total : (U.filter m).card + (U.filter d).card = 28 := by
    rw [← hsum]
    simp only [m, d, card_filter, ← sum_add_distrib]
    refine sum_congr rfl fun p hp => ?_
    have := hw p hp
    split_ifs <;> omega
  have h₁ := empty_marked U
  have h₂ := single_double U (Subset.refl U)
  have ht : (U.filter d).card = 7 + (U.filter e).card := by omega
  have hk : (U.filter e).card ≤ 7 := by omega
  by_cases h : (U.filter e).card ≤ 5
  · have hg := many_doubles hL hsub hsize hdeg hpair e d h ht
    refine le_trans (show 6 ≤ _ from (show 6 ≤ 7 by decide).trans hg) (card_le_card ?_)
    intro l hl
    obtain ⟨hlL, he, hd⟩ := mem_filter.mp hl
    have h₃ := empty_marked l
    have h₄ := hsize l hlL
    exact mem_filter.mpr ⟨hlL, show 4 ≤ (l.filter m).card by omega, hd⟩
  · have hg := few_secants hL hsub hsize hdeg hpair e (by omega) hk
    refine hg.trans (card_le_card ?_)
    intro l hl
    obtain ⟨hlL, he⟩ := mem_filter.mp hl
    have h₃ := empty_marked l
    have h₄ := hsize l hlL
    have h₅ := single_double l (hsub l hlL)
    have h₆ := card_le_card (filter_subset_filter s (hsub l hlL))
    exact mem_filter.mpr ⟨hlL, show 4 ≤ (l.filter m).card by omega,
      show 2 ≤ (l.filter d).card by omega⟩

/-! ## Counting the marks on the good lines -/

/-- A line with no empty point pays ten units unless its single marks
already give an adequate ordered-pair count. A line with one empty point
only needs to pay five units. -/
private theorem line_budget (i j d u : ℕ) (hs : i + j + d = 5)
    (h : i ≤ 1 → 2 ≤ d → u = 1 + j + 2 * d) :
    60 ≤ 6 * u + 30 * i + 5 * (j * (j - 1)) := by
  by_cases hi : 1 < i
  · omega
  by_cases hd : 2 ≤ d
  · have hu := h (by omega) hd
    by_cases h₃ : 3 ≤ j
    · have h₆ : 3 * 2 ≤ j * (j - 1) := Nat.mul_le_mul h₃ (by omega)
      omega
    by_cases hj : 2 ≤ j
    · have h₂ : 2 * 1 ≤ j * (j - 1) := Nat.mul_le_mul hj (by omega)
      omega
    · omega
  · by_cases h₀ : i = 0
    · have h₄ : 4 * 3 ≤ j * (j - 1) := Nat.mul_le_mul (by omega) (by omega)
      omega
    · have h₃ : 3 * 2 ≤ j * (j - 1) := Nat.mul_le_mul (by omega) (by omega)
      omega

/-- Seven empty points leave just one single mark. In this case retain
the contribution of each trisecant and each longer secant of the empty set. -/
private theorem line_budget_seven (i j d u : ℕ) (hs : i + j + d = 5)
    (h : i ≤ 1 → 2 ≤ d → u = 1 + j + 2 * d) (hj : j ≤ 1) :
    7 * (if i ≤ 1 then 1 else 0) + 4 + 2 * (if 3 ≤ i then 1 else 0) +
      2 * (if 4 ≤ i then 1 else 0) ≤ u + j + 2 * i := by
  by_cases hi : i ≤ 1
  · have hu := h hi (by omega)
    split_ifs <;> omega
  · split_ifs <;> omega

/-- For 27 marks with at least one empty point, the good lines contribute
at least 55 when each counts once plus its total number of marks. -/
theorem weight_good_of_one (U : Finset P) (L : Finset (Finset P)) (w : P → ℕ)
    (hU : U.card = 21) (hL : L.card = 21)
    (hsub : ∀ l ∈ L, l ⊆ U) (hsize : ∀ l ∈ L, l.card = 5)
    (hdeg : ∀ p ∈ U, (L.filter (p ∈ ·)).card = 5)
    (hpair : ∀ p ∈ U, ∀ q ∈ U, p ≠ q → ∃! l, l ∈ L ∧ p ∈ l ∧ q ∈ l)
    (hw : ∀ p ∈ U, w p ≤ 2) (hsum : ∑ p ∈ U, w p = 27)
    (hk : 1 ≤ (U.filter fun p => w p = 0).card) :
    55 ≤ ∑ l ∈ L.filter (fun l => 4 ≤ (l.filter fun p => 0 < w p).card ∧
      2 ≤ (l.filter fun p => w p = 2).card), (1 + ∑ p ∈ l, w p) := by
  let e := fun p => w p = 0
  let s := fun p => w p = 1
  let d := fun p => w p = 2
  let m := fun p => 0 < w p
  let W := fun l : Finset P =>
    if 4 ≤ (l.filter m).card ∧ 2 ≤ (l.filter d).card then 1 + ∑ p ∈ l, w p else 0
  rw [sum_filter]
  change 55 ≤ ∑ l ∈ L, W l
  change 1 ≤ (U.filter e).card at hk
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
  have payment (l : Finset P) (hl : l ∈ L) (he : (l.filter e).card ≤ 1)
      (hd : 2 ≤ (l.filter d).card) : W l = 1 + (l.filter s).card + 2 * (l.filter d).card := by
    have hv : (l.filter e).card + (l.filter m).card = 5 := by
      simpa only [e, m, ← Nat.pos_iff_ne_zero] using
        (card_filter_add_card_filter_not (s := l) (fun p => w p = 0)).trans (hsize l hl)
    unfold W
    rw [ite_eq_left ⟨by omega, hd⟩, marks l (hsub l hl), add_assoc]
  have h₁ := census U (Subset.refl U)
  have h₂ := marks U (Subset.refl U)
  have ht : (U.filter s).card = 15 - 2 * (U.filter e).card := by omega
  have hk' : (U.filter e).card ≤ 7 := by omega
  by_cases h : (U.filter e).card ≤ 6
  · have hh := sum_le_sum (s := L) (fun l hl =>
      line_budget _ _ _ _ (size l hl) (payment l hl))
    simp only [sum_add_distrib, sum_const, smul_eq_mul, ← mul_sum, hL, first hsub hdeg e,
      pairs hsub hpair s, ht] at hh
    interval_cases (U.filter e).card <;> omega
  · have he : (U.filter e).card = 7 := by omega
    have hs : (U.filter s).card = 1 := by omega
    have hj (l : Finset P) (hl : l ∈ L) : (l.filter s).card ≤ 1 :=
      (card_le_card (filter_subset_filter s (hsub l hl))).trans_eq hs
    have hh := sum_le_sum (s := L) (fun l hl =>
      line_budget_seven _ _ _ _ (size l hl) (payment l hl) (hj l hl))
    simp only [sum_add_distrib, sum_const, smul_eq_mul, ← mul_sum, ← card_filter,
      first hsub hdeg e, first hsub hdeg s, hL, he, hs] at hh
    have hc := seven_cover hsub hsize hdeg hpair e he
    have hg := few_secants hL hsub hsize hdeg hpair e (by omega) hk'
    omega

/-- Variant with the two-empty-point hypothesis supplied by the design argument. -/
theorem weight_good (U : Finset P) (L : Finset (Finset P)) (w : P → ℕ)
    (hU : U.card = 21) (hL : L.card = 21)
    (hsub : ∀ l ∈ L, l ⊆ U) (hsize : ∀ l ∈ L, l.card = 5)
    (hdeg : ∀ p ∈ U, (L.filter (p ∈ ·)).card = 5)
    (hpair : ∀ p ∈ U, ∀ q ∈ U, p ≠ q → ∃! l, l ∈ L ∧ p ∈ l ∧ q ∈ l)
    (hw : ∀ p ∈ U, w p ≤ 2) (hsum : ∑ p ∈ U, w p = 27)
    (hk : 2 ≤ (U.filter fun p => w p = 0).card) :
    55 ≤ ∑ l ∈ L.filter (fun l => 4 ≤ (l.filter fun p => 0 < w p).card ∧
      2 ≤ (l.filter fun p => w p = 2).card), (1 + ∑ p ∈ l, w p) :=
  weight_good_of_one U L w hU hL hsub hsize hdeg hpair hw hsum (by omega)

end BinaryFano.Plane
