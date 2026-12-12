# Proof map · 证明映射

The paths in this table start at the root of the review bundle. The Lean package is in [lean/](lean/). Source paths in the first column below are relative to [lean/AlphaPointBound/](lean/AlphaPointBound/) unless noted. Unqualified declarations are in `BinaryFano`. For an independent formulation in coordinates, see [Statement.from_design](check/Statement.lean).

以下路径以匿名复现包顶层为起点。表中首列的文件名从 [lean/AlphaPointBound/](lean/AlphaPointBound/) 起算，另有说明者除外。未写命名空间的声明都在 `BinaryFano` 中。独立的坐标空间题面见 [Statement.from_design](check/Statement.lean)。

| Source · 源文件 | Mathematical role · 数学内容 | Main declaration · 主要声明 |
| --- | --- | --- |
| [PaperLib](lean/AlphaPointBound/PaperLib.lean) | Design and spread predicates · 设计与线分划谓词 | `Submodule.IsSubspaceDesign`, `Projectivization.IsSpread` |
| [Definition](lean/AlphaPointBound/Definition.lean), [Geometry](lean/AlphaPointBound/Geometry.lean) | Quotient and all quantifiers · 过点块取商与完整量词 | `derived`, `Geometric`, `IsAlpha`, `alphas`, `Design.owner`, `Design.derived_spread` |
| [Section](lean/AlphaPointBound/Section.lean), [Focus](lean/AlphaPointBound/Focus.lean) | From the design to a regular section and a local focus · 从设计推出截面正则性与局部焦点 | `Design.card_star`, `Design.card_star_in`, `Design.toSection`, `Design.card_inside`, `IsAlpha.beta`, `IsAlpha.focal` |
| [Hyperplane](lean/AlphaPointBound/Hyperplane.lean), [Beta](lean/AlphaPointBound/Beta.lean), [DerivedPlane](lean/AlphaPointBound/DerivedPlane.lean) | Incidences and the plane of order four · 超平面计数与四阶辅助平面 | `card_hypers_containing`, `IsAlpha.card_flats`, `IsAlpha.line_unique`, `IsAlpha.line_degree`, `IsAlpha.transfer` |
| [Quotient](lean/AlphaPointBound/Quotient.lean), [Projection](lean/AlphaPointBound/Projection.lean) | Block quotient and exterior-point test · 块商与外点共面判据 | `IsAlpha.rays_spread`, `rays_disjoint`, `ray_test` |
| [PG3Table](lean/AlphaPointBound/PG3Table.lean), [PG3Encoding](lean/AlphaPointBound/PG3Encoding.lean), [PG3](lean/AlphaPointBound/PG3.lean) | Completeness, common-line test, geometric conclusion · 枚举完备性、公共直线检验与几何结论 | `PG3.catalog_complete`, `PG3.Table.collide`, `PG3.triple`, `PG3.quartet` |
| [Cap](lean/AlphaPointBound/Cap.lean) | Spanning subsets of α-points are caps with at most three points per block · 张成点集的两个限制 | `Design.span_of_gt_21`, `Design.cap`, `Design.block_cap` |
| [Plane](lean/AlphaPointBound/Plane.lean), [Star](lean/AlphaPointBound/Star.lean), [Marked](lean/AlphaPointBound/Marked.lean), [Bound28](lean/AlphaPointBound/Bound28.lean) | Unweighted flag count · 不加权关联计数 | `Plane.six_good`, `Kurz42.Section.star_card_le_four`, `Design.many_sections`, `Design.centers_le_four`, `Design.no_29`, `binary_q_fano_28` |
| [Profile](lean/AlphaPointBound/Profile.lean), [Mass](lean/AlphaPointBound/Mass.lean), [StarWeight](lean/AlphaPointBound/StarWeight.lean), [WeightUpper](lean/AlphaPointBound/WeightUpper.lean) | Selected flags and their total weight · 关联筛选与权的上界 | `Design.cap_slice_le_19`, `Design.small_slice`, `selected`, `Kurz42.Section.star_weight`, `Design.weight_total` |
| [Plane](lean/AlphaPointBound/Plane.lean), [Bound27](lean/AlphaPointBound/Bound27.lean) | The 28-point contradiction · 排除 28 点 | `Plane.weight_good_of_one`, `Design.credit_28`, `Design.no_28`, `binary_q_fano_27` |
| [Extension](lean/AlphaPointBound/Extension.lean), [Compatibility](lean/AlphaPointBound/Compatibility.lean), [RayTransfer](lean/AlphaPointBound/RayTransfer.lean) | Spanning extensions and the second coplanarity test · 张成延伸与第二个共面见证 | `Design.spanning_over`, `Design.spanning_other`, `Design.equal_rows`, `Design.second_pair` |
| [PG3HeavyGeometry](lean/AlphaPointBound/PG3HeavyGeometry.lean), [PG3Heavy](lean/AlphaPointBound/PG3Heavy.lean), [Fiber](lean/AlphaPointBound/Fiber.lean), [HeavyPair](lean/AlphaPointBound/HeavyPair.lean), [HeavyLine](lean/AlphaPointBound/HeavyLine.lean) | Uniqueness of a large quotient fiber · 大纤维的唯一性 | `PG3.Heavy.line_unique`, `PG3.heavy_unique`, `Cap.fiber_pair`, `Design.unique_large_fiber`, `Design.heavy_lines` |
| [Plane26Line](lean/AlphaPointBound/Plane26Line.lean), [Plane26](lean/AlphaPointBound/Plane26.lean), [Bound26](lean/AlphaPointBound/Bound26.lean) | The 27-point contradiction · 排除 27 点 | `Plane.charge_small`, `Plane.charge_six`, `Plane.charge_seven`, `Plane.charge_eight`, `Plane.weight_26`, `Design.credit_27`, `Design.no_27`, `binary_q_fano_26` |
| [CapSection](lean/AlphaPointBound/CapSection.lean), [CapSection16](lean/AlphaPointBound/CapSection16.lean) | Bounds on selected foci · 帽集与块限制下的焦点子集界 | `Kurz42.Section.cap_foci_le_18`, `Kurz42.Section.cap_foci_le_16`, `Design.cap_slice_le_18`, `Design.spanning_slice_le_16` |
| [CodeApplication](lean/AlphaPointBound/CodeApplication.lean) | The two geometric inputs supplied from the design · 补足设计上的码论前提 | `alpha_le_39`, `alpha_le_32_via_code`, `alpha_le_28_via_code` |
| [Maximum](lean/AlphaPointBound/Maximum.lean), [Code](lean/AlphaPointBound/Code.lean), [Bound35](lean/AlphaPointBound/Bound35.lean) | Independent route to 35 and complement convention · 35 的独立短证与补集约定 | `maximum_spans`, `Design.alpha_intersections`, `Code.griesmer`, `card_le_35`, `alpha_partition`, `binary_q_fano_35` |
| [Code32](lean/AlphaPointBound/Code32.lean), [Code28](lean/AlphaPointBound/Code28.lean) | Conditional point-set implications · 有截面假设的点集命题 | `card_le_32` requires every intersection ≤ 18. `card_le_28` requires every intersection ≤ 16. |

