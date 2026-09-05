# 全空间候选的小交换

对保存的 [314 块实例](data/construction-residual-0-k34.json)，枚举全部 11811 个三维子空间后，**不存在删至多四个旧块、加入更多新块的交换**。至多三删除由直接枚举排除；四删除有经过检查的 DRAT 否定证书。这个结论只针对该实例的一次小交换，不是一般 packing 上界，也不排除先退步或作更大交换。

## 完备搜索

对未选中的三维块 \(C\)，记 \(N(C)\) 为与它共享二维线的旧块集合。删去旧块集合 \(R\) 后，恰好那些满足 \(N(C)\subseteq R\) 的新块可以选入；新选块之间还须两两无公共线。

[搜索程序](general_local_trade.py) 从有限几何的全部线关联直接建立 \(N(C)\)，然后递归寻找所需大小的无公共线新块子集。无公共线条件用七条线的位集精确判断。三个层次为：

* 空邻集给出直接加块；初始实例没有这种候选。
* 枚举 314 个单旧块与全部 49141 个旧块对，分别检查可否补入两块、三块。
* 在前两层均无增益后，三删除增益必须含一个旧邻集大小为二或三的新块。否则四个新增块都只有一个旧邻点，鸽巢原理给出某个单旧块可换成至少两个兼容新块，与第一层矛盾。因此只需枚举包含某个二邻集或三邻集的删除三元组；本实例恰有 41652 个。逐个检查能否补入四块。

超过所需数目的补块集合必包含所需大小的子集，所以只检查二、三、四块没有损失。原来被删除而重新加入的旧块可以在交换两侧抵消，因此排除所有当前已选块也没有损失。

初始 11497 个未选块的旧冲突度分布为：

| 旧冲突度 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 新块数 | 36 | 153 | 295 | 1467 | 2967 | 2043 | 4536 |

静态三删除扫描约 0.31 秒，结果见 [完整记录](data/general-local-trade-static3.json)。候选范围是全七维空间的所有三维子空间，没有限制为原来的八换十四交换族。

另一独立研究进程检查了删除三元组缩减的完备性、程序的候选分组及递归，并确认上述静态结论的范围。没有把三元组缩减误作只搜索候选自己恰好冲突的三个旧块；程序包含所有二邻集的三元超集。

## 中性移动

另作两次单进程的三十秒探索。每次先检查所有允许的小增益；如果没有，则随机选择一个未访问的等量一换一邻居，再重新检查。

| 阶段 | 每状态的增益扫描 | 等量移动次数 | 结果 |
| --- | --- | --- | --- |
| 第一阶段，seed 7 | 删至多两块 | 1009 | 仍为 314 块 |
| 第二阶段，seed 19，从第一阶段末态继续 | 删至多三块 | 191 | 仍为 314 块 |

保存的 [第一阶段](data/general-local-trade-walk30.json) 和 [第二阶段](data/general-local-trade-walk3-30.json) 包含最终全部块及逐线验证结果：均有 2198 条唯一覆盖线、469 条未覆盖线，没有重复覆盖。这两个有限游走没有穷尽中性交换连通分支，不能把未发现增益解释为该分支的最大值。运行次数受实际墙钟时间影响。

## 四删除的否定证书

[局部交换 SAT 程序](local_trade_sat.py) 给每个旧块一个删除变量，给每个旧冲突度至多 \(k\) 的新块一个加入变量。加入一个新块必须删除它的全部旧冲突邻点；每条线上的新块满足至多选一。记完整等价的一元计数器末态为

\[
d_j=[\text{删除块数}\ge j],\qquad
a_j=[\text{加入块数}\ge j].
\]

增加约束

\[
\neg d_{k+1},\qquad a_1,\qquad
d_j\Longrightarrow a_{j+1}\quad(1\le j\le k)
\]

便精确表达删除至多 \(k\) 块且净增益为正。这里没有把“删除至多 \(k\) 块”误换成“必须增加至少 \(k+1\) 块”，所以模型同时覆盖较小删除数的增益。计数器复用 [已检查的等价编码](symplectic_probe.py)，去掉原来的最后阈值单位子句，再将其全部变量映射到当前公式。

取 \(k=4\) 时共有 1951 个新候选，最终公式含 13570 个变量、111880 个子句。单个 CaDiCaL 在 22.694 秒后返回 UNSAT；`drat-trim` 在约 16.863 秒内检查为 `s VERIFIED`。求解期间监测到的合并峰值 RSS 为 136232960 字节。该模型没有使用原始三删除扫描的结论作为假设。

独立审查从 RREF、向量 span 和线归属重建全部 11811 个三维空间、1951 个候选及整个公式，所得子句多重集与保存的 CNF 逐条一致。另在非连续输入变量编号上穷举输入和全部辅助赋值，验证计数器映射后的唯一等价扩展以及最后六个净增益约束；这次复核耗 CPU 约 0.232 秒，没有重复求解。

证据为 [CNF](data/general-local-trade-r4.cnf)、[压缩 DRAT](data/general-local-trade-r4.drat.gz)、[检查日志](data/general-local-trade-r4.check.log) 及 [元数据](data/general-local-trade-r4.json)。原证明 23746445 字节，压缩后 5832095 字节；压缩内容已解压并核对与元数据所记 SHA-256 一致，原字节副本移至临时归档。CNF 对应的是原始 314 实例，不能把四删除结论套用到两个中性游走末态。

## 复现

从研究单元根目录执行：

```sh
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python work/general_local_trade.py work/data/construction-residual-0-k34.json --max-removed 3 --output /private/tmp/general-local-trade-static3.json
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python work/general_local_trade.py work/data/construction-residual-0-k34.json --seconds 30 --seed 7 --output /private/tmp/general-local-trade-walk30.json
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python work/local_trade_sat.py work/data/construction-residual-0-k34.json --radius 4 --seconds 30 --prefix /private/tmp/general-local-trade-r4-replay
```

只重查已保存的否定证书，无需重跑求解器：

```sh
gzip -dc work/data/general-local-trade-r4.drat.gz > /private/tmp/general-local-trade-r4-check.drat
drat-trim work/data/general-local-trade-r4.cnf /private/tmp/general-local-trade-r4-check.drat
```

首次较弱的静态二删除结果也保留在 [记录](data/general-local-trade-static.json)。返回的 `verification.valid` 为 `false`，原因是完整设计验证器要求 381 块且无未覆盖线；其余分量明确证明当前候选是合法的部分 packing。
