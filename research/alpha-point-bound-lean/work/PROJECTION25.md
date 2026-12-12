# 三组块商 spread 与六点余集

**几何命题。** 在二元 $S_2(2,3,7)$ 中，若所选 α 点集 $X$ 有 $n\ge22$ 个点，则某个六维超平面包含至少 $n-6$ 个所选点。换言之，若每个截面的交数至多为 $m$，则
$$
|X|\le\max(21,m+6).
$$
局部界 $m=19,18,17,16,15$ 分别给出全局界 $25,24,23,22,21$。每次应用都须先从设计公理取得相应的截面输入。下面处理的是完整设计中的 α 点，截面只需含所选点构成的焦点子集。

**English statement.** In a binary $q$-Fano plane, any set of at least 22 α points has a hyperplane missing at most six of its members.

**范围。** 下文只用[直接关联证明](INCIDENCE.md)中已形式化的设计基础、无三点共线及每块至多三个所选点。它独立于[加权路线](PROJECTION26.md)中的射影平面权重估计。四维的共面判断沿用 [PG3](../output/AlphaPointBound/PG3.lean)，两组 spread 的相容线唯一性见 [PG3Heavy](../output/AlphaPointBound/PG3Heavy.lean)。新增的数学步骤和已在 Lean 中验证的声明应按[实际核验记录](STATE.md)区分。

## 固定三点块

写 $V=\mathbb F_2^7$。维数均为向量维数，点为非零向量。设 $X$ 为真实设计的全局 α 点集的任一子集，即这些点的派生 spread 均为 geometric。反设 $n=|X|\ge22$ 且 $n>m+6$。由[上游的一般截面界](../output/D5/S3/Geometry/FiniteGeometry/BinaryHyperplaneSections/Bound42.lean)，$X$ 张成 $V$。由[块商引理](../output/AlphaPointBound/Cap.lean)，$X$ 无三点共线，每块至多有三个所选点。

必有一块 $B$ 含三个所选点。否则对每个 $p\in X$，过它的 21 块分割其余 $n-1\ge21$ 个点，每块恰含一个其它所选点。取交数最大的超平面 $H$，则 $X\cap H$ 张成 $H$，否则可保留这一交集并在某个超平面中另加一个 $H$ 外的所选点。对每个 $p\in X\cap H$，$H$ 内的五个过点块全有正标记，由[完整星论证](../output/AlphaPointBound/Marked.lean)至多有四个这样的中心。于是所有超平面交数至多四，与 $63n>127\cdot4$ 矛盾。此处的等号分支也排除了 $n=22$ 且无三点块的情形。

记 $B$ 中所选点为 $p_1,p_2,p_3$，它们构成 $B$ 的一组基。

置 $Q=V/B$，记 $\pi:V\to Q$。$B(a,b)$ 表示两不同点的共有块。中心为 $p_i$ 且包含 $B$ 的 β 平面给出 $Q$ 中的一个线 spread $S_i$，其过 $o=\pi(x)\ne0$ 的线是
$$
L_i(o)=(B+B(p_i,x))/B.
$$
三个 spread 两两无公共线。若 $x\in X\setminus B$，三条 $L_i(o)$ 不共面，否则该面的原像内，以 $x$ 为中心的 β 平面包含整个 $B$，会迫使 $x\in B$。这一不共面条件记作 $\operatorname{OffPlane}(o)$。

记非零投影的重数为 $n_o=|X\cap\pi^{-1}(o)|$。在同一陪集内，相差 $p_1$ 的两个点不能同时属于 $X$，故 $n_o\le4$。若 $n_o\ge2$，则
$$
W=\pi^{-1}(\langle o\rangle)
$$
由 $X\cap W$ 张成，因为 $p_1,p_2,p_3$ 张成 $B$，再加该陪集内任一点即可。记 $D=V/W$，$\sigma:V\to D$ 为商映射。

## 过五维空间的三个超平面

