# 新四十五块截面的完整扩张模型

**这一个新截面的唯一扩张运行得到 UNKNOWN：证明文件达到采样阈值，阶段在 15.773 秒结束，未完成配置的 20 秒原生墙钟预算。** 未取得 SAT 模型或 UNSAT 结论，没有运行证明检查。

本模型只研究 [新构造的四十五块截面](data/odd-cover-section-construction.json) 能否扩张为七维空间的完整 381 块设计。截面包含指定十四块、排除原块 B，并有十五个 focal points；它与此前十八个 C9 截面代表不同。模型与原行展开证书已通过独立核验，但该截面的可扩张性仍未决定。

## 原空间与精确覆盖

固定 \(H=\mathbb F_2^6\le\mathbb F_2^7\)，把外部点写为 \(e+x\)，其中 \(e=64\)、\(0\le x<64\)。截面 \(\mathcal C\) 的四十五块覆盖 \(H\) 内的 \(315\) 条二维线，剩余方向集 \(\mathcal R\) 有 \(336\) 条线。任何扩张中，每个 \(L\in\mathcal R\) 必对应唯一外部块

\[
B_L=L+\langle e+x_L\rangle,
\qquad x_L\in H/L.
\]

每个方向有十六个陪集，因此共有 \(5376\) 个主变量。外部两点 \(e+x,e+y\) 唯一确定一条不在 \(H\) 内的二维线，故还需恰好覆盖全部 \(\binom{64}{2}=2016\) 个外部点对。模型包含 \(336+2016=2352\) 个 exactly-one 条件，每个恰有十六个候选。

每个十六元 exactly-one 使用 product 编码：一个十六元正子句、三十二个候选到行列的蕴含子句、十二个行列互斥子句，共四十五子句和八个辅助变量。因此原始精确覆盖部分有 \(105840\) 子句、\(24192\) 变量。它已经是固定截面的完整扩张条件；以下添加的 G 行都是其必要推论，不施加新对称性假设。

[程序](odd_cover_section_extension.py) 直接读取两个新输入文件，重新检查四十五块的无重线和每点度五，生成其残余方向及全部原始 cells。它还重新生成 P/G 并逐行核对 [新奇偶记录](data/odd-cover-section-parity.json) 的全部 \(3906\) 个增广行。没有调用旧的 `affine_search.geometry()`；仅复用通用的 exactly-one、CNF 写入和平移规范函数。

## 平移规范与商坐标

对任意 \(t\in H\)，剪切变换 \(e+x\mapsto e+x+t\) 逐点固定 \(H\)。所以它保持任意给定截面，而不需要截面自同构。先固定第一个残余方向的零陪集，再用该方向内剩余的四个平移规范一个不交方向的陪集，共十三个单位子句。

在当前新截面的字典序中，两个方向分别是索引 \(0\) 的 \(\{1,32,33\}\) 和索引 \(16\) 的 \(\{2,16,18\}\)。第二方向允许的陪集索引为 \([0,2,4,6]\)。每个初始陪集对恰有一个平移满足规范；程序检查全部 \(256\) 个初始陪集对。该数并非群轨道数：六十四元平移群在这些有序对上有四个轨道。

每个 \(H/L\) 的四维补基完全沿用新奇偶记录的坐标，产生 \(1344\) 个偏移位，编号 \(24193\ldots25536\)。对每个候选变量 \(c\) 及其四位标签，添加四个 \(c\Rightarrow\text{匹配位}\) 子句及一个反向的 \(\text{四位全部匹配}\Rightarrow c\) 子句，总共 \(26880\) 条。由此基础 CNF 有 \(25536\) 变量和 \(132733\) 子句。

## 原始 G 行的选择与证书

这里 P 是原点 Fourier parity 的 \(1953\) 条原始行，G 是四维截面偏移和的 \(1953\) 条原始行。新截面的秩为

\[
\operatorname{rank}P=733,
\qquad \operatorname{rank}G=440,
\qquad \operatorname{rank}(P+G)=811.
\]

三套系统均相容；合并系统在平移规范前剩余 \(1344-811=533\) 个仿射自由位。这里没有移用旧截面的八十五条密集下降关系。

原始精确覆盖蕴含全部 P。固定 \(d\ne0\) 并投影到 \(H/\langle d\rangle\)，经过 \(d\) 的十六个所选仿射平面给出三十二点的完美匹配。对满足 \(a(d)=0\) 的非零字符 \(a\)，在方向不属于 \(\ker a\) 的边上字符和相消；其余边的字符必须均衡。因此，记 \(r_F(d)\) 为 \(F=\ker a\) 内部块经过 \(d\) 的数量，则

