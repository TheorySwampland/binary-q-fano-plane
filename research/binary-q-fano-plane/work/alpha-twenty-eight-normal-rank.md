# 二十八点集的最小法向秩与二十二饱和超平面界

**七维二元空间中，任意二十八个互异非零点若每个超平面至多含十六点，则全部十六点超平面的法向至少张成六维空间，十六点超平面至少有二十二个，五维十点截面至少有四十四个。** 全部五维十点截面的共同交恰为点和 \(\sum_{x\in X}x\) 所张成的空间，因而维数至多一。若这些点又是实际完整二元 \(q\)-Fano plane 的全部 alpha 点，则全局 non-beta 十点截面至少有八个。

证明先建立不要求 projective 的二十七长偶性引理，再排除最小法向张成五维的可能。二十元和二十一元法向集合分别由平移交数迫使张成五维，因而都被排除。一个二十元纯加法反例说明，码的重量条件在这里不可省略。

完整消息证明及点和精确化增量已由作者、主线与参与纯手核对者逐桥检查通过。本稿全部四十五个编号式及推导均已通过作者、主线与指定唯一非作者的实际全文逐式纯手复核；指定唯一非作者以原全文及同一人的完整增量审查覆盖终稿，正文冻结。本文只新增此证明记录，不执行数学程序、枚举、求解器或网络检索，不读取旧 native 记录，也不修改上游来源或规范摘要。

## 一般点集与冻结输入

设

\[
V=\mathbb F_2^7,\qquad
X\subseteq V\setminus\{0\},\qquad |X|=28,
\qquad |X\cap H|\le16
\tag{1}
\]

对所有六维超平面 \(H\le V\) 成立。定义

\[
\begin{aligned}
\mathcal H_{16}&=\{H\le V:\dim H=6,\ |X\cap H|=16\},
&h&=|\mathcal H_{16}|,\\
\mathcal W_{10}&=\{W\le V:\dim W=5,\ |X\cap W|=10\},
&N&=|\mathcal W_{10}|,\\
\Lambda&=\{\lambda\in V^*\setminus\{0\}:
\ker\lambda\in\mathcal H_{16}\},
&L&=\langle\Lambda\rangle.
\end{aligned}
\tag{2}
\]

