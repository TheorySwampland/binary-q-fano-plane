import AlphaPointBound.Code

/-!
# The point-set bound with intersection size 16

Two residual steps turn length 29 and minimum weight at least 13 into length
at most 9, dimension 5 and minimum weight at least 4. Removing one coordinate
then contradicts disjointness of Hamming balls of radius one.
-/

open Kurz42
open scoped Classical

namespace BinaryFano
namespace Code

variable {ι A : Type*} [AddCommGroup A] [Module Binary A]

/-- Puncturing one coordinate loses at most one unit of weight. -/
theorem puncture {X : Finset ι} {f : ι → Module.Dual Binary A} {d : ℕ}
    (h : MinWeight X f (d + 1)) (i : ι) :
    MinWeight (X.erase i) f d := by
  intro a ha
  have hw := h a ha
  unfold weight at hw ⊢
  rw [Finset.filter_erase]
  by_cases hmem : i ∈ X.filter (fun j => f j a ≠ 0)
  · rw [Finset.card_erase_of_mem hmem]
    omega
  · rw [Finset.erase_eq_of_notMem hmem]
    omega

private theorem error_card (e : Option ι) : e.toFinset.card ≤ 1 := by
  cases e <;> simp

/-- Decode uniquely after zero or one bit flip. The extra `none` choice
represents the uncorrupted word. -/
private theorem decode {X : Finset ι} {f : ι → Module.Dual Binary A}
    (h : MinWeight X f 3) :
    Function.Injective (fun p : A × Option X => fun i : X =>
      f i p.1 + if p.2 = some i then 1 else 0) := by
  rintro ⟨a, e⟩ ⟨b, d⟩ he
  change (fun i : X => f i a + if e = some i then 1 else 0) =
      (fun i : X => f i b + if d = some i then 1 else 0) at he
  have hab : a = b := by
    by_contra hn
    have hne : a + b ≠ 0 := fun hz => hn (add_right_cancel (hz.trans (add_self b).symm))
    let s := (e.map Subtype.val).toFinset
    let t := (d.map Subtype.val).toFinset
    have hsub : X.filter (fun i => f i (a + b) ≠ 0) ⊆ s ∪ t := by
      intro i hi
      obtain ⟨hiX, hbit⟩ := Finset.mem_filter.mp hi
      by_contra hx
      let j : X := ⟨i, hiX⟩
      have hj : e ≠ some j := fun he' => hx (Finset.mem_union.mpr <| Or.inl (by
        simp [s, he', j]))
      have hj' : d ≠ some j := fun hd' => hx (Finset.mem_union.mpr <| Or.inr (by
        simp [t, hd', j]))
      have habi : f i a = f i b := by
        simpa only [hj, hj', ↓reduceIte, add_zero] using congrFun he j
      exact hbit (by rw [map_add, habi, add_self])
    have hh := (Finset.card_le_card hsub).trans (Finset.card_union_le s t)
    have hsmall : weight X f (a + b) ≤ 1 + 1 :=
      hh.trans (Nat.add_le_add (error_card _) (error_card _))
    have hbig := h _ hne
    omega
  subst b
  have hbit (i : X) : (if e = some i then (1 : Binary) else 0) =
      (if d = some i then (1 : Binary) else 0) := add_left_cancel (congrFun he i)
  suffices e = d by rw [this]
  cases e with
  | none =>
    cases d with
    | none => rfl
    | some i => simpa using hbit i
  | some i =>
    by_contra hn
    have hi := hbit i
    simp [Ne.symm hn] at hi

/-- Sphere packing at radius one for the column representation. -/
theorem sphere_one [FiniteDimensional Binary A] {X : Finset ι}
    {f : ι → Module.Dual Binary A} (h : MinWeight X f 3) :
    2 ^ Module.finrank Binary A * (X.card + 1) ≤ 2 ^ X.card := by
  let : Finite A := Module.finite_of_finite Binary
  let : Fintype A := Fintype.ofFinite A
  have hcard := Fintype.card_le_of_injective _ (decode h)
  rw [Fintype.card_prod, Fintype.card_option, Fintype.card_fun, Fintype.card_coe,
    Module.card_eq_pow_finrank (K := Binary) (V := A), ZMod.card] at hcard
  exact hcard

theorem sphere_punctured [FiniteDimensional Binary A] {X : Finset ι}
    {f : ι → Module.Dual Binary A} (h : MinWeight X f 4) (hX : 0 < X.card) :
    2 ^ Module.finrank Binary A * X.card ≤ 2 ^ (X.card - 1) := by
  obtain ⟨i, hi⟩ := Finset.card_pos.mp hX
  have hs := sphere_one (puncture h i)
  rw [Finset.card_erase_of_mem hi, Nat.sub_add_cancel hX] at hs
  exact hs

theorem no_9_5_4 [FiniteDimensional Binary A] {X : Finset ι}
    {f : ι → Module.Dual Binary A} (hk : Module.finrank Binary A = 5)
    (hX : X.card ≤ 9) (h : MinWeight X f 4) : False := by
  have hg := griesmer hk h
  rw [show bound 5 4 = 9 by decide] at hg
  have hs := sphere_punctured h (by omega)
  rw [hk, Nat.le_antisymm hX hg] at hs
  exact (by decide : ¬ 2 ^ 5 * 9 ≤ 2 ^ (9 - 1 : ℕ)) hs

theorem no_16_6_7 [FiniteDimensional Binary A] {X : Finset ι}
    {f : ι → Module.Dual Binary A} (hk : Module.finrank Binary A = 6)
    (hX : X.card ≤ 16) (h : MinWeight X f 7) : False := by
  obtain ⟨S, Y, g, hS, hY, hg⟩ := step (k := 5) hk h
  exact no_9_5_4 hS (by omega) hg

end Code

open Code

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]

/-- Point-set bound for hyperplane intersection size at most 16. -/
theorem card_le_28 (hV : Module.finrank Binary V = 7) (X : Finset V) (_h0 : 0 ∉ X)
    (h : ∀ H : Submodule Binary V, dim H = 6 → (X.filter (· ∈ H)).card ≤ 16) :
    X.card ≤ 28 := by
  by_contra! hn
  obtain ⟨Y, hYX, hY⟩ := Finset.exists_subset_card_eq (show 29 ≤ X.card by omega)
  have hsec (H : Submodule Binary V) (hH : dim H = 6) : (Y.filter (· ∈ H)).card ≤ 16 :=
    (Finset.card_le_card (Finset.filter_subset_filter _ hYX)).trans (h H hH)
  have hm := minWeight_eval hV Y (d := 13) hsec (by omega)
  obtain ⟨S, Z, g, hS, hZ, hg⟩ := step (k := 6) (dual_dim_seven hV) hm
  exact no_16_6_7 hS (by omega) hg

end BinaryFano
