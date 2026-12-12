import D5.S3.Geometry.FiniteGeometry.BinaryHyperplaneSections.SymplecticSpreads

/-!
# Incidence conditions for three and four spreads of PG(3,2)

The lines of a binary projective space are the triples of nonzero vectors
used by `Kurz42.BinarySpread`. A plane has vector dimension three.
The two point conditions are stated separately so that the passage from a
design to the four-dimensional quotient can be checked independently.
-/

namespace BinaryFano.PG3

open Kurz42

variable {W : Type*} [AddCommGroup W] [Module Binary W] [DecidableEq W]

/-- Three lines lie in a common projective plane. -/
def Coplanar (A B C : Finset W) : Prop :=
  ∃ E : Submodule Binary W, dim E = 3 ∧
    (∀ a ∈ A, a ∈ E) ∧ (∀ b ∈ B, b ∈ E) ∧ ∀ c ∈ C, c ∈ E

/-- At each nonzero point in `X`, the three incident lines are coplanar. -/
def TripleCondition (S T U : Finset (Finset W)) (X : Set W) : Prop :=
  ∀ x ∈ X, x ≠ 0 → ∀ A ∈ S, x ∈ A → ∀ B ∈ T, x ∈ B → ∀ C ∈ U, x ∈ C →
    Coplanar A B C

/-- At each nonzero point in `X`, no three of the four incident lines are coplanar. -/
def QuartetCondition (S T U R : Finset (Finset W)) (X : Set W) : Prop :=
  ∀ x ∈ X, x ≠ 0 → ∀ A ∈ S, x ∈ A → ∀ B ∈ T, x ∈ B → ∀ C ∈ U, x ∈ C →
    ∀ D ∈ R, x ∈ D →
    ¬ Coplanar A B C ∧ ¬ Coplanar A B D ∧ ¬ Coplanar A C D ∧ ¬ Coplanar B C D

end BinaryFano.PG3
