import AlphaPointBound.HeavyLine
import AlphaPointBound.ExtensionLayer
import AlphaPointBound.WeightUpper
import AlphaPointBound.PG3HeavyBoundary
import AlphaPointBound.CapSection16
import AlphaPointBound.Bound35

/-!
# A six-point complement and the global bound of 22

## Fiber capacities and spanning alternatives

Assume that every hyperplane misses at least seven chosen α points.
Initially the two β-flats over a repeated direction have at most eleven
points each. This supplies a spanning alternative for two-term differences.
Then the uniqueness of a large fiber gives capacity six on *every* nonzero
direction modulo the four-space. The second step is used for three-term
differences.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {D : Finset (Submodule Binary V)} {X : Finset V}
variable {B C F G J W H : Submodule Binary V} {p x : V}

def MissSeven (X : Finset V) : Prop :=
  ∀ H : Submodule Binary V, dim H = 6 → (X.filter (· ∈ H)).card + 6 < X.card

/-- Two independent residual directions in H/W besides F/W. -/
theorem third_choice (hw : dim W = 4) (hh : dim H = 6)
    (hf : dim F = 5) (hg : dim G = 5) (hj : dim J = 5)
    (hwf : W ≤ F) (hwg : W ≤ G) (hwj : W ≤ J)
    (hfh : F ≤ H) (hgh : G ≤ H) (hjh : J ≤ H)
    (hfg : F ≠ G) (hfj : F ≠ J) (hgj : G ≠ J)
    (hc : dim C = 5) (hwc : W ≤ C) (hch : C ≤ H) (hcf : C ≠ F) : C = G ∨ C = J := by
  have hlt : W < C := lt_of_le_of_ne hwc (fun e => by rw [e, hc] at hw; omega)
  obtain ⟨x, hxc, hxw⟩ := IsConcreteLE.exists_of_lt hlt
  have hx : x ∈ points H := mem_points.mpr ⟨fun e => hxw (e.symm ▸ W.zero_mem), hch hxc⟩
  have he {L : Submodule Binary V} (hl : dim L = 5) (hwl : W ≤ L) (hxl : x ∈ L) :
      C = L := by
    by_contra hn
    have h : x ∈ C ⊓ L := ⟨hxc, hxl⟩
    rw [between_eq hw hc hl hwc hwl hn] at h
    exact hxw h
  rw [cover_six hw hh hf hg hj hwf hwg hwj hfh hgh hjh hfg hfj hgj,
    Finset.mem_union, Finset.mem_union] at hx
  rcases hx with (hx | hx) | hx
  · exact (hcf (he hf hwf (mem_points.mp hx).2)).elim
  · exact .inl (he hg hwg (mem_points.mp hx).2)
  · exact .inr (he hj hwj (mem_points.mp hx).2)

theorem MissSeven.alternatives (h : MissSeven X) (hV : Module.finrank Binary V = 7)
    (hcap : Cap X) {k : ℕ} (hk : 5 ≤ k) : Alternatives X k := by
  intro W F G J H hw hl hh hf hg hj hwf hwg hwj hfh hgh hjh hfg hfj hgj hxg hxj
  apply spanning_alternative hV hcap hw (hk.trans hl) hf hh hwf hfh h
  intro T ht hwt hth htf
  have hu : (X.filter (· ∈ T)).card ≤ 11 := by
    rcases third_choice hw hh hf hg hj hwf hwg hwj hfh hgh hjh hfg hfj hgj ht hwt hth htf with
      rfl | rfl
    · exact hxg
    · exact hxj
  have he : (X.filter (· ∈ T)).filter (· ∈ W) = X.filter (· ∈ W) := by
    ext x
    simp only [Finset.mem_filter]
    exact ⟨fun h => ⟨h.1.1, h.2⟩, fun h => ⟨⟨h.1, hwt h.2⟩, h.2⟩⟩
  have hn := Finset.card_filter_add_card_filter_not (s := X.filter (· ∈ T)) (· ∈ W)
  rw [he, Finset.filter_filter] at hn
  omega

/-- A fiber and its translate by a chosen point of B are disjoint in the
same eight-element coset. -/
theorem Cap.fiber_four (hcap : Cap X) (hb : dim B = 3)
    (hp : p ∈ X) (hpb : p ∈ B) (o : V ⧸ B) : (fiber X B o).card ≤ 4 := by
  let Y := fiber X B o
  by_cases hy : Y.Nonempty
  · obtain ⟨a, ha⟩ := hy
    have hd : Disjoint Y (Y.image (p + ·)) := by
      apply Finset.disjoint_left.mpr
      intro x hx h
      obtain ⟨y, hy, rfl⟩ := Finset.mem_image.mp h
      exact hcap p hp y (mem_fiber.mp hy).1 (mem_fiber.mp hx).1
    have hsub : (Y ∪ Y.image (p + ·)).image (a + ·) ⊆ insert 0 (points B) := by
      intro z hz
      obtain ⟨x, hx, rfl⟩ := Finset.mem_image.mp hz
      have hmem : a + x ∈ B := by
        rcases Finset.mem_union.mp hx with h | h
        · exact add_fiber ha h
        · obtain ⟨y, hy, rfl⟩ := Finset.mem_image.mp h
          rw [add_left_comm]
          exact B.add_mem hpb (add_fiber ha hy)
      by_cases hn : a + x = 0
      · exact Finset.mem_insert.mpr (.inl hn)
      exact Finset.mem_insert.mpr (.inr (mem_points.mpr ⟨hn, hmem⟩))
    have hu := Finset.card_le_card hsub
    rw [Finset.card_image_of_injective _ (show Function.Injective (a + ·) from
        fun _ _ he => add_left_cancel he), Finset.card_union_of_disjoint hd,
      Finset.card_image_of_injective _ (show Function.Injective (p + ·) from
        fun _ _ he => add_left_cancel he), Finset.card_insert_of_notMem (by simp),
      card_points, hb] at hu
    change Y.card ≤ 4
    omega
  · rw [show fiber X B o = ∅ from Finset.not_nonempty_iff_eq_empty.mp hy]
    simp

