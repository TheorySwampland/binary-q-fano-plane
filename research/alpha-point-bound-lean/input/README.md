# 原始输入与查重

## 数学问题

* [题面登记](review/status.toml) 取自 research-task 的 `04c8d54a0360cb69a1a367f75580c1c4d5343076`。存在性是背景问题。本单元交付其中关于 α 点数的必要条件。
* [原研究入口](source/ENTRY.md)、[研究摘要](source/output/result.md)、[原稿选集](source/work/) 和 [Kiermaier 的原始 arXiv 包](source/input/arxiv-2105.00365v1/source.tar.gz) 按 binary-q-fano-plane 的 `d67a84e7300e692f10dab7ce3e08039b87d81070` 保存。研究摘要及旧稿中的延伸链接可在[该固定版本](https://github.com/ACACIA0047/binary-q-fano-plane/tree/d67a84e7300e692f10dab7ce3e08039b87d81070/research/binary-q-fano-plane) 解析。旧入口中的会话指令只作原始记录。
* [Kiermaier, arXiv:2105.00365v1](https://arxiv.org/abs/2105.00365v1) 的 `fano_alpha_point.tex` 第 238 至 269 行定义派生设计、geometric spread 和 α 点。输入压缩包的 SHA-256 与[原记录](source/input/README.md)相符。[主文件](source/input/arxiv-2105.00365v1/source/fano_alpha_point.tex#L238)和[书目](source/input/arxiv-2105.00365v1/source/fano_alpha_point.bbl)按压缩包原样解出。原稿按原权利状态仅供本地复核，公开分发前需另行处理文献与私有稿件。
* research-discussion 的 `48635fc7a2c0ff234e3374008383b6339b62786a` 提供 [q-Fano 评估](review/partial-discrete.md#q-fano) 与 [上游核验清单](review/upstream.md)。其中行数和成本为预估。

## 范围

[Kurz 的预印本](https://arxiv.org/pdf/2611.30333v1) 在定理 6.10 的张成情形给出至少 44 个非焦点，即至多 19 个焦点。一般情形原界是至少 41 个非焦点。[Codex 与 Filipp Zakharov 的稿件](https://isitsolved.com/journal/2611.00173/the-41-bound-for-alpha-points-is-not-sharp-every-binary) 定理 1 将一般界改为至少 42 个非焦点，第四节据此给出完整设计至多 39 个 α 点。该页面标作未审稿，评语涉及平坦情形的一个遗漏分支。下述 Lean 库独立验证了抽象截面结论。本项目不以稿件或其脚本为公理。

本地 [35 界原稿](source/work/global-alpha-bound.md) 的最大截面引理允许直接应用张成分支。[张成 18 界](source/work/spanning-refinement.md) 和 [32 界](source/work/alpha-code-refinement.md) 分开处理几何和码论。[28 界原稿](source/work/alpha-sixteen-bound.md) 另需证明适当的 16 点截面界。原始手稿的结论一律以实际形式化情况为准。

## 依赖来源

* [trureturing](https://github.com/the-omega-institute/trureturing/tree/a227424c6c10539c2a6825b32f70aba37ff6f2c2/D5/S3/Geometry/FiniteGeometry/BinaryHyperplaneSections) 锁定 `a227424c6c10539c2a6825b32f70aba37ff6f2c2`。该目录最近的路径提交是 `809f3be3402a3048aaa4c06a9ce452db35401896`，2026-12-12 查询时默认分支全部十文件的 Git blob 与锁定提交一致。原始 [Apache-2.0](trureturing/LICENSE)、[构建设置](trureturing/lakefile.toml)、[清单](trureturing/lake-manifest.json) 和[文件摘要](trureturing/SHA256) 已保留。上游 [README 的许可说明](https://github.com/the-omega-institute/trureturing/blob/a227424c6c10539c2a6825b32f70aba37ff6f2c2/README.md#license-and-foundations) 区分 Lean 源码 Apache-2.0、文字 CC BY 4.0 和数据 CC0。十个模块只依赖 Mathlib 与彼此，无须 omegamath。
* [Google DeepMind PaperLib](https://github.com/google-deepmind/formal-papers/tree/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib) 锁定 `6fbdced1be1cb1154052f19f5ca64052e32dc819`，[Apache-2.0](paperlib/LICENSE)。[原始设计定义及基本引理](paperlib/SubspaceDesign.lean#L95-L142) 是本单元题面来源。其 [Lean 版本](paperlib/lean-toolchain) 为 4.36.0，[依赖](paperlib/lake-manifest.json) 包含 Mathlib `fc4f59e5` 和 TauCeti `d91980bd`。本机按 trureturing 的 Lean 4.35.0 和 Mathlib `56a00585` 进行最小移植。
* 同一 PaperLib 提交的 [LineSpread](https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/LinearAlgebra/Projectivization/LineSpread.lean) 处理一般 spread 及射影表示，尚需 geometric 条件。[PlotkinGriesmer](https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/InformationTheory/Coding/PlotkinGriesmer.lean#L795)、[ResidualGriesmer](https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/InformationTheory/Coding/ResidualGriesmer.lean#L457) 和 [SpherePacking](https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/InformationTheory/Coding/SpherePacking.lean#L490) 以 TauCeti 的码及距离为接口。残码界需原码每个非零字重量至少 $d$、所选字非零且 $(q-1)w<qd$，二元情形即 $w<2d$。这些条件本身不限制设计的截面。
* 核对本机 [OpenAI math](https://github.com/openai/math/tree/231fff3d84657fd4e36282e32c099d048bbe6b68) 路径和题录、GDM 各年份的公开路径索引及专业库。未找到直接给出这里的全局加强界的同题 Lean 声明。OpenAI ten-proofs 的 [BinaryCodes](https://github.com/openai/ten-proofs/blob/94bc0feb6a9ff12c7d31d6de640a725c9d43d2b6/ComparatorChallenges/B_BinaryCodes.lean) 是渐近速率题面。未导入该题或其它 Challenge。检索记录只用于复用判断，不构成首创声明。

[Spread.lean](paperlib/Spread.lean) 的向量空间部分也已最小移植。[移植说明与工具链](../output/ORIGIN.md) 标明各段位置和许可。原始 SpanningFoci 在 [trureturing/SpanningFoci.lean](trureturing/SpanningFoci.lean) 中逐字保留。