固定同一非零投影的两个不同所选点 $x,y$。块 $R=B(x,y)$ 包含 $x+y\in B$。它不能包含于 $W$，因为 $W$ 四维已含 $B$，两个不同块在四维内必共线。因此 $R\cap W=\langle x,y\rangle$，$K=\pi(R)$ 是 $Q$ 内过 $o$ 的一条线，$F=B+R$ 五维，$F/W$ 的非零向量记为 $d$。

$D$ 中过 $d$ 的三个二维空间对应过 $F$ 的三个超平面。若其中两个超平面都不被各自的所选点张成，那么 $\sigma X$ 包含于一个二维空间和一个额外方向的并。事实上，两个不张成截面在 $D$ 中各至多占一个非零方向，因为 $X\cap W$ 已张成 $W$。$d$ 不能被占，否则整个 $X$ 落在第三个超平面。故前两面在 $d$ 外各选一个方向 $a,b$ 即可涵盖其中的外点，若没有外点就任选一个方向。第三面中除 $d$ 外的两个方向为 $a+b$ 和 $a+b+d$。于是 $\langle a,b\rangle$ 外至多还需后一个方向。

若每个 $D$ 非零方向的所选点数至多六，这就给出 $n\le m+6$ 的矛盾。因此在此容量条件下，至少两个超平面被各自的所选点张成。下面先对高重投影证明一个较弱而足用的结论，再据此取得统一容量，避免循环。

## 二项和与高重投影

若 $x+y=p_i+p_j$，令 $H_0=B+B(x,p_i)+B(x,p_j)$。其商像是 $L_i(o)+L_j(o)$，故 $H_0$ 六维。$B(x,p_i)+B(x,p_j)$ 为中心 $x$ 且含 $y$ 的 β 平面，故 $F\subset H_0$。这说明 $K,L_i(o),L_j(o)$ 共面。$K$ 不能是 $S_i$ 或 $S_j$ 中的线，否则 $F$ 为相应 β 平面，$R$ 会含 $p_i$ 或 $p_j$，与 $R\cap B=\langle p_i+p_j\rangle$ 矛盾。

若 $n_o\ge3$，过 $F$ 的另外两个超平面中至少一个被其所选点张成。否则应用上一节的方向论证，额外方向在 $H_0/W$ 中且不等于 $d$。它正是 $L_i(o)$ 或 $L_j(o)$ 模掉 $o$ 的方向，因为 $K$ 与这两线不同。此方向的原像包含于一个以所选点为中心的 β 平面去掉 $W$ 的部分。β 平面至多有 $1+5\cdot2=11$ 个所选点，$W$ 已有 $3+n_o\ge6$ 个。因此额外方向至多有五个所选点，与 $n>m+6$ 矛盾。

取一个这样的张成超平面 $H\ne H_0$。令 $t\in R\setminus W$，$u=\pi(t)$。$u\in K$ 且 $u\ne o$。在 $H$ 的焦点交替型下以 $\lambda_a=\omega_H(a,\cdot)$ 表示焦点协向量。因 $R\subset H$，有
$$
\lambda_{p_i}(t)+\lambda_{p_j}(t)
=\lambda_x(t)+\lambda_y(t)=0.
$$
这里 $\lambda_{p_i}(t)=0$ 等价于 $B(p_i,t)\subset H$，也就是 $L_i(u)\subset H/B$。$K+L_i(u)$ 是过 $K$ 的一个平面，且不可能是 $H_0/B$，否则它会含同一 spread 的两条不同线 $L_i(o),L_i(u)$。同理 $K+L_j(u)$ 也只有除 $H_0/B$ 外的两个选项。因此上述相等性即使两值同为一也迫使 $K+L_i(u)=K+L_j(u)$。这给出第二处共面性。

