import AlphaPointBound.Plane26Def

/-!
# Additional incidence counts in the order-four plane

An exterior pencil meets a marked subset with total multiplicity equal
to its size. This gives the mixed moment of two disjoint subsets, and
also implies that two lines meet.
-/

open Finset

namespace BinaryFano.Plane

variable {P : Type*} [DecidableEq P] {U : Finset P} {L : Finset (Finset P)}

theorem exterior (hsub : ∀ l ∈ L, l ⊆ U)
    (hpair : ∀ p ∈ U, ∀ q ∈ U, p ≠ q → ∃! l, l ∈ L ∧ p ∈ l ∧ q ∈ l)
    (f : P → Prop) [DecidablePred f] {p : P} (hp : p ∈ U) (hpf : ¬ f p) :
    ∑ l ∈ L.filter (p ∈ ·), (l.filter f).card = (U.filter f).card := by
  let M := L.filter (p ∈ ·)
  have hM (l) (hl : l ∈ M) := hsub l (mem_filter.mp hl).1
  have hu (q : P) (hq : q ∈ U.filter f) : (M.filter (q ∈ ·)).card = 1 := by
    obtain ⟨hqU, hqf⟩ := mem_filter.mp hq
    obtain ⟨l, ⟨hl, hpl, hql⟩, huniq⟩ :=
      hpair p hp q hqU (fun he => hpf (he.symm ▸ hqf))
    refine card_eq_one.mpr ⟨l, ?_⟩
    ext m
    simp only [M, mem_filter, mem_singleton]
    exact ⟨fun h => huniq m ⟨h.1.1, h.1.2, h.2⟩, by
      rintro rfl
      exact ⟨⟨hl, hpl⟩, hql⟩⟩
  have h := incidence hM f (fun _ => 1)
  simp only [mul_one, ← card_eq_sum_ones] at h
  rw [h, sum_congr rfl hu, ← card_eq_sum_ones]

/-- The ordered pairs drawn from disjoint classes each occur on one line. -/
theorem mixed (hsub : ∀ l ∈ L, l ⊆ U)
    (hpair : ∀ p ∈ U, ∀ q ∈ U, p ≠ q → ∃! l, l ∈ L ∧ p ∈ l ∧ q ∈ l)
    (f g : P → Prop) [DecidablePred f] [DecidablePred g] (hd : ∀ p, f p → ¬ g p) :
    ∑ l ∈ L, (l.filter f).card * (l.filter g).card =
      (U.filter f).card * (U.filter g).card := by
  rw [incidence hsub f (fun l => (l.filter g).card)]
  refine (sum_eq_card_nsmul ?_).trans (smul_eq_mul _ _)
  intro p hp
  exact exterior hsub hpair g (mem_filter.mp hp).1 (hd p (mem_filter.mp hp).2)

private theorem inter_le_one (hsub : ∀ l ∈ L, l ⊆ U)
    (hpair : ∀ p ∈ U, ∀ q ∈ U, p ≠ q → ∃! l, l ∈ L ∧ p ∈ l ∧ q ∈ l)
    {l m : Finset P} (hl : l ∈ L) (hm : m ∈ L) (hne : l ≠ m) :
    (l ∩ m).card ≤ 1 := by
  refine card_le_one.mpr fun p hp q hq => ?_
  obtain ⟨hpl, hpm⟩ := mem_inter.mp hp
  obtain ⟨hql, hqm⟩ := mem_inter.mp hq
  by_contra hpq
  have hu := hpair p (hsub l hl hpl) q (hsub l hl hql) hpq
  exact hne (hu.unique ⟨hl, hpl, hql⟩ ⟨hm, hpm, hqm⟩)

