# 覆盖矩阵的官方 CLI 初始化探测

官方 CLI 已解除固定 45 块截面模型的 Gaussian 矩阵列数门槛：唯一短探测实际选中并初始化了 `1736 × 5348` 矩阵，在 0.074 秒内正常返回 UNKNOWN。它沿用 [1737 行原行基](affine-cover-basis-search.md)，不改变可扩展性问题，不提供存在或不存在结论。

## 工具入口

本机可直接运行官方 CryptoMiniSat `5.14.7` macOS ARM64 发行包，无需编译。版本输出给出的提交为 `3c8e228e8a48e41276e8ab039f763daa08d61161`，归档为 [官方发行文件](https://github.com/msoos/cryptominisat/releases/download/release%2Fv5.14.7/cryptominisat5-v5.14.7-mac-arm64.tar.gz)。本次只查阅工具的官方源码、发行包和本机帮助，没有检索研究文献。

| 对象 | 记录 |
| --- | --- |
| 下载归档 | `/private/tmp/cryptominisat5-v5.14.7-mac-arm64.tar.gz`，1,180,385 字节 |
| 归档 SHA-256 | `3e410ed5bf9c030494a94b9a55682e605d25785fb074b80079ea9bc6c203b1cb` |
| 可执行文件 | `/private/tmp/binary-q-fano-cms-cli-5.14.7-arm64/cryptominisat5` |
| 可执行文件 SHA-256 | `b215aa202caf7ac0f172e940fe5c85b35709d53c9d77e3363d79ca453a8e4c3a` |
| 原监控运行器 SHA-256 | `c072a540df153d5a87fc6167df6efafc697c299245eef23a09558bc7321d00fb` |

本机 `--help` 明确提供 `--maxmatrixrows` 和 `--maxmatrixcols`，默认值分别为 2000 和 1000。本次保持行上限 2000，将列上限提高为 6000；这两项均覆盖上次被拒绝的 `1736 × 5348` 矩阵。`--autodisablegauss 0` 表示关闭自动禁用选项，本身不能证明矩阵已被选中或初始化。

## 输入与预算

[扩展 DIMACS](data/affine-cover-cli-init.cnf) 含 8064 个变量、15133 条普通 CNF 子句，以及 1737 条右端为一的原生 XOR；头部为 `p cnf 8064 16870`。每条 XOR 写成 `x1 2 3 ... 0`。该固定版本的解析器去掉 `x`，读取带符号文字，再调用 `add_xor_clause(lits, true)`，因此正文字行的右端为一。[官方解析器](https://raw.githubusercontent.com/msoos/cryptominisat/3c8e228e8a48e41276e8ab039f763daa08d61161/src/dimacsparser.h)

程序将扩展文件重新读回，逐条比对原 CNF 和全部选取的 XOR 行，并检查实际约束总数；这项检查不能交给 CLI，因为该版本只读取和显示头部计数，并不核对输入总数。[同一解析器](https://raw.githubusercontent.com/msoos/cryptominisat/3c8e228e8a48e41276e8ab039f763daa08d61161/src/dimacsparser.h)

扩展文件为 358274 字节，SHA-256 为 `efb1be40d8e763fed043cdf23d1a546cf63a6eea3c26a3286c67fee07688aeb0`。原行基证书 SHA-256 为 `59e7622a54caf76329e4d5c43681b3d23f9b5a0c873bc3cd8b180a7a41b23a7f`；其证明选取的 1737 条原行与全部 2352 条增广 XOR 方程等价。完整输入绑定见 [encoding](data/affine-cover-cli-init.encoding.json)。

唯一探测设置为一线程、`--maxtime 1`、`--maxconfl 1`，外部墙钟预算两秒。旧监控器保持字节不变，由新运行器暂设一秒外部停止阈值，并在 1.5 秒设置监督进程闹钟，为清理保留时间；每个已启动求解进程均经 `finally` 路径终止和回收。原生时间限额属于协作式检查，不能代替外部监控；冲突预算也不是“恰好一次冲突”的硬限制，该版本内部使用严格 `>` 停止判定，应以实际日志统计为准。[官方停止判定](https://raw.githubusercontent.com/msoos/cryptominisat/3c8e228e8a48e41276e8ab039f763daa08d61161/src/searcher.cpp)

## 判据

判定目标矩阵实际完成初始化，要求日志同时记录 `Good matrix` 的目标形状、正的 `Using` 矩阵数和对应 ID 的 `initialized matrix`，还要求运行正常结束。矩阵 ID 可以为零。`Good` 与 `Using` 只证明矩阵选择，不能单独证明完成 Gaussian 初始化；`initialized` 标记位于消元及初始化调整成功之后。[官方矩阵选择](https://raw.githubusercontent.com/msoos/cryptominisat/3c8e228e8a48e41276e8ab039f763daa08d61161/src/matrixfinder.cpp)、[官方 Gaussian 初始化](https://raw.githubusercontent.com/msoos/cryptominisat/3c8e228e8a48e41276e8ab039f763daa08d61161/src/gaussian.cpp)

初始化通过也不说明其在较长搜索中有效传播，或证明原问题可解或无解。本次不启用证明输出，不保存可恢复的原生学习子句、Gaussian 状态或启发式状态。

## 运行记录

输入、CLI 参数和监督退出路径经独立只读审查通过后，唯一探测于 `2026-09-05T21:05:58Z` 启动。源代码 SHA-256 为 `7caef9a1b6e3ba0bcbe5d2e9151281deb8bef1e7c2b11c34ca03aa477ccd5a5d`，运行绑定的 encoding SHA-256 为 `d3382fc7d76b33f0ee3e3f5c9d52340d25ddf287f08003b1d527135701b831b5`。

[实际日志](data/affine-cover-cli-init.log) 只含一轮矩阵初始化，其连续记录为：

```text
c [find&init matx] performing matrix init
c [clean] T: 0.00
c [matrix] Good   matrix  0c [matrix] disabling SLS since matrix is found
   1736 x 5348  density:0.0030  xorlen avg: 15.91
c [matrix] Using 1 matrices recovered from 0 xors T: 0.00 T-out: N
c [gauss] initialized matrix 0
c [gauss] matrix_created: 1
```

其中 `Good` 所在行被 SLS 提示插入，尺寸在下一行；诊断器保留这两条原始行而不丢失形状。末尾还报告同一矩阵 `size: 1736 x 5348`、初始化后密度 0.1521、最终密度 0.1538，及 Gaussian `elim called: 10`；本次 Gaussian 传播和冲突计数均为零。它证明矩阵已进入实际 Gaussian 处理，不能据此推断较长搜索收益。

| 项目 | 实际记录 |
| --- | --- |
| 原始输入 | 15133 条 CNF、1737 条 XOR、8064 个变量，CLI 逐类计数一致 |
| 选取和初始化 | 矩阵 ID 0；`1736 × 5348`；`Using 1`；`initialized matrix 0`；`matrix_created: 1` |
| 上限拒绝 | 无行数或列数拒绝信息 |
| 运行结果 | `s INDETERMINATE`，进程返回码 15 |
| 正常退出 | `stop_reason: null`，`solver_process_reaped: true`，日志包含最终统计及矩阵析构统计 |
| 墙钟时间 | 0.074 秒，低于两秒外部预算 |
| 求解器 CPU 时间 | 日志显示 0.03 秒，按两位小数报告 |
| 最终搜索统计 | 2 次冲突，12 次决策，44 次传播 |
| 采样的监督进程与求解进程 RSS 之和 | 39,862,272 字节；短运行中的采样值，不是真实峰值 |
| 两进程各自峰值之和上界 | 46,825,472 字节；监督进程 36,061,184，已回收子进程最大值 10,764,288 |
| 退出后 PID 检查 | 监督 PID 14763、求解 PID 14765 均不存在 |

该 CLI 的正常 UNKNOWN 返回码为 15：固定提交 `main.cpp` 第 1291–1292 行将 `l_Undef` 映为 15；仅设置 `--zero-exit-status` 才会统一返回 0。本探测没有设置该选项，故返回码 15 与完整未定日志、无外部停止原因和已回收记录共同确认正常完成。[官方退出码定义](https://raw.githubusercontent.com/msoos/cryptominisat/3c8e228e8a48e41276e8ab039f763daa08d61161/src/main.cpp)

RSS 上界使用监督进程与已回收子进程的独立高水位之和，不是同时测得的峰值；子进程高水位还包括监控器调用的 `ps`。完整证据见 [result](data/affine-cover-cli-init.result.json)、[heartbeat](data/affine-cover-cli-init.heartbeat.json)、[终止检查](data/affine-cover-cli-init.termination.json) 和 [单轮标记、退出及哈希核验](data/affine-cover-cli-init.verification.json)。本次没有运行后续 30 秒或 45 秒搜索。

## 可复用接口

[运行器](affine_cover_cli_probe.py) 提供 `write_extended(path, variables, clauses, xors)` 和 `read_extended(path)`，只处理本任务所需的正文字、右端为一的 XOR。它还提供 `run_monitored_cli(command, prefix, native_seconds, outer_seconds)`，复用已固定的监控器，并要求调用时没有既存实时时钟闹钟。`matrix_diagnostics(log, expected_shape)` 提取矩阵选择和初始化标记；调用者仍须结合正常完成记录解释这些标记。此版本按整份日志的矩阵 ID 关联标记，若多轮寻找矩阵复用 ID，布尔结果可能跨轮关联；本次最终判读还需人工确认只有一轮，而较长运行应按每轮最近的 `Good` 记录重新关联。

较大模型需要另行配置尺寸与预算并独立审查；本运行器的命令行入口没有自动延续长搜索的分支。
