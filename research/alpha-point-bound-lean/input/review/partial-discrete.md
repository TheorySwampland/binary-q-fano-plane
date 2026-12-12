# Discrete Problem

[STATUS.state.md](../STATUS.state.md)

2026-12-12。**优先评估 q-Fano 的全局 α 点上界 35。** 公开文献已有 [39 点上界][zak]。现成 Lean 局部定理加上本地的最大截面论证，可从完整设计公理推出更强的全局必要条件。若更看重短期交付，Turán 限定模板族的初等短证已有三个模块，[Razborov 的估计][fdf]也能推出其上界与等号。Wilf 可选六生成元的严格界。**CH77 已被外部 Lean 定理排除**，不建议继续在这个参数上寻找反例。

## Estimate

按 Owner 的换算，净增 1 万行 Lean 约占 codex4 周额度 1%。各格给剩余行数，包含跨库适配、主定理及边界核验，不含未修改的外部代码、无关草稿、搜索数据、人工复核和投稿写作。低端按能直接使用指定版本估算，高端计入重写接口或小引理。本次评估未编译，未实测额度。前三行均为独立的部分结果，末行是复核外部既有结果的可选工作。

| 顺位 | 验收命题 | 模块拆分 | 净增行数 | 周额度 |
| --- | --- | --- | ---: | ---: |
| 1 | q-Fano，任何完整设计至多 35 个 α 点 | 设计及截面 800–1,700，α 到焦点 500–1,200，最大截面 400–900，码界或逐维计数与整合 500–1,200 | 2,200–5,000 | 0.22–0.50% |
| 2 | Turán，正权支撑完全定向时密度至多 $5/9$，含充要等号 | 双大权重 250–550，合并各区间 150–350，等号 300–700，端点与核验 100–200 | 800–1,800 | 0.08–0.18% |
| 3 | Wilf，六生成元、导子为最小生成元之一、$m\ge23$、$q\ge6$ 的严格界 | 半群及删去一轴 700–1,600，边界质量与一阶矩 600–1,300，整数容量 300–600，导子代数与整合 400–900 | 2,000–4,400 | 0.20–0.44% |
| 排除 | CH77，直接应用外部定理，原题答案为否 | 实例化 10–30，若另接有限类型图和两种圈定义 100–300 | 原接口 10–30，另接时共 110–330 | 0.001–0.003%，另接时共 0.011–0.033% |

q-Fano 宜交熟悉 `Submodule`、子空间限制及有限双计数的实施者。Turán 可交原有实施者续作。Wilf 需要数值半群与有限和经验。四个一般猜想的完整解决仍缺数学证明或反例，不给完成成本。

## q-Fano

[status.toml][qreg] 以 [Kiermaier 的论文][kier] 为来源，未填写本地结论。[result.md][qres] 的“必要结构”记载了强于登记信息的局部结果。令 $V=\mathbb F_2^7$，设计 $\mathcal D$ 由三维子空间组成，每个二维子空间恰好属于一个块。点用非零向量表示。点 $p$ 为 α 点，指过它的块在 $V/\langle p\rangle$ 中给出 geometric line spread，即任两条派生线之和仍由其中的线分割。六维截面 $H$ 的焦点是某五维子空间内所有五个块的公共点。

### Novelty

| 来源 | 任意六维截面的焦点上界 | 焦点张成该截面时 | 完整设计的 α 点全局上界 |
| --- | ---: | ---: | ---: |
| [Kurz][kurz] 定理 6.10 与推论 6.12 | 22 | 19 | 42 |
| [Codex 与 Zakharov][zak] 第 4 节，结合 Kurz | 21 | 19 | 39 |
| [global-alpha-bound.md][q35] 的“最大截面的张成性”和“全局三十五点界” | 此步不改进一般截面 | 19 | 35 |
| [spanning-refinement.md][q18] 及 [alpha-code-refinement.md][q32] | 此步只需张成分支 | 18 | 32 |
| [result.md][qres] 的“必要结构”和“点集界” | 16 | 16 | 28 |

局部 19 的本地[提交][qd35]和局部 16 的本地[提交][qd16]均标为 2026-09-06，早于 Kurz 的 2026-11-23 预印本。本地提交日期只能说明稿件形成时间。Kurz 已给出张成分支的 19，Codex 与 Zakharov 的 42 指非焦点下界，换成焦点上界为 $63-42=21$。此次查到的公开版本中，未见把最大截面与局部 19 相接并明列全局 35 的结论。35 比公开写出的 39 少 4 个点，数学增量集中在最大截面这一步。若写稿，应明确归属已公开的局部定理，避免把 35 说成改进任意抽象截面的上界。局部 16 会把一般截面的非焦点下界提高到 47，直接推进 Kurz 问题 8.1，验证工作量大得多。各项均允许没有 α 点的设计。

