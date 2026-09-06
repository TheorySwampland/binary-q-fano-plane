# 仿射四元线函数的二次刚性

**在三维四元空间上，每条仿射四元线的四个函数值之和为零，当且仅当这个二元值函数属于一个明确的十三维二次函数空间。** 三次及更高次的二元代数正规形均被排除；全部函数具有唯一的迹表达。

对六维二元值映射，逐坐标应用这一结论，再把空间识别为 \(\mathbb F_{64}\)，可得到唯一形式 \(F(x)=T(x^5)+L(x)+c\)，其中 \(T,L\) 为任意二元线性映射。任何把全部三百三十六条原仿射四元线送到二元仿射平面的置换，都必须具有这个形式。本文不分类其中的置换，也不分析 \(T\) 的满秩或奇异分支。

**来源与审查状态。** 作者已完整阅读本研究单元的 [ENTRY.md](../ENTRY.md)。本文自含全部证明，只新增本文件；没有执行数学程序、枚举、求解器、checker、编译、导入或 hash，没有网络检索，没有读取旧研究程序或数据。作者、主线 Root 与指定唯一非作者 global_model_review 均已实际从首行至末行阅读全文，对全部三十七个编号式、最高差分、平衡与迹提升、三次排除、维数与唯一表达、向量极化因子及结论范围完成逐式纯手复核并通过。数学正文冻结于三方实际全文手审通过的版本，本次仅更新首尾审查状态。

## 四点和条件与最高阶差分

令 \(K=\mathbb F_4=\mathbb F_2(\omega)\)，其中 \(\omega^2+\omega+1=0\)，并令 \(E=K^3\)。把乘以 \(\omega\) 的二元线性映射记为 \(J\)，于是

\[
Jx=\omega x,\qquad J^2=J+I,\qquad J^3=I.
\tag{1}
\]

对函数 \(f:E\to\mathbb F_2\)，定义 \(\Delta_u f(a)=f(a+u)+f(a)\)。本文研究的条件是

\[
\sum_{t\in K}f(a+tu)=0
\quad(a\in E,\ u\ne0),
\tag{2}
\]

它等价于

\[
\Delta_u\Delta_{Ju}f(a)=0
\quad(a,u\in E).
\tag{3}
\]

事实上，四个点正好是 \(a,a+u,a+Ju,a+J^2u\)；\(u=0\) 时式 (3) 自动成立。

固定 \(E\) 的一个二元基 \(e_1,\ldots,e_6\)，以 \(X_1,\ldots,X_6\) 为相应坐标。每个二元值函数有唯一的平方自由代数正规形

\[
f(X)=\sum_{I\subseteq\{1,\ldots,6\}}c_I\prod_{i\in I}X_i,
\qquad c_I\in\mathbb F_2.
\tag{4}
\]

若其次数为 \(d\ge2\)，定义最高阶有限差分

\[
T(v_1,\ldots,v_d)
=\Delta_{v_1}\cdots\Delta_{v_d}f(0).
\tag{5}
\]

这个差分不依赖基点，是一个非零、对称且交替的二元多线性式。以下给出这些性质所需的直接理由。对次数小于 \(d\) 的单项式，\(d\) 次差分为零；对次数恰为 \(d\) 的单项式，展开后，缺少任何一个方向参数的项都会在差分求和中消去。因此

\[
T(v_1,\ldots,v_d)
=\sum_{|I|=d}c_I
\sum_{\sigma:\{1,\ldots,d\}\overset{\sim}{\longrightarrow}I}
\prod_{j=1}^d(v_j)_{\sigma(j)}.
\tag{6}
\]

这说明多线性与基点无关性。差分算子彼此交换，所以 \(T\) 对称；又因 \(\Delta_v^2=0\)，重复任意两槽时 \(T\) 为零。最后，对不同的基向量有

\[
T(e_{i_1},\ldots,e_{i_d})
=c_{\{i_1,\ldots,i_d\}}.
\tag{7}
\]

至少一个最高次系数非零，故 \(T\ne0\)。这里使用的是有限差分，并没有使用需要除以 \(d!\) 的极化公式。

## 从二元平衡到四元交替式

在式 (3) 上再施加任意 \(d-2\) 个差分，得到

\[
T(u,Ju,v_3,\ldots,v_d)=0.
\tag{8}
\]

把 \(u\) 换成 \(u+v\)，利用多线性和式 (8)，得到

