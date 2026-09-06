# 二十九个 alpha 点的取等结构

**若真实的二元 \(q\)-Fano plane 恰有二十九个全局 alpha 点，则至少一百二十六个六维截面的 alpha 点张成其截面，因而这些截面的全部焦点也张成。中心为 non-alpha 点的 beta 五维空间至多含九个 alpha 点；若恰含九个，其三个超平面的 alpha 交数必为十五、十六、十六。**

这是对实际设计的必要条件，没有排除二十九个 alpha 点。一般点集的二十九点锐界实例不能替代焦点与块的共同关联。全部推导和实际全文已通过独立纯手审查。本文没有执行枚举、矩阵计算、求解器或研究文献检索。

## 前提

全文假设完整设计存在，并且其全局 alpha 点集 \(X\subset V\setminus\{0\}\)、\(V=\mathbb F_2^7\)，满足

\[
|X|=29.
\]

对每个六维超平面 \(H\)，记正则四十五块截面的全部焦点为 \(T_H\)，并置

\[
m_H=|X\cap H|,
\qquad t_H=|T_H|.
\]

已冻结的 [十七点界及全局二十九点界](alpha-seventeen-bound.md) 给出

\[
X\cap H\subseteq T_H,
\qquad 0\le m_H\le t_H\le17.
\tag{1}
\]

全局 alpha 与局部焦点没有被等同。下面关于 \(m_H\) 的空间计数适用于一般满足十七点截面界的二十九点集；关于 \(T_H\)、交替型和 beta 中心的结论另外使用真实截面的已证结构。

## 至多一个不张成截面

设 \(X\cap H\) 不张成 \(H\)，取五维空间 \(W\subset H\) 包含 \(X\cap H\)。令 \(H_1,H_2\) 为包含 \(W\) 的另外两个超平面。在二元二维商空间 \(V/W\) 中，\(H_1\setminus W\) 与 \(H_2\setminus W\) 分割 \(V\setminus H\)。因此

\[
m_{H_1}+m_{H_2}=29+m_H\le34,
\qquad m_H\le5.
\tag{2}
\]

反过来，五个或更少向量不能张成六维空间，所以

\[
\boxed{\langle X\cap H\rangle\ne H
\quad\Longleftrightarrow\quad m_H\le5.}
\tag{3}
\]

若两个不同超平面 \(K_1,K_2\) 都满足 \(m\le5\)，令 \(U=K_1\cap K_2\)，并令 \(K_3\) 为经过 \(U\) 的第三个超平面。每个 \(U\) 内点被三次计数，其余点被一次计数，故

\[
29+2|X\cap U|
=m_{K_1}+m_{K_2}+m_{K_3}
\le5+5+17=27,
\]

矛盾。于是

\[
\boxed{
\#\{H:\langle X\cap H\rangle=H\}\ge126,
\qquad
\#\{H:\langle T_H\rangle=H\}\ge126.
}
\tag{4}
\]

第二个不等式使用式 (1)。若唯一可能的例外 \(H_0\) 存在，记 \(m_0=m_{H_0}\le5\)，同样对 \(H_0\) 与任意另一个 \(H\) 的三超平面计数，还得到

\[
12-m_0\le m_H\le17
\qquad(H\ne H_0).
\tag{5}
\]

特别地，其余一百二十六个 alpha 截面各至少有七点。这个可能的 \(H_0\) 上，\(T_{H_0}\) 仍可能张成；本文没有把 alpha 截面不张成误作全部焦点不张成的充分条件。

## 局部交替型与饱和截面

