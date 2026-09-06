# 排除二十九长码中的二十五支撑最小字 circuit

**二十九点集的每个六维超平面至多含十七点时，若不存在五维十一点截面，其评价码中的最小字五元 circuit 不可能有二十五支撑。冻结的最小字归约所留下的两种形态，现在只剩二十六支撑这一种。**

这里 circuit 指线性相关、而每个真子集均线性无关的集合。本文只排除二十五支撑形态；二十六支撑形态仍未解决。因此本文尚未证明五维十一点截面必存在，也没有排除含二十九个全局 alpha 点的设计。

证明从每个最小字的双偶残余延长码出发，先约束整个七维码的双线性型、三次张量和最小字位置，再分别排除奇码和偶码。全文没有执行数学程序、枚举、求解器或研究文献检索。

## 假设与冻结输入

设

\[
X\subseteq\mathbb F_2^7\setminus\{0\},
\qquad |X|=29,
\qquad |X\cap H|\le17\quad\text{对每个六维 }H,
\]

并反设没有五维空间包含 \(X\) 的十一个点。冻结的[最小字归约](alpha-twenty-nine-minimum-circuit.md)说明：评价码 \(C\) 是 projective \([29,7,12]\) 码，其最小字集合

\[
K=\{c\in C:\operatorname{wt}(c)=12\}
\]

不含三个字 \(x,y,x+y\)。每个最小字的十七长残余，添加总奇偶位后都是双偶、自身正交的十八长码。

本文进一步反设 \(K\) 含有二十五支撑的五字 circuit

\[
c_1+\cdots+c_5=0,
\qquad L=\langle c_1,\ldots,c_5\rangle,
\qquad \dim L=4.
\tag{1}
\]

冻结的形态分析给出：五字两两的支持交数均为五，\(L\) 的非零重量谱为 \(12^5 14^{10}\)。这些事实只涉及四维子码，不假设 \(L\) 自身 projective。

## 整个码的张量与最小字位置

所有以下张量等式均在 \(\mathbb F_2\) 中。记

\[
p(x)=\operatorname{wt}(x)\pmod2,
\qquad B(x,y)=\sum_jx_jy_j,
\qquad T(z,x,y)=\sum_jz_jx_jy_j,
\]

并置 \(l_i=B(c_i,\cdot)\in C^*\)。将 \(x\) 限制到 \(c_i\) 的零坐标，其奇偶值为 \(p(x)+l_i(x)\)。残余延长码的自身正交性遂给出

\[
T(c_i,x,y)
=B(x,y)+(p+l_i)(x)(p+l_i)(y).
\tag{2}
\]

对五个 \(i\) 求和，利用 \(\sum_i c_i=0\)、\(\sum_i l_i=0\)，得到全码恒等式

\[
\boxed{B=p\otimes p+\sum_{i=1}^5l_i\otimes l_i.}
\tag{3}
\]

在前四个 \(c_i\) 上，\(B\) 的 Gram 矩阵对角为零、其余为一，即四阶 \(I+J\)。它可逆，因此 \(B|_L\) 非退化。令

\[
R=L^\perp\subseteq C.
\]

于是

\[
C=L\oplus R,
\qquad \dim R=3,
\qquad B|_R=p|_R\otimes p|_R.
\tag{4}
\]

这里允许 \(p=0\)。此时 \(B\) 的秩为四；若 \(p\ne0\)，由于 \(L\) 是偶码，\(p|_R\ne0\)，\(B\) 的秩为五。

冻结的最小字交数恒等式说明：在 \(K\) 上，以 \(B(u,v)=1\) 为边的图是完全多部图。五个 \(c_i\) 两两相邻。任意另一个最小字 \(u\) 不能与五个 \(c_i\) 全部相邻，因为

\[
\sum_i B(u,c_i)=B\left(u,\sum_i c_i\right)=0.
\]

它也不能与其中两个同时不相邻，否则完全多部图会把这两个 \(c_i\) 放入同一部。故 \(u\) 恰与一个 \(c_i\) 配对为零，与其余四个配对为一。由 \(B|_L\) 非退化，\(u\) 的 \(L\) 分量就是这个 \(c_i\)。原五个字也满足同一结论，因此

