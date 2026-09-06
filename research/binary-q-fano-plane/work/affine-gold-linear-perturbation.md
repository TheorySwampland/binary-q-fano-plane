# Gold 置换的一般二元线性扰动仍有重复方向

本文证明：对任意二元线性映射 $R:\mathbf F_{64}\to\mathbf F_{64}$，只要 $x\mapsto x^5+R(x)$ 是置换，它将 $\operatorname{AG}(3,4)$ 的 $336$ 条仿射直线变成的二元仿射平面，恰有 $273$ 个不同方向，其中 $63$ 个方向各出现两次，$210$ 个各出现一次。

这一结论把[旧 Singer 轨道模型](affine-singer-orbit-model.md)中 Gold 构造及四元线性扰动的历史边界扩展到任意二元线性扰动。下文独立证明全部新结论，不依赖旧模型的源码、数据或计算结果。

审查状态：作者、唯一指定独立审稿人 independent_route 与 Root 已对实际全文的全部 $39$ 个编号式、重数表及证明范围逐步核对通过。

## 结论

记 $k=\mathbf F_4$、$E=\mathbf F_{64}$，把 $E$ 视为三维 $k$ 空间及六维 $\mathbf F_2$ 空间。设

$$
F(x)=x^5+R(x),\qquad R\in\operatorname{End}_{\mathbf F_2}(E),
\tag{1}
$$

并假设 $F$ 是 $E$ 上的置换。每条仿射 $k$ 直线 $x+ku$ 有四个点，像 $F(x+ku)$ 是一个二元仿射平面。这里的方向指该仿射平面对应的二维 $\mathbf F_2$ 线性子空间。

三维 $k$ 空间有 $21$ 个一维方向，每个方向有 $16$ 条仿射直线，共有 $336$ 条。由于任意两个输入点恰在一条仿射 $k$ 直线上，置换后的 $336$ 个四点块也恰好覆盖每个点对一次。然而其方向重数必为

$$
\#\{\text{方向重数为 }1\}=210,\qquad
\#\{\text{方向重数为 }2\}=63,
\qquad
\#\{\text{不同方向}\}=273.
\tag{2}
$$

不存在重数大于二的方向。因此，这个置换构造族不能给出 $336$ 个方向互异的像平面。

## 线性分解与置换判据

每个二元线性映射唯一写成

$$
\begin{aligned}
R(u)&=A(u)+B(u),\\
A(u)&=a_0u+a_1u^4+a_2u^{16},\\
B(u)&=b_0u^2+b_1u^8+b_2u^{32},
\end{aligned}
\qquad a_i,b_i\in E.
\tag{3}
$$

确实，六个二元 Frobenius 幂给出的线性化多项式有 $36$ 个二元系数维数，与 $\operatorname{End}_{\mathbf F_2}(E)$ 相同；一个次数至多 $32$ 的非零多项式不可能在 $64$ 个点处全部为零，故此表示唯一且穷尽全部映射。分组后，$A$ 为 $k$ 线性，$B$ 满足 $B(tu)=t^2B(u)$，其中 $t\in k$。后者在本文称为 $k$ 反线性。

记相对迹及其核为

$$
\operatorname{Tr}(z)=z+z^4+z^{16},\qquad
T=\ker\operatorname{Tr}.
\tag{4}
$$

因为 $\operatorname{Tr}(1)=1$，$T$ 为二维 $k$ 子空间。映射 $z\mapsto z^4+z$ 是 $k$ 线性的，核为 $k$，像包含于 $T$；两者维数相同，所以其像恰为 $T$。

设 $u\ne0$，定义

$$
\beta(u,x)=ux^4+u^4x.
\qquad
\beta(u,E)=u^5T.
\tag{5}
$$

后一式来自代入 $x=uz$。由二元线性性，

$$
F(x+u)+F(x)=\beta(u,x)+u^5+R(u).
\tag{6}
$$

有限集合上的映射是置换，当且仅当每个非零差 $u$ 的式 (6) 都不取零。因此

$$
F\text{ 是置换}\quad\Longleftrightarrow\quad
\operatorname{Tr}\!\left(\frac{R(u)}{u^5}\right)\ne1
\quad\text{对所有 }u\ne0.
\tag{7}
$$

对固定的 $u\ne0$，令

