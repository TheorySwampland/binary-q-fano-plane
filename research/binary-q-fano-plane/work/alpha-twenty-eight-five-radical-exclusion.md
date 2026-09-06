# 二十八 alpha 点的五个非焦点根块排除

在真实二十八 alpha 点设计的二共同原像分支中，若一个上方截面恰有一个额外内部非各向同性块，则它不能恰有五个非焦点根块。因此该截面的非焦点根块数至少为六，三个截面的相应下界加强为四、六、六。排除的最后一步使用两个实际共同块各有五个 alpha 点；本文不排除抽象五块部分 packing 的逐点对偶平衡。

本文件全部三十一个编号式、十二项差额表、实际 alpha 桥及结论范围，已通过作者、主线与指定唯一非作者的实际全文逐式纯手复核。本文没有执行研究程序、枚举、求解器或网络检索，没有读取旧 native 记录，也没有修改旧证明或规范摘要。

## 当前实际截面

设完整二元 \(q\)-Fano plane 的全局 alpha 点集为 \(X\)，且 \(|X|=28\)。采用统一十六焦点截面界，固定五维空间 \(W\)，满足

\[
|X\cap W|=10,\qquad W\text{ 非 beta}.
\tag{1}
\]

本文只研究[十点截面共同 spread](alpha-twenty-eight-common-spread.md)中的二共同原像分支。两个实际共同各向同性原像记为 \(R_1,R_2\)，各含五个 alpha 点。共同非零根点为 \(r\)。

固定一个包含 \(W\) 的六维超平面 \(H\)。其全部焦点集为 \(T\)，唯一相容非退化交替型为 \(\omega\)，且

\[
T=X\cap H,\qquad |T|=16,
\qquad W=r^\perp,
\qquad r\notin T.
\tag{2}
\]

本文的正交补默认在 \(H\) 内相对于 \(\omega\) 取得。各向同性实际块简称 ISO，非各向同性实际块简称 NI。三维 NI 块的 radical 为一维，下文用根空间的唯一非零向量表示其根。

进一步限定：两个额外内部过根块中，恰有一个为 NI，记为 \(E\)；另一个为 ISO，记为 \(F\)。\(W\) 的全部五个实际块为

\[
R_1,R_2,E,F,D,
\qquad r\in R_1,R_2,E,F,
\qquad r\notin D.
\tag{3}
\]

其中 \(R_1,R_2,F\) 为 ISO，\(E\) 为根 \(r\) 的 NI 块，\(D\) 是没有 alpha 点的 NI 块。当前截面还有唯一一个经过 \(r\) 而不包含于 \(W\) 的实际块 \(B\)，它也是没有焦点的 NI 块。以上事实及该截面的非焦点根块数 \(z\ge5\)，均已由[二共同块对偶平衡](alpha-twenty-eight-two-block-balance.md)证明。

反设恰有五个非焦点根块，写为

\[
\mathcal Z=\{E,D,B,G_1,G_2\},
\qquad z=5.
\tag{4}
\]

两个 \(G_j\) 都在 \(W\) 外且避开 \(r\)：\(W\) 内的 NI 块只有 \(E,D\)，而当前截面全部五个过 \(r\) 实际块已经是 \(R_1,R_2,E,F,B\)。

## 五块边界留下的二点交

记 \(d,b\) 分别为 \(D,B\) 的根。[五个非焦点根块边界](alpha-twenty-eight-five-radical-boundary.md)已在当前全部前提下排除两个外部四点集不相交的情形，并得到

\[
\begin{gathered}
d\in E\setminus\{r\},\qquad
b\in E^\perp\setminus\{r\},\qquad \omega(d,b)=0,\\
|\,(B\setminus W)\cap(D^\perp\setminus W)\,|=2,\\
B\cap D=\langle b\rangle,
\qquad B^\perp\cap D^\perp=\langle d\rangle.
\end{gathered}
\tag{5}
\]

该边界还使用了通用三块排除：五块逐点平衡族若含一对实际互补块，删去该对后会留下不可能的三个平衡 NI 块。因此 \(B\ne D^\perp\)。取式 (5) 的一个公共外部点 \(x\)，便有

