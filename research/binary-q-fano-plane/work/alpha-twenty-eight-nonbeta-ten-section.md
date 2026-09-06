# 二十八 alpha 点必有非 beta 十点截面

若真实二元 \(q\)-Fano plane 恰有二十八个 alpha 点，则每个含十六个 alpha 点的六维超平面，至少含六个五维十 alpha 点截面，其中 beta 截面至多五个，因而至少一个为 non-beta。全局至少有十四个十六点超平面、二十八个十点五维截面，其中至少五个为 non-beta。

十四与二十八这两个总数下界只要求一般二十八点集的超平面交数至多十六；beta 与 non-beta 的结论另外使用实际设计、相容辛型及完整各向同性星。本文不判断这些下界的锐性，也没有排除或实现二十八 alpha 点设计。

**审查状态。** 所引最小字计数新源已完成其作者、主线与指定唯一非作者的实际全文及状态复核并冻结，本文作者也已实际读取该源全文并逐桥核查。本稿全部十九个编号式及其推导已通过作者、主线与指定唯一非作者的实际全文逐式纯手复核。没有运行研究程序、枚举、求解器或网络检索，没有读取旧 native 记录，也没有修改其他来源或规范摘要。

## 一般点集与饱和截面

先只假设

\[
V=\mathbb F_2^7,\qquad
X\subseteq V\setminus\{0\},\qquad
|X|=28,
\qquad m_H:=|X\cap H|\le16
\tag{1}
\]

对每个六维超平面 \(H\le V\) 成立。称 \(m_H=16\) 的超平面为饱和超平面，定义

\[
\begin{aligned}
\mathcal H_{16}&=\{H\le V:\dim H=6,\ |X\cap H|=16\},
&h&=|\mathcal H_{16}|,\\
\mathcal W_{10}&=\{W\le V:\dim W=5,\ |X\cap W|=10\},
&N&=|\mathcal W_{10}|.
\end{aligned}
\tag{2}
\]

任意五维 \(W\) 恰位于三个六维超平面中。\(W\) 内点被计三次，其余点被计一次，因此

\[
\sum_{H\supset W}m_H=28+2|X\cap W|\le48.
\tag{3}
\]

这同时给出

\[
\boxed{
|X\cap W|\le10,
\qquad
W\in\mathcal W_{10}
\quad\Longrightarrow\quad
\text{其上方三个超平面全部属于 }\mathcal H_{16}.}
\tag{4}
\]

