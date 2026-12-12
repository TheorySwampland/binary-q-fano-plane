import AlphaPointBound.PG3Def

/-!
# Lines through a point of a binary four-space

Represent each line through x by a secondary point modulo ⟨x⟩. Three
distinct coplanar lines have direction sum zero in the quotient. Four
lines, no three coplanar, also have direction sum zero there.
-/

namespace BinaryFano.PG3

open Kurz42 Submodule

variable {W : Type*} [AddCommGroup W] [Module Binary W] [DecidableEq W]

/-- A line through x with a chosen secondary point a. -/
structure Incident (x a : W) (A : Finset W) : Prop where
  line : IsLine A
  first : x ∈ A
  second : a ∈ A
  ne : x ≠ a

variable {x a b c d : W} {A B C D : Finset W}

omit [Module Binary W] in
private theorem Incident.left_ne (h : Incident x a A) : x ≠ 0 :=
  fun he => h.line.zero_not_mem (he ▸ h.first)

omit [Module Binary W] in
private theorem Incident.right_ne (h : Incident x a A) : a ≠ 0 :=
  fun he => h.line.zero_not_mem (he ▸ h.second)

private theorem Incident.le {E : Submodule Binary W} (h : Incident x a A)
    (hx : x ∈ E) (ha : a ∈ E) : ∀ y ∈ A, y ∈ E := by
  rw [h.line.eq_triple h.first h.second h.ne]
  simp [hx, ha, E.add_mem hx ha]

private theorem Incident.outside (ha : Incident x a A) (hb : Incident x b B)
    (hne : A ≠ B) : b ∉ span Binary {x, a} := by
  intro hm
  obtain ⟨s, t, he⟩ := mem_span_pair.mp hm
  have hba : b ∈ A := by
    rw [← he]
    rcases binary_cases s with rfl | rfl <;> rcases binary_cases t with rfl | rfl <;>
      simp only [zero_smul, one_smul, zero_add, add_zero] at he ⊢
    · exact (hb.right_ne he.symm).elim
    · exact ha.second
    · exact ha.first
    · exact ha.line.add_mem ha.first ha.second ha.ne
  exact hne (ha.line.eq_of_two hb.line ha.first hba hb.first hb.second hb.ne)

private def plane (x a b : W) := span Binary (insert b ({x, a} : Set W))

variable [FiniteDimensional Binary W]

omit [DecidableEq W] in
private theorem rank_insert {Y : Set W} (hy : x ∉ span Binary Y) :
    dim (span Binary (insert x Y)) = dim (span Binary Y) + 1 := by
  have hx : x ≠ 0 := fun he => hy (he.symm ▸ (span Binary Y).zero_mem)
  have hlt : span Binary Y < span Binary (insert x Y) :=
    lt_of_le_of_ne (span_mono (Set.subset_insert _ _))
      (fun he => hy (he.symm ▸ subset_span (Set.mem_insert _ _)))
  have h₁ := Submodule.finrank_lt_finrank_of_lt hlt
  have h₂ := Submodule.finrank_sup_add_finrank_inf_eq (span Binary {x}) (span Binary Y)
  rw [finrank_span_singleton hx] at h₂
  rw [span_insert] at h₁ ⊢
  unfold dim
  omega

private theorem plane_dim (ha : Incident x a A) (hb : Incident x b B) (hne : A ≠ B) :
    dim (plane x a b) = 3 := by
  have hx : x ∉ span Binary {a} := by
    intro hm
    obtain ⟨s, he⟩ := mem_span_singleton.mp hm
    rcases binary_cases s with rfl | rfl
    · exact ha.left_ne (by simpa using he.symm)
    · exact ha.ne (by simpa using he.symm)
  rw [plane, rank_insert (ha.outside hb hne), rank_insert hx]
  unfold dim
  rw [finrank_span_singleton ha.right_ne]

