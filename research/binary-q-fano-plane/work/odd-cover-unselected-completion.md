# 固定一百一十九块的完整补全编码

本批已证明：**固定的这个 119 块部分配置不能补成 383 块奇覆盖。** [完整残余模型](odd-cover-unselected-residual.md)没有附加对称性假设；一次原生求解返回 UNSAT，随后唯一的独立 DRAT 检查通过。这个排除仅针对已固定的 119 个实际块，不排除其他协调选择、其他邻接配置或二元 \(q\)-Fano plane。

## 精确等价性

1898 个变量与全部有效原始图块建立明确双射。对每条残余线 \(L\)，记包含它的候选变量集合为 \(I_L\)，编码为

\[
\bigvee_{i\in I_L}x_i,
\qquad
\bigwedge_{\substack{i,j\in I_L\\i<j}}(\neg x_i\lor\neg x_j).
\]

这些子句恰好要求每条原始残余线覆盖一次。每个候选恰占七条行，故任何满足赋值自动选择 \(1848/7=264\) 个块。加回固定 119 块，与该旧配置的 383 块奇覆盖补全严格等价。没有辅助变量、轨道变量、额外对称条件或别的候选限制。

编码共有 **1898 个变量、46585 个子句**：1848 个正行子句及 44737 个两两至多一子句。变量号与过滤前候选 ID 分开保存；每个正行及其全部负二元子句都记录对应的原线及连续子句范围。

## 准备产物

[编码源码](odd_cover_unselected_completion.py)默认只执行准备，不导入或启动求解器。它固定残余模型、残余生成源码及 119 块证书的散列，随后写出：

* [完整 CNF](data/odd-cover-unselected-completion.cnf)，637924 字节，SHA-256 `a57980e089cefa65a4f67e0a64ff9f5048a3ea796e34df00fd3b872fa73cccb4`。
* [变量、原线及子句来源](data/odd-cover-unselected-completion.geometry.json)，SHA-256 `7de236f6ffa4ac806134d07aab2b41bf5e16ec6bf841b57b7f5ea85b4de17382`。
* [编码清单](data/odd-cover-unselected-completion.encoding.json)，SHA-256 `02f46c0115a6a78d93833e6fb11254139d3b2b7a8dad6837bf84713f40e23cd0`。

源码 SHA-256 为 `f93e0b80597d3026eff2ae4ffa2ab60218d448cefb6b41d82c515a198e9d4165`，通过[独立静态审查](odd-cover-unselected-completion-source-review.md)。一次默认准备的内部 CPU 时间为 0.061042 秒、峰值 RSS 为 47,677,440 字节，均在最后编码清单写出前测量；外层完整进程记录为 user 0.08 秒、sys 0.01 秒。准备未调用求解器。

[独立全子句审查](odd-cover-unselected-completion-review.md)逐条核对了 46585 个子句，重建 1898 个变量与原候选的双射、1848 条原行来源和 13286 次关联，确认没有额外约束。其[机器报告](data/odd-cover-unselected-completion.review.json)绑定上述三个核心散列，全部输入在检查前后保持不变。唯一审查记录 CPU 0.060340 秒、RSS 44,040,192 字节，外层完整进程为 user 0.08 秒、sys 0.01 秒。

## 正例验收与 packing

原生 SAT 模型文件原样保留。验收要求完整一致的 1898 变量赋值，逐条满足原始 46585 个 CNF 子句，并另查全部 1848 条原行。选出的 264 个图块加回冻结 119 块后，从原七维基重新展开全部子空间和二维线，要求：

* 383 个三维块互异，未选择 \(B\)，块的 \(B\) 交维分布为 21、98、264。
* 原空间全部 2667 条线均出现；七条 \(B\) 内线各三重，其余 2660 条各单重。
* \(B\) 点度为 23，其余点度为 21。

对每条 \(B\) 内线的三个拥有块，按完整子空间的升序点集取字典序最小者保留，删除另外两个。一个非 \(B\) 三维块不能含两条不同的 \(B\) 内线，所以这七个拥有块三元组两两不交，恰删除 14 块。

得到的 369 块再次从原始基展开，以新生成的线集合独立检查全部 2583 条线单重。只有原始 CNF、原 383 块、提取后的 369 块及前后输入/原模型散列都通过，才写出正例、packing 和验证产物。实际本批返回 UNSAT，因此该条件性提取没有执行，也没有产生 369 块 packing。

## 最小运行适配

[薄运行器](odd_cover_unselected_completion_run.py)直接复用已审查并冻结的 `odd_cover_section_run.run_stage`，不复制进程监视器。它只临时调整原阶段的六项设置，并在 `finally` 中全部恢复：原生时间十秒、外层十五秒、RSS 预算 400 MB/采样停止 380 MB、证明文件采样停止 50 MB，以及本批证明路径。

薄运行器 SHA-256 为 `a15374db5582124cc0aed31f0f0adcdb37cc1d344b229662d714a31ee1b8acb0`，通过[独立静态审查](odd-cover-unselected-completion-run-review.md)。默认准备冻结的[运行配置](data/odd-cover-unselected-completion.run-config.json) SHA-256 为 `f1999963f00498ecb458e60b51a390e5f4020ba6d0a8ce212196fbf188676d58`；准备后另行只读复核了全部绑定及尚未出现任何原生运行输出的状态。负责人调度的唯一执行命令为：

