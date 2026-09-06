# 二十八点集的小法向集合排除

**七维二元空间中，任意二十八个互异非零点若每个超平面至多含十六点，则至少有二十个超平面恰含十六点，至少有四十个五维空间恰含十点。** 若这些点又是实际完整二元 \(q\)-Fano plane 的全部 alpha 点，则全局至少有七个 non-beta 十点五维截面。

证明先处理一般二元向量集合：每个元素若至少可写成集合内六个不同无序对的和，则十五元集合必须是四维子空间的全部非零向量，十六、十七、十八、十九元集合均不存在。十五元形态再由评价码的权重和整除性排除。本文不判断二十或四十是否可达到，也不排除或实现二十八 alpha 点设计。

**审查状态。** 完整消息证明已由作者与主线逐桥纯手核对通过。本稿全部三十二个编号式及推导的作者、主线与指定唯一非作者实际全文逐式纯手复核均已完成并通过；指定唯一非作者以原全文及同一人的完整增量审查覆盖终稿。本次只新增这份证明记录，没有执行数学程序、枚举、求解器或网络检索，没有读取旧 native 记录，也没有修改上游来源或规范摘要。

## 一般点集与上游输入

设

\[
V=\mathbb F_2^7,\qquad
X\subseteq V\setminus\{0\},\qquad
|X|=28,
\qquad |X\cap H|\le16
\tag{1}
\]

对每个六维超平面 \(H\le V\) 成立。定义

\[
\begin{aligned}
\mathcal H_{16}&=\{H\le V:\dim H=6,\ |X\cap H|=16\},
&h&=|\mathcal H_{16}|,\\
\mathcal W_{10}&=\{W\le V:\dim W=5,\ |X\cap W|=10\},
&N&=|\mathcal W_{10}|.
\end{aligned}
\tag{2}
\]

作者已实际阅读全文[二十八 alpha 点必有非 beta 十点截面](alpha-twenty-eight-nonbeta-ten-section.md)与[十四饱和超平面排除](alpha-twenty-eight-fourteen-hyperplane-exclusion.md)，并核对本稿所用的假设与结论。前者证明每个十点五维截面的三个包含超平面都饱和，每个饱和超平面至少含六个这样的截面；后者已在一般点集条件 (1) 下排除 \(h=14\)。若以 \(\nu_H\) 计 \(H\) 内十点五维截面的数量，这些输入为

\[
\nu_H\ge6\quad(H\in\mathcal H_{16}),
\qquad
3N=\sum_{H\in\mathcal H_{16}}\nu_H\ge6h,
\qquad h\ge15.
\tag{3}
\]

因为 \(28>16\)，\(X\) 不可能包含于任何超平面，故张成 \(V\)。对 \(\lambda\in V^*\)，定义评价字

\[
c_\lambda=(\lambda(x))_{x\in X},
\qquad
\operatorname{wt}(c_\lambda)
=28-|X\cap\ker\lambda|\ge12
\quad(\lambda\ne0).
\tag{4}
\]

评价映射单射，其像为 projective 二元 \([28,7,d\ge12]\) 码。令全部重量十二字的法向集合为

\[
\Lambda=\{\lambda\in V^*\setminus\{0\}:
\operatorname{wt}(c_\lambda)=12\},
\qquad
|\Lambda|=h,
\qquad
A=\Lambda\cup\{0\},\quad n=|A|=h+1.
\tag{5}
\]

固定 \(\lambda\in\Lambda\)。每个 \(W\in\mathcal W_{10}\)、\(W\subset\ker\lambda\)，都给出一个无序对 \(\{\mu,\lambda+\mu\}\subseteq\Lambda\setminus\{\lambda\}\)：它们是 \(W\) 上方另外两个饱和超平面的法向。不同 \(W\) 给出的两元组不相交，否则两个 \(W\) 同为两个固定超平面的交。由式 (3)，这样的对至少有六个。

更一般地，设 \(\Lambda\) 是任何不含零的二元向量集合，且每个元素都至少是集合内六个不同无序对的和。记

\[
p_\lambda
=\bigl|\{\{\mu,\lambda+\mu\}:
\mu\in\Lambda,\ \lambda+\mu\in\Lambda\}\bigr|
\quad(\lambda\in\Lambda).
\tag{6}
\]

