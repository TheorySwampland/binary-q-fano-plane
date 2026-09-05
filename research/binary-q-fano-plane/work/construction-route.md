# 显式构造与局部交换

本路线重新完整阅读了 [ENTRY.md](../ENTRY.md)，独立从有限域上的图平面构造出发，没有查询外部研究文献，也没有调用未经复核的既有大 packing 构造。

当前最强明确实例有 **314 个 planes**，覆盖 **2198 条不同的二维子空间**，尚余 **469 条**。它不是 \(S_2(2,3,7)\)。全部 480 个完整八换十四交换单位的兼容图与最大团轨道已经完整枚举并独立复核：最多只能并用四个，且四个轨道的补全上界均达到。因此，**这个完整交换构造族的精确最大值为 314**，其中允许任意选择后续低投影秩补块。该限制不适用于不完整交换或其他移除集合。

实现见 [construction_probe.py](construction_probe.py)，314 块基见 [data/construction-residual-0-k34.json](data/construction-residual-0-k34.json) 的 `blocks` 字段。

## 坐标与基础图码

令 \(K=\mathbb F_{16}=\mathbb F_2[\alpha]/(\alpha^4+\alpha+1)\)，并取

\[
U=\langle1,\alpha,\alpha^2\rangle_{\mathbb F_2},
\qquad V=U\oplus K.
\]

整数的低三位表示 \(U\) 的坐标，高四位表示 \(K\) 的坐标。对于 \(a,b\in K\)，定义

\[
f_{a,b}(x)=ax+bx^2,\qquad
\Gamma_{a,b}=\{(x,f_{a,b}(x)):x\in U\}.
\]

这些是 256 个三维图平面。非零差映射 \(ax+bx^2\) 至多有一个非零根，因此两个不同图平面的交维至多为一。这给出一个明确的 256 块 packing。

把第二直和分量记为 \(W=\{0\}\oplus K\)。全部二维子空间按向 \(U\) 的投影秩分类，数目为

\[
35\quad(\text{秩零}),\qquad
840\quad(\text{秩一}),\qquad
1792\quad(\text{秩二}).
\]

256 个图平面覆盖全部 \(256\cdot7=1792\) 条投影秩二的线。限制到任意 \(D=\langle u,v\rangle\le U\) 的二维子空间时，插值映射

\[
(a,b)\longmapsto(f_{a,b}(u),f_{a,b}(v))
\]

可逆，因为其行列式

\[
\delta(D)=uv^2+u^2v=uv(u+v)
\]

非零。所以这里的覆盖恰好一次，并非仅由总数推测。

四维 \(W\) 的 35 条线可以分成七个 line spreads。程序先独立枚举全部 56 个 spreads，再回溯找到一个覆盖 35 条线的七 spread 分割。把七个 spreads 分别配给 \(U\) 的七个非零点 \(x\)，每条竖直线 \(L\) 给一个块

\[
C(x,L,a)=\langle(x,a)\rangle+(\{0\}\oplus L).
\]

取零偏移 \(a=0\) 就得到另 35 块。不同 \(x\) 对应的块只能在 \(W\) 内相交；相同 \(x\) 配到的线属于一个 spread，竖直交空间为零，所以任意偏移也不会产生公共线。基础实例因此达到 291 块。

## 八换十四交换

对 \(c\in K^*\)，定义一个三维映射子空间

\[
\mathcal T_c=\{h_{c,t}:t\in U\},
\qquad
h_{c,t}(x)=c(t^2x+tx^2).
\]

移除一个仿射陪集 \(f_0+\mathcal T_c\) 的八个图平面。对每个二维 \(D=\langle u,v\rangle\le U\)，令 \(z_D=c\delta(D)\)，并对 \(U/D\) 的两个陪集代表 \(t\) 加入

\[
B(D,t)=
\langle
(u,f_0(u)+h_{c,t}(u)),
(v,f_0(v)+h_{c,t}(v)),
(0,z_D)
\rangle.
\]

这给出十四块。每块包含四条投影秩二线；它们原来的图平面拥有者恰为

\[
f_0+\{h_{c,t+s}:s\in D\}.
\]

因此十四块的 56 条投影秩二线恰好重新覆盖被移除八块的 56 条线。

内部兼容也有直接证明。映射

\[
\bigwedge\nolimits^2U\longrightarrow K,\qquad
u\wedge v\longmapsto uv(u+v)
\]

