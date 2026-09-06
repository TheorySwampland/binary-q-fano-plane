# 固定七双七单骨架的邻块偏移分类

对[指定七双七单投影骨架](odd-cover-unselected.md)，七个单邻偏移的全部 128 个配置恰分成两个完整竖直剪切轨道，各有 64 个成员，唯一不变量是七位偏移之和。这两个类别在该族内部的完整 $GL(7,2)$ 等价下也不融合。每个配置的竖直剪切稳定子阶为 64，完整 GL 稳定子阶为 448。下面给出纯代数证明；这些计数不需要枚举。

## 配置与剪切

取 $H_0=\mathbb F_2^3$、$B=H_0^\vee$、$U=H_0\oplus\langle h\rangle$，并令 $V=B\oplus U$。水平空间 $H_0$ 对应原骨架中的八元域 $F$；$T:H_0\to H_0$ 是乘以 $\alpha$ 的线性变换，最小多项式为 $X^3+X+1$，阶为七。使用一组基及其对偶基，把配对写成 $a^tb$。对 $a\in H_0\setminus\{0\}$，固定

\[
L_a=\{b:a^tb=0\},\qquad d_a=h+a,\qquad s_a=Ta.
\]

给定 $\eta=(\eta_a)_{a\ne0}\in\mathbb F_2^7$，令 $\mathcal N(\eta)$ 为下列 21 个三维空间的无标号集合：

\[
\begin{aligned}
N_{a,\varepsilon}
&=\{(b,\lambda d_a):a^tb=\lambda\varepsilon,\ \lambda\in\mathbb F_2\},
&&\varepsilon\in\mathbb F_2,\\
M_a(\eta_a)
&=\{(b,\lambda s_a):a^tb=\lambda\eta_a,\ \lambda\in\mathbb F_2\}.
\end{aligned}
\]

两个双邻块始终都在集合中，交换它们不改变配置。七个单邻方向互异，每个方向的两种偏移给出不同的空间，故全部 $2^7=128$ 个 $\eta$ 确实对应不同配置。

考虑全部竖直剪切

\[
S_\Phi(b,u)=(b+\Phi(u),u),
\qquad \Phi\in\operatorname{Hom}(U,B).
\]

它们构成十二维加法群，阶为 4096。直接代入块定义得到

\[
\begin{aligned}
S_\Phi N_{a,\varepsilon}
&=N_{a,\varepsilon+a^t\Phi(h+a)},\\
S_\Phi M_a(\eta_a)
&=M_a\bigl(\eta_a+a^t\Phi(Ta)\bigr).
\end{aligned}
\]

因此每个剪切都保持此配置族。写 $R=\Phi|_{H_0}$，偏移作用恰为

\[
\eta\longmapsto\eta+\rho(\Phi),
\qquad
\rho(\Phi)_a=a^tRTa.
\]

## 位移像与稳定子

令 $A=RT$。由于 $T$ 可逆，$A$ 遍历全部三阶二元矩阵，而且

\[
q_A(a)=a^tAa
=\sum_{i=1}^3 A_{ii}a_i
+\sum_{i<j}(A_{ij}+A_{ji})a_ia_j.
\]

三个线性单项式和三个平方自由二次单项式独立：先在 $e_i$ 上取值恢复线性系数，再在 $e_i+e_j$ 上取值恢复二次系数。因此所得函数空间维数恰为六，没有额外约束。每个线性单项式在七个非零点上取一四次，每个二次单项式取一两次，故全部取值向量都具有偶和。由维数相等，

\[
\operatorname{im}\rho
=E:=\left\{\delta\in\mathbb F_2^7:
\sum_{a\ne0}\delta_a=0\right\},
\qquad \dim E=6.
\]

也可显式回代以确认没有遗漏。给定任意偶和 $\delta$，取

\[
\begin{aligned}
A_{ii}&=\delta_{e_i},\\
A_{ij}&=\delta_{e_i+e_j}+\delta_{e_i}+\delta_{e_j}
&& (i<j),\\
A_{ji}&=0 && (i<j).
\end{aligned}
\]

再令 $R=AT^{-1}$、$\Phi(h)=0$。前六个非零点的取值按构造匹配；偶和条件保证剩下的 $e_1+e_2+e_3$ 也匹配。因此 $\rho(\Phi)=\delta$。