这里数的是不同的无序对。每对的两个元素互异，也都不同于 \(\lambda\)。除 \(0,\lambda\) 外，\(A\cap(A+\lambda)\) 中的元素恰好由这些对组成，因此

\[
|A\cap(A+\lambda)|=2+2p_\lambda\ge14
\quad(\lambda\in\Lambda).
\tag{7}
\]

以下集合推理只使用 \(p_\lambda\ge6\)，暂不使用任何码字重量。

## 高平移交数引理

设 \(A\) 是任意二元向量空间中含零的有限集合，\(16\le n=|A|\le19\)，且每个 \(a\in A\) 满足 \(|A\cap(A+a)|\ge14\)。置

\[
C=A+A,\qquad
I(x)=|A\cap(A+x)|,
\qquad
\delta(x)=|A\mathbin{\triangle}(A+x)|=2(n-I(x)).
\tag{8}
\]

由于 \(0\in A\)，有 \(A\subseteq C\)。任取 \(x\in C\)，写成 \(x=a+b\)、\(a,b\in A\)。对称差的三角不等式及平移不变性给出

\[
\begin{aligned}
\delta(x)
&\le |A\mathbin{\triangle}(A+a)|
+|(A+a)\mathbin{\triangle}(A+a+b)|\\
&=\delta(a)+\delta(b)\le4(n-14).
\end{aligned}
\tag{9}
\]

代回式 (8)，得到对整个和集有效的下界

\[
\boxed{I(x)\ge28-n\qquad(x\in C).}
\tag{10}
\]

另有一个只使用特征二的奇偶性事实。若 \(x\ne0\)，则平移 \(t\mapsto t+x\) 在 \(A\cap(A+x)\) 上是无不动点的对合，故

\[
\boxed{I(x)\text{ 为偶数}\qquad(x\ne0).}
\tag{11}
\]

当 \(16\le n\le18\) 时，式 (10) 给出 \(I(x)\ge28-n>n/2\)。当 \(n=19\) 时，非零 \(x\) 的下界九由式 (11) 提升为十；零平移的交数十九也至少为十。因此四种大小均满足 \(I(x)>n/2\) 对所有 \(x\in C\) 成立。

取任意 \(x,y\in C\)。两个集合 \(A\cap(A+x)\)、\(A\cap(A+y)\) 都是 \(A\) 中超过一半大小的子集，故有共同元素 \(t\)。由 \(t+x,t+y\in A\)，得到

\[
x+y=(t+x)+(t+y)\in A+A=C.
\tag{12}
\]

因此 \(C\) 含零且对加法封闭，是二元线性子空间。记其大小为 \(m\)，则

\[
\boxed{m=2^{\dim C},\qquad m\ge n.}
\tag{13}
\]

最后，\(I(x)\) 数的是满足 \(a+b=x\) 的有序对 \((a,b)\in A^2\)。全部有序对的和都在 \(C\) 中，所以

\[
\boxed{\sum_{x\in C}I(x)=n^2,\qquad I(0)=n.}
\tag{14}
\]

为统一记号，取已经证明的非零平移交数下界

\[
q_n=
\begin{cases}
28-n,&16\le n\le18,\\
10,&n=19.
\end{cases}
\qquad I(x)\ge q_n\quad(0\ne x\in C).
\tag{15}
\]

在总和中单独保留零平移，即有

\[
n^2\ge n+(m-1)q_n,
\qquad
\boxed{m\le1+\frac{n(n-1)}{q_n}.}
\tag{16}
\]

式 (8)–(16) 自含地证明了所需的和集结构与计数界，不调用外部加法组合分类。

## 十五元集合及其码权重矛盾

先假设 \(|\Lambda|=15\)，于是 \(n=16\)。式 (13)、(16) 给出

\[
16\le m\le1+\frac{16\cdot15}{12}=21.
\tag{17}
\]

因为 \(m\) 是二的幂，只能有 \(m=16\)。又 \(A\subseteq C\) 且二者大小相同，故 \(A=C\)。记这个四维子空间为 \(L\)，则

\[
\boxed{\Lambda=L\setminus\{0\},\qquad\dim L=4.}
\tag{18}
\]

这是一般十五元集合的完整分类。反过来，四维子空间的全部非零向量确实满足条件：对每个 \(\lambda\ne0\)，另外十四个非零向量恰组成七个和为 \(\lambda\) 的无序对。因此，集合条件本身并不排除十五元形态。

