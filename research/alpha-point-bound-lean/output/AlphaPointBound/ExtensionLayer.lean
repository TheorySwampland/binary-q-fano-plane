import AlphaPointBound.Extension

/-!
# Spanning another hyperplane through a five-space

Five cap points span the given four-space. In a nonspanning hyperplane
through it, a single additional point fixes a five-space containing all the
selected points in that hyperplane. If both alternatives to the distinguished
hyperplane fail to span, one can put their selected points together in a
six-space. Only one direction of the distinguished hyperplane then remains
to be counted.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {X : Finset V} {W F H A B : Submodule Binary V}

/-- In a nonspanning slice the direction of a selected point outside the given
four-space accounts for the whole slice. -/
private theorem layer_confined (hcap : Cap X) (hw : dim W = 4)
    (hl : 5 ≤ (X.filter (· ∈ W)).card) (ha : dim A = 6)
    (hwa : W ≤ A) (hns : ¬ Spans X A) {a : V}
    (hax : a ∈ X) (haa : a ∈ A) (haw : a ∉ W) :
    ∀ x ∈ X, x ∈ A → x ∈ W ⊔ pt a := by
  obtain ⟨T, _, ht, hin⟩ := small_span ha hns
  have hwt : W ≤ T := hcap.four_le hw hl (fun x hx hxw => hin x hx (hwa hxw))
  have hpt : W ⊔ pt a ≤ T := sup_le hwt (pt_le.mpr (hin a hax haa))
  have he : W ⊔ pt a = T := Submodule.eq_of_le_of_finrank_le hpt
    (show dim T ≤ dim (W ⊔ pt a) by rw [dim_snoc haw, hw]; exact ht)
  rw [he]
  exact hin

omit [Fintype V] in
/-- An upper bound on every hyperplane guarantees at least one selected
point outside a specified hyperplane. -/
private theorem layer_outside (hh : dim H = 6)
    (hmax : ∀ T : Submodule Binary V, dim T = 6 → (X.filter (· ∈ T)).card + 6 < X.card) :
    ∃ a ∈ X, a ∉ H := by
  by_contra! hall
  have h := hmax H hh
  rw [Finset.filter_true_of_mem hall] at h
  omega

/-- The remaining member of the pencil through `F`, after deleting two
specified hyperplanes. -/
private theorem layer_remaining (hV : Module.finrank Binary V = 7)
    (hf : dim F = 5) (hh : dim H = 6) (ha : dim A = 6)
    (hfh : F ≤ H) (hfa : F ≤ A) (hah : A ≠ H) :
    ∃ B : Submodule Binary V, dim B = 6 ∧ F ≤ B ∧ B ≠ H ∧ B ≠ A ∧
      ∀ x : V, x ∉ H → x ∉ A → x ∈ B := by
  let U := (hypers V).filter (F ≤ ·)
  have hc : U.card = 3 := card_hypers_over hV F hf
  have hu : H ∈ U := Finset.mem_filter.mpr ⟨mem_hypers.mpr hh, hfh⟩
  have hau : A ∈ U.erase H := Finset.mem_erase.mpr
    ⟨hah, Finset.mem_filter.mpr ⟨mem_hypers.mpr ha, hfa⟩⟩
  have hs : ((U.erase H).erase A).card = 1 := by
    rw [Finset.card_erase_of_mem hau, Finset.card_erase_of_mem hu, hc]
  obtain ⟨B, hb⟩ := Finset.card_eq_one.mp hs
  have hmem : B ∈ (U.erase H).erase A := hb.symm ▸ Finset.mem_singleton_self B
  obtain ⟨hba, hbu⟩ := Finset.mem_erase.mp hmem
  obtain ⟨hbh, hbu⟩ := Finset.mem_erase.mp hbu
  obtain ⟨hbd, hfb⟩ := Finset.mem_filter.mp hbu
  refine ⟨B, mem_hypers.mp hbd, hfb, hbh, hba, ?_⟩
  intro x hxh hxa
  have hxf : x ∉ F := fun h => hxh (hfh h)
  have hm : x ∈ F ⊔ pt x := pt_le.mp (show pt x ≤ F ⊔ pt x from le_sup_right)
  have hd : dim (F ⊔ pt x) = 6 := by rw [dim_snoc hxf, hf]
  have hu' : F ⊔ pt x ∈ (U.erase H).erase A := Finset.mem_erase.mpr
    ⟨fun e => hxa (e ▸ hm), Finset.mem_erase.mpr
      ⟨fun e => hxh (e ▸ hm), Finset.mem_filter.mpr ⟨mem_hypers.mpr hd, le_sup_left⟩⟩⟩
  rw [hb, Finset.mem_singleton] at hu'
  exact hu' ▸ hm