$$
a(u)=\operatorname{Tr}\!\left(\frac{A(u)}{u^5}\right),\qquad
b(u)=\operatorname{Tr}\!\left(\frac{B(u)}{u^5}\right).
\tag{8}
$$

当 $t\in k^*$ 时，$t^5=t^2$，故

$$
\operatorname{Tr}\!\left(\frac{R(tu)}{(tu)^5}\right)
=t^{-1}a(u)+b(u).
\tag{9}
$$

如果 $a(u)=0$，三个值都等于 $b(u)$；如果 $a(u)\ne0$，$t^{-1}a(u)$ 恰遍历 $k^*$。于是沿整个方向 $ku$ 的置换条件等价于以下两种互斥情形：

$$
\bigl(a(u)=0,\ b(u)\ne1\bigr)
\quad\text{或}\quad
\bigl(a(u)\ne0,\ b(u)=1\bigr).
\tag{10}
$$

特别地，置换假设给出 $a(u)=0\Longleftrightarrow b(u)\ne1$。

## 二次型与三次型的零点

定义范数及两个取值于 $k$ 的齐次型：

$$
N(u)=u^{21},\qquad
Q(u)=N(u)a(u),\qquad
C(u)=N(u)(1+b(u)).
\tag{11}
$$

右边最初对 $u\ne0$ 定义，而下列多项式表达把它们延伸到整个 $E$：

$$
\begin{aligned}
Q(u)&=\operatorname{Tr}\!\left((a_0+a_1^4)u^{17}+a_2u^{32}\right),\\
C(u)&=N(u)+\operatorname{Tr}\!\left(b_0u^{18}+b_1u^{24}+b_2u^{48}\right).
\end{aligned}
\tag{12}
$$

其中 $\operatorname{Tr}(a_1u^{20})=\operatorname{Tr}(a_1^4u^{17})$。把 $u,u^4,u^{16}$ 写成三维 $k$ 空间的线性坐标表达后，$u^{17}=u\,u^{16}$、$u^{32}=(u^{16})^2$ 均为二次式；$N=u\,u^4u^{16}$、$u^{18}=u^{16}u^2$、$u^{24}=u^{16}(u^4)^2$、$u^{48}=(u^{16})^3$ 均为三次式。因此 $Q$ 是三元齐次二次型，$C$ 是三元齐次三次型。

对非零 $u$，$N(u)\ne0$，式 (10) 给出

$$
Q(u)=0\quad\Longleftrightarrow\quad C(u)\ne0.
\tag{13}
$$

这个零点关系迫使 $Q$ 为零多项式。为此先证明一个只涉及 $k=\mathbf F_4$ 上二次型的引理。

**唯一零点直线引理。** 每个非零三元齐次二次型 $Q$，在 $\operatorname{PG}(2,4)$ 中都有一条直线，其五个点恰有一个是 $Q$ 的零点。

考察 $Q$ 的极化交错型，其秩为零或二。秩为零时，因为 $k$ 上的平方映射为自同构，$Q$ 是某个非零线性型的平方。零点集为一条射影直线，任取另一条直线即可。

秩为二时，选择以极化根向量 $r$ 为第三个基向量的坐标，并把非零配对归一化，可写成

$$
Q(x,y,z)=xy+\alpha x^2+\gamma y^2+\delta z^2,
\qquad r=(0,0,1).
\tag{14}
$$

若 $\delta\ne0$，取 $x=1,y=0$，由平方映射的可逆性可解得一个非零零点 $P$。它与 $r$ 不同，且在直线 $\langle P,r\rangle$ 上

$$
Q(sP+tr)=t^2Q(r)=t^2\delta.
\tag{15}
$$

故唯一零点是 $P$。

若 $\delta=0$，$Q$ 降为二元非退化二次型 $xy+\alpha x^2+\gamma y^2$。它若有非零零点，就分裂为两个不同的 $k$ 线性因子；不同性来自非零极化。因此三元零点集为经过 $[r]$ 的两条不同直线，取经过 $[r]$ 的第三条直线即可。若二元型没有非零零点，三元零点集仅为 $[r]$，取任意经过该点的直线即可。引理得证。

现在反设 $Q$ 非零，取引理中的直线 $\ell$ 及其唯一零点 $P$。式 (13) 使 $C$ 在 $\ell$ 的另外四个点处为零，却在 $P$ 处不为零。然而非零二元齐次三次式至多有三个射影零点；四个零点迫使限制 $C|_\ell$ 为零多项式，与 $C(P)\ne0$ 矛盾。因此

