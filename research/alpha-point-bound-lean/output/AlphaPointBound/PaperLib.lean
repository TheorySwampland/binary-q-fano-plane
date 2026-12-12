/-
Extracts from Google DeepMind PaperLib, Apache-2.0, revision 6fbdced1.
Local changes for Lean 4.35.0: keep the relevant definitions and projection
lemmas, using the imports below. See ORIGIN.md and LICENSE.paperlib.
-/
import Mathlib.LinearAlgebra.FiniteDimensional.Lemmas
import Mathlib.Data.Finset.Card

universe u v
open Finset
namespace Submodule
variable {F : Type u} {W : Type v} [DivisionRing F] [AddCommGroup W] [Module F W]

/-- A finite family `B : Finset (Submodule F W)` of subspaces of `W` is a `t`-`(v, k, l)`
*subspace design* (`Submodule.IsSubspaceDesign`) if `Module.finrank F W = v`, every block `K ∈ B`
has dimension `Module.finrank F K = k`, and every `t`-dimensional subspace `T : Submodule F W` is
contained in `l` blocks of `B`. -/
def IsSubspaceDesign (t v k l : ℕ) (B : Finset (Submodule F W)) : Prop :=
  Module.finrank F W = v ∧ (∀ K ∈ B, Module.finrank F K = k) ∧
    ∀ T : Submodule F W, Module.finrank F T = t →
      (by classical exact #(B.filter (T ≤ ·))) = l

/-- Definitional unfolding of `Submodule.IsSubspaceDesign` without requiring decidable subspace
inclusion. -/
lemma isSubspaceDesign_def (t v k l : ℕ) (B : Finset (Submodule F W)) :
    IsSubspaceDesign t v k l B ↔
      Module.finrank F W = v ∧ (∀ K ∈ B, Module.finrank F K = k) ∧
        ∀ T : Submodule F W, Module.finrank F T = t →
          (by classical exact #(B.filter (T ≤ ·))) = l := Iff.rfl

/-- In a `t`-`(v, k, l)` subspace design on `W`, the ambient space satisfies
`Module.finrank F W = v`. -/
lemma IsSubspaceDesign.finrank_eq {t v k l : ℕ} {B : Finset (Submodule F W)}
    (hB : IsSubspaceDesign t v k l B) : Module.finrank F W = v := hB.1

/-- Every block `K ∈ B` of a `t`-`(v, k, l)` subspace design has dimension `k`. -/
lemma IsSubspaceDesign.finrank_block {t v k l : ℕ} {B : Finset (Submodule F W)}
    (hB : IsSubspaceDesign t v k l B) {K : Submodule F W} (hK : K ∈ B) :
    Module.finrank F K = k := hB.2.1 K hK

/-- Every `t`-dimensional subspace `T ≤ W` is contained in `l` blocks of a `t`-`(v, k, l)`
subspace design. -/
lemma IsSubspaceDesign.card_filter_le_eq {t v k l : ℕ} {B : Finset (Submodule F W)}
    (hB : IsSubspaceDesign t v k l B) {T : Submodule F W} [inst : DecidablePred (T ≤ ·)]
    (hT : Module.finrank F T = t) : #(B.filter (T ≤ ·)) = l :=
  (congrArg Finset.card
    (@Finset.filter_congr_decidable _ B (T ≤ ·) inst (Classical.decPred _))).trans (hB.2.2 T hT)

end Submodule

namespace Projectivization

variable {F V W : Type*} [DivisionRing F] [AddCommGroup V] [Module F V]
  [AddCommGroup W] [Module F W]

/-- A *partial $(t - 1)$-spread* in a vector space $V$ over $F$ is a set $S$ of pairwise disjoint
$t$-dimensional $F$-subspaces of $V$. -/
def IsPartialSpread (t : ℕ) (S : Set (Submodule F V)) : Prop :=
  (∀ U ∈ S, Module.finrank F U = t) ∧ S.Pairwise Disjoint

/-- A *$(t - 1)$-spread* in $V$ is a partial $(t - 1)$-spread whose members cover every nonzero
vector of $V$. -/
def IsSpread (t : ℕ) (S : Set (Submodule F V)) : Prop :=
  IsPartialSpread t S ∧ ∀ v : V, v ≠ 0 → ∃ U ∈ S, v ∈ U

end Projectivization
