# Source and dependency record

## Section geometry

The ten files under [D5](D5/S3/Geometry/FiniteGeometry/BinaryHyperplaneSections/) are from [the Omega Institute, trureturing](https://github.com/the-omega-institute/trureturing/tree/a227424c6c10539c2a6825b32f70aba37ff6f2c2/D5/S3/Geometry/FiniteGeometry/BinaryHyperplaneSections), commit `a227424c6c10539c2a6825b32f70aba37ff6f2c2`, under [Apache 2.0](LICENSE.trureturing). The original module paths and headers are retained. Version and arithmetic depend only on the ten modules and Mathlib. The original and current public section statements were checked locally.

[SpanningFoci.lean](D5/S3/Geometry/FiniteGeometry/BinaryHyperplaneSections/SpanningFoci.lean) has one visibility patch. Seven definitions or lemmas were made public to allow direct reuse in the local star argument. No statement or proof changed. The original is archived with the unit inputs, and can also be fetched from the [pinned raw URL](https://raw.githubusercontent.com/the-omega-institute/trureturing/a227424c6c10539c2a6825b32f70aba37ff6f2c2/D5/S3/Geometry/FiniteGeometry/BinaryHyperplaneSections/SpanningFoci.lean). The remaining files are byte-for-byte upstream sources.

## Subspace design and spread

[PaperLib.lean](AlphaPointBound/PaperLib.lean) uses Google DeepMind [formal-papers](https://github.com/google-deepmind/formal-papers/tree/6fbdced1be1cb1154052f19f5ca64052e32dc819), commit `6fbdced1be1cb1154052f19f5ca64052e32dc819`, under [Apache 2.0](LICENSE.paperlib). The following excerpts have their original statements and proofs with a shorter import list and section scaffolding for Lean 4.35.0.

* [SubspaceDesign.lean](https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Combinatorics/BlockDesign/SubspaceDesign.lean#L94-L141), lines 94–112 and 125–141.
* [Spread.lean](https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/LinearAlgebra/Projectivization/Spread.lean#L86-L105), namespace and lines 89–97 and 102–105.

The geometric closure condition and all applications to the derived design are local. The general coding modules of PaperLib target Lean 4.36.0 and TauCeti. The binary code arguments here use finite columns on a message space and Mathlib directly. No TauCeti theorem or assumption enters this project.

## Toolchain

* [Lean 4.35.0](https://github.com/leanprover/lean4/tree/v4.35.0) revision `eb6cafb7290e8bd5f2937522d8d804f58f02bafc`, [license](https://github.com/leanprover/lean4/blob/v4.35.0/LICENSE).
* [Mathlib](https://github.com/leanprover-community/mathlib4/tree/56a005855ea17e0b0958f73ec801ae140b0a1679) revision `56a005855ea17e0b0958f73ec801ae140b0a1679`, [Apache 2.0](https://github.com/leanprover-community/mathlib4/blob/56a005855ea17e0b0958f73ec801ae140b0a1679/LICENSE). See [lake-manifest.json](lake-manifest.json) for exact transitive revisions. The Lake manifest follows trureturing with its unused omegamath dependency removed and the root package renamed.

The licenses linked here apply to their respective components. Publication of the local work is outside this task.
