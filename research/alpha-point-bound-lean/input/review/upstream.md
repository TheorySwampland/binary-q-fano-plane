# Upstream Lean audit

2026-12-12。对照 [50 道研究题](../STATUS.state.md) 与 [Atlas 题面][atlas]，**在 OpenAI 与 Google DeepMind 发布中，未找到与 #100、#111、#102、#61、#62 完全匹配的 Lean 证明**。两家之外，CH77 已有覆盖全题的 Lean 定理，MB-C、MB-D 共用公开反例。Wilf 的若干分支也已有证明。就新增数学而言，优先保留 #100 与 #111，详见[五题评估](solved-core.md)。

## Duplicate check

| 题目 | 可核对的结论 | 对选题的影响 |
| --- | --- | --- |
| CH77 | [AboveDiagonalAll.lean][ch] 的 `LeanCH.Results.ch_above_diagonal` 要求无自环、最小出度至少 $r$、$r(r-1)<n$。取 $r=7$，$42<77$，必有长度至多 $\lceil77/7\rceil=11$ 的有向圈。[Conjecture.lean][chdef] 用互异出邻点及首尾闭合的简单圈，主证明文件末的 `#guard_msgs` 检查标准三公理。 | 反例方向已被该定理排除。Lean `4.35.0`、[Mathlib `56a00585`][chdep]。未见全仓许可。该仓含 [OpenAI 的 Seymour 证明][seymour]，它单独只给出二阶邻域结论。DeepMind 的 [Hompe 特例][hompe] 另需独立数至多 6。 |
| MB-C、MB-D、#59 | [GapFamily.lean][gap] 的 `gap_families` 第一项给出 [比例谱族][gapdef]，隙比收敛到 $(1+\kappa)/12>1/12$。[PureAdmissible][pure] 的第一项正是 `TorusAdmissible`。 | 同一族排除两个猜想。#59 的下界已知，最优斜率仍需另证。公开工程为 Lean `4.35.0-rc3`、[Mathlib `c55e6e78`][mbdep]，原创部分为 [Apache-2.0][mblic]。 |
| Wilf | PaperLib 的 [TypeBound.lean][type] 覆盖 $e\le3$，[EliahouBound.lean][elia] 覆盖 $c\le3m$，已强于本机 $c\le2m$。[Wilf.lean][w2] 覆盖集中度至多 2，该论文[核验记录][wy]列三公理且零 `sorry`。另有[四生成元][w4]（Lean `4.36.0`、Mathlib `fc4f59e5`、Apache-2.0）与[每个固定嵌入维数只有有限个反例][wf]（Lean `4.35.0`、Mathlib `56a00585`、MIT）。 | 固定重数 $m$ 时 $e\le m$，后者也给定性有限性。显式搜索界和特殊族的严格余量仍须逐式比较。一般命题未由这些条目解决。[Formal Conjectures][wc] 的总命题与 $e\le3$ 均留有 `sorry`，实际证明另见左栏。 |
| 18 维等角线 58、59 | [外部 v2 手稿与证书][eq] 给出 $N(18)=57$，该仓此版本的文件树无 `.lean` 文件。另有 [Lean 界及构造][eql]，其所列有限维上界未含 18 维。 | 数学上已有更强结论。证书与 Lean 核验分开计。 |
| Turán | [七点旗代数证书][turan] （Lean `4.27.0`、Mathlib `a3a10db0`、Apache-2.0）给出一般上界 $14993367693127837/26880000000000000\approx0.557789$，[上游公理日志][tlog]另列 `Lean.ofReduceBool` 和 `Lean.trustCompiler`。 | 此界高于 $5/9$。PaperLib 另有[一般下界][tlo]。两者均未推出带权 tournament 模板的精确上界与等号条件。 |
| q-Fano | [SubspaceDesign.lean][qsub] 的 `Submodule.IsSubspaceDesign 2 7 3 1 B` 在二元域七维空间表达所需设计。 | 可复用题面。未查到该设计存在或不存在的 Lean 证明。 |
| #89、#13 | 本机 [A 的核验记录][ia]、[B 及非高斯边缘的核验记录][ib] 已有非零和非高斯的子列极限。B 已移植 [OpenAI 的外场协方差界][ising]，见[来源记录][origin]。[正则树阈值][tree]处理其他命题。 | 复用本机成果。换归一化、与 Atlas 定义对接及全律唯一性分别判断。 |