现在回到式 (4)、(5) 的评价码。对每一列 \(x\in X\)，限制 \(\lambda\mapsto\lambda(x)\) 是 \(L\) 上的线性泛函。它若为零，便对十五个非零 \(\lambda\) 的总权重贡献零；若非零，则恰在 \(L\) 的八个元素上取一，而零元素不在其中。因此

\[
\sum_{\lambda\in L\setminus\{0\}}
\operatorname{wt}(c_\lambda)
=8\,\bigl|\{x\in X:\text{存在 }\lambda\in L,
\ \lambda(x)=1\}\bigr|.
\tag{19}
\]

式 (18) 中全部十五个法向都属于 \(\Lambda\)，其评价字重量均为十二。于是左边为

\[
15\cdot12=180\not\equiv0\pmod8,
\tag{20}
\]

与式 (19) 矛盾。这里允许某些列在 \(L\) 上为零，也允许限制后的列重复；不要求四维子码 projective，不预设全码为偶码或含全一码字。故 \(h=15\) 在当前点集问题中不可能。

## 十六元集合不存在

假设 \(|\Lambda|=16\)，于是 \(n=17\)。式 (16) 给出

\[
m\le1+\frac{17\cdot16}{11}
=\frac{283}{11}<32.
\tag{21}
\]

但式 (13) 要求 \(m\ge17\) 且为二的幂，因此 \(m\ge32\)，矛盾。这个排除只用一般集合的配对条件，与评价码无关。

## 十七元集合不存在

假设 \(|\Lambda|=17\)，于是 \(n=18\)。同样由式 (13)、(16)，

\[
m\ge32,
\qquad
m\le1+\frac{18\cdot17}{10}
=\frac{158}{5}<32,
\tag{22}
\]

矛盾。等价地，若只先推出 \(m=32\)，式 (14) 的零平移项也会给出 \(324\ge18+31\cdot10=328\) 的矛盾。单独保留零平移十分关键；把所有三十二项都只估为十会失去这一排除。

## 十八元集合不存在

假设 \(|\Lambda|=18\)，于是 \(n=19\)。此时式 (10) 的原始下界为九；式 (11) 将非零平移的下界提升为十，已经使 \(C\) 成为子空间。式 (13)、(16) 随后给出

\[
32\le m\le1+\frac{19\cdot18}{10}
=\frac{176}{5}<64,
\qquad m=32.
\tag{23}
\]

进一步按零平移、\(A\setminus\{0\}\) 中的十八个平移和 \(C\setminus A\) 中的十三个平移分层计数。第一层的交数为十九；第二层保有题设的交数至少十四；第三层使用已经证明的交数至少十。因此

\[
\begin{aligned}
361=19^2
&=I(0)+\sum_{x\in A\setminus\{0\}}I(x)
+\sum_{x\in C\setminus A}I(x)\\
&\ge19+18\cdot14+13\cdot10=401,
\end{aligned}
\tag{24}
\]

矛盾。这一支同样是一般集合排除；码的最小重量、列结构及实际设计均未参与。

## 十九元集合不存在

假设 \(|\Lambda|=19\)，于是 \(n=20\)。继续定义 \(C=A+A\)、\(T_x=A\cap(A+x)\) 与 \(I(x)=|T_x|\)。式 (7) 仍给出每个非零 \(a\in A\) 的交数至少十四，零平移的交数二十也满足此界。下面为 \(C\setminus A\) 中的平移额外保留一个交点。

\[
\begin{aligned}
x&=a+b\in C\setminus A,\qquad a,b\in A,\\
S_1&=A\cap(A+a),
&S_2&=(A+a)\cap(A+x).
\end{aligned}
\tag{25}
\]

这里 \(a,b\) 非零且不同。\(S_1\) 的大小为 \(I(a)\ge14\)；把 \(S_2\) 平移 \(a\)，得到 \(A\cap(A+b)\)，所以它的大小也至少十四。两者都包含于二十点集合 \(A+a\)，故 \(|S_1\cap S_2|\ge28-n=8\)，并且 \(S_1\cap S_2\subseteq T_x\)。