\[
T(Ju,v,v_3,\ldots,v_d)
=T(u,Jv,v_3,\ldots,v_d).
\tag{9}
\]

由对称性，\(J\) 因而可以在任意两槽之间移动。

把 \(\mathbb F_2\) 视为 \(K\) 的子域，定义 \(K\)-值函数

\[
\Lambda(v_1,\ldots,v_d)
=T(Jv_1,v_2,\ldots,v_d)
+\omega^2T(v_1,\ldots,v_d).
\tag{10}
\]

它在每槽均为二元线性。记式 (10) 中两个 \(T\) 值分别为 \(\sigma\) 与 \(\tau\)。把任意一槽乘以 \(J\)，由式 (9) 可将新增的 \(J\) 移到第一槽，再用 \(J^2=J+I\)，于是

\[
\Lambda(\ldots,Jv_i,\ldots)
=(\sigma+\tau)+\omega^2\sigma
=\tau+\omega\sigma
=\omega\Lambda(v_1,\ldots,v_d).
\tag{11}
\]

所以 \(\Lambda\) 是 \(K\)-多线性的。它还交替：若重复的两槽都不是第一槽，式 (10) 的两个 \(T\) 项直接为零；若其中一个是第一槽，第一项形如 \(T(Ju,u,\ldots)\)，由式 (8) 为零，第二项仍由交替性为零。

记 \(\operatorname{Tr}:K\to\mathbb F_2\) 为 \(\operatorname{Tr}(z)=z+z^2\)。因为 \(\operatorname{Tr}(1)=0\)、\(\operatorname{Tr}(\omega^2)=1\)，有

\[
\operatorname{Tr}\Lambda(v_1,\ldots,v_d)
=T(v_1,\ldots,v_d).
\tag{12}
\]

因此非零的 \(T\) 给出非零的 \(K\)-交替 \(d\) 线性式。

## 四次以上与三次的分别排除

若 \(d\ge4\)，由于 \(\dim_K E=3\)，任何 \(K\)-交替 \(d\) 线性式都为零。这使式 (12) 的 \(T\) 为零，与式 (7) 矛盾。因此只剩 \(d\le3\)。

不能仅凭式 (8) 排除三次；三槽四元交替式确实可以非零。这里还要使用原条件的精确缩放关系。

反设 \(d=3\)。由 \(K\)-多线性及 \(\omega^3=1\)，

\[
\Lambda(Ju,Jv,Jw)=\Lambda(u,v,w),
\qquad
T(Ju,Jv,Jw)=T(u,v,w).
\tag{13}
\]

同时三槽乘以 \(J^2\) 时也有相同结论。另一方面，式 (3) 在 \(a=0\) 时给出完整函数恒等式

\[
f(x)+f(Jx)+f(J^2x)=f(0)
\quad(x\in E).
\tag{14}
\]

对式 (14) 取任意三阶有限差分，右侧为零。左侧由式 (13) 等于

\[
T(u,v,w)+T(Ju,Jv,Jw)+T(J^2u,J^2v,J^2w)
=T(u,v,w).
\tag{15}
\]

这再次迫使 \(T=0\)，矛盾。因此

\[
\boxed{\deg_{\mathrm{ANF}}f\le2.}
\tag{16}
\]

三次排除使用了式 (14) 的精确函数等式，所以不需要假定线性换元后某个具体齐次 ANF 表达保持原样。

## 六维极化空间与十三维函数空间

对任意二次以下函数，定义其二次极化

\[
\Omega_f(x,y)
=f(x+y)+f(x)+f(y)+f(0).
\tag{17}
\]

它是二元交替双线性式，而且 \(\Delta_u\Delta_{Ju}f(a)=\Omega_f(u,Ju)\)，与 \(a\) 无关。因此式 (3) 等价于

\[
\Omega_f(u,Ju)=0
\quad(u\in E).
\tag{18}
\]

令

\[
W=\bigwedge\nolimits_K^2E,
\qquad \dim_KW=3,
\qquad \dim_{\mathbb F_2}W=6.
\tag{19}
\]

式 (8)—(12) 的二槽证明说明：每个满足式 (18) 的 \(\Omega\) 都是某个 \(K\)-交替双线性式的迹。因此它唯一因式分解为

