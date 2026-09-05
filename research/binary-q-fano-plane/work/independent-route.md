# 超平面仿射扩张路线

本记录是部分进展，未决定 \(S_2(2,3,7)\) 是否存在。它给出一个无对称假设的等价扩张问题、其 Fourier 与模 \(2\) 弱化、局部模 \(2\) 弱化总可解的证明，以及一个通过弱化但尚未完成扩张的显式超平面配置。

来源边界：先完整阅读本单元的 [`ENTRY.md`](../ENTRY.md)，本路线推导期间未读取输入论文，未检索互联网研究文献。有限几何计数、仿射等价形式、Fourier 推导和局部模 \(2\) 命题均另经独立研究子智能体复核。本记录不声称文献新颖性。

## 超平面配置

设假定的设计为 \(\mathcal D\)，固定六维子空间 \(H\leq V=\mathbb F_2^7\)，记

\[
\mathcal C=\{B\in\mathcal D:B\leq H\}.
\]

每个点恰在 \(21\) 个 blocks 中，因为过一点的二维空间有 \(63\) 个，每个过该点的 block 包含其中 \(3\) 个。全局有 \(381\) 个 blocks。

每个不含于 \(H\) 的 block 与 \(H\) 交于二维空间；而 \(H\) 中的二维空间有 \(651\) 个。故

\[
7|\mathcal C|+(381-|\mathcal C|)=651,
\qquad |\mathcal C|=45.
\]

对 \(d\in H\setminus\{0\}\)，若 \(c_d\) 个内部 blocks 经过 \(d\)，则计数 \(H\) 内过 \(d\) 的 \(31\) 个二维空间得到

\[
3c_d+(21-c_d)=31,
\qquad c_d=5.
\]

因此任何可扩张的 \(\mathcal C\) 必须满足：共有 \(45\) 个三维空间，不同成员交维至多 \(1\)，每个非零向量恰在其中 \(5\) 个成员中。以下把满足这些条件的 \(\mathcal C\) 称为候选超平面配置，并不预设它可扩张。

记未被 \(\mathcal C\) 覆盖的二维方向集合为

\[
\mathcal R=\{L\leq H:\dim L=2,\ L\nleq B\text{ 对所有 }B\in\mathcal C\}.
\]

则

\[
|\mathcal R|=651-45\cdot7=336,
\qquad
\#\{L\in\mathcal R:d\in L\}=31-5\cdot3=16.
\]

另一个后续会用到的事实是：每个五维 \(K\leq H\) 恰含 \(\mathcal C\) 的 \(5\) 个成员。若其中有 \(c_K\) 个，则按 \(K\) 中的 \(31\) 个点计算点与 block 的关联数，有

\[
31\cdot5=7c_K+3(45-c_K),
\qquad c_K=5.
\]

这里每个不含于 \(K\) 的内部 block 与 \(K\) 交于二维空间，贡献 \(3\) 个点。

## 仿射等价形式

取 \(V=H\oplus\langle e\rangle\)，将外部点 \(e+x\) 与 \(x\in H\) 识别。一个不含于 \(H\) 的三维 block 唯一对应于

\[
L=B\cap H,
\qquad
A_L=x_L+L\subset H,
\qquad
B=L+\langle e+x_L\rangle.
\]

其中 \(A_L\) 是四点仿射平面。每个 \(L\in\mathcal R\) 恰好需要一个这样的 block；每个 \(L\) 有 \(16\) 个可选陪集。

**命题 1。** 候选配置 \(\mathcal C\) 可扩张为 \(S_2(2,3,7)\)，当且仅当可以对每个 \(L\in\mathcal R\) 选择一个陪集 \(A_L=x_L+L\)，使对于每个 \(d\ne0\)，下列 \(16\) 个仿射平面分割 \(H\)：

\[
\{A_L:L\in\mathcal R,\ d\in L\}.
\tag{1}
\]

证明：所有含于 \(H\) 的二维空间，已经分别由 \(\mathcal C\) 或唯一指定方向 \(L\in\mathcal R\) 的外部 block 覆盖。任意不含于 \(H\) 的二维空间有形式