\[
B=\langle r,b,x\rangle,
\qquad D^\perp=\langle r,d,x\rangle,
\qquad B\cap D^\perp=\langle r,x\rangle,
\qquad\omega(r,x)=1.
\tag{6}
\]

最后一个配对来自 \(x\notin W=r^\perp\)。这条二维交空间非退化。

为说明后面的基选择，令

\[
U=W/\langle r\rangle,\qquad \pi:W\longrightarrow U.
\]

\(\omega|_W\) 在 \(U\) 上诱导辛型 \(\bar\omega\)，商正交补写作 \(\perp_U\)。四条实际过根商线唯一补成五线 spread

\[
\mathcal S=\{\bar R_1,\bar R_2,\bar E,\bar F,M_0\}.
\tag{7}
\]

这里 \(\bar R_j=R_j/\langle r\rangle\)，其他带横线的过根空间同理定义。前述五块边界已证明

\[
M_0=\bar E^{\perp_U},
\qquad \pi^{-1}(M_0)=E^\perp,
\qquad M_0\subseteq\pi(D).
\tag{8}
\]

两条商线 \(\bar E,M_0\) 都非退化。式 (8) 中的第一处正交补位于四维商空间，第二处的 \(E^\perp\) 位于六维环境 \(H\)。

## 三个已定块的辛基

因为 \(D\) 避开 \(r\)，\(\pi\) 将 \(D\cap E^\perp\) 同构到 \(M_0\)。所以 \(D\cap E^\perp\) 为非退化二维空间，且由式 (5) 包含 \(b\)。取

\[
y\in D\cap E^\perp,
\qquad \omega(b,y)=1.
\]

这给出 \(D=\langle d,b,y\rangle\) 及 \(E^\perp=\langle r,b,y\rangle\)。在 \(E\) 内选取 \(e\)，使 \(\omega(d,e)=1\)。将 \(e\) 换为 \(e+\omega(x,e)r\)，既不改变该配对，也不改变其所属空间，却使 \(\omega(x,e)=0\)。

由 \(x\in D^\perp\)，\(x\) 与 \(d,b,y\) 都正交；由 \(E\perp E^\perp\)，\(d,e\) 与 \(b,y\) 都正交。\(r\) 与 \(W\) 正交。因此

\[
r,x,d,e,b,y
\]

构成一组辛基，唯一非零的不同基向量配对为

\[
\omega(r,x)=\omega(d,e)=\omega(b,y)=1
\tag{9}
\]

及其对称项。三组互相正交的非退化二维空间也保证这六个向量线性无关。

三个已定实际块及其正交补现在准确写成

\[
\begin{aligned}
E&=\langle r,d,e\rangle,
&E^\perp&=\langle r,b,y\rangle,\\
D&=\langle d,b,y\rangle,
&D^\perp&=\langle r,d,x\rangle,\\
B&=\langle b,r,x\rangle,
&B^\perp&=\langle b,d,e\rangle.
\end{aligned}
\tag{10}
\]

特别地，\(D\) 中的所有向量在这组基下的 \(e\) 系数都为零。

## 六个差额向量

置 \(h=r+d+b\)，定义

\[
\begin{aligned}
p_1&=x+d,&p_2&=x+r+d,\\
p_3&=e+b,&p_4&=e+d+b,\\
p_5&=y+r,&p_6&=y+r+b,
\end{aligned}
\qquad \mathcal P=\{p_1,p_2,p_3,p_4,p_5,p_6\}.
\tag{11}
\]

这六个向量也是 \(H\) 的一组基，因为

\[
\begin{gathered}
p_1+p_2=r,\qquad p_3+p_4=d,\qquad p_5+p_6=b,\\
x=p_1+d,\qquad e=p_3+b,\qquad y=p_5+r.
\end{gathered}
\tag{12}
\]

式 (9) 还直接给出

\[
\omega(p_a,p_b)=1\quad(a\ne b),
\qquad\sum_{a=1}^6p_a=h.
\tag{13}
\]