/-- Over a set of nonzero directions, all fibers have size at most two
except possibly one, which has size at most four. -/
theorem Design.fiber_total (hD : Design D) (hX : X ⊆ alphas D)
    (hs : Submodule.span Binary (X : Set V) = ⊤) (h : MissSeven X)
    (hb : B ∈ D) (hthree : 3 ≤ (X.filter (· ∈ B)).card)
    (T : Finset (V ⧸ B)) (ht : 0 ∉ T) :
    ∑ o ∈ T, (fiber X B o).card ≤ 2 * T.card + 2 := by
  have hcap := hD.cap hX hs
  have halt : Alternatives X 6 := h.alternatives hD.finrank_eq hcap (k := 6) (by decide)
  obtain ⟨p, hp⟩ := Finset.card_pos.mp (show 0 < (X.filter (· ∈ B)).card by omega)
  obtain ⟨hp, hpb⟩ := Finset.mem_filter.mp hp
  have hle : (T.filter (fun o => 3 ≤ (fiber X B o).card)).card ≤ 1 := by
    apply Finset.card_le_one.mpr
    intro a ha b hc
    obtain ⟨ha, hma⟩ := Finset.mem_filter.mp ha
    obtain ⟨hc, hmb⟩ := Finset.mem_filter.mp hc
    exact hD.unique_large_fiber_with hX hs halt hb hthree
      (fun e => ht (e ▸ ha)) hma (fun e => ht (e ▸ hc)) hmb
  have hi (o : V ⧸ B) (_ : o ∈ T) :
      (fiber X B o).card ≤ 2 + if 3 ≤ (fiber X B o).card then 2 else 0 := by
    have := hcap.fiber_four (hD.finrank_block hb) hp hpb o
    split <;> omega
  have hu := Finset.sum_le_sum hi
  rw [Finset.sum_add_distrib, ← Finset.sum_filter, Finset.sum_const, Finset.sum_const,
    smul_eq_mul, smul_eq_mul] at hu
  omega

omit [Fintype V] in
theorem count_fibers {Y : Finset V} (T : Finset (V ⧸ B)) (h : Y ⊆ X)
    (ht : ∀ x ∈ Y, B.mkQ x ∈ T) : Y.card ≤ ∑ o ∈ T, (fiber X B o).card := by
  have hs : Y ⊆ T.biUnion (fiber X B) := fun x hx => Finset.mem_biUnion.mpr
    ⟨B.mkQ x, ht x hx, mem_fiber.mpr ⟨h hx, rfl⟩⟩
  exact (Finset.card_le_card hs).trans Finset.card_biUnion_le

theorem Design.layer_six (hD : Design D) (hX : X ⊆ alphas D)
    (hs : Submodule.span Binary (X : Set V) = ⊤) (h : MissSeven X)
    (hb : B ∈ D) (hthree : 3 ≤ (X.filter (· ∈ B)).card)
    (hw : dim W = 4) (hbw : B ≤ W) (hf : dim F = 5) (hwf : W ≤ F) :
    (X.filter fun p => p ∈ F ∧ p ∉ W).card ≤ 6 := by
  let T := quotientLine B F \ quotientLine B W
  have hbf := hbw.trans hwf
  have ht : T.card = 2 := by
    have hu := dim_image_mkQ hbf
    have hv := dim_image_mkQ hbw
    rw [show dim B = 3 from hD.finrank_block hb, hf] at hu
    rw [show dim B = 3 from hD.finrank_block hb, hw] at hv
    unfold T quotientLine
    rw [
      Finset.card_sdiff_of_subset (points_mono (Submodule.map_mono hwf)),
      card_points, card_points, show dim (F.map B.mkQ) = 2 by omega,
      show dim (W.map B.mkQ) = 1 by omega]
    decide
  have h0 : 0 ∉ T := fun hz => (mem_points.mp (Finset.mem_sdiff.mp hz).1).1 rfl
  have hu := hD.fiber_total hX hs h hb hthree T h0
  rw [ht] at hu
  refine le_trans (count_fibers T (Finset.filter_subset _ X) ?_) hu
  intro x hx
  obtain ⟨_, hxf, hxw⟩ := Finset.mem_filter.mp hx
  have hxb : x ∉ B := fun h => hxw (hbw h)
  exact Finset.mem_sdiff.mpr ⟨(quotientLine_mem hbf).mpr ⟨hxb, hxf⟩,
    fun hm => hxw ((quotientLine_mem hbw).mp hm).2⟩

end BinaryFano

/-!
## Linear dependence of five focal rows

In a spanning hyperplane the condition that the block on r and u lies
in the hyperplane is the zero set of one linear form in r. This gives
the parity test for a difference which is a sum of three chosen points.
-/

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {D : Finset (Submodule Binary V)} {X : Finset V}
variable {p q r x y u : V} {B C F G H P Q R : Submodule Binary V}

theorem Design.row_test (hD : Design D) (hX : X ⊆ alphas D)
    (hh : dim H = 6) (hspan : Spans X H) (huH : u ∈ H) (hu : u ≠ 0) :
    ∃ f : Module.Dual Binary H, ∀ a ∈ X, ∀ haH : a ∈ H, u ≠ a →
      ∀ T ∈ star D u, a ∈ T → (T ≤ H ↔ f ⟨a, haH⟩ = 0) := by
  let K := hD.toSection H hh
  have htop : Submodule.span Binary (K.foci : Set H) = ⊤ := by
    apply top_unique
    change Submodule.span Binary (slice X H : Set H) = ⊤ at hspan
    rw [← hspan]
    exact Submodule.span_mono (Finset.coe_subset.mpr (hD.slice_focal hX hh))
  obtain ⟨b, hb, hpol⟩ := K.star_polarity hh htop
  refine ⟨b ⟨u, huH⟩, ?_⟩
  intro a ha haH hne T ht hat
  obtain ⟨E, he, heh⟩ := (mem_alphas.mp (hX ha)).exists_beta hD hh haH
  obtain ⟨hT, hut⟩ := mem_star.mp ht
  have hiff : u ∈ E ↔ b ⟨a, haH⟩ ⟨u, huH⟩ = 0 := by
    change (⟨u, huH⟩ : H) ∈ E.comap H.subtype ↔ _
    rw [hpol (he.focus hD hh heh), LinearMap.mem_ker]
  rw [hb.eq_iff, ← hiff]
  exact ⟨fun h => he.block_le hD hh heh hT hat h hut,
    fun h => (he.owns hD (mem_star.mpr ⟨hT, hat⟩) h hut hu hne).trans heh⟩

