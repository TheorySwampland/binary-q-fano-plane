import AlphaPointBound.CapSection16
import AlphaPointBound.CapSectionPair
import AlphaPointBound.Star

/-!
# At most fifteen focal cap points under the block condition

## A cubic identity for a cap of sixteen points

Over the binary field a nondegenerate pairing gives a family of signs
indexed by the points of the cap. The first and third moments of their sum
vanish by nonvanishing of the points and absence of collinear triples.
The diagonal gives its second moment.
-/

open scoped Classical BigOperators
open LinearMap (BilinForm)
open BinaryFano

namespace Kurz42.Section

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable (hV : Module.finrank Binary V = 6)
variable {b : BilinForm Binary V} {A : Finset V}

/-- The number of cap points whose polar contains `x`. -/
noncomputable def polarCount (A : Finset V) (b : BilinForm Binary V) (x : V) : ℕ :=
  (A.filter fun p => b p x = 0).card

def polarCubic (r : ℕ) : ℤ := ((r : ℤ) - 5) * ((r : ℤ) - 9)^2

private def polarSign (b : BilinForm Binary V) (p x : V) : ℤ :=
  if b p x = 0 then 1 else -1

private noncomputable def signSum (A : Finset V) (b : BilinForm Binary V) (x : V) : ℤ :=
  ∑ p ∈ A, polarSign b p x

omit [Fintype V] in
private theorem polarSign_add (b : BilinForm Binary V) (p q x : V) :
    polarSign b (p + q) x = polarSign b p x * polarSign b q x := by
  unfold polarSign
  rw [map_add, LinearMap.add_apply]
  rcases binary_cases (b p x) with h | h <;>
    rcases binary_cases (b q x) with k | k <;> rw [h, k] <;> decide

include hV in
private theorem polarSign_sum (hnd : b.Nondegenerate) (p : V) :
    ∑ x : V, polarSign b p x = if p = 0 then 64 else 0 := by
  by_cases h : p = 0
  · have hc : Fintype.card V = 64 := by
      rw [Module.card_eq_pow_finrank (K := Binary), ZMod.card, hV]
      decide
    simp [h, polarSign, hc]
  obtain ⟨q, hq⟩ : ∃ q, b p q ≠ 0 := by
    by_contra! he
    exact h (hnd.1 p he)
  have hv : b p q = 1 := (binary_cases _).resolve_left hq
  have hneg (x : V) : -polarSign b p x = polarSign b p (x + q) := by
    unfold polarSign
    rw [map_add, hv]
    rcases binary_cases (b p x) with he | he <;> rw [he] <;> decide
  have he := Fintype.sum_equiv (Equiv.addRight q) (fun x => -polarSign b p x)
    (polarSign b p) hneg
  rw [Finset.sum_neg_distrib] at he
  rw [ite_eq_right h]
  omega

include hV in
private theorem signSum_pairing (hnd : b.Nondegenerate) (A : Finset V) (p : V) :
    ∑ x : V, polarSign b p x * signSum A b x = if p ∈ A then 64 else 0 := by
  have he (q : V) : p + q = 0 ↔ q = p := by
    constructor
    · exact fun h => add_left_cancel (h.trans (binary_add_self p).symm)
    · rintro rfl
      exact binary_add_self _
  simp only [signSum, Finset.mul_sum, ← polarSign_add]
  rw [Finset.sum_comm]
  simp_rw [polarSign_sum hV hnd, he]
  simp

omit [Fintype V] in
private theorem signSum_eq (hm : A.card = 16) (b : BilinForm Binary V) (x : V) :
    signSum A b x = 2 * (polarCount A b x : ℤ) - 16 := by
  have hl (p : V) : polarSign b p x = 2 * (if b p x = 0 then (1 : ℤ) else 0) - 1 := by
    unfold polarSign
    split_ifs <;> decide
  rw [signSum, Finset.sum_congr rfl (fun p _ => hl p), Finset.sum_sub_distrib,
    ← Finset.mul_sum, ← Finset.sum_filter, Finset.sum_const, Finset.sum_const,
    nsmul_eq_mul, nsmul_eq_mul, hm]
  simp [polarCount]

include hV in
/-- The polynomial is negative for counts below five, and positive at
six and seven. Its total over the 63 nonzero directions is fixed. -/
theorem cap_cubic_identity (hm : A.card = 16) (hcap : Cap A)
    (hnd : b.Nondegenerate) :
    ∑ x ∈ points ⊤, polarCubic (polarCount A b x) = -91 := by
  let w := signSum A b
  have hv : Fintype.card V = 64 := by
    rw [Module.card_eq_pow_finrank (K := Binary), ZMod.card, hV]
    decide
  have h₁ : ∑ x : V, w x = 0 := by
    have hn (p : V) (hp : p ∈ A) : p ≠ 0 := by
      intro h
      exact hcap p hp p hp (by simpa [h] using hp)
    unfold w signSum
    rw [Finset.sum_comm]
    exact Finset.sum_eq_zero (fun p hp =>
      (polarSign_sum hV hnd p).trans (ite_eq_right (hn p hp)))
  have h₂ : ∑ x : V, w x ^ 2 = 1024 := by
    have hx (x : V) : w x ^ 2 = ∑ p ∈ A, polarSign b p x * w x := by
      rw [pow_two, ← Finset.sum_mul]; rfl
    rw [Finset.sum_congr rfl (fun x _ => hx x), Finset.sum_comm]
    have he (p : V) (hp : p ∈ A) : ∑ x : V, polarSign b p x * w x = 64 :=
      (signSum_pairing hV hnd A p).trans (ite_eq_left hp)
    rw [Finset.sum_congr rfl he]
    simp [hm]
  have h₃ : ∑ x : V, w x ^ 3 = 0 := by
    have hx (x : V) : w x ^ 3 =
        ∑ p ∈ A, ∑ q ∈ A, polarSign b (p + q) x * w x := by
      simp_rw [polarSign_add, ← Finset.sum_mul, ← Finset.mul_sum]
      rw [← Finset.sum_mul]
      change w x ^ 3 = w x * w x * w x
      ring
    rw [Finset.sum_congr rfl (fun x _ => hx x), Finset.sum_comm]
    apply Finset.sum_eq_zero
    intro p hp
    rw [Finset.sum_comm]
    exact Finset.sum_eq_zero (fun q hq =>
      (signSum_pairing hV hnd A (p + q)).trans (ite_eq_right (hcap p hp q hq)))
  have hpoly (x : V) : 8 * polarCubic (polarCount A b x) =
      w x ^ 3 + 2 * w x ^ 2 - 20 * w x + 24 := by
    unfold w polarCubic
    rw [signSum_eq hm]
    ring
  have ht : ∑ x : V, 8 * polarCubic (polarCount A b x) =
      ∑ x : V, (w x ^ 3 + 2 * w x ^ 2 - 20 * w x + 24) :=
    Finset.sum_congr rfl (fun x _ => hpoly x)
  simp only [Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
    h₁, h₂, h₃, Finset.sum_const, Finset.card_univ, hv, nsmul_eq_mul] at ht
  have hz : polarCubic (polarCount A b 0) = 539 := by
    rw [polarCount, Finset.filter_true_of_mem (by simp), hm]
    decide
  have he : points (⊤ : Submodule Binary V) = Finset.univ.erase 0 := by
    ext x
    simp
  rw [he]
  rw [← Finset.sum_erase_add _ _ (Finset.mem_univ (0 : V)), hz] at ht
  omega