\[
\Omega(x,y)=\psi(x\wedge_K y),
\qquad
\psi\in\operatorname{Hom}_{\mathbb F_2}(W,\mathbb F_2).
\tag{20}
\]

这里 \(\psi\) 是二元线性的，不要求是四元线性的。唯一性来自可分解二向量在二元意义下张成 \(W\)：对任意四元基 \(b_1,b_2,b_3\)，六个向量 \(b_i\wedge_K b_j\) 与 \((\omega b_i)\wedge_K b_j\)，\(i<j\)，就是一个二元基。

反过来，式 (20) 中任意 \(\psi\) 都给出满足式 (18) 的二元交替双线性式，因为 \(u\wedge_K\omega u=0\)。每个这样的 \(\Omega\) 都有一个二元二次原像：在前述二元基下取

\[
q_\Omega(X)=\sum_{1\le i<j\le6}\Omega(e_i,e_j)X_iX_j,
\tag{21}
\]

其极化恰为 \(\Omega\)，所以它满足所有式 (3)。极化为零的函数恰为常数加二元线性函数，维数为 \(1+6=7\)。结合式 (19)、(20)，全部解构成维数

\[
\boxed{6+7=13}
\tag{22}
\]

的二元线性函数空间。

## 唯一的迹表达

在任意固定四元基下写 \(x=(x_1,x_2,x_3)\)。全部解准确且唯一地写为

\[
\boxed{
f(x_1,x_2,x_3)
=\varepsilon+
\operatorname{Tr}\!\left(
\sum_{i=1}^3a_ix_i+
\sum_{1\le i<j\le3}b_{ij}x_ix_j
\right),
\quad
\varepsilon\in\mathbb F_2,\quad a_i,b_{ij}\in K.
}
\tag{23}
\]

事实上，二槽四元交替式由三个系数 \(b_{ij}\) 决定，而式 (23) 的二次极化为

\[
\operatorname{Tr}\!\left(
\sum_{i<j}b_{ij}(x_iy_j+x_jy_i)
\right).
\tag{24}
\]

它覆盖式 (20) 的全部六维极化空间。余下的二元线性项恰由 \(\operatorname{Tr}(\sum_i a_ix_i)\) 给出。

为同时核对唯一性，若式 (24) 恒为零，分别令 \(x,y\) 仅支撑在第 \(i,j\) 坐标，便有 \(\operatorname{Tr}(b_{ij}t)=0\) 对所有 \(t\in K\) 成立，这迫使 \(b_{ij}=0\)。这里用到的迹配对非退化性也直接可见：若 \(b\ne0\)，取 \(t=b^{-1}\omega\)，就有 \(\operatorname{Tr}(bt)=1\)。同理，剩余线性函数确定每个 \(a_i\)，而零点函数值确定 \(\varepsilon\)。

例如 \(\operatorname{Tr}(x_1x_2)\) 具有非零极化，次数恰为二。因此式 (16) 的次数上界可以达到。

## 向量映射的极化因子

现在考虑 \(F:E\to E\)，并要求向量形式的四点和条件

\[
\sum_{t\in K}F(a+tu)=0
\quad(a,u\in E).
\tag{25}
\]

在输出空间选取任意二元基后，式 (25) 等价于六个坐标函数各满足式 (3)，所以每个坐标均为二次以下。令 \(c=F(0)\)，定义

\[
B_F(x,y)=F(x+y)+F(x)+F(y)+c.
\tag{26}
\]

逐坐标应用式 (20)，得到唯一的二元线性映射

\[
\Psi_F:W\longrightarrow E,
\qquad
B_F(x,y)=\Psi_F(x\wedge_K y).
\tag{27}
\]

这一定义不依赖所选输出基，因为所有可分解二向量张成 \(W\)，从而式 (27) 已唯一确定 \(\Psi_F\)。

固定一个四元线性识别 \(E\cong\mathbb F_{64}\)，以下乘法在这个有限域中进行。令 \(Q(x)=x^5\)，其二次极化为

\[
\beta(x,y)=Q(x+y)+Q(x)+Q(y)
=x^4y+xy^4.
\tag{28}
\]

由于 \(\lambda^4=\lambda\) 对 \(\lambda\in K\) 成立，\(\beta\) 是四元交替双线性映射，因此给出四元线性映射

\[
\overline\beta:W\longrightarrow E,
\qquad
\overline\beta(x\wedge_K y)=\beta(x,y).
\tag{29}
\]