## Local replay

只列此前在独立临时目录中完成的兼容性检查。取 [PaperLib `6fbdced1`][paper] 的原样源码，按导入关系逐文件用 [Atlas 的 Lean `4.37.0-rc1`][lean] 和 [Mathlib `31ce06ea`][mathlib] 编译，随后在另一进程导入目标模块并对每条声明运行 `#print axioms`。下表前三行共 10 个源文件、5 条声明，每条仅依赖 `propext`、`Classical.choice`、`Quot.sound`。检查范围限于所列声明，未对这些题运行 Comparator。

| 目标 | 实测模块与声明 | 适用条件和缺口 |
| --- | --- | --- |
| #61 | [PerturbedSokhotski.lean][sok] 与同目录 `Basic`。`Complex.tendstoUniformlyOn_integral_div_perturbed_sokhotski`。 | 单变量扰动 Cauchy 积分的参数一致边值。要有共同紧支撑、统一 Lipschitz 控制、极限密度 $C^1$ 和虚部非退化等条件。仍缺双割线交点、阈值与弹性幺正性。 |
| #96 | [FermionicLocalBlock.lean][car] 与 `FermionicFock`。`CStarAlgebra.localBlockEmbed_range_eq_adjoin`、[`localBlockEmbed_comp_inclusion`][inc]。 | 有限区域的生成代数与嵌入相容性。[CARAlgebra.lean][car2] 另有准局域代数、偶子代数和迹，只核源码。仍缺一致截断、分次指标与电路判据。 |
| #98 | [XXXBetheAnsatz.lean][xxx]、`XXXSpinChain` 和 `QuantumInformation` 下的 `Defs`、`Basic`、`RobertsonSchrodinger`、`PauliGroup`。`XXXSpinChain.rtt_monodromy`、[`transferOp_apply_betheVector_of_betheEq`][bethe]。 | 有限链的 RTT 关系及满足避极等条件的 Bethe 向量作用公式。该等式本身不保证向量非零，也不推出 KPZ 长时标度极限。 |
| #100 | 编译 [BinaryTubing.lean][tube] 的依赖时，[OrderedForest.lean 第 1020 行][ord] 在本机版本出现类型不匹配，化简后留下空集等于单点集，目标为 `False`。 | 未通过该版本检查。即便修通，该库主要处理有序根树的二分管族。[对应论文][dyson]讨论 Dyson–Schwinger 方程。一般多重图的切边、删管、能量微分和外积消去仍需本题证明。 |

## Source comparison

以下按固定提交读声明或正文，均未在本机重跑。实现时先核对假设，避免把有相同术语的命题计作目标证明。