end Kurz42.Section

/-!
## Even block intersections and the polar of the sum

For sixteen selected foci, the blocks meeting the set evenly have odd
degree exactly on the polar of the sum of the foci. At most seven even
blocks are available. Packing forces all of them to be internal to that
hyperplane, which then contains precisely the five even blocks.
-/

namespace Kurz42.Section

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable (K : Section V) (hV : Module.finrank Binary V = 6)
variable {A : Finset V} {b : BilinForm Binary V} {B W : Submodule Binary V} {x : V}

/-- How many selected points are on a block. -/
noncomputable def load (A : Finset V) (B : Submodule Binary V) :=
  (A.filter (· ∈ B)).card

/-- The blocks with even load. -/
noncomputable def evenBlocks (A : Finset V) :=
  K.blocks.filter fun B => (load A B : Binary) = 0

theorem mem_evenBlocks : B ∈ K.evenBlocks A ↔ B ∈ K.blocks ∧ (load A B : Binary) = 0 :=
  Finset.mem_filter

/-- Number of blocks of the indicated family containing a given point. -/
noncomputable def localDegree (D : Finset (Submodule Binary V)) (x : V) :=
  (D.filter (x ∈ ·)).card

theorem evenBlocks_subset (A : Finset V) : K.evenBlocks A ⊆ K.blocks :=
  Finset.filter_subset _ _