在 [Lean 接口](../output/AlphaPointBound/PG3HeavyDef.lean)中，$K,L_i(v),L_j(v)$ 共面记为 $\operatorname{ThroughPair}(S_i,S_j,K,v)$。上述两处共面性及 $K\notin S_i,S_j$ 给出 $\operatorname{HeavyPair}(S_i,S_j,o)$。

当 $n_o\ge3$ 时，任选该陪集内三个所选点。三种两两差是 $B$ 中互异的非零向量，均不等于 $p_i$。三者和为零，故恰为三种二项和。于是三对 spread 都满足上述条件。[两对相容性的唯一性](../output/AlphaPointBound/PG3Heavy.lean)给出这样的 $o$ 至多一个。

现在对任一 $n_o\ge2$，$D$ 中一个非零方向在 $Q$ 中恰有两个原像点。一个至多四重，另一个至多二重，故容量至多六。于是过 $F$ 至少有两个张成超平面。二项和的共面论证因此适用于所有 $n_o\ge2$。

## 三项和

若 $x+y=p_1+p_2+p_3$，对于每一对 $i,j$，$K,L_i(o),L_j(o)$ 都不共面。否则对应六维原像中的 $\beta_H(x)$ 包含 $p_i,p_j$ 和 $x+y$，这三点已张成 $B$，矛盾。这也排除了 $K$ 在任一 spread 中。

仍取 $t\in R\setminus W$，$u=\pi(t)$。对每个 $i$，$K+L_i(u)$ 均为过 $K$ 的一个平面。对过 $F$ 的任意张成超平面 $H$，
$$
\lambda_{p_1}(t)+\lambda_{p_2}(t)+\lambda_{p_3}(t)
=\lambda_x(t)+\lambda_y(t)=0.
$$
故有奇数个 $i$ 满足 $K+L_i(u)=H/B$。至少两个超平面可用，各得到正奇数次。总共只有三次，故这两个各一次、第三个也一次。即三条过 $u$ 线中任意两条都不与 $K$ 共面。这个计数也适用于三个超平面全张成的情形。

因此在[四维商接口](../output/AlphaPointBound/PG3HeavyBoundaryDef.lean)中，$\operatorname{Apart}$ 在 $o,u$ 两点都成立，$K$ 即 $\operatorname{ThreeTerm}$ 的见证。无三点共线排除了 $x+y=p_i$，所以每个 $n_o\ge2$ 的方向均满足 $\operatorname{DoublePoint}$，即三种 $\operatorname{HeavyPair}$ 或 $\operatorname{ThreeTerm}$ 至少一个成立。

## 四维有限引理

给定 $Q$ 中两两无公共线的三个 spread，且有某点满足 $\operatorname{OffPlane}$，以下两种情形至少一种成立。

* 有一个三维子空间 $E$，它的所有非零点均不满足 $\operatorname{OffPlane}$。
* 有一个三维子空间 $N$，它包含所有同时满足 $\operatorname{OffPlane}$ 和 $\operatorname{DoublePoint}$ 的非零点，且至少有两个 $N$ 外的点不满足 $\operatorname{OffPlane}$。

以下给出可直接复核的有限证明。取一个满足 $\operatorname{OffPlane}$ 的点及三条过点线上各一个异于该点的非零向量作为基。非共面性保证这四个向量独立。按基编码为 $1,2,4,8$，加法为按位异或 $\oplus$。三组 spread 分别含 $\{1,2,3\}$、$\{1,4,5\}$、$\{1,8,9\}$。

用[先前完整枚举](../output/AlphaPointBound/PG3Table.lean)生成 spread。每次取首个未覆盖的标号 $p$，选择未用的 $q,r$ 使 $q<r$ 且 $r=p\oplus q$，再从剩余标号继续。三种指定首线各得八组，保留两两无公共线的有序三元组共 120 组。

对点 $v$，记 $a,b,c$ 为三条过点线各自选定的另一个点。以下等式均在模 $\langle v\rangle$ 下判断，换代表不影响结论。