\[
\langle d,e+x\rangle,
\]

其两个外部点对应仿射线 \(\{x,x+d\}\)。它位于所选外部 block 中，当且仅当 \(d\in L\) 且 \(x\in A_L\)。因此恰好覆盖一次与式 (1) 等价。反向据所选陪集定义全部 \(336\) 个外部 blocks，即得到所需设计。证毕。

等价地，这 \(336\) 个四点仿射平面须恰好覆盖 \(H\) 的全部 \(\binom{64}{2}=2016\) 个无序点对，每个仿射平面覆盖 \(6\) 个点对；另外每个允许方向必须出现一次。该表述保留了全部扩张条件，没有加入群作用假设。

## Fourier 条件

对 \(a\in H^*\)，记字符 \(\chi_a(x)=(-1)^{a(x)}\)。固定 \(d\ne0\)，式 (1) 等价于函数恒等式

\[
\sum_{\substack{L\in\mathcal R\\d\in L}}1_{x_L+L}(x)=1
\quad(x\in H).
\]

零字符的系数由 \(16\cdot4=64\) 自动满足。非零字符的系数为

\[
\sum_{x\in x_L+L}\chi_a(x)=
\begin{cases}
4(-1)^{a(x_L)},&L\leq\ker a,\\
0,&L\nleq\ker a.
\end{cases}
\]

所以完整条件等价于

\[
\sum_{\substack{L\in\mathcal R\\d\in L\leq\ker a}}
(-1)^{a(x_L)}=0
\quad(a\ne0,\ d\in\ker a\setminus\{0\}).
\tag{2}
\]

共有 \(63\cdot31=1953\) 条这样的整数等式；这里没有声称它们独立。

令 \(K=\ker a\)，并定义

\[
r_K(d)=\#\{B\in\mathcal C:d\in B\leq K\}.
\]

在 \(K\) 内经过 \(d\) 的二维空间共有 \(15\) 个。经过 \(d\) 的 \(5\) 个内部 blocks 中，含于 \(K\) 的贡献 \(3\) 个这样的空间，其余各贡献 \(1\) 个。因此式 (2) 的项数为

\[
M_{a,d}=15-\bigl(3r_K(d)+5-r_K(d)\bigr)=10-2r_K(d).
\]

于是式 (2) 也可写成平衡条件

\[
\#\{L\in\mathcal R:d\in L\leq K,\ a(x_L)=1\}=5-r_K(d).
\tag{3}
\]

不同字符下的符号不能独立选择：同一个 \(x_L\in H/L\) 必须同时产生它们，特别是 \(a,b\in L^\perp\) 时符号满足 \(s_L(a+b)=s_L(a)s_L(b)\)。

## 模二弱化

将式 (3) 模 \(2\) 化，得到线性必要条件

\[
\sum_{\substack{L\in\mathcal R\\d\in L\leq K}}a(x_L)
=5-r_K(d)\pmod2.
\tag{4}
\]

每个 \(x_L\in H/L\) 需要 \(4\) 个二元坐标，所以共有 \(336\cdot4=1344\) 个变量。所有式 (4) 可直接用二元高斯消元检查。它只要求式 (2) 左侧为 \(4\) 的倍数，仍允许非零值。

### 固定方向时总相容

**命题 2。** 固定 \(d\ne0\)，仅保留式 (4) 中该 \(d\) 的 \(31\) 条方程，并暂时忽略这些变量在其他方向方程中的共享关系，则方程总可解。其系数秩通常为 \(15\)；当残余方向在 \(H/\langle d\rangle\) 中恰构成一个不含 \(0\) 的仿射超平面时，秩为 \(14\)。

证明：置 \(Q=H/\langle d\rangle\cong\mathbb F_2^5\)。含 \(d\) 的 \(16\) 个 \(L\in\mathcal R\) 对应 \(Q\) 中 \(16\) 个不同非零向量，记其集合为 \(R_d\)，元素为 \(\ell\)。其余 \(15\) 个非零向量被经过 \(d\) 的 \(5\) 个内部 blocks 的商空间分割为 \(5\) 个二维空间的非零向量集。每个这样的三点集之和为 \(0\)，因此