theorem Design.third_row (hD : Design D) (hX : X ⊆ alphas D)
    (hh : dim H = 6) (hspan : Spans X H)
    (hp : p ∈ X) (hq : q ∈ X) (hr : r ∈ X) (hx : x ∈ X) (hy : y ∈ X)
    (hs : p + q + r = x + y) (hph : p ∈ H) (hqh : q ∈ H) (hrh : r ∈ H)
    (hc : C ∈ D) (hch : C ≤ H) (hxc : x ∈ C) (hyc : y ∈ C) (huc : u ∈ C)
    (hu : u ≠ 0) (hup : u ≠ p) (huq : u ≠ q) (hur : u ≠ r)
    (hux : u ≠ x) (huy : u ≠ y)
    (hP : P ∈ star D u) (hQ : Q ∈ star D u) (hR : R ∈ star D u)
    (hpp : p ∈ P) (hqq : q ∈ Q) (hrr : r ∈ R)
    (h : P ≤ H ↔ Q ≤ H) : R ≤ H := by
  obtain ⟨f, hf⟩ := hD.row_test hX hh hspan (hch huc) hu
  have hpq := binary_eq_of_zero_iff
    (((hf p hp hph hup P hP hpp).symm.trans h).trans (hf q hq hqh huq Q hQ hqq))
  have hm := mem_star.mpr (show C ∈ D ∧ u ∈ C from ⟨hc, huc⟩)
  have hfx := (hf x hx (hch hxc) hux C hm hxc).mp hch
  have hfy := (hf y hy (hch hyc) huy C hm hyc).mp hch
  have he : (⟨p, hph⟩ : H) + ⟨q, hqh⟩ + ⟨r, hrh⟩ =
      (⟨x, hch hxc⟩ : H) + ⟨y, hch hyc⟩ := Subtype.ext hs
  have hz := congrArg f he
  rw [map_add, map_add, map_add, hfx, hfy, hpq, binary_add_self, zero_add, zero_add] at hz
  exact (hf r hr hrh hur R hR hrr).mpr hz

/-- An extension containing a block not inside the five-space is unique. -/
theorem unique_over (hf : dim F = 5) (hg : dim G = 6) (hh : dim H = 6)
    (hfg : F ≤ G) (hfh : F ≤ H) (hpg : P ≤ G) (hph : P ≤ H) (hn : ¬ P ≤ F) :
    G = H := by
  have hs : F < F ⊔ P := lt_of_le_of_ne le_sup_left
    (fun h => hn (h.symm ▸ le_sup_right))
  have hd : dim F < dim (F ⊔ P) := Submodule.finrank_lt_finrank_of_lt hs
  exact (Submodule.eq_of_le_of_finrank_le (sup_le hfg hpg) (show dim G ≤ dim (F ⊔ P) by
    omega)).symm.trans (Submodule.eq_of_le_of_finrank_le (sup_le hfh hph)
      (show dim H ≤ dim (F ⊔ P) by omega))

/-- Through a block and a point off it, a centered β-flat is forced. -/
theorem Design.not_inside_join (hD : Design D) (hp : IsAlpha D p)
    (hb : B ∈ D) (hc : C ∈ D) (hpb : p ∈ B) (hpc : p ∉ C)
    (hf : dim (B ⊔ C) = 5) (hub : u ∉ B)
    (hP : P ∈ star D u) (hpp : p ∈ P) : ¬ P ≤ B ⊔ C := by
  obtain ⟨hP, huP⟩ := mem_star.mp hP
  have hβ := hp.beta hD (mem_star.mpr ⟨hb, hpb⟩) (mem_star.mpr ⟨hP, hpp⟩)
    (fun e => hub (e.symm ▸ huP))
  intro h
  have he : B ⊔ P = B ⊔ C :=
    Submodule.eq_of_le_of_finrank_eq (sup_le le_sup_left h) (hβ.1.trans hf.symm)
  exact hpc (hβ.2.2.2 C (mem_inside.mpr ⟨hc, le_sup_right.trans_eq he.symm⟩))

end BinaryFano

/-!
## A difference of three points of one block

Let C own the pair x,y over the same quotient point, with x+y=p+q+r
for three chosen points on B. Set K=(B+C)/B. At the image of x no pair
of the three spread lines is coplanar with K, by the β-flat at x.
At a different point of K the same exclusion follows from three focal
rows and two distinct spanning hyperplanes over B+C.
-/

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {D : Finset (Submodule Binary V)} {X : Finset V}
variable {p q r x y u : V} {B C F G H P Q R : Submodule Binary V}

/-- The ambient formulation of a pair of spread lines coplanar with the
image of F. The resulting hyperplane contains the two corresponding blocks. -/
theorem Design.lift_pair (hD : Design D) (hb : B ∈ D) (hpb : p ∈ B) (hqb : q ∈ B)
    (h : PG3.ThroughPair (rays D B p) (rays D B q) (quotientLine B F) (B.mkQ u)) :
    ∃ P ∈ star D u, p ∈ P ∧ ∃ Q ∈ star D u, q ∈ Q ∧
      ∃ H : Submodule Binary V, dim H = 6 ∧ F ≤ H ∧ P ≤ H ∧ Q ≤ H := by
  obtain ⟨l, hl, hul, m, hm, hum, hcop⟩ := h
  obtain ⟨P, hp, hpp, rfl⟩ := ray_through hD hb hpb hl hul
  obtain ⟨Q, hq, hqq, rfl⟩ := ray_through hD hb hqb hm hum
  obtain ⟨H, hh, _, hfh, hph, hqh⟩ := coplanar_lift (hD.finrank_block hb) hcop
  exact ⟨P, hp, hpp, Q, hq, hqq, H, hh, hfh, le_sup_right.trans hph, le_sup_right.trans hqh⟩

