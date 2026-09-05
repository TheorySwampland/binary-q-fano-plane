# 仿射扩张编码比较

本轮改进了固定超平面配置的完整扩张求解：实现紧凑 exactly-one 编码、完整平移规范化、完整整数 Fourier 平衡，以及带资源监控和恢复记录的求解器。三次三十秒比较与随后一次六百秒、不写 DRAT 的紧凑编码构造搜索全部返回 UNKNOWN。完整比较见 [汇总记录](data/affine-summary.json)，长跑最终状态见 [affine-product-600.result.json](data/affine-product-600.result.json)。

没有构造二元 \(q\)-Fano plane，也没有据这些限时运行证明候选不可扩张。研究问题与权限来自已重新完整阅读的 [ENTRY.md](../ENTRY.md)。仿射等价式及 Fourier 推导见 [独立仿射路线](independent-route.md)。本轮未检索外部研究文献。

## 固定候选与变量

使用前述文档的第一显式配置：在

\[
H=\mathbb F_{64}=\mathbb F_2[g]/(g^6+g+1)
\]

中，取 \(B=\operatorname{span}_{\mathbb F_2}\{1,g,g^4\}\)，将七个九块 spreads 中对应剩余类 \(j=0,\ldots,4\) 的五个并在一起。得到四十五块、每点度五且任意两块至多交一点的配置 \(\mathcal C\)。第二坐标实例与它线性等价，本轮不重复搜索。

未被 \(\mathcal C\) 覆盖的二维方向共有 \(336\) 个，每个方向有十六个仿射陪集。因此始终保留 \(5376\) 个主变量 \(v_{L,A}\)，表示是否选择方向 \(L\) 的陪集 \(A\)。

精确覆盖对象是 \(336\) 个方向与 \(2016\) 个无序点对，共 \(2352\) 个。每个对象恰对应十六个主变量；每个对象必须恰选一个。全部编码都保留这组完整约束，且没有要求扩张具有候选配置的任何自同构。

## 编码变体

### 两两排斥

对十六个变量 \(x_1,\ldots,x_{16}\)，使用一条至少选一子句和 \(120\) 条两两排斥子句。全部对象给出 \(284592\) 条子句；加上本轮的十三条平移规范子句后，共 \(284605\) 条，变量数仍为 \(5376\)。

### 四乘四紧凑编码

将十六个变量排成 \(4\times4\) 网格。引入四个行变量和四个列变量，每个主变量分别蕴含其行与列变量。行变量之间、列变量之间各施加两两至多一个，最后保留主变量的至少选一子句。

若两个不同主变量同时为真，它们的行或列必不同，违反相应排斥；反过来，任意单个主变量为真都能延拓为满足辅助变量约束的赋值。因此投影回主变量后，恰好是 exactly-one。

每个对象使用八个辅助变量与

\[
32+6+6+1=45
\]

条子句。完整模型有 \(24192\) 个变量、\(105853\) 条子句。脚本也实现 ladder 编码作完整性测试；其每个对象同为四十五条子句，但需要十五个辅助变量，所以本轮实测采用辅助变量更少的网格编码。

### 整数 Fourier 平衡

在紧凑编码上增加冗余约束。对每个方向 \(L\) 及非零 \(a\in L^\perp\)，加入共享字符位

\[
z_{a,L}=a(x_L)\in\{0,1\}.
\]

每个方向有十五个这样的字符，所以共有 \(5040\) 个新变量。所选陪集 \(A=x_L+L\) 的字符值恒定；十六个选择各自蕴含对应的 \(z_{a,L}\) 值，并增加正负字符各八个选择的反向至少选一链接。每个字符位在该方向的三个非零 \(d\) 的方程中共享。

对 \(a\ne0\)、\(d\in\ker a\setminus\{0\}\)，完整整数平衡为

\[
\sum_{\substack{L\in\mathcal R\\d\in L\le\ker a}}z_{a,L}
=5-r_{\ker a}(d).
\]

参与项数恰为右侧的两倍，因而这是真正的整数一半约束，而非模二弱化。以全部禁止超过目标的子句及全部要求至少达到目标的子句编码，得到 \(1953\) 行；行大小分布是：

| 项数 | 行数 |
| --- | ---: |
| 4 | 54 |
| 6 | 468 |
| 8 | 1107 |
| 10 | 324 |

这部分增加 \(365256\) 条子句，完整模型共 \(29232\) 个变量、\(471109\) 条子句。其无损性来自已经证明的 Fourier 等价式，而非从有限样本推断。

