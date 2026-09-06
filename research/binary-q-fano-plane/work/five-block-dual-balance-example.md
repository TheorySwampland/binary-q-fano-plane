# 五个非各向同性块的对偶平衡反例

辛六维二元空间中，存在五个互异的非各向同性三维子空间，它们两两交维至多一，没有任何一对互为正交补，却在每个非零点上满足：五个原空间的覆盖重数等于五个正交补的覆盖重数。本文给出全部实际基、正交补、radical、十对交空间及完整逐点平衡证明。

因此，一般抽象五块族不能仅凭 packing 条件和点对偶平衡被排除。这个反例没有附加二十八 alpha 点条件，也不证明五块能够扩张为实际正则四十五块截面或完整二元 \(q\)-Fano plane。

**审查状态。** 本稿全部二十四个编号式、正交补与交空间表，以及逐点平衡推导，均已通过作者、主线与指定唯一非作者的实际全文逐式纯手复核。没有运行数学程序、枚举、求解器或网络检索，没有读取旧 native 记录，也没有修改其他来源或规范摘要。

## 辛基与五个空间

令 \(H\) 为六维二元空间，固定基

\[
r,x,d,e,b,y.
\tag{1}
\]

取非退化交替型 \(\omega\)，其仅有的非零基配对为

\[
\omega(r,x)=\omega(d,e)=\omega(b,y)=1
\tag{2}
\]

及其对称项，其余不同基向量的配对为零。对任意子空间 \(Q\)，正交补均相对于这个固定的 \(\omega\) 定义。

考虑以下五个三维空间：

\[
\begin{aligned}
E&=\langle r,d,e\rangle,\\
D&=\langle d,b,y\rangle,\\
B&=\langle b,r,x\rangle,\\
G_1&=\langle x,d,e+b\rangle,\\
G_2&=\langle x+r+d,y+r,b\rangle.
\end{aligned}
\tag{3}
\]

每行所列三个向量线性无关，因此确为三维空间。称限制型非零的三维空间为非各向同性空间，简称 NI；其限制型秩二，radical 为一维。

## 正交补与 radical

写任意向量为

\[
v=\alpha r+\beta x+\gamma d+\delta e+\varepsilon b+\zeta y.
\]

由式 (2)，依次有

\[
\begin{aligned}
\omega(v,r)&=\beta,&\omega(v,x)&=\alpha,\\
\omega(v,d)&=\delta,&\omega(v,e)&=\gamma,\\
\omega(v,b)&=\zeta,&\omega(v,y)&=\varepsilon.
\end{aligned}
\tag{4}
\]

逐一解三个正交方程，得到

| 空间 \(Q\) | \(Q^\perp\) 的一组基 | \(Q\cap Q^\perp\) 的非零向量 |
| --- | --- | --- |
| \(E\) | \(r,b,y\) | \(r\) |
| \(D\) | \(r,x,d\) | \(d\) |
| \(B\) | \(d,e,b\) | \(b\) |
| \(G_1\) | \(x,b,d+y\) | \(x\) |
| \(G_2\) | \(r+x+b,d,r+e\) | \(x+r+d+b\) |

例如，\(G_1^\perp\) 的条件是 \(\alpha=\delta=0\)、\(\gamma+\zeta=0\)。\(G_2^\perp\) 的条件是

\[
\alpha+\beta+\delta=0,
\qquad \varepsilon+\beta=0,
\qquad \zeta=0,
\]

所以其任意向量恰为

\[
\beta(r+x+b)+\gamma d+\delta(r+e).
\tag{5}
\]

前三个空间分别含非零配对 \((d,e)\)、\((b,y)\)、\((r,x)\)；\(G_1\) 含非零配对 \((d,e+b)\)。对 \(G_2\) 的基

\[
u=x+r+d,\qquad v=y+r,\qquad w=b,
\]

有 \(\omega(u,v)=\omega(v,w)=1\)、\(\omega(u,w)=0\)，故 radical 为 \(\langle u+w\rangle\)。这也直接核实表中五个 radical，并证明五个空间全部为 NI。

五个非零 radical 向量互异，而且

\[
r+d+b+x+(x+r+d+b)=0.
\tag{6}
\]

如果两个不同空间满足 \(Q_i=Q_j^\perp\)，它们的 radical 必相同，因为

\[
Q_i\cap Q_i^\perp=Q_j^\perp\cap Q_j.
\]

表中的互异性因此排除了全部互补块对。式 (6) 只是必要性质的核对，后文另给出完整点平衡，不能以根向量和为零替代它。

## 十对交空间

五个空间的全部两两交如下。

| 空间对 | 交空间 |
| --- | --- |
| \(E,D\) | \(\langle d\rangle\) |
| \(E,B\) | \(\langle r\rangle\) |
| \(E,G_1\) | \(\langle d\rangle\) |
| \(E,G_2\) | \(\{0\}\) |
| \(D,B\) | \(\langle b\rangle\) |
| \(D,G_1\) | \(\langle d\rangle\) |
| \(D,G_2\) | \(\langle b\rangle\) |
| \(B,G_1\) | \(\langle x\rangle\) |
| \(B,G_2\) | \(\langle b\rangle\) |
| \(G_1,G_2\) | \(\{0\}\) |