### Proof

1. 固定一个点 $p$。其余 126 点按过 $p$ 的块分组，每组 6 点，故有 21 块。固定含 $p$ 的六维 $H$，有 $u$ 块过 $p$ 且包含在 $H$。其余块与 $H$ 交成二维子空间，故 $62=6u+2(21-u)$，得 $u=5$。块两两交维至多一。这样可直接构造下述公开库的 `Section`，由库推出该截面共有 45 块。
2. 设 $X$ 是所有 α 点。对 $p\in X\cap H$ 取 $H$ 内两块过 $p$，其和为五维。派生 spread 的性质给出这个五维空间内五块均过 $p$，故 $X\cap H\subseteq T_H$，其中 $T_H$ 是焦点集。无须反过来把焦点都认作 α 点。
3. 若 $X$ 不张成 $V$，取包含它的六维 $H$。若 $T_H$ 张成 $H$，有 $\#X\le19$。否则 $\#X\le2^5-1=31$。若 $X$ 张成 $V$，取使 $\#(X\cap H)$ 最大的 $H$。若 $W=\langle X\cap H\rangle$ 的维数至多 5，取 $x\in X\setminus H$，则 $W+\langle x\rangle$ 可以放入另一超平面，至少多一个点，矛盾。因此 $T_H$ 张成 $H$，最大交数至多 19。由最大性，所有超平面的 α 点交数均至多 19。
4. 如有至少 36 点，取其中 36 点作 $Y$。在 $Y$ 上评价全部线性泛函，非零泛函的核至多含 19 点，得到二元 $[36,7,d\ge17]$ 码。Griesmer 下界为 $17+9+5+3+2+1+1=38>36$。这证明 $\#X\le35$，即非 α 点至少 92 个。

**只用几何计数也能完成第 4 步。** 这是本次评估提出的实现简化。从 $Y$ 所在七维空间开始，每次在当前 $i$ 维空间中选交数最大的超平面，记逐步交数为 $m_i$。余维二子空间恰在三个超平面内，其余各点只属于其中一个，故 $m_i+2m_{i-2}\le3m_{i-1}$。相邻差逐级至少是前一差的一半向上取整。由 $m_7=36$、$m_6\le19$ 和 $m_0=0$ 得到同一个矛盾。此法允许整个项目留在 Lean 4.35.0。

若另有每超平面交数至多 16 的输入，29 点时逐级差至少为 $13,7,4,2,1,1,1$，恰合 29，故 $m_5=9,m_4=5$。在该五维截面的 9 点中任取 8 点，非零线性泛函在这 8 点上的重量至少为 3。于是 32 个码字的半径一球互不相交，要求 $32(1+8)\le2^8$，矛盾。一般点集取等的构造见 [alpha-sixteen-bound.md][q28]。这个上界已由 [Grassl 的二元 $[29,7]$ 码表][grassl]中最大距离 12 蕴含。单做该上界预计 900–2,000 行，约 0.09–0.20%，含取等构造再加 300–800 行，约 0.03–0.08%。它既未证明设计的截面条件，也未构造 28 个 α 点。

### Reuse

* **优先固定 Lean 4.35.0。** [trureturing 的依赖锁][omlock]采用 Mathlib `56a00585`。[SectionGeometry.lean][omsect] 的 `Kurz42.Section` 只要求三维块、两两交维至多一、每个非零点度数五。[FocalForms.lean][omf] 的 `card_foci_add_nonfocal` 和 [SpanningFoci.lean][oms] 的 `nonfocal_ge_44_of_spanning` 直接给第 3 步。逐一检查至 Mathlib，相关七个模块约 3,976 行，未见 `sorry`、`native_decide` 或显式公理。上游另有 [Bound42.lean][om42] 的 `abstract_section_bound42`，第 3 步可以省去该依赖。
* **Google DeepMind。** PaperLib [SubspaceDesign.lean][qsub] 的 `Submodule.IsSubspaceDesign 2 7 3 1 B` 直接表达题面。[LineSpread.lean][qline] 有射影和线性 spread 的对应，另需补 geometric 条件。[PlotkinGriesmer.lean][qpg] 有 `griesmerBound_le_card`，[SpherePacking.lean][qsp] 有 `sphere_packing_bound`。这些模块锁定 Lean 4.36.0。建议在 4.35.0 按同一数学定义写题面，或把上段七个文件迁到 4.36.0 后复用这些接口。普通 [SteinerSystem.lean][qste] 的 `fano_plane` 只涉及七个点。
* **OpenAI。** [B_BinaryCodes.lean][qbin] 给出二元码渐近速率问题的比较题面。局部证明需要的是有限维最小距离界，未把渐近结果抵作这一步。
* **增量选择。** 若 35 已完成，先处理 19 焦点等号的排除。局部 18 的正交计数、补足矩阵和坐标规范化约加 3,000–7,000 行，接 32 的码论排除约加 1,500–3,500 行，增量共 0.45–1.05%。若目标是任意截面至多 16 且全局至多 28，还需分别排除张成和非张成的 17、18 等号分支。按研究稿的数十个几何分类与重叠统计，较 35 估计另增 3–7 万行，约 3–7%，置信度低。该项含前述细化所需的局部引理。若只要全局 28，可省去非张成截面的完整分类。全局 α 点不张成时直接用 `abstract_section_bound42` 得至多 21。全局张成时只需在最大截面证明张成焦点至多 16。此路线较 35 预计另加 1.6–4 万行，约 1.6–4%，与前一预算二选一。最新 [regulus 切换草稿][qrg] 有 336 个仿射平面但只有 24 个方向，未给出完整设计。

