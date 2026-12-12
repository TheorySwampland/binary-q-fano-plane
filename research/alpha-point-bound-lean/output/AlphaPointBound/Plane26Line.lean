import AlphaPointBound.Plane26Def

/-!
# Line inequalities for 26 marks

Write `i, j, d` for the numbers of empty, singly and doubly marked points
on one line. The lemmas below are arithmetic inequalities on the 21 possible
triples with sum five. They are checked by kernel reduction on the two
independent counts. No classification of marked planes is used.
-/

namespace BinaryFano.Plane

/-- The contribution of one line as a function of its two marked classes. -/
def charge (j d : ℕ) : ℕ :=
  if 4 ≤ j + d then (if 2 ≤ d then 3 else 1) * (1 + j + 2 * d) else 0

private theorem on_line (F : ℕ → ℕ → ℕ → Prop)
    (h : ∀ i j : Fin 6, i.val + j.val ≤ 5 → F i.val j.val (5 - (i.val + j.val)))
    {i j d : ℕ} (he : i + j + d = 5) : F i j d := by
  rw [show d = 5 - (i + j) by omega]
  exact h ⟨i, by omega⟩ ⟨j, by omega⟩ (show i + j ≤ 5 by omega)

theorem charge_small {i j d : ℕ} (he : i + j + d = 5) :
    198 ≤ 6 * charge j d + 66 * i + 18 * j + 33 * (i * (i - 1)) + 7 * (j * (j - 1)) := by
  apply on_line (fun i j d =>
    198 ≤ 6 * charge j d + 66 * i + 18 * j + 33 * (i * (i - 1)) + 7 * (j * (j - 1))) _ he
  decide

theorem charge_six {i j d : ℕ} (he : i + j + d = 5) :
    94 + 5 * (i * (i - 1)) + 10 * (i * j) ≤
      2 * charge j d + 52 * i + 20 * j + 6 * (d * (if 10 ≤ 1 + j + 2 * d then 1 else 0)) := by
  apply on_line (fun i j d =>
    94 + 5 * (i * (i - 1)) + 10 * (i * j) ≤
      2 * charge j d + 52 * i + 20 * j + 6 * (d * (if 10 ≤ 1 + j + 2 * d then 1 else 0))) _ he
  decide

theorem charge_seven {i j d : ℕ} (he : i + j + d = 5) :
    j ≤ 2 → 24 + 12 * (if 3 ≤ i then 1 else 0) + 12 * (if 4 ≤ i then 1 else 0) +
      36 * (if i ≤ 1 then 1 else 0) ≤
      2 * charge j d + 12 * i + 3 * (j * (j - 1)) := by
  apply on_line (fun i j d => j ≤ 2 →
    24 + 12 * (if 3 ≤ i then 1 else 0) + 12 * (if 4 ≤ i then 1 else 0) +
      36 * (if i ≤ 1 then 1 else 0) ≤
      2 * charge j d + 12 * i + 3 * (j * (j - 1))) _ he
  decide

theorem charge_eight {i d : ℕ} (he : i + d = 5) :
    charge 0 d = 27 * (if i ≤ 1 then 1 else 0) + 6 * (if i = 0 then 1 else 0) := by
  rw [show d = 5 - i by omega]
  have : i ≤ 5 := by omega
  interval_cases i <;> decide

end BinaryFano.Plane