\[
\sum_{\ell\in R_d}\ell=0.
\]

令 \(P\) 为 \(Q^*\) 上常数项为 \(0\)、Boolean 次数至多 \(2\) 的函数空间。采用 \(a_i^2=a_i\) 后的规范形式

\[
f(a)=\sum_i c_i a_i+\sum_{i<j}c_{ij}a_i a_j,
\qquad \dim P=5+10=15.
\]

局部方程左侧是线性映射

\[
\Phi((x_\ell))(a)
=\sum_{\ell\in R_d}a(x_\ell)(1+a(\ell)),
\qquad x_\ell\in Q/\langle\ell\rangle.
\]

它不依赖 \(x_\ell\) 的代表元，因为 \(a(\ell)(1+a(\ell))=0\)。若 \(w(a)=\#\{\ell:a(\ell)=1\}\)，则 \(w(a)\) 为偶数，目标函数满足

\[
g(a)=\frac{16-w(a)}2\pmod2
=\binom{w(a)}2\pmod2
=\sum_{\ell<\ell'}a(\ell)a(\ell')\in P.
\]

这里 \(g(0)=0\)，所以加入零字符并不增加约束。

用对称 \(5\times5\) 矩阵 \(S\) 参数化 \(P^*\)，定义配对

\[
\lambda_S(f)=\sum_iS_{ii}c_i+\sum_{i<j}S_{ij}c_{ij}.
\]

交叉项只配对一次；此式不是矩阵 trace 配对。置 \(b=\operatorname{diag}(S)\)，直接展开可得

\[
\lambda_S\bigl(a(x)(1+a(\ell))\bigr)
=x^{\mathsf T}(b+S\ell).
\]

故 \((\operatorname{Im}\Phi)^\perp\) 恰由满足 \(S\ell=b\) 对每个 \(\ell\in R_d\) 成立的对称矩阵组成。

固定 \(\ell_0\in R_d\)，令 \(D=\operatorname{span}\{\ell+\ell_0:\ell\in R_d\}\)。由于 \(R_d\) 有 \(16\) 个元素，\(\dim D\geq4\)。若 \(\dim D=5\)，则 \(SD=0\) 强迫 \(S=0\)，所以 \(\Phi\) 满射 \(P\)，秩为 \(15\)。

若 \(\dim D=4\)，则 \(R_d=\ell_0+D\)，且因 \(0\notin R_d\)，存在唯一非零 \(v\in Q^*\) 使

\[
R_d=\{\ell:v\cdot\ell=1\}.
\]

由 \(SD=0\) 及 \(S\) 对称可知 \(S=t vv^{\mathsf T}\)，其中 \(t\in\mathbb F_2\)。反过来这两个矩阵确实满足 \(S\ell=\operatorname{diag}(S)\)。此时唯一非零湮灭子是求值 \(f\mapsto f(v)\)，所以

\[
\operatorname{Im}\Phi=\{f\in P:f(v)=0\},
\qquad\operatorname{rank}\Phi=14.
\]

但

\[
g(v)=\binom{16}{2}=120=0\pmod2,
\]

故目标函数仍在像内。证毕。

这说明模 \(2\) 路线若有障碍，只能来自不同 \(d\) 共享同一 \(x_L\) 的全局相容性；逐点检查本身不会排除候选配置。完整整数条件还包含进一步限制。

### 全方向算子的像

令 \(T_{\mathrm{all}}\) 表示允许 \(H\) 中全部 \(651\) 个二维方向拥有变量 \(x_L\in H/L\) 时，式 (4) 左侧给出的线性算子；它有 \(2604\) 列。令 \(T_{\mathcal R}\) 表示只保留允许方向的 \(1344\) 列。

**命题 3。** 对任意候选配置 \(\mathcal C\)，式 (4) 的右侧向量必属于 \(\operatorname{Im}T_{\mathrm{all}}\)。若 \(\operatorname{rank}T_{\mathcal R}=\operatorname{rank}T_{\mathrm{all}}\)，则该候选的模 \(2\) 系统自动相容。

证明：对每个 \(B\in\mathcal C\)，构造仅支撑于其 \(7\) 个二维子空间上的变量向量，在 \(L\leq B\) 处取 \(x_{B,L}\in B\setminus L\)。这是 \(B/L\) 的唯一非零类，故在 \(H/L\) 中定义无歧义。

对固定 \((a,d)\)，若 \(d\notin B\)，贡献为 \(0\)；若 \(d\in B\leq\ker a\)，所有 \(a(x_{B,L})=0\)；若 \(d\in B\nleq\ker a\)，只有 \(L=B\cap\ker a\) 贡献，且贡献为 \(1\)。合起来，该 block 的贡献为

\[
1_{d\in B}+1_{d\in B\leq\ker a}.
\]

对 \(\mathcal C\) 求和，并用每点度 \(5\)，恰得到 \(1+r_{\ker a}(d)\)，也就是式 (4) 的右侧。最后 \(\operatorname{Im}T_{\mathcal R}\subseteq\operatorname{Im}T_{\mathrm{all}}\)，同秩时两像相同。证毕。

因此，模 \(2\) 筛选若要排除某个候选，删列后至少必须发生秩下降；秩下降本身仍不充分。尚未证明所有允许的 \(\mathcal C\) 都保持全算子的秩。

## 显式候选与计算

取

\[
H=\mathbb F_{64}=\mathbb F_2[g]/(g^6+g+1),
\qquad
B_0=\operatorname{span}_{\mathbb F_2}\{1,g,g^4\}.
\]

用二进制位表示多项式系数时，\(B_0\setminus\{0\}\) 为

\[
\{1,2,3,16,17,18,19\}.
\]

这些向量的 \(g\) 对数集合为

\[
D_0=\{0,1,4,6,16,24,33\}\subset\mathbb Z/63\mathbb Z.
\]

其 \(42\) 个有序非零差互不重复，所以 \(63\) 个倍乘空间 \(g^iB_0\) 两两交维至多 \(1\)。这些对数模 \(7\) 恰为全部 \(7\) 个剩余类，因此

\[
\mathcal C_j=\{g^{j+7k}B_0:0\leq k<9\}
\quad(0\leq j<7)
\]

各自为一个三维 spread。于是

\[
\mathcal C=\bigcup_{j=0}^4\mathcal C_j
\tag{5}
\]

是具有 \(45\) 个 blocks、每点度 \(5\) 的显式候选。脚本逐个检验所有非零域元素、spread 分割以及全部 block 对的交集；它不依赖这些构造断言未经检查地成立。

脚本还用种子 \(\{1,2,3,48,49,50,51\}\) 给出第二个坐标实例。它与式 (5) 线性等价：映射 \(x\mapsto g^{61}x^8\) 将第一种子映为第二种子，并因 \(8\equiv1\pmod7\) 将相同五个剩余类选出的配置相互对应。因此下表不代表两个不同同构类。

可重跑的实现为 [`independent_probe.py`](independent_probe.py)，记录为 [`data/independent-probe.jsonl`](data/independent-probe.jsonl)。2026-09-06 使用 Python `3.14.6`、CaDiCaL `3.0.1`，标准库执行得到：

| 检查 | 第一坐标实例 | 第二坐标实例 |
|---|---:|---:|
| 内部 block 数 | 45 | 45 |
| 336 方向系统的变量数 | 1344 | 1344 |
| 方程数 | 1953 | 1953 |
| 336 方向系统的秩 | 749 | 749 |
| 全 651 方向系统的秩 | 749 | 749 |
| 模 \(2\) 系统相容 | 是 | 是 |
| 局部系统秩为 15 的点数 | 63 | 63 |
| 五个内部 blocks 有公共点的五维截面数 | 0 | 0 |
| 确定性模 \(2\) 特解未满足的整数 Fourier 等式数 | 1366 | 1341 |
| 该特解的最大绝对字符和 | 8 | 8 |

模 \(2\) 系统各有 \(1344-749=595\) 个自由变量，即 \(2^{595}\) 个解。脚本重代入全部模 \(2\) 等式验证所取特解，然后另检查完整整数 Fourier 式；表中的失败数仅针对该特解，并不排除其他特解能够满足完整条件。五维截面无公共点的结论另经根研究任务独立计算复核。

## 完整扩张试算

完整扩张采用命题 1 的精确覆盖形式：

* 候选变量：每个 \(L\in\mathcal R\) 的 \(16\) 个陪集，共 \(5376\) 个。
* 覆盖对象：\(336\) 个方向与 \(2016\) 个无序点对，共 \(2352\) 个。
* 每个对象恰有 \(16\) 个候选；以一条至少选一子句和 \(\binom{16}{2}=120\) 条两两排斥子句编码恰选一。
* 用全局平移将第一个方向的所选陪集固定为包含 \(0\) 的陪集，加入一条单位子句；总共 \(284593\) 条子句。

平移规范化没有损失，因为 \(x\mapsto x+t\) 保持全部方向和点对覆盖条件，可将任意已选陪集平移到线性陪集。若返回 SAT，脚本独立验证所选陪集的全部覆盖对象，并恢复 \(381\) 个 blocks，逐一计数全部 \(2667\) 个二维空间。若仅返回 UNSAT 而无经检查的证明，脚本明确标为未认证，不能据此排除配置。

两个坐标实例各进行一次 \(5\) 秒限时求解，均超时，没有得到存在性或不存在性结论。每次求解使用单个 CaDiCaL 进程，两个实例顺序运行；没有以超时充当不可扩张证据。

研究负责人随后对第一坐标实例单独运行了一次 \(120\) 秒完整扩张，仍超时，没有获得模型或否定证书。独立记录见 [independent-extension-120s.json](data/independent-extension-120s.json)。这一次直接调用同一求解函数，未改变公式，也没有重复运行第二个等价实例。从 `research/binary-q-fano-plane/work/` 目录复现该单次预算：

```sh
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python - <<'PY' > data/independent-extension-120s.json
import json
from independent_probe import SEEDS, candidate_section, affine_extension
print(json.dumps({
    "seed": SEEDS[0],
    "extension": affine_extension(candidate_section(SEEDS[0]), 120),
}, indent=2))
PY
```

从仓库根目录重跑全部表格和限时试算：

```sh
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/independent_probe.py --full-rank --extension-seconds 5 > research/binary-q-fano-plane/work/data/independent-probe.jsonl
```

仅重跑确定性几何与线性代数检查：

```sh
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/independent_probe.py --full-rank
```

打印两个显式超平面配置的全部 block：

```sh
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/independent_probe.py --print-section
```

脚本的可选单实例求解上限为 \(20\) 秒，默认不运行 SAT。两个实例顺序执行，因此一次命令的求解部分最多 \(40\) 秒。默认和 `--full-rank` 仅需标准库；可选扩张使用已安装的 `cadical`。

## 缺口与后续

完整扩张条件仍未满足，也没有证明任何候选都不可扩张。本路线当前最强结果是精确等价形式和对模 \(2\) 弱化局限的刻画。

* 逐点的模 \(2\) 障碍已被命题 2 排除。继续寻找障碍，应考察跨方向共享变量或完整整数平衡，而非重复局部 parity 检查。
* 当前显式配置在模 \(2\) 层保持全算子秩。若要继续使用该筛选，优先证明所有候选都同秩，或找到合法候选导致秩下降；这是明确可检验的分岔。
* 完整整数条件 (2) 或 (3) 仍可能排除当前候选。需要完成求解并输出可检查的 UNSAT 证明，或得到满足全部点对条件的显式陪集集合。
* 即便认证当前候选不可扩张，也仅排除了这个超平面配置的等价类。排除所有 \(S_2(2,3,7)\) 仍需覆盖全部可能的 \(\mathcal C\)，或者得到不依赖其分类的全局矛盾。