## Turán

[status.toml][treg] 登记的是普通三均匀超图中严格超过 $5/9$ 的渐近反例方向。[report.md][tr] 和 [outgoing-and-incoming-extension-report.md][tlast] 的 Result 仍无正裕量证书。后者排除了保留旧边、每行内部同权的固定十二标签种子单标签扩张，还留有行内异权、修改旧边、协同扩张等情形。当前应把 [structure.md][ts] 的 Bound for every weighted tournament 单独验收。

* **范围。** 给定有限标签集、非负实权 $w_i$ 且 $\sum_i w_i=1$。三元边对称，禁止 $aaa$，每个四标签多重集至少缺一条子三元边。写 $a\to b$ 表示 $aab$ 是边。在正权支撑上每对恰有一个方向时，有序三元组边的总质量 $F\le5/9$。等号当且仅当正权支撑恰为三个各重 $1/3$ 的标签，构成有向三圈且相异标签的三元边存在。未定向的标签对可以容许额外异标签边，补弧可能破坏合法性。定理排除一类模板，仍允许其他模板或其他普通超图构造超过阈值。
* **已有数学覆盖。** [Razborov][fdf] 定理 2.3(a) 覆盖这一上界。先在正权支撑补全所有有向三圈对应的异标签边，得到密度 $F_\ast\ge F$。按权重比例把各标签扩成独立部，跨部完全定向且同一对部之间方向恒定。诱导有向四圈只能横跨两个部并交替出现，恒定方向排除了这种情况。该定向图的 Fon-der-Flaass 三图的补图恰好保留有向三圈和 $a\to b$ 对应的 $aab$。取部大小比例趋向给定实权的极限，即得 $F_\ast\le5/9$。
* **等号的归属。** 本次据 [Razborov][fdfeq] 式 (4)–(5) 与 [式 (32) 后的估计][fdftail] 推导。设 $d_i$ 为出邻居权重和，$V=\sum_iw_i(1/3-d_i)^2$。原文的 $f$ 是式 (5) 定义的无向图密度组合，$\delta_0$ 是定理 4.1 中颜色 0 的比例与 $1/3$ 之差取反。式 (4) 给 $\delta=F_\ast-5/9=f-3V$。在完全多部情形，若 $f>0$，原文给出 $f\le3\delta_0^3/4$ 和 $V\ge\delta_0^3/3$，所以 $\delta<0$。若 $\delta=0$，只余 $f=V=0$，故所有正权点均有 $d_i=1/3$。令 $q=\sum w_i^2$，配对求和得 $q=1/3$。饱和模板的精确计数 $F_\ast=1-\sum w_i^3-3\sum w_id_i^2$ 给出 $\sum w_i^3=q^2$，权重方差为零。于是恰为三个等权点组成的有向圈，缺正权三元边会严格降密度。逆向代入即得等号。原文的定理陈述未直接列此分类，已有估计足以推出它。适宜强调独立初等证明与形式化。
* **已做与剩余。** 根据 [STATUS.state.md](../STATUS.state.md) 的 Paused Work 和本机 `$HOME/Project/Research/Topic/turan-tetrahedron-conjecture/research/weighted-tournament-lean/output/WeightedTournament/`，`Template.lean`、`Count.lean`、`Moment.lean` 共 346 行，已由实施者编译，尚未提交。项目用 Lean 4.37.0-rc1。静读可见 $F+\sum_iw_i^3+3\sum_iw_i d_i^2\le1$、$2\sum_iw_i d_i=1-\sum_iw_i^2$，其中 $d_i$ 是出邻居权重和。已有单大权重估计及尾部估计。双大权重 $a,b>1/3$ 时取弧 $a\to b$，令 $c=1-a-b$，$\delta=c^2-\sum_{\rm tail}w_i^2$。已写的三次尾差上界是 $2c\delta$，原稿用 $3c\delta/2$。前者已够用，因为条件平方和估计的补偿项为 $3c\delta(a+b)/(1-a)$，而 $(a+b)/(1-a)>1$。剩余包括此分支、全部分支合并、方差为零推出三点等权及等号两向。表中按三份文件已经完成的工作重估，仅覆盖模板定理。
* **复用。** OpenAI [TournamentCounts.lean][ot] 的 `card_le_three_of_outdegree_le_one` 可用于饱和模型的四点合法性，无权出度求和不能代替带权估计。DeepMind [500.lean][g500] 的极值题面保留 `sorry`。PaperLib [CoveringSystemBounds.lean][ptcov] 已有 `five_ninths_le_singleTuranDensity_complete_three_four` 和普通密度与补覆盖形式的等价。Jeong 等的 [tetrahedron-turan][tt] 使用 Lean 4.27.0，给出一般上界 $14993367693127837/26880000000000000>5/9$，计算证书使用 `native_decide`。这些结果与限定族的等号刻画不同。此次检索未找到完全匹配的公开形式化，原稿未主张文献首创。
* **可单独追加。** [foundation.md][tf] 的 Density and ordinary blow-up 证明，整数权 $z_i$、$Q=\sum z_i>0$、各部大小 $tz_i$ 时，$6\#E=Kt^3-3Lt^2$，其中 $K=Q^3F(z/Q)$、$L=\sum_{aab\in E}z_az_b$。PaperLib [Pattern.lean][ptp] 的 `UniformPattern.card_edges_blowup` 已给多重标签的二项式乘积计数。[TuranDensity.lean][ptd] 的 `tendsto_factorial_mul_singleTuranNumber_div_pow` 给普通极值极限。补模板接口、所有四标签含重复的排除、固定部大小极限和严格不等式，另计 1,200–2,800 行，约 0.12–0.28%。`UniformPattern.lagrangian` 使用最大边数极限，不能直接改名为给定权重下的 $F$。还须有 $9K>5Q^3$ 的对象才能反驳母猜想。