[二十八点截面边界](alpha-twenty-eight-boundary.md#小维空间的交数界)还已证明 \(\mathcal H_{16}\ne\varnothing\)：若全部交数至多十五，加入任意新的非零点会得到二十九点而超平面交数仍至多十六，违反已证的一般点集二十八点上界。

后文也要使用一般三维交数界。任意三维 \(D\le V\) 位于十五个超平面中，\(D\) 外点被其中七个包含，故

\[
196+8|X\cap D|
=\sum_{H\supseteq D}m_H
\le15\cdot16=240,
\qquad
\boxed{|X\cap D|\le5.}
\tag{5}
\]

这些事实均不需要实际块、焦点或 beta 性质。

## 每个饱和超平面至少有六个十点截面

固定 \(H\in\mathcal H_{16}\)，令 \(T=X\cap H\)。式 (4) 保证 \(T\) 张成 \(H\)：否则一个五维子空间会包含全部十六点，与交数至多十矛盾。

考虑评价码

\[
C_H=\{(\ell(t))_{t\in T}:\ell\in H^*\}
\subseteq\mathbb F_2^{16}.
\tag{6}
\]

张成性使评价映射单射，故 \(\dim C_H=6\)。十六个生成列就是 \(T\) 的十六个互异非零向量，所以该码为 projective。对非零 \(\ell\)，有

\[
\operatorname{wt}\bigl((\ell(t))_{t\in T}\bigr)
=16-|T\cap\ker\ell|\ge6.
\tag{7}
\]

因此 \(C_H\) 是 projective 二元 \([16,6,d\ge6]\) 码。[十六长最小字计数](sixteen-point-minimum-word-count.md#一般十六点集的翻译与范围)证明，任意这样的码至少有六个重量六字。该结论允许原码有奇重量，不要求偶码或全一码字。

在二元域上，每个五维子空间恰为一个非零泛函的核。式 (7) 于是给出重量六字与 \(H\) 内十点截面的一一对应。若记

\[
\nu_H=|\{W\in\mathcal W_{10}:W\subset H\}|,
\]

则

\[
\boxed{\nu_H=A_6(C_H)\ge6\qquad(H\in\mathcal H_{16}).}
\tag{8}
\]

这里只应用一般码计数定理，不需要最小字恰为六个时的分类。

## 至少十四个饱和超平面

双计数包含关系 \(W\subset H\)，式 (4)、(8) 给出

\[
3N=\sum_{H\in\mathcal H_{16}}\nu_H\ge6h,
\qquad N\ge2h.
\tag{9}
\]

为了给出 \(h\) 的下界，用非零法向标记环境超平面。令

\[
\Lambda=\{\lambda\in V^*\setminus\{0\}:\ker\lambda\in\mathcal H_{16}\},
\qquad |\Lambda|=h.
\tag{10}
\]

固定 \(\lambda\in\Lambda\)，并取 \(W\in\mathcal W_{10}\)、\(W\subset\ker\lambda\)。湮灭 \(W\) 的泛函构成一个二维空间，三个非零元可写成

\[
\lambda,\quad\mu,\quad\lambda+\mu,
\qquad \mu,\lambda+\mu\in\Lambda\setminus\{\lambda\}.
\tag{11}
\]

最后一个包含关系使用式 (4)。同一个 \(\ker\lambda\) 内的不同 \(W\)，贡献的两元组 \(\{\mu,\lambda+\mu\}\) 互不相交：若共享另一个超平面，则 \(W\) 必同时等于它与 \(\ker\lambda\) 的交，两个 \(W\) 就相同。

式 (8) 因而给出至少六个互不相交的两元组，故 \(h-1\ge12\)，即 \(h\ge13\)。

若 \(h=13\)，对每个 \(\lambda\in\Lambda\)，上述六个两元组必须恰覆盖 \(\Lambda\setminus\{\lambda\}\)。因此任意两个不同的 \(\lambda,\mu\in\Lambda\) 都满足 \(\lambda+\mu\in\Lambda\)。同元相加为零，与零相加仍在原集合，于是

\[
\Lambda\cup\{0\}\text{ 对加法封闭，且 }
|\Lambda\cup\{0\}|=14.
\tag{12}
\]

这是 \(V^*\) 的二元线性子空间，但十四不是二的幂，矛盾。因此

\[
\boxed{h\ge14,\qquad N\ge2h\ge28.}
\tag{13}
\]

这里没有声称十四或二十八能够达到，也没有使用任何 beta 分类。

## 实际饱和截面的完整各向同性星

以下额外假设 \(X\) 是一个完整二元 \(q\)-Fano plane 的全部 alpha 点，并采用统一十六焦点截面界。对 \(H\in\mathcal H_{16}\)，全部局部焦点集 \(T_H\) 满足

\[
X\cap H\subseteq T_H,
\qquad |T_H|\le16,
\qquad\text{故 }T_H=X\cap H.
\tag{14}
\]

该焦点集张成 \(H\)。[实际饱和截面的极性延拓](alpha-twenty-eight-boundary.md#实际设计的局部交替型)给出唯一相容非退化交替型 \(\omega_H\)，焦点 \(p\) 的 beta 空间为 \(p^{\perp_H}\)。

令 \(F_H\) 为 \(H\) 中五个实际过点块全部各向同性的点集，即完整 ISO 星点集。这些点都是焦点，所以 \(F_H\subseteq T_H\)。[完整各向同性星引理](polarity-extension.md#完整各向同性星)还给出它们两两正交。因此 \(\langle F_H\rangle\) 是全各向同性空间，维数至多三；把它包含于一个三维空间，再用式 (5)，得到

\[
\boxed{|F_H|\le5.}
\tag{15}
\]

这一界使用当前实际饱和截面及一般三维交数界，不借用旧十七焦点分支的计数。

## beta 十点截面至多五个

五维空间为 beta，指其五个实际内部块共点。固定 \(W\in\mathcal W_{10}\)，它上方的三个超平面都饱和。[十点截面共同 spread](alpha-twenty-eight-common-spread.md#beta-情形的五个实际共同原像)已证明：若 \(W\) 为 beta，中心 \(r_W\) 是 alpha 点，并且五个实际内部块对上方三个相容型都各向同性。

因此对任意 \(H\in\mathcal H_{16}\)、\(W\subset H\)，beta 十点截面的中心满足

\[
r_W\in F_H,
\qquad W=r_W^{\perp_H}.
\tag{16}
\]

因为 \(\omega_H\) 非退化，点到正交超平面的对应为双射；二元域上也没有非平凡的标量识别。不同的 beta 十点截面必须给出不同的 \(r_W\)。令 \(\nu_H^\beta\) 记 \(H\) 内 beta 十点截面的数目，式 (15)、(16) 给出

\[
\boxed{\nu_H^\beta\le|F_H|\le5.}
\tag{17}
\]

## 每个饱和超平面含非 beta 十点截面

记 \(\eta_H\) 为 \(H\) 内 non-beta 十点截面的数目。由式 (8)、(17)，

\[
\boxed{
\eta_H=\nu_H-\nu_H^\beta\ge\nu_H-5\ge1
\qquad(H\in\mathcal H_{16}).}
\tag{18}
\]

这证明每个实际十六 alpha 点超平面都含有 non-beta 十点截面。完整各向同性星点的额外结构只用于 beta 数量上界；主要论证不需要预设全部最小法向都为星点。

再令 \(N_{\mathrm{nb}}\) 为全局 non-beta 十点五维截面的数目。每个这样的 \(W\) 恰位于三个饱和超平面中，所以

\[
3N_{\mathrm{nb}}
=\sum_{H\in\mathcal H_{16}}\eta_H
\ge h\ge14,
\qquad
\boxed{N_{\mathrm{nb}}\ge\left\lceil\frac h3\right\rceil\ge5.}
\tag{19}
\]

式 (19) 是实际设计的结论。对一般点集，本文只使用 \(h,N\)，不为五维截面指定 beta 性质。

## 结论范围

一般二十八点集只要满足式 (1)，每个饱和超平面内至少有六个十点五维截面，并且满足 \(h\ge14\)、\(N\ge28\)。若它又是实际完整设计的 alpha 点集，则每个饱和超平面中 beta 十点截面至多五个、non-beta 十点截面至少一个，全局 non-beta 十点截面至少五个。

这使 non-beta 十点截面成为真实二十八 alpha 点设计必须出现的结构，但仍未判定这些截面如何同时满足后续实际块约束。本文不分类所有最小字配置，不判定上述数量界的可达性，也不排除或构造完整设计。

**审查状态。** 转录及作者、主线、指定唯一非作者的实际全文逐式手审均已完成并通过，所引新码源也已完成复核并冻结。本次仅更新首尾审查状态，证明正文保持三方全文复核通过时的内容。