[小法向集合排除](alpha-twenty-eight-small-normal-exclusion.md)已在式 (1) 的一般点集前提下证明 \(h\ge20\)。[非 beta 十点截面来源](alpha-twenty-eight-nonbeta-ten-section.md#至少十四个饱和超平面)还给出：每个 \(W\in\mathcal W_{10}\) 的三个包含超平面都饱和，每个饱和超平面至少含六个这样的 \(W\)。固定一个 \(\lambda\in\Lambda\)，这些 \(W\) 给出至少六个互不相交的无序对 \(\{\mu,\lambda+\mu\}\subseteq\Lambda\)。因此，置 \(A=\Lambda\cup\{0\}\) 后，上游输入为

\[
\boxed{
h\ge20,\qquad
3N=\sum_{H\in\mathcal H_{16}}\nu_H\ge6h,\qquad
|A\cap(A+a)|\ge14\quad(a\in A),
}
\tag{3}
\]

其中 \(\nu_H=|\{W\in\mathcal W_{10}:W\subset H\}|\)。零平移的交数为 \(|A|=h+1\ge21\)，也满足最后一个界。

因为 \(28>16\)，点集 \(X\) 张成 \(V\)。评价映射因而单射，给出 projective 二元七维码

\[
c_\lambda=(\lambda(x))_{x\in X},
\qquad
\operatorname{wt}(c_\lambda)
=28-|X\cap\ker\lambda|\ge12
\quad(\lambda\ne0).
\tag{4}
\]

\(\Lambda\) 正是其全部重量十二字的法向。下文涉及点和、列或限制泛函时，均使用这个评价实现。

## 残余码与二十七长偶性

先重述一个不要求 projective 的残余事实。设二元线性码 \(D\) 参数为 \([n,k,d]\)，有一个非零字 \(c\) 重 \(w<2d\)。删去它的支持后，得到

\[
\operatorname{Res}_c(D)
\text{ 的参数为 }
[n-w,k-1,d'\ge d-\lfloor w/2\rfloor].
\tag{5}
\]

残余映射的核恰为 \(\langle c\rangle\)：若另有非零核字 \(y\ne c\)，则 \(y,y+c\) 都支持在 \(c\) 的支持中，两者重量之和为 \(w<2d\)，矛盾。对非零残余字的任意提升 \(y\)，两个提升 \(y,y+c\) 均非零，且重量和为 \(w+2\operatorname{wt}(\operatorname{Res}_c(y))\ge2d\)，给出距离界。

特别地，对一个最小字应用式 (5)，残余距离至少为原距离的一半向上取整。对维数归纳，从一维码的长度至少为最小距离出发，得到

\[
n\ge
d+\left\lceil\frac d2\right\rceil+
\left\lceil\frac d{2^2}\right\rceil+\cdots+
\left\lceil\frac d{2^{k-1}}\right\rceil.
\tag{6}
\]

这是这里所需 Griesmer 界的短证明。嵌套向上取整满足 \(\lceil\lceil d/2\rceil/2^i\rceil=\lceil d/2^{i+1}\rceil\)，所以归纳中的距离下界准确给出式 (6)。

现在证明

\[
\boxed{
\text{任意二元线性 }[27,7,d\ge12]\text{ 码都是偶码}.
}
\tag{7}
\]

设该码为 \(D\)。若其距离至少十三，式 (6) 给出长度至少 \(13+7+4+2+1+1+1=29\)，矛盾。因此最小距离恰为十二。

任取一个最小字 \(c\)。它的残余参数为 \([15,6,d'\ge6]\)。[十六长最小字计数来源的十五长偶性引理](sixteen-point-minimum-word-count.md#十五长六维距离六码必偶)证明，任意这样的十五长码都是偶码，不要求零列消失或列互异。该残余距离也恰为六：若至少七，式 (6) 会要求长度至少 \(7+4+2+1+1+1=16\)。

取一个重量六残余字，并选提升 \(y\)。若 \(y\) 在 \(c\) 的十二位支持内重 \(b\)，原码距离十二要求 \(6+b\ge12\) 与 \(6+(12-b)\ge12\)，故 \(b=6\)。于是

\[
\operatorname{wt}(c)
=\operatorname{wt}(y)
=\operatorname{wt}(c+y)=12,
\qquad c,y\text{ 线性无关}.
\tag{8}
\]

记原码的总奇偶泛函为 \(P\)，并对每个 \(u\in D\) 定义 \(B_u(v)=u\cdot v\)，这里是码坐标上的二元点积。对任意最小字 \(u\)，残余码为偶码，等价于

\[
0=\sum_{i\notin\operatorname{supp}(u)}v_i
=P(v)+B_u(v)
\quad(v\in D),
\qquad
P=B_u.
\tag{9}
\]

式 (8) 的三个最小字都适用式 (9)。点积对第一变量线性，故

\[
P=B_{c+y}=B_c+B_y=P+P=0.
\tag{10}
\]

这证明式 (7)，没有假设二十七长码本身 projective。

## 最小法向不能只张成五维

由 \(h\ge20\)，容量已经排除 \(\dim L\le4\)，因为四维空间只有十五个非零向量。反设

\[
\dim L=5,\qquad
K=\operatorname{ann}(L)\le V,\quad \dim K=2,
\qquad
Z=X\cap K,\quad z=|Z|\le3.
\tag{11}
\]

自然投影 \(\pi:V\to L^*\) 的核为 \(K\)。投影零列恰为 \(Z\)；原点集互异且非零，保证每个非零投影纤维至多有四点，零投影纤维至多有三个非零点。下文不假设限制到 \(L\) 后的列仍然互异。

全部生成元 \(\lambda\in\Lambda\) 的码字重十二，故限制到 \(L\) 的码为偶码。又 \(\Lambda\) 已经包含全部重量十二法向，所以

\[
\begin{cases}
\operatorname{wt}(c_\ell)=12,&\ell\in\Lambda,\\
\operatorname{wt}(c_\ell)\ge14,&
\ell\in L\setminus(\Lambda\cup\{0\}),\\
\operatorname{wt}(c_a)\ge13,&a\in V^*\setminus L.
\end{cases}
\tag{12}
\]

任意非零 \(\alpha\in K^*\) 的延拓 \(a\in V^*\) 给出外部陪集 \(a+L\)。在这个三十二字陪集中，\(Z\) 上的取值固定，其余每个投影非零坐标恰取一十六次。因此

\[
\frac1{32}\sum_{\ell\in L}\operatorname{wt}(c_{a+\ell})
=\frac{28-z}{2}+\operatorname{wt}(\alpha|_Z).
\tag{13}
\]

再记点和为 \(p\)。所有 \(L\) 中的字都偶，因而

\[
p:=\sum_{x\in X}x\in K,
\qquad
\operatorname{wt}(c_a)\equiv a(p)\pmod2.
\tag{14}
\]

每个外部陪集的奇偶性遂固定，并由 \(\alpha(p)\) 决定。

### 零投影纤维必须为空

若 \(x\in Z\)，所有重量十二字在坐标 \(x\) 上都取零；其余非零字至少重十三。故删去这一坐标仍得到 \([27,7,d\ge12]\) 码。维数不降，因为原码没有重量一字。

由式 (7)，删后码为偶码。因此对每个 \(a\in V^*\)，有 \(a(p)+a(x)=0\)，自然对偶配对的非退化性给出

\[
\boxed{p=x\qquad(x\in Z).}
\tag{15}
\]

\(Z\) 中的点互异，式 (15) 迫使 \(z\le1\)。

若 \(z=1\)，设 \(Z=\{x\}\)，则 \(p=x\ne0\)。因为 \(K\) 二维，可取一个非零 \(\alpha\in K^*\) 使 \(\alpha(x)=0\)。它的外部陪集由式 (14) 全偶，再由式 (12) 每字至少重十四；但式 (13) 给出

\[
\frac1{32}\sum_{\ell\in L}\operatorname{wt}(c_{a+\ell})
=\frac{27}{2}<14,
\tag{16}
\]

矛盾。所以只能有 \(z=0\)。

### 一个外部陪集恒重十四

无论 \(p\) 为零还是 \(K\) 中的非零点，都存在非零 \(\alpha\in K^*\) 使 \(\alpha(p)=0\)。选其延拓 \(a\)。此时 \(a+L\) 全偶，每字至少重十四；而 \(z=0\) 时式 (13) 的均值正好为十四。因此

\[
\boxed{
\operatorname{wt}(c_{a+\ell})=14
\qquad(\ell\in L).
}
\tag{17}
\]

特别是 \(c_a\) 本身恰有十四个零和十四个一。按 \(c_a\) 的坐标取值，把原码坐标分成这两个十四位部分。对 \(\ell\in L\)，记它在零部分的重量为 \(u_\ell\)，在一部分的重量为 \(v_\ell\)。式 (17) 给出

\[
14=\operatorname{wt}(c_{a+\ell})
=u_\ell+(14-v_\ell),
\qquad
u_\ell=v_\ell.
\tag{18}
\]

将 \(c_\ell\) 限制到其中任一半，所得码记为 \(D\)。若这一半为零，式 (18) 使另一半也为零；原评价映射单射，故 \(\ell=0\)。因此

\[
\boxed{
\dim D=5,\qquad d(D)\ge6,\qquad A_6(D)=h.
}
\tag{19}
\]

全部 \(D\) 的重量六字仍由 \(\Lambda\) 参数化并张成 \(D\)，所以 \(D\) 是偶码。由于 \(z=0\)，每个原坐标在 \(L\) 上都是非零泛函；这两个半码均有十四个非零列，允许重复。因此

\[
\sum_{d\in D}\operatorname{wt}(d)=14\cdot16=224.
\tag{20}
\]

### 十四长半码的重量矛盾

\(D\) 的非零重量只可能为六、八、十、十二、十四。若含重量十四的全一字，取补会把 \(h\ge20\) 个重量六字单射到同样多的重量八字；再计全一字，非零字数会至少为 \(2h+1>31\)，矛盾。

两个不同重量十二字在长度十四中的距离至多四，也不可能。因此令 \(c=A_{12}(D)\)，就有

\[
A_{14}(D)=0,\qquad 0\le c\le1.
\tag{21}
\]

非零字总数及式 (20) 给出

\[
\begin{aligned}
h+A_8(D)+A_{10}(D)+c&=31,\\
6h+8A_8(D)+10A_{10}(D)+12c&=224.
\end{aligned}
\]

解得

\[
A_{10}(D)=h-12-2c,\qquad
A_8(D)=43-2h+c.
\tag{22}
\]

结合 \(h\ge20\) 与 \(c\le1\)，得到

\[
\boxed{A_{10}(D)\ge6,\qquad A_8(D)\le4.}
\tag{23}
\]

选一个重量十字 \(w\in D\)。因 \(10<2d(D)\)，式 (5) 给出长度四、维数四的残余码，所以残余恰为整个 \(\mathbb F_2^4\)。

其中有六个重量二字。每个这样的残余字有两个提升 \(d,d+w\)，均为偶字且重量至少六，而它们的重量和为 \(10+2\cdot2=14\)。故

\[
\{\operatorname{wt}(d),\operatorname{wt}(d+w)\}=\{6,8\}.
\tag{24}
\]

六个不同残余字给出六个不同重量八字，所以 \(A_8(D)\ge6\)，与式 (23) 矛盾。

这排除了 \(\dim L=5\)。结合低维容量界，证明

\[
\boxed{\dim\langle\Lambda\rangle\ge6.}
\tag{25}
\]

这里使用的是已经成立的一般界 \(h\ge20\)，并未假定 \(h\) 恰等于二十。

## 点和与全部十点截面的共同交

仍记 \(p=\sum_{x\in X}x\)。每个最小字重十二，因而全部最小法向都湮灭 \(p\)。定义

\[
p^\perp:=\{\lambda\in V^*:\lambda(p)=0\},
\qquad L\subseteq p^\perp.
\]

若 \(p\ne0\)，右边恰为六维空间，式 (25) 立即迫使 \(L=p^\perp\)。以下证明 \(p=0\) 时 \(L\) 必为整个七维空间。

反设 \(p=0\) 而 \(\dim L=6\)。此时 \(K=\operatorname{ann}(L)=\langle q\rangle\)，其中 \(q\ne0\)。若 \(q\in X\)，所有最小字在坐标 \(q\) 上都为零，删去它仍得到七维、距离至少十二的二十七长码。式 (7) 的偶性与式 (15) 的同一删点奇偶计算会给出 \(p=q\)，矛盾。故 \(q\notin X\)，限制到 \(L\) 的全部二十八列都非零。

\(L\) 在 \(V^*\) 中恰有一个外部陪集。因为 \(p=0\)，全码都是偶码；该陪集没有最小字，每字至少重十四。它的六十四个字在每个非零列上恰取一三十二次，所以平均重十四，因而全部恰重十四。

按这个陪集的任意一个代表字，把二十八位分成十四个零位与十四个一位。式 (18) 的同一计算说明，任意 \(c_\ell\)、\(\ell\in L\)，在两个部分的重量相同。故每个部分上的限制都单射，并给出一个 \([14,6,d\ge6]\) 码。\(\Lambda\ne\varnothing\) 保证其中有重量六字；对它应用式 (5)，得到 \([8,5,d\ge3]\) 残余码。

但距离至少三使三十二个码字的半径一 Hamming 球两两不交，而

\[
2^5(1+8)=288>2^8=256,
\]

矛盾。因此 \(p=0\) 时 \(\dim L=7\)，也有 \(L=p^\perp=V^*\)。这一步没有要求两个十四长半码为偶码或 projective。

[十点截面覆盖来源的对偶表述](alpha-twenty-eight-ten-section-cover.md#全体截面共同交的对偶表述)在同一一般点集前提下证明

\[
\bigcup_{W\in\mathcal W_{10}}\operatorname{ann}(W)
=\Lambda\cup\{0\},
\qquad
\bigcap_{W\in\mathcal W_{10}}W=\operatorname{ann}(L).
\]

第一式来自每个 \(W\) 的三个包含超平面全部饱和，以及每个饱和超平面包含某个十点 \(W\)。取共同零空间便得到第二式。结合刚证明的 \(L=p^\perp\)，得到精确关系

\[
\boxed{
L=p^\perp,\qquad
\bigcap_{W\in\mathcal W_{10}}W
=\operatorname{ann}(L)=\langle p\rangle,
\qquad p=\sum_{x\in X}x.
}
\tag{26}
\]

若 \(p=0\)，共同交为零空间且 \(\dim L=7\)；若 \(p\ne0\)，共同交为一维空间且 \(\dim L=6\)。这里是自然对偶配对的湮灭子，没有另选辛形式。本文不判定 \(p\ne0\) 时它是否属于 \(X\)，也不为它指定 beta 中心、焦点或实际块身份。

## 平移交数的两个下界

以下回到集合 \(A=\Lambda\cup\{0\}\)，暂时只使用式 (3) 的平移交数条件。设 \(n=|A|\)，并记

\[
C=A+A,\qquad
T_x=A\cap(A+x),\qquad
I(x)=|T_x|,\qquad
\delta(x)=|A\mathbin{\triangle}(A+x)|=2(n-I(x)).
\tag{27}
\]

对任意 \(x=a+b\in C\)，其中 \(a,b\in A\)，对称差的三角不等式与平移不变性给出 \(\delta(x)\le\delta(a)+\delta(b)\le4(n-14)\)。因此

\[
\boxed{I(x)\ge28-n\qquad(x\in C).}
\tag{28}
\]

若 \(x\ne0\)，平移 \(t\mapsto t+x\) 在 \(T_x\) 上是无不动点对合，故

\[
\boxed{I(x)\text{ 为偶数}\qquad(x\ne0).}
\tag{29}
\]

对 \(x\in C\setminus A\)，还可多保留一个交点。写 \(x=a+b\)、\(a,b\in A\)，则 \(a,b\) 非零且不同。两个集合

\[
S_1=A\cap(A+a),\qquad
S_2=(A+a)\cap(A+x)
\]

都包含于 \(A+a\)，大小分别为 \(I(a)\) 与 \(I(b)\)，均至少十四。因此 \(|S_1\cap S_2|\ge28-n\)，且它包含于 \(T_x\)。

此外 \(b\in T_x\)，因为 \(b+x=a\in A\)；但 \(b\notin A+a\)，否则 \(x=b+a\in A\)。所以这个 \(b\) 没有计入 \(S_1\cap S_2\)，给出

\[
\boxed{I(x)\ge29-n\qquad(x\in C\setminus A).}
\tag{30}
\]

这些推导不预先假定 \(C\) 为子空间。一般的有序对计数始终给出

\[
\boxed{
I(0)=n,\qquad
\sum_{x\in C}I(x)=n^2.
}
\tag{31}
\]

因为 \(I(x)\) 恰数满足 \(u+v=x\) 的有序对 \((u,v)\in A^2\)。

## 二十个最小法向的排除

假设 \(h=20\)，于是 \(n=21\)。式 (28)、(29) 使每个非零 \(x\in C\) 的交数至少八；零平移的交数二十一也满足此界。对任意 \(a\in A\)、\(x\in C\)，有

\[
|T_a|+|T_x|\ge14+8>21=|A|.
\tag{32}
\]

两者都是 \(A\) 的子集，故存在共同点 \(t\)。于是 \(t+a,t+x\in A\)，从而 \(a+x\in A+A=C\)。因此 \(C\) 对每个 \(a\in A\) 的平移不变，也对它们张成的空间平移不变。

\(0\in C\) 给出 \(\langle A\rangle\subseteq C\)；反向包含由 \(C=A+A\) 直接成立。因此

\[
C=\langle A\rangle=\langle\Lambda\rangle.
\tag{33}
\]

记 \(m=|C|\)，它为二的幂且至少为二十一。若 \(m\ge64\)，按零平移、\(A\setminus\{0\}\) 和 \(C\setminus A\) 三层计数，式 (31) 给出

\[
441
\ge21+20\cdot14+(m-21)\cdot8
\ge645,
\tag{34}
\]

矛盾。所以 \(m=32\)，也就是 \(\dim L=5\)，与式 (25) 冲突。\(h=20\) 被排除。

## 二十一个最小法向的排除

假设 \(h=21\)，于是 \(n=22\)。式 (30)、(29) 给出

\[
I(x)\ge8\quad(x\in C\setminus A),
\qquad I(a)\ge14\quad(a\in A).
\tag{35}
\]

这里 \(14+8=22\)，不能仅凭两个子集的大小断言它们必相交。下面分析可能不相交时唯一的例外平移。

若某个 \(a\in A\)、\(x\in C\) 满足 \(a+x\notin C\)，则 \(a\ne0\)，且 \(x\notin A\)，否则 \(a+x\in A+A=C\)。两集合 \(T_a,T_x\) 必不相交：若共享 \(t\)，就有 \(t+a,t+x\in A\)，仍会推出 \(a+x\in C\)。

结合式 (35)，它们只能准确分割 \(A\)，并且

\[
A=T_a\mathbin{\dot\cup}T_x,\qquad
|T_a|=14,\qquad |T_x|=8.
\tag{36}
\]

\(T_a\) 按平移 \(a\) 分成七对，每对元素和为 \(a\)；\(T_x\) 按平移 \(x\) 分成四对，每对元素和为 \(x\)。在特征二下，

\[
\sum_{t\in T_a}t=7a=a,\qquad
\sum_{t\in T_x}t=4x=0,\qquad
s:=\sum_{t\in A}t=a.
\tag{37}
\]

因此，可能使 \(C+a\not\subseteq C\) 的 \(a\in A\) 只有唯一候选 \(s\)。置

\[
L_0=\langle A\setminus\{s\}\rangle.
\]

\(C\) 对 \(A\setminus\{s\}\) 的每个平移不变，因而对整个 \(L_0\) 平移不变。若 \(s\notin A\)，或者 \(s\in L_0\)，都有 \(L_0=\langle A\rangle\)；再用 \(0\in C\subseteq\langle A\rangle\)，立即得到 \(C=\langle A\rangle\)。

剩下的情形是 \(s\in A\setminus L_0\)。此时 \(A\subseteq L_0\cup\{s\}\)，因此 \(C=A+A\subseteq L_0\cup(s+L_0)\)。另一方面 \(0,s\in C\)，且 \(C\) 对 \(L_0\) 平移不变，迫使这两个陪集都包含于 \(C\)。所以仍有

\[
C=L_0\cup(s+L_0)=\langle A\rangle
=\langle\Lambda\rangle.
\tag{38}
\]

所有情形都证明 \(C\) 是子空间。其大小 \(m\) 为二的幂且至少二十二。若 \(m\ge64\)，式 (31)、(35) 给出

\[
484
\ge22+21\cdot14+(m-22)\cdot8
\ge652,
\tag{39}
\]

矛盾。因此 \(m=32\)，再一次得到 \(\dim L=5\)，与式 (25) 冲突。\(h=21\) 也被排除。

## 二十元纯加法反例

前两节排除的是点集评价码的最小法向集合。仅有每个元素至少六个闭合无序对的纯加法条件，确实允许二十元集合；下面给出自含构造。

在 \(U=\mathbb F_2^4\) 上取

\[
q(x_1,x_2,x_3,x_4)
=x_1x_2+x_3+x_3x_4+x_4.
\tag{40}
\]

前两变量的项在四种输入上分别取零三次、一一次；后两变量的项分别取零一次、一三次。因此 \(q=1\) 恰有十点，且 \(\sum_{x\in U}(-1)^{q(x)}=(3-1)(1-3)=-4\)。

其极化 \(B(a,x)=q(a+x)+q(a)+q(x)\) 等于 \(a_1x_2+a_2x_1+a_3x_4+a_4x_3\)，为非退化双线性型。若 \(q(a)=1\)，则 \(a\ne0\)，字符 \((-1)^{B(a,x)}\) 在 \(U\) 上的总和为零；配方恒等式还给出

\[
\sum_{x\in U}(-1)^{q(x)+B(a,x)}
=(-1)^{q(a)}\sum_{x\in U}(-1)^{q(x)}=4.
\]

故

\[
\sum_{q(x)=1}(-1)^{B(a,x)}=-2.
\tag{41}
\]

十个 \(q=1\) 点中，遂恰有六个满足 \(B(a,x)=1\)。对这些点，\(q(x+a)=q(x)+q(a)+B(a,x)=B(a,x)\)，所以

\[
|\{q=1\}\cap(\{q=1\}+a)|=6
\qquad(q(a)=1).
\tag{42}
\]

现在取五维空间 \(\mathbb F_2\oplus U\)，并令

\[
\Gamma=\{(\rho,x):\rho\in\mathbb F_2,\ q(x)=1\}.
\]

\(\Gamma\) 有二十个非零元素。对任意 \(\gamma=(\sigma,a)\in\Gamma\)，第一坐标自由使式 (42) 的交数加倍，得到

\[
\boxed{
|\Gamma|=20,\qquad
|\Gamma\cap(\Gamma+\gamma)|=12.
}
\tag{43}
\]

这十二个元素按平移 \(\gamma\) 分为六个互不相交的无序对。对每个 \(\gamma\in\Gamma\)，\(\Gamma\cup\{0\}\) 的平移交数因而恰为十四。该构造只实现纯加法条件；本文的秩定理证明它不能作为满足式 (1) 的评价码的全部最小法向集合。

## 数量界与实际设计范围

上游 \(h\ge20\) 加上本稿对 \(h=20,21\) 的排除，给出

\[
\boxed{
h\ge22,\qquad
N\ge2h\ge44.
}
\tag{44}
\]

式 (25)、(26)、(44) 都只使用一般点集条件 (1)。本文不判定二十二、四十四是否能够达到，也不分类更大的最小法向集合。

若进一步假设 \(X\) 是实际完整二元 \(q\)-Fano plane 的全部二十八个 alpha 点，[已冻结的实际饱和截面计数](alpha-twenty-eight-nonbeta-ten-section.md#每个饱和超平面含非-beta-十点截面)证明每个饱和超平面中 beta 十点截面至多五个，non-beta 十点截面至少一个。令其 non-beta 数量为 \(\eta_H\)，全局数量为 \(N_{\mathrm{nb}}\)。每个这样的五维截面恰位于三个饱和超平面中，所以

\[
3N_{\mathrm{nb}}
=\sum_{H\in\mathcal H_{16}}\eta_H
\ge h\ge22,
\qquad
\boxed{
N_{\mathrm{nb}}\ge\left\lceil\frac h3\right\rceil\ge8.
}
\tag{45}
\]

最后这个结论沿用前源的实际设计、相容交替型与完整各向同性星假设；一般点集本身不具有 beta 或 non-beta 标记。本文不构造或排除所有二十八 alpha 点设计，也不构造或排除完整二元 \(q\)-Fano plane。

本稿作者、主线与指定唯一非作者的实际全文逐式纯手复核均已完成并通过；指定唯一非作者以原全文及同一人的完整增量审查覆盖最终全部数学正文。本次仅更新首尾审查状态，证明正文保持复核通过时的内容。本文只新增本稿，上游证明及其各自批次的规范摘要保持原状。
