# 文献与归属核查

复核日期为 2026 年 12 月 12 日（UTC）。本文档供本地审阅，不随匿名稿分发。下列记录说明实际检查的范围。没有搜到相同全局结论，不能据此断言首创。

## 版本与结论

* `5550c1c6358df79313c970e14257865aad2c4615` 的 [Bound35](../../research/alpha-point-bound-lean/output/AlphaPointBound/Bound35.lean) 只要求完整子空间设计公理。取满足条件的 36 个点，最大截面张成，故所有截面交数至多 19。七维二元评价码的距离至少 17，Griesmer 和为 38。这个短证可以由已有数学组合出来。原来的[数学稿](../../research/binary-q-fano-plane/work/global-alpha-bound.md) 先算总数至多 38，再分三种长度。形式化改用任取 36 点。局部 19 在已有预印本中就有证明，稿件不认领该结果。
* 同一提交中的 [Code32](../../research/alpha-point-bound-lean/output/AlphaPointBound/Code32.lean) 和 [Code28](../../research/alpha-point-bound-lean/output/AlphaPointBound/Code28.lean) 是一般点集定理。它们分别要求任意六维超平面交数至多 18 和 16。码表中 [33 列、7 维](https://www.codetables.de/BKLC/BKLC.php?q=2&n=33&k=7) 和 [29 列、7 维](https://www.codetables.de/BKLC/BKLC.php?q=2&n=29&k=7) 的最大最小距离分别为 14 和 12，早已足以给出相应的点集推论。不能把已有代码表或本地证明当成设计的截面定理。
* `486f8e904944c28f6d72392b223039924c7e6607` 的 [Bound28](../../research/alpha-point-bound-lean/output/AlphaPointBound/Bound28.lean) 从同样的设计公理推出至多 28 个 α 点和至少 99 个非 α 点。[直接关联证明](../../research/alpha-point-bound-lean/work/INCIDENCE.md) 使用商空间共面判据及带标记的点与超平面关联，给出 522 和 508 的矛盾。它与[早期十六点路线](../../research/binary-q-fano-plane/work/alpha-sixteen-bound.md) 的结论数字一致，依赖不同。这里的 `alpha_le_32` 是 `alpha_le_28` 的弱化，和 `card_le_32` 不是同一声明。
* 本地以 Lean 4.35.0、单线程直接导入已有模块，独立重放 [Audit35](../../research/alpha-point-bound-lean/output/Audit35.lean)、[AuditCode](../../research/alpha-point-bound-lean/output/AuditCode.lean)、[Upstream](../../research/alpha-point-bound-lean/output/Upstream.lean) 和 [Audit28](../../research/alpha-point-bound-lean/output/Audit28.lean)，与 [verification](../../research/alpha-point-bound-lean/work/verification/) 中对应记录逐字比较。主定理的传递公理为 `propext`、`Classical.choice`、`Quot.sound`。另打印了 `Design.no_29` 的证明，核实它使用 `span_of_gt_21`、`cap`、`many_sections` 和 `centers_le_four`。未重新构建整库。

## 数学来源

| 来源 | 所核内容及边界 |
| --- | --- |
| [Heden 与 Sissokho](https://arxiv.org/abs/1101.5336)，[Kiermaier](https://doi.org/10.1007/s10623-022-01033-3) | 二元情形每个超平面有非 α 点。Kiermaier 第 2 节、引理 3.5 和 3.8 给出定义及从全局 α 点到局部焦点的推论。逐项比对过点块取商、线分划的全覆盖与两两不交、任意两条不同分划线之和内的覆盖条件。 |
| [Kurz，arXiv:2611.30333v1](https://arxiv.org/html/2611.30333v1) | 定理 6.10 的一般界为 41 个非焦点，焦点张成时为 44 个。引理 6.11 和推论 6.12 由前者得到全局 α 点至多 42。第 5 节已有焦点交替型与辛几何计数。 |
| [Codex 与 Filipp Zakharov 的网络稿及评语](https://isitsolved.com/journal/2611.00173/the-41-bound-for-alpha-points-is-not-sharp-every-binary) | 定理 1 和第 4 节报告至少 42 个非焦点及至多 39 个全局 α 点。网站标记未审，有读者指出平坦情形遗漏空分支并给出补法。该报告不是证明依赖。 |
| [dela Cruz 等，引理 3.1](https://arxiv.org/pdf/1912.09804#page=3)，[Griesmer](https://doi.org/10.1147/rd.45.0532) | 最大交超平面对应最小重量码字，因而支撑极小，交点张成该超平面。35 界的几何步骤有这个经典码论解释。 |
| [Etzion 与 Hooker](https://arxiv.org/abs/1704.07714) | 残余结构与构造程序。固定一个点后的分解不同于在实际块处同时比较几个中心的商空间分划。 |

## 开源材料

| 已检查的公开入口 | 检查结果 |
| --- | --- |
| The Omega Institute 的 [trureturing](https://github.com/the-omega-institute/trureturing/tree/a227424c6c10539c2a6825b32f70aba37ff6f2c2/D5/S3/Geometry/FiniteGeometry/BinaryHyperplaneSections) | [SpanningFoci](https://the-omega-institute.github.io/trureturing-mdbook/Blueprint/D5/S3/Geometry/FiniteGeometry/BinaryHyperplaneSections/SpanningFoci.html) 和 [Bound42](https://the-omega-institute.github.io/trureturing-mdbook/Blueprint/D5/S3/Geometry/FiniteGeometry/BinaryHyperplaneSections/Bound42.html) 分别验证张成时至少 44、一般时至少 42 个非焦点。检查了源代码，两个结论均量化六维抽象截面。在锁定版和检查时默认分支 `805cb53efdb89830c4c8da05fb24ea4c6c5f0551` 上逐文件重新比对十个原文件的 [SHA-256](../../research/alpha-point-bound-lean/input/trureturing/SHA256)，均一致。移植时仅调整其中一文件的可见性并标明修改。`5550c1c` 开放七项，`e880554` 开放九项。 |
| Google DeepMind 的 [Formal Papers](https://github.com/google-deepmind/formal-papers/tree/6fbdced1be1cb1154052f19f5ca64052e32dc819) | [设计](https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Combinatorics/BlockDesign/SubspaceDesign.lean)及[线分划](https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/LinearAlgebra/Projectivization/Spread.lean)原件与研究单元快照逐字相同。核过文献标注与移植段落。几何封闭性及其在派生设计中的证明在本地补入。另查 [2021](https://github.com/google-deepmind/formal-papers-2021/tree/44d59df0aa601f2129f6a1eab8d44caedfddbccc) 和 [2026](https://github.com/google-deepmind/formal-papers-2026/tree/704d409a167f1834d9c4b31e8c03bba27373ed83) 年度库中两篇 arXiv 编号的标准项目入口，未发现对应的 `formalization.yaml`。 |
| OpenAI 的 [math 题录](https://github.com/openai/math/blob/231fff3d84657fd4e36282e32c099d048bbe6b68/CONTENTS.md)、[Lean 清单](https://github.com/openai/math/blob/231fff3d84657fd4e36282e32c099d048bbe6b68/lean/formalization.yaml)及 [ten-proofs](https://github.com/openai/ten-proofs/blob/94bc0feb6a9ff12c7d31d6de640a725c9d43d2b6/ComparatorChallenges/B_BinaryCodes.lean) | 题录与清单未定位到同题结果。二元码挑战讨论渐近速率，未导入。网络稿署名按其网页记录，不归入 OpenAI 的代码库。 |
| Anthropic 的 [formal-math](https://github.com/anthropics/formal-math/tree/6bb031d7ecd6f25331359cd20e5d4333f389da9b) | 所列项目中未定位到该设计或该上界。 |
| [Hexagon](https://hexagonmath.org/search?q=Fano%20plane) | 以 `Fano plane` 检出两项，主题分别为观察者模型和组合设计的统计物理。另查 `q-Fano`、`q-Steiner`、`binary q-analog`、`alpha-points`、`binary hyperplane section` 和 `2611.30333`，未定位到相同证明。 |

检索还覆盖 arXiv、期刊网页、Bayreuth 的预印本和专业代码表。上述结果支持区分局部与全局、已知数学与可复用的形式化代码。它们不构成对所有存档、未公开论文或未索引声明的穷尽检验。

## 后续核验

* `28254560c7ce3c6a26a186044d584dd401ee2b78` 的 [Bound27](../../research/alpha-point-bound-lean/output/AlphaPointBound/Bound27.lean) 对选出的 28 点按中心和超平面分别加权，得 $4620>4544$。单独重放 [Audit27](../../research/alpha-point-bound-lean/output/Audit27.lean) 的 15 条公理检查，输出与该版记录一致。加权计数包括中心自身，未张成截面额外要求至少两个双点。
* `daf60d88a1f2552785dd2d0b057060c444c554d1` 的 [Bound26](../../research/alpha-point-bound-lean/output/AlphaPointBound/Bound26.lean) 加入第二次共面性与同一商点上原像的限制。单独重放 [Audit26](../../research/alpha-point-bound-lean/output/Audit26.lean) 的 18 条公理检查，与记录逐字一致。对 27 点得 $4455>4418$。[原推导](../../research/alpha-point-bound-lean/work/PROJECTION26.md) 的坐标分析由末段所记的两个共面见证和计数替代。论文用二部图六圈表达 [PG3Heavy](../../research/alpha-point-bound-lean/output/AlphaPointBound/PG3Heavy.lean) 的三条命中直线的唯一性。取三个五维空间的容斥恒等式，可直接得到所需张成延伸，省去形式化中先取外点的绕行。
* [四维独立检验](check/spread.py) 得到 56 个分划、840 对不交分划，按四个基点的方向和分出 728 组，组内 174 次比较全部通过。使用整条直线作线性张成计算也验证了全部 4200 个不交三元组及 7560 个不交四元组。说明中 28 点集取自[早期点集稿](../../research/binary-q-fano-plane/work/alpha-sixteen-bound.md)，127 个超平面的交数分布为 $0^1,12^{63},16^{63}$，未将其解释为一个设计。
* 补查 [Google DeepMind formal-conjectures](https://github.com/google-deepmind/formal-conjectures/blob/9c07ad104a66d835e6318480010d5c17f940adec/FormalConjectures/Wikipedia/SteinerSystem.lean) 的 `fano_plane`，它是普通七点 Steiner 系统。2026 年度库的递归列表会被截断，另读取完整 [arxiv 顶层索引](https://github.com/google-deepmind/formal-papers-2026/tree/704d409a167f1834d9c4b31e8c03bba27373ed83/arxiv)，4829 项中未列 2611.30333。OpenAI math 全库的递归列表也会被截断，另查同版本 `lean/OAI` 中 Combinatorics、Geometry、InformationTheory 三个未截断的路径清单。Anthropic 上述版本的路径清单未截断。这里核对的是题录、路径、直接相关的声明及相应原件，没有把路径检索当作审阅每个库的全部证明。
* `e880554052b89488ae44d03330b7f63a066b1e9d` 中 [CodeApplication](../../research/alpha-point-bound-lean/output/AlphaPointBound/CodeApplication.lean) 补上两条点集路线的设计前提。对大于 21 点的 α 子集，先由截面界得全局张成性，再由块商得到帽集和每块至多三点。两个局部定理分别作用于满足相应条件的焦点子集。九条公理检查的输出同 [section.log](../../research/alpha-point-bound-lean/work/verification/section.log) 逐字一致。`alpha_le_32_via_code` 和 `alpha_le_28_via_code` 的类型都只要求设计。这个版本共将上游九个声明改为公开可见。所附一般截面 21 界的证明使用上游九点交换论证，末段改数重复投影。它取代了早期稿件中仅够 26 点以上应用的弱估计。
* 另查 Nicolas Magaud 的 [Coq 论文](https://doi.org/10.4204/EPTCS.352.12)、[分划表](https://github.com/magaud/PG3q/blob/6396baef2732762c3061c2b72ba81050ec546136/pg32/pg32_spreads_packings.v)及 [is_spread_descr](https://github.com/magaud/PG3q/blob/6396baef2732762c3061c2b72ba81050ec546136/pg32/pg32_spreads.v#L580-L585)。按 [pg32.txt](https://github.com/magaud/PG3q/blob/6396baef2732762c3061c2b72ba81050ec546136/pg32/pg32.txt) 把点号加一转成四位二进制标号，35 条直线、56 个分划与独立枚举逐一相同。论文结语提到当时的 Coq 版本在保存完备性证明时遇到问题，现有源码列出带有序前提的声明。本工作未重编 Coq，也未导入其表或代码。已知列表与本工作对三、四组分划的共面性约束须分别归属。
* [van Tilborg，1981](https://doi.org/10.1016/0012-365X(81)90166-7) 为码表从长度 34 回到 33 的上界参考。本文对所需小参数排除另给残码和半径一球计数。
* `84e86d8e9e02ce768f70e8149e1d44a7c19c3a37` 的 [PG3.boundary](../../research/alpha-point-bound-lean/output/AlphaPointBound/PG3HeavyBoundary.lean) 及[审计记录](../../research/alpha-point-bound-lean/work/verification/boundary.log)要求三组两两无公共直线的线分划及一个三线不共面的点。结论是一项几何析取，单独不能推出更强的全局点数界。独立检验先按直线的线性张成计算，再按商方向代表计算。两种做法在每一组的每个允许点上完全一致。全部无序三元组分布为 840 和 3360，归一化有序三元组为 16 和 104。第二类中通过重复投影必要检验的七点恰构成一个平面。此处的精确分布由 [spread.py](check/spread.py) 核对，未声称所有数字均是 Lean 声明。
