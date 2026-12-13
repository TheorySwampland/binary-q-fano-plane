# 进度

所有日期按 UTC 记。起点为 2026-12-12 02:17，限于本单元的本地提交。codex1 周额度在启动时为 100%，属于共享账号读数。

## 2026-12-12 02:24

* 初始化 Lean 单元，核对[输入](../input/README.md)与实际声明。首次增量重建完成 Mathlib 缺少的 `Algebra.Field.ZMod` 与 `LinearAlgebra.BilinearForm.Orthogonal`、trureturing 十个未修改的模块（合计 5,699 行，计入复用）。[编译日志](verification/upstream-build.log) 有三条上游未使用变量警告。[声明与公理](verification/upstream.log) 实测为三项标准公理。此阶段本机新增证明 0 行。
* 接续点为设计公理到六维截面、商空间 geometric spread 到焦点、最大截面引理及点集界。加强界的几何输入尚待证明。

## 2026-12-12 02:36

* 首项目标完成。新增设计与 35 界证明源码 974 行，按 Definition、Geometry、Section、Focus、Hyperplane、Maximum、Code、Bound35 八个模块统计，含注释和空行。另有 PaperLib 最小移植 66 行。已构建全部八个模块，Lean 4.35.0 独立导入检查见 [bound35.log](verification/bound35.log)。
* `BinaryFano.binary_q_fano_35` 从 `Submodule.IsSubspaceDesign 2 7 3 1 D` 得出至多 35 个 α 点、至少 92 个非 α 点。商空间定义、派生 spread、最大截面和主定理的实测类型及公理均在日志中。
* 为加强界公开 SpanningFoci 的七个 private 声明，重编 SpanningFoci 与 Bound42。声明和证明未改。[重检结果](verification/upstream-exposed.log) 与原日志一致。
* 独立点集界 18 → 32 和 16 → 28 另增 327 行，已构建并实测[类型与公理](verification/code.log)。目前只在几何输入满足时可用。加强界另有直接几何路线在推进。

## 2026-12-12 02:50

* 加强界已从设计公理直接证明。[Bound28.lean](../output/AlphaPointBound/Bound28.lean) 中的 `BinaryFano.binary_q_fano_28` 得到 α 点至多 28 个、非 α 点至少 99 个。`alpha_le_32` 是直接推论。无局部假设。[Audit28.lean](../output/Audit28.lean) 独立导入，22 项[实测声明和传递公理](verification/bound28.log)，其中枚举核验 `PG3.Table.collide` 仅用 propext 和 Quot.sound，其余仅三项标准公理。
* [直接几何证明](INCIDENCE.md) 使用完整设计的块商 spread、四阶平面标记和截面完整星。29 点迫使至少 522 次关联，至多 508 次。没有证明任意抽象截面的 16 焦点界。此阶段新增 1,999 行 Lean（15 个模块，含注释空行，少量沿用上游极性运输代码），累计 3,300 行本机模块，另有 66 行 PaperLib 移植，10 个 trureturing 模块。已增量编译全部 26 个 AlphaPointBound 子模块和总入口。
* Owner 确认原仓周期性同步由其安排。只按单元路径本地提交，不操作 remote。后续重点为检查等号能否排除、独立恢复及面向稿件的引理映射。

## 2026-12-12 03:04

* [加权论证](WEIGHT.md) 排除了 28 点取等。[Bound27.lean](../output/AlphaPointBound/Bound27.lean) 仅用设计公理，`BinaryFano.binary_q_fano_27` 给出 α 点至多 27 个、非 α 点至少 100 个。[独立导入日志](verification/bound27.log) 检查 15 条声明的实际类型和标准公理。
* 已编译 Star、StarWeight、Plane、Profile、Mass、WeightUpper 与 Bound27，较 28 界增 787 行（含注释空行，三个本地辅助引理公开不计净增）。$4620>4544$ 为最后矛盾。四阶平面、星点两个加权引理独立于完整设计。先前证书可由提交 `486f8e9` 复核。codex1 账号 02:57 的共享周余额为 89%，不归因给单一项目。
* 下一步尝试 26 点界所需的高重投影额外限制。该设想目前仍在核验。原仓正常自动同步由 Owner 管理。

