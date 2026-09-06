# 二十八 alpha 点的五个非焦点根块边界

在真实二十八 alpha 点设计的二共同原像分支中，固定一个恰有一个额外内部非各向同性块的十六焦点截面。若它恰有五个非焦点根块，则唯一外部过根块与唯一避根内部块的正交补，必须恰有两个公共外部点；它们的二维交空间非退化。本文只排除两个外部四点集不相交的情形，没有排除整个五块分支。

本文件全部三十二个编号式、两处完整逐点关联表及结论范围，已通过作者、主线与指定唯一非作者的实际全文逐式纯手复核。本文没有执行研究程序、枚举、求解器或网络检索，没有读取旧 native 记录，也没有修改其他证明或规范摘要。

## 当前截面的明确前提

设完整二元 \(q\)-Fano plane 的全局 alpha 点集为 \(X\)，且 \(|X|=28\)。采用统一十六焦点截面界，并固定一个五维空间 \(W\)，满足

\[
|X\cap W|=10,\qquad W\text{ 非 beta}.
\tag{1}
\]

本文只研究[十点截面共同 spread](alpha-twenty-eight-common-spread.md)中的二共同原像分支。两个实际共同各向同性原像记为 \(R_1,R_2\)，各含五个 alpha 点。\(W\) 内共有五个实际块，其中四个通过共同非零根点 \(r\)，另一个避开 \(r\)。

固定一个包含 \(W\) 的六维超平面 \(H\)。其全部焦点集及唯一相容非退化交替型记为 \(T,\omega\)。当前饱和性给出

\[
T=X\cap H,\qquad |T|=16,
\qquad W=r^\perp,
\qquad r\notin T.
\tag{2}
\]

除非明确写出商空间下标，本文的正交补全部在 \(H\) 内相对于 \(\omega\) 取得。各向同性实际块简称 ISO，非各向同性实际块简称 NI。

进一步限定：两个额外内部过根块中，恰有一个为 NI，记为 \(E\)；另一个为 ISO，记为 \(F\)。于是五个实际内部块恰为

\[
R_1,R_2,E,F,D,
\qquad r\in R_1,R_2,E,F,
\qquad r\notin D.
\tag{3}
\]

三个块 \(R_1,R_2,F\) 为 ISO，\(E\) 为 NI 且根为 \(r\)。当前截面经过 \(r\) 的五个实际块已经包含式 (3) 中四个，因此还有唯一一个外部过根块 \(B\not\subset W\)。

[二共同块对偶平衡](alpha-twenty-eight-two-block-balance.md)已证明：\(D,B\) 都是没有焦点的 NI 块，而 \(E\) 的根 \(r\) 也不是焦点。记

\[
d=\operatorname{rad}(D),\qquad
b=\operatorname{rad}(B),
\tag{4}
\]

这里及下文以 \(\operatorname{rad}(Q)\) 表示 NI 块根空间的唯一非零向量。因为 \(D\) 避开 \(r\)，而 \(B\) 含 \(r\) 却不包含于 \(r^\perp\)，有

\[
d\ne r,\qquad b\ne r,
\qquad d,b\in W.
\tag{5}
\]

该截面的非焦点根块数已经满足 \(z\ge5\)。以下额外假设恰有

\[
\mathcal Z=\{E,D,B,G_1,G_2\},
\qquad z=5.
\tag{6}
\]

它不是关于任意五个 NI 块的前提，也没有假设每个二共同原像截面都满足式 (6)。

## 五块的通用平衡

对非零点 \(x\)，以 \(\mathbf1_Q(x)\) 表示 \(x\in Q\) 的指示函数。[非焦点根块的逐点对偶平衡](nonfocal-radical-dual-balance.md)适用于当前真实正则四十五块截面，给出

\[
\sum_{Q\in\mathcal Z}\mathbf1_Q(x)
=\sum_{Q\in\mathcal Z}\mathbf1_{Q^\perp}(x)
\qquad(x\ne0).
\tag{7}
\]

同一通用结果还给出按块计重的根向量和

\[
\sum_{Q\in\mathcal Z}\operatorname{rad}(Q)=0.
\tag{8}
\]