$$
Q\equiv0,\qquad a(u)=0,\qquad b(u)\ne1
\quad\text{对所有 }u\ne0.
\tag{16}
$$

## 四元线性部分仅是平移导数

令 $c=a_1+a_0^{16}$。利用相对迹的 Frobenius 不变性，式 (8) 中的 $a(u)$ 也可写成

$$
a(u)=\operatorname{Tr}\!\left(cu^{-1}+a_2u^{11}\right).
\tag{17}
$$

在 $E^*$ 上展开相对迹并把指数模 $63$ 化简，式 (16) 给出

$$
cu^{62}+c^4u^{59}+c^{16}u^{47}
+a_2u^{11}+a_2^4u^{44}+a_2^{16}u^{50}=0
\quad\text{对所有 }u\in E^*.
\tag{18}
$$

左边是次数至多 $62$ 的多项式，有 $63$ 个不同根，故为零多项式。六个指数互异，所以 $c=0$、$a_2=0$。取 $h=a_0^{16}$，便有

$$
A(x)=h^4x+hx^4.
\tag{19}
$$

这正是 Gold 映射的平移导数中的线性部分。由于 $A(h)=0$，定义

$$
G(x)=F(x+h)+h^5+B(h)=x^5+B(x).
\tag{20}
$$

输入平移对全部仿射 $k$ 直线进行置换，输出平移不改变平面方向。因此 $G$ 与 $F$ 的全部方向重数相同。以下只需研究置换 $G$。

## 极化与射影直线束

映射 $G$ 满足

$$
G(tu)=t^2G(u)\quad(t\in k),\qquad
G(x+u)+G(x)+G(u)=\beta(u,x).
\tag{21}
$$

由于 $G$ 为置换且平方映射置换 $k$，它诱导 $\operatorname{PG}(2,4)$ 的点置换 $[u]\mapsto[G(u)]$。例如若 $G(v)=tG(u)$，取 $s\in k^*$ 满足 $s^2=t$，则 $G(v)=G(su)$，所以 $v=su$。

极化 $\beta$ 是 $k$ 双线性交错映射，并诱导同构

$$
\widetilde\beta:\bigwedge\nolimits_k^2E\longrightarrow E,
\qquad u\wedge v\longmapsto uv^4+u^4v.
\tag{22}
$$

确实，对非零 $u,v$，$\beta(u,v)=0$ 当且仅当 $(v/u)^4=v/u$，即 $v/u\in k$。三维空间的每个非零二阶外积都是可分解的，故 $\widetilde\beta$ 的核为零；两端都是三维 $k$ 空间，所以它是同构。

对 $u\ne0$ 记

$$
c_u=G(u),\qquad L_u=\beta(u,E).
\tag{23}
$$

其中 $L_u$ 是二维 $k$ 子空间。置换性与式 (21) 给出

$$
c_u\notin L_u.
\tag{24}
$$

否则某个 $x$ 满足 $\beta(u,x)=G(u)$，便有 $G(x+u)=G(x)$。以下 $\mathbf P(L_u)$ 表示对应的射影直线。

固定一个二维 $k$ 子空间 $W=\langle u,v\rangle_k$，取 $z$ 补成 $E$ 的基，并令 $p=\beta(u,v)$、$q=\beta(u,z)$、$r=\beta(v,z)$。由式 (22)，$p,q,r$ 线性无关。对 $w=su+tv\ne0$，

$$
L_w=\langle p,sq+tr\rangle_k.
\tag{25}
$$

因此 $[w]\mapsto\mathbf P(L_w)$ 把 $\mathbf P(W)$ 的五个点射影地对应到经过 $[p]$ 的全部五条直线。点 $[p]$ 只由 $W$ 决定，与所选基无关。

## 二次曲线与五点置换

由式 (21)，

$$
G(su+tv)=s^2c_u+stp+t^2c_v.
\tag{26}
$$

