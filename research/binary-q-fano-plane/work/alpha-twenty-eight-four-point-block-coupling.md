# 二十八 alpha 点的四点共同块耦合

在真实二十八 alpha 点设计的三、四共同原像分支中，一个四 alpha 点实际共同块给出三种相互联系的必要条件。其焦点的三个截面亏额之和至多为六；若某个亏额为六，该焦点在另外两个截面中必为完整各向同性星点。若一个截面中该块的四个焦点均零亏额，则它们恰为该截面的全部完整各向同性星点，其他四点共同块必须进入奇亏额分支。本文还给出一个通过 Fano 亏额与纤维方程的形式轮廓，说明这些数值条件尚未排除全部奇支。

完整消息证明已通过主线逐式纯手核对。本文件为该证明的完整转录，已通过作者、主线与指定唯一非作者的实际逐式全文复核。本文没有执行研究程序、枚举、求解器或网络检索，没有读取旧 native 记录，也没有修改其他证明或规范摘要。

## 实际设计与共同块

设 \(V=\mathbb F_2^7\) 中存在完整二元 \(q\)-Fano plane，其全局 alpha 点集为 \(X\)，满足

\[
|X|=28.
\tag{1}
\]

采用统一十六焦点截面界。对每个六维超平面 \(H\)，其全部局部焦点集 \(T_H\) 满足

\[
X\cap H\subseteq T_H,
\qquad |T_H|\le16.
\tag{2}
\]

特别地，一个全局 alpha 点在每个包含它的六维截面中都是焦点。每个截面为正则四十五块配置，每个非零点恰在五个实际块中。焦点 \(p\) 的五个块覆盖其五维 beta 空间 \(\beta_H(p)\)。完整设计中，每条二维线都有唯一实际拥有块，不同实际块的交维至多为一。

任意五维空间 \(Q\le V\) 恰包含于三个六维超平面中。在这三个超平面上对 alpha 点计数，得到

\[
28+2|X\cap Q|\le3\cdot16,
\qquad |X\cap Q|\le10.
\tag{3}
\]

固定一个非 beta 五维十点截面 \(W\)，并把本文的共同原像数限定为 \(k=3\) 或四。[十点截面共同 spread](alpha-twenty-eight-common-spread.md)给出共同非零根点 \(r\)，以及 \(W\) 中实际选中的共同各向同性块 \(R_1,\ldots,R_k\)。它们两两恰交于 \(\langle r\rangle\)。

包含 \(W\) 的三个六维超平面记为 \(H_1,H_2,H_3\)。各自的相容非退化交替型为 \(\omega_i\)，全部焦点集为 \(T_i\)，满足

\[
T_i=X\cap H_i,
\qquad |T_i|=16,
\qquad W=r^{\perp_i},
\qquad r\notin T_i.
\tag{4}
\]

每个实际共同块 \(R_j\) 都是各 \(H_i\) 中的三维 Lagrangian 空间。非 beta 的 \(W\) 中，每个 alpha 点恰位于一个实际内部块；对于 \(R_j\) 上的非根 alpha 点，该唯一块就是 \(R_j\)。

固定其中一个四 alpha 点实际共同块 \(R\)，即

\[
P=X\cap R=T_i\cap R,
\qquad |P|=4.
\tag{5}
\]

以下推导不把一般四点集合直接当作实际焦点配置。

## 完整各向同性星的已知桥