同一行的两个向量由相应的 \(r,d,b\) 相差，配对为一；不同行之间分别由 \(d,e\)、\(r,x\) 或 \(b,y\) 的唯一非零配对给出一。

对非零点 \(v\)，以 \(\mathbf1_Q(v)\) 表示 \(v\in Q\) 的指示函数。定义三个已定块的关联差额

\[
\Delta=
\mathbf1_E+\mathbf1_D+\mathbf1_B
-\mathbf1_{E^\perp}-\mathbf1_{D^\perp}-\mathbf1_{B^\perp}.
\]

代入式 (10)，消去公共的点关联，剩余项如下。

| 基方向 | 差额中的正项 | 差额中的负项 |
| --- | --- | --- |
| \(x\) | \(x+b,\ x+r+b\) | \(x+d,\ x+r+d\) |
| \(e\) | \(e+r,\ e+r+d\) | \(e+b,\ e+d+b\) |
| \(y\) | \(y+d,\ y+d+b\) | \(y+r,\ y+r+b\) |

例如，把 \(E\) 写成 \(\langle d,e\rangle\) 与其 \(r\) 陪集的并，并对其余块作同样分解，三个未平移的二维空间先互相消去；陪集中的根点和两根之和再互相消去，正好留下表中的十二项。因此

\[
\Delta
=\sum_{a=1}^6\mathbf1_{\{p_a+h\}}
-\sum_{a=1}^6\mathbf1_{\{p_a\}}.
\tag{14}
\]

\(\mathcal P\) 与 \(\mathcal P+h\) 各有六个不同非零向量，且两者不交。事实上，若 \(p_a+h=p_b\)，则 \(h=p_a+p_b\)，与 \(h\) 是六个基向量之和矛盾；\(p_a+h=0\) 同样不可能。

## 未知两块的平方关联计数

令 \(A_j=G_j^\perp\)。[非焦点根块的逐点对偶平衡](nonfocal-radical-dual-balance.md)在当前截面中给出

\[
\sum_{Q\in\mathcal Z}\mathbf1_Q(v)
=\sum_{Q\in\mathcal Z}\mathbf1_{Q^\perp}(v)
\qquad(v\ne0).
\tag{15}
\]

因此，若记

\[
f=\mathbf1_{G_1}+\mathbf1_{G_2}
-\mathbf1_{A_1}-\mathbf1_{A_2},
\]

式 (14)、(15) 恰给出

\[
f=\mathbf1_{\mathcal P}-\mathbf1_{\mathcal P+h},
\qquad \sum_{v\ne0}f(v)^2=12.
\tag{16}
\]

这里的函数值、平方及求和全部在整数中进行。

令

\[
c=|(G_1\cap G_2)\setminus\{0\}|.
\]

实际块不共享二维线，所以 \(c\in\{0,1\}\)。两个正交补的交维与两个原块相同，故

\[
|(A_1\cap A_2)\setminus\{0\}|=c.
\]

两个交叉对偶交空间的维数也相同：它们是同一配对矩阵及其转置的核维数。于是可记

\[
\begin{aligned}
n&=|(G_1\cap A_2)\setminus\{0\}|\\
&=|(G_2\cap A_1)\setminus\{0\}|
=2^k-1
\end{aligned}
\tag{17}
\]

其中 \(k\) 为该交维。每个 \(G_j\) 为 NI 块，所以其自对偶交 \(G_j\cap A_j\) 恰含一个非零根点。

每个三维块有七个非零点，故

\[
\begin{aligned}
\sum_{v\ne0}(\mathbf1_{G_1}(v)+\mathbf1_{G_2}(v))^2&=14+2c,\\
\sum_{v\ne0}(\mathbf1_{A_1}(v)+\mathbf1_{A_2}(v))^2&=14+2c,\\
\sum_{v\ne0}(\mathbf1_{G_1}(v)+\mathbf1_{G_2}(v))
(\mathbf1_{A_1}(v)+\mathbf1_{A_2}(v))&=2+2n.
\end{aligned}
\tag{18}
\]

展开式 (16) 的平方，得到

\[
12=(14+2c)+(14+2c)-2(2+2n)
=24+4c-4n,
\qquad n-c=3.
\tag{19}
\]