* **#111**　TNLean 的[同时相似定理][sim]可用于归一化后的约化核心。[`ofStarBlocked`][star] 还要求整族任意两项的乘积迹等式、规范相位不等价及相应生成代数的星封闭。题面只给一对输入，允许重复通道。仍要推导约化及四条 Perron 边界恒等式。该版为 Lean `4.37.0-rc2`、[Mathlib `0c200c9b`][tndep]，采用 [Apache-2.0][tnlic]。
* **#102、#61**　[LegendreBinomial.lean][binom] 的 `aeval_legendre_eq_sum_choose_mul_div` 代入 $x=1+2z$ 后，第 $n$ 项系数 $\binom jn\binom{j+n}n$ 与 #102 的阶乘式一致。[LegendreTriple.lean][triple] 有乘积展开及非负系数。仍须证明两质量可行性及与闭凸包的分离。
* **#62**　[AnalyticBorelTransform.lean][germ] 对应导数型 Borel 芽。[DirectionalBorel.lean][ray] 给扇区解析及统一指数界下的换角等式。若用后者的 `directionalBorelSum`，其积分带 $1/z$，应将系数移一位、乘回 $z$ 并补常数项。前者使用的 [laplaceTransformDir][lap] 已按导数型归一。各扇区延拓、级数绝对收敛和 Bethe 能量等式仍需证明。OpenAI 的 [O(n) 衰减定理][on]讨论格点关联。
* **#18、#92、#101**　OpenAI [MonopoleWeitzenbock.lean][mono] 处理四维旋量，缺三维 Bogomolny 模空间及其 $L^2$ 度量。PaperLib 有[分次 Jacobi 等式][lie]，缺相应 ADE 上同调与指定作用。#101 仍缺同一流两端的测度、反项及极限定义。详见[受阻题评估](solved-blocked.md)。
* **#1、#28、#32**　OpenAI [`OAI.MinimalVertex.main`][voa] 已以强有理和幺正为前提，结论见[正式范围说明][scope]。DeepMind 另有[幺正全纯 VOA 的有理性][vhol]，两者都未证明有限群不动点的强有理性或字符整除。#28 另有 [Lean_VOA 长度二层][layer]，须核实实结构和符号约定。
* **#14、#21、#69、#70**　OpenAI [第 282 组][scale]给有额外假设的尺度到共形手稿。[第 270 组][bf]的正能量结论限于 $SU(2)$。[GroundEnergy.lean][ground] 的 `normal_fermion_ground_exact` 以形变玻色势为零为条件，刻画法向费米算子的基态。它不控制完整哈密顿算子的高秩激发态、谱聚点或低温能量系数。
* **#64、#98**　OpenAI 的 [Heisenberg 热力学极限][dyn] 处理开放盒。PaperLib 的 [Lieb–Robinson 界][lr] 处理开链。适配要核对相互作用、在位场和远端截断，详见[格点评估](partial-lattice.md)。
* **#66、#108**　[杨–米尔斯组接收记录][ym]区分原证明、作者说明和评估。[十月纯 YM][ymold] 和 [十一月含微扰匹配的 YM][ymnew] 均给出四维构造。`YangMills.jointExistence` 与 `YangMills.perturbativeMatching` 未证明质量隙。[`YM.Massive.interacting_six`][qcd] 是四维六味 $SU(3)$，[手征 $SU(5)$][chiral] 也在四维。它们不覆盖二维伴随 QCD 的弦张力。DeepMind [高斯反射正性等价定理][rp] 要求中心高斯和反射不变，#108 需从弱 CFT 公理推出一般高点正性。

## Provenance

* **OpenAI**　[2026-10-06 发布说明][release]与[首提交 `adc7f124`][first]。本次核对 `231fff3d` 的 [CONTENTS.md][contents]、[formalization.yaml][catalog]、Comparator 配置及解答入口。Lean `4.34.1`、[Mathlib `d13f23b7`][oai-mathlib]、[Lean 源码 Apache-2.0][oai-license]。`ComparatorChallenges` 内题面可含 `sorry`，须沿 `solution_module` 查证明。以 [VertexAlgebraNet.json][config] 为例，配置里的允许公理与实际重放通过是两种证据。
* **Google DeepMind**　[Formal Papers][paper] 的 Changelog 记 2026-12-05 首发、翌日补全分仓。2026-12-12 07:24 构建的[官方索引][manifest]列 24,807 项，按[全量题录][bulk]统计，其中 214 项标有至少一个 `megatheorem`。论文独立锁版本，如 [2103.16723 的清单][wlock] 锁 [PaperLib `73c76b4b`][tag]、TauCeti `d91980bd`、Mathlib `fc4f59e5` 和 Lean `4.36.0`。PaperLib [源码许可][pllicense]为 Apache-2.0。`megatheorem` 由私有公理支持，论文 `status.axioms` 是整篇并集，目标仍要逐声明审计。
* **其他 DeepMind 发布**　[AlphaProof Nexus 首提交][apn-first]为 2026-05-19，查阅版为 `0647711a`，Lean `4.27.0`、[Mathlib `a3a10db0`][apn-dep]。[量子计算主仓][quant-main]首提交为 2026-11-17，Lean `4.35.0`、[Mathlib `56a00585`][quant-dep]，具体算法证明在 [discoveries 分支][quant]。两仓软件均为 Apache-2.0。核对范围只含其公开结果。
* **规范场论归档**　组方于 2026-11-25 更新[公开索引][ym]，所列 10 月 27 日、11 月 4 日及 11 月 15 日都是接收日。四份 `LeanRef/` 原证明均锁 Lean `4.32.0`、[Mathlib `81a5d257`][ymdep]。纯 YM 两版有 Apache-2.0。另两份原包的 [QCD NOTICE][qn] 和 [SU(5) NOTICE][sn] 标识了所含第三方材料，未见覆盖新增代码的统一许可。
* **检索边界**　由 [research-task `04c8d54a`][tasks] 的 50 个 `Problem` 条目与 [Comparator `72201c4d`][atlas] 中对应 42 题的 `statement.md` 和 `source/*.md`，提取 176 个去版本、去重的现代 arXiv 编号。与 42 个论文分仓的 24,650 个 `arxiv/` 子目录及[全量题录][bulk]交叉比对，直接匹配 0 项。再按题名、模块、定理名和[参考库登记][ref]补查，包括 [AlphaProof Nexus][apn]、[LEAP][leap] 及[量子计算解答分支][quant]。论文改题、未编索引的源码、未公开项目和不同陈述下的等价结果都可能漏检。此记录只支持去重和复用判断，不据此认定首创。

