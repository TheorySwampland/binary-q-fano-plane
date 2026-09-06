# 二十八点极值集可以没有空超平面

**存在二元七维空间中的二十八个互异非零点，使每个超平面的交数都是八、十二或十六。** 三种交数的超平面数分别为六、五十五、六十六。因此，一般二十八点集的超平面十六点条件并不强迫空超平面，也不强迫评价码含全一码字。

构造取自 \(\mathbb F_{32}\) 上的二次函数 \(x\mapsto\operatorname{Tr}(ax+bx^3)\)：要求函数在一个二维二元子空间上恒零，再删除这四个坐标。下面直接证明函数空间为七维、剩余二十八个评价列非零且互异，以及全部重量和超平面交数，不依赖码表或计算分类。

完整消息推导已由作者与主线分别逐式纯手核对并通过；作者、主线与指定唯一非作者也均已完成本文件实际全文逐式审查并通过。本文不执行数学程序、枚举、求解器或网络检索。

## 有限域与二次函数

令 \(F=\mathbb F_{32}\)，记绝对迹为

\[
\operatorname{Tr}(z)=z+z^2+z^4+z^8+z^{16}\in\mathbb F_2.
\tag{1}
\]

迹配对 \((a,x)\mapsto\operatorname{Tr}(ax)\) 非退化。例如，对任意非零 \(x\)，取 \(a=x^{-1}\) 就有 \(\operatorname{Tr}(ax)=\operatorname{Tr}(1)=1\)。

对 \(a,b\in F\)，定义

\[
f_{a,b}(x)=\operatorname{Tr}(ax+bx^3),
\qquad Q_b(x)=\operatorname{Tr}(bx^3).
\tag{2}
\]

所有这些函数在零向量上取零。二次函数 \(Q_b\) 的极化形式为

\[
\begin{aligned}
B_b(x,y)
&=Q_b(x+y)+Q_b(x)+Q_b(y)\\
&=\operatorname{Tr}\bigl(bx^2y+bxy^2\bigr)\\
&=\operatorname{Tr}\bigl([bx^2+(bx)^{16}]y\bigr).
\end{aligned}
\tag{3}
\]

最后一步使用 \(\operatorname{Tr}(uy^2)=\operatorname{Tr}(u^{16}y)\)。

若 \(b\ne0\)，非零 radical 向量 \(x\) 满足

\[
bx^2+(bx)^{16}=0
\quad\Longleftrightarrow\quad
x^{14}=b^{-15}.
\tag{4}
\]

乘法群 \(F^*\) 的阶为三十一，而 \(\gcd(14,31)=1\)，所以式 (4) 恰有一个非零解，记为 \(r_b\)。因此

\[
\operatorname{rad}B_b=\{0,r_b\},
\qquad \operatorname{rank}B_b=4.
\tag{5}
\]

特别地，\(b\ne0\) 时 \(f_{a,b}\) 不可能是零函数。若 \(b=0\)，迹配对的非退化性又使 \(f_{a,0}=0\) 当且仅当 \(a=0\)。所以参数 \((a,b)\) 给出一个十维二元函数空间，参数表示没有核。

## 全域评价的三个重量

先在全部三十二个域元素上评价 \(f=f_{a,b}\)。令

\[
W(f)=\sum_{x\in F}(-1)^{f(x)}.
\tag{6}
\]

当 \(b\ne0\) 时，平方后以 \(z=x+y\) 换元，得到

\[
\begin{aligned}
W(f)^2
&=\sum_{z\in F}(-1)^{f(z)}
  \sum_{x\in F}(-1)^{B_b(x,z)}\\
&=32\sum_{z\in\operatorname{rad}B_b}(-1)^{f(z)}\\
&=32\bigl(1+(-1)^{f(r_b)}\bigr)
\in\{0,64\}.
\end{aligned}
\tag{7}
\]

中间一步仅用线性字符求和：非零线性函数的正负项相消，零函数给出三十二。因此 \(W(f)\in\{0,8,-8\}\)，重量为