相对于 \(\omega_i\) 的各向同性实际块简称 ISO，其余简称 NI。令 \(\mathcal F_i\) 为 \(H_i\) 中五个过点块全部为 ISO 的点集，\(f_i=|\mathcal F_i|\)。这些点都是焦点，而且两两正交；其证明只使用辛六维空间中的实际 ISO packing，见[完整各向同性星](polarity-extension.md#完整各向同性星)。

本文还使用当前真实 \(M=28\) 下的 beta 十点桥：[十点截面共同 spread](alpha-twenty-eight-common-spread.md)已证明，若一个 beta 五维空间含十个 alpha 点，那么它的中心在三个包含截面中都是完整 ISO 星点。因此，对当前 \(H_i\) 的焦点 \(p\)，

\[
|T_i\cap p^{\perp_i}|=10
\quad\Longrightarrow\quad p\in\mathcal F_i.
\tag{6}
\]

这里使用 \(\beta_{H_i}(p)=p^{\perp_i}\) 和式 (4) 的饱和性。式 (6) 只适用于焦点，不能因一个非焦点的正交超平面也含十个 alpha 点，就把该非焦点当成完整星点。

焦点的 NI 块度只能为零、二或四。NI 实际块若含焦点，该焦点必为其唯一非零 radical，因此一个 NI 块至多含一个焦点。这些通用性质见[焦点的 radical 奇偶性](polarity-extension.md#焦点的-radical-奇偶性)。

## 七个过块超平面的亏额

先固定 \(i\)，记 \(H=H_i\)、\(T=T_i\)、\(\omega=\omega_i\)，暂时省略下标。对 \(y\in R^\circ:=R\setminus\{0\}\)，定义

\[
\delta_y=10-|T\cap y^\perp|.
\tag{7}
\]

因为 \(R=R^\perp\)，七个 \(y^\perp\) 正是 \(H\) 中包含 \(R\) 的七个五维空间。式 (3)、(4) 保证 \(\delta_y\) 为非负整数。

非退化性给出自然同构

\[
H/R\longrightarrow R^*,
\qquad x+R\longmapsto\lambda_x:=\omega(x,\cdot)|_R.
\]

对每个非零 \(\lambda\in R^*\)，令 \(n_\lambda\) 为 \(T\setminus R\) 中对应于该商纤维的焦点数。共有十二个外部焦点，所以

\[
\sum_{\lambda\ne0}n_\lambda=12.
\tag{8}
\]

置

\[
m_y=|T\cap(y^\perp\setminus R)|
=\sum_{\substack{\lambda\ne0\\\lambda(y)=0}}n_\lambda.
\]

由 \(|T\cap R|=4\)，有 \(\delta_y=6-m_y\)。每个非零 \(\lambda\) 的核在 \(R^\circ\) 中有三个点，故

\[
\sum_{y\in R^\circ}m_y=3\cdot12=36,
\qquad
\boxed{\sum_{y\in R^\circ}\delta_y=42-36=6.}
\tag{9}
\]

再固定非零 \(\lambda\)，在它的三个非零核向量上求和。\(n_\lambda\) 被计三次；其他 \(n_\mu\) 各被计一次，因为两个不同二维核恰交于一维。因此

\[
\sum_{y\in\ker\lambda\setminus\{0\}}m_y
=3n_\lambda+\sum_{\mu\ne\lambda}n_\mu
=12+2n_\lambda.
\]

代入 \(m_y=6-\delta_y\)，得到反演式

\[
\boxed{
n_\lambda
=3-\frac12\sum_{y\in\ker\lambda\setminus\{0\}}\delta_y.}
\tag{10}
\]

特别地，每条 Fano 线上的三个亏额之和为偶数。共同根处另有

\[
\boxed{\delta_r=10-|T\cap W|=0.}
\tag{11}
\]

尽管 \(r\) 零亏额，它仍是当前前提中的非焦点。

## Fano 奇偶性与截面向量和

令当前截面的焦点向量和为

\[
\sigma_H=\sum_{x\in T}x\in H.
\tag{12}
\]

对任意 \(y\in R\)，有

\[
\omega(\sigma_H,y)
=\sum_{x\in T}\omega(x,y)
\equiv16-|T\cap y^\perp|
\equiv\delta_y\pmod2
\qquad(y\ne0).
\tag{13}
\]

所以亏额的奇偶性是 \(R\) 上一个线性泛函的取值。它要么恒零，要么在四个非零点上为一；后一种情形的四点正是一条 Fano 线的补集。本文分别称这两种情形为偶亏额支、奇亏额支。

由于 \(R\) 为 Lagrangian 空间，式 (13) 也给出

\[
\boxed{
\text{偶亏额支}\ \Longleftrightarrow\ \sigma_H\in R,
\qquad
\text{奇亏额支}\ \Longleftrightarrow\ \sigma_H\notin R.}
\tag{14}
\]

奇支的零值核线必包含 \(r\)，因为式 (11) 给出 \(\delta_r=0\)。

偶支的每个正亏额至少为二，式 (9) 因而使正亏额点至多有三个。四个焦点中至少有一个零亏额点，由式 (6) 必为完整 ISO 星点。因此

\[
\boxed{\text{偶亏额支}\quad\Longrightarrow\quad
P\cap\mathcal F_i\ne\varnothing.}
\tag{15}
\]

这不声称奇支没有完整星点，也不把正亏额解释为非完整星点。

## 一个全局 alpha 点的五个 beta 空间

固定 \(p\in P\)。现在在完整七维设计中考察所有包含 \(R\) 的六维超平面 \(K\)，不只考察当前的三个 \(H_i\)。因为 \(p\) 为全局 alpha 点，它在每个这样的 \(K\) 中都是焦点。实际块 \(R\) 是过 \(p\) 块，所以

\[
R\subseteq\beta_K(p).
\]

包含 \(R\) 的六维超平面共有十五个，对应于四维商空间 \(V/R\) 的十五个超平面。每个所得 beta 五维空间恰包含于三个六维超平面中；在这三个截面内，它的五个过 \(p\) 块仍是全部过 \(p\) 块，所以都给出同一个 beta 空间。因此这些 beta 空间恰有五个，记为

\[
\mathfrak B(p,R)=\{Q_1,Q_2,Q_3,Q_4,Q_5\}.
\tag{16}
\]

不同的 \(Q_a,Q_b\) 恰交于 \(R\)。若它们另有公共点 \(q\notin R\)，焦点星的覆盖性使线 \(\langle p,q\rangle\) 的唯一拥有块 \(D_q\) 同时包含于两者。\(D_q\ne R\)，且两个实际块 \(D_q,R\) 恰交于 \(\langle p\rangle\)，所以 \(D_q+R\) 五维，包含于 \(Q_a\cap Q_b\)，迫使两者相等，矛盾。

故五个二维商空间 \(Q_a/R\) 两两零交，分割 \(V/R\) 的十五个非零向量。每个 \(X\setminus R\) 点恰属于其中一个 beta 空间，而 \(R\) 中四个 alpha 点各被计五次。因此

\[
\sum_{Q\in\mathfrak B(p,R)}|X\cap Q|
=28+4\cdot4=44.
\tag{17}
\]

令 \(\varepsilon_Q=10-|X\cap Q|\)。式 (3) 给出 \(\varepsilon_Q\ge0\)，故

\[
\boxed{\sum_{Q\in\mathfrak B(p,R)}\varepsilon_Q=50-44=6.}
\tag{18}
\]

这里使用了 \(p\) 的全局 alpha 性质；仅知道 \(p\) 在一个截面中为焦点，不足以建立这五个 beta 空间。

## 三个截面亏额的耦合

恢复下标，令 \(\delta_{i,y}\) 表示用 \(H_i,T_i,\omega_i,R\) 定义的式 (7)。三个空间

\[
\beta_{H_i}(p)=p^{\perp_i}
\qquad(i=1,2,3)
\]

是 \(\mathfrak B(p,R)\) 中的三个不同成员。事实上，若其中两个相同，该五维空间就包含于 \(H_i\cap H_j=W\)，从而等于 \(W\)，与 \(W\) 非 beta 矛盾。

由式 (4) 的饱和性，\(\delta_{i,p}\) 恰为对应 beta 空间的 \(\varepsilon_Q\)。因此式 (18) 给出

\[
\boxed{\delta_{1,p}+\delta_{2,p}+\delta_{3,p}\le6
\qquad(p\in P).}
\tag{19}
\]

若某个 \(\delta_{i,p}=6\)，式 (18) 使另外四个全局 beta 空间的亏额全部为零，包括另外两个当前截面的对应 beta 空间。因此

\[
\boxed{\delta_{i,p}=6
\quad\Longrightarrow\quad
\delta_{j,p}=0\text{ 且 }p\in\mathcal F_j
\quad(j\ne i).}
\tag{20}
\]

这正是 beta 十点桥在另外两个截面中的应用。

## 同一截面中的极端焦点至多一个

令 \(\mathcal R_4\) 为 \(W\) 中所有恰含四个 alpha 点的实际共同块。对每个这样的块使用同一亏额定义；\(\delta_{i,p}=10-|T_i\cap p^{\perp_i}|\) 只依赖 \(i,p\)，不依赖它所属的共同块名称。

固定 \(i\)。同一个 \(R\in\mathcal R_4\) 中，式 (9) 已经使亏额为六的点至多有一个。若不同的 \(R,R'\in\mathcal R_4\) 分别含 alpha 点 \(p,q\)，且

\[
\delta_{i,p}=\delta_{i,q}=6,
\]

式 (20) 使 \(p,q\) 在另外两个 \(H_j,H_\ell\) 中都是完整 ISO 星点。因此它们在这两个型下都正交。焦点星覆盖其正交超平面，故线 \(\langle p,q\rangle\) 的唯一实际拥有块同时包含于 \(H_j,H_\ell\)，从而包含于 \(W\)。

但 \(W\) 非 beta，\(p\) 在其中唯一属于实际块 \(R\)，\(q\) 唯一属于 \(R'\)，与 \(R\ne R'\) 矛盾。所以

\[
\boxed{
\#\left\{p\in X\cap\bigcup_{R\in\mathcal R_4}R:
\delta_{i,p}=6\right\}\le1.}
\tag{21}
\]

若一个焦点 \(p\in R\in\mathcal R_4\) 的 NI 块度为四，则其唯一 ISO 块就是 \(R\)。其余四个过 \(p\) NI 块都不含其他焦点，而五块星覆盖 \(p^{\perp_i}\)，故

\[
|T_i\cap p^{\perp_i}|=|T_i\cap R|=4,
\qquad\delta_{i,p}=6.
\tag{22}
\]

于是每个 \(H_i\) 中，位于四点共同块并内的 NI 度四焦点至多有一个。这个结论没有约束其他共同块或 \(W\) 外的 NI 度四焦点，也没有断言亏额六的焦点一定具有 NI 度四。

## 四个焦点都零亏额的刚性

固定当前 \(i\) 及 \(R\in\mathcal R_4\)，现在额外假设

\[
\delta_{i,p}=0\qquad(p\in P=X\cap R).
\tag{23}
\]

由式 (6)，四个 \(P\) 点全部属于 \(\mathcal F_i\)。四个不同非零向量必张成三维 \(R\)，因为二维空间只有三个非零向量。任意完整 ISO 星点与这四点都正交，所以属于 \(R^{\perp_i}=R\)。又因完整星点都是焦点，得到

\[
\boxed{\mathcal F_i=P,\qquad f_i=4.}
\tag{24}
\]

式 (23) 及 \(\delta_{i,r}=0\) 使全部正亏额只可能位于 \(R\) 的另外两个非焦点。若奇偶支非零，必须有四个奇亏额点，因此这里只能是偶支。记

\[
\sigma_i=\sum_{x\in T_i}x.
\]

由式 (14)，有

\[
\boxed{\sigma_i\in R.}
\tag{25}
\]

特别地，若全部亏额六集中于 \(R\) 的一个非焦点，其他点亏额都为零，那么式 (23) 自动成立，以上结论均适用。

## 其他四点共同块被迫进入奇支

仍在式 (23) 的前提下，设另有 \(R'\in\mathcal R_4\)，\(R'\ne R\)。如果 \(R'\) 为偶亏额支，式 (15) 会给出一个 \(R'\) 中的完整 ISO 星点。式 (24) 又使该点属于 \(R\)，只能等于交点 \(r\)，但 \(r\) 不是焦点，矛盾。

因此 \(R'\) 必为奇亏额支。其每个焦点的亏额都必须为正，否则式 (6) 同样会产生位于 \(R'\) 的完整星点。由式 (14)，奇支还等价于 \(\sigma_i\notin R'\)。结合式 (25) 及 \(R\cap R'=\langle r\rangle\)，得到

\[
\boxed{
\begin{gathered}
R'\text{ 为奇亏额支},\qquad
\delta_{i,p}>0\quad(p\in X\cap R'),\\
\sigma_i\in R\setminus\{0,r\}.
\end{gathered}}
\tag{26}
\]

式 (26) 的非零向量和结论需要存在另一个四点共同块；若没有这样的 \(R'\)，本稿只保留式 (25)。这里讨论的是截面焦点向量和 \(\sigma_i\)，没有将它直接等同于全局 alpha 向量和。

## 尚未排除的形式奇支

下面只检验 Fano 亏额及纤维方程，不构造实际焦点配置。在三维 \(R\) 的 Fano 平面中，取一条线

\[
L=\{r,u,v\},\qquad v=r+u.
\]

把这三个点形式上标为非焦点，把其补集 \(P=R^\circ\setminus L\) 的四个点形式上标为焦点。指定

\[
\delta_p=1\quad(p\in P),
\qquad\delta_u=2,
\qquad\delta_r=\delta_v=0.
\tag{27}
\]

总亏额为六，奇亏额支持恰为 Fano 线 \(L\) 的四点补集。四个焦点标签处都没有零亏额。

对非零 \(\lambda\in R^*\)，其核线若为 \(L\)，线亏额和为二，式 (10) 给出 \(n_\lambda=2\)。若核线经过 \(u\) 而不同于 \(L\)，它还包含两个 \(P\) 点，线亏额和为四，故 \(n_\lambda=1\)；这样的线恰有两条。其余四条核线在 \(L\) 上交于 \(r\) 或 \(v\)，再含两个 \(P\) 点，线亏额和为二，故也给出 \(n_\lambda=2\)。所以

\[
\boxed{\text{两个纤维占数为一，五个为二，合计 }2\cdot1+5\cdot2=12.}
\tag{28}
\]

这些占数均为非负整数，式 (9)–(11) 的全部 Fano 亏额与纤维条件成立，而式 (6) 的零亏额桥没有在四个焦点标签中强迫任何完整星点。

这个形式轮廓没有选定十二个外部焦点的实际向量，没有验证其余五维交数界，更没有建立真实 packing 或焦点星。因此它不是实际设计反例，也不能据此断言奇支可实现；它只说明当前数值方程与零亏额桥本身尚未排除该轮廓。

## 结论范围

四点共同块的七个亏额满足总和六、式 (10) 的纤维反演以及零或 Fano 线补的奇偶支持。固定其中一个全局 alpha 点，五个过块 beta 空间另给出总亏额六，从而导出式 (19) 的三个截面亏额和界及式 (20)、(21) 的极端焦点限制。

若一个截面中某四点共同块的四个焦点都零亏额，则其全部完整 ISO 星点恰为这四点，其他四点共同块被迫进入奇支，并在存在另一个四点块时满足式 (26) 的截面向量和限制。形式轮廓 (27)、(28) 则保留了尚需实际几何条件处理的奇支边界。

本文没有排除全部奇亏额支，没有排除三、四共同原像入口，也没有构造或排除二十八 alpha 点设计。NI 度四焦点的至多一个结论只针对四点共同块的并，不是整个十六焦点截面的总数界。
