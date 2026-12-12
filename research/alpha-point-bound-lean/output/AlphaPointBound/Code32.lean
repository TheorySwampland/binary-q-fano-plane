import AlphaPointBound.Code28

/-!
# The point-set bound with intersection size 18

A parity extension has length 34 and minimum weight at least 16. Its intermediate
weights are impossible by residual bounds. Back in length 33, at most one message
can be heavy, as the sum of two such messages would have weight at most four.
This needs only the first weight moment and allows repeated nonzero columns.
In particular no assumption on the new parity column is needed.
-/

open Kurz42
open scoped Classical BigOperators

namespace BinaryFano
namespace Code

variable {ι A : Type*} [AddCommGroup A] [Module Binary A]

/-- Append the sum of the original columns at the new index `none`. -/
noncomputable def parity (X : Finset ι) (f : ι → Module.Dual Binary A) :
    Option ι → Module.Dual Binary A
  | none => ∑ i ∈ X, f i
  | some i => f i

theorem parity_weight (X : Finset ι) (f : ι → Module.Dual Binary A) (a : A) :
    weight X.insertNone (parity X f) a = weight X f a + weight X f a % 2 := by
  have hs : (∑ i ∈ X, f i a) = (weight X f a : Binary) := by
    unfold weight
    rw [← Finset.sum_boole]
    refine Finset.sum_congr rfl fun i _ => ?_
    rcases bit (f i a) with hi | hi <;> simp [hi]
  have he : weight X.insertNone (parity X f) a =
      (if (weight X f a : Binary) ≠ 0 then 1 else 0) + weight X f a := by
    rw [weight, Finset.card_eq_sum_ones, Finset.sum_filter, Finset.sum_insertNone]
    simp only [parity, LinearMap.sum_apply, hs]
    apply congrArg (fun n : ℕ => (if (weight X f a : Binary) ≠ 0 then 1 else 0) + n)
    exact (Finset.sum_boole (R := ℕ) (fun i => f i a ≠ 0) X).trans (Nat.cast_id _)
  rw [he]
  split <;> simp only [ne_eq, ZMod.natCast_eq_zero_iff] at * <;> omega

variable [FiniteDimensional Binary A]

theorem no_14_6_6 {X : Finset ι} {f : ι → Module.Dual Binary A}
    (hk : Module.finrank Binary A = 6) (hX : X.card ≤ 14) (h : MinWeight X f 6) :
    False := by
  obtain ⟨S, Y, g, hS, hY, hg⟩ := step (k := 5) hk h
  have hl := griesmer hS hg
  rw [show bound 5 ((6 + 1) / 2) = 8 by decide] at hl
  have hs := sphere_one hg
  change 2 ^ dim S * (Y.card + 1) ≤ 2 ^ Y.card at hs
  rw [hS, show Y.card = 8 by omega] at hs
  exact (by decide : ¬ 2 ^ 5 * (8 + 1) ≤ (2 : ℕ) ^ 8) hs

theorem no_10_6_4 {X : Finset ι} {f : ι → Module.Dual Binary A}
    (hk : Module.finrank Binary A = 6) (hX : X.card ≤ 10) (h : MinWeight X f 4) :
    False := by
  have hl := griesmer hk h
  rw [show bound 6 4 = 10 by decide] at hl
  have hs := sphere_punctured h (by omega)
  rw [hk, Nat.le_antisymm hX hl] at hs
  exact (by decide : ¬ 2 ^ 6 * 10 ≤ 2 ^ (10 - 1 : ℕ)) hs