首先证明 $c_u,c_v,p$ 线性无关。由于 $G$ 诱导射影点置换，$c_u,c_v$ 已经独立。若 $p\in\langle c_u,c_v\rangle_k$，式 (26) 使 $\mathbf P(W)$ 的五个像点全部落在射影直线 $M=\mathbf P(\langle c_u,c_v\rangle_k)$ 上。五个像点互异，故恰好是 $M$ 的全部点，其中包括 $[p]$。于是存在 $w\in W\setminus\{0\}$ 满足 $[G(w)]=[p]$。但 $p\in L_w$，与式 (24) 矛盾。

在基 $(c_u,c_v,p)$ 下，$\mathbf P(W)$ 的像因而是非退化二次曲线

$$
\mathcal C_W=\{[s^2:t^2:st]:[s:t]\in\operatorname{PG}(1,4)\},
\qquad [p]=[0:0:1].
\tag{27}
$$

它满足坐标方程 $XY=Z^2$。其唯一可能使三个形式偏导数同时为零的点是 $[0:0:1]$，而该点不满足方程，故曲线非退化。经过 $[p]$ 的直线束由前两个坐标的比例参数化，从 $[p]$ 投影到该直线束时，曲线参数的映射为

$$
[s:t]\longmapsto[s^2:t^2].
\tag{28}
$$

平方置换 $k$，所以经过 $[p]$ 的每条直线恰遇 $\mathcal C_W$ 一个点。定义 $\mathbf P(W)$ 上的置换 $\varphi_W$：

$$
\varphi_W([w])=[v]
\quad\Longleftrightarrow\quad
[G(v)]\in\mathbf P(L_w),
\qquad [w],[v]\in\mathbf P(W).
\tag{29}
$$

式 (25) 是到直线束的射影对应；式 (28) 是平方 Frobenius 后接射影对应。因此 $\varphi_W$ 属于 $\operatorname{P\Gamma L}_2(4)$ 的非平凡 Frobenius 陪集。式 (24) 又表明它没有固定点。

现在直接检查这个陪集在五个点上的奇偶性。把 $\operatorname{PG}(1,4)$ 写成 $k\cup\{\infty\}$，取 $\omega^2+\omega+1=0$。每个分式线性变换在分母为常数时为仿射变换，否则可依次用平移、反演、数乘、平移写出。因此平移、数乘与反演生成 $\operatorname{PGL}_2(4)$。非零平移各为两个换位，非平凡数乘各为一个三循环，反演 $t\mapsto1/t$ 为换位 $(0\ \infty)(\omega\ \omega^2)$，所以所有射影变换都是偶置换。平方 Frobenius 仅交换 $\omega,\omega^2$，是奇置换。因此 $\varphi_W$ 是五个点上的奇置换。

五点无固定点置换只能有循环型 $(5)$ 或 $(2)(3)$；前者为偶，后者为奇。因此

$$
\varphi_W\text{ 的循环型为 }(2)(3).
\tag{30}
$$

这意味着每个 $W$ 恰有一个无序互反对 $\{[u],[v]\}$，满足 $u,v$ 独立且 $c_v\in L_u$、$c_u\in L_v$。每个互反对唯一张成一个二维 $k$ 子空间。三维 $k$ 空间共有 $21$ 个这样的子空间，故全局互反对数为

$$
\#\bigl\{\{[u],[v]\}: [u]\ne[v],\ c_v\in L_u,\ c_u\in L_v\bigr\}=21.
\tag{31}
$$

## 方向参数与精确重数

固定每个源方向 $[u]$ 的一个非零代表 $u$。对任意 $x\in E$、$t\in k$，

$$
G(x+tu)+G(x)=t^2c_u+t\beta(u,x).
\tag{32}
$$

所以输入仿射直线 $x+ku$ 的像方向为

$$
D(c_u,d)=\{c_ut^2+dt:t\in k\},
\qquad d=\beta(u,x)\in L_u.
\tag{33}
$$

映射 $x+ku\mapsto\beta(u,x)$ 给出 $E/ku\to L_u$ 的双射，故 $d$ 恰遍历 $L_u$ 的 $16$ 个向量。式 (24) 保证参数映射 $t\mapsto c_ut^2+dt$ 为二元线性单射：若某个 $t\ne0$ 映到零，则 $d=tc_u$，与 $d\in L_u$、$c_u\notin L_u$ 矛盾。这也直接证明了全部像都是二元仿射平面。

若两个这样的参数化有相同像，它们之间相差一个 $k$ 作为二维二元空间的线性自同构。这个群有 $(4-1)(4-2)=6$ 个元素，恰为

