import AlphaPointBound.PG3HeavyDef

/-!
# Point predicates in the four-dimensional quotient

A class with an external alpha point gives three noncoplanar lines. A pair
in that class can have difference equal to a sum of two or of three basis
vectors of the block. In the second case the projected owner is a line K,
and at two points of K no two spread lines are coplanar with K.
-/

namespace BinaryFano.PG3

open Kurz42

variable {W : Type*} [AddCommGroup W] [Module Binary W]

def OffPlane (S T U : Finset (Finset W)) (o : W) : Prop :=
  ∀ A ∈ S, o ∈ A → ∀ B ∈ T, o ∈ B → ∀ C ∈ U, o ∈ C → ¬ Coplanar A B C

def Apart (S T U : Finset (Finset W)) (K : Finset W) (o : W) : Prop :=
  ¬ ThroughPair S T K o ∧ ¬ ThroughPair S U K o ∧ ¬ ThroughPair T U K o

variable [DecidableEq W]

def ThreeTerm (S T U : Finset (Finset W)) (o : W) : Prop :=
  ∃ K : Finset W, IsLine K ∧ o ∈ K ∧
    ∃ u ∈ K, u ≠ o ∧ Apart S T U K o ∧ Apart S T U K u

def DoublePoint (S T U : Finset (Finset W)) (o : W) : Prop :=
  HeavyPair S T o ∨ HeavyPair S U o ∨ HeavyPair T U o ∨ ThreeTerm S T U o

/-- A plane of forbidden points or a plane containing every possible double
class with two further forbidden points outside. -/
def Boundary (S T U : Finset (Finset W)) : Prop :=
  (∃ E : Submodule Binary W, dim E = 3 ∧ ∀ x ∈ E, x ≠ 0 → ¬ OffPlane S T U x) ∨
    (∃ N : Submodule Binary W, dim N = 3 ∧
      (∀ x, x ≠ 0 → OffPlane S T U x → DoublePoint S T U x → x ∈ N) ∧
      ∃ a b, a ∉ N ∧ b ∉ N ∧ a ≠ b ∧ ¬ OffPlane S T U a ∧ ¬ OffPlane S T U b)

end BinaryFano.PG3
