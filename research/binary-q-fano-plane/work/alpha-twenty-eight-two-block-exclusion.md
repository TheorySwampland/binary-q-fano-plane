# 二十八 alpha 点的二共同原像排除

在真实二元 \(q\)-Fano plane 恰有二十八个 alpha 点的假设下，固定一个含十六个 alpha 点的六维超平面。本文证明：若其中存在含五个 alpha 点的 Lagrangian 三维空间，该空间必等于全部完整各向同性星点的张成空间，且完整星点数在四至五之间。因此这样的 Lagrangian 空间至多一个；这里不预设它是实际块。

non-beta 十 alpha 点截面的二共同原像分支要求两个不同的实际各向同性块各含五个 alpha 点，因而被整个排除。当前实际 non-beta 十点截面只余三或四个共同原像的分支。本稿使用同一个十六点截面内多个十点空间的实际 beta 性质，不依赖非焦点 radical 块数或五块残余的排除。

**审查状态。** 本稿全部三十一个编号式及其推导，已通过作者、主线与指定唯一非作者的实际全文逐式纯手复核。没有运行数学程序、枚举、求解器或网络检索，没有读取旧 native 记录，也没有修改冻结来源或规范摘要。

## 当前实际设计前提

设 \(V=\mathbb F_2^7\) 中存在完整二元 \(q\)-Fano plane，全部全局 alpha 点组成 \(X\)，并采用已证的统一十六焦点截面界：

\[
|X|=28,
\qquad X\cap H\subseteq T_H,
\qquad |T_H|\le16
\tag{1}
\]

对每个六维超平面 \(H\) 成立，其中 \(T_H\) 是该超平面四十五块正则截面的全部局部焦点。特别地，\(|X\cap H|\le16\)。

一般点集双计数给出以下三组小维交数界：

\[
\begin{aligned}
\dim D=3&:\quad196+8|X\cap D|\le240,
&&|X\cap D|\le5,\\
\dim D=4&:\quad84+4|X\cap D|\le112,
&&|X\cap D|\le7,\\
\dim D=5&:\quad28+2|X\cap D|\le48,
&&|X\cap D|\le10.
\end{aligned}
\tag{2}
\]