## Wilf

[status.toml][wreg] 登记为 `Partial`。[RESULT.md][wr] 的“六生成元 primitive conductor”给出严格结论。对余有限的加法子幺半群 $S\subseteq\mathbb N$，写 $m$ 为最小正元素，$c$ 为从此以后所有自然数均在 $S$ 中的最小起点，$e$ 为最小生成元数，$n=\#(S\cap[0,c))$，$q=\lceil c/m\rceil$。若 $e=6$ 且 $c>m$ 是不可分解的正生成元，则 $6n\ge c+1$。若允许 $c=m$，普通半群 $S=\{0\}\cup[6,\infty)$ 给等号 $6n=c$。母题还包括 $S=\mathbb N$，此时 $c=n=0$。

**建议先验收大参数分支。** [six-generator-primitive-conductor.md][w6] 式 (5)–(19) 对 $m\ge23,q\ge6$ 可直接使用，无需额外假设只有一个右生成元。在字典序最小 Apéry 表达的下闭集中删去孤立的 $c$ 单位向量，保留原模 $m$。剩下 $m-1$ 个四维点的实际权重互异，至多 $M=c+m-1$。在各整数权差 $j=M-w$ 上放置缺失上升边的质量 $b_j$，则 $E=\sum b_j=4(m-1)$ 且 $0\le b_j\le q+4$。可用
$$
E^2=\sum_j b_j^2+2\sum_j b_j\sum_{i<j}b_i
\le (q+4)\left(E+2\sum_j j b_j\right)
$$
直接替代贪心填充证明。与原模 Apéry 和式合用，$6n\le c$ 会推出
$$
(q-2)(q-4)m^2-(6q^2-5q-20)m-24(q+2)\le0.
$$
代入 $m=23+u,q=6+v$ 后多项式常数项为 222，其余系数均非负。应在整数环中处理有符号余量。完整六生成元定理还须用 [right-axis-surplus.md][waxis] 和 [right-primitive-layer.md][wlayer] 排除低层及其他分支，另计约 6,000–14,000 行，约 0.6–1.4%。[seven-generator-eighth-layer.md][w7] 还讨论 $e=7$、$c>m$ 为唯一右生成元且 $q=8$ 的严格界，该稿仍按草稿对待。