\[
\boxed{K\subseteq\bigcup_{i=1}^5(c_i+R),
\qquad K\cap R=\varnothing.}
\tag{5}
\]

再把式 (2) 分别限制到 \(R\times R\) 与 \(L\times R\)，并对第一个变量从 \(c_i\) 线性扩张到 \(L\)，得到

\[
\boxed{T(L,R,R)=0,
\qquad T(l,l',r)=B(l,l')p(r)
\quad(l,l'\in L,\ r\in R).}
\tag{6}
\]

## 生成列的仿射 XOR 约束

按分解 \(C=L\oplus R\)，把二十九个生成列写成

\[
(a,b)\in L^*\oplus R^*.
\]

这些列互异且非零。记 \(m_a\) 为固定 \(a\) 的列数，\(S_a\in R^*\) 为这些列的 \(b\) 之和，并记 \(\pi=p|_R\in R^*\)。

借助 \(B|_L\) 识别 \(L\) 与 \(L^*\)，置

\[
a_i=B(c_i,\cdot)|_L,
\qquad \mathcal P=\{a_1,\ldots,a_5\},
\qquad \mathcal Q=\{a_i+a_j:i<j\}.
\]

\(\mathcal P\) 的五点之和为零，任意四点独立。二十五支撑形态的投影重数为

\[
m_0=4,
\qquad m_a=1\ (a\in\mathcal P),
\qquad m_a=2\ (a\in\mathcal Q).
\tag{7}
\]

式 (6) 的第二个恒等式，按列展开为

\[
\sum_{a\ne0}a(l)a(l')\bigl(S_a+m_a\pi\bigr)=0
\quad(l,l'\in L).
\tag{8}
\]

在 \(L^*\cong\mathbb F_2^4\) 的十五个非零点上，无常数项、次数至多二的多项式组成十维评价空间：四个一次项与六个平方自由二次项独立。其正交补维数为五，恰为仿射线性函数。

最后一句可以直接验证：仿射线性函数乘上上述多项式，次数至多三，在 \(\mathbb F_2^4\) 全空间求和为零；被乘多项式在零点为零，因此删去零点也不改变正交性。仿射线性函数在十五点上的限制仍有维数五。

对式 (8) 的每个 \(R^*\) 分量应用此事实，得到唯一线性映射 \(A:L^*\to R^*\) 及 \(b_0\in R^*\)，使

\[
S_a+m_a\pi=Aa+b_0\qquad(a\ne0).
\]

这个公式也在 \(a=0\) 成立。事实上，\(\sum_a S_a=\pi\)，且非零投影支撑数为二十五。对上式求和给出 \(b_0=S_0\)，而 \(m_0=4\) 在二元域中为零。因此

\[
\boxed{f_a:=S_a+m_a\pi=Aa+b_0
\quad\text{对全部 }a\in L^*.}
\tag{9}
\]

对 \(a\in\mathcal Q\)，两个不同 \(b\) 的和为 \(f_a\)，故 \(f_a\ne0\)。因此仿射映射 \(a\mapsto Aa+b_0\) 的零点只能落在 \(\{0\}\cup\mathcal P\)。这六点不含仿射平面：四个不同点之和若为零，便违反 \(\mathcal P\) 的任意四点独立性。

非空零 fiber 至多有两点，而从四维到三维的线性映射每个非空 fiber 至少有两点。所以暂时只可能有两支：\(A\) 秩三且零 fiber 恰有两点，或 \(A\) 秩至多二且 \(b_0\notin\operatorname{im}A\)。这里的零 fiber 是仿射映射的零点集合，不是原生成列为零。

## 四个零投影坐标上的平均界

令 \(Z\) 为 \(a=0\) 的四个坐标。定义全码上的二次函数

\[
\nu(x)=\binom{\operatorname{wt}(x)}2\pmod2.
\]

其极化型为 \(B+p\otimes p\)，故由式 (4)，\(\nu|_R\) 是线性函数。在 \(L\) 上，\(\nu\) 等于 \(q(l)=\operatorname{wt}(l)/2\pmod2\)：原五个 \(c_i\) 的值为零，另外十个非零字的值为一。

取 \(0\ne r\in R\)，置 \(t=\operatorname{wt}(r|_Z)\)。逐坐标平均给出

\[
\sum_{l\in L}\operatorname{wt}(r+l)=200+16t.
\tag{10}
\]

这个陪集的十六个字都非零，且式 (5) 排除了十个 \(q(l)=1\) 投影位置上的重量十二。重量的奇偶与模四值分别由 \(p(r)\)、\(\nu(r)+q(l)\) 决定。由此得到下表。

| \((p(r),\nu(r))\) | \(r\) 的重量下界 | 五个 \(r+c_i\) 各自下界 | 其余十字各自下界 | 总重量下界 | \(t\) 下界 |
| --- | ---: | ---: | ---: | ---: | ---: |
| \((0,0)\) | 16 | 12 | 14 | 216 | 1 |
| \((0,1)\) | 14 | 14 | 16 | 244 | 3 |
| \((1,0)\) | 13 | 13 | 15 | 228 | 2 |
| \((1,1)\) | 15 | 15 | 13 | 220 | 2 |

特别地，限制映射 \(R\to\mathbb F_2^Z\) 单射，其像 \(D\) 是四长三维超平面码。\(Z\) 的四个 \(R^*\) 列互异且非零，并张成 \(R^*\)。所以它们的唯一关系 \(h\) 重三或四。

表中还说明：\(D\) 的重量一字上 \(p=\nu=0\)，重量二字上不能有 \((p,\nu)=(0,1)\)。这些小重量约束迫使

\[
\boxed{\nu|_R=0\quad\text{或}\quad\nu|_R=p|_R.}
\tag{11}
\]

证明如下。若 \(h\) 重四，\(D\) 是四坐标偶和码。用坐标标签 \(p_i,v_i\) 表示 \(p,\nu\) 在它上的两个线性函数。对每个重量二字 \(e_i+e_j\)，有 \(p_i=p_j\Rightarrow v_i=v_j\)。因此 \(v_i=\alpha p_i+\beta\)，而常数标签在偶和码上消失，得到 \(\nu=\alpha p\)。若 \(h\) 重三，\(D\) 是三坐标偶和码与一个自由坐标的直和；自由单位字上两函数均为零，在前三坐标上作相同论证即可。

## 二次矩排除非零仿射常数

以下外积均在三维空间 \(R^*\) 上。对 \(a\in\mathcal Q\)，把其两列写成

\[
\{\gamma_a,\gamma_a+f_a\},
\qquad u_a=\gamma_a+\pi,
\qquad v_a=u_a\wedge f_a.
\]

交换这两列不改变 \(v_a\)。对 \(a\in\mathcal P\)，其唯一列为 \(b=\pi+f_a\)。再将 \(Z\) 的四列记为 \(z_1,\ldots,z_4\)，于是

\[
\sum_jz_j=b_0,
\qquad \omega_Z=\sum_{j<k}z_j\wedge z_k.
\]

令 \(\beta(x)=x\otimes x\)，并用单射

\[
j:\Lambda^2R^*\longrightarrow R^*\otimes R^*,
\qquad j(x\wedge y)=x\otimes y+y\otimes x.
\]

恒等式 \(\beta(x+y)=\beta(x)+\beta(y)+j(x\wedge y)\) 给出每个 fiber 的二次矩：

\[
\begin{aligned}
\beta(\gamma_a)+\beta(\gamma_a+f_a)
&=\beta(f_a)+j(v_a+\pi\wedge f_a)
&& (a\in\mathcal Q),\\
\beta(\pi+f_a)
&=\beta(\pi)+\beta(f_a)+j(\pi\wedge f_a)
&& (a\in\mathcal P).
\end{aligned}
\tag{12}
\]

因为 \(f_a=Aa+b_0\) 是仿射函数，次数至多三的全空间求和给出

\[
\sum_{a\ne0}a\otimes\beta(f_a)=0,
\qquad
\sum_{a\ne0}a\otimes f_a=0.
\]

把式 (12) 代入 \(T(L,R,R)=0\)，并用 \(\sum_{a\in\mathcal P}a=0\)，得到

\[
\sum_{a\in\mathcal Q}a\otimes v_a=0.
\tag{13}
\]

不带 \(a\) 求和时，相应恒等式为

\[
\sum_{a\ne0}\beta(f_a)=\beta(b_0),
\qquad \sum_{a\ne0}f_a=b_0.
\]

再用 \(B|_R=\beta(\pi)\) 及

\[
\sum_j\beta(z_j)+\beta(b_0)=j(\omega_Z),
\]

式 (12) 给出第二个矩条件

\[
\sum_{a\in\mathcal Q}v_a=\omega_Z+\pi\wedge b_0.
\tag{14}
\]

把式 (13) 经 \(a\otimes v\mapsto Aa\wedge v\) 映入 \(\Lambda^3R^*\)。因为 \(f_a\wedge v_a=0\)、\(Aa=f_a+b_0\)，结合式 (14) 得

\[
0=b_0\wedge\sum_a v_a=b_0\wedge\omega_Z.
\tag{15}
\]

若 \(b_0\ne0\)，四列 \(Z\) 的唯一关系重三，故可写成

\[
Z=\{u,v,u+v,b_0\},
\qquad u,v,b_0\text{ 独立}.
\]

这时 \(\omega_Z=u\wedge v\)，与式 (15) 矛盾。因此

\[
\boxed{b_0=0,
\qquad \operatorname{rank}A=3,
\qquad \ker A=\{0,k\}\text{，其中 }k\in\mathcal P.}
\tag{16}
\]

\(Z\) 的四列现在组成一个不含零的仿射平面，唯一关系是四列之和为零。令 \(r_*\in R\) 为在这四列上全部取一的唯一字；其余六个非零 \(R\) 字在 \(Z\) 上都重二。

## 商投影与奇字的重量限制

重标记后可设 \(k=a_5\)。\(A(\mathcal P\setminus\{k\})\) 是四个互异非零点，和为零并张成 \(R^*\)。故存在唯一 \(0\ne g\in R\)，使

\[
O=A(\mathcal P\setminus\{k\})=\{b\in R^*:b(g)=1\},
\qquad U=\ker g\subseteq R^*.
\]

这里 \(U\) 的非零点有三个，\(O\) 有四点。十个 \(\mathcal Q\) 点经 \(A\) 投影的重数为

\[
|\{a\in\mathcal Q:Aa=f\}|=
\begin{cases}
2,&0\ne f\in U,\\
1,&f\in O.
\end{cases}
\tag{17}
\]

事实上，与 \(k\) 配对的四个和给出四个 \(O\) 点；其余六个两点和，给出 \(U\) 的三个非零点各两次。

对 \(r\in R\)，定义 \(l_r=A^t r\in L\)，即

\[
a(l_r)=(Aa)(r)=f_a(r)\quad(a\in L^*).
\]

\(A\) 满秩，故 \(r\ne0\Rightarrow l_r\ne0\)。记 \(\widehat q(a)=q(a^\sharp)\)，其中 \(a^\sharp\in L\) 由 \(B(a^\sharp,\cdot)=a\) 定义。\(\widehat q\) 在 \(\mathcal P\) 上为零，在 \(\mathcal Q\) 上为一。\(q\) 的二次 Gauss 和是

\[
\sum_{l\in L}(-1)^{q(l)+a(l)}
=-4(-1)^{\widehat q(a)}.
\tag{18}
\]

这由 \(q\) 的六个零点、十个一点以及平移 \(l\mapsto l+a^\sharp\) 直接得到。

现在取奇字 \(r\in R\setminus\{r_*\}\)。它在 \(Z\) 上重二，故式 (10) 的总重量为二百三十二。令

\[
n_a(r)=\sum_{b\text{ 位于 }a\text{ 的 fiber}}(-1)^{b(r)}.
\]

Walsh 反演关系为

\[
n_a(r)=\frac1{16}\sum_{l\in L}
\bigl(29-2\operatorname{wt}(r+l)\bigr)(-1)^{a(l)}.
\tag{19}
\]

实际 fiber 则要求

\[
n_a(r)=-(-1)^{f_a(r)}\quad(a\in\mathcal P),
\qquad
n_a(r)=
\begin{cases}
0,&f_a(r)=1,\\
\pm2,&f_a(r)=0
\end{cases}
\quad(a\in\mathcal Q).
\tag{20}
\]

若 \(\nu(r)=0\)，各字重量可写为

\[
\operatorname{wt}(r+l)=14-(-1)^{q(l)}+4e_l,
\qquad e_l\ge0,
\qquad \sum_l e_l=1.
\]

设唯一 \(e_l=1\) 的位置为 \(l_0\)。式 (18)、式 (19) 对 \(a\in\mathcal P\) 给出

\[
n_a(r)=-\frac{1+(-1)^{a(l_0)}}2.
\]

\(\mathcal P\) 的 fiber 大小为一，不能出现零值，所以所有 \(a(l_0)=0\)。\(\mathcal P\) 张成 \(L^*\)，故 \(l_0=0\)。再由式 (20)，全部 \(f_a(r)=0\ (a\in\mathcal P)\)，迫使 \(r=0\)，矛盾。

如果 \(p\ne0\)，\(R\) 有四个奇字，其中至少三个不等于 \(r_*\)。结合式 (11)，以上矛盾说明必须有 \(\nu|_R=p|_R\)。于是对任何奇 \(r\ne r_*\)，改写为

\[
\operatorname{wt}(r+l)=14+(-1)^{q(l)}+4e_l,
\qquad e_l\ge0,
\qquad \sum_l e_l=3.
\]

令 \(k_a=\sum_{a(l)=1}e_l\)。式 (18)、式 (19) 分别给出

\[
n_a(r)=k_a-1\ (a\in\mathcal P),
\qquad n_a(r)=k_a-2\ (a\in\mathcal Q).
\]

因为 \(0\le k_a\le3\)，结合式 (20) 的允许值，得到 \(k_a=2f_a(r)\) 对全部 \(a\ne0\) 成立。因此

\[
\sum_l e_l(-1)^{a(l)}=1+2(-1)^{a(l_r)},
\qquad e=\delta_0+2\delta_{l_r}.
\tag{21}
\]

第二个等式是第一个等式的 Walsh 反演，零频率也因 \(\sum e_l=3\) 而相符。尤其对 \(a\in\mathcal Q\)，若 \(f_a(r)=0\)，则 \(n_a(r)=-2\)，该 fiber 的两个列值 \(b(r)\) 都为一。由于 \(p(r)=1\)，这给出关键限制

\[
\boxed{r\text{ 奇},\ r\ne r_*,\ f_a(r)=0
\quad\Longrightarrow\quad u_a(r)=0.}
\tag{22}
\]

## 奇码的两种矛盾

固定 \(R^*\) 的非零体积形式，以此识别 \(\Lambda^2R^*\cong R\)，将 \(v_a\) 的像记为 \(w_a\)。若 \(w_a\ne0\)，它是 \(u_a\) 与 \(f_a\) 的唯一共同非零核字。

\(Z\) 是仿射平面，其 \(\omega_Z\) 是方向平面 \(\ker r_*\) 的非零二向量，故它的像为 \(r_*\)。式 (13)、式 (14) 因此成为

\[
\sum_{a\in\mathcal Q}a\otimes w_a=0,
\qquad \sum_{a\in\mathcal Q}w_a=r_*,
\qquad \sum_{a\in\mathcal Q}f_a\otimes w_a=0.
\tag{23}
\]

最后一式由第一式施加 \(A\) 得到。反设 \(p\ne0\)。

若 \(p(r_*)=0\)，四个奇字都适用式 (22)。对于 \(f_a\ne\pi\)，\(\ker f_a\) 中有两个不同的奇字，所以式 (22) 迫 \(w_a=0\)。只可能剩下 \(f_a=\pi\) 的一或两个 \(\mathcal Q\) 原像。两个不同非零原像线性独立，故式 (23) 的第一式又迫这些 \(w_a\) 全部为零，与总和为 \(r_*\) 矛盾。

若 \(p(r_*)=1\)，置

\[
H=\ker r_*\subseteq R^*,
\qquad E=\ker\pi\subseteq R.
\]

两者均二维，彼此的评价配对非退化。只有 \(f_a\in H\setminus\{0\}\) 或 \(f_a=\pi\) 才可能有 \(w_a\ne0\)：其他 \(f_a\) 的核中含有两个不同于 \(r_*\) 的奇字。

对 \(0\ne f\in H\)，令 \(r_f\) 为 \(\ker f\) 中除 \(r_*\) 外的唯一奇字，并置 \(h_f=r_f+r_*\)。\(h_f\) 是 \(E\cap\ker f\) 的唯一非零字。式 (22) 说明该 \(f\) 的所有 \(w_a\) 都为零或 \(r_f\)，故记其总和为 \(\lambda_f r_f\)。再记 \(f_a=\pi\) 的总和为 \(W_\pi\in E\)。

在式 (23) 的最后一式第二因子施加 \(\pi\)，并在中间式施加 \(\pi\)，分别得到

\[
\sum_{0\ne f\in H}\lambda_f f=0,
\qquad \sum_{0\ne f\in H}\lambda_f=1.
\]

二维空间的三个非零点只容许全部 \(\lambda_f=1\)。三个 \(h_f\) 之和为零，故三个 \(r_f\) 之和为 \(r_*\)，总和式再给出 \(W_\pi=0\)。第一矩遂要求

\[
\sum_{0\ne f\in H}f\otimes h_f=0.
\tag{24}
\]

但取 \(H\) 的基 \(f_1,f_2\) 与 \(E\) 的对偶基 \(e_1,e_2\)，左侧等于

\[
f_1\otimes e_2+f_2\otimes e_1
+(f_1+f_2)\otimes(e_1+e_2)
=f_1\otimes e_1+f_2\otimes e_2\ne0.
\]

因此奇码的两支均不可能，剩下

\[
\boxed{p=0.}
\tag{25}
\]

## 偶码的三次根空间与列重数

式 (11) 现在给出 \(\nu|_R=0\)，所以 \(R\) 的非零字重量均为四的倍数。它们不能是重量十二的最小字，故都至少重十六。

对六个 \(r\in R\setminus\{0,r_*\}\)，式 (10) 的总重量为二百三十二。若五个 \(c_i+r\) 都不是最小字，则这六个 \(q(l)=0\) 位置的重量均至少十六，其他十字至少十四，总重量至少

\[
6\cdot16+10\cdot14=236>232,
\]

矛盾。所以每个这样的 \(r\) 至少有一个 \(c_i+r\) 为最小字。

由于 \(B|_R=0\)，该最小字的配对函数仍为 \(l_i\)。对它与 \(c_i\) 分别使用式 (2)，相减得到 \(T(r,C,C)=0\)。六个这样的字张成 \(R\)，遂有

\[
\boxed{T(R,C,C)=0.}
\tag{26}
\]

特别地，\(T(R,R,R)=0\) 消灭了 \(R^*\cong\mathbb F_2^3\) 上全部无常数、次数至多三的平方自由单项式总和；重复使用张量变量也包含一次与二次项。这七个单项式的评价张成非零七点上的全部函数。因此每个非零 \(b\in R^*\) 的生成列重数都是偶数。

\(R\) 的七个非零字都至少重十六。每个活跃坐标在四个字上取一，所以 \(R\) 的支撑至少为 \(7\cdot16/4=28\)。其支撑又是偶数且至多二十九，故恰为二十八，七个非零字全部重十六。Walsh 反演给出每个非零 \(b\) 的重数

\[
m_b=-\frac14\sum_{0\ne r\in R}(-1)^{b(r)}16=4.
\tag{27}
\]

因此七个非零 \(b\) 各出现四次，\(b=0\) 恰出现一次。\(\mathcal P\) 的 singleton 列满足 \(b=Aa\)，所以这唯一列已经是 \((k,0)\)。

固定一个非零 \(b\)，其四个 \(L^*\) 投影互异，记它们的和为 \(S'_b\)。式 (26) 的 \(T(R,R,L)=0\) 说明：函数 \(b\mapsto S'_b\) 与三维二元空间非零七点上的全部一次、二次单项式正交。这个六维评价空间的正交补仅为常数函数，所以 \(S'_b\) 是共同常量。再由整个码为偶码，以及唯一 \(b=0\) 列 \(k\)，得到

\[
\boxed{S'_b=k\qquad(0\ne b\in R^*).}
\tag{28}
\]

这四个 \(a\) 不能有两个相差 \(k\)，否则另外两个之和为零，违反互异性。因此它们的四个 \(f=Aa\) 互异，而且和为零。

## 七点图的最终矛盾

以 \(R^*\) 的七个非零点为图 \(G\) 的顶点。对每个 \(a\in\mathcal Q\)，将它的两个列 \(b,b+f_a\) 连成一条边，并赋予颜色 \(f_a=Aa\)。两个端点均非零，因为唯一 \(b=0\) 列已经是 \((k,0)\)。

图没有重复边。若相同端点来自两个不同 \(a\)，它们具有相同 \(f\)，故两个 \(a\) 相差 \(k\)，与式 (28) 后的四个 \(f\) 互异相矛盾。所以 \(G\) 是十边简单图；每个非零 \(U\) 色出现两次，每个 \(O\) 色出现一次。

顶点 \(b\) 的四个生成列由以下三项组成：图中关联的边；若 \(b\in O\)，一个 \(\mathcal P\) singleton 列，其 \(f=b\)；若 \(b\in Z\)，一个 \(a=0\) 列，其 \(f=0\)。因此

\[
\deg_G(b)=4-\mathbf1_O(b)-\mathbf1_Z(b).
\tag{29}
\]

这四个 \(f\) 之和为零。对 \(g\) 求值可知：图中跨越 \(U\setminus\{0\}\) 与 \(O\) 的边度，再加 \(\mathbf1_O(b)\)，为偶数。跨边总共四条，恰对应四个 \(O\) 色；而四个 \(O\) 顶点的跨边度均为正奇数，故每个恰为一。

所以 \(O\) 诱导图的顶点度为 \(2-\mathbf1_Z(b)\)。令 \(M\) 为该诱导图在四点完全图中的补图，则

\[
\deg_M(b)=1+\mathbf1_Z(b)\qquad(b\in O).
\tag{30}
\]

对每个 \(0\ne f\in U\)，七点中颜色为 \(f\) 的可能边只有：\(U\setminus\{0\}\) 内唯一的一条边，以及 \(O\) 内互不相交的两条边。\(G\) 必须选择其中两条，故 \(O\) 内未被 \(G\) 选中的该颜色边至多一条。这些未选边正是 \(M\) 的边，所以 \(M\) 至多三边，每种非零 \(U\) 色至多出现一次。

\(Z\) 与 \(O\) 都是 \(R^*\) 中不含零的四点仿射平面。若 \(Z=O\)，式 (30) 使 \(M\) 四个顶点的度均为二，需要四条边，矛盾。

若 \(Z\ne O\)，两平面恰交于两点，式 (30) 使 \(M\) 的度型为 \((2,2,1,1)\)。它恰有三边，是一条四点路径，而且三条边的颜色分别是 \(U\) 的三个不同非零点。沿路径求首尾顶点之差，等于三条边颜色之和；这个和为零，迫使两个端点相同，仍是矛盾。

偶码也不可能存在。结合前面的奇码排除，完成

\[
\boxed{\text{无五维十一点截面的二十九点集，不能含二十五支撑的最小字五元 circuit。}}
\tag{31}
\]

## 剩余条件

冻结的最小字归约保证：若这样的二十九点集没有五维十一点截面，其评价码必含支撑为二十五或二十六的最小字五元 circuit。本文排除了前者，因此现在只剩二十六支撑形态，其四维子码非零重量谱为 \(12^5 14^9 22^1\)。

本文没有分析完二十六支撑形态，没有证明五维十一点截面必存在，也没有构造无此截面的二十九点反例。一般点集的码论条件仍不同于真实 alpha 点、焦点与实际块的兼容条件；二十九个 alpha 点的设计尚未排除，全局二十九点界未改变，完整二元 \(q\)-Fano plane 的存在性未判定。

作者、主线与唯一非作者审稿者均已实际阅读全文，完成纯手推审查并通过。