若 \(c=1\)，则 \(n=4\)，不能等于 \(2^k-1\)。因此只能 \(c=0,n=3\)，即

\[
\boxed{
G_1\cap G_2=A_1\cap A_2=\{0\},
\qquad \dim(G_1\cap A_2)=\dim(G_2\cap A_1)=2.}
\tag{20}
\]

这一步仍只给出五块反设下的必要结构，尚未使用 \(R_1,R_2\) 的五个 alpha 点。

## 六向量的三点分配

对每个 \(p\in\mathcal P\)，式 (16) 给出 \(f(p)=1\)。式 (20) 使两个原块的合计关联及两个对偶块的合计关联各至多为一，因此 \(p\) 恰在一个 \(G_j\) 中，并且不在任何 \(A_j\) 中。

六个 \(p_a\) 线性独立，每个三维 \(G_j\) 至多含其中三个；两块共同包含全部六个，所以每块恰含三个，并被这三个向量张成。存在指标分割

\[
I_1\mathbin{\dot\cup}I_2=\{1,2,3,4,5,6\},
\qquad |I_1|=|I_2|=3,
\qquad G_j=\langle p_a:a\in I_j\rangle.
\tag{21}
\]

\(p_1,p_2\) 是 \(\mathcal P\) 中仅有的两个 \(W\) 外向量，其余四个都在 \(W\) 内。每个 \(G_j\) 都不包含于 \(W\)，所以每组恰含 \(p_1,p_2\) 之一。这也与 \(p_1+p_2=r\) 及两个 \(G_j\) 都避开 \(r\) 一致。

若 \(g_j\) 是 \(G_j\) 的根，由式 (13)，其组三个向量两两配对为一，三个向量之和与每一个都正交。该和非零，因而正是唯一非零根：

\[
g_j=\sum_{a\in I_j}p_a.
\]

每组恰有一个外部向量，故两根都在 \(W\) 外。九个跨组配对也全为一，因此

\[
\boxed{
g_1,g_2\notin W,
\qquad g_1+g_2=r+d+b,
\qquad\omega(g_1,g_2)=1.}
\tag{22}
\]

两根生成的非退化二维空间与 \(W\) 恰交于 \(\langle r+d+b\rangle\)。本稿不逐个枚举式 (21) 的分组，也不把这些线性代数条件当成完整截面的实现。

## 实际五 alpha 点的矛盾

取

\[
u=p_3=e+b,
\qquad v=p_4=e+d+b.
\tag{23}
\]

式 (21) 表明 \(u,v\) 都属于某个 \(G_j\)。每个 \(G_j\) 是根不为焦点的 NI 实际块，所以它不含任何焦点：若一个焦点 \(p\) 属于实际块 \(Q\)，焦点星相容性使 \(Q\subseteq p^\perp\)；当 \(Q\) 为 NI 时，\(p\) 就必须是其唯一非零根。于是

\[
u,v\notin T.
\tag{24}
\]

另一方面，四维商空间有正交直和

\[
U=\bar E\oplus M_0,
\qquad
\bar E=\langle\pi(d),\pi(e)\rangle,
\qquad M_0=\langle\pi(b),\pi(y)\rangle.
\]

\(\pi(u),\pi(v)\) 的 \(\bar E\) 分量分别为 \(\pi(e)\)、\(\pi(e+d)\)，均非零；其 \(M_0\) 分量均为非零的 \(\pi(b)\)。所以它们既不属于 \(\bar E\)，也不属于 \(M_0\)。由式 (7) 的完整 spread，两商点各位于 \(\bar R_1,\bar R_2,\bar F\) 中的一条线上。提升回 \(W\)，便有

\[
u,v\in R_1\cup R_2\cup F.
\tag{25}
\]

现在使用两个 \(R_j\) 各有五个 alpha 点这一实际条件。\(R_j\) 的七个非零点中，除五个 alpha 点外，只有 \(r\) 和另一个非根 non-alpha 点 \(q_j\)。因为 \(D\) 无 alpha 点、避开 \(r\)，而两块都在五维 \(W\) 内，

