# 四维焦点截面的允许映射集

本稿研究已经刻画的全部一百四十四个规范完成，沿用 [完成条件](focal-fourspace-completion.md) 与 [局部稳定子](focal-fourspace-isomorphism.md) 的坐标。以下论证只用手推与静读已有公式，没有生成新的映射目录、执行枚举或调用求解器。两个禁图、三次次数及完整平移稳定子均已通过独立逐式手审。

令 \(H=J\oplus A\)，其中

\[
J=\langle r_1,r_2,u,z\rangle,
\qquad A=\langle t_1,t_2\rangle,
\qquad R=\langle r_1,r_2\rangle,
\qquad B_0=R+\langle u\rangle.
\]

把 \(\mathcal X=\operatorname{Hom}(A,J)\) 写成两列 \((a,b)\in J^2\)。原截面的三十二个 type1 块覆盖的图线对应互不相交的三十二个四点集合

\[
f+\operatorname{Hom}(A,\langle p\rangle).
\]

记其并为禁集 \(D\)，允许集为 \(K=\mathcal X\setminus D\)。二者大小均为 \(128\)。以下得到

\[
\boxed{\deg\mathbf 1_K=3,\qquad
\operatorname{Per}(K)
=E:=\langle(r_1,r_2),(r_2,r_1+r_2)\rangle.}
\tag{1}
\]

次数指二元 Boolean 函数的唯一平方自由多项式次数；它在可逆仿射换坐标下不变。\(\operatorname{Per}(K)=\{h:K+h=K\}\) 是完整平移稳定子。因此允许集并非仿射七维空间，也不能在任何仿射坐标中由一个二次 Boolean 指标表示。本稿没有求出完整线性自同构群，也没有排除任意七维扩张。

## 三个等大的纤维

固定 \(t\in\{t_1,t_2,t_1+t_2\}\) 与 \(x\in J\)。满足 \(g(t)=x\) 的映射 \(g:A\to J\) 有十六个，等价于经过外点 \((x,t)\) 的十六条图线。

该外点的五个截面块恰为一个 type2 与四个 type1。每个经过该点的 type1 块含两条这样的图线，四块没有重复线。故禁集在这个纤维内恰有八个映射，允许集也恰有八个：

\[
\#\{(a,b)\in K:a=x\}
=\#\{(a,b)\in K:b=x\}
=\#\{(a,b)\in K:a+b=x\}=8.
\tag{2}
\]

另有一个不依赖次数计算的非仿射证明。若 \(K\) 是仿射七维空间，则其补集 \(D\) 也是平行的仿射七维空间。写相应非零线性形式为 \(\ell(a,b)=\ell_1(a)+\ell_2(b)\)。每个禁四点集合的方向同时含 \((p,0),(0,p)\)，故 \(\ell_1(p)=\ell_2(p)=0\)。type1 的支持点恰为 \(J\setminus R\)，这十二点张成 \(J\)，于是 \(\ell_1=\ell_2=0\)，矛盾。大小为 \(128\) 的集合若包含于真仿射子空间，就必须恰为一个仿射七维空间；所以 \(K,D\) 的仿射包都等于整个 \(\mathcal X\)。

## 强迫部分的两个二次方程

写两列坐标为

\[
a=a_1r_1+a_2r_2+Uu+Zz,
\qquad b=b_1r_1+b_2r_2+Vu+Wz,
\]

并记

\[
x=a_2+b_1,\qquad y=a_1+a_2+b_2.
\tag{3}
\]

令 \(D_0\) 是十六个强迫 type1 块覆盖的六十四条图线。则

\[
\begin{aligned}
q_1&=x+U(1+Z)+V(1+W),\\
q_2&=y+U(1+Z+W)+VZ,
\end{aligned}
\qquad
\boxed{D_0=\{q_1=q_2=0\}.}
\tag{4}
\]

下面直接从规范十三块推导这一充要条件。固定支持点

\[
p=z+\alpha r_1+\beta r_2+\gamma u.
\]

利用禁四点集合内加上 \((p,0),(0,p)\) 的自由度，先把两列的 \(z\) 坐标消为零。焦点超平面条件使它们成为

\[
\widetilde a=\xi r_1+\eta r_2+\beta u,
\qquad
\widetilde b=\sigma r_1+\theta r_2+\alpha u.
\]

在 \(\beta_p/p\) 中避开三个已知 type2 块，分别要求

\[
\eta=1+\beta+\gamma,\qquad
\sigma=1+\alpha+\gamma,\qquad
\theta=\xi+1+\gamma.
\tag{5}
\]

