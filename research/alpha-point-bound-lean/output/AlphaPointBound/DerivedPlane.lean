import AlphaPointBound.Beta
import AlphaPointBound.Plane

/-!
# The plane of order four at an α point

The 21 incident blocks are its points. The five blocks in a β-flat with
the given center form a line. All parameters and the unique line axiom
are proved here from the design and the geometric spread condition.
-/

open Kurz42
open scoped Classical

namespace BinaryFano

variable {V : Type*} [AddCommGroup V] [Module Binary V] [Fintype V]
variable {D : Finset (Submodule Binary V)} {p : V} {B C F H : Submodule Binary V}

/-- A pencil of blocks in a six-space. -/
noncomputable def pencil (D : Finset (Submodule Binary V)) (p : V) (H : Submodule Binary V) :=
  (star D p).filter (· ≤ H)

/-- Lines of the derived plane, recorded by their sets of five blocks. -/
noncomputable def planeLines (D : Finset (Submodule Binary V)) (p : V) :=
  (flats D p).image (inside D)

theorem mem_planeLines {l : Finset (Submodule Binary V)} :
    l ∈ planeLines D p ↔ ∃ F, Beta D p F ∧ inside D F = l := by
  simp only [planeLines, Finset.mem_image, mem_flats]

theorem Design.flat_inj (hD : Design D) (p : V) :
    Set.InjOn (inside D) (flats D p : Set (Submodule Binary V)) :=
  fun _ hf _ he h => (mem_flats.mp hf).eq_of_inside (mem_flats.mp he) hD h

theorem IsAlpha.line_count (ha : IsAlpha D p) (hD : Design D) :
    (planeLines D p).card = 21 := by
  rw [planeLines, Finset.card_image_of_injOn (hD.flat_inj p), ha.card_flats hD]

theorem line_subset {l : Finset (Submodule Binary V)} (h : l ∈ planeLines D p) :
    l ⊆ star D p := by
  obtain ⟨_, hf, rfl⟩ := mem_planeLines.mp h
  exact hf.inside_star

theorem Design.line_size (hD : Design D) {l : Finset (Submodule Binary V)}
    (h : l ∈ planeLines D p) : l.card = 5 := by
  obtain ⟨_, hf, rfl⟩ := mem_planeLines.mp h
  exact hD.card_inside hf.1

theorem IsAlpha.line_unique (ha : IsAlpha D p) (hD : Design D)
    (hB : B ∈ star D p) (hC : C ∈ star D p) (hne : B ≠ C) :
    ∃! l, l ∈ planeLines D p ∧ B ∈ l ∧ C ∈ l := by
  have hf := ha.beta hD hB hC hne
  refine ⟨inside D (B ⊔ C), ⟨mem_planeLines.mpr ⟨_, hf, rfl⟩,
    mem_inside.mpr ⟨(mem_star.mp hB).1, le_sup_left⟩,
    mem_inside.mpr ⟨(mem_star.mp hC).1, le_sup_right⟩⟩, ?_⟩
  rintro l ⟨hl, hb, hc⟩
  obtain ⟨F, hF, rfl⟩ := mem_planeLines.mp hl
  rw [hF.join_eq hD hb hc hne]

/-- A star block lies in fifteen hyperplanes. The triples over β-flats
through it partition those fifteen hyperplanes. -/
theorem IsAlpha.line_degree (ha : IsAlpha D p) (hD : Design D)
    (hB : B ∈ star D p) : ((planeLines D p).filter (B ∈ ·)).card = 5 := by
  obtain ⟨hb, hpb⟩ := mem_star.mp hB
  let S := (flats D p).filter (B ≤ ·)
  have hsub : S ⊆ flats D p := Finset.filter_subset _ _
  have he : S.biUnion (fun F => (hypers V).filter (F ≤ ·)) = (hypers V).filter (B ≤ ·) := by
    ext H
    constructor
    · intro h
      obtain ⟨F, hf, hh⟩ := Finset.mem_biUnion.mp h
      obtain ⟨hh, hfh⟩ := Finset.mem_filter.mp hh
      exact Finset.mem_filter.mpr ⟨hh, (Finset.mem_filter.mp hf).2.trans hfh⟩
    · intro h
      obtain ⟨hh, hbh⟩ := Finset.mem_filter.mp h
      obtain ⟨F, hf, hfh⟩ := ha.exists_beta hD (mem_hypers.mp hh) (hbh hpb)
      have hbf : B ∈ inside D F := by
        rw [hf.star_eq hD (mem_hypers.mp hh) hfh]
        exact Finset.mem_filter.mpr ⟨hB, hbh⟩
      exact Finset.mem_biUnion.mpr ⟨F, Finset.mem_filter.mpr
        ⟨mem_flats.mpr hf, (mem_inside.mp hbf).2⟩, Finset.mem_filter.mpr ⟨hh, hfh⟩⟩
  have hc := congrArg Finset.card he
  rw [card_over hD hsub, card_hypers_containing hD.finrank_eq,
    show dim B = 3 from hD.finrank_block hb] at hc
  have hh : (planeLines D p).filter (B ∈ ·) = S.image (inside D) := by
    rw [planeLines, Finset.filter_image]
    congr 1
    exact Finset.filter_congr fun F _ => by simp [hb]
  rw [hh, Finset.card_image_of_injOn ((hD.flat_inj p).mono (Finset.coe_subset.mpr hsub))]
  omega

/-- Transfer a lower bound on lines satisfying a predicate to hyperplanes.
For a fixed center each line has three different extensions. -/
theorem IsAlpha.transfer (ha : IsAlpha D p) (hD : Design D)
    (P : Finset (Submodule Binary V) → Prop) [DecidablePred P] :
    ((hypers V).filter (fun H => p ∈ H ∧ P (pencil D p H))).card =
      ((planeLines D p).filter P).card * 3 := by
  let S := (flats D p).filter (fun F => P (inside D F))
  have hsub : S ⊆ flats D p := Finset.filter_subset _ _
  have he : S.biUnion (fun F => (hypers V).filter (F ≤ ·)) =
      (hypers V).filter (fun H => p ∈ H ∧ P (pencil D p H)) := by
    ext H
    constructor
    · intro h
      obtain ⟨F, hf, hh⟩ := Finset.mem_biUnion.mp h
      obtain ⟨hf, hP⟩ := Finset.mem_filter.mp hf
      obtain ⟨hh, hfh⟩ := Finset.mem_filter.mp hh
      have hb := mem_flats.mp hf
      rw [hb.star_eq hD (mem_hypers.mp hh) hfh] at hP
      exact Finset.mem_filter.mpr ⟨hh, hfh hb.2.2.1, hP⟩
    · intro h
      obtain ⟨hh, hph, hP⟩ := Finset.mem_filter.mp h
      obtain ⟨F, hf, hfh⟩ := ha.exists_beta hD (mem_hypers.mp hh) hph
      exact Finset.mem_biUnion.mpr ⟨F, Finset.mem_filter.mpr ⟨mem_flats.mpr hf,
        by rw [hf.star_eq hD (mem_hypers.mp hh) hfh]; exact hP⟩, Finset.mem_filter.mpr ⟨hh, hfh⟩⟩
  rw [← he, card_over hD hsub, planeLines, Finset.filter_image,
    Finset.card_image_of_injOn ((hD.flat_inj p).mono (Finset.coe_subset.mpr hsub))]

end BinaryFano
