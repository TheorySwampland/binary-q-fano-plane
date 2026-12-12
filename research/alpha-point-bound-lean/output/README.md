# Binary q-Fano planes and α points

This directory is a self-contained Lean source project. The small external geometry library is included. The other dependencies are pinned by [lean-toolchain](lean-toolchain) and [lake-manifest.json](lake-manifest.json). Their origin, licenses and the nine visibility changes in the geometry library are documented in [ORIGIN.md](ORIGIN.md).

## Statement

Every binary $q$-Fano plane has at most **21 α points** and at least **106 non-α points**. In namespace `BinaryFano` the coordinate theorem has the following type.

```lean
binary_q_fano_21 :
  ∀ (D : Finset (Submodule (ZMod 2) (Fin 7 → ZMod 2))),
    Submodule.IsSubspaceDesign 2 7 3 1 D →
      (alphas D).card ≤ 21 ∧ 106 ≤ (nonAlphas D).card
```

[Bound21](AlphaPointBound/Bound21.lean) also provides `binary_q_fano_21_explicit` with separate hypotheses for the three design axioms. Both declarations have the same axiom dependencies, `propext`, `Classical.choice` and `Quot.sound`. See [Audit21](Audit21.lean).

The coordinate space is `Fin 7 → ZMod 2`. An element of a finite block family `D` is a vector subspace. In the statement `Submodule.IsSubspaceDesign 2 7 3 1 D`, the ambient dimension is seven, each block has dimension three and every two-dimensional subspace lies in exactly one block. See [the definition](AlphaPointBound/PaperLib.lean). A projective point is its unique nonzero vector. [IsAlpha](AlphaPointBound/Definition.lean) uses the geometric spread in the quotient by this vector. A geometric spread partitions the nonzero points in the sum of every two of its members by members contained in that sum.

The [root module](AlphaPointBound.lean) includes the converse characterizations by joins of incident blocks and by focality in every hyperplane through a point. The proofs of the bounds use the implication from an α point to a local focus. The results are necessary conditions. They leave existence of the design open.

## Proof outline

The imported theorem `Kurz42.Section.nonfocal_ge_44_of_spanning` bounds the number of foci by 19 when the focal set spans a six-dimensional section. The general theorem `Kurz42.Section.abstract_section_bound42` gives 21 without that extra assumption. The local project constructs each section directly from the full design.

| Statement in namespace `BinaryFano` | Source and assumptions |
| --- | --- |
| `alpha_le_39` | [General section bound and binary Griesmer](AlphaPointBound/CodeApplication.lean), from the design |
| `alpha_le_35` | [Maximum section](AlphaPointBound/Maximum.lean) and [Griesmer](AlphaPointBound/Bound35.lean), from the design |
| `card_le_35`, `card_le_32`, `card_le_28` | [Point sets](AuditCode.lean) with hyperplane bounds 19, 18 and 16 respectively |
| `alpha_le_32_via_code`, `alpha_le_28_via_code` | [Derive the section inputs](AlphaPointBound/CodeApplication.lean) from the design, then apply the code bounds |
| `alpha_le_28`, `alpha_le_27`, `alpha_le_26` | [Marked incidences](AlphaPointBound/Bound28.lean), [weights](AlphaPointBound/Bound27.lean) and [quotient fibers](AlphaPointBound/Bound26.lean), from the design |
| `Design.six_outside`, `alpha_le_22` | [Projection through a block](AlphaPointBound/Bound22.lean) and [classification in the quotient](AlphaPointBound/PG3HeavyBoundary.lean) |
| `Design.spanning_slice_le_15`, `alpha_le_21` | [Parity and the third moment](AlphaPointBound/CapSection15.lean) and [the six-point complement](AlphaPointBound/Bound21.lean) |

The 16 and 15 estimates for a cap of foci require at most three selected points per block. Both conditions follow from the block quotients of an ambient spanning set of α points. In the nonspanning case the general upstream bound already suffices. No uniform 16 or 15 estimate for *all* foci of an arbitrary section is invoked. The two finite tests in [PG3Table](AlphaPointBound/PG3Table.lean) and [PG3HeavyDecision](AlphaPointBound/PG3HeavyDecision.lean) use kernel reduction. Their soundness and the coverage of the relevant spreads are proved in Lean.

## Clean checkout

Run from this directory in an independent workspace with elan and Git. The following commands describe recovery from source. Keep the manifest at its recorded revisions.

```sh
export LEAN_NUM_THREADS=1
elan toolchain install "$(cat lean-toolchain)"
lake exe cache get $(grep -rh '^import Mathlib\.' D5 AlphaPointBound | cut -d' ' -f2 | sort -u)
lake build AlphaPointBound
lake env lean -j1 Audit.lean
```

The cache command fetches the Mathlib modules imported here and their dependencies. The ordinary build may also compile missing dependencies. Each entry point such as [Audit35.lean](Audit35.lean), [AuditSection.lean](AuditSection.lean) or [Audit21.lean](Audit21.lean) can be checked separately with the last command, replacing the file name. [Upstream.lean](Upstream.lean) reports the upstream assumptions. [Audit.lean](Audit.lean) reports the definitions, complete types and axiom dependencies of the main results in a new Lean process.

## Shared Mathlib checkout

[Serial replay](script/replay.py) is an optional alternative for a matching prebuilt Mathlib checkout. Use Python 3.11 or later via uv. It needs the eight transitive Git checkouts in Mathlib's `.lake/packages` as well as their caches. Set `MATHLIB` to the absolute path of the Mathlib repository. Inspect the plan first, especially when the cache is partial.

```sh
uv run --no-project script/replay.py --mathlib "$MATHLIB" --plan
uv run --no-project script/replay.py --mathlib "$MATHLIB" --audit Audit.lean
uv run --no-project script/replay.py --mathlib "$MATHLIB" --import-only --audit AuditSection.lean
```

The helper verifies the checkout revisions and Lean commit. It writes the path overrides inside this project's ignored `.lake` directory. Missing Mathlib objects are compiled there in a local overlay. It compiles each local module separately using `lean -j1` in the search path obtained from Lake. Use `--target AlphaPointBound.Bound35` to restrict the build to a single branch, or `--import-only` to read existing objects. Incremental mode compares source and dependency modification times. For a clean replay, use a fresh copy of the source directory without `.lake`. After a complete build, the optional `--kernel` flag invokes the toolchain's `leanchecker` on just the two local libraries. It is a kernel replay, distinct from an external checker.

On a shared host the caller supplies any required queue prefix exactly once around each real command. No machine-specific path or lock is embedded in the project.