theorem Design.apart_first (hD : Design D) (hX : X ⊆ alphas D) (hcap : Cap X)
    (hp : p ∈ X) (hq : q ∈ X) (hr : r ∈ X) (hx : x ∈ X)
    (hpb : p ∈ B) (hqb : q ∈ B) (hrb : r ∈ B) (hxb : x ∉ B)
    (hpq : p ≠ q) (hpr : p ≠ r) (hqr : q ≠ r) (hb : B ∈ D)
    (hc : C ∈ D) (hxc : x ∈ C) (htc : p + q + r ∈ C) :
    ¬ PG3.ThroughPair (rays D B p) (rays D B q) (quotientLine B (B ⊔ C)) (B.mkQ x) := by
  intro h
  obtain ⟨P, hP, hpp, Q, hQ, hqq, H, hh, hfh, hph, hqh⟩ := hD.lift_pair hb hpb hqb h
  have hch : C ≤ H := le_sup_right.trans hfh
  obtain ⟨E, he, heh⟩ := (mem_alphas.mp (hX hx)).exists_beta hD hh (hch hxc)
  have hpe := he.block_le hD hh heh (mem_star.mp hP).1 (mem_star.mp hP).2 hph hpp
  have hqe := he.block_le hD hh heh (mem_star.mp hQ).1 (mem_star.mp hQ).2 hqh hqq
  have hte := he.block_le hD hh heh hc hxc hch htc
  have hre := E.add_mem (E.add_mem hpe hqe) hte
  rw [← add_assoc, binary_add_self, zero_add] at hre
  have hbe := block_le_of_three (hD.finrank_block hb)
    (mem_alphas.mp (hX hp)).1 (mem_alphas.mp (hX hq)).1 (mem_alphas.mp (hX hr)).1
    hpq hpr hqr (fun e => hcap p hp q hq (e.symm ▸ hr)) hpb hqb hrb hpe hqe hre
  exact hxb (he.2.2.2 B (mem_inside.mpr ⟨hb, hbe⟩))

/-- A point of C over another point of K. The difference condition makes
every spanning extension contain R if there is a common extension for P,Q. -/
theorem Design.apart_second (hD : Design D) (hX : X ⊆ alphas D)
    (hp : p ∈ X) (hq : q ∈ X) (hr : r ∈ X) (hx : x ∈ X) (hy : y ∈ X)
    (hs : p + q + r = x + y) (hb : B ∈ D) (hc : C ∈ D)
    (hpb : p ∈ B) (hqb : q ∈ B) (hrb : r ∈ B)
    (hpc : p ∉ C) (hqc : q ∉ C) (hrc : r ∉ C)
    (hxc : x ∈ C) (hyc : y ∈ C) (huc : u ∈ C) (hub : u ∉ B) (hux : u ≠ x) (huy : u ≠ y)
    (hf : dim (B ⊔ C) = 5)
    (hext : ∀ H : Submodule Binary V, dim H = 6 → B ⊔ C ≤ H →
      ∃ G : Submodule Binary V, dim G = 6 ∧ B ⊔ C ≤ G ∧ G ≠ H ∧ Spans X G) :
    ¬ PG3.ThroughPair (rays D B p) (rays D B q) (quotientLine B (B ⊔ C)) (B.mkQ u) := by
  intro h
  obtain ⟨P, hP, hpp, Q, hQ, hqq, H, hh, hfh, hph, hqh⟩ := hD.lift_pair hb hpb hqb h
  have hu : u ≠ 0 := fun e => hub (e.symm ▸ B.zero_mem)
  have hup : u ≠ p := fun e => hub (e.symm ▸ hpb)
  have huq : u ≠ q := fun e => hub (e.symm ▸ hqb)
  have hur : u ≠ r := fun e => hub (e.symm ▸ hrb)
  obtain ⟨R, ⟨hR, hrr, hur'⟩, _⟩ := hD.owner (mem_alphas.mp (hX hr)).1 hu hur
  have hr' := mem_star.mpr (show R ∈ D ∧ u ∈ R from ⟨hR, hur'⟩)
  have hpn := hD.not_inside_join (mem_alphas.mp (hX hp)) hb hc hpb hpc hf hub hP hpp
  have hqn := hD.not_inside_join (mem_alphas.mp (hX hq)) hb hc hqb hqc hf hub hQ hqq
  have hrn := hD.not_inside_join (mem_alphas.mp (hX hr)) hb hc hrb hrc hf hub hr' hrr
  have every (T : Submodule Binary V) (ht : dim T = 6) (hft : B ⊔ C ≤ T) (hsp : Spans X T) :
      R ≤ T := by
    have hbt : B ≤ T := le_sup_left.trans hft
    have hiff : P ≤ T ↔ Q ≤ T :=
      ⟨fun hpt => (unique_over hf hh ht hfh hft hph hpt hpn) ▸ hqh,
        fun hqt => (unique_over hf hh ht hfh hft hqh hqt hqn) ▸ hph⟩
    exact hD.third_row hX ht hsp hp hq hr hx hy hs (hbt hpb) (hbt hqb) (hbt hrb)
      hc (le_sup_right.trans hft) hxc hyc huc hu hup huq hur hux huy hP hQ hr' hpp hqq hrr hiff
  obtain ⟨A, ha, hfa, _, hsa⟩ := hext H hh hfh
  obtain ⟨G, hg, hfg, hne, hsg⟩ := hext A ha hfa
  exact hne (unique_over hf hg ha hfg hfa (every G hg hfg hsg) (every A ha hfa hsa) hrn)

