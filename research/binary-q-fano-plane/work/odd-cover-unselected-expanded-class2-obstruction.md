# Expanded class 2 obstruction

Status: certified. The independent complete residual-geometry review passed, including integer verification of the three-row Farkas certificate against all 1,828 original class 2 columns. The fixed class 2 seed, and all 64 configurations in its classified group orbit, admit neither a binary completion nor a fractional exact completion with nonnegative real block weights. Lacia and Root also independently read and checked the three saved incidence rows and the algebraic contradiction below.

## Bound model

The fixed seed is class index `2`, with representative variant tuple `(32, 59, 44, 57, 37, 55, 46)` in the expanded family. This certificate concerns its saved residual model, with one nonnegative variable per allowed completion block and one exact-cover equation per uncovered line.

| Artifact | SHA-256 |
| --- | --- |
| [Model source](odd-cover-unselected-expanded-residual.py) | `1d269e3a53cc0371c4532eca632bfac6ada5bf535bed25cd8e6c7942cdc66b95` |
| [Class 2 geometry](data/odd-cover-unselected-expanded-residual.class2.geometry.json) | `5fb85eb79b66d472a14203229505214b048b0068f67d7006fa800b3a8acd30de` |
| [Model summary](data/odd-cover-unselected-expanded-residual.json) | `1c9dcfed2c9f93746bbc3c25067460eec745fca888cf7e5c60950e62ed6f11b3` |
| [Actual execution record](data/odd-cover-unselected-expanded-residual.execution.json) | `bd73668c8fe26ce0e169e8f357b5e49dbb1703308dd814f0278b74cd9330c6e8` |
| [Independent geometry review result](data/odd-cover-unselected-expanded-residual-result-review.json) | `f3831068123d75ca9d92cc853dd943c30f992698ca2fd5e64bb373ca3eb9b2e7` |
| [Independent review execution record](data/odd-cover-unselected-expanded-residual-result-review.execution.json) | `3da8a59218d6b4a8adab6f4e764926954d170bdf427d6b7e4a98ddc4998057ad` |

The frozen class 2 geometry records `model_complete = true` and `independent_original_geometry_review_required = true`; the bound independent result now discharges that review requirement. All identifiers below are the identifiers stored in that geometry artifact. Point labels encode binary vectors, so addition is bitwise XOR.

The independent review's unique execution, tool chunk `0e6127`, exited normally with code zero and reported `PASS`, `complete = true`, `audit_complete = true`, and `within_budget = true`. Its actual footer records total process CPU 0.263369 seconds and peak RSS 47,415,296 bytes after writing and hashing the report. Both residual models together passed review of all 15,360 saved raw candidates and 3,696 original residual rows. For class 2 specifically, this covers 7,680 raw candidates, 1,848 residual rows, and the complete set of 1,828 allowed variables. The result binds the class 2 geometry hash above, reports `geometry_audit_complete = true`, and certifies `class2_fractional_infeasibility_certified = true`. Class 1 extendibility remains `null`.

## Original row

The three saved residual-line records are:

| Residual line ID | Nonzero point labels | Incident variable IDs |
| --- | --- | --- |
| `61` | `(9, 20, 29)` | `(277, 285, 312, 689, 721, 1271, 1348)` |
| `82` | `(9, 65, 72)` | `(285)` |
| `84` | `(9, 67, 74)` | `(312)` |

The two blocks forced by the degree-one rows have these saved original-coordinate records:

| Variable ID | Raw candidate ID | Original binary basis | Seven residual line IDs |
| --- | --- | --- | --- |
| `285` | `1634` | `(9, 20, 65)` | `(61, 82, 94, 658, 665, 1090, 1097)` |
| `312` | `1762` | `(9, 20, 67)` | `(61, 84, 96, 660, 667, 1092, 1099)` |

In particular, both blocks contain the line spanned by `9` and `20`, whose nonzero points are `(9, 20, 29)`. The two forcing lines are spanned by `(9, 65)` and `(9, 67)`, respectively. This agrees directly with the displayed bases and line records.

## Certificate

Write the complete residual exact-cover equations as \(A x=\mathbf 1\), with \(x\geq 0\). The three rows above state

\[
\begin{aligned}
R_{61}:\quad &x_{277}+x_{285}+x_{312}+x_{689}+x_{721}+x_{1271}+x_{1348}=1,\\
R_{82}:\quad &x_{285}=1,\\
R_{84}:\quad &x_{312}=1.
\end{aligned}
\]

Subtracting \(R_{82}\) and \(R_{84}\) from \(R_{61}\) gives

\[
x_{277}+x_{689}+x_{721}+x_{1271}+x_{1348}=-1,
\]

which is impossible for nonnegative real variables. Equivalently, let \(y_{61}=1\), \(y_{82}=y_{84}=-1\), and let every other row multiplier be zero. Then \(y^{\mathsf T}A\) has coefficient one exactly at variables `277`, `689`, `721`, `1271`, and `1348`, and coefficient zero elsewhere, while \(y^{\mathsf T}\mathbf 1=-1\). Thus \(y^{\mathsf T}A\geq 0\) and \(y^{\mathsf T}\mathbf 1<0\), giving a three-row Farkas certificate.

Consequently the saved residual system has no nonnegative real solution, and therefore has no binary exact-cover solution. This algebraic implication requires no solver, propagation program, or further enumeration. In addition to Root's separate read of the actual stored records, the completed independent geometry review verified the fixed row multipliers by integer accumulation over every one of the 1,828 original columns. It recovered exactly the five positive coefficients displayed above and right-hand side \(-1\), with `fixed_original_row_farkas_verified = true` and `fractional_infeasibility_certified = true` for class 2.

## Geometric scope

The completed independent review certifies the full allowed completion-block set and its original-coordinate incidence. The certificate therefore proves that this fixed class 2 seed admits no completion. It also excludes a fractional exact completion by nonnegative real block weights. No symmetry assumption is imposed on the completion blocks or their weights.

The [expanded-family classification](odd-cover-unselected-expanded-algebra.md), with its [independent result review](odd-cover-unselected-expanded-algebra-result-review.md), identifies 64 configurations in this class under the explicitly represented group \(G\). A linear transformation in \(G\) carrying one such seed to another also carries completion blocks, uncovered lines, and their nonnegative weights bijectively. Any completion of a seed in this class would therefore transport to a completion of the fixed representative, contradicting the certified three-row identity. The exclusion consequently transfers to all 64 configurations of class 2.

This certificate makes no conclusion about class 1, arbitrary odd covers, or the unrestricted binary \(q\)-Fano-plane existence problem.