\[
\operatorname{wt}_F(f)
=\frac{32-W(f)}2
\in\{12,16,20\}.
\tag{8}
\]

若 \(b=0,a\ne0\)，非零线性函数的重量恰为十六。故全部非零参数对应的全域评价重量都属于式 (8) 的三元集合。

## 在四个零坐标处短化

任选 \(\theta\in F\setminus\mathbb F_2\)，令

\[
K=\langle1,\theta\rangle_{\mathbb F_2}
=\{0,1,\theta,1+\theta\},
\qquad \delta=\theta(1+\theta)\ne0.
\tag{9}
\]

定义由这些函数组成的二元线性空间

\[
\mathcal A
=\{f_{a,b}:f_{a,b}(x)=0\text{ 对全部 }x\in K\}.
\tag{10}
\]

由式 (3)，

\[
f_{a,b}(1)+f_{a,b}(\theta)+f_{a,b}(1+\theta)
=\operatorname{Tr}(b\delta).
\tag{11}
\]

所以 \(f_{a,b}\in\mathcal A\) 等价于

\[
\begin{aligned}
\operatorname{Tr}(a+b)&=0,\\
\operatorname{Tr}(a\theta+b\theta^3)&=0,\\
\operatorname{Tr}(b\delta)&=0.
\end{aligned}
\tag{12}
\]

最后一式让 \(b\) 遍历一个四维空间。对其中每个 \(b\)，前两式是关于 \(a\) 的两个独立线性条件，因为 \(1,\theta\) 在 \(\mathbb F_2\) 上独立，且迹配对非退化；因此总能求解，解集有三维。结合参数表示无核，得到

\[
\dim_{\mathbb F_2}\mathcal A=4+3=7.
\tag{13}
\]

取七维二元空间 \(V=\mathcal A^*\)。对 \(x\in F\setminus K\)，记评价线性函数为

\[
\varepsilon_x\in V,
\qquad \varepsilon_x(f)=f(x),
\]

并定义候选点集

\[
X=\{\varepsilon_x:x\in F\setminus K\}.
\tag{14}
\]

这给出一个不必选定基的代数构造；任选 \(V\) 的基就将它实现为 \(\mathbb F_2^7\) 中的点集。下一节证明二十八个评价列确实非零且互异。

## 评价列非零且互异

对二元子空间 \(U\le F\)，本节记其迹正交补为

\[
U^\perp
=\{a\in F:\operatorname{Tr}(au)=0\text{ 对全部 }u\in U\}.
\]

当 \(b=0\) 时，空间 \(\mathcal A\) 包含全部线性函数 \(x\mapsto\operatorname{Tr}(ax)\)，其中 \(a\in K^\perp\)。因为 \((K^\perp)^\perp=K\)，对每个 \(x\notin K\) 都有一个这样的函数在 \(x\) 上取一。因此

\[
\varepsilon_x\ne0\qquad(x\in F\setminus K).
\tag{15}
\]

反设两个不同的 \(x,y\in F\setminus K\) 满足 \(\varepsilon_x=\varepsilon_y\)。先对上述全部线性函数使用这个等式，得到

\[
s=x+y\in K\setminus\{0\}.
\tag{16}
\]

任意 \(f=f_{a,b}\in\mathcal A\) 都满足 \(f(s)=0\)。结合极化公式与 \(y=x+s\)，评价相等便给出

\[
0=f(x)+f(x+s)
=\operatorname{Tr}\bigl(bs x(x+s)\bigr).
\tag{17}
\]

式 (12) 表明这里的 \(b\) 遍历整个 \(\langle\delta\rangle^\perp\)：每个这样的 \(b\) 都有相应的 \(a\)。所以式 (17) 对所有这些 \(b\) 成立，迫使

\[
s x(x+s)\in\langle\delta\rangle.
\]

由于 \(s,x,x+s\) 均非零，这个乘积不能为零，故

\[
s x(x+s)=\delta.
\tag{18}
\]