theorem Design.three_term (hD : Design D) (hX : X ⊆ alphas D)
    (hspan : Submodule.span Binary (X : Set V) = ⊤) (hmiss : MissSeven X)
    (hp : p ∈ X) (hq : q ∈ X) (hr : r ∈ X) (hx : x ∈ X) (hy : y ∈ X)
    (hpq : p ≠ q) (hpr : p ≠ r) (hqr : q ≠ r)
    (hxy : x ≠ y) (hs : p + q + r = x + y) (hb : B ∈ D)
    (hpb : p ∈ B) (hqb : q ∈ B) (hrb : r ∈ B)
    (hxb : x ∉ B) (hthree : 3 ≤ (X.filter (· ∈ B)).card)
    (hl : 5 ≤ (X.filter (· ∈ B ⊔ pt x)).card) :
    PG3.ThreeTerm (rays D B p) (rays D B q) (rays D B r) (B.mkQ x) := by
  have hcap := hD.cap hX hspan
  have hx0 := (mem_alphas.mp (hX hx)).1
  have hy0 := (mem_alphas.mp (hX hy)).1
  obtain ⟨C, ⟨hc, hxc, hyc⟩, _⟩ := hD.owner hx0 hy0 hxy.symm
  have ht : x + y ≠ 0 := fun h => hxy (add_right_cancel (h.trans (binary_add_self y).symm))
  have htb : x + y ∈ B := hs ▸ B.add_mem (B.add_mem hpb hqb) hrb
  have htc := C.add_mem hxc hyc
  have hn : B ≠ C := fun e => hxb (e.symm ▸ hxc)
  have havoid {a : V} (ha : a ∈ X) (hab : a ∈ B) : a ∉ C := by
    intro hac
    have hne : x + y ≠ a := fun e => hcap x hx y hy (e.symm ▸ ha)
    exact hn (hD.unique hb hc (mem_alphas.mp (hX ha)).1 ht hne hab hac htb htc)
  have hpc := havoid hp hpb
  have hqc := havoid hq hqb
  have hrc := havoid hr hrb
  have hf := hD.join_dim hb hc hn ht htb htc
  let W := B ⊔ pt x
  have hb3 : dim B = 3 := hD.finrank_block hb
  have hw : dim W = 4 := (dim_snoc hxb).trans (by rw [hb3])
  have hbw : B ≤ W := le_sup_left
  have hxw : x ∈ W := pt_le.mp (show pt x ≤ W from le_sup_right)
  have hyw := W.add_mem hxw (hbw htb)
  rw [← add_assoc, binary_add_self, zero_add] at hyw
  have hwf : W ≤ B ⊔ C := sup_le le_sup_left (pt_le.mpr (Submodule.mem_sup_right hxc))
  have hext (H : Submodule Binary V) (hh : dim H = 6) (hfh : B ⊔ C ≤ H) :
      ∃ G : Submodule Binary V, dim G = 6 ∧ B ⊔ C ≤ G ∧ G ≠ H ∧ Spans X G := by
    apply spanning_alternative hD.finrank_eq hcap hw hl hf hh hwf hfh hmiss
    exact fun _ hd hwg _ _ => hD.layer_six hX hspan hmiss hb hthree hw hbw hd hwg
  obtain ⟨u, huc, huw⟩ := hD.block_outside hb hc hn hw hbw
  have hub : u ∉ B := fun h => huw (hbw h)
  have hux : u ≠ x := fun e => huw (e.symm ▸ hxw)
  have huy : u ≠ y := fun e => huw (e.symm ▸ hyw)
  have hu' : B.mkQ u ≠ B.mkQ x := by
    intro he
    apply huw
    exact (mkQ_mem_image hbw).mp (he.symm ▸ Submodule.mem_map.mpr ⟨x, hxw, rfl⟩)
  have hbf : B ≤ B ⊔ C := le_sup_left
  have hsr : p + r + q = x + y := by rw [add_right_comm, hs]
  have hsq : q + r + p = x + y := by rw [add_comm _ p, ← add_assoc, hs]
  refine ⟨quotientLine B (B ⊔ C), isLine_points _ ?_,
    (quotientLine_mem hbf).mpr ⟨hxb, Submodule.mem_sup_right hxc⟩, B.mkQ u,
    (quotientLine_mem hbf).mpr ⟨hub, Submodule.mem_sup_right huc⟩, hu', ?_, ?_⟩
  · have hd := dim_image_mkQ hbf
    rw [hb3, hf] at hd
    omega
  · exact ⟨hD.apart_first hX hcap hp hq hr hx hpb hqb hrb hxb hpq hpr hqr hb hc hxc
        (hs.symm ▸ htc),
      hD.apart_first hX hcap hp hr hq hx hpb hrb hqb hxb hpr hpq hqr.symm hb hc hxc
        (hsr.symm ▸ htc),
      hD.apart_first hX hcap hq hr hp hx hqb hrb hpb hxb hqr hpq.symm hpr.symm hb hc hxc
        (hsq.symm ▸ htc)⟩
  · exact ⟨hD.apart_second hX hp hq hr hx hy hs hb hc hpb hqb hrb hpc hqc hrc
        hxc hyc huc hub hux huy hf hext,
      hD.apart_second hX hp hr hq hx hy hsr hb hc hpb hrb hqb hpc hrc hqc
        hxc hyc huc hub hux huy hf hext,
      hD.apart_second hX hq hr hp hx hy hsq hb hc hqb hrb hpb hqc hrc hpc
        hxc hyc huc hub hux huy hf hext⟩

end BinaryFano

/-!
## The possible double directions of a three-point block

For two chosen points with the same image in the quotient, their
difference belongs to the block. It cannot be zero or one of its three
chosen points. The remaining four cases are the three sums of two of
those points and their sum of three.
-/

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {D : Finset (Submodule Binary V)} {X : Finset V}
variable {p q r x y : V} {B : Submodule Binary V} {o : V ⧸ B}

theorem Cap.difference_cases (hcap : Cap X) (hd : dim B = 3)
    (hp : p ∈ X) (hq : q ∈ X) (hr : r ∈ X) (hpq : p ≠ q) (hpr : p ≠ r) (hqr : q ≠ r)
    (hpb : p ∈ B) (hqb : q ∈ B) (hrb : r ∈ B)
    (hx : x ∈ X) (hy : y ∈ X) (hxy : x ≠ y) (ht : x + y ∈ B) :
    p + q = x + y ∨ p + r = x + y ∨ q + r = x + y ∨ p + q + r = x + y := by
  have h0 : 0 ∉ X := fun h => hcap 0 h 0 h (by simpa using h)
  have hp0 : p ≠ 0 := fun he => h0 (he ▸ hp)
  have hq0 : q ≠ 0 := fun he => h0 (he ▸ hq)
  have hr0 : r ≠ 0 := fun he => h0 (he ▸ hr)
  have hn : p + q ≠ r := fun he => hcap p hp q hq (he.symm ▸ hr)
  have he : B ≤ pt p ⊔ pt q ⊔ pt r := by
    apply block_le_of_three hd hp0 hq0 hr0 hpq hpr hqr hn hpb hqb hrb
    · exact pt_le.mp (le_sup_left.trans le_sup_left)
    · exact pt_le.mp (le_sup_right.trans le_sup_left)
    · exact pt_le.mp le_sup_right
  have hzero : x + y ≠ 0 := fun e => hxy (add_right_cancel (e.trans (binary_add_self y).symm))
  have hfor {a : V} (ha : a ∈ X) : a ≠ x + y := fun e => hcap x hx y hy (e ▸ ha)
  obtain ⟨a, ha, c, hc, h⟩ := Submodule.mem_sup.mp (he ht)
  obtain ⟨u, hu, v, hv, rfl⟩ := Submodule.mem_sup.mp ha
  rcases mem_pt.mp hu with rfl | rfl <;> rcases mem_pt.mp hv with rfl | rfl <;>
    rcases mem_pt.mp hc with rfl | rfl <;> try simp only [zero_add, add_zero] at h
  · exact (hzero h.symm).elim
  · exact (hfor hr h).elim
  · exact (hfor hq h).elim
  · exact .inr (.inr (.inl h))
  · exact (hfor hp h).elim
  · exact .inr (.inl h)
  · exact .inl h
  · exact .inr (.inr (.inr h))