\[
\sum_{d\in L\le F}a(x_L)=5-r_F(d)
\quad\text{于整数中；模二即为 P。}
\]

G 同样适用于任意合法截面。固定四维 \(E\le H\)，令 \(c_E\) 为 \(E\) 中的内部块数。每个外部五维空间 \(E+\langle e+v\rangle\) 在完整设计中恰含五块，故 \(H/E\) 四个陪集各收到 \(5-c_E\) 个偏移。四个陪集向量之和为零，给出

\[
\sum_{L\le E}(x_L+E)=0,
\qquad
\sum_{L\le E}a(x_L)=0
\quad(a\in E^\perp).
\]

这一推导与 [四维截面的通用解释](affine-relation-symmetry.md) 相同，不使用 C9 对称性。

程序先对全部原始 P 建增广行基，再按原始 G 的系数重量及原始索引排序，选取模 P 独立的七十八条**原始** G 行。编码保留这些原行，而不是消元后的密集余行。证书的固定坐标为“全部 \(1953\) 条原始 P，加上七十八条所选原始 G”；对每条原始 G，分别保存两个来源掩码，并实际检查包括 RHS 在内的完整 XOR 恒等式。

因此，在原始精确覆盖及偏移连接成立时，选中七十八条 G 等价于加入全部 G。增广行最低位始终为 RHS，避免仿射常数在消元或展开时丢失。

## 纯 CNF 与验证边界

同时保存基础 CNF 与七十八条 XOR 的 JSON 表示，以及将这些 XOR 等价展开后的完整纯 CNF。重量 \(w\) 的一条 XOR 使用 \(w-2\) 个链辅助变量及 \(4w-6\) 个子句；每个链节点表示前一个累积值与下一位的 XOR，最后两位按原 RHS 加相等或不等约束。该展开便于以后直接使用 CaDiCaL 及 DRAT 检查器。链的辅助变量编号也单独保存。

所有输入、依赖源码、几何映射、原行展开证书及编码产物都由 SHA256 绑定。程序拒绝覆盖已有前缀，没有调用求解器的入口。本轮预算为两 CPU 秒和 \(150\) MB RSS；设 OS 两秒 CPU 硬限及提前 CPU 守卫，内存用准备阶段边界的高水位检查，停止阈值 \(145\) MB，不声称设置了 OS 常驻内存硬限。

未来若取得 SAT，专门验证函数会重查文件绑定、全部 \(2352\) 个原始 exact-cover cells，并将所选 \(336\) 个外部块与四十五个内部块重建为原七维空间的 \(381\) 个基，调用 `finite_geometry.verify_blocks` 逐线验证。仅满足辅助变量编码不构成存在性证书。

未来若取得 UNSAT，只有经过独立证明检查，才可排除**这一个固定新截面**的扩张。UNKNOWN、资源停止或未核验的求解器响应均不能排除该截面，更不能排除一般二元 \(q\)-Fano plane。

## 准备记录

独立静态审查通过后，仅执行一次构建，正常完成。实际 CPU 用时 \(0.443300\) 秒，墙钟 \(0.444428\) 秒，峰值 RSS \(45350912\) 字节；全部低于模型准备预算。该构建阶段没有调用初始化诊断、SAT 或证明检查。

| 编码部分 | 变量数 | 子句数 |
| --- | ---: | ---: |
| 原覆盖、平移规范及偏移连接 | 25536 | 132733 |
| 七十八条 G 的 XOR 链增量 | 1482 | 6084 |
| 完整纯 CNF | 27018 | 138817 |

所选原始 G 的位重量及条数为 \(16:29,20:21,23:4,24:6,25:4,27:1,28:6,29:2,32:4,37:1\)。全部 \(1953\) 条 G 的增广恒等式已在这次构建内逐条检查。源码 SHA256 为 `76cf027dec40fa142e08275827d23d27a661718c6ee630f3787bfac08bffb7ff`。

主要产物为 [完整 CNF](data/odd-cover-section-extension.cnf)、[基础 CNF](data/odd-cover-section-extension.base.cnf)、[原始 G 展开证书](data/odd-cover-section-extension.basis-certificate.json)、[原行 XOR](data/odd-cover-section-extension.xor.json)、[XOR 链映射](data/odd-cover-section-extension.xor-chain.json)、[新几何及原始覆盖单元](data/odd-cover-section-extension.geometry.json)，以及绑定全部 SHA256 的 [准备记录](data/odd-cover-section-extension.encoding.json)。完整 CNF 的 SHA256 为 `6dbd2fa55106883f7a2010a081304b9e12f230631de6d340df3cb3b428bc3ea2`，大小 \(2256116\) 字节。