这些结论使用相容非退化型及焦点星的通用性质，不要求有十七个焦点。

式 (6) 中不能有任何一对实际互为正交补的块。否则从式 (7) 两侧删去该对，余下三个实际 NI 块仍为逐点平衡子族。通用的三块排除证明只使用 NI 性质、块间不共线及逐点等式，因此仍适用于这个剩余子族并给出矛盾。因此特别有

\[
B\ne D^\perp.
\tag{9}
\]

这只排除了当前五块子族中的互补对，没有把所有五块平衡子族作分类。

由于 \(W\) 的全部内部块已经由式 (3) 列尽，其中 NI 块只有 \(E,D\)，两个 \(G_j\) 都在 \(W\) 外。当前截面的全部五个过 \(r\) 块也已经由 \(R_1,R_2,E,F,B\) 列尽，所以 \(G_j\) 都避开 \(r\)。令

\[
A_j=G_j^\perp\qquad(j=1,2).
\]

对任意三维 \(Q\le H\)，由 \(W=r^\perp\) 有

\[
Q^\perp\subseteq W\ \Longleftrightarrow\ r\in Q,
\qquad
r\in Q^\perp\ \Longleftrightarrow\ Q\subseteq W.
\tag{10}
\]

于是

\[
G_j\not\subset W,\quad r\notin G_j,
\qquad A_j\not\subset W,\quad r\notin A_j.
\tag{11}
\]

同时 \(E^\perp,B^\perp\subset W\)，而 \(D^\perp\not\subset W\) 且 \(r\in D^\perp\)。

## 缺失商线确定两个根的位置

令

\[
U=W/\langle r\rangle,\qquad \pi:W\longrightarrow U.
\]

\(\omega|_W\) 在 \(U\) 上诱导非退化交替型 \(\bar\omega\)。商空间内的正交补写作 \(\perp_U\)。记

\[
\bar R_j=R_j/\langle r\rangle,
\qquad \bar E=E/\langle r\rangle,
\qquad \bar F=F/\langle r\rangle.
\]

四条实际商线两两零交。它们覆盖十二个非零向量；四维空间全部非零向量的和为零，每条二元线的三个非零向量之和也为零，所以余下三个非零向量之和为零，因而唯一补成一条二维线 \(M_0\)。完整商 spread 为

\[
\mathcal S=\{\bar R_1,\bar R_2,\bar E,\bar F,M_0\}.
\tag{12}
\]

这里没有把 \(M_0\) 的原像当成实际块。

对 \(\mathcal S\) 的每条线取商正交补，仍得到完整 spread：两个原线零交，和为整个四维空间，所以两个正交补也零交。因此原 spread 与商对偶 spread 都对每个非零商点恰给出一次关联。

三条线 \(\bar R_1,\bar R_2,\bar F\) 为 ISO，与自己的商正交补相同。从这条逐点等式删去它们，得到

\[
\mathbf1_{\bar E}+\mathbf1_{M_0}
=\mathbf1_{\bar E^{\perp_U}}+\mathbf1_{M_0^{\perp_U}}.
\]

所以 \(\bar E^{\perp_U}\subseteq\bar E\cup M_0\)。一个线性空间包含于两个子空间的并，必包含于其中一个；否则分别取两边独有的向量，其和不在这个并中。各空间均二维，而 NI 的 \(\bar E\) 不可能等于自己的正交补，故

\[
M_0=\bar E^{\perp_U},
\qquad M_0^{\perp_U}=\bar E,
\qquad \pi^{-1}(M_0)=E^\perp.
\tag{13}
\]

最后一个等式是环境 \(H\) 内的正交补关系：\(E^\perp\subset W\)，其商像为 \(\bar E^{\perp_U}\)。特别地，\(M_0\) 也为 NI 商线。

因为 \(D\) 避开 \(r\)，\(\pi\) 在 \(D\) 上单射，其像 \(\bar D=\pi(D)\) 为 \(U\) 的三维超平面。设 \(\bar D\) 完整包含式 (12) 中 \(h\) 条线；其余线各与它交一个非零点。七点分割给出

\[
7=3h+(5-h),\qquad h=1.
\tag{14}
\]