例如，第一式来自 \(\widetilde a-((\beta+\gamma)r_2+\beta u)\notin\langle r_1\rangle\)；第二式同理；第三式来自商方向 \(t_1+t_2\) 上的差不属于 \(\langle r_1+r_2\rangle\)。这三个不等式在二元域上各唯一确定一个坐标。它们给出的两个剩余商块正是三条既定 spread 线的唯一补全。

加回两列的 \(Zp,Wp\) 后，参数满足

\[
\begin{aligned}
U&=\beta+Z\gamma,&
V&=\alpha+W\gamma,\\
a_1&=\xi+Z\alpha,&
a_2&=1+\beta+\gamma+Z\beta,\\
b_1&=1+\alpha+\gamma+W\alpha,&
b_2&=\xi+1+\gamma+W\beta.
\end{aligned}
\]

反向依次恢复

\[
\gamma=a_2+1+(1+Z)U,\qquad
\beta=U+Z\gamma,\qquad
\alpha=V+W\gamma,\qquad
\xi=a_1+Z\alpha.
\]

其余两式恰为 (4)，所以 (4) 既必要又充分。特别地，\(D_0\) 在六坐标 \((U,Z,V,W,x,y)\) 中是一张图

\[
(x,y)=f(U,Z,V,W),\qquad
f=\bigl(U(1+Z)+V(1+W),\ U(1+Z+W)+VZ\bigr).
\tag{6}
\]

## 二维共同平移及另一张图

置

\[
h=(r_1,r_2),\qquad v=(r_2,r_1+r_2),\qquad E=\langle h,v\rangle.
\]

两向量均消去 (3) 的 \(x,y\)，也不改变 \(U,Z,V,W\)。反之这六个线性坐标的共同核恰为 \(E\)。式 (4) 说明 \(D_0\) 对 \(E\) 平移不变。

对 \(p=u+r\in P=B_0\setminus R\)，四个所选 type1 块的禁集合并为一个仿射四维空间。其方向为

\[
W_p=\operatorname{Hom}(A,\langle p\rangle)+E.
\tag{7}
\]

这里使用已经独立手证的局部事实：每条合法边的两个 spread 都属于 \(D_+=\{0,I,T,T^2\}\) 的仿射陪集族，其中 \(T=\left(\begin{smallmatrix}0&1\\1&1\end{smallmatrix}\right)\)。提回原坐标后，\(I,T\) 给出的方向正是 \(h,v\)；边的超平面只改变仿射偏移。故 (7) 与匹配列及二元选项无关。

令 \(D_1\) 是这四个仿射四维空间之并。于是

\[
D=D_0\sqcup D_1,\qquad E\subseteq\operatorname{Per}(K).
\tag{8}
\]

注意 \(v\) 保持禁图线集合，不要求它保持原 type1 块的分组；不能用原截面剪切稳定子的大小代替 \(K\) 的平移稳定子。