## Boundary of the formalization · 核验范围

The six-dimensional theorems are in [BinaryHyperplaneSections](lean/D5/S3/Geometry/FiniteGeometry/BinaryHyperplaneSections/). The namespace is `Kurz42.Section`. The data are three-dimensional blocks with pairwise intersection dimension at most one and exactly five blocks on each nonzero point. For the complete design these hypotheses are proved in `Design.toSection`. The number of blocks then follows by double counting.

六维截面库的声明位于 `Kurz42.Section`。截面数据要求块为三维空间，不同块交维至多为一，每个非零点恰在五个块中。完整设计通过 `Design.toSection` 推出这些条件。截面的块数可由关联计数求得。

* [FocalForms](lean/D5/S3/Geometry/FiniteGeometry/BinaryHyperplaneSections/FocalForms.lean) gives `exists_focal_form` on the focal span. 交替型首先定义在焦点张成空间上。
* [SpanningFoci](lean/D5/S3/Geometry/FiniteGeometry/BinaryHyperplaneSections/SpanningFoci.lean) gives `nonfocal_ge_44_of_spanning`, `even_nonIsotropicThrough` and `dim_span_zero_foci_le_three`. 焦点张成时至多 19 个焦点。后两个引理用于加权和不加权关联计数。
* [Bound42](lean/D5/S3/Geometry/FiniteGeometry/BinaryHyperplaneSections/Bound42.lean) proves `abstract_section_bound42`, at least 42 nonfocal points in any section. 一般截面至多 21 个焦点。这是证明所选 α 点张成全空间的输入。附录给出该截面定理的手证，最后改数重复的商点。
* The Lean table includes ordered disjoint pairs and uses `decide +kernel`. The paper and [spread.py](check/spread.py) remove order symmetry. The additional enumeration statistics and the separate 28-point example in the significance notes are independent arithmetic checks, not Lean hypotheses. 形式化以有序对完成内核检验，论文和独立脚本改用无序对。补充统计及重要性说明中的点集例子均未用作 Lean 前提。

The declarations in [AuditSection](lean/AuditSection.lean) distinguish a cap of foci from a cap of foci meeting each block in at most three points. The first condition gives the local bound 18 and the two together give 16. When the number of α-points is greater than 21, spanning is forced and the quotient argument supplies both properties. The other case is already small enough. Thus both design-level coding deductions are unconditional implications from the design predicate.

[AuditSection](lean/AuditSection.lean) 中，局部 18 界要求焦点子集为帽集，16 界还要求每块至多含其三点。若 α 点超过 21 个，则必张成全空间，商空间论证给出上述两项性质。另一分支已满足所需的总数界。因此设计上的两条码论推论均不另加几何假设。

The theorem `alpha_le_32` in [Bound28](lean/AlphaPointBound/Bound28.lean) follows from the direct geometric result. The smaller numbers in [AuditCode](lean/AuditCode.lean) are conditional statements about arbitrary point sets. Keeping the two roles separate avoids reading a bound on the global α-points as a bound on all local foci.

[Bound28](lean/AlphaPointBound/Bound28.lean) 中的 `alpha_le_32` 是直接几何结论的推论。[AuditCode](lean/AuditCode.lean) 的点集命题保留了各自的前提。全局 α 点集的截面与截面内的全部焦点是两个对象。

## Provenance · 来源

[ORIGIN.md](lean/ORIGIN.md) records the imported statements, licenses and exact revisions. The initial design and spread predicates come from Google DeepMind's PaperLib. The ten section files come from The Omega Institute's trureturing. The specific α predicate, conversion from a complete design, quotient tests, marked-plane arguments and global deductions are in the local modules. The classical Griesmer argument and the earlier section theorems are credited separately in the paper.

[来源记录](lean/ORIGIN.md) 标明了引入的声明、许可和精确版本。设计与普通线分划谓词取自 PaperLib，十个截面文件取自 trureturing。α 谓词、完整设计向抽象截面的转换、商空间检验、辅助平面的标记及全局推论在本项目模块中。本文单独注明经典 Griesmer 论证与已知截面定理的归属。