## 2026-12-12 03:24

* [26 点界](../output/AlphaPointBound/Bound26.lean) 已完成。[声明审计](verification/bound26.log) 核对 `BinaryFano.binary_q_fano_26` 及中间声明，只用标准公理。[几何推导](PROJECTION26.md#形式化路线) 详述相容线唯一和新的逐线估计。27 个点会要求至少 4455 的总权，超过 4418。
* 该阶段增 14 个 Lean 模块共 1,653 行。自 03:09 起正式编译和复核逐条加入协调端的共享队列，项目自身仍为一次一个 Lean 进程、一个线程。其余项目占用与等待时间均不作本项专用计算量。
* 后续核对上游另两条可见性调整和局部 cap 界，尝试统一推广至更小点数。此前已完成的各个界可按各版本的审计入口独立导入。

## 2026-12-12 03:39

* 另证了所要求的码论路线的真实几何输入。新增 CapSection、CapSection16、CodeApplication 共 462 行。[独立导入](verification/section.log) 确认九项声明只用标准公理。对任一真实设计的张成 α 子集，每截面交数至多 16，故由 29 列排除再得 28。另用 cap 中至多 18 个焦点及 33 列排除得到 32。详见[截面论证](SECTION.md)。
* 同时重建全局 39 的推论。上游 SpanningFoci 累计公开九个声明，原始字节仍在输入目录。两个新公开引理的实测公理在同一日志。共享编译锁的等待时间已计入墙上用时。

## 2026-12-12 03:58

* [商空间平面分类](../output/AlphaPointBound/PG3HeavyBoundary.lean)编译并[独立导入核验](verification/boundary.log)通过。九条声明的传递公理均限于三项标准公理。三个模块共 660 行，包括 `decide +kernel` 的有限证明和从任意实际三组铺展到文件内枚举的转换。`PG3.boundary` 需要四维、三组两两无公共线的 spread 和一处非共面见证。
* 另增 186 行 [ExtensionLayer](../output/AlphaPointBound/ExtensionLayer.lean)，已有两模块中抽出一般阈值形式，净增 47 行。三者均已逐模块编译。这一批共净增 893 行。对完整设计的更强推论尚待最终编译与独立导入。
* 03:41 的 codex1 共享周余额为 56%。03:50 按 Owner 调度暂停大批次与整套重放，撤回本单元尚未启动的旧队列项，已运行项自然结束。随后只在 `research-task/.state/lock/lean.lock` 单队列下以 nice 12、单线程作必要交付验收。

## 2026-12-12 04:12

* [Bound22](../output/AlphaPointBound/Bound22.lean) 净增 739 行，完整编译无警告。[独立导入](verification/bound22.log)核对 23 项声明及传递公理，包括 `BinaryFano.Design.six_outside` 和 `BinaryFano.binary_q_fano_22`。只用三项标准公理。对完整设计得到 α 点至多 22 个、非 α 点至少 105 个。
* [三组铺展和六点余集](PROJECTION25.md)给出几何路径。任取至少 22 个 α 点，若无三点块，就在一个张成的最大截面中违反四中心上限。若有三点块，则由商空间的平面分类与重复投影论证取得至多漏掉六点的截面。最后使用已验证的 16 点截面界。
* 首轮增量验收在单队列中等待约 16 分钟，实际命令用时 59.63 秒，其中用户和系统 CPU 约 6.59 秒。发现中间引理仍需有限类型实例，已修复。04:10 至 04:12 的短验收包括正式编译和新进程审计。04:00 的 codex1 共享周余额为 43%，不作单项成本估计。

## 2026-12-12 04:16

* [十五点截面界](SECTION15.md)与[全局二十一点界](../output/AlphaPointBound/Bound21.lean)均已通过。[Audit21](../output/Audit21.lean) 的[独立导入日志](verification/bound21.log)有 14 项实测声明及公理，均只有 propext、Classical.choice、Quot.sound。`BinaryFano.binary_q_fano_21_explicit` 展开三个输入，结论为至多 21 个 α 点、至少 106 个非 α 点。
* [CapSectionPair](../output/AlphaPointBound/CapSectionPair.lean)、[CapSection15](../output/AlphaPointBound/CapSection15.lean)、[Bound21](../output/AlphaPointBound/Bound21.lean) 净增 1,026 行。这次交付验收自 04:12:42 到 04:15:33，含共享队列等待。复用已编译的 CapSectionPair，编译后两个模块并独立导入，无警告。
* 三阶矩要求极性计数多项式之和等于 $-91$，逐点及块奇偶计数给出下界 $-79$，排除 16。只对 cap 且每块至多三点的所选焦点作此推断。它是完整设计的张成 α 点集所满足的条件，不推广到抽象截面的全部焦点。未给出 21 可达性、严格等号排除或设计存在性证明。

## 2026-12-12 04:22

* 总入口 [AlphaPointBound.lean](../output/AlphaPointBound.lean) 已在共享队列单次编译通过，实际命令用时 17.06 秒，用户及系统 CPU 合计 3.48 秒。新增的两条反向刻画检验定义的一致性。对非零点 $p$，任两不同过点块之和均为以 $p$ 为中心的 β 平面，等价于 $p$ 的派生铺展是 geometric。另一个等价条件是 $p$ 本身在每个含 $p$ 的超平面中均为焦点。后者需要对全部过点超平面量化。
* 21 点的正式证明在 `3a70d59` 已完成，22 点在 `615ea21`。总入口另加 32 的坐标形式和补集计数。保留[未验收草稿](../draft/README.md)，这些材料不进入入口的导入闭包。04:20 的共享周余额为 90%，与前一读数所属窗口不同。停止点按 Owner 的顺序安排在本次锁版与交接。
* 稿件核对中改正一处英文说明的数值。七维距离 17 的 Griesmer 和为 $17+9+5+3+2+1+1=38$。原 Lean 证明直接检查该和大于 36，无需更改。总入口审计另设了 38 和 41 的等式核验。

* 已用[复现脚本](../output/script/replay.py)的 `--import-only --audit Audit.lean` 选项在新 Lean 进程中实测总入口。实际命令用时 17.91 秒，用户及系统 CPU 合计 4.64 秒。15 项[正式声明及公理](verification/final.log)全部通过，直接核验的两个 Griesmer 数值也通过。Lean 入口、审计、说明和许可等共 90 个文件的 [SHA-256](verification/source.sha256) 已保存。
* 总入口的传递导入包括本项目和内置上游的 67 个模块。正式项目中本机证明模块共 8,956 行，含 96 行根入口、注释、空行和注明来源的极性运输适配。另有 PaperLib 移植 66 行、trureturing 本体 5,699 行及可见性修改说明 2 行，独立审计文件合计 383 行。计数不含未验收草稿、文献源码、Mathlib 和本地缓存。交付基于实做的逐模块编译和独立导入。按当前资源要求没有再作整套重放。

## 2026-12-12 04:25

* 正式交付锁定 `33a7f41c7fb4656ee1ae9c0de03910b26c629376`，后续只补单元内核对材料。已把提交、展开定理、导入命令与核验入口交给双语稿件端。源码和文献权限仍按[输入说明](../input/README.md)处理。未手动推送或对外发布。
* [材料核对](verification/README.md)与独立四维点线枚举通过，[实测输出](verification/review.log)包括 154 次公理报告的记录比对、4,200 个无序铺展三元组和 120 个归一化有序三元组。该次命令用时 0.72 秒。正式证明不读取这些计算结果。
* 按 Owner 安排在此稳定节点交接。未计划新一批构建。继续研究等号时，见[未验收的两个分支](../draft/README.md)。
