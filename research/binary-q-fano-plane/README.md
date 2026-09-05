# 二元 q-Fano plane 研究

任务与权限以 [ENTRY.md](ENTRY.md) 为准。当前状态是**部分进展，存在性尚未解决**；没有得到 381-block 构造，也没有排除全部候选。

## 当前结果

若 \(S_2(2,3,7)\) 存在，则每个六维超平面至少含 **42 个 non-alpha 点**，全空间至少含 **95 个**，即 alpha 点至多 **32 个**。局部证明针对超平面内部的非焦点集：不张成分支的焦点至多二十一个，见 [五维限制型](work/nonspanning-focus.md)、[缺点计数的细化](work/nonspanning-refinement.md)、[八缺点排除](work/nonspanning-next.md) 及 [九缺点排除](work/nonspanning-nine.md)；张成分支至多十八个，见 [十九点等号的排除](work/spanning-refinement.md)。最大 alpha 截面的几何论证与 [码论细化](work/alpha-code-refinement.md) 给出全局界。这不依赖候选的对称性，也不主张文献新颖性。

已有一个逐线验证的 **314-block packing**，尚余 469 条线未覆盖。其所属的完整八换十四交换族最大值恰为 314，见 [显式构造与局部交换](work/construction-route.md)。另外已完成精确覆盖验证器、空四维空间的等价极值表述、无对称假设的仿射陪集扩张形式及两个局部辛空间极值问题。显式超平面候选的改进编码经 600 秒搜索仍返回 UNKNOWN，见 [仿射编码比较](work/affine-search.md)。

该超平面的完整 Fourier 方程另导出 **85 条独立线性后果**，将模二初筛后的自由位从 595 降到 510；逐条多项式组合证据及独立复核见 [仿射代数诊断](work/affine-obstruction.md)。迭代降阶在 510 位处稳定，没有产生矛盾。将这些关系接入完整模型后的单次三十秒搜索仍为 UNKNOWN，见 [闭包约束扩张试验](work/affine-closure-search.md)。

这 85 维关系现已全部解释为四维截面的偏移异或和；相应的四陪集均匀计数与完整扩张等价，见 [几何解释](work/affine-relation-symmetry.md)。由此构建的另一套完整模型经独立逐条 CNF 复核，唯一三十秒运行仍为 UNKNOWN，见 [五维交数模型](work/fiveflat-extension.md)。

另已完整分类保留九阶线性变换的正则截面：在线性等价下恰有 **18 类**，全部无焦点，见 [分类与明确代表](work/section-diversity.md)。这一对称性只用于截面分类，没有要求七维扩张保持它；分类也没有覆盖一般截面。

四维截面 Fourier 的二次层另增加 274 个独立二次方向，使联合秩达到 1574，但仍未产生线性或常数矛盾，见 [四次来源与独立验证](work/fourflat-obstruction.md)。十八类截面的两套线性系统也全部相容，见 [逐例筛选](work/section-parity.md)。

完整 Boolean 矩系统的常系数降阶分析现已完成：与上述二次空间合并后总维数为 **1911**，其中次数至多三、二、一的部分依次为 **1854、1574、0**。三次核恰由线性算子模标量生成；已有三次独立性又纯理论推出四次独立性，见 [精确矩生成器](work/affine-moment-calculation.md) 与 [核、证明和证据](work/affine-moment-cubic.md)。仍有 510 个自由位，任意多项式乘子的后果尚未穷尽。

再合并此前的 13059 个局部乘子后，联合三次符号秩精确为 13339，没有新增混合降阶。完整指定族的维数及次数至多三、二、一的部分依次为 **14970、14913、1574、0**，见 [联合乘子核验](work/affine-moment-multiplier.md)。全空间另有三个不交块的无损坐标规范，立即排除 630 个候选；还证明了重量 383 奇覆盖的超额必集中在一个三维空间的七条线上，见 [三块规范](work/global-cover-structure.md) 和 [近最小奇覆盖](work/odd-cover-near-minimum.md)。两者均未判定完整设计存在性。

七线超额还有一个精确的修复分类：任何 383 奇覆盖与完整设计的对称差至少为 **30**；等号交换必集中在一个六维空间，是双曲二次曲面的两个十五块族所给出的 **删 16、添 14** 模板。该模板逐线恰消去缺陷空间的两次额外覆盖，若实际包含于奇覆盖便能修复为设计；尚未构造满足前提的奇覆盖，见 [距离界](work/odd-cover-distance.md) 和 [完整修复分类](work/odd-cover-defect.md)。

