# 稀疏覆盖奇偶基的原生矩阵诊断

此前 [原生 XOR 搜索](affine-cover-search.md) 因默认矩阵行数门槛而没有启用 Gaussian 矩阵推理。本轮选出 \(1737\) 条独立的原始行，仍保持每行十六个变量、右端为一；一次极短诊断确认，实际 \(1736\times5348\) 矩阵仍被默认列数门槛拒用。没有追加三十秒搜索，也没有得到完整设计或不可扩张证明。

数学输入及运行代码均通过独立审查。本轮只执行一次设置为“一冲突、一秒原生预算、两秒外层预算”的初始化诊断。文件前缀 `affine-cover-basis-30` 保留最初拟议模型的标识，不表示实际进行了三十秒运行。

## 等价稀疏基

原系统使用 \(5376\) 个陪集选择变量，前 \(336\) 行是方向奇偶式，后 \(2016\) 行是外部点对覆盖奇偶式。其 [已独立核验的系数秩与增广秩](affine-cover-parity.md) 均为 \(1737\)。

按“先点对行、后方向行”的原行顺序进行精确消元，只在当前原行不属于此前行空间时选择它。得到 \(1631\) 条点对原行和 \(106\) 条方向原行。选择的是原始行，因此没有增加 XOR 长度。

设选择的原行依次为 \(r_{i_1},\ldots,r_{i_{1737}}\)。对每条原始增广行 \((r_i,1)\)，记录一个 \(1737\) 位 mask \(s_i\)，使

\[
(r_i,1)=\sum_{j:(s_i)_j=1}(r_{i_j},1).
\]

逐条直接核对系数向量相等及 mask 重量为奇数，得到全部 \(2352\) 条增广行的等价性证据。被选原行的独立性由消元的不同主变量验证。新基与原系统约束的解空间完全相同。

独立审查采用相反的主变量选取次序重新消元，选出的 \(1737\) 个原行及其顺序完全相同；全部 \(2352\) 个增广行展开也逐项一致，并经统一小端位串哈希核对。数学、来源绑定及输入复核合计耗 \(0.175032\) CPU 秒，见 [独立基证书核验](data/affine-cover-basis-review.json)。

方向 exactly-one 和无损平移规范的 CNF 直接从已审查的旧输入复制，SHA-256 完全不变：

```text
e1d577a62fd31925e8ff8d617a2ef7a2f9b9bea409ff83b788a1c4f77b8fe93e
```

| 项目 | 数量 |
| --- | ---: |
| 变量总数 | 8064 |
| 方向 exactly-one 与平移规范 CNF 子句 | 15133 |
| 原生 XOR 行 | 1737 |
| 每条原生 XOR 的变量数 | 16 |
| CNF 文件字节数 | 220560 |
| XOR 文件字节数 | 136016 |

准备耗时 \(0.078508\) CPU 秒、\(0.079328\) 墙钟秒，峰值 RSS 为 \(40206336\) bytes。原始 \(2352\) 行输入、旧原生运行器及原先的运行证据均保持不变。

## 诊断范围

独立工具接口审查发现，`confl_limit=0` 在进入 Gaussian 矩阵初始化之前就会使求解循环退出，因此零冲突预算不能检查矩阵是否会被接受。此次改用 `confl_limit=1`、`time_limit=1`、`threads=1`，并且在构造器与唯一一次 `solve` 调用中都显式设置。它允许极少量搜索步骤，所以准确称为有界初始化诊断。

外层复用稳定的 [affine_cover_search.py](affine_cover_search.py) 监督器，其磁盘 SHA-256 仍为 `c072a540df153d5a87fc6167df6efafc697c299245eef23a09558bc7321d00fb`。本次父进程把该监督器的预算参数设为一秒 watchdog、两秒外层预算，再另设 \(1.5\) 秒 SIGALRM，使异常路径也会进入其 `finally`，终止并回收 worker；调用后恢复父进程中的原参数。worker 自己重新导入模块，原生求解预算由新 worker 中的显式参数决定。

