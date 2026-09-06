# 十六焦点截面的五焦点各向同性块

设六维正则四十五块截面的全部十六个焦点张成空间，相容交替型非退化，并且每个五维、三维子空间分别至多含十个、五个焦点。本文证明：一个实际五焦点各向同性块确定七个过块超平面的精确交数，一个为八、其余六个为十；其外部焦点在七个非零商纤维中的占数分别为一或二。该块内部没有非各向同性度四的焦点，全部这类焦点至多两个；若两个实际五焦点各向同性块交于非焦点，则整个截面没有非各向同性度四的焦点。

**审查状态。** 本稿的全部二十八个编号式及其推导已通过作者、主线与指定唯一非作者的实际全文逐式纯手复核。没有运行研究程序、枚举、求解器或网络检索，没有读取旧 native 记录，也没有修改其他证明或规范摘要。

## 明确的截面前提

设 \(H=\mathbb F_2^6\)，\(\mathcal B\) 为一个正则四十五块截面：实际块均为三维子空间，不同块不共享二维线，每个非零点恰位于五个实际块，每个五维子空间恰含五个实际块。记全部局部焦点集为 \(T\)，并假设

\[
|T|=16,\qquad \langle T\rangle=H.
\tag{1}
\]

焦点 \(p\) 的五个块构成完整星，覆盖其五维 beta 空间 \(\beta(p)\)。[部分极性延拓](polarity-extension.md#从焦点到交替型)在式 (1) 下给出唯一相容非退化交替型 \(\omega\)，满足

\[
\beta(p)=p^\perp
:=\{x\in H:\omega(p,x)=0\}
\qquad(p\in T).
\tag{2}
\]

本稿另外明确假设

\[
\begin{aligned}
|T\cap E|&\le10&&\text{对每个五维 }E\le H,\\
|T\cap D|&\le5&&\text{对每个三维 }D\le H.
\end{aligned}
\tag{3}
\]

式 (3) 是额外前提，不是本稿从任意十六焦点截面推出的结论。在真实二十八 alpha 点设计中，每个含十六个 alpha 点的六维超平面满足 \(T=X\cap H\)，并满足式 (1)–(3)；这些事实已由[二十八点截面边界](alpha-twenty-eight-boundary.md#实际设计的局部交替型)及其[小维交数界](alpha-twenty-eight-boundary.md#小维空间的交数界)证明。

称 \(\omega|_{B\times B}=0\) 的实际块为各向同性块，简称 ISO；其余实际块简称 NI。三维 NI 块的限制型秩二，radical 为一维。对焦点 \(p\)，令 \(k_p\) 为其 NI 块度，并记

\[
\tau=|\{p\in T:k_p=4\}|.
\tag{4}
\]

## 焦点星的通用性质

这里所用性质仅需式 (1)、(2) 及正则截面结构，不要求十七焦点。完整证明见[焦点与实际块的正交关系](polarity-extension.md#块与正交补)和[焦点的 radical 奇偶性](polarity-extension.md#焦点的-radical-奇偶性)，以下重述本稿需要的推导。

对焦点 \(p\) 和实际块 \(B\)，有

\[
p\in B
\quad\Longleftrightarrow\quad
B\subseteq p^\perp
\quad\Longleftrightarrow\quad
p\in B^\perp.
\tag{5}
\]

第一个等价的正向来自焦点星，反向来自 \(p^\perp\) 内恰有五块且都经过 \(p\)。因此 NI 块若含焦点，该焦点必为其唯一非零 radical 向量；每个 NI 块至多含一个焦点。

焦点 \(p\) 的五个块在辛四维商空间 \(p^\perp/\langle p\rangle\) 中给出完整五线 spread。取极化为商辛型的二次型，十五个非零向量的二次值总和为零；每条商线的三点二次值之和等于该线的交替配对值。故 NI 商线数为偶数，而相应实际块的 ISO/NI 性质与商线相同。这给出

\[
k_p\in\{0,2,4\}\qquad(p\in T).
\tag{6}
\]

尤其 \(k_p=4\) 时，\(p\) 恰位于一个 ISO 块。若两个不同焦点 \(p,q\) 正交，焦点星覆盖 \(p^\perp\)，所以存在含 \(p,q\) 的实际块；它有两个焦点，必为 ISO 块。

## 一个五焦点块的七个超平面

固定一个实际 ISO 块 \(R\)，满足

\[
|T\cap R|=5.
\tag{7}
\]

它是三维 Lagrangian 空间，\(R^\perp=R\)。记 \(R^\circ=R\setminus\{0\}\)，并写成

\[
P=T\cap R,\qquad R^\circ\setminus T=\{u,v\}.
\tag{8}
\]

非退化性给出自然同构

\[
H/R\longrightarrow R^*,\qquad
x+R\longmapsto\lambda_x:=\omega(x,\cdot)|_R.
\tag{9}
\]

因此 \(R\) 外的十一个焦点按七个非零 \(\lambda\in R^*\) 分布。令

\[
n_\lambda=|\{x\in T\setminus R:\lambda_x=\lambda\}|,
\qquad \sum_{\lambda\ne0}n_\lambda=11.
\tag{10}
\]

对每个 \(y\in R^\circ\)，五维空间 \(y^\perp\) 都包含 \(R\)。这些正是过 \(R\) 的七个五维空间。定义

\[
m_y=|T\cap(y^\perp\setminus R)|
=\sum_{\substack{\lambda\ne0\\\lambda(y)=0}}n_\lambda,
\qquad \delta_y=5-m_y\ge0.
\tag{11}
\]

不等式使用式 (3) 的五维界及 \(|P|=5\)。每个非零 \(\lambda\) 的核在 \(R^\circ\) 中有三个点，所以

\[
\sum_{y\in R^\circ}m_y=3\cdot11=33,
\qquad
\sum_{y\in R^\circ}\delta_y=35-33=2.
\tag{12}
\]

再固定一个非零 \(\lambda\)。在三个 \(y\in\ker\lambda\setminus\{0\}\) 上求和，\(n_\lambda\) 被计三次；对 \(\mu\ne\lambda\)，两个不同二维核的交为一维，所以 \(n_\mu\) 恰被计一次。因此

\[
\sum_{y\in\ker\lambda\setminus\{0\}}m_y
=3n_\lambda+\sum_{\mu\ne\lambda}n_\mu
=11+2n_\lambda,
\]

从而

\[
n_\lambda
=2-\frac12\sum_{y\in\ker\lambda\setminus\{0\}}\delta_y.
\tag{13}
\]

式 (12) 的非负整数亏额只有两种形式：某一点亏二，或两个不同点各亏一。后一种形式不可能，因为可以选一个二维核包含其中一点而不包含另一点，使式 (13) 的右边成为半整数。

所以存在唯一 \(w_R\in R^\circ\)，满足 \(\delta_{w_R}=2\)，其余六个亏额全为零。精确结论为

\[
\boxed{
|T\cap y^\perp|=
\begin{cases}
8,&y=w_R,\\
10,&y\in R^\circ\setminus\{w_R\},
\end{cases}
\qquad
n_\lambda=
\begin{cases}
1,&\lambda(w_R)=0,\\
2,&\lambda(w_R)=1.
\end{cases}}
\tag{14}
\]

恰有三个非零 \(\lambda\) 湮灭 \(w_R\)，其余四个取值一，所以商纤维占数为三个一、四个二。例外点 \(w_R\) 不必是焦点；本节没有把它与 \(u,v\) 或其他特定点等同。

## 十六焦点的向量和

令

\[
\sigma=\sum_{x\in T}x\in H,
\tag{15}
\]

其中求和在 \(\mathbb F_2\) 上进行。由式 (14)，对每个 \(y\in R^\circ\)，\(|T\cap y^\perp|\) 为偶数。于是

\[
\omega(\sigma,y)
=\sum_{x\in T}\omega(x,y)
\equiv16-|T\cap y^\perp|\equiv0\pmod2.
\]

因此 \(\sigma\in R^\perp=R\)，即

\[
\boxed{\sum_{x\in T}x\in R.}
\tag{16}
\]

从式 (9) 到式 (16) 的点集推导只使用辛六维空间、十六点集、\(R\) 的各向同性与五点交数，以及所有五维交数至多十；没有使用焦点 NI 度或三维交数界。

## 五焦点块内没有 NI 度四焦点

若 \(q\in P\) 满足 \(k_q=4\)，其五个实际块就是 \(R\) 及四个 NI 块。后四块各自至多含一个焦点，而已经含 \(q\)，故焦点星覆盖 \(q^\perp\) 时只给出 \(R\) 中的五个焦点。因此

\[
|T\cap q^\perp|=5,
\]

与式 (14) 的八或十矛盾。于是

\[
\boxed{k_q\in\{0,2\}\qquad(q\in P).}
\tag{17}
\]

这个排除只用实际块与焦点星的相容性；它没有使用旧十七焦点分支的块数界。

## 块外 NI 度四焦点的唯一纤维

取 \(x\in T\setminus R\) 且 \(k_x=4\)。它恰有一个 ISO 块。因为 \(\lambda_x\ne0\)，空间

\[
R\cap x^\perp=\ker\lambda_x
\tag{18}
\]

是 \(R\) 内的一条二维线，含三个非零点。对每个 \(y\in P\cap x^\perp\)，焦点 \(x,y\) 正交，故存在一个实际 ISO 块同时含它们。

不同的这类 \(y\) 必要求不同 ISO 块。否则一个含 \(x\notin R\) 的实际块同时含 \(R\) 中两个不同点，会与实际块 \(R\) 共享二维线。由于 \(x\) 只有一个 ISO 块，式 (18) 的三个非零点至多有一个焦点，另外至少两个必须是 \(R\) 中仅有的非焦点 \(u,v\)。因此

\[
\ker\lambda_x=\langle u,v\rangle,
\qquad \omega(x,u)=\omega(x,v)=0.
\tag{19}
\]

令 \(\lambda_{uv}\) 为 \(R^*\) 中核等于 \(\langle u,v\rangle\) 的唯一非零泛函。式 (17)、(19) 说明全部 NI 度四焦点均在 \(R\) 外，而且落在同一个商纤维中。由式 (14)，

\[
\boxed{
\tau\le n_{\lambda_{uv}}=
\begin{cases}
1,&w_R\in\langle u,v\rangle,\\
2,&w_R\notin\langle u,v\rangle.
\end{cases}}
\tag{20}
\]

这里仅为上界，没有断言该纤维中的焦点都具有 NI 度四。

## 普通焦点的另外两个 ISO 块

取 \(q\in P\) 且 \(k_q=2\)，称这样的 \(q\) 为普通焦点。它恰有三个 ISO 块，记为 \(R,D_1,D_2\)，另有两个 NI 块。设

\[
d_j=|T\cap D_j|\qquad(j=1,2).
\]

两个 NI 块都仅含焦点 \(q\)。五个过 \(q\) 块在 \(q\) 外两两不交并覆盖 \(q^\perp\)，故

\[
|T\cap q^\perp|
=1+(5-1)+(d_1-1)+(d_2-1)
=3+d_1+d_2.
\tag{21}
\]

两块均含 \(q\)，再用式 (3) 的三维界，得到 \(1\le d_j\le5\)。结合式 (14)，有

\[
\boxed{
\{d_1,d_2\}=
\begin{cases}
\{2,5\}\text{ 或 }\{3,4\},&q\ne w_R,\\
\{1,4\}\text{ 或 }\{2,3\},&q=w_R.
\end{cases}}
\tag{22}
\]

第二行只在例外点 \(w_R\) 本身是普通焦点时适用。NI 度零的完整 ISO 星点另有四个 ISO 块，不满足本节三块计数前提。

## 两个五焦点块交于非焦点

现在设 \(R_1,R_2\) 是两个实际 ISO 块，且

\[
|T\cap R_1|=|T\cap R_2|=5,
\qquad R_1\cap R_2=\langle r\rangle,
\qquad r\in H\setminus(T\cup\{0\}).
\tag{23}
\]

因为两块均各向同性并含 \(r\)，有 \(R_1+R_2\subseteq r^\perp\)。左边维数为 \(3+3-1=5\)，所以

\[
W:=R_1+R_2=r^\perp.
\tag{24}
\]

两块的五点焦点集互不相交，已经在 \(W\) 中给出十个焦点。五维界使它们恰为 \(W\) 中全部焦点，其余六个焦点全部位于 \(W\) 外：

\[
T\cap W=(T\cap R_1)\mathbin{\dot\cup}(T\cap R_2),
\qquad |T\setminus W|=6,
\qquad \omega(x,r)=1\quad(x\in T\setminus W).
\tag{25}
\]

式 (17) 已排除两块内的十个焦点具有 NI 度四。若外部六点之一 \(x\) 有 NI 度四，对 \(R_1\) 使用式 (19)：\(r\) 是该块两个非焦点之一，所以必须 \(\omega(x,r)=0\)，与式 (25) 矛盾。因此

\[
\boxed{\tau=0.}
\tag{26}
\]

另外，\(|T\cap r^\perp|=10\)，因此 \(r\) 不是任一块的八点超平面例外点；而式 (16) 使焦点向量和同时位于两块中。得到

\[
\boxed{
w_{R_1}\ne r,\qquad w_{R_2}\ne r,
\qquad \sum_{x\in T}x\in\{0,r\}.}
\tag{27}
\]

此处不对 \(W\) 中其他实际块的 ISO/NI 性质作任何假设。

## 二十八 alpha 点的二共同原像入口

设真实完整设计恰有二十八个 alpha 点，记全局 alpha 集为 \(X\)，并固定五维十 alpha 点空间 \(W\)。[十点截面共同 spread](alpha-twenty-eight-common-spread.md)已证明：上方三个六维超平面 \(H_i\) 都饱和于十六点，\(T_i=X\cap H_i\)，相容辛型 \(\omega_i\) 的三个限制型有共同根点 \(r\)。

在该稿的 non-beta、恰选两个共同各向同性原像的 \(k=2\) 入口，两个实际块 \(R_1,R_2\) 各含五个 alpha 点，两两交于 \(\langle r\rangle\)，而 \(r\notin X\)。这两个块对每个 \(\omega_i\) 都各向同性。每个 \(T_i\) 均满足本文式 (1)–(3)，且 \(r\notin T_i\)，所以可以分别应用式 (26)、(27)。

令 \(\tau_i\) 为 \(H_i\) 中 NI 度四的焦点数，\(w_{ij}\) 为用 \(T_i,\omega_i,R_j\) 定义的唯一八点超平面例外点，则

\[
\boxed{
\tau_i=0,
\qquad \sum_{x\in X\cap H_i}x\in\{0,r\},
\qquad w_{i1}\ne r,\quad w_{i2}\ne r
\qquad(i=1,2,3).}
\tag{28}
\]

该入口另有两个内部块通过 \(r\)，但不属于共同各向同性族。本文不把“不共同各向同性”解释为对某个指定 \(\omega_i\) 必为 NI；式 (28) 完全不需要这两个块的进一步类型。

## 结论范围

单个实际五焦点 ISO 块给出式 (14) 的七超平面交数及商纤维占数、式 (16) 的向量和约束、式 (17)–(20) 的 NI 度四限制，以及式 (22) 的普通焦点块交数。两个这样的实际块若交于非焦点，则加强为整个截面的 \(\tau=0\) 及式 (27)。这些结论均在式 (1)–(3) 的明确前提下成立。

真实二十八 alpha 点设计的十点 non-beta 截面，在共同原像数 \(k=2\) 时满足式 (28)。本文不处理 \(k=3,4\) 的新排除，不推导非焦点 radical 块数或完整 ISO 星点数的进一步界，也没有排除或实现任意十六焦点截面或二十八 alpha 点设计。

**审查状态。** 证明转录及作者、主线、指定唯一非作者的实际全文逐式手审均已完成并通过；本次仅更新首尾审查状态，证明正文保持三方全文复核通过时的内容。