omit [Fintype V] in
theorem five_in_four (hb : 3 ≤ (X.filter (· ∈ B)).card)
    (ho : o ≠ 0) (hm : 2 ≤ (fiber X B o).card) (hx : x ∈ fiber X B o) :
    5 ≤ (X.filter (· ∈ B ⊔ pt x)).card := by
  have hd : Disjoint (X.filter (· ∈ B)) (fiber X B o) := by
    apply Finset.disjoint_left.mpr
    intro y hy hz
    exact fiber_outside ho hz (Finset.mem_filter.mp hy).2
  have hs : X.filter (· ∈ B) ∪ fiber X B o ⊆ X.filter (· ∈ B ⊔ pt x) := by
    intro y hy
    rcases Finset.mem_union.mp hy with hy | hy
    · obtain ⟨h, hb⟩ := Finset.mem_filter.mp hy
      exact Finset.mem_filter.mpr ⟨h, Submodule.mem_sup_left hb⟩
    · exact Finset.mem_filter.mpr ⟨(mem_fiber.mp hy).1, fiber_le_four_space hx hy⟩
  have h := Finset.card_le_card hs
  rw [Finset.card_union_of_disjoint hd] at h
  omega

theorem Design.double_point (hD : Design D) (hX : X ⊆ alphas D)
    (hspan : Submodule.span Binary (X : Set V) = ⊤) (hmiss : MissSeven X)
    (hp : p ∈ X) (hq : q ∈ X) (hr : r ∈ X)
    (hpq : p ≠ q) (hpr : p ≠ r) (hqr : q ≠ r) (hb : B ∈ D)
    (hpb : p ∈ B) (hqb : q ∈ B) (hrb : r ∈ B)
    (hthree : 3 ≤ (X.filter (· ∈ B)).card)
    (ho : o ≠ 0) (hm : 2 ≤ (fiber X B o).card) :
    PG3.DoublePoint (rays D B p) (rays D B q) (rays D B r) o := by
  have hcap := hD.cap hX hspan
  have halt : Alternatives X 5 := hmiss.alternatives hD.finrank_eq hcap (k := 5) (by decide)
  obtain ⟨x, hx, y, hy, hxy⟩ := Finset.one_lt_card.mp hm
  have hxb := fiber_outside ho hx
  have hl := five_in_four hthree ho hm hx
  have ht := add_fiber hx hy
  obtain ⟨hxX, hxo⟩ := mem_fiber.mp hx
  have hyX := (mem_fiber.mp hy).1
  rw [← hxo]
  rcases hcap.difference_cases (hD.finrank_block hb) hp hq hr hpq hpr hqr hpb hqb hrb
    hxX hyX hxy ht with h | h | h | h
  · exact .inl (hD.heavy_with hX hspan halt hp hq hxX hyX hpq hxy h hb hpb hqb hxb hl)
  · exact .inr (.inl (hD.heavy_with hX hspan halt hp hr hxX hyX hpr hxy h hb hpb hrb hxb hl))
  · exact .inr (.inr (.inl (hD.heavy_with hX hspan halt hq hr hxX hyX hqr hxy h
      hb hqb hrb hxb hl)))
  · exact .inr (.inr (.inr (hD.three_term hX hspan hmiss hp hq hr hxX hyX hpq hpr hqr
      hxy h hb hpb hqb hrb hxb hthree hl)))

theorem Design.off_plane (hD : Design D) (hX : X ⊆ alphas D) (hcap : Cap X)
    (hp : p ∈ X) (hq : q ∈ X) (hr : r ∈ X)
    (hpq : p ≠ q) (hpr : p ≠ r) (hqr : q ≠ r) (hb : B ∈ D)
    (hpb : p ∈ B) (hqb : q ∈ B) (hrb : r ∈ B)
    (hx : x ∈ X) (hxb : x ∉ B) :
    PG3.OffPlane (rays D B p) (rays D B q) (rays D B r) (B.mkQ x) := by
  intro l hl hxl m hm hxm n hn hxn hc
  have he := (ray_test hD hb (mem_alphas.mp (hX hx)) hxb
    (mem_alphas.mp (hX hp)).1 (mem_alphas.mp (hX hq)).1 (mem_alphas.mp (hX hr)).1
    hpq hpr hqr hpb hqb hrb hl hxl hm hxm hn hxn).mp hc
  exact hcap p hp q hq (he.symm ▸ hr)

end BinaryFano

/-!
## Counting on the two sides of a quotient plane

A plane with only forbidden points leaves at most eight external fibers.
Alternatively, outside a plane containing all possible double directions
there are at most six permitted points and each carries just one lift.
-/

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {D : Finset (Submodule Binary V)} {X : Finset V} {B : Submodule Binary V}
variable {p q r : V}

