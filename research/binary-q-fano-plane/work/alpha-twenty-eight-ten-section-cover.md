# 二十八点集的十点截面覆盖

**一般二十八点集若每个超平面至多含十六点，它的全部五维十点截面必覆盖点集外的每个非零点，而且这样的截面至少有六个。** 全体十点截面的共同交，恰为所有重量十二评价字的张成空间的湮灭子；已有构造分别实现共同交为零、共同交恰为一个点，因而不能仅凭一般点集条件强迫共同非零点。

覆盖结论使用已冻结的一般二十九点集十一点截面定理。共同交结论只使用最小字与十点截面的双向对应；这里不假设码为偶码或含全一码字，也不把点集解释为实际设计。

完整消息推导已由作者与主线独立纯手核对并通过；作者、主线与指定唯一非作者也均已完成本文件实际全文逐式审查并通过。本文不执行数学程序、枚举、求解器或网络检索。

## 一般点集与冻结输入

设

\[
V=\mathbb F_2^7,\qquad
X\subseteq V\setminus\{0\},\qquad |X|=28,\qquad
|X\cap H|\le16\quad\text{对每个六维超平面 }H.
\tag{1}
\]

记全部五维十点截面为

\[
\mathcal W=\{W\le V:\dim W=5,\ |X\cap W|=10\}.
\tag{2}
\]