上述修复所需的六维正则 45 块截面已有完整模型，固定新十四块并排除缺陷块；单次十秒搜索返回 UNKNOWN。十八类 C9 截面均没有所需的十四块两两相交子集，故不能作为该次最短修复的支撑截面；这不排除它们的一般扩张，见 [局部模型与证据](work/odd-cover-section.md)。

新截面二次式的一次字元乘子可无损表示为 **33327** 行，纯理论平移论证保证至少 **274** 个三次方向超出上述旧空间；是否带来新的低次后果仍未检查，见 [新乘子](work/fourflat-multiplier.md)。四个未变换构造种子的 **409** 块并集则有 314 个冲突团的完整分割，故任意混合仍精确最多 314 块，见 [多供体证书](work/construction-hybrid.md)。

已建立直接覆盖全部 11811 个候选的完整奇数覆盖与 381 块计数模型，并独立审查几何关联、整数计数器与装载。其唯一三十秒搜索为 UNKNOWN；目标覆盖矩阵超过默认消元规模，见 [全空间模型与诊断](work/global-cover.md)。三块规范后的新模型已用官方 CLI 成功初始化 2646×11178 覆盖矩阵并实际进行高斯推理，唯一四十五秒运行仍为 UNKNOWN，见 [完整编码与运行](work/global-cover-cut.md)。十八类截面均另有一个外部点完整星的明确证书；三个 packing 一般线性像的联合搜索仍未突破 314，见 [局部星](work/residual-star.md) 与 [三供体模型](work/construction-escape-next.md)。

固定 geometric star 后，完整行列式投影族及一个沿超平面交换得到的混合投影族均有已检查的否定证书；允许全部 1080 个商候选的搜索仍为 UNKNOWN，见 [行列式投影](work/alpha-projection.md) 和 [混合投影](work/projection-mix.md)。这些受限结果没有排除完整设计。

## 阅读入口