前三个空间之间的交可直接按基坐标读取。对含 \(G_1\) 或 \(G_2\) 的其余项，分别写

\[
\begin{aligned}
g_1&=a x+c d+f(e+b),\\
g_2&=s(x+r+d)+t(y+r)+u b\\
&=(s+t)r+s x+s d+t y+u b.
\end{aligned}
\tag{7}
\]

\(g_1\) 属于 \(E\) 或 \(D\) 时都需 \(a=f=0\)，只剩 \(d\) 方向；属于 \(B\) 时需 \(c=f=0\)，只剩 \(x\) 方向。\(g_2\) 属于 \(E\) 时需 \(s=t=u=0\)；属于 \(D\) 或 \(B\) 时均需 \(s=t=0\)，只剩 \(b\) 方向。

最后，若 \(g_1=g_2\)，先比较 \(y\) 与 \(r\) 坐标，依次得到 \(t=0\)、\(s=0\)，再比较其余坐标得全部系数为零。这证明 \(G_1\cap G_2=\{0\}\)，完成整个交表。

特别地，五个空间互异，且任意两个交维至多一。它们的正交补也两两交维至多一，因为对任意两个三维空间，

\[
\dim(Q_i^\perp\cap Q_j^\perp)
=6-\dim(Q_i+Q_j)
=\dim(Q_i\cap Q_j).
\tag{8}
\]

## 前三个空间的十二点差额

以下所有指标函数定义在 \(H\setminus\{0\}\) 上。对非零向量 \(z\)，记 \(\epsilon_z\) 为单点 \(\{z\}\) 的指标函数，并令

\[
\Delta_Q=\mathbf1_Q-\mathbf1_{Q^\perp}.
\tag{9}
\]

由式 (3) 和正交补表，把各自共同的 radical 点先消去，可直接得到

\[
\begin{aligned}
\Delta_E={}&
\sum_{z\in\{d,e,r+d,r+e,d+e,r+d+e\}}\epsilon_z
-\sum_{z\in\{b,y,r+b,r+y,b+y,r+b+y\}}\epsilon_z,\\
\Delta_D={}&
\sum_{z\in\{b,y,d+b,d+y,b+y,d+b+y\}}\epsilon_z
-\sum_{z\in\{r,x,d+r,d+x,r+x,d+r+x\}}\epsilon_z,\\
\Delta_B={}&
\sum_{z\in\{r,x,b+r,b+x,r+x,b+r+x\}}\epsilon_z
-\sum_{z\in\{d,e,b+d,b+e,d+e,b+d+e\}}\epsilon_z.
\end{aligned}
\tag{10}
\]

合并式 (10) 的相同单点项，正、负剩余点集分别是

\[
\begin{aligned}
P_+&=\{r+e,r+d+e,d+y,d+b+y,b+x,b+r+x\},\\
P_-&=\{r+y,r+b+y,d+x,d+r+x,b+e,b+d+e\}.
\end{aligned}
\tag{11}
\]

各点的剩余重数均为一，其他点的差额为零。因此

\[
\Delta_E+\Delta_D+\Delta_B
=\sum_{z\in P_+}\epsilon_z-\sum_{z\in P_-}\epsilon_z.
\tag{12}
\]

## 六个两两配对为一的基向量

定义

\[
\begin{aligned}
p_1&=x+d,&p_2&=x+r+d,\\
p_3&=e+b,&p_4&=e+d+b,\\
p_5&=y+r,&p_6&=y+r+b,
\end{aligned}
\qquad h=r+d+b.
\tag{13}
\]

它们确实是一组基，因为原基可反解为

\[
\begin{aligned}
r&=p_1+p_2,&d&=p_3+p_4,&b&=p_5+p_6,\\
x&=p_1+p_3+p_4,&e&=p_3+p_5+p_6,&y&=p_5+p_1+p_2.
\end{aligned}
\tag{14}
\]

由式 (2)、(13)，每个不同基向量对都满足

\[
\omega(p_i,p_j)=1\qquad(i\ne j).
\tag{15}
\]

具体地，三个同组配对 \((p_1,p_2)\)、\((p_3,p_4)\)、\((p_5,p_6)\) 分别由 \((x,r)\)、\((e,d)\)、\((y,b)\) 贡献一。组 \(\{1,2\}\) 与 \(\{3,4\}\)、组 \(\{1,2\}\) 与 \(\{5,6\}\)、组 \(\{3,4\}\) 与 \(\{5,6\}\) 之间的四个配对，分别仅由 \((d,e)\)、\((x,r)\)、\((b,y)\) 贡献一。这核实了全部十五个不同向量对。

式 (13) 还给出

\[
h=\sum_{i=1}^6p_i,
\qquad P_- =\{p_1,\ldots,p_6\},
\qquad P_+ =\{p_1+h,\ldots,p_6+h\}.
\tag{16}
\]