[二十八点截面边界](alpha-twenty-eight-boundary.md#每个十六点超平面内的十点截面)已经证明：

* 至少存在一个十六点超平面，每个十六点超平面都包含一个 \(\mathcal W\) 中的成员。
* 每个 \(W\in\mathcal W\) 的三个包含超平面都恰有十六点。
* 任意三维空间至多含五个 \(X\) 点，任意五维空间至多含十个 \(X\) 点。

这些都是一般点集结论。因此 \(\mathcal W\ne\varnothing\)，且 \(X\) 张成 \(V\)，其评价码为 projective \([28,7,12]\) 码。

另一个冻结输入是[一般二十九点十一点截面定理](alpha-twenty-nine-eleven-section.md#合并后的五维截面定理)，即该稿式 (32)：

\[
\begin{gathered}
Y\subseteq V\setminus\{0\},\quad |Y|=29,\quad
|Y\cap H|\le17\text{ 对每个六维 }H\\
\Longrightarrow\quad
\exists W\le V,\quad\dim W=5,\quad |Y\cap W|=11.
\end{gathered}
\tag{3}
\]

式 (3) 的前提没有焦点、alpha 或实际块条件。它来自一般点集的最小字五元 circuit 归约，以及二十五、二十六支撑两种形态的排除；原稿随后另述的真实 alpha 与 beta 推论不在本稿使用的输入中。

## 全部点集外的非零点都被覆盖

任取 \(p\in V\setminus(X\cup\{0\})\)，置

\[
Y=X\cup\{p\}.
\]

这二十九个点仍互异且非零。每个超平面的交数比式 (1) 至多增加一，所以 \(Y\) 满足式 (3)。取该定理给出的五维空间 \(W\)，使

\[
11=|Y\cap W|=|X\cap W|+\mathbf1_{\{p\in W\}}.
\tag{4}
\]

一般五维界使 \(|X\cap W|\le10\)。式 (4) 因而强迫 \(p\in W\)、\(|X\cap W|=10\)，即 \(W\in\mathcal W\)。所以

\[
\boxed{
V\setminus(X\cup\{0\})
\subseteq\bigcup_{W\in\mathcal W}W.
}
\tag{5}
\]

左侧恰有 \(127-28=99\) 个点。这个结论逐点成立，没有声称每个 \(X\) 内点也一定属于某个十点截面。

## 至少六个十点截面

令 \(N=|\mathcal W|\)。每个 \(W\in\mathcal W\) 有三十一个非零点，其中十个属于 \(X\)，所以

\[
|W\setminus(X\cup\{0\})|=21.
\tag{6}
\]

若 \(W_1,W_2\in\mathcal W\) 不同，则

\[
\dim(W_1\cap W_2)\ge5+5-7=3.
\]

取交内任意三维空间 \(D\)。它有七个非零点，而一般三维界使 \(|X\cap D|\le5\)，故 \(W_1,W_2\) 至少共有两个 \(X\) 外非零点。

固定一个成员 \(W_1\)。每个其他成员的二十一个 \(X\) 外点中，至少两个已在 \(W_1\) 内，所以至多向并集贡献十九个新点。由式 (5)、(6)，

\[
99
\le\left|\bigcup_{W\in\mathcal W}
\bigl(W\setminus(X\cup\{0\})\bigr)\right|
\le21+19(N-1)=19N+2.
\]

因此

\[
\boxed{|\mathcal W|\ge6.}
\tag{7}
\]

本文没有证明六个的下界可以达到。

## 全体截面共同交的对偶表述

对 \(\lambda\in V^*\)，记其在 \(X\) 上的评价字为 \(c_\lambda=(\lambda(x))_{x\in X}\)。令

\[
\Lambda=\{\lambda\in V^*\setminus\{0\}:
\operatorname{wt}(c_\lambda)=12\},\qquad
L=\langle\Lambda\rangle\le V^*.
\tag{8}
\]

\(\Lambda\) 正是全部十六点超平面的非零法向集合。

对 \(W\le V\)，记

\[
\operatorname{ann}(W)
=\{\lambda\in V^*:\lambda(w)=0\text{ 对全部 }w\in W\}.
\]

若 \(W\in\mathcal W\)，其二维湮灭空间的三个非零元对应三个包含超平面。这些超平面都恰含十六点，所以

\[
\operatorname{ann}(W)\setminus\{0\}\subseteq\Lambda.
\]

反过来，每个 \(\lambda\in\Lambda\) 的超平面都含某个 \(W\in\mathcal W\)，故 \(\lambda\in\operatorname{ann}(W)\)。因此

\[
\bigcup_{W\in\mathcal W}\operatorname{ann}(W)
=\Lambda\cup\{0\}.
\tag{9}
\]

对这个等式取共同零空间，就得到

\[
\boxed{
\bigcap_{W\in\mathcal W}W
=L^\perp
:=\{v\in V:\lambda(v)=0\text{ 对全部 }\lambda\in L\}.
}
\tag{10}
\]

这里的 \(L^\perp\) 是自然对偶配对下的湮灭子，不要求另选辛形式或二次型。

## 共同交为零的实例

已冻结的[有限域无空超平面构造](alpha-twenty-eight-no-empty-hyperplane.md)给出一个一般点集，评价码重量谱为

\[
1+66z^{12}+55z^{16}+6z^{20}.
\]

它的 \(\Lambda\) 有六十六个元素，而 \(V^*\) 中任意真子空间至多有六十三个非零元素。因此 \(L=V^*\)，式 (10) 给出

\[
\bigcap_{W\in\mathcal W}W=\{0\}.
\tag{11}
\]

所以一般点集条件不能强迫全体十点截面共有一个非零点。

## 共同交恰为一个点的实例

已冻结的[奇重评价码构造](alpha-twenty-eight-odd-code.md)取

\[
E=\{u\in\mathbb F_2^7:\operatorname{wt}(u)\text{ 为偶数}\},
\qquad V=\mathbb F_2\oplus E,
\]

令 \(e_1,\ldots,e_7\) 为该七坐标空间的标准基，并置 \(\mathbf j=e_1+\cdots+e_7\)，点集为

\[
X=\{(1,e_i+e_j):i<j\}
\cup\{(0,\mathbf j+e_i):1\le i\le7\}.
\tag{12}
\]

点积在 \(E\) 上非退化，每个泛函唯一写成

\[
\ell_{c,a}(t,u)=ct+a\cdot u,
\qquad c\in\mathbb F_2,\quad a\in E.
\]

该稿的直接重量公式表明，重量十二字恰对应

\[
c=0,\qquad \operatorname{wt}(a)\in\{2,6\}.
\]

重二向量 \(e_i+e_7\)、\(1\le i\le6\)，已经组成 \(E\) 的一组基。因此

\[
L=\{\ell_{0,a}:a\in E\},\qquad
\bigcap_{W\in\mathcal W}W
=L^\perp=\langle(1,0)\rangle.
\tag{13}
\]

这个共同交的唯一非零点 \((1,0)\) 不属于式 (12) 的 \(X\)。两例分别实现零维和一维共同交；本文没有分类其他可能的共同交维数。

## 实际 alpha 集的范围

若另假设 \(X\) 是真实设计的全部二十八个 alpha 点，式 (5) 表明全部九十九个 non-alpha 点都位于某个五维十 alpha 点截面中，式 (7) 则保证至少六个这样的截面。它们上方的三重十六点饱和截面已由边界稿控制。

本文没有证明这些五维空间都是 beta，也没有为其中任何一点指定 beta 中心、局部焦点或根点身份。式 (10) 研究的是所有 \(W\in\mathcal W\) 的集合交；每个固定 \(W\) 内，三个局部交替型的根是否相同，是另一项几何条件。二者不能相互替代。

覆盖与共同交恒等式对一般点集成立，但两个反例仅是一般点集构造，不能替代真实 alpha 点的实际块兼容条件。本文没有排除或实现二十八 alpha 点设计、十六焦点截面或完整二元 \(q\)-Fano plane。

作者、主线与指定唯一非作者均已完成本文件实际全文逐式审查，结论为通过。本稿据此冻结，可供规范摘要引用。本文仅新增本稿，没有修改冻结证明或规范摘要。