| 文件 | 用途 |
| --- | --- |
| [output/result.md](output/result.md) | 当前可引用结果、证据与缺口 |
| [work/journal.md](work/journal.md) | 自然批次、计算预算与接续方向 |
| [work/polarity-extension.md](work/polarity-extension.md) | 超平面非焦点 32 下界与进一步局部约束 |
| [work/global-alpha-bound.md](work/global-alpha-bound.md) | 张成截面的焦点至多 19、全局 alpha 至多 35 |
| [work/spanning-refinement.md](work/spanning-refinement.md) | 纯理论排除十九点等号，张成焦点至多 18 |
| [work/alpha-code-refinement.md](work/alpha-code-refinement.md) | residual 与重量矩排除 33/34 列，alpha 至多 32 |
| [work/nonspanning-focus.md](work/nonspanning-focus.md) | 非张成焦点至多 25、统一非焦点至少 38 |
| [work/nonspanning-refinement.md](work/nonspanning-refinement.md) | 排除六、七缺点，统一非焦点至少 40 |
| [work/nonspanning-next.md](work/nonspanning-next.md) | 排除八缺点，统一非焦点至少 41 |
| [work/nonspanning-nine.md](work/nonspanning-nine.md) | 排除九缺点，统一非焦点至少 42 |
| [work/alpha-projection.md](work/alpha-projection.md) | 固定 star 的完整行列式投影族不可提升，含 DRAT |
| [work/projection-mix.md](work/projection-mix.md) | 明确混合四重覆盖及其提升否定证书 |
| [work/construction-route.md](work/construction-route.md) | 314 块实例、完整交换族精确极值与局部交换 |
| [work/general-local-trade.md](work/general-local-trade.md) | 全空间删至多四块的交换不可增益，含 DRAT |
| [work/partial-pair-trade.md](work/partial-pair-trade.md) | 双 bundle 部分交换的完整排除与三 bundle 限时记录 |
| [work/construction-escape.md](work/construction-escape.md) | 四个种子与坐标置换像的全部 80640 个双 packing 并集，最大值均为 314 |
| [work/construction-escape-next.md](work/construction-escape-next.md) | 三个一般线性像的 923 候选完整联合模型，315 阈值仍为 UNKNOWN |
| [work/section-diversity.md](work/section-diversity.md) | 全部 C9 不变正则截面的 18 个线性等价类 |
| [work/section-parity.md](work/section-parity.md) | 18 类全部通过秩 834 的合并线性条件，含明确特解 |
| [work/residual-star.md](work/residual-star.md) | 18 类全部存在一个外部点的完整星，含独立验证的 21 线证书 |
| [work/affine-search.md](work/affine-search.md) | 编码比较、600 秒搜索及恢复范围 |
| [work/affine-obstruction.md](work/affine-obstruction.md) | Fourier 二次式的 85 条线性后果、510 位闭包与范围 |
| [work/affine-closure-search.md](work/affine-closure-search.md) | 完整扩张接入 85 条后果，三十秒结果 UNKNOWN |
| [work/affine-relation-symmetry.md](work/affine-relation-symmetry.md) | 85 维关系的通用几何来源、短证书及最少十个轨道生成元 |
| [work/affine-multiplier.md](work/affine-multiplier.md) | 同一 Fourier 行的全部一次字元乘子没有新增低次后果 |
| [work/fiveflat-extension.md](work/fiveflat-extension.md) | 四陪集整数均衡的完整等价编码与三十秒搜索 |
| [work/fourflat-obstruction.md](work/fourflat-obstruction.md) | 四次恒等式导出 274 个新二次方向，联合秩 1574 |
| [work/affine-moment.md](work/affine-moment.md) | 逐点奇数覆盖与次数至多四的完整 Boolean 矩模型 |
| [work/affine-moment-calculation.md](work/affine-moment-calculation.md) | 共享偏移生成器与线性、二次层的通用短来源证书 |
| [work/affine-moment-cubic.md](work/affine-moment-cubic.md) | 三次核的线性算子解释及完整矩系统的次数过滤 |
| [work/affine-moment-multiplier.md](work/affine-moment-multiplier.md) | 新三次矩与旧局部乘子的联合三次秩 13339，没有新增低次后果 |
| [work/affine-cover-parity.md](work/affine-cover-parity.md) | 5376 位选择变量的覆盖 parity 秩 1737 与重量 336 的完整扩张表述 |
| [work/affine-cover-search.md](work/affine-cover-search.md) | 原生 XOR 的三十秒扩张搜索及默认消元规模限制 |
| [work/affine-cover-basis-search.md](work/affine-cover-basis-search.md) | 1737 条等价稀疏原行及一次短诊断：仍被默认列数上限拒用 |
| [work/affine-cover-cli-probe.md](work/affine-cover-cli-probe.md) | 官方 CLI 放开矩阵上限，单次短探测确认 1736×5348 矩阵初始化 |
| [work/global-cover.md](work/global-cover.md) | 全空间奇数覆盖加 381 块的完整模型、独立审查与三十秒 UNKNOWN |
| [work/global-cover-structure.md](work/global-cover-structure.md) | 三个不交块的无损规范与明确传播约束 |
| [work/global-cover-cut.md](work/global-cover-cut.md) | 三块规范完整编码，大覆盖矩阵实际高斯推理后四十五秒 UNKNOWN |
| [work/odd-cover-distance.md](work/odd-cover-distance.md) | 383 奇覆盖与设计的距离至少30，等号交换集中于唯一六维空间 |
| [work/odd-cover-defect.md](work/odd-cover-defect.md) | 最短修复的完整16换14模板、两个十五块族与逐线证书 |
| [work/odd-cover-section.md](work/odd-cover-section.md) | 包含修复模板新14块且排除缺陷块的完整45截面模型 |
| [work/fourflat-multiplier.md](work/fourflat-multiplier.md) | 新33327个乘子的局部关系及至少274个新三次方向 |
| [work/construction-hybrid.md](work/construction-hybrid.md) | 四种子409块池精确最大314，含314个冲突团分割 |
| [work/odd-cover-near-minimum.md](work/odd-cover-near-minimum.md) | 重量 383 奇覆盖的唯一七线超额结构，含纯理论证明 |
| [work/forum-6-followup.md](work/forum-6-followup.md) | 并发论坛贡献：31 个非线性正规形与精确 Boolean 提升 |
| [work/defect-bound.md](work/defect-bound.md) | 第一批 18/38 下界与仿射八点集合的计数路线 |
| [work/source-structure.md](work/source-structure.md) | 锁定源文重建与不同算法的独立复核 |
| [work/finite-model.md](work/finite-model.md) | 有限模型、截面恒等式和等价极值问题 |
| [work/independent-route.md](work/independent-route.md) | 仿射扩张、Fourier 条件与模二筛选的局限 |
| [work/symplectic-packing.md](work/symplectic-packing.md) | 局部极值 36、含完整星时 33，含实例与 DRAT |
| [input/README.md](input/README.md) | 输入版本与来源边界 |

## 复现

从本单元根目录运行，使用 Python 标准库即可：

```sh
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python work/check_geometry.py
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python work/spread_obstruction.py
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python work/independent_probe.py --full-rank
```

候选验证命令及其数据格式见 [有限模型](work/finite-model.md)。验证器没有现成的有效全局候选；通过基础检查不代表设计存在。

已发布一次自足的 [论坛协作讨论](https://github.com/ACACIA0047/ai-forum/discussions/5)，请求独立检查及剩余机制的研究建议；发布与同步记录见研究日志。