这些是[二十八点截面边界](alpha-twenty-eight-boundary.md#小维空间的交数界)中的当前点集界；它们分别通过包含 \(D\) 的十五、七、三个环境超平面求和得到。

固定一个饱和超平面 \(H\)，即 \(|X\cap H|=16\)。式 (1) 强迫

\[
T:=T_H=X\cap H,\qquad |T|=16.
\tag{3}
\]

\(T\) 张成 \(H\)，否则一个五维空间会包含全部十六点，与式 (2) 矛盾。相同理由说明，任意十 alpha 点五维空间都被其 alpha 点张成，因为四维空间至多含七点。

## 相容极性与焦点的 beta 空间

这里使用实际正则截面的基本性质：每个非零点恰在五个实际三维块上，每个五维空间恰含五个实际块，不同实际块不共享二维线。焦点 \(p\) 的五个块覆盖其五维 beta 空间 \(\beta_H(p)\)。

记 \(\lambda_p\) 为核等于 \(\beta_H(p)\) 的唯一非零二元泛函。焦点星给出

\[
\lambda_p(p)=0,
\qquad
\lambda_p(q)=\lambda_q(p)
\qquad(p,q\in T).
\tag{4}
\]

第二个等式来自 \(q\in\beta_H(p)\) 当且仅当有实际块同时含 \(p,q\)，也就当且仅当 \(p\in\beta_H(q)\)。不同焦点的 \(\lambda_p\) 互异：若 beta 空间相同，其中五个实际块会同时通过两个不同点，违反二维线唯一拥有块的条件。

从 \(T\) 中选一个 \(H\) 的基 \(p_1,\ldots,p_6\)，按 \(\omega(p_i,p_j)=\lambda_{p_i}(p_j)\) 定义双线性型。式 (4) 使它交替。对任意 \(p\in T\)，在每个基向量上都有 \(\omega(p,p_i)=\lambda_{p_i}(p)=\lambda_p(p_i)\)，所以

\[
\omega(p,\cdot)=\lambda_p,
\qquad
\boxed{\beta_H(p)=p^\perp:=\ker\omega(p,\cdot)}
\qquad(p\in T).
\tag{5}
\]

这个构造也给出唯一性。\(\omega\) 的像包含十六个不同的非零泛函，而秩至多四的映射仅有十五个非零像；交替型秩为偶数，所以 \(\omega\) 秩六，非退化。这重述了当前饱和截面的[相容极性延拓](polarity-extension.md#从焦点到交替型)，没有使用十七焦点假设。

称 \(\omega\) 在实际块上恒零的块为 ISO，其余实际块为 NI。若实际块 \(B\) 包含焦点 \(p\)，焦点星使 \(B\subseteq p^\perp\)，所以 \(p\) 位于 \(\omega|_B\) 的 radical 中。因此一个实际块若含两个不同焦点，限制型的 radical 至少二维，三维交替型便只能为零。于是

\[
\boxed{|B\cap T|\ge2\quad\Longrightarrow\quad B\text{ 为 ISO}.}
\tag{6}
\]

## 十点 beta 中心的三个局部型

先证明所需的实际 beta 桥。令 \(W\) 为五维十 alpha 点空间，假设其五个实际内部块共点于 \(y\in X\)。此时 \(W\) 是实际 beta 空间。

设 \(H_1,H_2,H_3\) 是它上方三个六维超平面。三超平面计数给出

\[
\sum_{i=1}^3|X\cap H_i|=28+2\cdot10=48.
\tag{7}
\]

由式 (1)，三者都饱和于十六点，全部局部焦点集恰为 \(T_i=X\cap H_i\)。它们都张成，故式 (4)、(5) 分别给出非退化相容型 \(\omega_i\)。因为 \(y\) 是全局 alpha 点，它在每个 \(H_i\) 中都是焦点；\(W\) 内的五个过 \(y\) 块就是其完整局部星，所以

\[
W=\beta_{H_i}(y)=y^{\perp_i}
\qquad(i=1,2,3).
\tag{8}
\]

令 \(A_i=\omega_i|_{W\times W}\)。每个 \(A_i\) 秩四，radical 恰为 \(\langle y\rangle\)。

记 \(S=X\cap W\)，它有十点并张成 \(W\)。对不同 \(p,q\in S\)，令 \(B(p,q)\) 为二维线 \(\langle p,q\rangle\) 的唯一实际拥有块。焦点星给出

\[
A_i(p,q)=0
\quad\Longleftrightarrow\quad
B(p,q)\subseteq H_i.
\tag{9}
\]

若 \(B(p,q)\subseteq W\)，三个值均为零；否则 \(B(p,q)+W\) 恰为一个六维 \(H_i\)，三个值是 \((0,1,1)\) 的一个排列。对角值由交替性为零，\(S\) 又张成 \(W\)，因此

\[
A_1+A_2+A_3=0.
\tag{10}
\]

这一步使用实际唯一拥有块，不假设三个截面的型已经拼成全局型。

## 共同五线与 beta 桥

三个 \(A_i\) 降到四维商空间

\[
U=W/\langle y\rangle
\]

上，给出非退化交替型 \(\bar A_i\)，其和仍为零。对 \(u\in U\setminus\{0\}\)，泛函 \(\bar A_1(u,\cdot)\)、\(\bar A_2(u,\cdot)\) 非零且不同，否则 \(\bar A_3(u,\cdot)=0\)。它们的共同核

\[
K_u=\ker\bar A_1(u,\cdot)\cap\ker\bar A_2(u,\cdot)
\tag{11}
\]

因而二维且含 \(u\)。取它的一组基 \(u,v\)，则三个配对值都为零，所以 \(K_u\) 是共同 ISO 线。任何经过 \(u\) 的共同 ISO 二维空间都只能等于 \(K_u\)。由此，十五个非零商点恰分成五条共同 ISO 线，组成一个完整 spread \(\mathcal C\)。

另一方面，\(W\) 内五个实际块都通过 \(y\)，其商像也组成一个完整五线 spread。若其中一个块含非根 alpha 点 \(q\ne y\)，它在每个 \(H_i\) 中都含两个焦点 \(y,q\)，由式 (6) 对三个型都为 ISO，商像便属于 \(\mathcal C\)。

九个非根 alpha 点按实际 beta 星分布在五块中。每个块由式 (2) 最多有五个 alpha 点，已有中心 \(y\)，所以每个这样的块最多容纳四个非根 alpha 点。因此至少有

\[
\left\lceil\frac94\right\rceil=3
\tag{12}
\]

条实际商线属于 \(\mathcal C\)。

剩余实际商线避开这至少三条已选共同线，所以其所有非零点都落在至多两条未选共同线的并中。若两个二维空间 \(L,L'\) 零交，一个二维空间的全部非零点都在 \(L\cup L'\) 中，它必等于其中一个：否则可分别取来自 \(L\setminus\{0\}\)、\(L'\setminus\{0\}\) 的两个点，而它们的和不属于这个并，矛盾。

因此全部五个实际商线都属于 \(\mathcal C\)，全部五个实际内部块对三个 \(\omega_i\) 都各向同性。得到

\[
\boxed{
W\text{ 为十 alpha 点 beta 空间，中心 }y\in X
\quad\Longrightarrow\quad
y\text{ 在每个 }H_i\text{ 中均为完整 ISO 星点}.}
\tag{13}
\]

这是[十点截面共同 spread](alpha-twenty-eight-common-spread.md#beta-情形的五个实际共同原像)中的实际 beta 桥，以上按本稿所需前提完整重述。任意局部焦点并不会自动成为完整 ISO 星点；式 (13) 的十点 beta 条件不可省去。

## 完整 ISO 星点的正交性

回到固定饱和 \(H\) 及其 \(\omega\)，令 \(F\) 为五个实际过点块全部是 ISO 的点集。五块都位于该点的正交五维空间中，并由 packing 在点外互不相交，故覆盖这个五维空间；因此这些点都是焦点，\(F\subseteq T\)。

这里使用已经建立的辛四维交线引理：两个完整 ISO line spreads 总有共同线。它的有限证明以及下述完整星论证见[完整各向同性星](polarity-extension.md#完整各向同性星)。简述其在当前空间中的应用如下。

反设 \(p,q\in F\) 且 \(\omega(p,q)=1\)。则 \(L=\langle p,q\rangle\) 为辛二维空间，\(S=L^\perp\) 为辛四维空间。每个经过 \(p\) 的 ISO 三维块 \(B\) 满足 \(B=B^\perp\)、\(B\cap L=\langle p\rangle\)，所以

\[
\dim(B\cap S)
=6-\dim(B+L)=2.
\tag{14}
\]

这五个二维交空间两两零交：若它们共享非零点，与 \(p\) 一起会使两个实际块共享二维线。它们因而组成 \(S\) 上一个完整 ISO line spread。\(q\) 的五块星同样给出另一个完整 ISO spread。

四维交线引理给出两 spread 的一条共同线。相应两个实际块因此共享二维线，必须相同；但这个 ISO 块又同时含非正交的 \(p,q\)，矛盾。因此

\[
\omega(p,q)=0\qquad(p,q\in F),
\qquad \dim\langle F\rangle\le3.
\tag{15}
\]

由 \(F\subseteq T\) 及式 (2) 的三维交数界，进一步有

\[
|F|\le5.
\tag{16}
\]

上述完整星论证只要求当前实际 packing 与非退化相容型，不借用十七焦点专属计数。

## 五焦点 Lagrangian 空间的七个超平面

设 \(R\le H\) 为任意 Lagrangian 三维空间，并满足

\[
|T\cap R|=5.
\tag{17}
\]

本节及后续唯一性结论不预设 \(R\) 是实际块。记 \(R^\circ=R\setminus\{0\}\)，则 \(R^\perp=R\)。非退化极性把 \(R^\circ\) 的七点双射到包含 \(R\) 的七个五维空间：

\[
y\longmapsto y^\perp,
\qquad
R\subseteq y^\perp\quad\Longleftrightarrow\quad y\in R^\perp=R.
\tag{18}
\]

这里非零法向在二元域上由其核唯一确定。另有自然同构

\[
H/R\longrightarrow R^*,
\qquad x+R\longmapsto\lambda_x:=\omega(x,\cdot)|_R.
\tag{19}
\]

\(R\) 外的十一个焦点按七个非零 \(\lambda\in R^*\) 分布。令 \(n_\lambda\) 为各纤维的焦点数，则

\[
\sum_{\lambda\ne0}n_\lambda=11.
\tag{20}
\]

对 \(y\in R^\circ\)，定义

\[
m_y=|T\cap(y^\perp\setminus R)|
=\sum_{\substack{\lambda\ne0\\\lambda(y)=0}}n_\lambda,
\qquad \delta_y=5-m_y\ge0.
\tag{21}
\]

不等式来自 \(y^\perp\) 至多含十个焦点，而 \(R\) 已含五个。每个非零 \(\lambda\) 的核有三个非零点，因此

\[
\sum_{y\in R^\circ}m_y=3\cdot11=33,
\qquad
\sum_{y\in R^\circ}\delta_y=35-33=2.
\tag{22}
\]

再固定一个非零 \(\lambda\)，在 \(\ker\lambda\setminus\{0\}\) 上求和。\(n_\lambda\) 被计三次，而其他 \(n_\mu\) 各被计一次，因为两个不同二维核恰交一维。于是

\[
\sum_{y\in\ker\lambda\setminus\{0\}}m_y=11+2n_\lambda,
\qquad
n_\lambda=2-\frac12\sum_{y\in\ker\lambda\setminus\{0\}}\delta_y.
\tag{23}
\]

式 (22) 的非负整数亏额只有某一点亏二，或两个不同点各亏一这两种形式。后一种不可能，因为存在二维核仅包含那两个点之一，使式 (23) 的右边成为半整数。

因此存在唯一 \(w_R\in R^\circ\)，满足 \(\delta_{w_R}=2\)，其余六个亏额均为零。得到

\[
\boxed{
|T\cap y^\perp|=
\begin{cases}
8,&y=w_R,\\
10,&y\in R^\circ\setminus\{w_R\}.
\end{cases}}
\tag{24}
\]

这是[五焦点各向同性块稿](five-focal-isotropic-block.md#一个五焦点块的七个超平面)中纯点集部分的完整重述。推导只用 \(R\) 的 Lagrangian 性质、五点交数和所有五维交数至多十，没有使用 \(R\) 的实际块性质。

## 至少四个完整星点与唯一性

令 \(P=T\cap R\)。取任意

\[
y\in P\setminus\{w_R\}.
\]

式 (24) 使 \(W_y=y^\perp\) 含十个 \(T\) 点，也就是十个全局 alpha 点。另一方面，\(y\in T\) 是焦点，式 (5) 给出

\[
W_y=y^\perp=\beta_H(y).
\tag{25}
\]

\(W_y\) 内五个实际块因此全部通过 \(y\)，所以它是实际 beta 空间，中心 \(y\in X\)。现在式 (13) 的当前十点 beta 桥适用，迫使 \(y\in F\)。这证明

\[
P\setminus\{w_R\}\subseteq F\cap R,
\qquad
\boxed{|F\cap R|\ge4.}
\tag{26}
\]

唯一例外点至多删去五个焦点中的一个，所以四点下界不要求知道 \(w_R\) 是否为焦点。

二元二维空间只有三个非零向量，式 (26) 的至少四个不同向量必张成三维的 \(R\)。同时，式 (15) 使 \(\langle F\rangle\) 至多三维。因此

\[
\boxed{
\langle F\rangle=R,
\qquad F\subseteq T\cap R,
\qquad 4\le|F|\le5.}
\tag{27}
\]

若另有 Lagrangian 三维空间 \(R'\) 也满足 \(|T\cap R'|=5\)，相同论证给出 \(R'=\langle F\rangle=R\)。所以

\[
\boxed{
\text{固定实际饱和 }H\text{ 中，含五个 alpha 点的 Lagrangian 三空间至多一个}.}
\tag{28}
\]

这个唯一性涵盖不属于实际块集的 Lagrangian 空间。特别地，由式 (6)，任何含五个 alpha 点的实际块都为 ISO，故这样的实际块也至多一个。

## 二共同原像分支被排除

固定任意 non-beta 十 alpha 点五维截面 \(W\)。[十点截面共同 spread](alpha-twenty-eight-common-spread.md#非-beta-情形的两个至四个共同原像)已在当前 \(M=28\) 前提下证明：三个限制型有共同非零根点 \(r\)，\(r\notin X\)，并且实际选中的共同 ISO 原像数满足

\[
k\in\{2,3,4\}.
\tag{29}
\]

这里的共同原像是 \(W/\langle r\rangle\) 上五条共同 ISO 线的三维原像，任何两个不同原像交于 \(\langle r\rangle\)。

若 \(k=2\)，当前[二原像入口](alpha-twenty-eight-common-spread.md#二原像情形的四个过根内部块)给出两个不同的实际共同 ISO 块 \(R_1,R_2\)，满足

\[
|X\cap R_1|=|X\cap R_2|=5,
\qquad R_1\cap R_2=\langle r\rangle,
\qquad r\notin X.
\tag{30}
\]

取 \(W\) 上方任意一个饱和 \(H\)。两个 \(R_j\) 对其相容型都为 Lagrangian，且各含五个焦点。式 (28) 迫使它们相同，与式 (30) 矛盾。

也可以直接由式 (26) 计数：两块的焦点集互不相交，各自含至少四个 \(F\) 点，便要求 \(|F|\ge8\)，违反式 (16)。两种写法表达的是同一个实际十点空间耦合障碍。因此

\[
\boxed{k\ne2,\qquad k\in\{3,4\}\text{ 对每个实际 non-beta 十点截面成立}.}
\tag{31}
\]

已证[每个饱和超平面存在 non-beta 十点截面](alpha-twenty-eight-nonbeta-ten-section.md#每个饱和超平面含非-beta-十点截面)，所以式 (31) 约束的是每个实际十六点超平面中必然出现的截面。

## 结论范围

式 (27)、(28) 对任意五焦点 Lagrangian 三维空间成立，不要求其实际选中；关键额外输入是所有焦点都是全局 alpha 点，使式 (25) 的十点 beta 空间能够使用三个实际截面的完整 ISO 星桥。不能把这些结论移用于任意抽象十六点集，或任意没有全局 alpha 饱和性的十六焦点截面。

整个 \(k=2\) 分支的排除不使用五块抽象平衡族的不可能性，也不依赖某个非焦点 radical 块数下界。三、四共同原像分支在本稿中仍未排除；本文没有证明二十八 alpha 点设计整体不可能，也没有给出这样的设计。

**审查状态。** 完整转录及作者、主线、指定唯一非作者的实际全文逐式手审均已完成并通过。本次仅更新首尾审查状态，证明正文保持三方全文复核通过时的内容；结论仍限五焦点 Lagrangian 空间的唯一性与 \(k=2\) 排除。
