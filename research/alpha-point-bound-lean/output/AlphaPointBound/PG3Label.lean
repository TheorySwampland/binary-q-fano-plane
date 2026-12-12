import AlphaPointBound.PG3Def

/-!
# Labelling a binary four-space from a spanning set

A spanning set contains a basis. Choose that basis as the four distinguished
labels 1, 2, 4, 8. Addition of labels is bitwise XOR.
-/

namespace BinaryFano.PG3

open Kurz42

variable {W : Type*} [AddCommGroup W] [Module Binary W]

/-- Coordinates read backwards, from a four-bit label to its vector. -/
structure Label (W : Type*) [AddCommGroup W] where
  vec : ℕ → W
  zero : vec 0 = 0
  add : ∀ i j, vec (i ^^^ j) = vec i + vec j
  inj : ∀ {i j}, i < 16 → j < 16 → vec i = vec j → i = j
  surj : ∀ x, ∃ i < 16, vec i = x

private def bits (i : ℕ) (k : Fin 4) : Binary :=
  if i.testBit k.val then 1 else 0

private theorem bits_xor (i j : ℕ) : bits (i ^^^ j) = bits i + bits j := by
  funext k
  change bits (i ^^^ j) k = bits i k + bits j k
  unfold bits
  rw [Nat.testBit_xor]
  cases i.testBit k.val <;> cases j.testBit k.val <;> decide

set_option maxRecDepth 4000 in
private theorem bits_injective : Function.Injective (fun i : Fin 16 => bits i) := by
  change ∀ i j : Fin 16, bits i = bits j → i = j
  decide +kernel

private theorem bits_surjective (x : Fin 4 → Binary) : ∃ i < 16, bits i = x := by
  have hs := ((Fintype.bijective_iff_injective_and_card (fun i : Fin 16 => bits i)).mpr
    ⟨bits_injective, by simp [ZMod.card]⟩).2
  obtain ⟨i, hi⟩ := hs x
  exact ⟨i, i.isLt, hi⟩

def Distinguished (i : ℕ) : Prop := i = 1 ∨ i = 2 ∨ i = 4 ∨ i = 8

theorem Distinguished.bound {i : ℕ} (hi : Distinguished i) : i < 16 ∧ i ≠ 0 := by
  unfold Distinguished at hi
  omega

omit [Module Binary W] in
theorem Label.ne_zero (f : Label W) {i : ℕ} (hi : i < 16) (hne : i ≠ 0) : f.vec i ≠ 0 :=
  fun h => hne (f.inj hi (by decide) (h.trans f.zero.symm))

theorem exists_label (hW : Module.finrank Binary W = 4) {X : Set W}
    (hX : Submodule.span Binary X = ⊤) :
    ∃ f : Label W, ∀ i, Distinguished i → f.vec i ∈ X := by
  classical
  let : FiniteDimensional Binary W := .of_finrank_pos (by omega)
  let : Finite W := Module.finite_of_finite Binary
  obtain ⟨Y, hYX, hY, hL⟩ := exists_linearIndependent Binary X
  let : Fintype Y := Fintype.ofFinite Y
  let B := Module.Basis.mk hL (by simp [hY, hX])
  let e : Y ≃ Fin 4 := Fintype.equivFinOfCardEq ((Module.finrank_eq_card_basis B).symm.trans hW)
  let b := B.reindex e
  have hb (i : Fin 4) : b i ∈ X := by
    change B.reindex e i ∈ X
    rw [Module.Basis.reindex_apply]
    exact hYX (by simp [B])
  refine ⟨⟨fun i => b.equivFun.symm (bits i), ?_, ?_, ?_, ?_⟩, ?_⟩
  · have hz : bits 0 = 0 := by funext k; simp [bits]
    rw [hz, map_zero]
  · intro i j
    rw [bits_xor, map_add]
  · intro i j hi hj hij
    exact congrArg Fin.val (bits_injective (a₁ := ⟨i, hi⟩) (a₂ := ⟨j, hj⟩)
      (b.equivFun.symm.injective hij))
  · intro x
    obtain ⟨i, hi, he⟩ := bits_surjective (b.equivFun x)
    exact ⟨i, hi, by rw [he, LinearEquiv.symm_apply_apply]⟩
  · intro i hi
    obtain ⟨k, hk⟩ : ∃ k : Fin 4, bits i = b.equivFun (b k) := by
      simp only [funext_iff, Module.Basis.equivFun_self]
      rcases hi with rfl | rfl | rfl | rfl <;> decide
    change b.equivFun.symm (bits i) ∈ X
    rw [hk, LinearEquiv.symm_apply_apply]
    exact hb k

end BinaryFano.PG3