* **首选上游。** Tanaka 的 [ChallengeDefs.lean][twdefs] 用 `AddSubmonoid ℕ`、`Set.ncard` 和不可分解正生成元定义指标。[Apery.lean][twap] 约 1,205 行，已有 `two_mul_sum_apery`、`aperyDownset_isDownset`、`aperyDownset_residue_injOn` 和纤维恒等式。删去孤立坐标后的四维点集、整数边界质量和严格性仍需自证。[Main.lean][twmain] 有 `finite_wilf_counterexamples_fixed_embedding_dim` 及 $e\ge3,\ c+m-1\ge m(e-2)(m-1)$ 时的 Wilf 界。固定 $m$ 的有限性由 $e\le m$ 和有限并即得，重复做有限性价值较低。
* **已有覆盖。** DeepMind [WilfNumericalSemigroupConjecture.lean][gw] 有题面，主定理仍为 `sorry`。PaperLib [TypeBound.lean][pwtype] 证明 $e\le3$，[EliahouBound.lean][pwel] 证明 $c\le3m$，故单做 $c\le2m$ 的非严格不等式缺少增量。Friedrichs 的 [WilfFourAll.lean][wf] 中 `Wilf.NumSgp.wilf_four` 已覆盖 $e=4$，`wilf_four_plain` 对不超过四元的生成集给系数 4。Collier [预印本][collier] 定理 1.2 以计算辅助证明 $m\le4e$ 的非严格界，包含本地 $e\ge m/3$。在 $e=6$ 时只覆盖 $m\le24$，没有给出本项的严格余量。Svoray [预印本][sv] 给出 $4\le e<m$ 且 $en\le c$ 只有有限个例外，以及至多四个生成元小于 $c$ 时的不等式。六生成元且仅有 $c$ 一个右生成元时，恰有五个生成元小于 $c$，所引条件不足。上述检索未证实本地严格结论的文献首创性。OpenAI 中检索到的 [HostNormalization.lean][ow] 涉及 Fine–Wilf 字符串周期，与此数值半群问题无关。

## CH77

[status.toml][creg] 问是否存在 77 点、每点七个不同出邻居、无自环且没有长度至多 11 的有向圈的图。**按已公开 Lean 声明，答案为否。** 这只排除指定参数的反例，Caccetta–Häggkvist 母猜想尚未由该定理全部覆盖。

* **直接依据。** [Conjecture.lean][chdef] 用自然数标号小于 $n$ 的点和布尔邻接定义图。每点须有长度 $r$、无重复的有界出邻居表。圈用长度至少二且无重复的有界顶点表，要求逐边相连并闭合。[AboveDiagonalAll.lean][cha] 的 `LeanCH.Results.ch_above_diagonal` 只需正整数 $n,r$、$r(r-1)<n$、无自环及最小出度至少 $r$。代入 $n=77,r=7$ 得 $42<77$ 且 $\lceil77/7\rceil=11$。原题恰七出邻居直接满足度数前提。该仓的 [PublicResults.lean][ch9] 另给出 `degree_one_to_nine`，同样适用。两个入口在同一依赖链中。源码末尾有 `#guard_msgs` 配合 `#print axioms` 检查三项标准公理，本次未独立重建。该库 `92450017` 的 [依赖锁][chlock] 对应 Lean 4.35.0 与 Mathlib `56a00585`。
* **同题接口。** PaperLib [BipartiteCycle.lean][pc] 的 `Digraph.CaccettaHaggkvistConjectureAt 77 11` 量化无自环的图，条件为 $77\le11d^+(v)$，结论用单射循环顶点序列。MoonshotAI [Basic.lean][mc] 有布尔邻接和 `circulant`，母猜想证明槽留空。Google DeepMind [MainTheorems.lean][ch19] 的特例另需独立数至多 6。OpenAI [SecondNeighborhood/Main.lean][oc] 给二阶邻域大小定理，PaperLib [ShortCycle.lean][pcs] 的一般界 $t\,\delta^+<2\#V$ 只给 $t\le21$。它们都不影响前述直接应用。
* **本地原稿。** [report.md][cr] 的 Established result 和 Remaining gap 没有反例。[row_obstruction.md][crow] 证明基准步长 $1,\ldots,7$ 的图不能只改任意七行或连续十三行来达标。[three_extension.md][cex] 借助解析步长界与 DRAT 排除含有向 Hamilton 圈四次幂的图。上述两项在 77 点上的否定结论都被现有定理涵盖。一般化到 $1\le r\le k,\ k\ge2$ 的 $rk$ 点修补排除同样被 $r(r-1)<rk$ 涵盖。若只保留独立初等证明，可用 [Acyclic.lean][pca] 的 `IsAcyclic.exists_isSink` 补模算术回路与行计数，单做 77 点约 1,200–2,700 行，约 0.12–0.27%，不建议为新数学单独排期。