核条件是 $A_{ii}=0$ 且 $A_{ij}=A_{ji}$，即特征二中的 alternating 矩阵：对称且对角为零。这个矩阵空间维数为三，另有 $\Phi(h)\in B$ 的三个自由位，所以

\[
\dim\ker\rho=6,\qquad
|\operatorname{Stab}_{\mathrm{shear}}\mathcal N(\eta)|=64,
\qquad
|\operatorname{Orb}_{\mathrm{shear}}\mathcal N(\eta)|=64.
\]

剪切作用是加上 $E$，故恰有偶、奇两个轨道。$\eta\equiv0$ 代表偶类，$\eta\equiv1$ 代表奇类，因为指标数为七。

## 完整 GL 等价不融合

先从 $\mathcal N(\eta)$ 内禀地恢复 $B$。不同非零投影方向的块没有共同外点，同一双占方向的两个块在外部也互补。因此唯一被多个块覆盖的线，正是 $B$ 内的七条线，每条恰出现三次；这些线张成 $B$。任何把 $\mathcal N(\eta)$ 送到 $\mathcal N(\eta')$ 的 $L\in GL(V)$ 都必须把 $B$ 保持为自身。

于是 $L$ 在分解 $V=B\oplus U$ 下具有上三角块形式，其在 $B$ 和商 $U$ 上的作用分别记为 $P,D$。商方向的块数也由配置确定：单占集合为 $H_0\setminus\{0\}$，双占集合为 $\{h+a:a\ne0\}$，唯一空方向为 $h$。故 $D$ 保持 $H_0$ 且固定 $h$，可写成 $D=Q\oplus1$。

在 $B$ 上，$P$ 把 $L_a$ 送到 $L_{P^{-t}a}$；双占方向 $h+a$ 则被送到 $h+Qa$。目标配置仍使用相同的双占方向与线标签对应，因此

\[
Q=P^{-t}.
\]

单占方向 $Ta$ 被送到 $QTa$，而目标中标签 $Qa$ 的单占方向为 $TQa$，因此进一步有

\[
QT=TQ.
\]

$T$ 的不可约三次最小多项式保证任一非零向量 $v$ 都给出基 $v,Tv,T^2v$。与 $T$ 交换的线性映射由其在 $v$ 上的值唯一确定，因此其中心化子代数恰为域 $\mathbb F_2[T]$；其中的可逆元就是七个 $T^i$。故 $Q=T^i$、$P=T^{-ti}$，所有配置间的 GL 等价都具有

\[
L=S_\Phi g^i,\qquad
g(b,x+eh)=(T^{-t}b,Tx+eh).
\]

反过来，这些映射确实保持整个配置族：剪切作用已证，$g$ 则把偏移指标按 $a\mapsto Ta$ 置换。它们都保持 $\sum_{a\ne0}\eta_a$，所以奇偶两类不可能由更大的 GL 等价融合。

因此，此指定族的集合稳定子为 $\operatorname{Hom}(U,B)\rtimes\langle g\rangle$，阶为 $4096\cdot7$。常值代表 $\eta\equiv0,1$ 都被 $g$ 固定，其完整 GL 稳定子均为 $\ker\rho\rtimes\langle g\rangle$，阶为 $64\cdot7=448$；其他配置由剪切搬运得到，稳定子共轭，阶也相同。**每个类别有 64 个本族成员，不是整个环境 GL 轨道只有 64 个元素**；环境轨道大小应为 $|GL(7,2)|/448$。

## 条件传递范围

给定偶和 $\eta$，上述显式回代给出把 $\mathcal N(0)$ 送到 $\mathcal N(\eta)$ 的实际剪切。它保持 $B$、交维数及全部线关联，并把所有可能补块与补全逐一双射。因此，[固定 $\eta=0$ 的完整联合模型](odd-cover-unselected-joint-model.md)一旦获得有效结论，其存在性、不可满足性或非负实数可行性结论均可传递到全部 64 个偶偏移配置；补全不需要具有剪切或 Singer 对称性。

本命题本身没有生成或求解该联合模型，也不把既有 119 块受限子族的排除提升为整个二十一邻块骨架的排除。它不排除奇偏移，不覆盖不同七双排列或其他投影骨架。证明只用固定定义与线性代数，没有执行脚本、枚举或网络检索；唯一非作者 **branch_review** 与 Root 均已实际全文静读并独立手推，结论为 FULL PASS，无必须修正项。