```sh
env PYTHONOPTIMIZE=0 UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/odd_cover_unselected_completion_run.py --run-prepared
```

默认入口只在独立 CNF 审查 PASS 并绑定正确源码/CNF/几何散列后冻结配置。它记录全部来源、输入、原生二进制、命令、政策与预留输出路径；启动前及证明或正例验收前后均重查。执行入口需要单独的 `--run-prepared`，且独占启动声明禁止重复尝试或探测。

唯一计划是一次单线程 CaDiCaL `-t 10`。只有正常返回 20、没有外部停止、进程已回收、证明文件存在且小于 50 MB，才允许一次单独的 DRAT-trim `-t 10`。只有检查器正常返回零、没有外部停止、进程已回收、日志有精确 `s VERIFIED` 行，且原 CNF、输入与证明散列保持不变，才记录固定 119 块不可补全。未经独立验证的 UNSAT、预算结束和其他异常均不给出这一数学结论。

RSS 与证明文件阈值是采样停止机制，原生及外层时间受已审阶段的终止清理行为约束。外层资源记录保留监督进程与回收子进程的高水位之和，作为保守边界，不把异时峰值之和写成同时峰值。没有自动重试，也不保留原生学习子句作为可恢复检查点。

该验收政策限定结果的数学范围；本次实际 UNSAT 只排除固定的 119 块配置，不是整个二元 \(q\)-Fano plane 问题的不存在证明。

## 已完成的唯一原生运行

负责人唯一执行了上述命令，包装器正常返回零。[运行结果](data/odd-cover-unselected-completion.run-result.json)记录 CaDiCaL 调用一次、DRAT-trim 调用一次；没有探测、重试或追加求解。求解器正常返回 20，检查器正常返回零，两者均没有外部停止并已回收。原生[结果文件](data/odd-cover-unselected-completion-solve.model)为 `s UNSATISFIABLE`，[检查器日志](data/odd-cover-unselected-completion-check.log)包含精确的 `s VERIFIED` 行。

完整[DRAT 证明](data/odd-cover-unselected-completion-solve.drat)只有 **4223 字节**，SHA-256 为 `b0456ce30881e9e7c2cd73c2eeebf1c89e054b8f75e875c72a30f65775b733fc`。检查前、检查后及保存的产物绑定一致。原始 CNF、输入和来源在验收前后均重新核对；独立只读的最终证据审查记录另保留在[运行审查](odd-cover-unselected-completion-run-review.md)。

[最终机器审查](data/odd-cover-unselected-completion-run-review.json)结论为 PASS，核对全部绑定、原生返回链、精确验证状态、证明散列、调用次数和终止转录。该审查没有调用求解器、证明检查器或 `ps`。唯一只读审查的内部核验 CPU 为 0.011634 秒，含解释器启动的进程 CPU 为 0.030782 秒，写出前峰值 RSS 为 25001984 字节；外层完整进程记录为 user 0.03 秒、sys 0.01 秒。

| 测量 | 求解阶段 | 证明检查阶段 |
| --- | ---: | ---: |
| 含监控设置的墙钟秒 | 0.073890166 | 0.074777250 |
| 监督进程 CPU 秒 | 0.004088 | 0.004309 |
| 子进程 CPU 秒，含 `ps` 采样 | 0.024005 | 0.054749 |
| 采样到的合计 RSS 字节 | 37158912 | 43139072 |
| 监督与回收子进程高水位之和 | 42369024 | 87687168 |

从启动声明之后到最终汇总采样，受监控尝试的墙钟时间为 0.172086334 秒、监督 CPU 为 0.031809 秒、子进程 CPU 为 0.078754 秒。监督进程高水位 34406400 字节与全部回收子进程高水位 53280768 字节之和为 **87687168 字节**；这是异时高水位的保守和，不是同时峰值。这些总计字段早于最终产物散列汇总和结果写出，也不包含之前的默认配置准备。

负责人随后在 UTC 2026-09-05 23:49:50 独立查询监督进程 12443、求解器 12445 和检查器 12448，结果为空且查询返回一。[终止转录](data/odd-cover-unselected-completion.termination.json)记录当时三个 PID 均无匹配进程；这次事后查询没有重新运行求解器或检查器。

## 后续解释范围

[求解日志](data/odd-cover-unselected-completion-solve.log)报告 202 个冲突、231 次决策、29895 次传播及 311 个固定变量。独立检查日志报告核心涉及 613 个原始子句、97 个引理和 2203 个 resolution 步骤，核心中没有 RAT 引理。这说明已有证明较短，但日志没有列出核心原子句的编号，因而尚未得到对应的原线和候选的几何解释。

本批不重跑求解器或检查器。同一原始行的 \(\mathbb F_2\) 相容性检查、只读解码已存证明，以及追踪 RUP 依赖并按原行来源回译，均属于另批记录的解释工作。本批结论不依赖这些后续解释，也不把固定配置的排除外推到其他 119 块选择。