include hV in
/-- The point at the center of an incidence count appears five times in
the block sum when it belongs to the selected set. All others appear once. -/
theorem load_at_point (hA : A ⊆ K.foci) (ha : b.IsAlt) (hp : K.FocalPolarity b)
    (hx : x ≠ 0) :
    ∑ B ∈ K.blocks.filter (x ∈ ·), load A B =
      polarCount A b x + (if x ∈ A then 4 else 0) := by
  let D := K.blocks.filter (x ∈ ·)
  have he (q : V) (hq : q ∈ A) :
      (D.filter (q ∈ ·)).card = (if b q x = 0 then 1 else 0) + if q = x then 4 else 0 := by
    by_cases heq : q = x
    · subst q
      have hd : D.filter (x ∈ ·) = D :=
        Finset.filter_true_of_mem fun _ hB => (Finset.mem_filter.mp hB).2
      rw [hd, show D.card = 5 from K.regular x hx, ite_eq_left (ha x), ite_eq_left rfl]
    rw [ite_eq_right heq, add_zero]
    have hq0 := (mem_points.mp (K.foci_are_points hA hq)).1
    by_cases h : b q x = 0
    · rw [ite_eq_left h]
      obtain ⟨B, hB, hqB, hxB⟩ := (K.focal_pairing hV hp (hA hq) hx).mp h
      refine Finset.card_eq_one.mpr ⟨B, ?_⟩
      ext C
      simp only [D, Finset.mem_filter, Finset.mem_singleton]
      constructor
      · rintro ⟨⟨hc, hxc⟩, hqc⟩
        by_contra hne
        exact heq (eq_of_two_points_of_inf_dim_le_one (K.packing C hc B hB hne)
          hq0 hx hqc hqB hxc hxB)
      · rintro rfl
        exact ⟨⟨hB, hxB⟩, hqB⟩
    · rw [ite_eq_right h, Finset.card_eq_zero]
      apply Finset.eq_empty_of_forall_notMem
      intro B hB
      obtain ⟨hb, hqb⟩ := Finset.mem_filter.mp hB
      obtain ⟨hk, hxb⟩ := Finset.mem_filter.mp hb
      exact h ((K.focal_pairing hV hp (hA hq) hx).mpr ⟨B, hk, hqb, hxb⟩)
  unfold load
  rw [← block_degree_sum, Finset.sum_congr rfl he, Finset.sum_add_distrib]
  rw [polarCount, Finset.card_filter, Finset.sum_ite_eq' A x (fun _ => 4)]

private theorem binary_zero_count {ι : Type*} (T : Finset ι) (w : ι → Binary) :
    ((T.filter fun i => w i = 0).card : Binary) = (T.card : Binary) + ∑ i ∈ T, w i := by
  rw [Finset.card_filter, Nat.cast_sum, Finset.card_eq_sum_ones, Nat.cast_sum,
    ← Finset.sum_add_distrib]
  apply Finset.sum_congr rfl
  intro i _
  rcases binary_cases (w i) with he | he <;> rw [he] <;> decide

include hV in
/-- An even number of chosen foci gives the parity of the local degree
of the even blocks by a single linear functional. -/
theorem evenBlocks_parity (hA : A ⊆ K.foci) (hm : A.card = 16)
    (ha : b.IsAlt) (hp : K.FocalPolarity b) (hx : x ≠ 0) :
    (localDegree (K.evenBlocks A) x : Binary) = 1 + b (∑ p ∈ A, p) x := by
  have he : (polarCount A b x : Binary) = b (∑ p ∈ A, p) x := by
    unfold polarCount
    rw [binary_zero_count A (fun p => b p x), hm, map_sum, LinearMap.sum_apply]
    rw [show ((16 : ℕ) : Binary) = 0 by decide, zero_add]
  unfold localDegree evenBlocks
  rw [Finset.filter_comm, binary_zero_count _ (fun B => (load A B : Binary)), ← Nat.cast_sum,
    K.load_at_point hV hA ha hp hx, Nat.cast_add, he, K.regular x hx]
  have h4 : (((if x ∈ A then 4 else 0) : ℕ) : Binary) = 0 := by split_ifs <;> decide
  rw [show ((5 : ℕ) : Binary) = 1 by decide, h4, add_zero]

include hV in
/-- An even block outside a given hyperplane needs four other even blocks
outside it to cover its exterior points to even degree. -/
private theorem exterior_even (hw : dim W = 5) (hB : B ∈ K.evenBlocks A) (hn : ¬ B ≤ W)
    (hpar : ∀ x : V, x ∉ W → (localDegree (K.evenBlocks A) x : Binary) = 0) :
    5 ≤ ((K.evenBlocks A).filter (fun C => ¬ C ≤ W)).card := by
  let T := (K.evenBlocks A).filter (fun C => ¬ C ≤ W)
  have hbt : B ∈ T := Finset.mem_filter.mpr ⟨hB, hn⟩
  have hb := (K.mem_evenBlocks.mp hB).1
  have hcover : points B \ points W ⊆
      (T.erase B).biUnion (fun C => points (B ⊓ C)) := by
    intro x hx
    obtain ⟨hxb, hxw⟩ := Finset.mem_sdiff.mp hx
    obtain ⟨hx0, hxb⟩ := mem_points.mp hxb
    have hnw : x ∉ W := fun h => hxw (mem_points.mpr ⟨hx0, h⟩)
    have hpos : 1 < localDegree (K.evenBlocks A) x := by
      have hl : 0 < localDegree (K.evenBlocks A) x :=
        Finset.card_pos.mpr ⟨B, Finset.mem_filter.mpr ⟨hB, hxb⟩⟩
      by_contra! hle
      have heq : localDegree (K.evenBlocks A) x = 1 := by omega
      have he := hpar x hnw
      rw [heq, Nat.cast_one] at he
      exact one_ne_zero he
    obtain ⟨C, hc⟩ := Finset.card_pos.mp (show
        0 < (((K.evenBlocks A).filter (x ∈ ·)).erase B).card by
      rw [Finset.card_erase_of_mem (Finset.mem_filter.mpr ⟨hB, hxb⟩)]
      unfold localDegree at hpos
      omega)
    obtain ⟨hne, hc⟩ := Finset.mem_erase.mp hc
    obtain ⟨hce, hxc⟩ := Finset.mem_filter.mp hc
    exact Finset.mem_biUnion.mpr ⟨C, Finset.mem_erase.mpr ⟨hne,
      Finset.mem_filter.mpr ⟨hce, fun h => hnw (h hxc)⟩⟩,
      mem_points.mpr ⟨hx0, hxb, hxc⟩⟩
  have hc := (Finset.card_le_card hcover).trans Finset.card_biUnion_le
  have hu (C : Submodule Binary V) (h : C ∈ T.erase B) : (points (B ⊓ C)).card ≤ 1 := by
    obtain ⟨hne, hct⟩ := Finset.mem_erase.mp h
    exact K.card_point_block_inf B C hb
      (K.mem_evenBlocks.mp (Finset.mem_filter.mp hct).1).1 hne.symm
  have ht := hc.trans (Finset.sum_le_sum hu)
  rw [Finset.card_sdiff, ← points_inf, inf_comm W B, card_points, card_points, K.block_dim _ hb,
    K.inf_dim_outer hV hw (K.mem_outer.mpr ⟨hb, hn⟩), Finset.sum_const, smul_eq_mul, mul_one,
    Finset.card_erase_of_mem hbt] at ht
  change 5 ≤ T.card
  omega

include hV in
/-- If at most seven blocks have even load, they are exactly the five
blocks inside one hyperplane. -/
theorem evenBlocks_inner (hA : A ⊆ K.foci) (hm : A.card = 16)
    (ha : b.IsAlt) (hp : K.FocalPolarity b) (hsmall : (K.evenBlocks A).card ≤ 7) :
    ∃ W : Submodule Binary V, dim W = 5 ∧ K.evenBlocks A = K.inner W := by
  let E := K.evenBlocks A
  let u := ∑ p ∈ A, p
  let W := (b u).ker
  have hcover : points W ⊆ E.biUnion (fun B => points (B ⊓ W)) := by
    intro x hx
    obtain ⟨hx0, hxw⟩ := mem_points.mp hx
    have hp1 := K.evenBlocks_parity hV hA hm ha hp hx0
    have he : b u x = 0 := hxw
    change (localDegree E x : Binary) = 1 + b u x at hp1
    rw [he, add_zero] at hp1
    have hpos : 0 < localDegree E x := by
      by_contra! hn
      rw [Nat.eq_zero_of_le_zero hn, Nat.cast_zero] at hp1
      exact zero_ne_one hp1
    obtain ⟨B, hB⟩ := Finset.card_pos.mp hpos
    obtain ⟨hbe, hxb⟩ := Finset.mem_filter.mp hB
    exact Finset.mem_biUnion.mpr ⟨B, hbe, mem_points.mpr ⟨hx0, hxb, hxw⟩⟩
  have hu := (Finset.card_le_card hcover).trans Finset.card_biUnion_le
  have hdim : dim W = 5 := by
    by_cases h : b u = 0
    · have htop : W = ⊤ := by unfold W; rw [h, LinearMap.ker_zero]
      have hbound (B : Submodule Binary V) (hB : B ∈ E) :
          (points (B ⊓ W)).card ≤ 7 := by
        apply (Finset.card_le_card (points_mono inf_le_left)).trans
        rw [card_points, K.block_dim _ (K.evenBlocks_subset A hB)]
        decide
      have hc := hu.trans (Finset.sum_le_sum hbound)
      rw [Finset.sum_const, smul_eq_mul, card_points W, htop,
        show dim (⊤ : Submodule Binary V) = 6 from (finrank_top Binary V).trans hV] at hc
      change E.card ≤ 7 at hsmall
      omega
    · have hk : dim W + 1 = Module.finrank Binary V :=
        Module.Dual.finrank_ker_add_one_of_ne_zero h
      omega
  have htest (B : Submodule Binary V) (hB : B ∈ E) :
      (points (B ⊓ W)).card = 3 + (if ¬ B ≤ W then 0 else 4) := by
    have hb := K.evenBlocks_subset A hB
    by_cases h : B ≤ W
    · rw [inf_of_le_left h, card_points, K.block_dim _ hb, ite_eq_right (not_not.mpr h)]
      decide
    · rw [card_points, K.inf_dim_outer hV hdim (K.mem_outer.mpr ⟨hb, h⟩), ite_eq_left h]
      decide
  have htotal := hu.trans_eq (Finset.sum_congr rfl htest)
  rw [card_points W, hdim, Finset.sum_add_distrib, Finset.sum_const, smul_eq_mul] at htotal
  have hcount : (∑ B ∈ E, if ¬ B ≤ W then 0 else 4) + (E.filter (fun B => ¬ B ≤ W)).card * 4 =
      E.card * 4 := by
    rw [← smul_eq_mul, ← Finset.sum_const, ← smul_eq_mul, ← Finset.sum_const,
      Finset.sum_filter, ← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl
    intro B _
    split_ifs <;> decide
  change E.card ≤ 7 at hsmall
  have hupper : (E.filter (fun B => ¬ B ≤ W)).card ≤ 4 := by omega
  have hinner : E ⊆ K.inner W := by
    intro B hB
    refine K.mem_inner.mpr ⟨K.evenBlocks_subset A hB, ?_⟩
    by_contra hn
    have he := K.exterior_even hV hdim hB hn (fun x hx => by
      have hx0 : x ≠ 0 := fun h => hx (h.symm ▸ W.zero_mem)
      have hxu : b u x = 1 := (binary_cases _).resolve_left hx
      rw [K.evenBlocks_parity hV hA hm ha hp hx0]
      change 1 + b u x = 0
      rw [hxu]
      decide)
    exact (by decide : ¬ 5 ≤ (4 : ℕ)) (he.trans hupper)
  have hlower : 5 ≤ E.card := by omega
  exact ⟨W, hdim, Finset.eq_of_subset_of_card_le hinner
    ((K.card_inner_outer hV hdim).1.trans_le hlower)⟩

end Kurz42.Section

/-!
## The block loads at sixteen selected foci

All loads are at most three. The shortfall from load three is two on
each root block, one on every block of even load, and a further two on
empty blocks or isotropic blocks of load one. This identity also holds
on the blocks through a single point.
-/

namespace Kurz42.Section

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable (K : Section V) (hV : Module.finrank Binary V = 6)
variable {A : Finset V} {b : BilinForm Binary V} {B W : Submodule Binary V} {x : V}

noncomputable def emptyBlocks (A : Finset V) := K.blocks.filter (fun B => load A B = 0)

noncomputable def singleBlocks (A : Finset V) (b : BilinForm Binary V) :=
  K.blocks.filter (fun B => load A B = 1 ∧ B ∉ K.rootBlocks A b)

theorem rootBlocks_subset (A : Finset V) (b : BilinForm Binary V) :
    K.rootBlocks A b ⊆ K.blocks := fun _ h =>
  (Finset.mem_filter.mp (K.mem_rootBlocks.mp h).1).1

include hV in
theorem load_root (hA : A ⊆ K.foci) (ha : b.IsAlt) (hp : K.FocalPolarity b)
    (hB : B ∈ K.rootBlocks A b) : load A B = 1 := by
  obtain ⟨hb, p, hpa, hpb⟩ := K.mem_rootBlocks.mp hB
  have hl : 0 < load A B := Finset.card_pos.mpr ⟨p, Finset.mem_filter.mpr ⟨hpa, hpb⟩⟩
  have hu : load A B ≤ 1 :=
    (Finset.card_le_card (Finset.filter_subset_filter _ hA)).trans
      (K.card_foci_in_nonIsotropic_le_one hV ha hp hb)
  omega

include hV in
/-- A bookkeeping identity on any chosen family of blocks. -/
theorem load_balance (hA : A ⊆ K.foci)
    (hblocks : ∀ B ∈ K.blocks, (A.filter (· ∈ B)).card ≤ 3)
    (ha : b.IsAlt) (hp : K.FocalPolarity b)
    (P : Submodule Binary V → Prop) [DecidablePred P] :
    (∑ B ∈ K.blocks.filter P, load A B) + ((K.evenBlocks A).filter P).card +
      2 * (((K.rootBlocks A b).filter P).card + ((K.emptyBlocks A).filter P).card +
        ((K.singleBlocks A b).filter P).card) = (K.blocks.filter P).card * 3 := by
  have test (B : Submodule Binary V) (h : B ∈ K.blocks.filter P) :
      load A B + (if B ∈ K.evenBlocks A then 1 else 0) +
        2 * ((if B ∈ K.rootBlocks A b then 1 else 0) +
          (if B ∈ K.emptyBlocks A then 1 else 0) +
          (if B ∈ K.singleBlocks A b then 1 else 0)) = 3 := by
    have hb := (Finset.mem_filter.mp h).1
    have hk : load A B ≤ 3 := hblocks B hb
    have hl : B ∈ K.rootBlocks A b → load A B = 1 := K.load_root hV hA ha hp
    simp only [evenBlocks, emptyBlocks, singleBlocks, Finset.mem_filter, hb, true_and]
    by_cases hr : B ∈ K.rootBlocks A b
    · simp only [hr, hl hr]
      decide
    · simp only [hr, not_false_eq_true, and_true, ite_false]
      interval_cases load A B <;> decide
  have hf (T : Finset (Submodule Binary V)) (ht : T ⊆ K.blocks) :
      (∑ B ∈ K.blocks.filter P, if B ∈ T then 1 else 0) = (T.filter P).card := by
    rw [← Finset.card_filter, Finset.filter_comm, Finset.filter_mem_eq_of_subset ht]
  have he := Finset.sum_const_nat test
  rw [Finset.sum_add_distrib, Finset.sum_add_distrib, ← Finset.mul_sum,
    Finset.sum_add_distrib, Finset.sum_add_distrib,
    hf _ (K.evenBlocks_subset A), hf _ (K.rootBlocks_subset A b),
    hf (K.emptyBlocks A) (Finset.filter_subset _ _),
    hf (K.singleBlocks A b) (Finset.filter_subset _ _)] at he
  exact he

include hV in
theorem sum_root_degrees (hA : A ⊆ K.foci) (ha : b.IsAlt) (hp : K.FocalPolarity b) :
    ∑ p ∈ A, localDegree (K.rootBlocks A b) p = (K.rootBlocks A b).card := by
  unfold localDegree
  rw [block_degree_sum, Finset.sum_const_nat (m := 1) (fun B hB =>
    show (A.filter (· ∈ B)).card = 1 from K.load_root hV hA ha hp hB), mul_one]

include hV in
/-- Each selected focus contributes an even number of incident
nonisotropic blocks, and none is counted twice. -/
theorem even_root_count (hA : A ⊆ K.foci) (ha : b.IsAlt)
    (hnd : b.Nondegenerate) (hp : K.FocalPolarity b) :
    Even (K.rootBlocks A b).card := by
  rw [← K.sum_root_degrees hV hA ha hp, ← ZMod.natCast_eq_zero_iff_even, Nat.cast_sum]
  apply Finset.sum_eq_zero
  intro p hpa
  have he : localDegree (K.rootBlocks A b) p = (K.nonIsotropicThrough b p).card := by
    unfold localDegree nonIsotropicThrough
    apply congrArg Finset.card
    ext B
    constructor
    · intro h
      obtain ⟨hr, hpb⟩ := Finset.mem_filter.mp h
      exact Finset.mem_filter.mpr ⟨(K.mem_rootBlocks.mp hr).1, hpb⟩
    · intro h
      obtain ⟨hi, hpb⟩ := Finset.mem_filter.mp h
      exact Finset.mem_filter.mpr ⟨K.mem_rootBlocks.mpr ⟨hi, p, hpa, hpb⟩, hpb⟩
  obtain ⟨F, hf⟩ := K.mem_foci_iff.mp (hA hpa)
  rw [he, ZMod.natCast_eq_zero_iff_even]
  exact K.even_nonIsotropicThrough hV ha hnd hp hf

include hV in
/-- The exact profile used in the cubic inequality. -/
theorem sixteen_loads (hA : A ⊆ K.foci) (hm : A.card = 16) (hcap : Cap A)
    (hblocks : ∀ B ∈ K.blocks, (A.filter (· ∈ B)).card ≤ 3)
    (ha : b.IsAlt) (hnd : b.Nondegenerate) (hp : K.FocalPolarity b) :
    (A ∩ K.zeroFoci b).card = 4 ∧ (K.rootBlocks A b).card = 24 ∧
      (K.emptyBlocks A).card + (K.singleBlocks A b).card = 1 ∧
      ∃ W : Submodule Binary V, dim W = 5 ∧ K.evenBlocks A = K.inner W := by
  have hfull := K.full_cap_le_four hV hcap ha hnd hp
  have hl := K.rootBlocks_lower hV hA ha hnd hp
  have hsum : ∑ B ∈ K.blocks, load A B = A.card * 5 := by
    unfold load
    rw [← block_degree_sum]
    exact Finset.sum_const_nat (fun p h =>
      K.regular p (mem_points.mp (K.foci_are_points hA h)).1)
  have ht := K.load_balance hV hA hblocks ha hp (fun _ => True)
  simp only [Finset.filter_true, hsum, K.card_blocks hV] at ht
  obtain ⟨W, hw, he⟩ := K.evenBlocks_inner hV hA hm ha hp (by omega)
  have hc := congrArg Finset.card he
  rw [(K.card_inner_outer hV hw).1] at hc
  obtain ⟨m, hm'⟩ := K.even_root_count hV hA ha hnd hp
  exact ⟨by omega, by omega, by omega, W, hw, he⟩

include hV in
/-- A cap point off the four full stars has exactly two root blocks. -/
theorem sixteen_root_degree (hA : A ⊆ K.foci) (hm : A.card = 16)
    (ha : b.IsAlt) (hnd : b.Nondegenerate) (hp : K.FocalPolarity b)
    (hf : (A ∩ K.zeroFoci b).card = 4) (hn : (K.rootBlocks A b).card = 24) :
    (∑ p ∈ A, localDegree (K.rootBlocks A b) p) = 24 ∧
      ∀ p ∈ A, localDegree (K.rootBlocks A b) p = 0 ∨ localDegree (K.rootBlocks A b) p = 2 := by
  have ht : (∑ p ∈ A, localDegree (K.rootBlocks A b) p) = 24 := by
    rw [K.sum_root_degrees hV hA ha hp, hn]
  refine ⟨ht, ?_⟩
  let C := A \ K.zeroFoci b
  have hc : C.card = 12 := by
    unfold C
    rw [Finset.card_sdiff, Finset.inter_comm, hf, hm]
  have hle (p : V) (hpa : p ∈ A) :
      (if p ∈ C then 2 else 0) ≤ localDegree (K.rootBlocks A b) p := by
    split
    next h =>
      have hne := (Finset.mem_sdiff.mp h).2
      have hsub : ({p} : Finset V) ⊆ K.foci := Finset.singleton_subset_iff.mpr (hA hpa)
      have hl := K.rootBlocks_lower hV hsub ha hnd hp
      have hi : ({p} : Finset V) ∩ K.zeroFoci b = ∅ := by
        ext q
        simp only [Finset.mem_inter, Finset.mem_singleton, Finset.notMem_empty, iff_false]
        rintro ⟨rfl, hq⟩
        contradiction
      rw [hi, Finset.card_empty, Finset.card_singleton] at hl
      refine hl.trans (Finset.card_le_card ?_)
      intro B hB
      obtain ⟨hb, q, hq, hqb⟩ := K.mem_rootBlocks.mp hB
      obtain rfl := Finset.mem_singleton.mp hq
      exact Finset.mem_filter.mpr ⟨K.mem_rootBlocks.mpr ⟨hb, _, hpa, hqb⟩, hqb⟩
    next => exact Nat.zero_le _
  have he : (∑ p ∈ A, if p ∈ C then 2 else 0) =
      ∑ p ∈ A, localDegree (K.rootBlocks A b) p := by
    rw [← Finset.sum_filter, Finset.filter_mem_eq_of_subset
      (show C ⊆ A from Finset.sdiff_subset), Finset.sum_const, smul_eq_mul, hc, ht]
  intro p hpa
  rw [← (Finset.sum_eq_sum_iff_of_le hle).mp he p hpa]
  split <;> simp

include hV in
/-- Any root block at a chosen point is odd. The point thus has a different
polar from the hyperplane of the even blocks, and meets at most one of them. -/
theorem even_degree_of_root (hA : A ⊆ K.foci) (ha : b.IsAlt) (hp : K.FocalPolarity b)
    (hw : dim W = 5) (he : K.evenBlocks A = K.inner W)
    (hx : x ∈ A) (hn : 0 < localDegree (K.rootBlocks A b) x) :
    localDegree (K.evenBlocks A) x ≤ 1 := by
  obtain ⟨F, hf⟩ := K.mem_foci_iff.mp (hA hx)
  obtain ⟨B, hb⟩ := Finset.card_pos.mp hn
  obtain ⟨hbr, hxb⟩ := Finset.mem_filter.mp hb
  have hneq : W ≠ F := by
    intro h
    have hmem : B ∈ K.blocks.filter (x ∈ ·) :=
      Finset.mem_filter.mpr ⟨K.rootBlocks_subset A b hbr, hxb⟩
    rw [K.focus_blocks_inner hV hf, ← h, ← he] at hmem
    have hzero := (K.mem_evenBlocks.mp hmem).2
    rw [K.load_root hV hA ha hp hbr, Nat.cast_one] at hzero
    exact one_ne_zero hzero
  unfold localDegree
  rw [he]
  apply Finset.card_le_one.mpr
  intro U hu T ht
  obtain ⟨hu, hxu⟩ := Finset.mem_filter.mp hu
  obtain ⟨ht, hxt⟩ := Finset.mem_filter.mp ht
  have hxw := (K.mem_inner.mp hu).2 hxu
  exact (K.existsUnique_inner_block_of_focus_other hV hw hxw hf hneq).unique
    ⟨hu, hxu⟩ ⟨ht, hxt⟩

end Kurz42.Section

/-!
## Excluding sixteen points under the block condition

The previous bound leaves equality. The cap and the limit of three
chosen points on a block ensure that sixteen chosen foci would span and
would induce a nondegenerate polarity. Its cubic identity has total −91,
while the pointwise block restrictions give a total of at least −79.
-/

namespace Kurz42.Section

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable (K : Section V) (hV : Module.finrank Binary V = 6)
variable {A : Finset V} {b : BilinForm Binary V} {W : Submodule Binary V}

include hV in
/-- If the cap lay in a five-space, an internal block through a chosen
point would leave at most twelve choices outside the block in that space. -/
theorem sixteen_spans (hA : A ⊆ K.foci) (hm : A.card = 16) (hcap : Cap A)
    (hblocks : ∀ B ∈ K.blocks, (A.filter (· ∈ B)).card ≤ 3) :
    Submodule.span Binary (A : Set V) = ⊤ := by
  by_contra h
  let F := Submodule.span Binary (A : Set V)
  have hlt : dim F < dim (⊤ : Submodule Binary V) :=
    Submodule.finrank_lt_finrank_of_lt (lt_of_le_of_ne le_top h)
  have ht : dim (⊤ : Submodule Binary V) = 6 := (finrank_top Binary V).trans hV
  obtain ⟨W, hfw, hw⟩ := extend F (n := 5) (by omega) (by omega)
  have hs : A ⊆ points W := fun p hp => mem_points.mpr
    ⟨(mem_points.mp (K.foci_are_points hA hp)).1, hfw (Submodule.subset_span hp)⟩
  obtain ⟨p, hp⟩ := Finset.card_pos.mp (show 0 < A.card by omega)
  obtain ⟨G, hg⟩ := K.mem_foci_iff.mp (hA hp)
  obtain ⟨B, hb, hpb⟩ : ∃ B ∈ K.inner W, p ∈ B := by
    by_cases he : W = G
    · subst G
      obtain ⟨B, hb⟩ := Finset.card_pos.mp
        (show 0 < (K.inner W).card by rw [(K.card_inner_outer hV hw).1]; decide)
      exact ⟨B, hb, hg.2.2.2 B hb⟩
    · exact (K.existsUnique_inner_block_of_focus_other hV hw (mem_points.mp (hs hp)).2 hg he).exists
  obtain ⟨hbk, hbw⟩ := K.mem_inner.mp hb
  have hle := cap_difference hcap hp hpb hbw
  have ht' := Finset.card_inter_add_card_sdiff (points W \ points B) A
  have hc : (points W \ points B).card = 24 := by
    rw [Finset.card_sdiff_of_subset (points_mono hbw), card_points, card_points,
      hw, K.block_dim _ hbk]
    decide
  have hu : A ⊆ ((points W \ points B) ∩ A) ∪ A.filter (· ∈ B) := by
    intro x hx
    apply Finset.mem_union.mpr
    by_cases hxb : x ∈ B
    · exact .inr (Finset.mem_filter.mpr ⟨hx, hxb⟩)
    · exact .inl (Finset.mem_inter.mpr ⟨Finset.mem_sdiff.mpr
        ⟨hs hx, fun h => hxb (mem_points.mp h).2⟩, hx⟩)
  have hh := (Finset.card_le_card hu).trans (Finset.card_union_le _ _)
  have := hblocks B hbk
  omega

include hV in
/-- Sixteen distinct nonzero rows exclude rank four. -/
theorem sixteen_polarity (hA : A ⊆ K.foci) (hm : A.card = 16)
    (hs : Submodule.span Binary (A : Set V) = ⊤) :
    ∃ b : BilinForm Binary V, b.IsAlt ∧ b.Nondegenerate ∧ K.FocalPolarity b := by
  have hspan : Submodule.span Binary (K.foci : Set V) = ⊤ := by
    apply top_unique
    rw [← hs]
    exact Submodule.span_mono (Finset.coe_subset.mpr hA)
  obtain ⟨b, ha, hp⟩ := K.star_polarity hV hspan
  let : Fintype (V →ₗ[Binary] Binary) :=
    Fintype.ofInjective (fun f : V →ₗ[Binary] Binary => (f : V → Binary))
      (fun _ _ h => LinearMap.ext (congrFun h))
  have hinj : Set.InjOn b (A : Set V) := by
    intro p hpA q hqA hrow
    obtain ⟨F, hF⟩ := K.mem_foci_iff.mp (hA hpA)
    obtain ⟨G, hG⟩ := K.mem_foci_iff.mp (hA hqA)
    have heq : F = G := by rw [hp hF, hp hG, hrow]
    exact K.focus_point_unique hV hF (heq.symm ▸ hG)
  have hsub : A.image b ⊆ points b.range := by
    intro f hf
    obtain ⟨p, hpA, rfl⟩ := Finset.mem_image.mp hf
    refine mem_points.mpr ⟨?_, ⟨p, rfl⟩⟩
    intro hzero
    obtain ⟨F, hf⟩ := K.mem_foci_iff.mp (hA hpA)
    have hd := hf.1
    rw [hp hf, hzero, LinearMap.ker_zero,
      show dim (⊤ : Submodule Binary V) = 6 from (finrank_top Binary V).trans hV] at hd
    contradiction
  have hc := Finset.card_le_card hsub
  rw [Finset.card_image_of_injOn hinj, hm, card_points] at hc
  have hlarge : 5 ≤ dim b.range := by
    by_contra! hn
    have := Nat.pow_le_pow_right (n := 2) (by decide) (show dim b.range ≤ 4 by omega)
    omega
  obtain ⟨n, hn⟩ := even_finrank_range_alternating ha
  have hr := b.finrank_range_add_finrank_ker
  change dim b.range + dim b.ker = Module.finrank Binary V at hr
  have hb : b.ker = ⊥ := Submodule.finrank_eq_zero.mp (by omega : dim b.ker = 0)
  have hleft := LinearMap.separatingLeft_iff_ker_eq_bot.mpr hb
  exact ⟨b, ha, ⟨hleft, fun x hx => hleft x (fun y => ha.eq_iff.mpr (hx y))⟩, hp⟩

private theorem cubic_nonneg (r : ℕ) (h : 5 ≤ r) : 0 ≤ polarCubic r :=
  mul_nonneg (by omega) (sq_nonneg _)

private theorem cubic_outside (r z : ℕ) (hz : z ≤ 1) (hr : 5 ≤ r + z) :
    0 ≤ polarCubic r + (25 : ℤ) * z := by
  by_cases h : 5 ≤ r
  · have := cubic_nonneg r h
    omega
  · rw [show r = 4 by omega, show z = 1 by omega]
    decide

private theorem cubic_inside (r e n l : ℕ) (he : e ≤ 5) (hl : l ≤ 1)
    (hn : n = 0 ∨ n = 2) (hone : 0 < n → e ≤ 1) (hr : r + e + 2 * (n + l) = 11) :
    (4 : ℤ) * n ≤ polarCubic r + 33 * l := by
  by_cases h : l = 1
  · by_cases h' : 5 ≤ r
    · have := cubic_nonneg r h'
      omega
    · rw [show r = 4 by omega, show polarCubic 4 = -25 by decide]
      omega
  rcases hn with h0 | h2
  · have := cubic_nonneg r (by omega)
    omega
  · rcases (show r = 6 ∨ r = 7 by omega) with h6 | h7
    · rw [h6, show polarCubic 6 = 9 by decide]
      omega
    · rw [h7, show polarCubic 7 = 8 by decide]
      omega

include hV in
/-- Outside the cap a negative cubic value requires an incident empty
block. Every such block can be charged at only seven points. -/
private theorem outside_charge (hA : A ⊆ K.foci) (ha : b.IsAlt) (hp : K.FocalPolarity b)
    (hz : (K.emptyBlocks A).card ≤ 1) :
    0 ≤ (∑ x ∈ points ⊤ \ A, polarCubic (polarCount A b x)) +
      (175 : ℤ) * (K.emptyBlocks A).card := by
  let O := points (⊤ : Submodule Binary V) \ A
  let Z := K.emptyBlocks A
  have hlocal (x : V) (hx : x ∈ O) :
      0 ≤ polarCubic (polarCount A b x) + 25 * (localDegree Z x : ℤ) := by
    obtain ⟨hxt, hxa⟩ := Finset.mem_sdiff.mp hx
    have hx0 := (mem_points.mp hxt).1
    apply cubic_outside _ _ ((Finset.card_filter_le _ _).trans hz)
    have htest (B : Submodule Binary V) (hB : B ∈ K.blocks.filter (x ∈ ·)) :
        1 ≤ load A B + (if B ∈ Z then 1 else 0) := by
      by_cases h : load A B = 0
      · have hb : B ∈ Z := Finset.mem_filter.mpr ⟨(Finset.mem_filter.mp hB).1, h⟩
        rw [ite_eq_left hb]
        omega
      · omega
    have ht := Finset.sum_le_sum htest
    have hzK : Z ⊆ K.blocks := Finset.filter_subset _ _
    rw [Finset.sum_const, smul_eq_mul, mul_one, K.regular x hx0, Finset.sum_add_distrib,
      K.load_at_point hV hA ha hp hx0, ite_eq_right hxa, add_zero, ← Finset.card_filter,
      Finset.filter_comm, Finset.filter_mem_eq_of_subset hzK] at ht
    exact ht
  have hsum : ∑ x ∈ O, localDegree Z x ≤ Z.card * 7 := by
    unfold localDegree
    rw [block_degree_sum]
    have hle (B : Submodule Binary V) (hb : B ∈ Z) : (O.filter (· ∈ B)).card ≤ 7 := by
      have hs : O.filter (· ∈ B) ⊆ points B := fun x hx => mem_points.mpr
        ⟨(mem_points.mp (Finset.mem_sdiff.mp (Finset.mem_filter.mp hx).1).1).1,
          (Finset.mem_filter.mp hx).2⟩
      apply (Finset.card_le_card hs).trans
      rw [card_points, K.block_dim B (Finset.mem_filter.mp hb).1]
      decide
    simpa only [Finset.sum_const, smul_eq_mul] using Finset.sum_le_sum hle
  have hu := Finset.sum_le_sum hlocal
  rw [Finset.sum_const_zero, Finset.sum_add_distrib, ← Finset.mul_sum, ← Nat.cast_sum] at hu
  change 0 ≤ (∑ x ∈ O, polarCubic (polarCount A b x)) + (175 : ℤ) * Z.card
  omega

include hV in
/-- Each of the twelve cap points with two root blocks contributes at least
eight, with a possible adjustment at an isotropic block of load one. -/
private theorem inside_charge (hA : A ⊆ K.foci) (hm : A.card = 16)
    (hblocks : ∀ B ∈ K.blocks, (A.filter (· ∈ B)).card ≤ 3)
    (ha : b.IsAlt) (hnd : b.Nondegenerate) (hp : K.FocalPolarity b)
    (hf : (A ∩ K.zeroFoci b).card = 4) (hn : (K.rootBlocks A b).card = 24)
    (hl : (K.singleBlocks A b).card ≤ 1)
    (hw : dim W = 5) (he : K.evenBlocks A = K.inner W) :
    96 ≤ (∑ x ∈ A, polarCubic (polarCount A b x)) + (33 : ℤ) * (K.singleBlocks A b).card := by
  obtain ⟨ht, hdegree⟩ := K.sixteen_root_degree hV hA hm ha hnd hp hf hn
  let L := K.singleBlocks A b
  have hlocal (x : V) (hx : x ∈ A) :
      (4 : ℤ) * localDegree (K.rootBlocks A b) x ≤
        polarCubic (polarCount A b x) + (33 : ℤ) * localDegree L x := by
    have hx0 := (mem_points.mp (K.foci_are_points hA hx)).1
    have hempty : localDegree (K.emptyBlocks A) x = 0 := by
      apply Finset.card_eq_zero.mpr
      apply Finset.eq_empty_of_forall_notMem
      intro B hb
      obtain ⟨hbe, hxb⟩ := Finset.mem_filter.mp hb
      have hpos : 0 < load A B := Finset.card_pos.mpr ⟨x, Finset.mem_filter.mpr ⟨hx, hxb⟩⟩
      exact hpos.ne' (Finset.mem_filter.mp hbe).2
    have htotal := K.load_balance hV hA hblocks ha hp (x ∈ ·)
    rw [K.load_at_point hV hA ha hp hx0, ite_eq_left hx, K.regular x hx0] at htotal
    change polarCount A b x + 4 + localDegree (K.evenBlocks A) x +
      2 * (localDegree (K.rootBlocks A b) x + localDegree (K.emptyBlocks A) x +
        localDegree L x) = 5 * 3 at htotal
    have he5 : localDegree (K.evenBlocks A) x ≤ 5 := by
      unfold localDegree
      exact (Finset.card_le_card (Finset.filter_subset_filter _ (K.evenBlocks_subset A))).trans_eq
        (K.regular x hx0)
    exact cubic_inside _ _ _ _ he5 ((Finset.card_filter_le _ _).trans hl)
      (hdegree x hx) (K.even_degree_of_root hV hA ha hp hw he hx) (by omega)
  have hs : ∑ x ∈ A, localDegree L x = L.card := by
    unfold localDegree
    rw [block_degree_sum, Finset.sum_const_nat (m := 1) (fun B hB =>
      (Finset.mem_filter.mp hB).2.1), mul_one]
  have hu := Finset.sum_le_sum hlocal
  rw [← Finset.mul_sum, ← Nat.cast_sum, ht, Finset.sum_add_distrib,
    ← Finset.mul_sum, ← Nat.cast_sum, hs] at hu
  exact hu

include hV in
/-- The cubic total forced by the polar moment is −91. The even block
classification and load counts instead force a total of at least −79. -/
theorem cap_foci_le_15 (A : Finset V) (hA : A ⊆ K.foci) (hcap : Cap A)
    (hblocks : ∀ B ∈ K.blocks, (A.filter (· ∈ B)).card ≤ 3) : A.card ≤ 15 := by
  by_contra! hbig
  have hm : A.card = 16 := le_antisymm (K.cap_foci_le_16 hV A hA hcap hblocks) hbig
  have hs := K.sixteen_spans hV hA hm hcap hblocks
  obtain ⟨b, ha, hnd, hp⟩ := K.sixteen_polarity hV hA hm hs
  obtain ⟨hf, hn, htl, W, hw, he⟩ := K.sixteen_loads hV hA hm hcap hblocks ha hnd hp
  have ho := K.outside_charge hV hA ha hp (by omega)
  have hi := K.inside_charge hV hA hm hblocks ha hnd hp hf hn (by omega) hw he
  have hc := cap_cubic_identity hV hm hcap hnd
  have hh := Finset.sum_sdiff (f := fun x => polarCubic (polarCount A b x))
    (K.foci_are_points hA)
  omega

end Kurz42.Section

namespace BinaryFano

open Kurz42

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {D : Finset (Submodule Binary V)} {X : Finset V} {H : Submodule Binary V}

/-- The block condition and cap condition follow from the ambient spanning
hypothesis by the quotient geometry of an actual binary design. -/
theorem Design.spanning_slice_le_15 (hD : Design D) (hX : X ⊆ alphas D)
    (hs : Submodule.span Binary (X : Set V) = ⊤) (hH : dim H = 6) :
    (X.filter (· ∈ H)).card ≤ 15 := by
  rw [← card_slice]
  apply (hD.toSection H hH).cap_foci_le_15 hH _ (hD.slice_focal hX hH)
  · intro p hp q hq h
    exact hD.cap hX hs _ (mem_slice.mp hp) _ (mem_slice.mp hq) (mem_slice.mp h)
  · intro U hU
    refine le_trans ?_ (hD.block_cap hX hs (mem_restricted.mp hU))
    refine Finset.card_le_card_of_injOn H.subtype ?_ H.subtype_injective.injOn
    intro x hx
    obtain ⟨hxS, hxU⟩ := Finset.mem_filter.mp hx
    exact Finset.mem_filter.mpr ⟨mem_slice.mp hxS, mem_map_subtype.mpr hxU⟩

end BinaryFano