* 三线共面恰当 $a+b=c$。这是三维商中三个互异非零向量线性相关的条件。
* 对第一、第二组，若有 $\operatorname{HeavyPair}$，第二见证点 $u$ 必为 $a+b$ 或 $a+b+v$。在 $u$ 处，前两条过点线的另点之和必须模 $\langle u\rangle$ 等于 $v$。其余两对同理。
* 若有 $\operatorname{ThreeTerm}$，过 $v$ 的四条线任三不共面，故另点模 $\langle v\rangle$ 为四个和为零的向量，$u$ 必为 $a+b+c$ 或 $a+b+c+v$。在 $u$ 处，任一对的另点之和都不能模 $\langle u\rangle$ 等于 $v$。

对每组逐点作上述测试。用 $1\le h\le15$ 枚举可能的平面，平面内的标号 $v$ 满足 $h$ 和 $v$ 的四位内积为零。16 组有含七个共面点的平面。另 104 组各恰有两个共面点，其余 13 点中通过二重方向测试的七点恰为一个平面的全部非零点。这里只需要必要性测试覆盖所有真实的二重方向，不将通过测试的方向认定为实际二重方向。

## 设计结论

[Bound22](../output/AlphaPointBound/Bound22.lean) 及[独立导入日志](verification/bound22.log)给出从设计推出至多 22 个 α 点的完整形式化。

第一种情形只剩八个允许的非零投影，故 $n\le3+2\cdot8+2=21$。第二种情形的 $\pi^{-1}(N)$ 是一个超平面，包含至多 $m$ 个所选点。$N$ 外八个方向至少两个被禁，其余方向都至多一重。因此 $n\le m+6$。两种情形均矛盾。

在设计的无条件应用中，若 $n>21$，所选点张成七维环境，故可用[十六点截面界](SECTION.md)。进一步用[十五点截面界](SECTION15.md)，即可排除 22 点。已完成的[全局应用](../output/AlphaPointBound/Bound21.lean)和[公理审计](verification/bound21.log)也覆盖展开的三条设计公理。上述论证均保留 $n$ 为变量。

## 引理映射

下表列出几何步骤。各模块的完成情况与公理检查见[实际构建记录](STATE.md)。

| 几何论证 | 本机 Lean 声明 |
| --- | --- |
| 取得三点块，含 $n=22$ 情形 | [Design.has_three](../output/AlphaPointBound/Bound22.lean#L528) |
| 过五维空间的另一张成超平面 | [spanning_alternative](../output/AlphaPointBound/ExtensionLayer.lean) |
| 两项和的两处共面 | [Design.heavy_with](../output/AlphaPointBound/HeavyPair.lean) |
| 大纤维唯一 | [Design.unique_large_fiber_with](../output/AlphaPointBound/HeavyLine.lean) |
| 统一容量六 | [Design.fiber_total、Design.layer_six](../output/AlphaPointBound/Bound22.lean#L11) |
| 三项和的交替型约束 | [Design.row_test、Design.third_row](../output/AlphaPointBound/Bound22.lean#L174) |
| 三项和的两处不共面 | [Design.apart_first、Design.apart_second、Design.three_term](../output/AlphaPointBound/Bound22.lean#L258) |
| 投影的两项必要条件 | [Design.off_plane、Design.double_point](../output/AlphaPointBound/Bound22.lean#L410) |
| 归一化检查及几何翻译 | [PG3.Decision.result_of_normalized](../output/AlphaPointBound/PG3HeavyDecision.lean)、[PG3.boundary](../output/AlphaPointBound/PG3HeavyBoundary.lean) |
| 两种平面的计数 | [Design.not_boundary](../output/AlphaPointBound/Bound22.lean#L612) |
| 六点余集与全局应用 | [Design.six_outside、alpha_le_22](../output/AlphaPointBound/Bound22.lean)、[alpha_le_21](../output/AlphaPointBound/Bound21.lean) |