## 完整平移规范

旧试算只把第一个方向 \(L_0\) 的所选陪集固定为线性陪集 \(L_0\)，剩余四元平移群尚未消除。

本轮再选择一个与 \(L_0\) 交为零的允许方向 \(L_1\)。固定第一陪集后，剩余平移为 \(t\in L_0\)。这个四元群在 \(H/L_1\) 的十六个陪集上自由作用，每个轨道有四个元素。每个轨道仅保留按点序列排列的最小陪集，因此禁止另外十二个选择。

总共添加一条固定首陪集的单位子句与十二条第二方向排除子句。对任意前两个陪集选择，恰有一个平移满足这些规范；脚本检查了全部 \(16^2=256\) 种选择。于是每个六十四元全局平移轨道恰保留一个解。对应于 \(V=H\oplus\langle e\rangle\) 的变换固定 \(H\) 逐点，故不改变内部配置。

## 三十秒比较

实现为 [affine_search.py](affine_search.py)，只使用 Python 标准库和本机 CaDiCaL \(3.0.1\)。三次比较顺序运行，每次只有一个求解器，均开启 DRAT 写出以便出现 UNSAT 时立即检查。

| 编码 | 变量 | 子句 | CNF 字节 | 总 conflicts | 总 propagations | 合并 RSS 峰值 | 未完成 DRAT 字节 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 两两排斥 | 5376 | 284605 | 4020346 | 560616 | 193526210 | 379191296 | 122428594 |
| 四乘四紧凑 | 24192 | 105853 | 1642643 | 447427 | 283542263 | 257458176 | 75534645 |
| 紧凑加 Fourier | 29232 | 471109 | 13526729 | 150618 | 176996411 | 480362496 | 51475873 |

三者退出码均为零，witness 文件均记录 UNKNOWN。conflict 和 propagation 数是求解器总统计，不是解空间覆盖率；不同编码下也不能据这些数值断言哪一个更接近构造或反证。

原始记录分别为 [两两排斥](data/affine-compare-pairwise-30.result.json)、[紧凑编码](data/affine-compare-product-30.result.json)、[Fourier 编码](data/affine-compare-fourier-30.result.json)。初版统计解析误将缩进的局部 walk 计数当成总 conflicts，已通过只读取顶层统计修正并重新解析原日志；没有因此重跑求解，CNF 与求解状态未改变。

选择紧凑编码长跑的依据是更小的初始 CNF 和本次最低内存占用；没有把这个资源比较当作可满足性的证据。Fourier 增加了完整必要关系，但本轮额外开销没有换来可认证结果。

## 六百秒构造搜索

在相同紧凑模型上进行一次六百秒搜索，按研究负责人授权关闭 DRAT，以免未完成 trace 的持续写出和体积限制截断构造搜索。求解进程由监督程序独占管理，运行记录、完整日志与 heartbeat 均以 affine-product-600 为前缀。

该次运行正常触及求解器时间限额，耗时 \(600.067\) 秒，返回码为零，witness 记录 UNKNOWN；监督程序与求解器均已停止。合并 RSS 峰值为 \(354467840\) 字节，产生 \(7015555\) 次 conflicts、\(35171256\) 次 decisions 和 \(4728262944\) 次 propagations。固定变量数 \(174\) 与消元变量数 \(9467\) 与三十秒紧凑运行相同；本轮没有由这些统计展示出可持久恢复的确定性解空间缩减。

最终状态、统计及文件哈希见 [长跑结果](data/affine-product-600.result.json)。后续若返回 SAT，必须恢复 \(381\) 个三维块的基并通过 [独立全局验证器](finite_geometry.py)；若返回没有证书的 UNSAT，只作为需要另行证明检查的线索。超时与资源停止都不作不存在性结论。

## 资源与状态核验

监督程序每半秒查询本次求解器及自身的 RSS，总和达到 \(950000000\) 字节就终止，以给一 GB 预算留出余量。证明文件每十分之一秒检查，超过 \(250000000\) 字节立即停止。操作系统拒绝设置硬 RSS 限额，因此这里采用实时监控终止；不把轮询描述为操作系统级瞬时硬上限。

读取自身子进程 RSS 需要沙箱提升权限，已由自动审批允许。没有扩大到其他任务进程的查询。当前命令直接调用单个 CaDiCaL 或单个 drat-trim，不使用压缩辅助进程；记录了进程组号，但监控与终止只针对这里实际启动的直接子进程。

