# 原生 XOR 的完整仿射扩张搜索

本轮把 [覆盖奇偶模型](affine-cover-parity.md) 交给原生支持 XOR 的 CryptoMiniSat，以固定四十五块截面的完整扩张为目标，唯一一次三十秒运行返回 **UNKNOWN**。输入有 \(8064\) 个变量、\(15133\) 条 CNF 子句和 \(2352\) 条原生 XOR 方程；没有把 XOR 展开成 CNF 链。

日志揭示一个具体限制：默认配置因矩阵行数过多而禁用了 Gaussian 矩阵推理，因此本次运行不能用来评价启用 Gaussian 后的效果。没有得到候选，也没有不可扩张结论。

## 完整模型

沿用原始 \(5376\) 个仿射陪集候选变量。对每个残余方向的十六个候选，保留 product exactly-one 编码；加入原先已经验证的完整平移规范。每个外部点对的覆盖次数要求为奇数，同时把 \(336\) 条由方向 exactly-one 蕴含的奇偶式显式交给原生 XOR 引擎。

| 分量 | 数量 |
| --- | ---: |
| 原始候选变量 | 5376 |
| 方向 product exactly-one 辅助变量 | 2688 |
| \(336\) 个方向 exactly-one 的 CNF 子句 | 15120 |
| 完整平移规范单位子句 | 13 |
| 方向 XOR 行 | 336 |
| 外部点对 XOR 行 | 2016 |

每条 XOR 有十六个正变量，右端为真。输入逐项匹配此前已审查的 \(2352\) 行矩阵，并与 `affine_search.geometry()` 重建的原始几何 cells 完全一致。

完整性的关键是固定总数：方向 exactly-one 选择 \(336\) 个四点仿射平面，共产生 \(336\cdot6=2016\) 个点对关联。若全部 \(2016\) 个点对都被覆盖奇数次，则各至少一次，总数迫使各恰好一次。因此本模型与原外部点对 exact-cover 模型等价，未要求解保有非平凡自同构。

CNF 输入为 \(220560\) bytes，XOR 输入为 \(185154\) bytes。准备阶段只耗 \(0.031842\) CPU 秒、\(0.032862\) 墙钟秒，峰值 RSS 为 \(38436864\) bytes。

独立审查逐项重建全部 \(15133\) 条 CNF 以及平移规范，并核对全部 \(2352\) 条 XOR、版本与输入哈希。另一位审查者核对原生 API、约束装载、SAT 验证流程及监督器修订，最终全部通过。详见 [覆盖奇偶与原生模型审查](affine-cover-parity-review.md)。

## 原生接口与运行边界

本机工具已单独验证 `pycryptosat==5.14.7` 的小型 XOR SAT/UNSAT 接口。本次 worker 在导入后核对版本及实际扩展库 SHA-256：

```text
6b5a03f8f78b40ccb194f7d24cf89212757d94a65c82e25f869259c9befaf487
```

模型使用 `add_clause(...)` 与 `add_xor_clause(row, True)` 装载。原生求解器只初始化一次，并且只调用一次 `solve`，设置 `threads=1`、`time_limit=30`、`verbose=3`。是否在本次输入上实际执行 Gaussian 消元，以原始日志为依据。

求解在独立 worker 进程中运行，外层监督器保存两个真实 PID，每半秒通过 `ps` 读取两者合计 RSS。合计 RSS 达到 \(950000000\) bytes 时停止；绝对内存预算为 \(1000000000\) bytes。内置限时三十秒；若外部墙钟达到三十三秒仍未返回，监督器发送 SIGINT，至多等待 \(0.15\) 秒后升级 SIGTERM，再等待 \(0.15\) 秒后强制终止，保留三十五秒外层预算余量。

每次 `ps` 采样另有 \(0.5\) 秒超时。worker 的完整生命周期位于 `try/finally` 中，包括心跳写入异常或 `KeyboardInterrupt` 在内的监督器退出都会终止并回收 worker。已注入一次“启动子进程后立即写心跳失败”的异常，确认异常继续向外传播且实际测试子进程被终止回收；该检查没有调用 SAT，见 [退出路径检查](data/affine-cover-search-native-30.monitor-verification.json)。这次监督器源代码修订及新旧哈希记录在编码 JSON 的 `source_amendments` 中，CNF 与 XOR 输入未变。这里的时间描述是 watchdog 配置与预算，实际运行耗时另行记录。

本轮关闭证明输出。UNSAT 响应在没有独立证明检查时只能记录为待查线索，UNKNOWN 不给出存在性或不存在性结论。

## 本次运行结果

监督器总墙钟耗时为 \(30.820\) 秒，原生 `solve` 调用的墙钟耗时为 \(30.725789\) 秒、CPU 耗时为 \(30.634159\) 秒；worker 总 CPU 时间为 \(30.656120\) 秒。合计峰值 RSS 为 \(307806208\) bytes，没有触及内存或外层 watchdog 停止线。原生接口返回 UNKNOWN，worker 正常退出，返回码为零。

实际 supervisor PID 为 \(99115\)，worker PID 为 \(99117\)。完成后单独用 `ps` 核查两者均已退出，见 [终止记录](data/affine-cover-search-native-30.termination.json)。完整诊断保存在 [结果 JSON](data/affine-cover-search-native-30.result.json)、[worker 结果](data/affine-cover-search-native-30.worker-result.json) 和 [原始日志](data/affine-cover-search-native-30.log)。

日志共八次报告矩阵使用情况，每次都为零。预处理后得到的 \(2351\times5348\) XOR 矩阵被报告为行数过多，因而没有用于 Gaussian 矩阵推理。这是实际日志事实，不是从运行时间推测。模型本身仍等价完整扩张；此次没有真正检验原生 Gaussian 矩阵推理对这个模型的作用。

一个具体可检验的后续准备是利用已经证明的 \(1737\) 秩，选取 \(1737\) 条独立的原始 parity 行作为同一线性系统的基，而不是保留全部 \(2352\) 行。选择成功消元时插入的原始行可以保留每行十六个变量的稀疏性。这一改动需要保存原行选择与等价性证据，并在新的运行中再次检查 Gaussian 是否实际启用；本次没有追加运行。

## 候选验证与状态保存

若原生接口返回 SAT，先用返回的全赋值逐条核查准备好的 CNF 及全部 XOR；随后写出完整 DIMACS witness，检查原始 \(2352\) 个 exact-cover cells，重建 \(381\) 个三维 blocks，再调用 [finite_geometry.py](finite_geometry.py) 独立全局验证。任一步失败都不能报告构造成功。

worker 退出后不保存原生学习子句、Gaussian 矩阵运行状态或启发式状态。保留的模型输入可复现问题，不能继续同一搜索状态。

## 复现与证据

实现为 [affine_cover_search.py](affine_cover_search.py)。本次前缀是 `affine-cover-search-native-30`；准备与运行分开，已有前缀不可覆盖，同一前缀不可重复调用原生求解器。

```sh
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/affine_cover_search.py --tag <fresh-tag>
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project --python 3.13 --with pycryptosat==5.14.7 python research/binary-q-fano-plane/work/affine_cover_search.py --tag <prepared-tag> --run-prepared
```

主要输入记录为 [编码大小与哈希](data/affine-cover-search-native-30.encoding.json)、[原生 XOR 输入](data/affine-cover-search-native-30.xor.json) 及原始 CNF。使用的线性矩阵另有 [精确秩与变量投影诊断](affine-cover-parity.md)，纯 parity 的 \(1737\) 秩和相容性不表示完整模型可满足。