/-- For any point outside a line, all five lines through that point
must meet the given line. -/
theorem meet (hsub : ∀ l ∈ L, l ⊆ U) (hsize : ∀ l ∈ L, l.card = 5)
    (hdeg : ∀ p ∈ U, (L.filter (p ∈ ·)).card = 5)
    (hpair : ∀ p ∈ U, ∀ q ∈ U, p ≠ q → ∃! l, l ∈ L ∧ p ∈ l ∧ q ∈ l)
    {l m : Finset P} (hl : l ∈ L) (hm : m ∈ L) : ∃ p ∈ l, p ∈ m := by
  obtain ⟨p, hpl⟩ := card_pos.mp (show 0 < l.card by rw [hsize l hl]; decide)
  by_contra! hn
  let M := L.filter (p ∈ ·)
  have hp := hsub l hl hpl
  have hlM : l ∈ M := mem_filter.mpr ⟨hl, hpl⟩
  have hsum := exterior hsub hpair (· ∈ m) hp (hn p hpl)
  have hcap (b : Finset P) (hb : b ∈ M.erase l) : (b.filter (· ∈ m)).card ≤ 1 := by
    obtain ⟨hbL, hpb⟩ := mem_filter.mp (mem_erase.mp hb).2
    rw [show b.filter (· ∈ m) = b ∩ m by ext; simp]
    exact inter_le_one hsub hpair hbL hm (fun he => hn p hpl (he ▸ hpb))
  have ht := sum_le_card_nsmul _ _ 1 hcap
  have hz : (l.filter (· ∈ m)).card = 0 := card_eq_zero.mpr (filter_eq_empty_iff.mpr hn)
  have hU : U.filter (· ∈ m) = m := by
    ext y
    exact mem_filter.trans ⟨And.right, fun h => ⟨hsub m hm h, h⟩⟩
  rw [← sum_erase_add _ _ hlM, hz, hU, hsize m hm] at hsum
  rw [card_erase_of_mem hlM, show M.card = 5 from hdeg p hp, smul_eq_mul] at ht
  omega

/-- Two lines inside an eight-point subset would have at least two points
in common. -/
theorem five_empty_le_one (hsub : ∀ l ∈ L, l ⊆ U) (hsize : ∀ l ∈ L, l.card = 5)
    (hpair : ∀ p ∈ U, ∀ q ∈ U, p ≠ q → ∃! l, l ∈ L ∧ p ∈ l ∧ q ∈ l)
    (f : P → Prop) [DecidablePred f] (hk : (U.filter f).card = 8) :
    (L.filter fun l => (l.filter f).card = 5).card ≤ 1 := by
  have hinside (l : Finset P) (hl : l ∈ L.filter fun m => (m.filter f).card = 5) :
      l ⊆ U.filter f := by
    obtain ⟨hlL, hlf⟩ := mem_filter.mp hl
    have he : l.filter f = l := eq_of_subset_of_card_le (filter_subset _ _) (by
      rw [hlf, hsize l hlL])
    exact fun p hp => mem_filter.mpr ⟨hsub l hlL hp, (mem_filter.mp (he.symm ▸ hp)).2⟩
  refine card_le_one.mpr fun l hl m hm => ?_
  have hu := card_le_card (union_subset (hinside l hl) (hinside m hm))
  obtain ⟨hlL, _⟩ := mem_filter.mp hl
  obtain ⟨hmL, _⟩ := mem_filter.mp hm
  by_contra hne
  have hi := inter_le_one hsub hpair hlL hmL hne
  have he := card_union_add_card_inter l m
  rw [hsize l hlL, hsize m hmL] at he
  omega

/-- No double point lies on two lines of weight at least ten. -/
theorem heavy_incidence (hsub : ∀ l ∈ L, l ⊆ U) (w : P → ℕ)
    (H : Finset P → Prop) [DecidablePred H]
    (hH : ∀ l ∈ L, H l → 10 ≤ 1 + ∑ p ∈ l, w p)
    (hheavy : ∀ l ∈ L, ∀ m ∈ L, l ≠ m → 10 ≤ (1 + ∑ p ∈ l, w p) →
      10 ≤ (1 + ∑ p ∈ m, w p) → ∀ p ∈ l, p ∈ m → w p ≠ 2) :
    ∑ l ∈ L, (l.filter fun p => w p = 2).card * (if H l then 1 else 0) ≤
      (U.filter fun p => w p = 2).card := by
  rw [incidence hsub (fun p => w p = 2) (fun l => if H l then 1 else 0)]
  refine (sum_le_card_nsmul _ _ 1 ?_).trans_eq (by rw [smul_eq_mul, mul_one])
  intro p hp
  rw [← card_filter]
  refine card_le_one.mpr fun l hl m hm => ?_
  obtain ⟨hlp, hhl⟩ := mem_filter.mp hl
  obtain ⟨hmp, hhm⟩ := mem_filter.mp hm
  obtain ⟨hlL, hpl⟩ := mem_filter.mp hlp
  obtain ⟨hmL, hpm⟩ := mem_filter.mp hmp
  by_contra hne
  exact hheavy l hlL m hmL hne (hH l hlL hhl) (hH m hmL hhm) p hpl hpm (mem_filter.mp hp).2

end BinaryFano.Plane
