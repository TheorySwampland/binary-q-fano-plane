# 二十九 alpha 点下的三超平面限制型

**假设真实的二元 \(q\)-Fano plane 有二十九个全局 alpha 点。若五维空间 \(W\) 至少含六个 alpha 点，则经过 \(W\) 的三个六维截面都有唯一局部交替型，而且它们在 \(W\) 上的三个限制型之和为零。共同 alpha 点至少有八个时，三个限制型及任意两个的差都具有秩四；三个根点要么全同，要么线性无关。**

这个关系使用同一对 alpha 点所在线的实际唯一拥有块，超出了单个截面内的互反关联。它没有给出全局交替型的拼接，也没有排除二十九个 alpha 点或完整设计。全部推导和实际全文已通过独立纯手审查；本文没有执行枚举、矩阵计算、求解器或研究文献检索。

## 前提

设 \(V=\mathbb F_2^7\)，完整设计的全局 alpha 点集为 \(X\)，并假设

\[
|X|=29.
\]

对每个六维超平面 \(H\)，记其全部局部焦点为 \(T_H\)，并置 \(m_H=|X\cap H|\)。已证的 [十七点截面界](alpha-seventeen-bound.md) 和 [二十九点取等结构](alpha-twenty-nine-boundary.md) 给出

\[
X\cap H\subseteq T_H,
\qquad m_H\le|T_H|\le17,
\qquad
m_H\ge6\ \Longrightarrow\ \langle X\cap H\rangle=H.
\tag{1}
\]