\(\bar D\) 不能包含那四条实际商线中的任何一条，否则 \(D\) 会与相应实际块共享二维线。因此它唯一包含的商线正是 \(M_0\)。三维超平面 \(\bar D\) 的根空间等于 \(\bar D^{\perp_U}\)，所以

\[
\langle\pi(d)\rangle
=\bar D^{\perp_U}
\subseteq M_0^{\perp_U}=\bar E,
\qquad d\in E.
\tag{15}
\]

另一方面，\((B\cap W)/\langle r\rangle\) 为一维商空间。它的非零点不能落在四条实际商线中，否则 \(B\) 会与相应实际内部块共线；故该商点落在 \(M_0\)。由 \(b\in B\cap W\) 及式 (13)，有 \(b\in E^\perp\)。得到当前几何短结论

\[
\boxed{d\in E,\qquad b\in E^\perp,
\qquad\omega(d,b)=0.}
\tag{16}
\]

又因 \(E\) 为根 \(r\) 的 NI 块，\(E\cap E^\perp=\langle r\rangle\)。结合式 (5)，\(d,b\) 不同。式 (12)–(16) 不需要先假定 \(z=5\)，但后续排除只在式 (6) 下进行。

## 两个外部四点集

记

\[
C_B=B\setminus W,
\qquad C_D=D^\perp\setminus W.
\tag{17}
\]

两者各有四个点，分别是二维空间 \(B\cap W\)、\(D^\perp\cap W\) 的仿射陪集。由于两个三维空间都含 \(r\)，两集合均在平移 \(x\mapsto x+r\) 下不变，各分成两个 \(r\) 二点陪集。

如果 \(C_B=C_D\)，这些外部点张成各自的三维空间，会给出 \(B=D^\perp\)，违反式 (9)。若两集合有公共外部点 \(x\)，则 \(r,x\) 线性无关且同时属于 \(B,D^\perp\)；不同三维空间的交维至多二，故其外部交恰为 \(\{x,x+r\}\)。因此目前只剩

\[
|C_B\cap C_D|\in\{0,2\}.
\tag{18}
\]

本文要排除的仅是其中的零交情形。

## 外部零交强迫两组分配

反设

\[
C_B\cap C_D=\varnothing.
\tag{19}
\]

式 (7) 在 \(W\) 外化为逐点整数等式

\[
\mathbf1_B+\mathbf1_{G_1}+\mathbf1_{G_2}
=\mathbf1_{D^\perp}+\mathbf1_{A_1}+\mathbf1_{A_2}.
\tag{20}
\]

每个 \(G_j,A_j\) 都避开 \(r\)，故在任一二点陪集 \(\{x,x+r\}\) 中至多含一点。

取 \(C_B\) 的任一 \(r\) 陪集。左侧的 \(B\) 已贡献两次关联，右侧的 \(D^\perp\) 贡献零，\(A_1,A_2\) 合计至多贡献两次。因此两个 \(G_j\) 都不占该陪集，而两个 \(A_j\) 各占一点。对 \(C_D\) 的每个陪集反向使用同一论证，两个 \(G_j\) 各占一点，两个 \(A_j\) 均不占。

所以每个 \(A_j\cap B\) 都含来自两个不同 \(r\) 陪集的两个外部点，每个 \(G_j\cap D^\perp\) 也如此。这两个点张成二维空间；交维不能为三，因为 \(A_j,G_j\) 避开 \(r\)，而 \(B,D^\perp\) 含 \(r\)。于是

\[
\dim(A_j\cap B)=2,
\qquad \dim(G_j\cap D^\perp)=2
\qquad(j=1,2).
\tag{21}
\]

在 \(C_B\) 的两个陪集中，若 \(A_1\) 选取 \(x_1,x_2\)，\(A_2\) 就选取 \(x_1+r,x_2+r\)。两组各自的向量和相同，记为 \(t\)。因为来自不同陪集，\(t\ne0,r\)，且 \(t\in B\cap W\)。

实际块 \(G_1,G_2\) 交维至多一，它们的正交补也如此：