这个映射是同构。先取 \(x\ne0\)、\(y=tx\)，则

\[
\beta(x,y)=x^5(t+t^4)=0
\quad\Longleftrightarrow\quad t\in K.
\tag{30}
\]

最后一个等价是因为 \(X^4-X\) 的四个根恰为 \(K\)。所以 \(\beta(x,y)\) 在四元线性无关的 \(x,y\) 上不为零。

三维空间的每个非零二向量都可分解，这里也可以直接验证。相对于四元基 \(b_1,b_2,b_3\)，对一个非零二向量重排基后可令下式的 \(a\ne0\)，于是

\[
\begin{aligned}
z&=a\,b_1\wedge_K b_2+b\,b_1\wedge_K b_3+c'\,b_2\wedge_K b_3\\
&=\bigl(b_1+(c'/a)b_3\bigr)\wedge_K\bigl(a b_2+b b_3\bigr).
\end{aligned}
\tag{31}
\]

因 \(z\ne0\)，右侧两因子四元线性无关。因此式 (30) 排除了 \(\overline\beta\) 的任何非零核向量。其定义域和值域均为三维四元空间，故

\[
\boxed{\overline\beta:\bigwedge\nolimits_K^2E\overset{\sim}{\longrightarrow}E.}
\tag{32}
\]

## 唯一的向量正规形

由式 (27)、(32)，定义唯一的二元线性映射

\[
T=\Psi_F\circ\overline\beta^{-1}:E\longrightarrow E.
\tag{33}
\]

它满足 \(B_F(x,y)=T(\beta(x,y))\)。因此映射

\[
L(x)=F(x)+T(x^5)+c
\tag{34}
\]

在零点取零值，且其二次极化为零。这准确意味着 \(L(x+y)=L(x)+L(y)\)，所以 \(L\) 是二元线性的。得到

\[
\boxed{F(x)=T(x^5)+L(x)+c,\qquad T,L\in\operatorname{End}_{\mathbb F_2}(E),\quad c\in E.}
\tag{35}
\]

固定 \(E\cong\mathbb F_{64}\) 的识别后，这三个参数唯一：\(c=F(0)\)，极化通过式 (33) 确定 \(T\)，随后式 (34) 确定 \(L\)。这里没有要求 \(T\) 或 \(L\) 四元线性，也没有要求它们可逆。

反过来，式 (35) 中任意三个参数都给出满足式 (25) 的映射。二元线性项和常数项的二阶差分为零，而

\[
\Delta_u\Delta_{Ju}\bigl(T(Q)\bigr)(a)
=T\bigl(\beta(u,\omega u)\bigr)=0.
\tag{36}
\]

因此式 (35) 是全部向量四点和函数的准确形式，而不只是必要条件。

## 置换推论与结论范围

\(\operatorname{AG}(3,4)\) 有 \((4^3-1)/(4-1)=21\) 个线方向，每个方向有十六个仿射陪集，所以共有三百三十六条线。二元仿射平面的四个点之和为零。因此，若置换 \(F:E\to E\) 把这些原仿射四元线全部送到二元仿射平面，便满足式 (25)，从而必有式 (35) 的唯一形式。

反过来，若式 (35) 给出的映射恰为置换，其每条原线上的四个像点互异且和为零。任意四个互异点 \(p_0,p_1,p_2,p_3\) 之和为零时，令 \(v=p_1+p_0\)、\(w=p_2+p_0\)，则 \(v,w\) 是两个不同的非零向量，因而二元线性无关，且

\[
\{p_0,p_1,p_2,p_3\}
=p_0+\langle v,w\rangle_{\mathbb F_2}.
\tag{37}
\]

所以这个置换确实把每条原线送到二元仿射平面。

本文没有判断哪些 \(T,L,c\) 使式 (35) 成为置换，没有分类 \(T\) 的秩，也没有证明这些像平面的方向两两不同。标量刚性与向量正规形本身不构成弱仿射扩张的存在性或不存在性结论，更不判断完整二元 \(q\)-Fano plane 的存在性。

**审查状态。** 作者、主线 Root 与指定唯一非作者 global_model_review 均已完成全部三十七个编号式与完整证明的实际全文逐式纯手复核并通过。数学正文已冻结，本次只更新首尾状态。本文止于上述刚性定理、唯一表达与置换推论，不扩展到满秩或奇异分支的排除。