/-- Choose a representative for the second slice. If there is no selected
point outside the common five-space, any representative there will do. -/
private theorem layer_representative (hcap : Cap X) (hw : dim W = 4)
    (hl : 5 ≤ (X.filter (· ∈ W)).card) (hf : dim F = 5)
    (hb : dim B = 6) (hwf : W ≤ F) (hfb : F ≤ B) (hns : ¬ Spans X B) :
    ∃ b ∈ B, b ∉ F ∧ ∀ x ∈ X, x ∈ B → x ∉ F → x ∈ W ⊔ pt b := by
  by_cases hex : ∃ b ∈ X, b ∈ B ∧ b ∉ F
  · obtain ⟨b, hbx, hbb, hbf⟩ := hex
    have hb' := layer_confined hcap hw hl hb (hwf.trans hfb) hns hbx hbb
      (fun h => hbf (hwf h))
    exact ⟨b, hbb, hbf, fun x hx hxB _ => hb' x hx hxB⟩
  · have hne : ∃ b ∈ B, b ∉ F := by
      by_contra! hall
      have hd : dim B ≤ dim F := Submodule.finrank_mono (show B ≤ F from fun x hx => hall x hx)
      omega
    obtain ⟨b, hbb, hbf⟩ := hne
    exact ⟨b, hbb, hbf, fun x hx hxB hxf => (hex ⟨x, hx, hxB, hxf⟩).elim⟩

