import AlphaPointBound.Bound21

/-!
An audit at the level of the manuscript. No extra assumptions on a section,
an automorphism group or the number of selected points occur in the target.
The two counting predicates and both conditions on the derived spread are
written out here so that their quantifiers can be compared with the paper.
-/

open scoped Classical

namespace Statement

abbrev K := ZMod 2
abbrev V := Fin 7 → K
abbrev Family := Finset (Submodule K V)
abbrev P (p : V) := Submodule.span K ({p} : Set V)

def derived (D : Family) (p : V) : Set (Submodule K (V ⧸ P p)) :=
  {L | ∃ B ∈ D, p ∈ B ∧ B.map (P p).mkQ = L}

def alpha (D : Family) (p : V) : Prop :=
  let S := derived D p
  p ≠ 0 ∧
    (((∀ L ∈ S, Module.finrank K L = 2) ∧ S.Pairwise Disjoint) ∧
      (∀ y : V ⧸ P p, y ≠ 0 → ∃ L ∈ S, y ∈ L)) ∧
    ∀ L ∈ S, ∀ M ∈ S, L ≠ M →
      ∀ y : V ⧸ P p, y ≠ 0 → y ∈ L ⊔ M → ∃ R ∈ S, R ≤ L ⊔ M ∧ y ∈ R

theorem same_alpha (D : Family) (p : V) : alpha D p ↔ BinaryFano.IsAlpha D p := Iff.rfl

theorem from_design (D : Family)
    (ambient : Module.finrank K V = 7)
    (block : ∀ B ∈ D, Module.finrank K B = 3)
    (line : ∀ L : Submodule K V, Module.finrank K L = 2 → (D.filter (L ≤ ·)).card = 1) :
    (Finset.univ.filter (alpha D)).card ≤ 21 ∧
      106 ≤ (Finset.univ.filter (fun p : V => p ≠ 0 ∧ ¬alpha D p)).card := by
  have hD : Submodule.IsSubspaceDesign 2 7 3 1 D := ⟨ambient, block, line⟩
  have ha : Finset.univ.filter (alpha D) = BinaryFano.alphas D := by
    ext p
    simp [same_alpha]
  have hn : Finset.univ.filter (fun p : V => p ≠ 0 ∧ ¬alpha D p) = BinaryFano.nonAlphas D := by
    ext p
    simp [BinaryFano.nonAlphas, same_alpha]
  rw [ha, hn]
  exact BinaryFano.binary_q_fano_21 D hD

#print alpha
#check @from_design
#print axioms same_alpha
#print axioms from_design

end Statement