private theorem residual_candidates (w : ℕ) (hw : 17 ≤ w) (hw' : w ≤ 31)
    (h : bound 6 (16 - w / 2) ≤ 34 - w) :
    w = 17 ∨ w = 18 ∨ w = 20 ∨ w = 24 := by
  interval_cases w <;> simp [bound] at h ⊢

/-- Weights 17 through 31 would force one of the forbidden residual parameters. -/
theorem weight_gap_34 {X : Finset ι} {f : ι → Module.Dual Binary A}
    (hk : Module.finrank Binary A = 7) (hX : X.card = 34) (h : MinWeight X f 16)
    (c : A) : weight X f c ≤ 16 ∨ 32 ≤ weight X f c := by
  by_contra! hn
  have hc : c ≠ 0 := by
    intro he
    have hz : weight X f c = 0 := by simp [weight, he]
    omega
  obtain ⟨S, Y, g, hS, hY, hg⟩ := residual (k := 6) hk h hc
  have hl := griesmer hS hg
  rcases residual_candidates (weight X f c) hn.1 (by omega) (hl.trans (by omega)) with
    he | he | he | he
  · rw [he] at hg
    obtain ⟨T, Z, f', hT, hZ, hf'⟩ := step (k := 5) (d := 8) hS hg
    exact no_9_5_4 hT (by omega) hf'
  · rw [he] at hg
    exact no_16_6_7 hS (by omega) hg
  · rw [he] at hg
    exact no_14_6_6 hS (by omega) hg
  · rw [he] at hg
    exact no_10_6_4 hS (by omega) hg

theorem weight_gap_33 {X : Finset ι} {f : ι → Module.Dual Binary A}
    (hk : Module.finrank Binary A = 7) (hX : X.card = 33) (h : MinWeight X f 15)
    (c : A) : weight X f c ≤ 16 ∨ 31 ≤ weight X f c := by
  have hp : MinWeight X.insertNone (parity X f) 16 := by
    intro a ha
    rw [parity_weight]
    have hw := h a ha
    omega
  have hw := weight_gap_34 hk (by rw [Finset.card_insertNone, hX]) hp c
  rw [parity_weight] at hw
  omega

/-- A nonzero binary column in dimension seven contributes 64 to the sum of
all message weights. -/
private theorem count_column [Fintype A] (hk : Module.finrank Binary A = 7)
    (f : Module.Dual Binary A) (hf : f ≠ 0) :
    (Finset.univ.filter (fun a => f a ≠ 0)).card = 64 := by
  let : Fintype f.ker := Fintype.ofFinite _
  have hk' : Module.finrank Binary f.ker = 6 := by
    have he := Module.Dual.finrank_ker_add_one_of_ne_zero hf
    omega
  have hz : (Finset.univ.filter (fun a => f a = 0)).card = 64 := by
    have he : Finset.univ.filter (fun a => f a = 0) = Finset.univ.filter (· ∈ f.ker) := by
      ext x
      rw [Finset.mem_filter, Finset.mem_filter, LinearMap.mem_ker]
    rw [he, ← Fintype.card_subtype (· ∈ f.ker),
      Module.card_eq_pow_finrank (K := Binary) (V := f.ker), ZMod.card, hk']
    decide
  have hs := Finset.card_filter_add_card_filter_not (s := Finset.univ) (fun a => f a = 0)
  rw [hz, Finset.card_univ, Module.card_eq_pow_finrank (K := Binary), ZMod.card, hk] at hs
  change 64 + (Finset.univ.filter (fun a => f a ≠ 0)).card = 2 ^ 7 at hs
  omega

theorem first_moment [Fintype A] {X : Finset ι} {f : ι → Module.Dual Binary A}
    (hk : Module.finrank Binary A = 7) (hf : ∀ i ∈ X, f i ≠ 0) :
    ∑ a : A, weight X f a = X.card * 64 := by
  have he : ∑ a : A, weight X f a =
      ∑ i ∈ X, (Finset.univ.filter (fun a => f i a ≠ 0)).card := by
    simp only [weight, Finset.card_eq_sum_ones, Finset.sum_filter]
    exact Finset.sum_comm
  rw [he, Finset.sum_congr rfl (fun i hi => count_column hk (f i) (hf i hi))]
  simp

omit [FiniteDimensional Binary A] in
/-- Over 33 coordinates, two distinct messages of weight at least 31 sum to
a nonzero message of weight at most four. -/
theorem heavy_unique {X : Finset ι} {f : ι → Module.Dual Binary A}
    (hX : X.card = 33) (h : MinWeight X f 15) {a b : A}
    (ha : 31 ≤ weight X f a) (hb : 31 ≤ weight X f b) : a = b := by
  by_contra hn
  have hne : a + b ≠ 0 := fun hz => hn (add_right_cancel (hz.trans (add_self b).symm))
  have hsum := h _ hne
  have hid := residual_identity X f (a + b) b
  rw [add_assoc, add_self b, add_zero] at hid
  have hz := card_zero_add_weight X f b
  have hl := weight_le (X.filter (fun i => f i b = 0)) f (a + b)
  omega

/-- The contradiction uses only full length of the original code. It never
requires projectivity of the parity extension or of a residual. -/
theorem no_full_length_33_7_15 {X : Finset ι} {f : ι → Module.Dual Binary A}
    (hk : Module.finrank Binary A = 7) (hX : X.card = 33)
    (hf : ∀ i ∈ X, f i ≠ 0) (h : MinWeight X f 15) : False := by
  let : Finite A := Module.finite_of_finite Binary
  let : Fintype A := Fintype.ofFinite A
  obtain ⟨a, ha, hmax⟩ := Finset.univ.exists_max_image (weight X f) Finset.univ_nonempty
  have hsmall (b : A) (hb : b ∈ Finset.univ.erase a) : weight X f b ≤ 16 := by
    rcases weight_gap_33 hk hX h b with hl | hh
    · exact hl
    · have hbig := hh.trans (hmax b (Finset.mem_univ _))
      exact ((Finset.mem_erase.mp hb).1 (heavy_unique hX h hh hbig)).elim
  have hle := Finset.sum_le_sum hsmall
  have hcard : Fintype.card A = 128 := by
    rw [Module.card_eq_pow_finrank (K := Binary), ZMod.card, hk]
    decide
  rw [Finset.sum_const, smul_eq_mul, Finset.card_erase_of_mem ha, Finset.card_univ, hcard] at hle
  have hm := first_moment hk hf
  rw [← Finset.sum_erase_add _ _ ha, hX] at hm
  have hw := weight_le X f a
  omega

end Code

open Code

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]

/-- Point-set bound for hyperplane intersection size at most 18. -/
theorem card_le_32 (hV : Module.finrank Binary V = 7) (X : Finset V) (h0 : 0 ∉ X)
    (h : ∀ H : Submodule Binary V, dim H = 6 → (X.filter (· ∈ H)).card ≤ 18) :
    X.card ≤ 32 := by
  by_contra! hn
  obtain ⟨Y, hYX, hY⟩ := Finset.exists_subset_card_eq (show 33 ≤ X.card by omega)
  have hsec (H : Submodule Binary V) (hH : dim H = 6) : (Y.filter (· ∈ H)).card ≤ 18 :=
    (Finset.card_le_card (Finset.filter_subset_filter _ hYX)).trans (h H hH)
  have hm := minWeight_eval hV Y (d := 15) hsec (by omega)
  refine no_full_length_33_7_15 (dual_dim_seven hV) hY ?_ hm
  intro i hi he
  have hi0 : i = 0 := Module.eval_apply_injective Binary (he.trans (map_zero _).symm)
  exact h0 (hi0 ▸ hYX hi)

end BinaryFano