复现构建时必须选用一个没有任何既有产物的新前缀：

~~~sh
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/odd_cover_section_extension.py --prefix <fresh-prefix>
~~~

未来 SAT 文件的原空间验证入口为：

~~~sh
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/odd_cover_section_extension.py --prefix <prepared-prefix> --validate-witness <sat-witness> --validation-prefix <fresh-validation-prefix>
~~~

以上命令仅说明模型准备和 SAT 验证的入口。此次实际求解结果为 UNKNOWN，未进入 SAT 验证，也没有自动后续运行。

构建后的 [独立审查记录](data/odd-cover-section-extension.review.json) 已核对所有输入、源码、产物哈希和两份 CNF 的逐行格式，并确认完整 CNF 原样保留全部基础子句。审查者另外直接使用保存的原始 P/G 和来源掩码，逐条核验全部 1953 个增广恒等式及七十八条 XOR 的坐标与 RHS；此项唯一核验耗 0.137040 CPU 秒，峰值 RSS 25640960 字节。它没有重做消元、几何生成、建模或搜索。该记录保存的是执行前的 PREPARED 状态；实际运行另有独立结果文件。

## 单次运行包装器

[运行包装器](odd_cover_section_extension_run.py) 的默认入口只保存配置，不调用求解器。它绑定已冻结完整 CNF、几何、原行展开、XOR、准备记录、原始新截面与奇偶数据，以及全部相关源码和两个已安装工具的二进制哈希。研究负责人在独立审查通过后，使用 `--run-prepared` 执行了下述唯一实际运行。

该入口最多启动一次单线程 CaDiCaL，命令原生时限 `-t 20` 是墙钟时间，阶段外层预算为 25 秒。只有求解器正常返回 20、没有外部停止理由、进程已回收且证明文件存在，才启动一次 `DRAT-trim -t 20`，检查阶段同样采用 25 秒外层预算。每阶段看门狗在 24 秒停止，监督器在 24.5 秒报警并进入清理；它们不是跨全部验证工作的总时限。

监督器及子进程合计 RSS 预算为 400 MB，采样停止阈值 380 MB。求解阶段每次资源采样还检查 DRAT 文件，达到 50 MB 时停止并回收进程。采样约每 0.5 秒一次，内存、证明文件及墙钟可能在采样和清理期间越过停止阈值；这些均不冒称 OS 硬限。

包装器仅复用已审 `odd_cover_section_run.run_stage`，通过一个明确的 `finally` 恢复临时改变的六个配置量。旧阶段内部另行恢复公共内存常量、采样器、监控时限及报警处理器。没有调用旧局部模型的 `run()` 或它的结果分类逻辑。

运行前拒绝任何已有保留输出，并以 `O_CREAT|O_EXCL` 原子占用唯一运行记录。原生模型、日志、心跳、进程 ID、回收状态、实际 CPU/RSS 与局部 DRAT 文件均保留；异常出口只记录未完成，不形成数学结论。没有预先求解探针、自动重试或原生搜索状态恢复。

异常报告区分阶段尝试与已有持久 PID 证据。若首次心跳写入失败，可能只能确认发生一次阶段尝试，不能从零个已记录 PID 推断没有启动子进程；若最终产物哈希或汇总写入失败，完整汇总也可能缺失。独占运行记录仍阻止重试，数学结论不会因此被认证，已审监控器的回收逻辑保持有效。

SAT 分支在保留原始模型哈希的同时调用前述原空间验证。正常 UNSAT 的证明在检查前后必须哈希一致；只有 DRAT-trim 正常返回零且输出完整的 `s VERIFIED` 行，才设置 `fixedsection_nonextendible`。该字段只排除此固定新截面的扩张，不是全局不存在性或全部距离三十修复的排除。

默认准备入口执行一次，生成 [运行配置](data/odd-cover-section-extension.run-config.json)；准备时没有创建运行占用、求解或检查文件。包装器源码 SHA256 为 `c41942d214fcdb05d188cef7e7a4d86e9cc4d5ca3c5f379a19ba13d17e686139`，配置 SHA256 为 `e00d42e561287162eb89579c3210e26eab01d28eabc38c46d78fc0e0ce6b29b1`。