\[
\dim(A_1\cap A_2)
=6-\dim(G_1+G_2)
=\dim(G_1\cap G_2)\le1.
\]

故 \(A_1\cap A_2=\langle t\rangle\)。在 \(C_D\) 的两个陪集中同理构造非零点 \(s\ne r\)，得到

\[
A_1\cap A_2=\langle t\rangle,
\qquad G_1\cap G_2=\langle s\rangle,
\qquad t\in B\cap W,
\qquad s\in D^\perp\cap W.
\tag{22}
\]

## 对偶交维定位两个交点

对六维非退化空间中的三维子空间 \(P,Q\)，有

\[
\dim(P\cap Q^\perp)
=\dim(P^\perp\cap Q).
\tag{23}
\]

它可由两侧对应的配对矩阵互为转置得到，也可由正交补与维数公式直接推出。

式 (21)、(23) 给出

\[
\dim(G_j\cap B^\perp)=2,
\qquad\dim(A_j\cap D)=2.
\]

\(B^\perp\) 中两个二维空间 \(G_1\cap B^\perp\)、\(G_2\cap B^\perp\) 必有非零交点；由式 (22)，该点只能是 \(s\)，故 \(s\in B^\perp\)。同理，在三维空间 \(D\) 中比较两个 \(A_j\cap D\)，得到 \(t\in D\)。

由 \(B\) 的根 \(b\ne r\) 及 \(D\) 的根 \(d\ne r\)，有

\[
B\cap W=\langle r,b\rangle,
\qquad D^\perp\cap W=\langle r,d\rangle.
\]

结合式 (22) 及 \(s,t\ne r\)，得到

\[
\begin{aligned}
&t\in D\cap B,&&t\in\{b,b+r\},\\
&s\in D^\perp\cap B^\perp,&&s\in\{d,d+r\}.
\end{aligned}
\tag{24}
\]

由式 (16)，\(s\in E\)、\(t\in E^\perp\)。两者都不等于 \(r\)，而 \(E\cap E^\perp=\langle r\rangle\)，所以

\[
s\ne t,\qquad t\ne d.
\tag{25}
\]

第二个不等式还使用 \(d\in E\setminus\{r\}\)。

## 交点的完整逐项平衡

先在 \(s\) 处使用式 (7)。因为 \(E,B\) 是两个实际过 \(r\) 块，它们的交恰为 \(\langle r\rangle\)，故 \(s\in E\setminus\{r\}\) 不属于 \(B\)。又由式 (24)，\(s\in D\) 当且仅当 \(s=d\)，因为 \(r\notin D\)。令 \(\varepsilon_j=\mathbf1_{A_j}(s)\)。全部五项为

| 原块 | 在 \(s\) 的关联 | 对偶块 | 在 \(s\) 的关联 |
| --- | ---: | --- | ---: |
| \(E\) | \(1\) | \(E^\perp\) | \(0\) |
| \(D\) | \(\mathbf1_{\{d\}}(s)\) | \(D^\perp\) | \(1\) |
| \(B\) | \(0\) | \(B^\perp\) | \(1\) |
| \(G_1\) | \(1\) | \(A_1\) | \(\varepsilon_1\) |
| \(G_2\) | \(1\) | \(A_2\) | \(\varepsilon_2\) |

因为 \(A_1\cap A_2=\langle t\rangle\) 且 \(s\ne t\)，有 \(\varepsilon_1+\varepsilon_2\le1\)。逐点平衡遂成为

\[
3+\mathbf1_{\{d\}}(s)
=2+\varepsilon_1+\varepsilon_2\le3.
\tag{26}
\]

因此

\[
s=d+r,
\qquad\varepsilon_1+\varepsilon_2=1.
\tag{27}
\]

恰有一个 \(A_j=G_j^\perp\) 含 \(s\)，而两个 \(G_j\) 都含 \(s\)。所以 \(s\) 是其中一个 NI 块 \(G_j\) 的唯一非零 radical。

再在 \(t\) 处使用式 (7)。已有 \(t\in D\cap B\)，且 \(t\notin E\)。由于 \(D\cap D^\perp=\langle d\rangle\)、\(t\ne d\)，有 \(t\notin D^\perp\)。同样，\(t\in B^\perp\) 当且仅当 \(t=b\)。令 \(\eta_j=\mathbf1_{G_j}(t)\)。全部五项为

