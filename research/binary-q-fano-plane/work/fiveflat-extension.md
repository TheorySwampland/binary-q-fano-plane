# 五维平坦交数的完整扩张模型

本轮使用 [四维截面偏移均衡的等价性证明](affine-relation-symmetry.md#五维计数与完整设计等价)，为固定显式四十五块超平面截面建立另一套完整扩张 SAT 模型，唯一一次三十秒运行返回 **UNKNOWN**。模型有 \(227094\) 个变量、\(896146\) 条子句，只编码残余方向的陪集选择、四维截面的整数均衡以及无损平移规范。

模型已通过数学、计数器及实际全部 CNF 的独立复核。没有构造完整设计，也没有排除该截面的扩张；本次有限搜索对全局存在性没有给出新结论。

## 数学等价性

沿用 \(H=\mathbb F_2^6\) 内固定合法截面 \(\mathcal C\)，它有四十五个三维块、每点块度五。令 \(\mathcal R\) 为它未覆盖的 \(336\) 个二维方向。对每个 \(L\in\mathcal R\)，从 \(H/L\) 的十六个陪集中恰选一个 \(x_L+L\)，得到七维空间中的外部块

\[
B_L=L\cup\bigl(e_7+x_L+L\bigr).
\]

这些块连同 \(\mathcal C\) 恰为 \(381\) 个不同三维块。

对每个四维 \(E\le H\)，令 \(c_E=\#\{B\in\mathcal C:B\le E\}\)。截面是线不交 packing，所以 \(c_E\in\{0,1\}\)；内部点计数给出

\[
\#\{L\in\mathcal R:L\le E\}=20-4c_E.
\]

四个商陪集 \(v+E\in H/E\) 分别对应四个外部五维空间 \(W=E+\langle e_7+v\rangle\)。其中的块数为

\[
c_E+\#\{L\in\mathcal R:L\le E,\ x_L+E=v+E\}.
\]

因此每类恰收到 \(5-c_E\) 个偏移，等价于每个外部五维空间恰含五块。全部 \(63\) 个内部五维空间已经各含五个截面块。

这个条件充分保证完整设计，并非仅为必要条件。对任意 \(381\) 个不同三维块，若全部五维空间各含五块，则固定点 \(p\) 的块度 \(d_p\) 满足

\[
651\cdot5=35d_p+7(381-d_p),\qquad d_p=21.
\]

再对固定二维线 \(U\)，设 \(N_i\) 是与 \(U\) 交维为 \(i\) 的块数。由点度得 \(N_1+3N_2=63\)，而五维空间双计数给出

\[
155\cdot5=35N_2+7N_1+N_0=759+16N_2,
\]

故 \(N_2=1\)。反向的设计到五维交数亦见原证明。因此这里没有添加外部点对的 exact-cover 子句；任何成功模型仍必须通过原点对 exact cover 和独立全局线覆盖验证。

## 陪集投影与计数器

复用 [affine_search.py](affine_search.py) 的 \(5376\) 个候选变量及原方向排序。只对前 \(336\) 个方向 cells 使用 product 恰选一编码，原来额外 \(2016\) 个外部点对 cells 不进入 CNF。

用对偶二维 annihilator 枚举全部 \(651\) 个 \(E\)，再与独立 RREF 四维子空间枚举逐集合核对。\(c_E=0,1\) 的空间数分别为 \(336,315\)，每个残余方向恰位于 \(35\) 个 \(E\)，共有 \(11760\) 个 \((E,L)\) 关联。

每个 \(E\) 的四个陪集按最小代表元排序。对每个 \(L\le E\)，检查原十六个完整仿射陪集的全部点，确认各自投影到唯一的 \(H/E\) 类，并且四类各包含四个候选。为每个 \((E,L,v+E)\) 新增一个布尔指标 \(y\)，使用五条子句精确编码

\[
y\quad\Longleftrightarrow\quad x_1\lor x_2\lor x_3\lor x_4.
\]

总共 \(47040\) 个这种指标。因每个 \(L\) 恰选一个陪集，它在四类指标中恰好取一个真值。

对每个 \(E\) 只编码排序前三类的精确基数 \(5-c_E\)。四类总数已是 \(20-4c_E=4(5-c_E)\)，故第四类自动也等于目标。省略的是 \(651\) 个可推导计数器，不是删去必要约束。

精确计数复用 [symplectic_probe.py](symplectic_probe.py) 的完整双向 unary 递推

\[
s_{i,j}\quad\Longleftrightarrow\quad
s_{i-1,j}\lor(s_{i-1,j-1}\land y_i).
\]

截断到 \(j=k+1\)，其中 \(k=5-c_E\)。移除旧函数在末尾附加的 \(s_{n,k+1}\) 单位子句，改加 \(s_{n,k}\) 和 \(\neg s_{n,k+1}\)。因此准确要求总数等于 \(k\)，没有把截断阈值误作饱和的恰等计数。

准备阶段检查了 \(516\) 个小计数器输入赋值、其中 \(20\) 个输入的全部辅助赋值，以及两个实际计数器大小的 \(38\) 个重量情形；还完整枚举了 OR 链接的 \(32\) 个真假组合。记录包含每条投影的原始四个候选编号及每个精确计数器的输入指标编号。

求解前的独立复核另耗 \(0.883\) CPU 秒：从有限几何重建全部 \(47040\) 条投影和 \(1953\) 个计数器，使用独立编写的 EO16、OR4 与截断双向 unary 子句生成器，逐条比对全部 \(896146\) 条 CNF，变量总数与 SHA-256 均完全一致。另一位审查者纯手算核对 unary 递推、布尔边界、末尾阈值条件及两种计数器大小，结果通过。详见 [独立编码审查](fiveflat-extension-review.md)。

## 实际模型大小

| 分量 | 变量数 | 子句数 |
| --- | ---: | ---: |
| 原 \(5376\) 个候选与 \(336\) 个方向 product 恰选一 | 8064 | 15120 |
| 无损完整平移规范 | 0 | 13 |
| \(47040\) 个投影指标及双向 OR 连接 | 47040 | 235200 |
| \(945\) 个“十六取四”与 \(1008\) 个“二十取五”计数器 | 171990 | 645813 |
| 合计 | 227094 | 896146 |

CNF 是 \(17608844\) bytes，完整投影和计数器映射记录是 \(2255467\) bytes。准备阶段耗时 \(0.96927\) CPU 秒、\(0.976423\) 墙钟秒，峰值 RSS 为 \(48988160\) bytes，低于五秒准备预算。

这一模型保留所有一般扩张，只用原先已验证的全局平移取代表；没有强制 \(C_9\) 不变性，也没有加入此前消元得到的八十五条长 XOR 方程。

## 有限搜索与证据

仅运行一次 CaDiCaL，限时三十秒、单 CPU，关闭 DRAT 输出。复用已有的真实 PID 和进程 RSS 监控，合计内存在 \(950000000\) bytes 时停止，预算上限为 \(1000000000\) bytes。

这次运行在自身三十秒限时后正常退出，返回码 \(0\)，结果 UNKNOWN。监控总墙钟时间为 \(30.152\) 秒，CaDiCaL 自报进程 CPU 时间为 \(30.01\) 秒；合计峰值 RSS 为 \(559972352\) bytes，没有触及内存停止线。日志记录 \(419000\) 次冲突、\(1992905\) 次决策和 \(301041946\) 次传播。没有 SAT 候选，也没有 DRAT。

实际 supervisor PID 为 \(85093\)，solver PID 为 \(85095\)。结束后独立 `ps` 检查确认两者均已退出，见 [终止核查](data/fiveflat-extension-quotient-30.termination.json)。完整结果与原始日志分别保存在 [结果记录](data/fiveflat-extension-quotient-30.result.json) 和 [solver 日志](data/fiveflat-extension-quotient-30.log)。

SAT 响应必须先复核全部原始 \(2352\) 个 exact-cover cells，再重建全部 \(381\) 块并调用 [finite_geometry.py](finite_geometry.py) 的独立全局验证。UNKNOWN、资源停止或没有经过证明检查的 UNSAT 响应均不能作为不存在性结论。

代码为 [fiveflat_extension.py](fiveflat_extension.py)。准备与运行分离，以便在启动 solver 前完成数学和 CNF 独立审查。

```sh
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/fiveflat_extension.py --tag <fresh-tag>
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/fiveflat_extension.py --tag <prepared-tag> --run-prepared
```

本次前缀为 `fiveflat-extension-quotient-30`。已保存 [编码统计及哈希](data/fiveflat-extension-quotient-30.encoding.json)、[完整投影映射](data/fiveflat-extension-quotient-30.mapping.json) 和原始 CNF；已用前缀不可覆写，同一前缀不可重复求解。

为避免重复保存大型归约副本，把 \(13005804\) bytes 的 simplified CNF 与 \(7739137\) bytes 的 extension stack 移至 `/private/tmp/binary-q-fano-fiveflat-extension-quotient-30-archive/`。结果 JSON 保留实际归档路径、原路径、长度和 SHA-256。它们只保存等价归约公式与模型重建信息，不保存学习子句数据库或搜索启发式状态，也不能替代新的 UNSAT 证明链。原始 CNF、完整映射和全部运行证据仍保留在研究目录。