当 \(T_H\) 张成时，[部分极性延拓](polarity-extension.md#从焦点到交替型) 给出唯一交替双线性型 \(\omega_H\)，满足

\[
\beta_H(p)=\ker\omega_H(p,\cdot)
\qquad(p\in T_H).
\tag{2}
\]

焦点对应的协向量非零且两两不同。因此，若 \(m_H\ge6\)，该型的秩只能为四或六：秩零或二的像分别只有零个或三个非零协向量，容不下六个不同焦点的像。这里没有预设所有 \(\omega_H\) 均非退化。

## 六个共同 alpha 点保证张成

固定五维空间 \(W\)，记

\[
S=X\cap W,
\qquad n=|S|.
\]

假设 \(S\) 不张成 \(W\)，取包含 \(S\) 的四维空间 \(U\subset W\)。在三维商空间 \(V/U\) 中，恰有四个超平面包含 \(U\) 而不包含 \(W\)。对这四个超平面求 alpha 交数之和：每个 \(S\) 点出现四次，\(W\setminus U\) 没有 alpha 点，而每个 \(X\setminus W\) 点出现两次。因此

\[
4n+2(29-n)=58+2n\le4\cdot17=68,
\qquad n\le5.
\]

故

\[
\boxed{n\ge6\quad\Longrightarrow\quad\langle S\rangle=W.}
\tag{3}
\]

以下始终假设 \(n\ge6\)。令 \(H_1,H_2,H_3\) 为经过 \(W\) 的三个超平面。各自有 \(m_{H_i}\ge n\ge6\)，所以式 (1)、式 (2) 适用；记

\[
A_i=\omega_{H_i}|_{W\times W}
\qquad(i=1,2,3).
\]

## 唯一拥有块给出的三项关系

取不同的 \(p,q\in S\)，令 \(B(p,q)\) 为完整设计中包含二维空间 \(\langle p,q\rangle\) 的唯一块。焦点的五个内部块恰覆盖其 beta flat，因此

\[
\omega_{H_i}(p,q)=0
\quad\Longleftrightarrow\quad
B(p,q)\subseteq H_i.
\tag{4}
\]

若 \(B(p,q)\subseteq W\)，三个值均为零。否则 \(B(p,q)\cap W=\langle p,q\rangle\)，且 \(B(p,q)+W\) 六维，恰为三个 \(H_i\) 中的一个；于是三个值为 \((0,1,1)\) 的一个排列。两种情形都给出

\[
A_1(p,q)+A_2(p,q)+A_3(p,q)=0.
\]

当 \(p=q\) 时，交替性也给出零。由式 (3)，\(S\) 张成 \(W\)，双线性遂把这个等式延拓到 \(W\) 上所有向量对，得到

\[
\boxed{A_1+A_2+A_3=0.}
\tag{5}
\]

单个截面的互反关联只负责恢复式 (2) 的局部交替型；式 (5) 另外使用了三个截面中点对拥有块的一致性。它不是三个限制型彼此相等的结论。

## 限制型与两两差的秩

每个 \(\omega_{H_i}\) 的秩为四或六。限制到余维一的 \(W\) 时，秩至多下降二，又因 \(W\) 五维而交替型的秩为偶数，所以

\[
\operatorname{rank}A_i\in\{2,4\}.
\]

由式 (5)，任意两个限制型的差恰是第三个限制型；二元域上的差与和相同。因此

\[
\boxed{\operatorname{rank}(A_i-A_j)\in\{2,4\}
\qquad(i\ne j).}
\tag{6}
\]

特别地，三个限制型两两不同。

若某个 \(A_i\) 的秩为二，则全型 \(\omega_{H_i}\) 的秩只能为四，根空间 \(R_i\) 二维。若 \(R_i\not\subset W\)，则 \(W\) 映到辛四维商空间 \(H_i/R_i\) 上为满射，其拉回型 \(A_i\) 的秩仍为四，矛盾。因此 \(R_i\subset W\)。

这时线性映射

\[
W\longrightarrow H_i^*,
\qquad p\longmapsto\omega_{H_i}(p,\cdot)
\]

的核为 \(R_i\)，像维数为 \(5-2=3\)，只有七个非零协向量。但 \(S\) 中的全部 \(n\) 个 alpha 点都是焦点，给出两两不同的非零协向量。因此 \(n\le7\)。取逆否命题，得到

\[
\boxed{n\ge8\quad\Longrightarrow\quad
\operatorname{rank}A_i=
\operatorname{rank}(A_i-A_j)=4
\qquad(i\ne j).}
\tag{7}
\]

三个限制型及其两两差在 \(W\) 上的根空间因而均为一维。

## 三个根点

以下假设 \(n\ge8\)。令 \(a,b,c\) 分别为 \(A_1,A_2,A_3\) 的唯一非零根向量，并简记 \(A=A_1\)、\(B=A_2\)、\(C=A_3=A+B\)。

若 \(a=b\)，则 \(C\) 也湮灭 \(a\)，所以 \(c=a\)。同理，任意两个根点相同就迫使三个全同。否则三个两两不同。

反设三个不同根点线性相关。二元域上只能是 \(c=a+b\)。由 \(C(c,\cdot)=0\)、\(A(a,\cdot)=B(b,\cdot)=0\)，得到

\[
\ell=A(b,\cdot)=B(a,\cdot)\ne0.
\]

非零性来自 \(b\notin\langle a\rangle=\operatorname{rad}A\)。令 \(P=\langle a,b\rangle\)、\(E=\ker\ell\)。则 \(\dim E=4\)，且 \(P\subset E\)。\(A|_E\) 与 \(B|_E\) 都湮灭 \(P\)，所以降为二维商空间 \(E/P\) 上的交替型。

两个商型都非零。事实上，如果其中一个为零，相应原型就会在 \(E\times E\) 上恒零；一个在余维一空间上恒零的交替型，其矩阵只有补向量对应的行列可能非零，秩至多二，与秩四矛盾。

二元二维空间上只有一个非零交替型，所以这两个商型相同，\(C|_{E\times E}=0\)。同样推得 \(\operatorname{rank}C\le2\)，矛盾。故

\[
\boxed{a=b=c\quad\text{或}\quad a,b,c\text{ 线性无关}.}
\tag{8}
\]

在线性无关的分支，令 \(J=\langle a,b,c\rangle\)。由 \(B(b,\cdot)=0\)、\(C(c,\cdot)=0\) 和 \(C=A+B\)，得 \(A(b,c)=0\)；再用 \(A(a,\cdot)=0\)，可知 \(A|_{J\times J}=0\)。轮换三个型得到

\[
\boxed{\dim J=3,
\qquad A_i|_{J\times J}=0\quad(i=1,2,3).}
\tag{9}
\]

因此 \(J\) 对三个限制型都全各向同性。这里没有把三个不同根点误作一条二元线。

## beta 中心的实际含义

仍假设 \(n\ge8\)。若 \(W\) 是 beta flat，中心为 \(p\)，则它在三个 \(H_i\) 中都以 \(p\) 为焦点，且 \(\beta_{H_i}(p)=W\)。由式 (2)，\(p\) 属于每个 \(A_i\) 的一维根空间，故

\[
W\text{ 为 beta，中心为 }p
\quad\Longrightarrow\quad a=b=c=p.
\tag{10}
\]

反过来，若某个根点 \(a\) 确为相应截面 \(H_1\) 的焦点，则式 (2) 给出 \(\beta_{H_1}(a)\supseteq W\)。两者均五维，故相等，\(W\) 就是以 \(a\) 为中心的 beta flat。特别地，若三个根点中的任意一个属于全局 alpha 集 \(X\)，它当然是相应截面的焦点，于是三个根点全同且为 \(W\) 的中心。

因此独立根点分支满足

\[
\boxed{\dim\langle a,b,c\rangle=3
\quad\Longrightarrow\quad a,b,c\notin X,
\quad W\text{ 非 beta}.}
\tag{11}
\]

这只排除了三个根点本身为 alpha，**没有排除公共各向同性空间 \(J\) 的其他点为 alpha**。若三个根点全同，也不能仅凭相同就断言 \(W\) 为 beta；还需要该根点实际为某个相关截面的焦点，例如已知它为全局 alpha 点。

上述结论是满足规定 alpha 交数的三超平面组必须满足的局部兼容条件。它没有构造任一分支的真实设计实现，也没有把所有局部型拼成全局对象。二十九点取等及完整设计的存在性仍未决定。