/-- If n ≥ 22 α points are chosen there is a block with three of them.
For n = 22 the equality case in the star count uses a spanning slice. -/
theorem Design.has_three (hD : Design D) (hX : X ⊆ alphas D) (hc : 22 ≤ X.card) :
    ∃ B ∈ D, 3 ≤ (X.filter (· ∈ B)).card := by
  have hs := hD.span_of_gt_21 hX (by omega)
  have hcap := hD.cap hX hs
  have h0 : 0 ∉ X := fun h => zero_notMem_alphas D (hX h)
  by_contra! hn
  have hfull (p : V) (hp : p ∈ X) (B : Submodule Binary V) (hb : B ∈ star D p) :
      0 < marks X p B := by
    have ha := (mem_alphas.mp (hX hp)).1
    have hm := hD.sum_star ha (X.erase p)
      (fun h => h0 (Finset.mem_erase.mp h).2) (by simp)
    rw [Finset.card_erase_of_mem hp] at hm
    change ∑ C ∈ star D p, marks X p C = X.card - 1 at hm
    have hu (C : Submodule Binary V) (hC : C ∈ (star D p).erase B) : marks X p C ≤ 1 := by
      obtain ⟨hC, hpC⟩ := mem_star.mp (Finset.mem_erase.mp hC).2
      have := hn C hC
      rw [card_filter_marks hp hpC] at this
      omega
    have hl := Finset.sum_le_sum hu
    rw [Finset.sum_const, smul_eq_mul, Finset.card_erase_of_mem hb, hD.card_star ha] at hl
    rw [← Finset.sum_erase_add _ _ hb] at hm
    omega
  obtain ⟨H, hh, hmax⟩ := (hypers V).exists_max_image
    (fun T => (X.filter (· ∈ T)).card)
    (Finset.card_pos.mp (by rw [card_hypers hD.finrank_eq]; decide))
  have hd := mem_hypers.mp hh
  have hpeak : Spans X H := by
    by_contra hnot
    obtain ⟨F, hfh, hf, hin⟩ := small_span hd hnot
    obtain ⟨x, hx, hxh⟩ : ∃ x ∈ X, x ∉ H := by
      by_contra! hall
      have h := hD.alpha_slice_le_21 hX H hd
      rw [Finset.filter_true_of_mem hall] at h
      omega
    have hxF : x ∉ F := fun h => hxh (hfh h)
    obtain ⟨G, hg, hdg⟩ := extend (F ⊔ pt x) (n := 6)
      (by rw [dim_snoc hxF]; omega) (by rw [hD.finrank_eq]; decide)
    have hxg : x ∈ G := pt_le.mp (le_sup_right.trans hg)
    have hlt : X.filter (· ∈ H) ⊂ X.filter (· ∈ G) := by
      refine ⟨?_, ?_⟩
      · intro y hy
        obtain ⟨hyX, hyh⟩ := Finset.mem_filter.mp hy
        exact Finset.mem_filter.mpr ⟨hyX, hg (Submodule.mem_sup_left (hin y hyX hyh))⟩
      · exact fun he => hxh (Finset.mem_filter.mp (he (Finset.mem_filter.mpr ⟨hx, hxg⟩))).2
    exact (Finset.card_lt_card hlt).not_ge (hmax G (mem_hypers.mpr hdg))
  have hsmall : (X.filter (· ∈ H)).card ≤ 4 := by
    apply hD.rich_le_four hX hcap hd hpeak
    intro p hp
    obtain ⟨hx, hph⟩ := Finset.mem_filter.mp hp
    refine ⟨hx, hph, ?_⟩
    have hpos (B : Submodule Binary V) (hb : B ∈ pencil D p H) : 0 < marks X p B :=
      hfull p hx B (Finset.mem_filter.mp hb).1
    rw [Rich, Finset.filter_true_of_mem hpos, pencil, hD.card_star_in
      (mem_alphas.mp (hX hx)).1 hd hph]
    decide
  have hl := Finset.sum_le_sum hmax
  rw [sum_slices hD.finrank_eq h0, Finset.sum_const, smul_eq_mul,
    card_hypers hD.finrank_eq] at hl
  omega

/-- A plane of V/B has eight points outside it, and its preimage has dimension six. -/
theorem quotient_outside (hV : Module.finrank Binary V = 7) (hb : dim B = 3)
    (N : Submodule Binary (V ⧸ B)) (hn : dim N = 3) :
    dim (N.comap B.mkQ) = 6 ∧ ((Finset.univ : Finset (V ⧸ B)).filter (· ∉ N)).card = 8 := by
  have hdim : Module.finrank Binary (V ⧸ B) = 4 := by
    have h := B.finrank_quotient_add_finrank
    change Module.finrank Binary (V ⧸ B) + dim B = Module.finrank Binary V at h
    omega
  have hle : B ≤ N.comap B.mkQ := by
    intro x hx
    rw [Submodule.mem_comap, mkQ_eq_zero.mpr hx]
    exact N.zero_mem
  have hl := dim_image_mkQ hle
  rw [Submodule.map_comap_eq, Submodule.range_mkQ, top_inf_eq, hn, hb] at hl
  refine ⟨by omega, ?_⟩
  have h := Finset.card_filter_add_card_filter_not (s := (Finset.univ : Finset (V ⧸ B))) (· ∈ N)
  have he : ((Finset.univ : Finset (V ⧸ B)).filter (· ∈ N)).card = 8 := by
    rw [← Fintype.card_subtype (· ∈ N), Module.card_eq_pow_finrank (K := Binary) (V := N),
      ZMod.card, show Module.finrank Binary N = 3 from hn]
    decide
  rw [he, Finset.card_univ, Module.card_eq_pow_finrank (K := Binary), ZMod.card, hdim] at h
  omega

