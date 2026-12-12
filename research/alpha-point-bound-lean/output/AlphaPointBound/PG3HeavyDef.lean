import AlphaPointBound.PG3Def

/-!
# A pair of spread lines at a prescribed point

For a line K outside both spreads, `ThroughPair` asks that K and the
two spread lines on a specified point lie in a common plane. The condition
`HeavyPair` exhibits two distinct points of K with this property.
-/

namespace BinaryFano.PG3

open Kurz42

variable {W : Type*} [AddCommGroup W] [Module Binary W]

def ThroughPair (S T : Finset (Finset W)) (K : Finset W) (o : W) : Prop :=
  ∃ A ∈ S, o ∈ A ∧ ∃ B ∈ T, o ∈ B ∧ Coplanar K A B

def HeavyPair [DecidableEq W] (S T : Finset (Finset W)) (o : W) : Prop :=
  ∃ K : Finset W, IsLine K ∧ o ∈ K ∧ K ∉ S ∧ K ∉ T ∧
    ∃ u ∈ K, u ≠ o ∧ ThroughPair S T K o ∧ ThroughPair S T K u

end BinaryFano.PG3
