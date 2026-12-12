import D5.S3.Geometry.FiniteGeometry.BinaryHyperplaneSections.SectionGeometry
import Mathlib.LinearAlgebra.Dual.Lemmas

/-!
# Binary point sets and residual lengths

The hypotheses on the hyperplane sections below refer to a *point set*. In the
application to a design they must be proved separately. In particular they are
not bounds on all the foci of an arbitrary abstract section.

We use the binary residual argument from the global alpha bound, working with
columns on a message space. Restriction to a complement of the chosen message
keeps the dimension count separate from the weight estimate. The columns may
repeat or vanish in a residual or parity extension.
-/

open Kurz42
open scoped Classical BigOperators

namespace BinaryFano
namespace Code

variable {ι A : Type*} [AddCommGroup A] [Module Binary A]

/-- Hamming weight on the active coordinates. -/
def weight (X : Finset ι) (f : ι → Module.Dual Binary A) (a : A) : ℕ :=
  (X.filter (fun i => f i a ≠ 0)).card

/-- A lower bound on the weight of every nonzero message. When positive,
it implies injectivity on the active coordinates. -/
def MinWeight (X : Finset ι) (f : ι → Module.Dual Binary A) (d : ℕ) : Prop :=
  ∀ a : A, a ≠ 0 → d ≤ weight X f a

theorem weight_le (X : Finset ι) (f : ι → Module.Dual Binary A) (a : A) :
    weight X f a ≤ X.card := Finset.card_filter_le _ _

theorem card_zero_add_weight (X : Finset ι) (f : ι → Module.Dual Binary A) (a : A) :
    (X.filter (fun i => f i a = 0)).card + weight X f a = X.card :=
  Finset.card_filter_add_card_filter_not (fun i => f i a = 0)

theorem bit (x : Binary) : x = 0 ∨ x = 1 := by
  revert x
  decide

theorem add_self (x : A) : x + x = 0 := by
  rw [← two_smul Binary, show (2 : Binary) = 0 by decide, zero_smul]

/-- Exactly one of the two messages has a nonzero bit on each deleted coordinate. -/
theorem residual_identity (X : Finset ι) (f : ι → Module.Dual Binary A) (a c : A) :
    weight X f a + weight X f (a + c) =
      weight X f c + 2 * weight (X.filter (fun i => f i c = 0)) f a := by
  unfold weight
  simp only [Finset.card_eq_sum_ones, Finset.sum_filter, Finset.mul_sum,
    ← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [map_add]
  rcases bit (f i a) with ha | ha <;> rcases bit (f i c) with hc | hc <;>
    rw [ha, hc] <;> decide

variable [FiniteDimensional Binary A]

/-- Keep the zero coordinates of a nonzero message and take a complementary
message space. The bound also makes sense when it is zero. -/
theorem residual {X : Finset ι} {f : ι → Module.Dual Binary A} {k d : ℕ}
    (hk : Module.finrank Binary A = k + 1) (h : MinWeight X f d) {c : A} (hc : c ≠ 0) :
    ∃ (S : Submodule Binary A) (Y : Finset ι) (g : ι → Module.Dual Binary S),
      dim S = k ∧ Y.card + weight X f c = X.card ∧
      MinWeight Y g (d - weight X f c / 2) := by
  obtain ⟨S, hS⟩ := (Submodule.span Binary {c}).exists_isCompl
  refine ⟨S, X.filter (fun i => f i c = 0), fun i => (f i).comp S.subtype, ?_,
    card_zero_add_weight X f c, ?_⟩
  · have hd := Submodule.finrank_add_eq_of_isCompl hS
    rw [finrank_span_singleton hc, hk] at hd
    unfold dim
    omega
  · intro a ha
    have ha0 : (a : A) ≠ 0 := fun he => ha (Subtype.ext he)
    have hac : (a : A) + c ≠ 0 := by
      intro he
      have hae : (a : A) = c := add_right_cancel (he.trans (add_self c).symm)
      have hmem : c ∈ S := hae ▸ a.property
      exact hc (Submodule.disjoint_def.mp hS.disjoint c (Submodule.subset_span (by simp)) hmem)
    have h₁ := h a ha0
    have h₂ := h _ hac
    have h₃ := residual_identity X f a c
    change d - weight X f c / 2 ≤ weight (X.filter (fun i => f i c = 0)) f a
    omega

/-- A message of minimum weight. -/
theorem exists_minimum (X : Finset ι) (f : ι → Module.Dual Binary A)
    (hk : 0 < Module.finrank Binary A) :
    ∃ a : A, a ≠ 0 ∧ MinWeight X f (weight X f a) := by
  let : Nontrivial A := Module.finrank_pos_iff.mp hk
  let : Finite A := Module.finite_of_finite Binary
  let : Fintype A := Fintype.ofFinite A
  obtain ⟨a, ha⟩ := exists_ne (0 : A)
  obtain ⟨c, hc, hm⟩ := (Finset.univ.erase (0 : A)).exists_min_image
    (weight X f) ⟨a, by simp [ha]⟩
  exact ⟨c, (Finset.mem_erase.mp hc).1, fun b hb => hm b (by simp [hb])⟩

/-- One step at a minimum message halves a lower bound, rounding upwards. -/
theorem step {X : Finset ι} {f : ι → Module.Dual Binary A} {k d : ℕ}
    (hk : Module.finrank Binary A = k + 1) (h : MinWeight X f d) :
    ∃ (S : Submodule Binary A) (Y : Finset ι) (g : ι → Module.Dual Binary S),
      dim S = k ∧ Y.card + d ≤ X.card ∧ MinWeight Y g ((d + 1) / 2) := by
  obtain ⟨c, hc, hm⟩ := exists_minimum X f (by omega)
  obtain ⟨S, Y, g, hS, hY, hg⟩ := residual hk hm hc
  have hd := h c hc
  refine ⟨S, Y, g, hS, by omega, fun a ha => le_trans ?_ (hg a ha)⟩
  omega

/-- Recursive form of the binary Griesmer sum. -/
def bound : ℕ → ℕ → ℕ
  | 0, _ => 0
  | k + 1, d => bound k ((d + 1) / 2) + d

theorem griesmer {X : Finset ι} {f : ι → Module.Dual Binary A} {k d : ℕ}
    (hk : Module.finrank Binary A = k) (h : MinWeight X f d) :
    bound k d ≤ X.card := by
  induction k generalizing A X d with
  | zero => exact Nat.zero_le _
  | succ k ih =>
    obtain ⟨S, Y, g, hS, hY, hg⟩ := step hk h
    exact le_trans (Nat.add_le_add_right (ih hS hg) d) hY

end Code

open Code

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]