线性且单射：三维空间的每个非零二向量都可分解，而独立 \(u,v\) 给出的 \(uv(u+v)\ne0\)。所以不同 \(D\) 的竖直核不同，两个新块不可能共享一条线。对同一个 \(D\)，若两个陪集代表对应的块产生额外交点，则某个 \(x\in D^*\) 满足

\[
h_{c,t-t'}(x)\in\{0,c\delta(D)\}.
\]

函数 \(s\mapsto h_{c,s}(x)\) 的核恰为 \(\langle x\rangle\)，而上述两个目标值的原像合起来恰为 \(D\)，迫使 \(t-t'\in D\)，与代表不同陪集矛盾。

一次交换净增六块。三十五个补块的偏移必须重选；不能直接沿用全部零偏移。程序通过逐条线冲突检查选择偏移，得到已验证的 297 块实例。

## 十六换二十八与 303 块实例

把移除集合扩大为

\[
\mathcal R_c=\{h_{c,t}:t\in K\},
\]

共十六个图平面；对每个 \(D\)，使用 \(K/D\) 的四个代表，得到二十八个新块。相同的插值与交点论证保证二十八块兼容。

令 \(D_0\) 为上节外平方映射的三维像空间，并设

\[
L_x=\{h_{c,t}(x):t\in U\},\qquad
H_x=\{h_{c,t}(x):t\in K\}.
\]

七个 \(L_x\) 恰为 \(cD_0\) 内的七条线，而 \(H_x\) 为包含 \(L_x\) 的三维空间。任意四维 line spread 恰有一条线包含在给定三维空间 \(cD_0\) 内；这可由 \(3r+(5-r)=7\) 得到 \(r=1\)。因此可把七个 spreads 与七个 \(x\) 配对，使指定 spread 包含 \(L_x\)。

对特殊线 \(L_x\)，选择偏移 \(a_x\notin H_x\)。对同 spread 的其余四条线取零偏移即可：它们都与 \(L_x\) 不相交，所以不含该投影点处新块的任何竖直核。这样三十五个低投影秩块全部保留，得到

\[
256-16+28+35=303.
\]

实例见 [data/construction-scalar-one-trades-2.json](data/construction-scalar-one-trades-2.json)。独立实现核验了 303 个不同三维子空间，块对交维分布为 \(\{0:28498,\ 1:17255\}\)，覆盖 2121 条线，剩余 546 条线全为投影秩一。它已不能纯添加一个新块。

## 完整交换族的严格限制

每个 \(c\in K^*\) 有 32 个 \(\mathcal T_c\) 陪集，合计 480 个完整交换单位。一个单位记录八个移除图平面和十四个新块的 98 条线。两个单位兼容，当且仅当其移除集合不交，且新线集不交。

移除集合不交不能遗漏：若两个完整交换单位共享一个图平面，其七条投影秩二线都会被两套新块重复覆盖。

固定 \(c\) 的 32 节点兼容图恰为十六条独立边，即同一 \(\mathcal R_c\) 陪集中的两个 \(\mathcal T_c\) 陪集配对。该结果既有直接有限枚举，也有独立代数证明：若两个基点之差为 \(d(x)=ax+bx^2\)，兼容等价于

\[
d(x)\notin L_x\qquad(x\in U^*).
\]

把 \(c\) 归一化为一，并写 \(A=a+b^2\)。冲突等价于存在不同 \(v,w\in b+U\) 满足 \(vw=A\)。在当前 \(K\) 中，每个非零元素都可写成任一迹纤维中两个不同元素的乘积；这可由十五元素乘法表逐项检查。因此兼容恰为 \(A=0,\ b\notin U\)，即 \(d\in\mathcal R_1\setminus\mathcal T_1\)。固定标量族最多做两次交换，303 达到了它加补块后的最大值。

对全部标量，完整图的结果为：

| 团大小 | 数目 |
| --- | ---: |
| 1 | 480 |
| 2 | 11760 |
| 3 | 69120 |
| 4 | 30720 |
| 5 | 0 |

该图为 49 正则。主程序按严格递增顶点编号递归枚举每个团恰好一次；另一独立实现从原始域运算与显式向量集合重建全部 480 个单位，再用固定最小边的非递归嵌套循环得到同一计数。结果见 [data/construction-trade-graph.json](data/construction-trade-graph.json)。

故完整单位最多并用四个，图块与新投影秩二块合计最多 \(256+6\cdot4=280\)。这些块仍覆盖全部 1792 条投影秩二线，其他可补块只能投影秩至多一。每个这样的块至少使用一条竖直线，所以补块至多 35 个，先得到

\[
\text{仅由团大小与竖直线计数得到的粗上界为 }315.
\]

以下再把该上界收紧到 314。这不是一般 plane packing 上界。允许不完整交换、改变图平面移除集合或放弃重新覆盖全部投影秩二线，都超出了这里的限定。

## 314 块与固定核心的最优补全

选择四个兼容单位

\[
(c,f_0)=(1,0),\ (1,140),\ (6,8),\ (7,10),
\]

其中 \(f_0\) 的整数编码为 \(a+16b\)。得到 280 块核心，投影秩三与二的块数分别为 224 和 56。

核心兼容的投影秩一候选有 308 个，分属全部 35 条竖直线。要求选满 35 块等价于每条竖直线组恰选一个，并满足候选之间的线冲突约束。这给出 308 变量、3622 子句的 CNF；CaDiCaL 在约 0.012 秒内返回 UNSAT，且 DRAT 已经独立检查。

将是否选择某条竖直线组表示为一个标记，使用 35 个组标记的计数器，而不是对全部候选直接计数，要求至少 34 个组被覆盖。所得 972 变量、6378 子句的公式在约 0.011 秒内得到 SAT。明确基见 [data/construction-residual-0-k34.json](data/construction-residual-0-k34.json)：

\[
224+56+34=\boxed{314}.
\]

若补块中含一个竖直三维块，它消耗七条竖直线，因此其他秩一块至多 28 个，补块总数至多 29。所以前述 35 组 UNSAT 排除了这个固定核心的所有 315 块补全方式，314 是该固定核心的精确最优值。

第二套独立验证从保存的 314 个基重新构造向量集合，得到：

~~~text
distinct_rank_three_block_count = 314
pair_intersection_dimension_histogram = {0: 30762, 1: 18379}
covered_line_count = 2198
uncovered_line_count = 469
projection_rank_histogram = {1: 34, 2: 56, 3: 224}
uncovered_line_projection_rank_histogram = {0: 1, 1: 468}
~~~

## 全部四团的轨道与精确最大值

全部 30720 个四团的标量重数都为 \((2,1,1)\)。对重复标量 \(c\)，先用可逆线性变换 \((x,y)\mapsto(x,c^{-1}y)\) 将其归一化为一，再施加图剪切 \((x,y)\mapsto(x,y+f(x))\)，可将这一对交换单位固定为

\[
(1,0),\ (1,140).
\]

固定标量的兼容配对定理保证第二个陪集正是 \(h_{1,8}+\mathcal T_1\)，其规范代表为 140。逐个执行该归一化后，恰好得到 128 个四团，每个有 240 个原四团映入。

保持这一固定对的图剪切 \(y\mapsto y+h_{1,t}(x)\)，其中 \(t=1,2,4,8\)，以及 Frobenius 变换 \((x,y)\mapsto(x^2,y^2)\)，将这 128 个四团分成四个轨道。这里 \(U^2=U\)，所以 Frobenius 确实保持定义域；它把图参数 \((a,b)\) 变为 \((a^2,b^2)\)，把交换标量 \(c\) 变为 \(c^2\)。这些变换都保持竖直空间 \(W\)、图码、完整交换族和投影秩，所以保持所有允许的补全及其块数。

每行均包含固定对 \((1,0),(1,140)\)，其余两项和补全结果如下。

| 轨道 | 大小 | 其余交换单位 | 秩一候选数 | 可用竖直线组数 | 最大补块数 |
| --- | ---: | --- | ---: | ---: | ---: |
| 0 | 64 | \((6,8),(7,10)\) | 308 | 35 | 34 |
| 1 | 32 | \((6,8),(7,40)\) | 306 | 34 | 34 |
| 2 | 16 | \((6,8),(7,41)\) | 308 | 34 | 34 |
| 3 | 16 | \((6,8),(7,46)\) | 304 | 34 | 34 |

首轨道的 35 块补全已由上一节的 UNSAT 证书排除；其余三个轨道只各有 34 条可用竖直线，故也不可能加入 35 个秩一块。四个代表都已找到并逐线验证了 34 块补全。完整分类与运行状态见 [data/construction-four-clique-orbit.json](data/construction-four-clique-orbit.json)，另外三个明确实例见对应的 `construction-residual-orbit1-k34.json` 至 `construction-residual-orbit3-k34.json`。

还须检查两个不在“选四个 trade、加满 35 个秩一块”中的分支。若选 \(k\le3\) 个完整 trade，总数至多

\[
256+6k+35\le309.
\]

若选四个 trade，但补块中有 \(n_0\ge1\) 个竖直三维块和 \(n_1\) 个秩一块，则

\[
7n_0+n_1\le35,
\qquad n_0+n_1\le35-6n_0\le29,
\]

故这一个分支也至多 \(280+29=309\) 块。四个轨道涵盖全部剩余情形，结合 314 块实例，得到

\[
\boxed{\text{完整八换十四交换核心加任意低投影秩补块的精确最大值为 }314.}
\]

独立实现没有导入本构造程序，从原始域运算、显式向量集合和团重新核验了归一化、四个轨道、各代表候选及竖直线组数，并审读了首轨道的分组 CNF；结果一致。

## 不完整交换的有界试探

为了突破完整交换单位的限制，程序允许只选一个十四块 bundle 的任意子集，并删除当前 packing 中与它冲突的全部旧块。若新子集为 \(S\)，旧冲突邻集为 \(N(S)\)，净增量为

\[
|S|-|N(S)|.
\]

因为同一 bundle 内的新块彼此兼容，最大净增量是一个精确最大闭包问题：源到每个新块容量一，新块到其旧冲突块容量大于十四，旧块到汇容量一。最小割给出最优子集。程序另以一百个小实例的全部子集枚举检查了实现。

对当前 314 块实例完整扫描 480 个 bundles，没有正增益子交换。另检验了字典序目标“净增块优先，其次减少投影秩三图平面数”：新块收益 256，删除图平面的费用 255，删除其他块的费用 256。这允许中性但释放图平面线覆盖的交换，并保证同一块数下图平面数量严格下降。完整扫描仍没有这种中性移动。两个扫描分别耗约 0.042 与 0.065 秒，记录见 [data/construction-partial-trade-result.json](data/construction-partial-trade-result.json) 和 [data/construction-neutral-trade-result.json](data/construction-neutral-trade-result.json)。

这只是当前实例对单 bundle 子交换的局部停滞证据。一个有意义的下一步是联合两个 bundles：它们可能分担旧图平面的不同已覆盖线，从而共享删除费用。此时必须加入新块之间的冲突约束，单纯最大闭包只给上界，不能直接把其解作为 packing。另一个方向是改变 rank-one 补全以改变旧块冲突邻集。尚未执行或证明这些后续路线成功。

## 复现与资源

从研究单元目录运行：

~~~sh
UV_CACHE_DIR=/tmp/binary-q-fano-uv-cache uv run --no-project work/construction_probe.py --all-scalars
UV_CACHE_DIR=/tmp/binary-q-fano-uv-cache uv run --no-project work/construction_probe.py --complete-example 0 --thresholds 35 34 --seconds 15
UV_CACHE_DIR=/tmp/binary-q-fano-uv-cache uv run --no-project work/construction_probe.py --complete-orbits --seconds 15
UV_CACHE_DIR=/tmp/binary-q-fano-uv-cache uv run --no-project work/construction_probe.py --partial-trades-from work/data/construction-residual-0-k34.json --neutral-graph-expurgation --seconds 30
~~~

完整构造、480 图计数、四团归一化、轨道分类及四个代表补全的最终一次复现合计约 0.72 秒。曾有一个直接对全部残余候选使用通用计数器的 30 秒试探返回 UNKNOWN，这不是排除证据。随后改用竖直线分组编码，得到了上述已检查的 UNSAT 和 SAT。所有计算单进程执行，未运行全 11811 平面的无结构长搜索，累计计算远低于六百秒预算。

唯一需要 SAT 排除的公式为 [data/construction-residual-0-k35.cnf](data/construction-residual-0-k35.cnf)，保留的 [DRAT 证明](data/construction-residual-0-k35.drat.gz) 经 gzip 无损压缩后为 127 字节，原始证明为 148 字节。原始证明的 SHA-256 为 `61dae38c91a35ff971bddc8c09db260f2574699f79927b327145438be74a6005`，CNF 的 SHA-256 为 `81552e1a221815e3f482ebddbecd75d06edce0cac93e01db641467ce4e70057a`；压缩回读及 `drat-trim` 均已核验。轨道 0 的重新编码与该 CNF 逐字节相同。

所有保留实例都由 [finite_geometry.py](finite_geometry.py) 的确定性子空间模型验证逐线互不重复，并另核对了向量集合交维。文档、JSON 均明确标示 `is_complete_design=false`。尚未获得 381 个 blocks，也未得到一般不存在性证明。