$$
t\longmapsto\lambda t
\quad\text{或}\quad
t\longmapsto\lambda t^2,
\qquad \lambda\in k^*.
\tag{34}
$$

这六个映射互异：前三个为 $k$ 线性，后三个为 $k$ 反线性，且两类没有公共的可逆映射。参数化 $f(t)=ct^2+dt$ 的系数也唯一，因为次数至多二的非零多项式不能在 $k$ 的四个点处全部为零。两类复合分别把系数变成

$$
(c,d)\longmapsto(c\lambda^2,d\lambda)
\quad\text{或}\quad
(c,d)\longmapsto(d\lambda,c\lambda^2).
\tag{35}
$$

先考察同一个源方向。若 $D(c_u,d)=D(c_u,d')$，第一类变换因 $c_u\ne0$ 而迫使 $\lambda=1$，进而 $d=d'$。第二类变换则使 $d$ 成为 $c_u$ 的非零 $k$ 倍数，与式 (24) 矛盾。因此一个源方向的 $16$ 个像方向互不相同。

再考察不同源方向 $[u]\ne[v]$。第一类变换会迫使 $[c_u]=[c_v]$，与 $G$ 的射影双射性矛盾。第二类变换是唯一可能。如果取 $f_u=f_v\circ(t\mapsto\lambda t^2)$，则 $c_u=d_v\lambda$、$d_u=c_v\lambda^2$。因为 $\lambda^{-1}=\lambda^2$，令 $\mu=\lambda^2$ 得到精确条件

$$
d_u=\mu c_v,\qquad d_v=\mu c_u,
\qquad \mu\in k^*.
\tag{36}
$$

这里两处是同一个 $\mu$。反过来，式 (36) 确实给出相同方向，具体为

$$
D(c_u,\mu c_v)=D(c_v,\mu c_u).
\tag{37}
$$

可直接在右侧参数化中代入 $t\mapsto\mu^2t^2$ 验证。参数允许条件恰是 $c_v\in L_u$、$c_u\in L_v$。所以一个互反对恰产生三个公共方向，分别对应 $\mu\in k^*$；这三个方向互异，因为固定源方向的参数 $d$ 已证明不重复。

最后排除三重方向。当 $c,d\ne0$ 时，式 (35) 表明无序射影系数对

$$
\{[c],[d]\}
\tag{38}
$$

在同一平面的全部参数化下保持不变，至多交换两个元素。对当前参数有 $c\notin L_u$、$d\in L_u$，所以这两个射影点不同。任何来源参数化的第一个系数必属于其中之一，而 $[u]\mapsto[c_u]$ 为双射。因此同一个方向至多来自两个源方向，并且在每个源方向中只出现一次。

若 $d=0$，方向为 $kc_u$；式 (35) 中的交换会使第一个系数为零，不可能成为任何来源参数化。因此此时只有同一个源方向能产生该平面，重数为一。这也覆盖了式 (38) 不适用的零系数情形。

由式 (31)，共有 $21$ 个互反对，每对给出三个双重方向。不同互反对不能给出同一方向，否则会违反刚证明的至多两个来源。故

$$
n_2=21\cdot3=63,\qquad
n_1=336-2n_2=210,\qquad
n_1+n_2=273.
\tag{39}
$$

| 方向重数 | 不同方向数 | 对应像平面数 |
| --- | --- | --- |
| $1$ | $210$ | $210$ |
| $2$ | $63$ | $126$ |
| 合计 | $273$ | $336$ |

这证明了式 (2)，也证明了方向重数在全部允许的二元线性扰动中保持相同。

## 证明范围

本稿处理且仅处理 $F(x)=x^5+R(x)$、$R$ 为任意二元线性映射、$F$ 为置换的构造族。所有 $336$ 个像块都是二元仿射平面，也继续覆盖每个点对一次，但方向必按式 (39) 重复。

证明没有对剩余反线性部分 $B$ 作分类，没有调用 Hasse 点数界或外部三次曲线分类，也没有使用程序、枚举、求解器或旧模型的计算证书。结论不推广为一般二元二次置换、一般非二次置换或所有仿射平面构造的不可能性，亦不构成二元 $q$-Fano 平面的整体不存在证明。

本稿正文与重数表的三方实际全文审查已完成；旧源码、数据、模型及规范摘要均保持冻结。