/-- Evaluating all linear forms on the points exchanges a hyperplane upper
bound for a minimum weight lower bound. -/
theorem minWeight_eval (hV : Module.finrank Binary V = 7) (X : Finset V) {b d : ℕ}
    (h : ∀ H : Submodule Binary V, dim H = 6 → (X.filter (· ∈ H)).card ≤ b)
    (hd : d + b ≤ X.card) : MinWeight X (Module.Dual.eval Binary V) d := by
  intro a ha
  have hk : dim a.ker = 6 := by
    have he := Module.Dual.finrank_ker_add_one_of_ne_zero ha
    unfold dim
    omega
  have ha' := h a.ker hk
  have he := card_zero_add_weight X (Module.Dual.eval Binary V) a
  have he' : X.filter (· ∈ a.ker) =
      X.filter (fun i => Module.Dual.eval Binary V i a = 0) := by
    ext x
    rw [Finset.mem_filter, Finset.mem_filter, LinearMap.mem_ker, Module.Dual.eval_apply]
  rw [he'] at ha'
  omega

omit [Fintype V] in
theorem dual_dim_seven (hV : Module.finrank Binary V = 7) :
    Module.finrank Binary (Module.Dual Binary V) = 7 :=
  Subspace.dual_finrank_eq.trans hV

/-- Point-set bound for hyperplane intersection size at most 19.
The argument also works if the zero vector is allowed. -/
theorem card_le_35 (hV : Module.finrank Binary V = 7) (X : Finset V) (_h0 : 0 ∉ X)
    (h : ∀ H : Submodule Binary V, dim H = 6 → (X.filter (· ∈ H)).card ≤ 19) :
    X.card ≤ 35 := by
  by_contra! hn
  obtain ⟨Y, hYX, hY⟩ := Finset.exists_subset_card_eq (show 36 ≤ X.card by omega)
  have hsec (H : Submodule Binary V) (hH : dim H = 6) : (Y.filter (· ∈ H)).card ≤ 19 :=
    (Finset.card_le_card (Finset.filter_subset_filter _ hYX)).trans (h H hH)
  have hm := minWeight_eval hV Y (d := 17) hsec (by omega)
  have hg := griesmer (dual_dim_seven hV) hm
  rw [hY] at hg
  exact (by decide : ¬ bound 7 17 ≤ 36) hg

end BinaryFano