[包装器独立审查](data/odd-cover-section-extension.run-review.json) 已通过。一次假分支测试覆盖十八个结果与异常分支、九项实际配置及漂移检查，以及十二个保留输出的逐项拒绝，耗 0.114855 CPU 秒、峰值 RSS 36634624 字节。测试全程禁止 `subprocess.Popen`，实际调用数为零；没有重做几何、建模或旧监控器的进程测试。执行前审查时，配置绑定的十五个源码、十个输入和两个二进制文件均保持原哈希，真实运行输出尚不存在。

以下是本次唯一实际调用的入口。独占运行记录现已存在，包装器会拒绝重复调用：

~~~sh
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/odd_cover_section_extension_run.py --run-prepared
~~~

## 实际运行与终态审查

研究负责人于 2026-09-05 23:08:21 UTC 启动一次有资源监控的运行，监督器 PID 为 82661，求解器 PID 为 82663。采样发现 DRAT 文件已达 50577408 字节，超过 50000000 字节停止阈值，触发 `ProofSizeStop` 并回收求解器。最终证明文件为 50581775 字节，比触发样本多 4367 字节；这是采样与清理之间允许的增长，不是一个硬文件大小界。

| 运行量 | 实际记录 |
| --- | ---: |
| 配置的 CaDiCaL 原生墙钟预算 | 20 秒 |
| 阶段总耗时 | 15.773 秒 |
| 包装器总耗时 | 15.774771 秒 |
| 原生日志 CPU / 墙钟 | 15.69 / 15.76 秒 |
| 含资源采样的子进程 CPU | 15.932386 秒 |
| 监督器 CPU | 0.065344 秒 |
| 采样合计 RSS 峰值 | 276955136 字节 |
| 已记录阶段的分开高水位之和 | 289128448 字节 |
| 求解器 / 检查器调用次数 | 1 / 0 |

阶段耗时是停止和回收完成时的总耗时，不是阈值触发的精确时间戳。心跳中的 `updated_utc` 来自此前一次成功采样，也不能当作触发时刻。内存和墙钟限制没有导致这次停止；停止原因明确为证明文件采样阈值。

原始心跳将停止记为 `supervisor_exception`，同时保留 `ProofSizeStop` 文本；阶段记录将同一事件规范为 `proof_size_limit`。二者一致，均未被改写。原生日志尾部虽有 `c exit 0`，其后明确重新抛出 SIGINT；最终系统返回码为 `-2`，不能解释为正常成功或 UNSAT。原始模型文件内容仅为 `c UNKNOWN`。

最终统计为 234115 次冲突、719977 次决策、187250553 次传播、4756 次重启。没有产生可验证的 381 块候选，没有进入 DRAT 检查；`complete_global_design_verified`、`fixedsection_nonextendible`、全局不存在性及全部距离三十修复排除标志均为假。

[原始运行结果](data/odd-cover-section-extension.run-result.json)、[阶段结果](data/odd-cover-section-extension-solve.result.json)、[心跳](data/odd-cover-section-extension-solve.heartbeat.json)、[日志](data/odd-cover-section-extension-solve.log) 和 [局部 DRAT 文件](data/odd-cover-section-extension-solve.drat) 均保持原样。局部 DRAT 的 SHA256 为 `936c8fce80b7dd2bb2d63a914524dda473feb484c8637872188c61ceaff47c14`；它不是已经核验的 UNSAT 证书，也没有原生搜索状态可恢复。

随后研究负责人用进程查询确认 PID 82661、82663 均不存在；返回码为 1、输出为空。该结果与监控器的 `solver_process_reaped=true` 一并保存于 [终止记录](data/odd-cover-section-extension.termination.json)，明确注明查询来自研究负责人的执行结果。审查者没有重复运行进程查询或任何求解器。

[实际终态审查](data/odd-cover-section-extension.actual-review.json) 逐项重查十五个源码、十个输入、两个二进制及全部原始运行产物的字节数和 SHA256；全部匹配冻结记录。另一位审查者独立核对小型日志与结果文件，也确认上述 UNKNOWN 分类及零次检查器调用。全部实际运行 JSON 保持原样；局部 DRAT 仅作流式哈希核对，没有移动、压缩或调用证明检查器。

当前结论仍是：这个固定新截面的扩张问题未决。这次证明阈值中止不排除该截面，也不能用于一般二元 q-Fano plane 不存在性或全部距离三十修复的排除。
