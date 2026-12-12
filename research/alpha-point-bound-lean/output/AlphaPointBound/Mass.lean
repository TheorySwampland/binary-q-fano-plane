import AlphaPointBound.Marked

/-!
# A weighted count on centered β-flats

Counting the center once and each of the other marked points on its five
blocks once defines the mass of the line. A line occurs in exactly three
hyperplanes. The weighted and unweighted transfer formulas use the same
geometric identification.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {D : Finset (Submodule Binary V)} {X : Finset V} {H F : Submodule Binary V} {p : V}

noncomputable def mass (X : Finset V) (p : V) (l : Finset (Submodule Binary V)) :=
  1 + ∑ B ∈ l, marks X p B

noncomputable def onPencil (D : Finset (Submodule Binary V)) (X : Finset V)
    (p : V) (H : Submodule Binary V) := mass X p (pencil D p H)

def Spans (X : Finset V) (H : Submodule Binary V) : Prop :=
  Submodule.span Binary (slice X H : Set H) = ⊤

/-- On a spanning slice count every rich pencil. Otherwise retain both
tests used in the 29-point exclusion. -/
noncomputable def selected (D : Finset (Submodule Binary V)) (X : Finset V)
    (H : Submodule Binary V) :=
  X.filter fun p => p ∈ H ∧ Rich X p (pencil D p H) ∧
    (Spans X H ∨ Good X p (pencil D p H))

@[simp] theorem mem_selected :
    p ∈ selected D X H ↔ p ∈ X ∧ p ∈ H ∧ Rich X p (pencil D p H) ∧
      (Spans X H ∨ Good X p (pencil D p H)) := Finset.mem_filter

theorem centers_subset : centers D X H ⊆ selected D X H := by
  intro p hp
  obtain ⟨hx, hh, hg⟩ := mem_centers.mp hp
  exact mem_selected.mpr ⟨hx, hh, hg.1, .inr hg⟩

/-- Pull a sum on the plane back along the three hyperplanes over each flat. -/
theorem IsAlpha.weight_transfer (ha : IsAlpha D p) (hD : Design D)
    (P : Finset (Submodule Binary V) → Prop) [DecidablePred P]
    (f : Finset (Submodule Binary V) → ℕ) :
    ∑ H ∈ (hypers V).filter (fun H => p ∈ H ∧ P (pencil D p H)), f (pencil D p H) =
      (∑ l ∈ (planeLines D p).filter P, f l) * 3 := by
  let S := (flats D p).filter (fun F => P (inside D F))
  have hsub : S ⊆ flats D p := Finset.filter_subset _ _
  have he : S.biUnion (fun F => (hypers V).filter (F ≤ ·)) =
      (hypers V).filter (fun H => p ∈ H ∧ P (pencil D p H)) := by
    ext H
    constructor
    · intro h
      obtain ⟨F, hf, hh⟩ := Finset.mem_biUnion.mp h
      obtain ⟨hf, hP⟩ := Finset.mem_filter.mp hf
      obtain ⟨hh, hfh⟩ := Finset.mem_filter.mp hh
      have hb := mem_flats.mp hf
      rw [hb.star_eq hD (mem_hypers.mp hh) hfh] at hP
      exact Finset.mem_filter.mpr ⟨hh, hfh hb.2.2.1, hP⟩
    · intro h
      obtain ⟨hh, hph, hP⟩ := Finset.mem_filter.mp h
      obtain ⟨F, hf, hfh⟩ := ha.exists_beta hD (mem_hypers.mp hh) hph
      exact Finset.mem_biUnion.mpr ⟨F, Finset.mem_filter.mpr ⟨mem_flats.mpr hf,
        by rw [hf.star_eq hD (mem_hypers.mp hh) hfh]; exact hP⟩, Finset.mem_filter.mpr ⟨hh, hfh⟩⟩
  rw [← he, Finset.sum_biUnion (over_disjoint hD hsub), planeLines, Finset.filter_image,
    Finset.sum_image ((hD.flat_inj p).mono (Finset.coe_subset.mpr hsub)), Finset.sum_mul]
  apply Finset.sum_congr rfl
  intro F hf
  have hb := mem_flats.mp (hsub hf)
  have hi (H : Submodule Binary V) (hh : H ∈ (hypers V).filter (F ≤ ·)) :
      f (pencil D p H) = f (inside D F) := by
    obtain ⟨hh, hfh⟩ := Finset.mem_filter.mp hh
    exact congrArg f (hb.star_eq hD (mem_hypers.mp hh) hfh).symm
  rw [Finset.sum_congr rfl hi, Finset.sum_const, smul_eq_mul,
    card_hypers_over hD.finrank_eq F hb.1, Nat.mul_comm]

/-- Explicit set of marked points counted by a pencil. -/
noncomputable def markedPoints (D : Finset (Submodule Binary V)) (X : Finset V) (p : V)
    (H : Submodule Binary V) :=
  insert p ((pencil D p H).biUnion fun B => (X.erase p).filter (· ∈ B))

theorem Design.markedPoints_card (hD : Design D) (hX : X ⊆ alphas D) (hp : p ∈ X)
    (H : Submodule Binary V) : (markedPoints D X p H).card = onPencil D X p H := by
  have hdis : (pencil D p H : Set (Submodule Binary V)).PairwiseDisjoint
      (fun B => (X.erase p).filter (· ∈ B)) := by
    intro B hb C hc hne
    apply Finset.disjoint_left.mpr
    intro x hx hy
    obtain ⟨hB, hpB⟩ := mem_star.mp (Finset.mem_filter.mp hb).1
    obtain ⟨hC, hpC⟩ := mem_star.mp (Finset.mem_filter.mp hc).1
    obtain ⟨hx, hxB⟩ := Finset.mem_filter.mp hx
    obtain ⟨hxp, hx⟩ := Finset.mem_erase.mp hx
    exact hne (hD.unique hB hC (mem_alphas.mp (hX hp)).1 (mem_alphas.mp (hX hx)).1
      hxp hpB hpC hxB (Finset.mem_filter.mp hy).2)
  rw [markedPoints, Finset.card_insert_of_notMem (by simp), Finset.card_biUnion hdis, Nat.add_comm]
  rfl

omit [Fintype V] in
theorem markedPoints_subset (hp : p ∈ X) (hph : p ∈ H) :
    markedPoints D X p H ⊆ X.filter (· ∈ H) := by
  intro x hx
  rcases Finset.mem_insert.mp hx with rfl | hx
  · exact Finset.mem_filter.mpr ⟨hp, hph⟩
  obtain ⟨B, hb, hx⟩ := Finset.mem_biUnion.mp hx
  obtain ⟨hx, hxb⟩ := Finset.mem_filter.mp hx
  exact Finset.mem_filter.mpr ⟨(Finset.mem_erase.mp hx).2, (Finset.mem_filter.mp hb).2 hxb⟩

theorem Design.pencil_le (hD : Design D) (hX : X ⊆ alphas D) (hp : p ∈ X)
    (hph : p ∈ H) : onPencil D X p H ≤ (X.filter (· ∈ H)).card := by
  rw [← hD.markedPoints_card hX hp]
  exact Finset.card_le_card (markedPoints_subset hp hph)

end BinaryFano