[atlas]: https://github.com/ACACIA0047/research-atlas-comparator/blob/72201c4d1bb22ac9b06ba920b9ca0e5daf6e3c9b/PROBLEM.out.md
[tasks]: https://github.com/ACACIA0047/research-task/tree/04c8d54a0360cb69a1a367f75580c1c4d5343076/problem
[ref]: https://github.com/ACACIA0047/research-atlas-comparator/blob/72201c4d1bb22ac9b06ba920b9ca0e5daf6e3c9b/REPOSITORY.yaml
[lean]: https://github.com/ACACIA0047/research-atlas-comparator/blob/72201c4d1bb22ac9b06ba920b9ca0e5daf6e3c9b/lean/lean-toolchain
[mathlib]: https://github.com/ACACIA0047/research-atlas-comparator/blob/72201c4d1bb22ac9b06ba920b9ca0e5daf6e3c9b/lean/lake-manifest.json
[chdef]: https://github.com/brielms/caccetta-haggkvist-lean/blob/9245001778678f330b16aae5b7b6f226ec63ca70/LeanCH/BR/CH/Conjecture.lean#L11-L59
[chdep]: https://github.com/brielms/caccetta-haggkvist-lean/blob/9245001778678f330b16aae5b7b6f226ec63ca70/lake-manifest.json
[ch]: https://github.com/brielms/caccetta-haggkvist-lean/blob/9245001778678f330b16aae5b7b6f226ec63ca70/checkpoints/above_diagonal/AboveDiagonalAll.lean#L1208-L1232
[seymour]: https://github.com/brielms/caccetta-haggkvist-lean/blob/9245001778678f330b16aae5b7b6f226ec63ca70/checkpoints/shen_extension/vendor/seymour/README.md
[hompe]: https://github.com/google-deepmind/formal-papers-2019/blob/cf011601557318cf3ef9a23c3e7eb3cb358668ff/arxiv/1908.02902/Papers/arxiv_1908_02902/MainTheorems.lean#L555-L563
[gap]: https://github.com/ReikoAntoneva/modular-bootstrap-lean/blob/fc56a26e5bbc4053884acf061ef5f2cd7facce93/GapFamily/GapFamily.lean#L19-L20
[gapdef]: https://github.com/ReikoAntoneva/modular-bootstrap-lean/blob/fc56a26e5bbc4053884acf061ef5f2cd7facce93/GapFamily/GapFamilyContract.lean#L32-L43
[pure]: https://github.com/ReikoAntoneva/modular-bootstrap-lean/blob/fc56a26e5bbc4053884acf061ef5f2cd7facce93/GapFamily/Contract.lean#L56-L75
[mbdep]: https://github.com/ReikoAntoneva/modular-bootstrap-lean/blob/fc56a26e5bbc4053884acf061ef5f2cd7facce93/lake-manifest.json
[mblic]: https://github.com/ReikoAntoneva/modular-bootstrap-lean/blob/fc56a26e5bbc4053884acf061ef5f2cd7facce93/README.md#license
[type]: https://github.com/google-deepmind/formal-papers/blob/73c76b4ba5589d4214cc55baeacc7d3984d29c86/PaperLib/NumberTheory/NumericalSemigroup/Wilf/TypeBound.lean#L820
[elia]: https://github.com/google-deepmind/formal-papers/blob/73c76b4ba5589d4214cc55baeacc7d3984d29c86/PaperLib/NumberTheory/NumericalSemigroup/Wilf/EliahouBound.lean#L1235
[w2]: https://github.com/google-deepmind/formal-papers-2021/blob/44d59df0aa601f2129f6a1eab8d44caedfddbccc/arxiv/2103.16723/Papers/arxiv_2103_16723/Wilf.lean#L602-L609
[wy]: https://github.com/google-deepmind/formal-papers-2021/blob/44d59df0aa601f2129f6a1eab8d44caedfddbccc/arxiv/2103.16723/formalization.yaml#L46-L53
[wlock]: https://github.com/google-deepmind/formal-papers-2021/blob/44d59df0aa601f2129f6a1eab8d44caedfddbccc/arxiv/2103.16723/lake-manifest.json
[w4]: https://github.com/LckyLke/wilf-four/blob/6e65e89c714dbd759db54e09fc6afec1ddb94e4d/Wilf/WilfFourAll.lean#L66-L90
[wf]: https://github.com/truth-mines/wilf-asymptotic-density-gap/blob/aa7f5881edacdd676a4834eaec435edde710855a/WilfDensityGap/Main.lean#L609-L624
[wc]: https://github.com/google-deepmind/formal-conjectures/blob/9c07ad104a66d835e6318480010d5c17f940adec/FormalConjectures/Wikipedia/WilfNumericalSemigroupConjecture.lean
[eq]: https://github.com/Wideep886/Equiangular_Lines_Maxima/tree/5845a86e4a6768754a2e94a33b6ee571bdf658d1
[eql]: https://github.com/ramuza0113-sketch/equiangular-lines-lean4/tree/0cc238d6fd87a8ba43b5463e6f692db60680a099
[tlo]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Combinatorics/Hypergraph/CoveringSystemBounds.lean#L899-L943
[qsub]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Combinatorics/BlockDesign/SubspaceDesign.lean#L100-L103
[turan]: https://github.com/taeyool/tetrahedron-turan/blob/28b83b6f215cb886d2abdc89b33fdae3f17a7e3f/README.md
[tlog]: https://github.com/taeyool/tetrahedron-turan/blob/28b83b6f215cb886d2abdc89b33fdae3f17a7e3f/certificate/verification/lean-axioms.log
[origin]: https://github.com/ACACIA0047/ising-3d-scaling-limit-lean/blob/d683008e423d964a39887f5196f3e331b97a923c/research/nonzero-qft/output/vendor/openai-math/ORIGIN
[ia]: https://github.com/ACACIA0047/ising-3d-scaling-limit-lean/blob/d683008e423d964a39887f5196f3e331b97a923c/research/nonzero-qft/work/STATE.md
[ib]: https://github.com/ACACIA0047/ising-3d-scaling-limit-lean/blob/d683008e423d964a39887f5196f3e331b97a923c/research/nonzero-qft/work/NONGAUSSIAN.md
[ising]: https://github.com/openai/math/blob/231fff3d84657fd4e36282e32c099d048bbe6b68/lean/OAI/Probability/Ising/Main.lean#L50
[tree]: https://github.com/openai/math/blob/231fff3d84657fd4e36282e32c099d048bbe6b68/lean/OAI/Probability/FreeIsing/Main.lean#L21
[sok]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Analysis/Complex/HilbertTransform/PerturbedSokhotski.lean#L739-L778
[car]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Analysis/CStarAlgebra/FermionicLocalBlock.lean#L828
[inc]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Analysis/CStarAlgebra/FermionicLocalBlock.lean#L1235
[car2]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Analysis/CStarAlgebra/CARAlgebra.lean
[xxx]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Algebra/QuantumGroup/XXXBetheAnsatz.lean#L387
[bethe]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Algebra/QuantumGroup/XXXBetheAnsatz.lean#L892-L902
[tube]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Combinatorics/RecursiveTree/BinaryTubing.lean#L65-L79
[ord]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Combinatorics/RecursiveTree/OrderedForest.lean#L1020
[dyson]: https://github.com/google-deepmind/formal-papers-2024/tree/ddfd8d4fc6153b3db68d4d48a269a10cba85e6a3/arxiv/2408.15883
[sim]: https://github.com/LionSR/TNLean/blob/4be0153a42371d519310898e7af23385dd84d729/TNLean/MPS/FundamentalTheorem/Compression/NormalizedCompressionSimilarity.lean#L175-L193
[star]: https://github.com/LionSR/TNLean/blob/4be0153a42371d519310898e7af23385dd84d729/TNLean/MPS/FundamentalTheorem/Zipper/CompleteZipperFusionBlocked.lean#L320-L334
[tndep]: https://github.com/LionSR/TNLean/blob/4be0153a42371d519310898e7af23385dd84d729/lake-manifest.json
[tnlic]: https://github.com/LionSR/TNLean/blob/4be0153a42371d519310898e7af23385dd84d729/LICENSE
[binom]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Analysis/OrthogonalPolynomials/LegendreBinomial.lean#L106-L113
[triple]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Analysis/OrthogonalPolynomials/LegendreTriple.lean#L874
[lap]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Analysis/Asymptotics/GevreyBorel/BorelDisc.lean#L335-L340
[germ]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Analysis/Asymptotics/GevreyBorel/AnalyticBorelTransform.lean#L1090
[ray]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Analysis/Asymptotics/GevreyBorel/DirectionalBorel.lean#L577-L587
[dyn]: https://github.com/openai/math/blob/231fff3d84657fd4e36282e32c099d048bbe6b68/lean/OAI/MathematicalPhysics/Heisenberg/ThermodynamicDynamics.lean
[lr]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/LinearAlgebra/QuantumInformation/SpinChain/LiebRobinson.lean
[on]: https://github.com/openai/math/blob/231fff3d84657fd4e36282e32c099d048bbe6b68/lean/OAI/Probability/ClassicalON/Main.lean#L19
[mono]: https://github.com/openai/math/blob/231fff3d84657fd4e36282e32c099d048bbe6b68/lean/OAI/Yamabe/Dirac/MonopoleWeitzenbock.lean#L96
[lie]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Algebra/LieSuperalgebra/Basic.lean#L367
[voa]: https://github.com/openai/math/blob/231fff3d84657fd4e36282e32c099d048bbe6b68/lean/OAI/RepresentationTheory/VertexAlgebra/MinimalComparator.lean#L676-L686
[scope]: https://github.com/openai/math/blob/231fff3d84657fd4e36282e32c099d048bbe6b68/lean/docs/280.md
[vhol]: https://github.com/google-deepmind/formal-papers-2023/blob/07aeb63067d9f2b6e2e31b0f56f66747f4ec7bfc/arxiv/2303.12268/Papers/arxiv_2303_12268/Rationality.lean#L716-L724
[layer]: https://github.com/Fedor-Popov/Lean_VOA/blob/faedf8eb9e3fe275d3ac09e645aac694e496e965/VOA/Examples/VirasoroLengthTwoLayerPositive.lean
[scale]: https://github.com/openai/math/blob/231fff3d84657fd4e36282e32c099d048bbe6b68/CONTENTS.md#L7061-L7075
[bf]: https://github.com/openai/math/blob/231fff3d84657fd4e36282e32c099d048bbe6b68/CONTENTS.md#L6806-L6835
[ground]: https://github.com/openai/math/blob/231fff3d84657fd4e36282e32c099d048bbe6b68/lean/OAI/MathematicalPhysics/BFSS/GroundEnergy.lean#L213-L228
[ym]: https://github.com/yang-mills-group/submissions/blob/923ac56b962c3981c9068f0b47ef47eb6ae3e9d7/README.md
[ymold]: https://github.com/yang-mills-group/OpenAI-YM-20261028/blob/3456e5e75cf8d4cd558955a5c7638fba2d68f464/Solution.lean
[ymnew]: https://github.com/yang-mills-group/OpenAI-YM-20261104/blob/c1bb5a5566b2bad9d593980d470439f815895317/README.md
[ymdep]: https://github.com/yang-mills-group/OpenAI-YM-20261104/blob/c1bb5a5566b2bad9d593980d470439f815895317/lean/lake-manifest.json
[qcd]: https://github.com/yang-mills-group/OpenAI-QCD-20261104/blob/53f81cafe5cb9cd18cd0d5b49b8364cce50a0fe7/comparator/Solution.lean
[chiral]: https://github.com/yang-mills-group/OpenAI-chiral-20261115/blob/986dd35e0c0c930b90b0cd5886fb066ff7126be0/SU5ExactJointSolution.lean
[qn]: https://github.com/yang-mills-group/OpenAI-QCD-20261104/blob/53f81cafe5cb9cd18cd0d5b49b8364cce50a0fe7/NOTICE
[sn]: https://github.com/yang-mills-group/OpenAI-chiral-20261115/blob/986dd35e0c0c930b90b0cd5886fb066ff7126be0/notices/NOTICE.txt
[rp]: https://github.com/google-deepmind/formal-papers-2023/blob/07aeb63067d9f2b6e2e31b0f56f66747f4ec7bfc/arxiv/2308.01051/Papers/arxiv_2308_01051/GaussianReflectionPositivity.lean#L506-L510
[release]: https://openai.com/index/sharing-ai-progress-in-mathematics/
[first]: https://github.com/openai/math/commit/adc7f1241b42e322a6451854ab7e4b4c146bf78a
[contents]: https://github.com/openai/math/blob/231fff3d84657fd4e36282e32c099d048bbe6b68/CONTENTS.md
[catalog]: https://github.com/openai/math/blob/231fff3d84657fd4e36282e32c099d048bbe6b68/lean/formalization.yaml
[oai-mathlib]: https://github.com/openai/math/blob/231fff3d84657fd4e36282e32c099d048bbe6b68/lean/lake-manifest.json
[oai-license]: https://github.com/openai/math/blob/231fff3d84657fd4e36282e32c099d048bbe6b68/lean/LICENSE
[config]: https://github.com/openai/math/blob/231fff3d84657fd4e36282e32c099d048bbe6b68/lean/ComparatorChallenges/VertexAlgebraNet.json
[paper]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/README.md
[tag]: https://github.com/google-deepmind/formal-papers/tree/73c76b4ba5589d4214cc55baeacc7d3984d29c86
[pllicense]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/LICENSE
[manifest]: https://google-deepmind.github.io/formal-papers/data/manifest.json
[bulk]: https://google-deepmind.github.io/formal-papers/data/catalog/opensource.json
[apn-first]: https://github.com/google-deepmind/alphaproof-nexus-results/commit/42f344cfa9d57154f36e6b9bef1f71760a438c54
[apn-dep]: https://github.com/google-deepmind/alphaproof-nexus-results/blob/0647711a71183c1ea492ad60860776617ce1ea88/lake-manifest.json
[quant-main]: https://github.com/google-deepmind/formal-quantum-computation/commit/489edc7039aa4cdded53724b39ea90e33d2c88b4
[quant-dep]: https://github.com/google-deepmind/formal-quantum-computation/blob/a88de8ff65d78af564b2373088ca369dc95f6547/lake-manifest.json
[apn]: https://github.com/google-deepmind/alphaproof-nexus-results/tree/0647711a71183c1ea492ad60860776617ce1ea88
[leap]: https://github.com/google-deepmind/superhuman/blob/cec5818b73529a492d37c2cdc09e45d21dd368a0/leap/README.md
[quant]: https://github.com/google-deepmind/formal-quantum-computation/blob/a88de8ff65d78af564b2373088ca369dc95f6547/QuantumComputationDiscoveries/README.md