在式 (4) 给出的每个张成截面上，[部分极性延拓](polarity-extension.md#从焦点到交替型) 给出唯一交替双线性型 \(\omega_H\)，使每个焦点 \(p\) 的 beta flat 满足

\[
\beta_H(p)=\ker\omega_H(p,\cdot).
\tag{6}
\]

焦点到非零协向量的对应是单射。张成焦点至少有六个，而秩二的交替型只有三个非零像，因此这些型的秩只能为四或六。若 \(m_H\ge16\)，则 \(t_H\ge16\)，秩四的像只有十五个非零协向量，故 \(\omega_H\) 非退化。

称 \(m_H=17\) 的超平面为 alpha 饱和截面。此时

\[
\boxed{T_H=X\cap H,\qquad \omega_H\text{ 唯一且非退化}.}
\tag{7}
\]

这些饱和截面至少存在一个：若全部 \(m_H\le16\)，向 \(X\) 加入任意一个新的非零点，就会得到每个超平面至多含十七点的三十点集，违反已证的一般点集二十九点上界。

式 (6)、式 (7) 是逐截面的结论。本文没有证明不同 \(H\) 的交替型能拼成一个全局对象，也没有使用尚未建立的跨截面兼容定理。

## beta 的数量与余量

记完整设计的 beta 五维空间总数为 \(B\)，中心为 non-alpha 点的 beta 数为 \(B_{\mathrm{na}}\)。[焦点关联恒等式](alpha-focal-distribution.md#beta-flat-的总数) 给出

\[
3B=\sum_Ht_H,
\qquad B_{\mathrm{na}}=B-21|X|=B-609.
\]

每个点在六十三个超平面中，故 \(\sum_Hm_H=63\cdot29=1827\)。结合式 (1)，得到

\[
\boxed{609\le B\le719,
\qquad 0\le B_{\mathrm{na}}\le110.}
\tag{8}
\]

更精确地，局部焦点超过 alpha 点的总余量，以及距离十七焦点的总差额，满足

\[
\begin{aligned}
\sum_H(t_H-m_H)&=3B_{\mathrm{na}},\\
\sum_H(17-t_H)&=332-3B_{\mathrm{na}}\ge2.
\end{aligned}
\tag{9}
\]

后一总差额模三余二。beta 的三重关联还有一个向量约束。令 \(\eta_H\in V^*\setminus\{0\}\) 为 \(H\) 的唯一非零法向，并置 \(d_H=17-t_H\)。每个 beta 五维空间 \(F\) 所在的三个超平面，其法向恰为二维空间 \(\operatorname{ann}(F)\) 的三个非零向量，和为零。因此在 \(V^*\) 中，

\[
\sum_Ht_H\eta_H
=\sum_{F\text{ 为 beta}}\ \sum_{H\supset F}\eta_H=0.
\]

全部一百二十七个非零协向量之和也为零，故

\[
\boxed{\sum_Hd_H\eta_H=0.}
\tag{10}
\]

若还假设 \(B=719\)，式 (9) 的总差额恰为二。两个不同截面各亏一会使式 (10) 的左侧成为两个不同非零法向的和，不可能为零。因而只能有一个截面亏二，即

\[
\boxed{B=719\quad\Longrightarrow\quad
\text{恰一个截面有十五个焦点，其余一百二十六个各有十七个}.}
\tag{11}
\]

这也是必要条件，没有断言该分布能够由真实块配置实现。

## non-alpha 中心的 beta 限制

设 \(F\) 是 beta 五维空间，其中心 \(p\) 为 non-alpha 点，记 \(n_F=|X\cap F|\)。它所在的三个超平面都以 \(p\) 为局部焦点。因为 \(p\notin X\)，对每个 \(H\supset F\) 都有

\[
m_H+1\le t_H\le17,
\qquad m_H\le16.
\]

再次使用三超平面计数，得到

\[
29+2n_F=\sum_{H\supset F}m_H\le48.
\]

左侧为奇数，因此

\[
\boxed{p\text{ 为 non-alpha 中心}\quad\Longrightarrow\quad n_F\le9.}
\tag{12}
\]

等价地，**任何含至少十个 alpha 点的 beta flat，其中心必须为 alpha 点。** 对一般五维空间，单独由 \(m_H\le17\) 只能得到 \(29+2n_F\le51\)，即 \(n_F\le11\)。式 (12) 因而确实使用了 beta 中心在三个截面中共同出现的几何条件。

若式 (12) 取等号 \(n_F=9\)，三个不超过十六的整数之和为四十七，故其 alpha 交数恰为

\[
\boxed{(m_{H_1},m_{H_2},m_{H_3})=(15,16,16)}
\tag{13}
\]

（允许重排）。两个十六点截面的全部焦点恰为各自的十六个 alpha 点加上 \(p\)；第三个截面有十六或十七个焦点。三个 alpha 截面都张成，而且全部焦点数都至少为十六，所以三个局部交替型均非退化。

上述限制没有给出 \(B_{\mathrm{na}}>0\) 的下界，也没有强迫每个 non-alpha 点都出现为焦点。二十九点取等仍未被排除；完整设计的存在性也仍未决定。
