import AlphaPointBound.Geometry
import Mathlib.Data.SetLike.Fintype

/-!
# Hyperplanes of the binary seven-space

Each hyperplane has a unique nonzero normal functional over the binary field.
The hyperplanes containing a given subspace therefore correspond to the
nonzero vectors in its annihilator.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

/-- Six-spaces, used as hyperplanes when the ambient dimension is seven. -/
noncomputable def hypers (V : Type*) [AddCommGroup V] [Module Binary V] [Fintype V] :
    Finset (Submodule Binary V) :=
  Finset.univ.filter (fun H => dim H = 6)

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]

@[simp] theorem mem_hypers {H : Submodule Binary V} : H ∈ hypers V ↔ dim H = 6 := by
  simp [hypers]

/-- Counting hyperplanes through an arbitrary subspace by their normals. -/
theorem card_hypers_containing (hV : Module.finrank Binary V = 7) (F : Submodule Binary V) :
    ((hypers V).filter (F ≤ ·)).card = 2 ^ (7 - dim F) - 1 := by
  let : Fintype (Module.Dual Binary V) :=
    Fintype.ofInjective (fun f : Module.Dual Binary V => (f : V → Binary))
      (fun _ _ h => LinearMap.ext (congrFun h))
  have hk (f : Module.Dual Binary V) (hf : f ≠ 0) : dim f.ker = 6 := by
    have h : dim f.ker + 1 = Module.finrank Binary V :=
      Module.Dual.finrank_ker_add_one_of_ne_zero hf
    omega
  have hdim : dim F.dualAnnihilator = 7 - dim F := by
    have h : dim F + dim F.dualAnnihilator = Module.finrank Binary V :=
      Subspace.finrank_add_finrank_dualAnnihilator_eq F
    omega
  rw [← hdim, ← card_points]
  symm
  apply Finset.card_bij (fun f _ => LinearMap.ker f)
  · intro f hf
    obtain ⟨hne, hmem⟩ := mem_points.mp hf
    refine Finset.mem_filter.mpr ⟨mem_hypers.mpr (hk f hne), ?_⟩
    exact fun x hx => LinearMap.mem_ker.mpr ((Submodule.mem_dualAnnihilator f).mp hmem x hx)
  · intro f _ g _ he
    apply LinearMap.ext
    intro x
    apply binary_eq_of_zero_iff
    rw [← LinearMap.mem_ker, ← LinearMap.mem_ker, he]
  · intro H hH
    obtain ⟨hH, hFH⟩ := Finset.mem_filter.mp hH
    have hd := mem_hypers.mp hH
    have ht : H < ⊤ := by
      apply lt_of_le_of_ne le_top
      intro he
      have hd' : dim H = 7 := he.symm ▸ (finrank_top Binary V).trans hV
      omega
    obtain ⟨f, hf, hle⟩ := H.exists_le_ker_of_lt_top ht
    refine ⟨f, mem_points.mpr ⟨hf, (Submodule.mem_dualAnnihilator f).mpr ?_⟩, ?_⟩
    · exact fun x hx => LinearMap.mem_ker.mp (hle (hFH hx))
    · exact (Submodule.eq_of_le_of_finrank_eq hle (hd.trans (hk f hf).symm)).symm

theorem card_hypers (hV : Module.finrank Binary V = 7) : (hypers V).card = 127 := by
  have h := card_hypers_containing hV ⊥
  rw [Finset.filter_true_of_mem (fun _ _ => bot_le),
    show dim (⊥ : Submodule Binary V) = 0 from finrank_bot Binary V] at h
  exact h

theorem card_hypers_over (hV : Module.finrank Binary V = 7)
    (F : Submodule Binary V) (hF : dim F = 5) :
    ((hypers V).filter (F ≤ ·)).card = 3 := by
  rw [card_hypers_containing hV F, hF]
  decide

end BinaryFano