/-- The boundary dichotomy rules out seven missing points in every hyperplane. -/
theorem Design.not_boundary (hD : Design D) (hX : X ⊆ alphas D) (hc : 22 ≤ X.card)
    (hmiss : MissSeven X) (hb : B ∈ D)
    (hthree : 3 ≤ (X.filter (· ∈ B)).card)
    {S T U : Finset (Finset (V ⧸ B))}
    (hoff : ∀ x ∈ X, x ∉ B → PG3.OffPlane S T U (B.mkQ x))
    (hdbl : ∀ o : V ⧸ B, o ≠ 0 → 2 ≤ (fiber X B o).card → PG3.DoublePoint S T U o)
    (hbd : PG3.Boundary S T U) : False := by
  have hs := hD.span_of_gt_21 hX (by omega)
  have hsmall := hD.block_cap hX hs hb
  have hb3 : dim B = 3 := hD.finrank_block hb
  rcases hbd with ⟨N, hn, hno⟩ | ⟨N, hn, hin, a, b, ha, hnb, hne, hna, hna'⟩
  · let H := N.comap B.mkQ
    let L := (Finset.univ : Finset (V ⧸ B)).filter (· ∉ N)
    obtain ⟨_, hl⟩ := quotient_outside hD.finrank_eq hb3 N hn
    have h0 : 0 ∉ L := fun h => (Finset.mem_filter.mp h).2 N.zero_mem
    have hu := hD.fiber_total hX hs hmiss hb hthree L h0
    have hsub : X.filter (· ∈ H) ⊆ X.filter (· ∈ B) := by
      intro x hx
      obtain ⟨hx, hxh⟩ := Finset.mem_filter.mp hx
      refine Finset.mem_filter.mpr ⟨hx, ?_⟩
      by_contra hxb
      exact hno _ hxh (mt mkQ_eq_zero.mp hxb) (hoff x hx hxb)
    have hv := count_fibers L (Finset.filter_subset (· ∉ H) X)
      (fun x hx => Finset.mem_filter.mpr ⟨Finset.mem_univ _, (Finset.mem_filter.mp hx).2⟩)
    have hv' := hv.trans hu
    change L.card = 8 at hl
    have ht := Finset.card_filter_add_card_filter_not (s := X) (· ∈ H)
    have hle := Finset.card_le_card hsub
    omega
  · let H := N.comap B.mkQ
    let L := (Finset.univ : Finset (V ⧸ B)).filter (· ∉ N)
    obtain ⟨hh, hl⟩ := quotient_outside hD.finrank_eq hb3 N hn
    have haL : a ∈ L := Finset.mem_filter.mpr ⟨Finset.mem_univ _, ha⟩
    have hbL : b ∈ L.erase a := Finset.mem_erase.mpr
      ⟨hne.symm, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hnb⟩⟩
    let R := (L.erase a).erase b
    have hr : R.card = 6 := by
      change L.card = 8 at hl
      rw [show R = (L.erase a).erase b from rfl, Finset.card_erase_of_mem hbL,
        Finset.card_erase_of_mem haL, hl]
    have hxb {x : V} (h : x ∉ H) : x ∉ B := by
      intro h'
      apply h
      rw [show H = N.comap B.mkQ from rfl, Submodule.mem_comap, mkQ_eq_zero.mpr h']
      exact N.zero_mem
    have hv := count_fibers R (Finset.filter_subset (· ∉ H) X) (by
      intro x hx
      obtain ⟨hxX, hxh⟩ := Finset.mem_filter.mp hx
      have h := hoff x hxX (hxb hxh)
      refine Finset.mem_erase.mpr ⟨fun e => hna' (e ▸ h), Finset.mem_erase.mpr
        ⟨fun e => hna (e ▸ h), Finset.mem_filter.mpr ⟨Finset.mem_univ _, hxh⟩⟩⟩)
    have hcap (o : V ⧸ B) (ho : o ∈ R) : (fiber X B o).card ≤ 1 := by
      have hn' := (Finset.mem_filter.mp (Finset.mem_erase.mp (Finset.mem_erase.mp ho).2).2).2
      have ho0 : o ≠ 0 := fun he => hn' (he.symm ▸ N.zero_mem)
      by_contra! htwo
      obtain ⟨x, hx⟩ := Finset.card_pos.mp (show 0 < (fiber X B o).card by omega)
      have hb' := fiber_outside ho0 hx
      obtain ⟨hxX, hxo⟩ := mem_fiber.mp hx
      exact hn' (hin o ho0 (hxo ▸ hoff x hxX hb') (hdbl o ho0 htwo))
    have hu := Finset.sum_le_sum hcap
    rw [Finset.sum_const, smul_eq_mul, hr] at hu
    have ht := Finset.card_filter_add_card_filter_not (s := X) (· ∈ H)
    have hm := hmiss H hh
    omega

end BinaryFano

/-!
## Assembling the design conclusion

For 22 or more chosen α points, some hyperplane misses at most six
of them. This statement does not assume a local intersection bound.
Applying the actual slice bound of 16 gives the global inequality.
-/

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {D : Finset (Submodule Binary V)} {X : Finset V}

theorem Design.six_outside (hD : Design D) (hX : X ⊆ alphas D) (hc : 22 ≤ X.card) :
    ∃ H : Submodule Binary V, dim H = 6 ∧ X.card ≤ (X.filter (· ∈ H)).card + 6 := by
  by_contra! hm
  have hmiss : MissSeven X := hm
  have hs := hD.span_of_gt_21 hX (by omega)
  have hcap := hD.cap hX hs
  obtain ⟨B, hb, hthree⟩ := hD.has_three hX hc
  obtain ⟨p, hp, q, hq, r, hr, hpq, hpr, hqr⟩ := Finset.two_lt_card.mp hthree
  obtain ⟨hp, hpb⟩ := Finset.mem_filter.mp hp
  obtain ⟨hq, hqb⟩ := Finset.mem_filter.mp hq
  obtain ⟨hr, hrb⟩ := Finset.mem_filter.mp hr
  have hS := (mem_alphas.mp (hX hp)).rays_spread hD hb hpb
  have hT := (mem_alphas.mp (hX hq)).rays_spread hD hb hqb
  have hU := (mem_alphas.mp (hX hr)).rays_spread hD hb hrb
  obtain ⟨x, hx, hxb⟩ : ∃ x ∈ X, x ∉ B := by
    by_contra! hall
    have h := hD.block_cap hX hs hb
    rw [Finset.filter_true_of_mem hall] at h
    omega
  have off (y : V) (hy : y ∈ X) (hyb : y ∉ B) :=
    hD.off_plane hX hcap hp hq hr hpq hpr hqr hb hpb hqb hrb hy hyb
  have bd := PG3.boundary (hD.dim_block_quotient hb) hS hT hU
    (rays_disjoint hD B hpq) (rays_disjoint hD B hpr) (rays_disjoint hD B hqr)
    (mt mkQ_eq_zero.mp hxb) (off x hx hxb)
  exact hD.not_boundary hX hc hmiss hb hthree off
    (fun _ ho h => hD.double_point hX hs hmiss hp hq hr hpq hpr hqr hb hpb hqb hrb
      hthree ho h) bd

theorem alpha_le_22 (D : Finset (Submodule Binary V))
    (hD : Submodule.IsSubspaceDesign 2 7 3 1 D) : (alphas D).card ≤ 22 := by
  by_contra! hn
  have hs := Design.span_of_gt_21 hD (Finset.Subset.refl _) (by omega)
  obtain ⟨H, hh, h⟩ := Design.six_outside hD (Finset.Subset.refl _) (by omega)
  have := Design.spanning_slice_le_16 hD (Finset.Subset.refl _) hs hh
  omega

theorem nonAlpha_ge_105 (D : Finset (Submodule Binary V))
    (hD : Submodule.IsSubspaceDesign 2 7 3 1 D) : 105 ≤ (nonAlphas D).card := by
  have := alpha_le_22 D hD
  have := alpha_partition D hD
  omega

theorem binary_q_fano_22 (D : Finset (Submodule (ZMod 2) (Fin 7 → ZMod 2)))
    (hD : Submodule.IsSubspaceDesign 2 7 3 1 D) :
    (alphas D).card ≤ 22 ∧ 105 ≤ (nonAlphas D).card :=
  ⟨alpha_le_22 D hD, nonAlpha_ge_105 D hD⟩

end BinaryFano