## Version

核对截至 2026-12-12 可读的固定提交。Google DeepMind [PaperLib][pl] `6fbdced1` 的 [依赖锁][pllock] 为 Lean 4.36.0、Mathlib `fc4f59e5`、Tau Ceti `d91980bd`。[Formal Conjectures][glock] `9c07ad10` 为 Lean 4.33.1、Mathlib `0df444a3`。OpenAI [math][olock] `231fff3d` 为 Lean 4.34.1、Mathlib `d13f23b7`，[ten-proofs][tenlock] `94bc0feb` 为 Lean 4.32.0。MoonshotAI [TCSExam][mclock] `83f365be` 为 Lean 4.33.0-rc1。Friedrichs [wilf-four][wflock] `6e65e89c` 与 PaperLib 同为 Lean 4.36.0。Tanaka [wilf-asymptotic-density-gap][twlock] `aa7f5881` 与 [trureturing][omlock] `a227424c` 同为 Lean 4.35.0、Mathlib `56a00585`。

版本不同的模块只作为接口或独立证明来源，不假定能直接混编。PaperLib 允许 `megatheorem` 引入额外公理。所引代码只核对了来源、声明和部分依赖，正式交付前仍要核对数学语义、重建并对每条最终声明检查 `#print axioms`。

[qreg]: https://github.com/ACACIA0047/research-task/blob/f935ab2e70db19133b2475ae78e47c64869f0ad8/problem/q-fano/status.toml
[wreg]: https://github.com/ACACIA0047/research-task/blob/f935ab2e70db19133b2475ae78e47c64869f0ad8/problem/wilf/status.toml
[treg]: https://github.com/ACACIA0047/research-task/blob/f935ab2e70db19133b2475ae78e47c64869f0ad8/problem/turan/status.toml
[creg]: https://github.com/ACACIA0047/research-task/blob/f935ab2e70db19133b2475ae78e47c64869f0ad8/problem/ch77/status.toml
[qres]: https://github.com/ACACIA0047/binary-q-fano-plane/blob/d67a84e7300e692f10dab7ce3e08039b87d81070/research/binary-q-fano-plane/output/result.md
[q35]: https://github.com/ACACIA0047/binary-q-fano-plane/blob/d67a84e7300e692f10dab7ce3e08039b87d81070/research/binary-q-fano-plane/work/global-alpha-bound.md
[q18]: https://github.com/ACACIA0047/binary-q-fano-plane/blob/d67a84e7300e692f10dab7ce3e08039b87d81070/research/binary-q-fano-plane/work/spanning-refinement.md
[q32]: https://github.com/ACACIA0047/binary-q-fano-plane/blob/d67a84e7300e692f10dab7ce3e08039b87d81070/research/binary-q-fano-plane/work/alpha-code-refinement.md
[q28]: https://github.com/ACACIA0047/binary-q-fano-plane/blob/d67a84e7300e692f10dab7ce3e08039b87d81070/research/binary-q-fano-plane/work/alpha-sixteen-bound.md
[qrg]: https://github.com/ACACIA0047/binary-q-fano-plane/blob/d67a84e7300e692f10dab7ce3e08039b87d81070/research/binary-q-fano-plane/work/affine-regulus-switch-nonclassical-design.md
[tr]: https://github.com/ACACIA0047/turan-tetrahedron-conjecture/blob/4779c93004c60bfbced49acf5917e526d3f1f4a6/research/weighted-template-counterexample/output/report.md
[tlast]: https://github.com/ACACIA0047/turan-tetrahedron-conjecture/blob/4779c93004c60bfbced49acf5917e526d3f1f4a6/research/weighted-template-counterexample/output/outgoing-and-incoming-extension-report.md
[ts]: https://github.com/ACACIA0047/turan-tetrahedron-conjecture/blob/4779c93004c60bfbced49acf5917e526d3f1f4a6/research/weighted-template-counterexample/work/structure.md
[tf]: https://github.com/ACACIA0047/turan-tetrahedron-conjecture/blob/4779c93004c60bfbced49acf5917e526d3f1f4a6/research/weighted-template-counterexample/work/foundation.md
[wr]: https://github.com/ACACIA0047/wilf-numerical-semigroup-conjecture/blob/edecdd8ba1250fe7d86b93eca7108d71ad992115/research/wilf-conjecture/output/RESULT.md
[w6]: https://github.com/ACACIA0047/wilf-numerical-semigroup-conjecture/blob/edecdd8ba1250fe7d86b93eca7108d71ad992115/research/wilf-conjecture/work/six-generator-primitive-conductor.md
[waxis]: https://github.com/ACACIA0047/wilf-numerical-semigroup-conjecture/blob/edecdd8ba1250fe7d86b93eca7108d71ad992115/research/wilf-conjecture/work/right-axis-surplus.md
[wlayer]: https://github.com/ACACIA0047/wilf-numerical-semigroup-conjecture/blob/edecdd8ba1250fe7d86b93eca7108d71ad992115/research/wilf-conjecture/work/right-primitive-layer.md
[w7]: https://github.com/ACACIA0047/wilf-numerical-semigroup-conjecture/blob/edecdd8ba1250fe7d86b93eca7108d71ad992115/research/wilf-conjecture/work/seven-generator-eighth-layer.md
[cr]: https://github.com/ACACIA0047/caccetta-haggkvist-conjecture/blob/2d79fb79abab9ed6b4f348ba91ae9c8c4c16381a/research/ch77-counterexample/output/report.md
[crow]: https://github.com/ACACIA0047/caccetta-haggkvist-conjecture/blob/2d79fb79abab9ed6b4f348ba91ae9c8c4c16381a/research/ch77-counterexample/work/row_obstruction.md
[cex]: https://github.com/ACACIA0047/caccetta-haggkvist-conjecture/blob/2d79fb79abab9ed6b4f348ba91ae9c8c4c16381a/research/ch77-counterexample/work/three_extension.md
[qd35]: https://github.com/ACACIA0047/binary-q-fano-plane/commit/e9133dba18056ddf1bae44fd55899031b96b45b9
[qd16]: https://github.com/ACACIA0047/binary-q-fano-plane/commit/72da3dedd3ac0d8ea5f99497bdeb414aaea3d948
[kier]: https://arxiv.org/abs/2105.00365v1
[kurz]: https://arxiv.org/pdf/2611.30333v1#page=12
[zak]: https://isitsolved.com/journal/2611.00173/the-41-bound-for-alpha-points-is-not-sharp-every-binary
[grassl]: https://www.codetables.de/BKLC/BKLC.php?q=2&n=29&k=7
[sv]: https://arxiv.org/abs/2612.15621v1
[collier]: https://hexagonmath.org/pdf/2612.01104v1#page=1
[omlock]: https://github.com/the-omega-institute/trureturing/blob/a227424c6c10539c2a6825b32f70aba37ff6f2c2/lake-manifest.json
[omsect]: https://github.com/the-omega-institute/trureturing/blob/a227424c6c10539c2a6825b32f70aba37ff6f2c2/D5/S3/Geometry/FiniteGeometry/BinaryHyperplaneSections/SectionGeometry.lean#L68-L107
[omf]: https://github.com/the-omega-institute/trureturing/blob/a227424c6c10539c2a6825b32f70aba37ff6f2c2/D5/S3/Geometry/FiniteGeometry/BinaryHyperplaneSections/FocalForms.lean
[oms]: https://github.com/the-omega-institute/trureturing/blob/a227424c6c10539c2a6825b32f70aba37ff6f2c2/D5/S3/Geometry/FiniteGeometry/BinaryHyperplaneSections/SpanningFoci.lean#L620-L625
[om42]: https://github.com/the-omega-institute/trureturing/blob/a227424c6c10539c2a6825b32f70aba37ff6f2c2/D5/S3/Geometry/FiniteGeometry/BinaryHyperplaneSections/Bound42.lean#L274-L280
[qsub]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Combinatorics/BlockDesign/SubspaceDesign.lean#L100-L103
[qline]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/LinearAlgebra/Projectivization/LineSpread.lean
[qpg]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/InformationTheory/Coding/PlotkinGriesmer.lean
[qsp]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/InformationTheory/Coding/SpherePacking.lean#L490
[qste]: https://github.com/google-deepmind/formal-conjectures/blob/9c07ad104a66d835e6318480010d5c17f940adec/FormalConjectures/Wikipedia/SteinerSystem.lean
[qbin]: https://github.com/openai/ten-proofs/blob/94bc0feb6a9ff12c7d31d6de640a725c9d43d2b6/ComparatorChallenges/B_BinaryCodes.lean
[ot]: https://github.com/openai/math/blob/231fff3d84657fd4e36282e32c099d048bbe6b68/lean/OAI/Combinatorics/Sensitivity/TournamentCounts.lean
[g500]: https://github.com/google-deepmind/formal-conjectures/blob/9c07ad104a66d835e6318480010d5c17f940adec/FormalConjectures/ErdosProblems/500.lean
[ptcov]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Combinatorics/Hypergraph/CoveringSystemBounds.lean#L899-L943
[tt]: https://github.com/taeyool/tetrahedron-turan/blob/28b83b6f215cb886d2abdc89b33fdae3f17a7e3f/README.md
[ptp]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Combinatorics/Hypergraph/Pattern.lean#L220
[ptd]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Combinatorics/Hypergraph/TuranDensity.lean#L399
[twdefs]: https://github.com/truth-mines/wilf-asymptotic-density-gap/blob/aa7f5881edacdd676a4834eaec435edde710855a/WilfDensityGap/ChallengeDefs.lean
[twap]: https://github.com/truth-mines/wilf-asymptotic-density-gap/blob/aa7f5881edacdd676a4834eaec435edde710855a/WilfDensityGap/Apery.lean
[twmain]: https://github.com/truth-mines/wilf-asymptotic-density-gap/blob/aa7f5881edacdd676a4834eaec435edde710855a/WilfDensityGap/Main.lean
[gw]: https://github.com/google-deepmind/formal-conjectures/blob/9c07ad104a66d835e6318480010d5c17f940adec/FormalConjectures/Wikipedia/WilfNumericalSemigroupConjecture.lean
[pwtype]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/NumberTheory/NumericalSemigroup/Wilf/TypeBound.lean#L823
[pwel]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/NumberTheory/NumericalSemigroup/Wilf/EliahouBound.lean#L1236
[wf]: https://github.com/LckyLke/wilf-four/blob/6e65e89c714dbd759db54e09fc6afec1ddb94e4d/Wilf/WilfFourAll.lean
[ow]: https://github.com/openai/math/blob/231fff3d84657fd4e36282e32c099d048bbe6b68/lean/OAI/Computability/Superstring/HostNormalization.lean
[pc]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Combinatorics/Digraph/BipartiteCycle.lean#L687-L776
[mc]: https://github.com/MoonshotAI/TCSExam/blob/83f365be4bebd0641a20ec8e9ceb41cbd3270a60/tasks/open/caccetta-haggkvist/environment/app/Task/Basic.lean
[oc]: https://github.com/openai/math/blob/231fff3d84657fd4e36282e32c099d048bbe6b68/lean/OAI/Combinatorics/SecondNeighborhood/Main.lean
[pcs]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Combinatorics/Digraph/ShortCycle.lean
[pca]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Combinatorics/Digraph/Acyclic.lean
[pl]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/README.md
[pllock]: https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/lake-manifest.json
[glock]: https://github.com/google-deepmind/formal-conjectures/blob/9c07ad104a66d835e6318480010d5c17f940adec/lake-manifest.json
[olock]: https://github.com/openai/math/blob/231fff3d84657fd4e36282e32c099d048bbe6b68/lean/lake-manifest.json
[tenlock]: https://github.com/openai/ten-proofs/blob/94bc0feb6a9ff12c7d31d6de640a725c9d43d2b6/lean-toolchain
[mclock]: https://github.com/MoonshotAI/TCSExam/blob/83f365be4bebd0641a20ec8e9ceb41cbd3270a60/tasks/open/caccetta-haggkvist/environment/app/lean-toolchain
[wflock]: https://github.com/LckyLke/wilf-four/blob/6e65e89c714dbd759db54e09fc6afec1ddb94e4d/lake-manifest.json
[twlock]: https://github.com/truth-mines/wilf-asymptotic-density-gap/blob/aa7f5881edacdd676a4834eaec435edde710855a/lake-manifest.json
[fdf]: https://arxiv.org/pdf/1008.4707v1#page=12
[fdfeq]: https://arxiv.org/pdf/1008.4707v1#page=13
[fdftail]: https://arxiv.org/pdf/1008.4707v1#page=29
[chdef]: https://github.com/brielms/caccetta-haggkvist-lean/blob/9245001778678f330b16aae5b7b6f226ec63ca70/LeanCH/BR/CH/Conjecture.lean
[cha]: https://github.com/brielms/caccetta-haggkvist-lean/blob/9245001778678f330b16aae5b7b6f226ec63ca70/checkpoints/above_diagonal/AboveDiagonalAll.lean#L1208-L1232
[ch9]: https://github.com/brielms/caccetta-haggkvist-lean/blob/9245001778678f330b16aae5b7b6f226ec63ca70/checkpoints/shen_extension/PublicResults.lean#L185-L192
[chlock]: https://github.com/brielms/caccetta-haggkvist-lean/blob/9245001778678f330b16aae5b7b6f226ec63ca70/lake-manifest.json
[ch19]: https://github.com/google-deepmind/formal-papers-2019/blob/cf011601557318cf3ef9a23c3e7eb3cb358668ff/arxiv/1908.02902/Papers/arxiv_1908_02902/MainTheorems.lean#L555-L563