CaDiCaL 的退出码 \(10/20/0\) 分别用于 SAT、UNSAT、未决分支。由于使用了 -w，状态可能只出现在 witness 文件，不能要求 stdout 日志同时包含状态行；实现已经修正。SAT witness 缺失、损坏或独立验证失败会保留错误记录，不会被标为构造。

另用单变量 SAT 与 UNSAT 实例实际复核了这个状态分支：两者日志均没有状态行，witness 分别含 SATISFIABLE 与 UNSATISFIABLE，退出码分别为 \(10\) 与 \(20\)；微型 UNSAT 的 DRAT 经 drat-trim 独立核验。记录见 [运行分支检查](data/affine-runtime-check.json)。这只检查基础设施，不是候选扩张的可满足性证据。

用于编码的有限自检包括：对三种 exactly-one 编码穷尽至多六个输入变量的全部 \(126\) 种赋值，并穷尽辅助变量；对至多十个输入变量的一半约束检查全部 \(2047\) 种赋值。网格编码、平移规范、字符变量链接和整数平衡另经子智能体纯阅读独立复核。

## 恢复与证据保存

每次正常求解结束请求 CaDiCaL 写出简化 CNF 及 extension stack。根据本机安装的 cadical.hpp 对 write_dimacs 和 WitnessIterator 的说明，简化 CNF 包含当前不可冗余约束；它与 extension stack 中的约束合在一起，与原式逻辑等价。仅使用简化 CNF 的模型，可能还需要用旧 extension 修复原变量，因此不能直接当成完整仿射解。

脚本提供恢复生成步骤：先核对原 CNF、简化 CNF、extension 的大小与 SHA-256，再核对 DIMACS 子句数和 extension 记录语法，将 extension 的每个 clause 部分重新并入简化 CNF。这样恢复原变量上的等价约束，而不是直接解释尚未延拓的模型。本轮已对三十秒紧凑运行成功生成恢复 CNF，共 \(24192\) 个变量、\(217005\) 条子句，其中 \(78352\) 条来自 extension。记录见 [恢复元数据](data/affine-restore-product-30.restore.json)。

恢复有两个明确限制：

* 它保留等价问题及已写出的约束，不保留被删除的冗余学习子句、重启状态或启发式状态；不能称为逐指令继续原搜索。
* 对恢复 CNF 的 UNSAT 证书，并不自动构成对原 CNF 转换过程的独立证明。需要另行核验原式到 checkpoint 的证明连接，或在原式上重跑并检查完整证书。SAT 仍以原问题的独立全局验证为准。

外部强制终止可能留下不完整文件，因此恢复生成拒绝外部内存、体积或 wall guard 停止的记录；只接受正常返回且哈希与语法检查通过的状态。

三次 UNKNOWN 的大型未完成 DRAT、四次运行的简化 CNF 与 extension，以及生成检查和恢复检查的辅助 CNF，已移入本机临时目录 /private/tmp/binary-q-fano-affine-trace/。结果 JSON 与汇总记录保存原运行路径、现存路径、大小与哈希；它们不是已验证否定证书，不纳入 Git 提交。恢复已有搜索进度需要这些归档仍存在；即使临时目录被清理，也可由脚本与固定候选重新生成原始问题，但不能仅凭哈希恢复被清理的搜索状态。

## 复现

从仓库根目录生成和比较，标签必须使用尚不存在的新名称，以免覆盖证据：

~~~sh
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/affine_search.py --mode pairwise --tag <fresh-tag> --seconds 30
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/affine_search.py --mode product --tag <fresh-tag> --seconds 30
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/affine_search.py --mode product-fourier --tag <fresh-tag> --seconds 30
~~~

只生成公式时加 --generate-only，不启动求解器，也不需要进程监控权限。较长构造搜索：

~~~sh
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/affine_search.py --mode product --tag <fresh-tag> --seconds 600 --no-proof
~~~

从完整 checkpoint 生成恢复公式，不启动新的搜索：

~~~sh
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/affine_search.py --restore-checkpoint research/binary-q-fano-plane/work/data/affine-compare-product-30.result.json --tag <fresh-tag> --generate-only
~~~

重新检查已保存返回码、日志、witness 与必要时的全局 SAT 验证，不重跑搜索：

~~~sh
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/affine_search.py --review-result research/binary-q-fano-plane/work/data/affine-product-600.result.json
~~~

本轮改进是可审查、可恢复问题的求解基础设施及实际编码比较。尚未得到固定候选的可认证扩张或不可扩张结论，更没有覆盖所有可能超平面配置。
