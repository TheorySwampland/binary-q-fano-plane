# 验收记录

[总结果](../RESULT.md)列出题面、核验入口和按阶段保存的原始输出。每个 `Audit*.lean` 都在导入现成模块的新进程中核对声明与公理。[Upstream](../../output/Upstream.lean) 保留上游原版与改变可见性后的两次结果。原版模块的 [SHA-256](../../input/trureturing/SHA256) 使用相对 `output/` 的路径。其中 SpanningFoci 需用[未改原件](../../input/trureturing/SpanningFoci.lean)比对。

## 实际环境

* Lean 4.35.0，Mathlib `56a005855ea17e0b0958f73ec801ae140b0a1679`，其余版本见[来源表](../../output/ORIGIN.md)。使用 Lake 的路径覆盖，复用与清单同版本的现有仓和编译缓存。
* 按模块用 `lean -j1 -o` 编译，`LEAN_NUM_THREADS=1`。搜索路径由本项目的 `.lake/overlay` 和 `lake env printenv LEAN_PATH` 组成。缓存中缺少的两个 Mathlib 模块 `Algebra.Field.ZMod` 和 `LinearAlgebra.BilinearForm.Orthogonal` 在本机项目目录内补编。未在共享依赖仓中改动源码或版本。
* 各模块逐批通过后，后续导入使用已有对象文件。修改过的文件单独重编。保留原版单独核验、分阶段独立导入和总入口核验三个层次。根据 Owner 的调度，未额外做全项目清库重编、全量 leanchecker 或 Mathlib 重放。不存在此题的锁定 Comparator 入口。恢复命令与本机实际运行记录分别列出。
* 早期上游编译见 [upstream-build.log](upstream-build.log)。上游原代码有三条未使用变量提示。本机最终模块的声明检查见各条日志。历史日志反映当时的版本。核验未把稿件中未形式化的其它排除作为前提。

## 复核

在 `output/` 下使用[说明](../../output/README.md)中的独立构建命令或缓存命令。总入口为 [Audit.lean](../../output/Audit.lean)，重点验收为 [Audit21.lean](../../output/Audit21.lean)。若在共享工作机上复核，按当前机器调度要求给真实命令添加一次队列前缀，避免额外并发。

```sh
uv run --no-project script/replay.py --mathlib "$MATHLIB" --import-only --audit Audit.lean
```

[source.sha256](source.sha256) 记录正式项目的源码、构建配置、说明和许可，路径相对于 `output/`。在研究单元根目录下可运行下列材料核对。它读取历史日志并核对所存源文件，不会启动 Lean。`--pg3` 额外用点集、直线集和逐面包含测试独立复算枚举统计。任何 Lean 文件都不读取该程序的输出。

```sh
uv run --no-project work/review.py --pg3
```

只有 Lean 的内核证明和实际公理审计用于正式结论。独立计算采用无序 spread 对及三元组以免重复计数，另对固定三条过点线的有序三元组单独统计。两个算法中的中间表大小不必相同。

## 锁版

正式项目锁定提交为 `33a7f41c7fb4656ee1ae9c0de03910b26c629376`。该版本含已编译的 [Lean 入口源码](../../output/AlphaPointBound.lean)、复现脚本和独立导入[总日志](final.log)。编译产物在忽略的本地缓存中，不随源文件分发。

[材料核对结果](review.log)覆盖 90 个正式项目文件、67 个传递导入模块、原始文献包、十个上游模块、四段移植文本与两份上游许可。11 个导入入口的历史日志共计 154 次公理报告，含重复检查同一声明。记录比对检查名称、数量和公理范围。类型以每条 Lean 输出为准。

独立枚举得到 56 组铺展、840 个无公共线的无序对。单组与无序对共给出 728 个键，大小分别为一、二、三的键类有 566、156、6 个，类内比较 174 次。4,200 个两两无公共线的无序三元组中，840 组有一个全禁平面，另 3,360 组的二重候选落在平面上。固定三条首线后为 120 个有序三元组，分别有 16 和 104 组。这些数值用于核对论文叙述。真正的几何蕴含见 Lean 内的 `PG3.Table.collide`、`PG3.Decision.result_of_normalized` 和 `PG3.boundary`。