日志区分三类情况：实际选用并初始化 Gaussian 矩阵、明确因行数或列数门槛拒用、没有观察到初始化。只把 `Using N matrices` 中 \(N>0\) 或完整的 `Good matrix` 标记作为选用证据，并另记录 `initialized matrix` 的实际矩阵编号，编号零也有效。`UNused matrix` 以及 `matrix_created: 1` 不构成正证据。

实际的 `Good matrix` 行先输出矩阵编号，再输出行列数；解析器已用 `Good   matrix  1    164 x  492` 的真实样例核对，见 [解析核查](data/affine-cover-basis-30.parser-verification.json)。若首个形状行被 SLS 诊断插入打断，则保留编号、初始化报告与原始日志，不猜测缺失维数。相关源码修订和各版哈希保留在编码记录中。

目前已核对的公开 Python 接口没有设置 Gaussian 最大矩阵行数或列数的入口。本次已明确观察到列数门槛拒用，因此保留这个工具配置限制的诊断，不再自动投入三十秒搜索。

## 实际诊断

唯一调用在 \(0.120\) 秒监督器墙钟时间内正常退出，返回 UNKNOWN。原生 `solve` 调用耗时 \(0.001119\) CPU 秒、\(0.001120291\) 墙钟秒；worker 总耗时 \(0.025305\) CPU 秒。接口设置的冲突上限是一，但日志实际报告两次冲突后返回；本记录区分预算参数与实际计数，没有另一次 `solve` 调用。

日志明确报告 \(1736\times5348\) 矩阵因为 `Too many columns in matrix: 5348` 被拒用，随后为 `Using 0 matrices`。没有 `Good matrix` 或 `initialized matrix` 正记录。这次确实到达了矩阵初始化检查，因此结论是观察到了列数门槛的拒绝；并非仅因未看到正标记而推断拒用。

worker 自报进程峰值 RSS 为 \(41385984\) bytes。监督器保存的合计采样最大值为 \(33947648\) bytes，但本次运行短于半秒采样间隔，只有启动时采样，所以这个合计采样值不能作为真实合计峰值的上界。这里不报告一个没有完整测量依据的总峰值。

实际 supervisor PID 为 \(6900\)，worker PID 为 \(6902\)，完成后单独用 `ps` 确认两者均已退出。证据为 [原始日志](data/affine-cover-basis-30-probe.log)、[完整结果](data/affine-cover-basis-30-probe.result.json)、[worker 时间和内存记录](data/affine-cover-basis-30-probe.worker-result.json) 及 [终止核查](data/affine-cover-basis-30-probe.termination.json)。

这一诊断保留了稀疏基的数学价值，同时明确了当前公开 Python 接口及默认配置的局限。本批到此收束，没有编译新 CLI，没有追加三十秒搜索。

若有限调用意外返回 SAT，仍须核对原始全部 \(2352\) 条 XOR、完整 CNF，再重建 \(381\) 个 blocks 并调用独立全局验证器。UNSAT 没有证明证书时只能作为待核线索；UNKNOWN 不提供不可扩张结论。worker 退出后不保留可恢复的原生搜索状态。

## 复现与证据

代码为 [affine_cover_basis_search.py](affine_cover_basis_search.py)。已保存 [原行选择与全部增广行展开证书](data/affine-cover-basis-30.basis-certificate.json)、[模型大小与来源哈希](data/affine-cover-basis-30.encoding.json) 和 [1737 条原生 XOR 输入](data/affine-cover-basis-30.xor.json)。实际诊断使用单独的 `affine-cover-basis-30-probe` 前缀；已有前缀不覆盖，代码没有三十秒搜索入口。

```sh
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/affine_cover_basis_search.py --tag <fresh-tag>
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project --python 3.13 --with pycryptosat==5.14.7 python research/binary-q-fano-plane/work/affine_cover_basis_search.py --tag <prepared-tag> --probe-prepared
```
