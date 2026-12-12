import AlphaPointBound.PaperLib
import D5.S3.Geometry.FiniteGeometry.BinaryHyperplaneSections.FocalForms

/-!
# Binary q-Fano planes and α points

The members of the derived design are the images of the incident blocks
in the quotient by the point. The second condition in `Geometric` asks that
the spread restricted to each sum of two distinct members cover this sum.
Disjointness and the dimension of the members come from `IsSpread`.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V]

abbrev Design (D : Finset (Submodule Binary V)) :=
  Submodule.IsSubspaceDesign 2 7 3 1 D

abbrev pt (p : V) := Submodule.span Binary ({p} : Set V)

/-- The derived design at the projective point represented by `p ≠ 0`. -/
def derived (D : Finset (Submodule Binary V)) (p : V) :
    Set (Submodule Binary (V ⧸ pt p)) :=
  {L | ∃ B ∈ D, p ∈ B ∧ B.map (pt p).mkQ = L}

/-- A geometric (normal) line spread in the vector-space convention. -/
def Geometric (S : Set (Submodule Binary V)) : Prop :=
  Projectivization.IsSpread 2 S ∧
    ∀ L ∈ S, ∀ M ∈ S, L ≠ M →
      ∀ y : V, y ≠ 0 → y ∈ L ⊔ M → ∃ N ∈ S, N ≤ L ⊔ M ∧ y ∈ N

def IsAlpha (D : Finset (Submodule Binary V)) (p : V) : Prop :=
  p ≠ 0 ∧ Geometric (derived D p)

noncomputable def alphas [Fintype V] (D : Finset (Submodule Binary V)) : Finset V :=
  Finset.univ.filter (IsAlpha D)

@[simp] theorem mem_alphas [Fintype V] {D : Finset (Submodule Binary V)} {p : V} :
    p ∈ alphas D ↔ IsAlpha D p := by simp [alphas]

@[simp] theorem zero_notMem_alphas [Fintype V] (D : Finset (Submodule Binary V)) :
    (0 : V) ∉ alphas D := fun h => (mem_alphas.mp h).1 rfl

/-- The blocks on a point. -/
noncomputable def star (D : Finset (Submodule Binary V)) (p : V) :=
  D.filter (p ∈ ·)

/-- Blocks lying entirely inside the indicated subspace. -/
noncomputable def inside (D : Finset (Submodule Binary V)) (F : Submodule Binary V) :=
  D.filter (· ≤ F)

@[simp] theorem mem_star {D : Finset (Submodule Binary V)} {B : Submodule Binary V} {p : V} :
    B ∈ star D p ↔ B ∈ D ∧ p ∈ B := Finset.mem_filter

@[simp] theorem mem_inside {D : Finset (Submodule Binary V)} {B F : Submodule Binary V} :
    B ∈ inside D F ↔ B ∈ D ∧ B ≤ F := Finset.mem_filter

/-- A five-space whose internal blocks all have the given center. -/
def Beta (D : Finset (Submodule Binary V)) (p : V) (F : Submodule Binary V) : Prop :=
  dim F = 5 ∧ p ≠ 0 ∧ p ∈ F ∧ ∀ B ∈ inside D F, p ∈ B

end BinaryFano
