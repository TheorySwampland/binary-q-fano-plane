import AlphaPointBound.Plane

/-!
# Charges for marked lines of an order-four plane

A line with at least four marked points is counted once. It is counted
two more times if two of its points are doubly marked.
-/

namespace BinaryFano.Plane

/-- Total charge for a line, with a unit for the center on each counted copy. -/
noncomputable def bill {P : Type*} (w : P → ℕ) (l : Finset P) : ℕ :=
  if 4 ≤ (l.filter fun p => 0 < w p).card then
    (if 2 ≤ (l.filter fun p => w p = 2).card then 3 else 1) * (1 + ∑ p ∈ l, w p)
  else 0

end BinaryFano.Plane