六个 \(p_i\) 在这组基中重一，六个 \(p_i+h\) 重五，所以式 (16) 中十二个点非零、互异。式 (12) 精确改写为

\[
\boxed{
\Delta_E+\Delta_D+\Delta_B
=\sum_{i=1}^6(\epsilon_{p_i+h}-\epsilon_{p_i}).}
\tag{17}
\]

## 后两个空间的相反差额

令

\[
I=\{1,3,4\},\qquad J=\{2,5,6\},
\qquad s_I=\sum_{i\in I}p_i,
\qquad s_J=\sum_{j\in J}p_j.
\tag{18}
\]

由式 (13)、(14)，实际有

\[
G_1=\langle p_i:i\in I\rangle,
\qquad
G_2=\langle p_j:j\in J\rangle,
\qquad s_I=x,
\qquad s_J=x+r+d+b.
\tag{19}
\]

例如，\(p_3+p_4=d\)、\(p_1+p_3+p_4=x\)、\(p_3=e+b\)，给出 \(G_1\) 的原基；\(p_2=x+r+d\)、\(p_5=y+r\)、\(p_5+p_6=b\)，给出 \(G_2\) 的原基。

对 \(v=\sum_i a_i p_i\)，记 \(s=\sum_i a_i\in\mathbb F_2\)。式 (15) 给出

\[
\omega(v,p_j)=s+a_j.
\tag{20}
\]

因此 \(v\in G_1^\perp\) 当且仅当 \(a_i=s\) 对三个 \(i\in I\) 均成立。再把全部系数相加，得到

\[
s=3s+\sum_{j\in J}a_j,
\qquad\text{即 }\sum_{j\in J}a_j=0.
\]

令 \(\mathcal P_I\)、\(\mathcal P_J\) 分别表示同一组三个不同基向量的两两和组成的三点集。于是正交补的非零点恰分为

\[
\begin{aligned}
G_1^\perp\setminus\{0\}
&=\{s_I\}\mathbin{\dot\cup}\mathcal P_J
\mathbin{\dot\cup}(s_I+\mathcal P_J),\\
G_2^\perp\setminus\{0\}
&=\{s_J\}\mathbin{\dot\cup}\mathcal P_I
\mathbin{\dot\cup}(s_J+\mathcal P_I).
\end{aligned}
\tag{21}
\]

另一方面，两个原空间的非零点分别为

\[
\begin{aligned}
G_1\setminus\{0\}
&=\{p_i:i\in I\}\mathbin{\dot\cup}\mathcal P_I
\mathbin{\dot\cup}\{s_I\},\\
G_2\setminus\{0\}
&=\{p_j:j\in J\}\mathbin{\dot\cup}\mathcal P_J
\mathbin{\dot\cup}\{s_J\}.
\end{aligned}
\tag{22}
\]

在 \(\Delta_{G_1}+\Delta_{G_2}\) 中，两根点 \(s_I,s_J\) 与六个同组两两和全部消去，正项仅剩六个 \(p_i\)。负项则是 \(s_I+\mathcal P_J\) 与 \(s_J+\mathcal P_I\)。由于 \(h=s_I+s_J\)，对互异的 \(j,k,\ell\in J\) 有

\[
s_I+p_j+p_k=h+p_\ell,
\]

另一组同理。这六个负点恰为 \(h+p_1,\ldots,h+p_6\)，所以

\[
\boxed{
\Delta_{G_1}+\Delta_{G_2}
=\sum_{i=1}^6(\epsilon_{p_i}-\epsilon_{p_i+h}).}
\tag{23}
\]

## 完整逐点平衡与结论范围

式 (17)、(23) 严格相消，得到指标函数恒等式

\[
\boxed{
\mathbf1_E+\mathbf1_D+\mathbf1_B+\mathbf1_{G_1}+\mathbf1_{G_2}
=
\mathbf1_{E^\perp}+\mathbf1_{D^\perp}+\mathbf1_{B^\perp}
+\mathbf1_{G_1^\perp}+\mathbf1_{G_2^\perp}.}
\tag{24}
\]

它在 \(H\) 的每个非零点上成立，包括覆盖重数大于一的点。若把零点也纳入，两边在那里都为五，等式仍成立。

式 (3) 列出的五个抽象子空间均为 NI，十对交均至多一维，且没有互补块对；式 (24) 则证明完整点对偶平衡。前三块的差额和后两块的差额各自都不为零，它们通过同一组十二点差额互相抵消。因此不能把后两块当成一个独立平衡的互补对，也不能从三块族的排除直接排除这个五块族。

本例否定的是一般抽象五块 packing 的不可能性断言。它不要求这些空间来自真实二十八 alpha 点截面，不验证其余四十个实际块能否补齐，也不证明存在完整设计。若要排除实际设计中的五块残余，必须继续使用这里没有施加的实际结构条件。

**审查状态。** 完整转录及作者、主线、指定唯一非作者的实际全文逐式手审均已完成并通过。本次仅更新首尾审查状态，证明正文保持三方全文复核通过时的内容；结论仍仅限抽象五块反例。