\[
\dim(D\cap R_j)\ge3+3-5=1.
\]

实际块不共线使该交维也至多为一，因此

\[
D\cap R_j=\langle q_j\rangle,
\qquad R_j\setminus(T\cup\{0\})=\{r,q_j\}
\qquad(j=1,2).
\tag{26}
\]

这里将 alpha 点与当前焦点等同，明确使用了式 (2) 的 \(T=X\cap H\)。

由式 (10)、(23)，\(u,v\) 的 \(e\) 系数都是一，而 \(D=\langle d,b,y\rangle\) 中该系数总为零，所以 \(u,v\notin D\)。二者也不等于 \(r\)。因此，如果其中任一个属于 \(R_1\) 或 \(R_2\)，式 (26) 就会使它属于 \(T\)，与式 (24) 矛盾。

式 (25) 因而只能给出 \(u,v\in F\)。然而

\[
\omega(u,v)
=\omega(e+b,e+d+b)
=\omega(e,d)=1,
\tag{27}
\]

与 \(F\) 为 ISO 实际块矛盾。故式 (4) 的五块反设不可能。

## 非焦点根块数的新下界

当前指定截面原已满足 \(z\ge5\)，现在排除了 \(z=5\)，因此

\[
\boxed{
\text{恰有一个额外内部 NI 块的当前截面满足 }z\ge6.}
\tag{28}
\]

该结论同时依赖真实 \(M=28\)、十点 non-beta 五维截面的二共同原像入口，以及所指定 \(H\) 的一个额外内部 NI 块条件。最后的式 (26) 使用真实 alpha 点占数，不能移用于只给出线性子空间和交替型的抽象部分 packing。

## 三截面的附加后果

仍固定同一个真实二共同原像截面 \(W\)。[二共同块对偶平衡](alpha-twenty-eight-two-block-balance.md)已证明：重排三个包含 \(W\) 的超平面 \(H_1,H_2,H_3\) 后，两个额外内部过根块的 NI 数分别为二、一、一。原下界为 \(z_1\ge4\)、\(z_2,z_3\ge5\)。对后两个截面应用式 (28)，得到

\[
\boxed{z_1\ge4,\qquad z_2\ge6,\qquad z_3\ge6.}
\tag{29}
\]

令 \(f_i\) 为完整 ISO 星点数，\(\tau_i\) 为 NI 块度四的焦点数，\(a_i,b_i\) 为 ISO、NI 块数。当前饱和焦点集具有三维五点界；两个共同块各有五个焦点并交于非焦点。已冻结的[五焦点双块引理](five-focal-isotropic-block.md)及上述二共同块稿因此给出

\[
\tau_i=0,\qquad f_i\le5,
\qquad b_i=32-2f_i+2\tau_i+z_i,
\qquad a_i=45-b_i.
\tag{30}
\]

代入式 (29)，得到加强的块数必要界

\[
\boxed{
\begin{aligned}
&b_1\ge26,\qquad a_1\le19,\\
&b_2,b_3\ge28,\qquad a_2,a_3\le17.
\end{aligned}}
\tag{31}
\]

这些下界仍未形成对整个二共同原像入口的矛盾。

## 结论范围

本文从已证的五块边界出发，在 \(z=5\) 反设下依次得到三个已定块的辛基、六个差额向量、未知两块的平方关联计数、六向量三点分配及两根形态。最后利用 \(R_1,R_2\) 各五个真实 alpha 点，将两个非焦点同时迫入 ISO 块 \(F\)，由其非正交性完成当前五块分支的排除。

不能把这个结论写成一般五块逐点对偶平衡族不存在。抽象五块部分 packing 的存在与本文结论相容，因为它不自动具备两个实际共同块各五个 alpha 点、完整焦点星及饱和性等前提。式 (24)–(27) 的实际 alpha 桥是本稿排除的必要组成部分。

本文把当前单额外内部 NI 截面的下界提高为六，并给出式 (29)、(31) 的三截面必要界；它没有排除所有更大的 \(z\)，没有排除二共同原像入口或二十八 alpha 点设计，也没有判定完整二元 \(q\)-Fano plane 的存在性。
