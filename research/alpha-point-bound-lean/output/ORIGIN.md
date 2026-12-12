# Source and dependency record

## Section geometry

The ten files under [D5](D5/S3/Geometry/FiniteGeometry/BinaryHyperplaneSections/) are from [the Omega Institute, trureturing](https://github.com/the-omega-institute/trureturing/tree/a227424c6c10539c2a6825b32f70aba37ff6f2c2/D5/S3/Geometry/FiniteGeometry/BinaryHyperplaneSections), commit `a227424c6c10539c2a6825b32f70aba37ff6f2c2`, under [Apache 2.0](LICENSE.trureturing). The original module paths and headers are retained. Version and arithmetic depend only on the ten modules and Mathlib. The original and current public section statements were checked locally.

[SpanningFoci.lean](D5/S3/Geometry/FiniteGeometry/BinaryHyperplaneSections/SpanningFoci.lean) has one visibility patch. Nine definitions or lemmas were made public to allow direct reuse in the local star argument. No statement or proof changed. The original is archived with the unit inputs, and can also be fetched from the [pinned raw URL](https://raw.githubusercontent.com/the-omega-institute/trureturing/a227424c6c10539c2a6825b32f70aba37ff6f2c2/D5/S3/Geometry/FiniteGeometry/BinaryHyperplaneSections/SpanningFoci.lean). The remaining files are byte-for-byte upstream sources.

## Subspace design and spread

[PaperLib.lean](AlphaPointBound/PaperLib.lean) uses Google DeepMind [formal-papers](https://github.com/google-deepmind/formal-papers/tree/6fbdced1be1cb1154052f19f5ca64052e32dc819), commit `6fbdced1be1cb1154052f19f5ca64052e32dc819`, under [Apache 2.0](LICENSE.paperlib). The following excerpts have their original statements and proofs with a shorter import list and section scaffolding for Lean 4.35.0.

* [SubspaceDesign.lean](https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Combinatorics/BlockDesign/SubspaceDesign.lean#L94-L141), lines 94–112 and 125–141.
* [Spread.lean](https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/LinearAlgebra/Projectivization/Spread.lean#L86-L105), namespace and lines 89–97 and 102–105.

The geometric closure condition and all applications to the derived design are local. The general coding modules of PaperLib target Lean 4.36.0 and TauCeti. The binary code arguments here use finite columns on a message space and Mathlib directly. No TauCeti theorem or assumption enters this project.

## Toolchain

* [Lean 4.35.0](https://github.com/leanprover/lean4/tree/v4.35.0) revision `eb6cafb7290e8bd5f2937522d8d804f58f02bafc`, [license](https://github.com/leanprover/lean4/blob/v4.35.0/LICENSE).
* [Mathlib](https://github.com/leanprover-community/mathlib4/tree/56a005855ea17e0b0958f73ec801ae140b0a1679) revision `56a005855ea17e0b0958f73ec801ae140b0a1679`, [Apache 2.0](https://github.com/leanprover-community/mathlib4/blob/56a005855ea17e0b0958f73ec801ae140b0a1679/LICENSE). See [lake-manifest.json](lake-manifest.json) for exact transitive revisions. The Lake manifest follows trureturing with its unused omegamath dependency removed and the root package renamed.

The licenses linked here apply to their respective components. Publication of the local work is outside this task.

## Exact dependency checkout

Lake resolves the following source repositories. Each local Git revision matched the manifest. The seven packages sharing an [Apache 2.0 text](license/Dependency) have identical LICENSE files. The [Lean license](license/Lean) was copied from the installed toolchain. No binary dependency is bundled.

| Package | Commit | License |
| --- | --- | --- |
| mathlib | [`56a005855e`](https://github.com/leanprover-community/mathlib4/tree/56a005855ea17e0b0958f73ec801ae140b0a1679) | [Apache 2.0](license/Mathlib) |
| plausible | [`dfa4f38190`](https://github.com/leanprover-community/plausible/tree/dfa4f38190d07c37e315953e08b90fe2d95b3c24) | [Apache 2.0](license/Dependency) |
| LeanSearchClient | [`d6b4c7be5b`](https://github.com/leanprover-community/LeanSearchClient/tree/d6b4c7be5be75ec4917c873ac50c756dc1436372) | [Apache 2.0](license/Dependency) |
| importGraph | [`a41f0e9a4d`](https://github.com/leanprover-community/import-graph/tree/a41f0e9a4dea23188ea9cc1c41ac9f8bbafe0b93) | [Apache 2.0](license/Dependency) |
| proofwidgets | [`df72b022e5`](https://github.com/leanprover-community/ProofWidgets4/tree/df72b022e558978a1c50264cfc4d7fec86fa8e04) | [Apache 2.0](license/Dependency) |
| aesop | [`4a174c490d`](https://github.com/leanprover-community/aesop/tree/4a174c490d8707121c4a9290800489f105d85e07) | [Apache 2.0](license/Dependency) |
| Qq | [`dce0ad79c4`](https://github.com/leanprover-community/quote4/tree/dce0ad79c486cb1fb504af04f953c3466b0c6db8) | [Apache 2.0](license/Dependency) |
| batteries | [`66e469188f`](https://github.com/leanprover-community/batteries/tree/66e469188fe07963e5cf666c7d4433f45b8131c5) | [Apache 2.0](license/Dependency) |
| Cli | [`c24fe6078c`](https://github.com/leanprover/lean4-cli/tree/c24fe6078c630e89b489bffe59b3e20ac30d12c8) | [MIT](license/Cli) |

## Adaptation in the local proof

The four definitions made public in SpanningFoci are `FocalPolarity`, `zeroFoci`, `nonIsotropic` and `nonIsotropicThrough`. The lemmas are `exists_spanning_polarity`, `zero_foci_orthogonal`, `dim_span_zero_foci_le_three`, `even_nonIsotropicThrough` and `card_foci_in_nonIsotropic_le_one`. The latter names are still in `Kurz42.Section`.

The local [Star](AlphaPointBound/Star.lean) adapts the upstream transport of an alternating form and the argument that distinct foci give distinct rows. [CapSection15](AlphaPointBound/CapSection15.lean) uses the same source for the rank argument at size 16. These adaptations retain the attribution to trureturing under [Apache 2.0](LICENSE.trureturing). Definitions and short helper proofs in [PaperLib](AlphaPointBound/PaperLib.lean) retain the upstream [Google DeepMind license](LICENSE.paperlib). The additional proofs on the full design, binary evaluation codes, cap restrictions, marked incidences and quotient spreads are local to this project. The internal source archive and manuscript history are kept separately from this build directory.