固定 \(s\in K\setminus\{0\}\) 后，式 (18) 是关于 \(x\) 的非零二次方程，至多有两个域内解。它已经有两个不同的解，恰为 \(K\setminus\{0,s\}\)：这两个点相差 \(s\)，而 \(K\) 的三个非零元素的乘积为

\[
1\cdot\theta\cdot(1+\theta)=\delta.
\]

因此式 (18) 不可能还有 \(K\) 外的解，矛盾。评价列两两不同。由式 (14)、(15)，

\[
X\subseteq V\setminus\{0\},
\qquad |X|=32-4=28.
\tag{19}
\]

## 评价码与重量谱

按任意顺序排列 \(F\setminus K\)，定义评价码

\[
C=\{(f(x))_{x\in F\setminus K}:f\in\mathcal A\}.
\tag{20}
\]

所有 \(f\in\mathcal A\) 在删去的四个坐标上都取零，所以删除它们不改变重量。由式 (8)，任何非零 \(f\) 的剩余重量仍属于 \(\{12,16,20\}\)。评价映射因而单射，式 (13) 给出 \(\dim C=7\)。上一节又保证其生成矩阵没有零列或重复列，即 \(C\) 是 projective 码。

记 \(A_w\) 为重量 \(w\) 的码字数。七维码有一百二十七个非零字。每个非零列在全部一百二十八个字上恰取一六十四次；任意两个不同非零列在二元域上线性无关，因此恰同取一三十二次。于是

\[
\begin{aligned}
A_{12}+A_{16}+A_{20}&=127,\\
12A_{12}+16A_{16}+20A_{20}
&=28\cdot64=1792,\\
12\cdot11 A_{12}+16\cdot15 A_{16}+20\cdot19 A_{20}
&=28\cdot27\cdot32=24192.
\end{aligned}
\tag{21}
\]

前两式给出 \(A_{12}=A_{20}+60\)、\(A_{16}=67-2A_{20}\)。代入第三式，得到 \(24000+32A_{20}=24192\)，故

\[
\boxed{
C\text{ 是 projective }[28,7,12]\text{ 码},
\qquad A_{12}=66,\quad A_{16}=55,\quad A_{20}=6.
}
\tag{22}
\]

这也直接证明最小重量确为十二，而不仅是至少十二。

## 超平面交数与反例范围

在 \(V=\mathcal A^*\) 中，每个超平面由唯一的非零 \(f\in\mathcal A=V^*\) 定义：

\[
H_f=\{\varepsilon\in V:\varepsilon(f)=0\}.
\]

因此

\[
|X\cap H_f|
=28-\operatorname{wt}\bigl((f(x))_{x\in F\setminus K}\bigr).
\tag{23}
\]

式 (22) 给出完整分布：

| 超平面交数 | 超平面数 |
| ---: | ---: |
| 16 | 66 |
| 12 | 55 |
| 8 | 6 |

于是 \(X\) 满足每个超平面至多十六点，并达到[一般点集二十八点界](alpha-sixteen-bound.md)。但每个超平面还至少含八点，所以没有空超平面。等价地，码 \(C\) 没有重量二十八的全一码字。

这与上述二十八点界中的另一构造形成明确区别：后者的全部点在一个仿射超平面中，因而有一个空的线性超平面，评价码含全一码字。空超平面是否存在由线性同构保持，所以两种二十八点集不线性等价。本文不据此宣称分类完毕。

本构造的全部重量仍为四的倍数，所以它是双偶码。它只反驳“二十八点极值必有空超平面”及“评价码必含全一码字”；并没有证明或反驳一般二十八点极值码是否必偶、是否必双偶。

全文只使用一般点集条件与明确代数构造，没有把 \(X\) 解释为实际设计的 alpha 集，也没有提供任何实际块或焦点配置。因此它没有判定二十八 alpha 点设计、十六焦点截面或完整二元 \(q\)-Fano plane 的存在性。

作者、主线与指定唯一非作者均已完成本文件实际全文逐式审查，结论为通过。本稿据此冻结，可供规范摘要引用。本文仅新增本稿，没有修改既有证明或规范摘要。