private theorem mem_iff_coplanar (ha : Incident x a A) (hb : Incident x b B)
    (hc : Incident x c C) (hne : A ≠ B) :
    c ∈ plane x a b ↔ Coplanar A B C := by
  have hdim := plane_dim ha hb hne
  constructor
  · intro h
    have hx : x ∈ plane x a b := subset_span (by simp)
    exact ⟨plane x a b, hdim, ha.le hx (subset_span (by simp)),
      hb.le hx (subset_span (by simp)), hc.le hx h⟩
  · rintro ⟨E, hE, hA, hB, hC⟩
    have hle : plane x a b ≤ E := by
      apply span_le.mpr
      simp only [Set.insert_subset_iff, Set.singleton_subset_iff, SetLike.mem_coe]
      exact ⟨hB _ hb.second, hA _ ha.first, hA _ ha.second⟩
    have he := Submodule.eq_of_le_of_finrank_le hle (hE.trans hdim.symm).le
    exact he.symm ▸ hC _ hc.second

theorem triple_sum (ha : Incident x a A) (hb : Incident x b B) (hc : Incident x c C)
    (hab : A ≠ B) (hac : A ≠ C) (hbc : B ≠ C) (h : Coplanar A B C) :
    a + b = c ∨ a + b = c + x := by
  obtain ⟨s, y, hy, he⟩ := mem_span_insert.mp ((mem_iff_coplanar ha hb hc hab).mpr h)
  obtain rfl : s = 1 := (binary_cases s).resolve_left (by
    rintro rfl
    exact ha.outside hc hac (by simpa [he] using hy))
  obtain ⟨u, v, rfl⟩ := mem_span_pair.mp hy
  obtain rfl : v = 1 := (binary_cases v).resolve_left (by
    rintro rfl
    apply hb.outside hc hbc
    rw [he]
    exact mem_span_pair.mpr ⟨u, 1, by simp [add_comm]⟩)
  rcases binary_cases u with rfl | rfl
  · left
    simp [he, add_comm]
  · right
    simp only [he, one_smul]
    calc
      a + b = b + (x + x) + a := by rw [binary_add_self, add_zero, add_comm]
      _ = _ := by abel

theorem quartet_sum (hW : Module.finrank Binary W = 4)
    (ha : Incident x a A) (hb : Incident x b B) (hc : Incident x c C) (hd : Incident x d D)
    (hab : A ≠ B) (hac : A ≠ C) (hbc : B ≠ C)
    (h₁ : ¬ Coplanar A B C) (h₂ : ¬ Coplanar A B D)
    (h₃ : ¬ Coplanar A C D) (h₄ : ¬ Coplanar B C D) :
    a + b = c + d ∨ a + b = c + d + x := by
  have hc' := mt (mem_iff_coplanar ha hb hc hab).mp h₁
  have hd₁ := mt (mem_iff_coplanar ha hb hd hab).mp h₂
  have hd₂ := mt (mem_iff_coplanar ha hc hd hac).mp h₃
  have hd₃ := mt (mem_iff_coplanar hb hc hd hbc).mp h₄
  have htop : span Binary (insert c (insert b ({x, a} : Set W))) = ⊤ :=
    Submodule.eq_top_of_finrank_eq ((rank_insert hc').trans
      ((congrArg (· + 1) (plane_dim ha hb hab)).trans hW.symm))
  obtain ⟨s, y, hy, he⟩ := mem_span_insert.mp (htop.symm ▸ (mem_top : d ∈ (⊤ : Submodule Binary W)))
  obtain rfl : s = 1 := (binary_cases s).resolve_left (by
    rintro rfl
    exact hd₁ (by simpa [he, plane] using hy))
  obtain ⟨t, z, hz, rfl⟩ := mem_span_insert.mp hy
  obtain rfl : t = 1 := (binary_cases t).resolve_left (by
    rintro rfl
    apply hd₂
    exact mem_span_insert.mpr ⟨1, z, hz, by simp [he]⟩)
  obtain ⟨u, v, rfl⟩ := mem_span_pair.mp hz
  obtain rfl : v = 1 := (binary_cases v).resolve_left (by
    rintro rfl
    apply hd₃
    exact mem_span_insert.mpr ⟨1, u • x + 1 • b, mem_span_pair.mpr ⟨u, 1, rfl⟩,
      by simp [he, add_comm]⟩)
  rcases binary_cases u with rfl | rfl
  · left
    simp [he, ← add_assoc, binary_add_self, add_comm b a]
  · right
    simp only [he, one_smul]
    calc
      a + b = a + b + (c + c) + (x + x) := by simp [binary_add_self]
      _ = _ := by abel

end BinaryFano.PG3