以禁用配对标记匹配，写 \(r'=\tau(r)\)。固定 \((Z,W)\) 时，超平面条件给出

\[
r'=Wr_1+Zr_2,\qquad
r=\tau^{-1}(r')=\alpha r_1+\beta r_2.
\]

在这一层，(7) 使 \(D_1\) 也是一张图：

\[
(x,y)=g(U,V,Z,W),\qquad
g=\bigl(e_1+\beta U+\alpha V,\ e_2+(\alpha+\beta)U+\beta V\bigr),
\tag{9}
\]

其中 \(e_1,e_2\) 只依赖 \((Z,W)\)。记 \(c=r+r'=(c_a,c_b)\ne0\)、\(d=f+g\)。由于两个禁集互不相交，\(d\) 对该层的全部 \(U,V\) 都不能为零。其 \(U,V\) 系数矩阵为

\[
\begin{pmatrix}
c_b+1&c_a+1\\
c_a+c_b+1&c_b
\end{pmatrix}.
\]

分别检查三个非零 \(c\)，得到

\[
\begin{array}{c|c|c}
c&\text{偏移条件}&d\\ \hline
(1,0)&e_2=1&(U+e,1)\\
(0,1)&e_1+e_2=1&(V+e,V+e+1)\\
(1,1)&e_1=1&(1,U+V+e)
\end{array}
\tag{10}
\]

每层的 \(e\in\mathbb F_2\) 正是两个合法选项的自然标号；它不预设与目录编号零、一同向。四层的 \(e\) 可以独立选择，所以统一写为任意二变量 Boolean 函数

\[
e(Z,W)=AZW+BZ+CW+D,
\qquad A,B,C,D\in\mathbb F_2.
\tag{11}
\]

在每个四变量底点上，禁集占据 \(\mathbb F_2^2\) 的两个不同点 \(f,g\)，允许集占据其余两个点。因此其指标的精确公式是

\[
\boxed{k:=\mathbf1_K
=d_2(x+f_1)+d_1(y+f_2).}
\tag{12}
\]

这既给出 \(K\) 的六变量描述，也说明商集 \(K/E\) 的大小为 \(32\)。

## 指标恰为三次

先证次数至多三。式 (4) 给出

\[
\mathbf1_{D_0}=(1+q_1)(1+q_2).
\]

其唯一四次项为 \(UVZW\)。另一方面，每个 (7) 的仿射四维空间指标次数至多四，其四次顶项只由方向决定。固定八维基后，仿射四维空间指标的四次顶项是方向的 Plücker 四向量的对偶；补齐方向基后直接展开四个仿射线性方程即可验证这一基本恒等式。

记 \(e_i=(r_i,0)\)、\(f_i=(0,r_i)\)。对 \(p\in u+R\) 求和，四个方向的 Plücker 向量之和为

\[
\begin{aligned}
\sum_{p\in u+R}(p,0)\wedge(0,p)\wedge h\wedge v
&=(e_1\wedge f_2+e_2\wedge f_1)
\wedge(e_1+f_2)\wedge(e_2+f_1+f_2)\\
&=e_1\wedge e_2\wedge f_1\wedge f_2.
\end{aligned}
\]

其对偶也是 \(UVZW\)。故 \(\mathbf1_{D_1}\) 的四次顶项与 \(\mathbf1_{D_0}\) 相消。由禁集不交及 \(k=1+\mathbf1_{D_0}+\mathbf1_{D_1}\)，得到 \(\deg k\le3\)。

再证二次不可能。取 Boolean 差分 \(\Delta_U\Delta_V\)。由 (6)、(10)、(12) 直接展开，选项项全部消失，得到

\[
\Delta_U\Delta_V k=c_a(Z,W)Z+c_b(Z,W)W
=\det(c(r'),r'),\qquad r'=(W,Z).
\tag{13}
\]

若匹配为平移，\(c=d_0\ne0\) 恒定，右端是非零线性形式。若匹配为四循环，其逆映射可写为 \(r=r'+Nr'+d_0\)，其中

\[
Nx=v_0\det(v_0,x),\qquad
v_0\ne0,\qquad d_0\notin\langle v_0\rangle.
\]

因此

\[
\det(c(r'),r')
=\det(v_0,r')^2+\det(d_0,r')
=\det(v_0+d_0,r'),
\]

仍是非零线性形式。二次 Boolean 函数的二次差分必为常数，所以 (13) 证明 \(\deg k\ge3\)。这完成 (1) 的次数结论，未逐个重算一百四十四个指标。

## 平移匹配的完整周期

下面证明 (8) 的包含实为等号。商去 \(E\) 后，六坐标为 \((U,Z,V,W,x,y)\)。若原空间有额外周期，其商必给出这个六变量函数的非零周期。已确定的骨架稳定子在 \(\mathcal X\) 上诱导可逆仿射变换，并在每一种匹配类型上传递。可逆仿射换坐标保持周期空间的维数，因此只需分别规范两种匹配类型。

先取平移匹配 \(c=(1,0)\)。由 (10)、(12)，

\[
k=q_1+(U+e)q_2,
\qquad e=AZW+BZ+CW+D.
\tag{14}
\]

它的三次齐次符号为

\[
k_3
=Z\wedge\bigl[U\wedge V+A W\wedge y
+(A+B+C)U\wedge W+(A+C)V\wedge W\bigr].
\tag{15}
\]

这里用外积表示最高次平方自由符号，避免把重复变量误记为同次数。若 \(s\) 是周期，\(\Delta_s k=0\) 的二次顶项给出 \(\iota_s k_3=0\)，所以周期必须属于此三次符号的根空间。

若 \(A=1\)，方括号在 \((U,V,W,y)\) 四维空间上非退化：其 Pfaffian 为 \(1\)，因为 \(U\wedge V\) 与 \(W\wedge y\) 的系数均为一。故 (15) 的根空间只剩 \(x\) 方向；但 \(\Delta_x k=1\)，它不是周期。因此这一分支没有非零商周期。

若 \(A=0\)，置

\[
U'=U+CW,\qquad V'=V+(B+C)W,\qquad
\delta=U'+BZ+D.
\]

三次符号成为 \(ZU'V'\)，其根空间为 \(\langle x,y,W\rangle\)。在新变量中，完整多项式是

\[
\begin{aligned}
k&=q'_1+\delta q'_2,\\
q'_1&=x+U'(1+Z)+V'(1+W)+CW(1+Z),\\
q'_2&=y+U'(1+Z+W)+V'Z+BWZ.
\end{aligned}
\tag{16}
\]

因此潜在周期只能改变 \((x,y,W)\)。记相应位移为 \((s_x,s_y,s_W)\)。当 \(s_W=0\) 时，

\[
\Delta_s k=s_x+\delta s_y,
\]

由于 \(\delta\) 取遍两个值，只有 \(s_x=s_y=0\) 才恒为零。当 \(s_W=1\) 时，\(\delta\) 不变，(16) 给出

\[
\Delta_s k
=s_x+C+CZ+V'+\delta(s_y+1+D).
\tag{17}
\]

右端的 \(V'\) 系数恒为一，不能为零。因此平移匹配下不存在任何非零商周期，原空间的周期恰为 \(E\)。

## 四循环匹配的完整周期

取规范四循环

\[
\tau(\alpha,\beta)=(\alpha+1,\beta+\alpha).
\]

于是 \(r'= (W,Z)\) 对应 \(r=(W+1,Z+W+1)\)，故 \(c=(1,1+W)\)。式 (10) 成为

\[
\begin{aligned}
d_1&=1+W+W(U+e),\\
d_2&=W+(1+W)(U+V+e),
\end{aligned}
\qquad e=AZW+BZ+CW+D,
\tag{18}
\]

而 \(k=d_2q_1+d_1q_2\)。若六变量位移 \(s\) 是周期，比较 \(x,y\) 的系数，必须先有 \(d(U+s_U,V+s_V,Z+s_Z,W+s_W)=d(U,V,Z,W)\)。

在 \(d_1\) 中比较 \(U\) 的系数首先给出 \(s_W=0\)。接着分别比较 \(W=1\) 与 \(W=0\) 两层，得到

\[
s_U=(A+B)s_Z,\qquad s_V=A s_Z.
\tag{19}
\]

若 \(s_Z=0\)，则 \(s_U=s_V=s_W=0\)，只余 \(x,y\) 位移。\(d\) 在两层合起来取遍三个非零向量，所以 \(d_2s_x+d_1s_y\) 恒为零只能发生在 \(s_x=s_y=0\)。

若 \(s_Z=1\)，限制到 \(W=1\) 层，记 \(m=A+B\)、\(n=C+D\)。此时

\[
d_1=U+mZ+n=:L,\qquad d_2=1,
\qquad
q_1=x+U(1+Z),\quad q_2=y+Z(U+V).
\]

由 (19)，位移使 \(U\) 加 \(m\)、\(V\) 加 \(A\)、\(Z\) 加一，并保持 \(L\) 不变。直接相减得到

\[
\begin{aligned}
\Delta_s q_1&=s_x+L+n,\\
\Delta_s q_2&=s_y+U+V+BZ+B,\\
\Delta_s k&=s_x+L+n+L(s_y+U+V+BZ+B).
\end{aligned}
\tag{20}
\]

最后一式的 \(UV\) 系数恒为一，因此也不可能恒为零。这排除了全部非零商周期，完成 (1) 的完整周期结论。

## 反周期区分匹配类型

称 \(s\) 为反周期，是指 \(K+s=D\)，等价于 \(\Delta_s k=1\)。同一差分证明也完整确定反周期。

在平移匹配中，若 (11) 的 \(A=1\)，三次符号的根仅为 \(x\) 方向，且 \(\Delta_xk=1\)。若 \(A=0\)，式 (17) 排除所有改变 \(W\) 的常数差分，而不改变 \(W\) 时 \(\Delta_s k=s_x+\delta s_y\) 恒为一恰当 \((s_x,s_y)=(1,0)\)。因此唯一商反周期仍为 \(x\)；在 \(c=(1,0)\) 的规范坐标中，原空间的反周期集合恰为

\[
E+(r_1+r_2,0).
\tag{21}
\]

在四循环匹配中，常数差分仍首先强迫 (19)。\(s_Z=1\) 被 (20) 的 \(UV\) 项排除；\(s_Z=0\) 时，一个线性形式不可能在 \(d\) 取到的三个非零二元向量上恒为一，故不存在反周期。

是否存在反周期在可逆仿射换坐标下保持。因此这还从允许集 \(K\) 本身区分平移与四循环两种匹配类型，不依赖恢复原来的块分组。

## 线性稳定子的降维

完整周期空间由集合 \(K\) 本身定义，因此任意线性自同构，以及任意仿射自同构的线性部分，都必须保持 \(E\)。令 \(\overline K=K/E\subset\mathcal X/E\)。选择任一线性补空间后，线性稳定子有精确结构

\[
\operatorname{Stab}_{\operatorname{GL}(\mathcal X)}(K)
\cong\operatorname{Hom}(\mathcal X/E,E)
\rtimes\bigl(\operatorname{GL}(E)\times
\operatorname{Stab}_{\operatorname{GL}(\mathcal X/E)}(\overline K)\bigr).
\tag{22}
\]

事实上，相应矩阵是保持 \(E\) 的分块上三角矩阵；上三角块任意，左上块任意可逆，右下块恰保持 \(\overline K\)。所以至少有一个阶为 \(2^{12}\cdot6=24576\) 的线性核。尚未确定六维商上三次半集的完整线性稳定子，不能将原截面稳定子的阶直接挪作这里的答案。

## 任意第三列的精确互容条件

令 \(V_7=J\oplus\langle t_1,t_2,e\rangle\)，对任意函数 \(F:K\to J\) 加入图块

\[
\Gamma_{a,b}=\operatorname{graph}(a,b,F(a,b)),\qquad (a,b)\in K.
\]

两不同图块的交维至多一，等价于其三列差的秩至少二。若前两列差已经秩二，不再有条件；若只有秩一，恰有以下三种形式，其中 \(d\ne0\)：

\[
(d,0),\qquad(0,d),\qquad(d,d).
\]

每种情形的必要充分条件都是第三列差不属于 \(\{0,d\}\)。因此，在 (2) 的每一条八点纤维上，以下两函数必须同时为单射：

\[
\begin{array}{c|c|c}
\text{固定纤维}&\text{参数化函数 }\phi&\text{另一个单射}\\ \hline
a=a_0&\phi(b)=F(a_0,b)&b\mapsto\phi(b)+b\\
b=b_0&\phi(a)=F(a,b_0)&a\mapsto\phi(a)+a\\
a+b=c_0&\phi(a)=F(a,a+c_0)&a\mapsto\phi(a)+a
\end{array}
\tag{23}
\]

这里“单射”的定义域是该纤维实际出现的八个参数值，值域为十六点的 \(J\)，并不要求满射到 \(J\)。条件 (23) 对一百二十八个图块两两互容既必要又充分。\((a,b)\in K\) 又恰好保证每个图块与原四十五块相容，所以 (23) 等价于这个选定第三列产生一个合法的 \(173\) 块 packing。

以 \(K\) 为顶点、秩一差为边，这个约束图恰为二十一正则图：每点在三条八点纤维中各有七个邻点。不同的两列映射不能同时满足两种纤维等式，所以三族边互不重复；总边数为

\[
3\cdot16\binom82=1344=\frac{128\cdot21}{2}.
\]

每条边只要求第三列差避开对应的 \(\{0,d\}\)，其余秩二差的点对不增加条件。这个计数是 (2) 的直接推论，没有生成新的约束图或执行图搜索。

这项较弱条件总能满足。识别 \(J\cong\mathbb F_{16}\)，取次数四的 \(\lambda\)，令

\[
F(a,b)=\lambda a+\lambda^2b.
\]

三种秩一差对应的第三列分别为 \(\lambda d,\lambda^2d,(\lambda+\lambda^2)d\)，三个系数均不属于 \(\mathbb F_2\)，故都满足 (23)。但完整七维设计还要求其余六个商面的图线分割以及全部一百零五个八点分割，见 [完整完成条件](focal-fourspace-completion.md)。已经排除的 [固定域线性延长](focal-fourspace-linear-extension.md) 只说明一个特定 \(173\) 块 packing 不能继续完成；其零行证书不能排除任意第三列 \(F\)，也不能排除原四十五块截面的全部扩张。

## 证明范围

本稿没有生成新的 \(K\) 点表、真值表、Fourier 谱或同构轨道。二次方程、两个图的描述、三次次数以及周期排除都来自统一参数公式，覆盖已刻画的两种匹配类型及每条边的两个合法选项。完整线性稳定子的商群仍待研究；(23) 只解决图块之间的互容，不解决剩余块的完整覆盖。