/-- At least one other hyperplane through `F` is spanned by its selected
points if every hyperplane misses more than six points and each of the other
two directions in `H / W` contributes at most six points. -/
theorem spanning_alternative (hV : Module.finrank Binary V = 7)
    (hcap : Cap X) (hw : dim W = 4) (hl : 5 ≤ (X.filter (· ∈ W)).card)
    (hf : dim F = 5) (hh : dim H = 6) (hwf : W ≤ F) (hfh : F ≤ H)
    (hmax : ∀ T : Submodule Binary V, dim T = 6 → (X.filter (· ∈ T)).card + 6 < X.card)
    (hdir : ∀ K : Submodule Binary V, dim K = 5 → W ≤ K → K ≤ H → K ≠ F →
      (X.filter (fun p => p ∈ K ∧ p ∉ W)).card ≤ 6) :
    ∃ Y : Submodule Binary V, dim Y = 6 ∧ F ≤ Y ∧ Y ≠ H ∧ Spans X Y := by
  by_contra hn
  have hns (Y : Submodule Binary V) (hy : dim Y = 6) (hfy : F ≤ Y) (hne : Y ≠ H) :
      ¬ Spans X Y := fun hs => hn ⟨Y, hy, hfy, hne, hs⟩
  -- A selected point outside H fixes the first alternative and its direction.
  obtain ⟨a, hax, hah⟩ := layer_outside hh hmax
  let A := F ⊔ pt a
  let P := W ⊔ pt a
  have haf : a ∉ F := fun h => hah (hfh h)
  have haw : a ∉ W := fun h => haf (hwf h)
  have hfa : F ≤ A := le_sup_left
  have hpa : P ≤ A := sup_le_sup_right hwf (pt a)
  have haa : a ∈ A := pt_le.mp (show pt a ≤ A from le_sup_right)
  have ha : dim A = 6 := (dim_snoc haf).trans (by rw [hf])
  have haH : A ≠ H := fun e => hah (e ▸ haa)
  have hxa := layer_confined hcap hw hl ha (hwf.trans hfa) (hns A ha hfa haH) hax haa haw
  -- Keep the other alternative even when it has no selected point outside F.
  obtain ⟨B, hb, hfb, hbh, hba, hrem⟩ := layer_remaining hV hf hh ha hfh hfa haH
  obtain ⟨b, hbb, hbf, hxb⟩ := layer_representative hcap hw hl hf hb hwf hfb (hns B hb hfb hbh)
  have hbn : b ∉ A := by
    intro h
    have ht : dim (F ⊔ pt b) = 6 := (dim_snoc hbf).trans (by rw [hf])
    have he : F ⊔ pt b = B := Submodule.eq_of_le_of_finrank_eq
      (sup_le hfb (pt_le.mpr hbb)) (ht.trans hb.symm)
    exact hba (he.symm.trans (Submodule.eq_of_le_of_finrank_eq
      (sup_le hfa (pt_le.mpr h)) (ht.trans ha.symm)))
  -- Joining both directions gives a hyperplane that misses the F / W direction.
  let Z := P ⊔ pt b
  have hpz : P ≤ Z := le_sup_left
  have hwz : W ≤ Z := le_sup_left.trans hpz
  have hbz : b ∈ Z := pt_le.mp (show pt b ≤ Z from le_sup_right)
  have hz : dim Z = 6 := by
    have hbp : b ∉ P := fun h => hbn (hpa h)
    rw [show Z = P ⊔ pt b from rfl, dim_snoc hbp, show P = W ⊔ pt a from rfl,
      dim_snoc haw, hw]
  have hnf : ¬ F ≤ Z := by
    intro hfz
    have haz : A ≤ Z := sup_le hfz (le_sup_right.trans hpz)
    have he : A = Z := Submodule.eq_of_le_of_finrank_eq haz (ha.trans hz.symm)
    exact hbn (he.symm ▸ hbz)
  have hmiss (x : V) (hx : x ∈ X) (hxz : x ∉ Z) : x ∈ H ∧ x ∉ F := by
    have hna : x ∉ A := fun h => hxz (hpz (hxa x hx h))
    have hnf' : x ∉ F := fun h => hna (hfa h)
    refine ⟨?_, hnf'⟩
    by_contra hxH
    have hqz : W ⊔ pt b ≤ Z := sup_le hwz le_sup_right
    exact hxz (hqz (hxb x hx (hrem x hxH hna) hnf'))
  -- A missed point supplies the third direction in H / W.
  let G := H ⊓ Z
  have hwg : W ≤ G := le_inf (hwf.trans hfh) hwz
  have hg : dim G = 5 := by
    have hd := dim_inf_hyperplane (B := H) (n := 6) hV hz (fun h => hnf (hfh.trans h))
    change dim G + 1 = dim H at hd
    omega
  have hfg : F ≠ G := fun e => hnf (e.le.trans inf_le_right)
  obtain ⟨c, hcx, hcz⟩ := layer_outside hz hmax
  obtain ⟨hch, hcf⟩ := hmiss c hcx hcz
  let K := W ⊔ pt c
  have hwk : W ≤ K := le_sup_left
  have hck : c ∈ K := pt_le.mp (show pt c ≤ K from le_sup_right)
  have hk : dim K = 5 := (dim_snoc (show c ∉ W from fun h => hcz (hwz h))).trans (by rw [hw])
  have hkh : K ≤ H := sup_le (hwf.trans hfh) (pt_le.mpr hch)
  have hkf : K ≠ F := fun e => hcf (e ▸ hck)
  have hkg : K ≠ G := fun e => hcz ((e.le.trans (show G ≤ Z from inf_le_right)) hck)
  have hcov := cover_six hw hh hf hg hk hwf hwg hwk hfh inf_le_left hkh hfg hkf.symm hkg.symm
  have hsub : X.filter (· ∉ Z) ⊆ X.filter (fun p => p ∈ K ∧ p ∉ W) := by
    intro x hx
    obtain ⟨hx, hxz⟩ := Finset.mem_filter.mp hx
    obtain ⟨hxh, hxf⟩ := hmiss x hx hxz
    refine Finset.mem_filter.mpr ⟨hx, ?_, fun h => hxz (hwz h)⟩
    have hxp : x ∈ points H := mem_points.mpr ⟨fun e => hxz (e.symm ▸ Z.zero_mem), hxh⟩
    rw [hcov, Finset.mem_union, Finset.mem_union] at hxp
    rcases hxp with (h | h) | h
    · exact (hxf (mem_points.mp h).2).elim
    · exact (hxz (mem_points.mp h).2.2).elim
    · exact (mem_points.mp h).2
  have hle := (Finset.card_le_card hsub).trans (hdir K hk hwk hkh hkf)
  have he := Finset.card_filter_add_card_filter_not (s := X) (· ∈ Z)
  have hgt := hmax Z hz
  omega

end BinaryFano