| 原块 | 在 \(t\) 的关联 | 对偶块 | 在 \(t\) 的关联 |
| --- | ---: | --- | ---: |
| \(E\) | \(0\) | \(E^\perp\) | \(1\) |
| \(D\) | \(1\) | \(D^\perp\) | \(0\) |
| \(B\) | \(1\) | \(B^\perp\) | \(\mathbf1_{\{b\}}(t)\) |
| \(G_1\) | \(\eta_1\) | \(A_1\) | \(1\) |
| \(G_2\) | \(\eta_2\) | \(A_2\) | \(1\) |

因为 \(G_1\cap G_2=\langle s\rangle\) 且 \(t\ne s\)，有 \(\eta_1+\eta_2\le1\)。因此

\[
2+\eta_1+\eta_2
=3+\mathbf1_{\{b\}}(t),
\qquad t=b+r,
\qquad\eta_1+\eta_2=1.
\tag{28}
\]

恰有一个 \(G_j\) 含 \(t\)，而两个 \(A_j=G_j^\perp\) 都含 \(t\)，所以 \(t\) 也是一个 \(G_j\) 的唯一非零 radical。

式 (25) 给出 \(s\ne t\)。同一个 NI 三维块不可能有两个不同非零根向量，故这两个根属于不同的 \(G_j\)。于是按适当次序，五个实际块的根恰为

\[
r,d,b,d+r,b+r.
\]

它们在二元空间中的向量和为

\[
r+d+b+(d+r)+(b+r)=r\ne0,
\tag{29}
\]

与式 (8) 矛盾。这证明外部零交假设 (19) 不可能。

## 剩余的二点外部交

结合式 (18)，当前 \(z=5\) 分支必须满足

\[
\boxed{|C_B\cap C_D|=2.}
\tag{30}
\]

取其中一个公共外部点 \(x\)。两个三维空间都含 \(r\)，又由式 (9) 不相等，所以

\[
B\cap D^\perp=\langle r,x\rangle.
\]

因为 \(x\notin W=r^\perp\)，二元域上有 \(\omega(r,x)=1\)，故该二维交空间非退化。

进一步，

\[
B=\langle r,b,x\rangle,
\qquad D^\perp=\langle r,d,x\rangle.
\]

所需配对为

\[
\omega(r,x)=1,
\qquad\omega(b,x)=\omega(d,x)=\omega(d,b)=0,
\qquad\omega(r,d)=\omega(r,b)=0.
\tag{31}
\]

其中 \(b\) 是 \(B\) 的根，\(d\in D\) 与 \(x\in D^\perp\) 正交，而 \(\omega(d,b)=0\) 已由式 (16) 给出。

对 \(\alpha r+\beta b+\gamma x\in B\)，与 \(D^\perp\) 的基 \(r,d,x\) 全部正交当且仅当 \(\gamma=\alpha=0\)，所以 \(B\cap D=\langle b\rangle\)。反向交换两组三维空间作同样计算，得到

\[
\boxed{
B\cap D=\langle b\rangle,
\qquad B^\perp\cap D^\perp=\langle d\rangle.}
\tag{32}
\]

因此 \(B\) 的根必须位于实际块 \(D\)，\(D\) 的根必须位于 \(B^\perp\)。这些是剩余二点外部交的必要位置关系。

## 结论范围

本文的前提同时包括真实 \(M=28\)、五维十点 non-beta 截面的二共同原像分支、所固定 \(H\) 恰有一个额外内部 NI 块，以及该截面恰有五个非焦点根块。仅在这些前提下，式 (30) 排除两个外部四点集不相交，剩余交空间必须为经过 \(r\) 的非退化二维空间，并满足式 (32) 的两个根交关系。

本文没有排除整个 \(z=5\) 分支，没有证明它可以扩张为真实四十五块截面，没有分类任意五块对偶平衡族，也没有处理其他 \(z\) 值、其他共同原像数或完整二元 \(q\)-Fano plane 的存在性。