还有 \(b\in T_x\)，因为 \(b\in A\) 且 \(b+x=a\in A\)。但 \(b\notin A+a\)，否则 \(b+a=x\in A\)，与 \(x\notin A\) 矛盾。因此 \(b\) 是 \(T_x\) 中未计入 \(S_1\cap S_2\) 的额外一点。结合式 (11) 的无不动点对合论证，得到

\[
I(x)\ge29-n=9,
\qquad
\boxed{I(x)\ge10\qquad(x\in C\setminus A).}
\tag{26}
\]

现在证明 \(C\) 仍对加法封闭。取任意 \(x,y\in C\)。若至少一个属于 \(A\)，相应交数至少十四，另一个交数至少十；若二者均在 \(C\setminus A\)，则 \(0\notin T_x\cup T_y\)，两集合都包含于十九点集合 \(A\setminus\{0\}\)。于是两种情形分别满足

\[
\begin{cases}
|T_x|+|T_y|\ge14+10>20=|A|,
&x\in A\text{ 或 }y\in A,\\
|T_x|+|T_y|\ge10+10>19=|A\setminus\{0\}|,
&x,y\in C\setminus A.
\end{cases}
\tag{27}
\]

两种情形均有共同点 \(t\in T_x\cap T_y\)，所以 \(x+y=(t+x)+(t+y)\in C\)。因此 \(C\) 是包含二十点集合 \(A\) 的二元子空间，其大小满足

\[
m=|C|=2^{\dim C}\ge32.
\tag{28}
\]

式 (14) 的有序对计数不依赖于 \(n\le19\)，在这里仍给出 \(\sum_{x\in C}I(x)=400\)。再按零平移、\(A\setminus\{0\}\) 和 \(C\setminus A\) 三层计数，便有

\[
\begin{aligned}
400=20^2
&=I(0)+\sum_{x\in A\setminus\{0\}}I(x)
+\sum_{x\in C\setminus A}I(x)\\
&\ge20+19\cdot14+(m-20)\cdot10\\
&\ge20+19\cdot14+12\cdot10=406,
\end{aligned}
\tag{29}
\]

矛盾。因此十九元集合也不存在。这一支的额外交点、非零平移偶性和三层计数都只使用一般集合条件。

## 一般数量界与实际设计范围

上游式 (3) 已给出 \(h\ge15\)。本稿在一般集合层面排除 \(h=16,17,18,19\)，并在评价码层面排除唯一可能的十五元集合形态。因此，对任意满足式 (1) 的一般点集，

\[
\boxed{h\ge20,\qquad N\ge2h\ge40.}
\tag{30}
\]

若另外假设 \(X\) 是实际完整二元 \(q\)-Fano plane 的全部二十八个 alpha 点，则前源[每个饱和超平面含非 beta 十点截面](alpha-twenty-eight-nonbeta-ten-section.md#每个饱和超平面含非-beta-十点截面)给出进一步输入：每个 \(H\in\mathcal H_{16}\) 内 beta 十点截面至多五个。令 \(\nu_H^\beta\) 计这些 beta 截面，\(\eta_H\) 计 non-beta 十点截面，则

\[
\nu_H^\beta\le5,
\qquad
\eta_H=\nu_H-\nu_H^\beta\ge\nu_H-5\ge1.
\tag{31}
\]

这个输入使用实际饱和截面的相容非退化交替型及完整各向同性星，沿用前源的实际设计假设。它不是一般点集的性质。

以 \(N_{\mathrm{nb}}\) 计全局 non-beta 十点五维截面的数量。每个这样的截面恰在三个饱和超平面中，所以

\[
3N_{\mathrm{nb}}
=\sum_{H\in\mathcal H_{16}}\eta_H
\ge h\ge20,
\qquad
\boxed{N_{\mathrm{nb}}\ge\left\lceil\frac h3\right\rceil\ge7.}
\tag{32}
\]

每个饱和超平面至少含一个 non-beta 十点截面的性质保持前源结论；本稿把其全局数量下界从五提高到七。对一般点集，本文只断言式 (30)，不指定 beta 或 non-beta 性质。

十五元集合的分类和十六至十九元集合的排除只在所述小基数范围内成立。本文不分类二十元或更大的法向集合，不判定式 (30)、(32) 的锐性，也不构造或排除全部二十八 alpha 点设计或完整二元 \(q\)-Fano plane。上游的十四／二十八与十五／三十数量界仍保留在各自已审查来源中，本稿作为独立后续证明记录这些更强结论。
