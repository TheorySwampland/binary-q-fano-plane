# 奇异极化像迫使仿射平面方向重复

本文研究有限域 \(E=\mathbb F_{64}\) 上的置换 \(F(x)=T(x^5)+L(x)+e\)，其中 \(T,L\) 为 \(\mathbb F_2\)-线性映射。主结论是：只要 \(T\) 奇异，\(\mathrm{AG}(3,4)\) 的全部三百三十六条仿射直线在 \(F\) 下的像就必有重复的二元平面方向。

状态：完整消息证明已通过主线逐式纯手核对。本文件是该证明的详细转录，已通过作者、主线与指定唯一非作者的实际逐式全文复核，覆盖全部三十九个编号式、六行矩阵表及联合推论。本文没有执行研究程序、枚举、求解器或网络检索，没有读取旧程序或数据，也没有修改其他证明或规范摘要。

## 设定与主结论

记

\[
K=\mathbb F_4=\mathbb F_2(\omega),\qquad
\omega^2+\omega+1=0,\qquad E=\mathbb F_{64}.
\tag{1}
\]

把 \(E\) 同时看作三维 \(K\)-空间和六维 \(\mathbb F_2\)-空间。本文中的“方向”是像空间中的二维二元线性子空间。一条仿射 \(K\)-直线是 \(x+Ku\)，其中 \(u\ne0\)；这样的直线共有

\[
\frac{4^3-1}{4-1}\cdot\frac{4^3}{4}
=21\cdot16=336.
\tag{2}
\]

设

\[
F(x)=T(x^5)+L(x)+e,
\qquad T,L\in\operatorname{End}_{\mathbb F_2}(E),
\qquad e\in E,
\tag{3}
\]

并假定 \(F\) 是 \(E\) 的置换。由于 \(x\mapsto x^4\) 二元线性，\(F\) 的二元代数次数至多为二。它的极化为

\[
B(u,v):=F(u+v)+F(u)+F(v)+F(0)
=T\bigl(\beta(u,v)\bigr),
\qquad
\beta(u,v)=uv^4+u^4v.
\tag{4}
\]

映射 \(\beta\) 是交替的 \(K\)-双线性映射，因为 \(a^4=a\) 对所有 \(a\in K\) 成立。特别地，同一 \(K\)-直线上的两个向量满足

\[
\beta(au,bu)=0
\qquad(a,b\in K).
\tag{5}
\]

因此 \(F\) 在每条仿射 \(K\)-直线上的限制都是二元仿射映射。再由单射性，其像恰为一个二元仿射平面，方向为

\[
\operatorname{dir}F(x+Ku)
=\{F(x+h)+F(x):h\in Ku\}.
\tag{6}
\]

这三百三十六个像平面互不相同，因为源直线互不相同而 \(F\) 是双射。

**定理。** 在上述条件下，若 \(T\) 奇异，则至少两个不同的像平面具有相同方向。证明中若出现 \(0\ne k\in\ker T\) 且 \(T(\omega k)\ne0\) 的分支，实际可得到四对方向分别相同的不同像平面。

## 极化参数可以取遍 \(E\)

先证明由 \(\beta\) 诱导的映射

\[
\widehat\beta:\bigwedge\nolimits_K^2E\longrightarrow E,
\qquad u\wedge v\longmapsto\beta(u,v),
\tag{7}
\]

是 \(K\)-线性同构。两边都是三维 \(K\)-空间。若 \(v\ne0\)，则

\[
\beta(u,v)=v^5\bigl((u/v)+(u/v)^4\bigr)=0
\quad\Longleftrightarrow\quad u/v\in K.
\tag{8}
\]

最后一个等价来自 \(X^4+X\) 在 \(E\) 中的根恰为 \(K\)：\(K\) 中的四个元素已经给出该四次多项式的全部根。加上 \(v=0\) 的情形，\(\beta(u,v)=0\) 当且仅当 \(u,v\) 在 \(K\) 上线性相关。

三维空间的每个非零二向量都可分解。具体地，选基 \(e_1,e_2,e_3\)，若二向量的 \(e_1\wedge e_2\) 系数 \(a\ne0\)，则

\[
a\,e_1\wedge e_2+b\,e_1\wedge e_3+d\,e_2\wedge e_3
=\left(e_1+\frac da e_3\right)\wedge(ae_2+be_3).
\tag{9}
\]

其他情形可重排基使一个非零系数位于此处。非零二向量的这个分解必由两个线性独立向量组成，故其 \(\widehat\beta\)-像非零。于是 \(\widehat\beta\) 单射，由维数即为同构。

现在利用 \(T\) 奇异，选取

\[
0\ne k\in\ker T,\qquad
\beta(u,v)=k,\qquad
H=Ku+Kv,\qquad c=T(\omega k).
\tag{10}
\]

上面的同构和可分解性保证可选到这样的 \(u,v\)，且二者在 \(K\) 上线性独立。因此 \(H\) 是四维二元空间。

## 核包含所选 \(K\)-直线的分支

若 \(c=0\)，则 \(T(k)=T(\omega k)=0\)，而 \(1,\omega\) 是 \(K\) 的二元基，故 \(Kk\subseteq\ker T\)。对每个 \(h=au\in Ku\)，

\[
B(v,h)=T\bigl(a\beta(v,u)\bigr)=T(ak)=0.
\tag{11}
\]

因此

\[
F(v+h)+F(v)=F(h)+F(0)
\qquad(h\in Ku).
\tag{12}
\]

两条源直线 \(Ku\) 与 \(v+Ku\) 不同，式（12）说明它们的像方向完全相同。本分支已证。

## 非零一维极化像

以下设 \(c\ne0\)。这部分不假设 \(\ker T\) 含有任何 \(K\)-直线。记 \(\operatorname{Tr}(a)=a+a^2\) 为 \(K/\mathbb F_2\) 的迹；它满足 \(\operatorname{Tr}(1)=0\)、\(\operatorname{Tr}(\omega)=1\)。由式（10）和 \(T\) 的二元线性性，

\[
T(ak)=c\operatorname{Tr}(a)
\qquad(a\in K).
\tag{13}
\]

写 \(h=au+bv\)、\(h'=a'u+b'v\)。由 \(\beta\) 的 \(K\)-双线性性，

\[
B(h,h')=c\,\sigma(h,h'),
\qquad
\sigma(h,h')=\operatorname{Tr}(ab'+a'b).
\tag{14}
\]

形式 \(\sigma\) 是交替二元双线性形式，而且非退化。若 \(a\ne0\)，可选 \(b'\) 使 \(\operatorname{Tr}(ab')=1\)，并取 \(a'=0\)；若 \(a=0,b\ne0\)，则交换两坐标作同样选择。因此每个非零 \(h\) 都能与某个 \(h'\) 配对为一。

此外，\(H\) 中的每个一维 \(K\)-子空间都是 \(\sigma\)-全迷向的二维二元子空间，因为同一 \(K\)-直线中的两向量使式（14）中的行列式为零。取二次型

\[
q(au+bv)=\operatorname{Tr}(ab),
\qquad
q(h+h')+q(h)+q(h')=\sigma(h,h').
\tag{15}
\]

选 \(y\notin H\)。于是 \(E=H\oplus Ky\)，四个集合 \(\lambda y+H\)，\(\lambda\in K\)，将 \(E\) 分割。对每个 \(\lambda\)，存在二元线性映射 \(L_\lambda:H\to E\)，使

\[
F(\lambda y+h)=F(\lambda y)+L_\lambda(h)+c\,q(h).
\tag{16}
\]

事实上，以右式定义 \(L_\lambda\)，它在零点为零，而其极化由式（14）和（15）相消，故二元线性。极化恒等式还给出

\[
L_\lambda(h)+L_\mu(h)
=B((\lambda+\mu)y,h).
\tag{17}
\]

## 四个投影超平面的二重覆盖

令

\[
\pi:E\longrightarrow Q=E/\langle c\rangle,
\qquad A_\lambda=\pi\circ L_\lambda.
\tag{18}
\]

每个 \(A_\lambda\) 都单射。反设存在 \(0\ne h_0\in\ker A_\lambda\)。则 \(L_\lambda(h_0)\in\langle c\rangle\)，并且对所有 \(h\in H\)，

\[
F(\lambda y+h+h_0)+F(\lambda y+h)
=L_\lambda(h_0)+c\bigl(q(h_0)+\sigma(h,h_0)\bigr).
\tag{19}
\]

因 \(\sigma\) 非退化，\(h\mapsto\sigma(h,h_0)\) 取遍 \(\mathbb F_2\)。式（19）右端因此取到零，违反 \(F\) 的单射性。

所以

\[
M_\lambda=A_\lambda(H),\qquad
z_\lambda=\pi F(\lambda y),\qquad
Y_\lambda=z_\lambda+M_\lambda
=\pi F(\lambda y+H)
\tag{20}
\]

是五维 \(Q\) 中的四个仿射超平面。\(\pi\) 在每份 \(F(\lambda y+H)\) 上单射；而 \(F\) 为置换，\(\pi\) 的每个纤维恰有两个点。因此

\[
\sum_{\lambda\in K}\mathbf 1_{Y_\lambda}(z)=2
\qquad(z\in Q).
\tag{21}
\]

至少两个 \(M_\lambda\) 相等。为直接证明这一点，对每个 \(\lambda\) 取唯一的非零二元线性泛函 \(a_\lambda\in Q^*\)，使 \(\ker a_\lambda=M_\lambda\)，并令 \(b_\lambda=a_\lambda(z_\lambda)\)。式（21）等价于

\[
\sum_{\lambda\in K}(-1)^{b_\lambda}(-1)^{a_\lambda(z)}=0
\qquad(z\in Q).
\tag{22}
\]

不同二元字符的正交性可由对 \(Q\) 求和直接验证。将式（22）乘以 \((-1)^{a(z)}\) 再求和，得到对每个非零 \(a\in Q^*\)，

\[
\sum_{\lambda:\,a_\lambda=a}(-1)^{b_\lambda}=0.
\tag{23}
\]

因此出现过的每个法向都至少出现两次，所需的一对相同方向确实存在。

事实上四个方向全都相同。对任意 \(\lambda\ne\mu\)，由式（17）和 \(\beta\) 的 \(K\)-双线性性，

\[
\operatorname{im}(A_\lambda+A_\mu)
=\pi T\bigl(\beta((\lambda+\mu)y,H)\bigr)
=\pi T\bigl(\beta(y,H)\bigr)=:P.
\tag{24}
\]

第二个等号使用 \((\lambda+\mu)H=H\)，不要求 \(T\) 为 \(K\)-线性。选择已知的一对 \(M_\lambda=M_\mu=M\)，则式（24）给出 \(P\subseteq M\)。对其他 \(\nu\)，\(A_\nu=A_\lambda+(A_\nu+A_\lambda)\) 的像也包含于 \(M\)，而它的维数为四，故

\[
M_\nu=M\qquad(\nu\in K).
\tag{25}
\]

空间 \(Q\) 只有两个 \(M\)-陪集。式（21）于是说明，四个 \(Y_\nu\) 中恰有两个等于其中一个陪集，另外两个等于另一个陪集。

## 互补二次图具有共同辛形式

选 \(\lambda\ne\mu\) 使 \(Y_\lambda=Y_\mu=Y\)。两份像 \(F(\lambda y+H)\)、\(F(\mu y+H)\) 不相交，各自经 \(\pi\) 双射到 \(Y\)，所以它们在三十二点的仿射五维空间 \(\pi^{-1}(Y)\) 内互补。

选一个共同的二元仿射截面 \(s:Y\to E\)，使 \(\pi s(z)=z\)。两份像可唯一写成二次函数的图

\[
F\left(\nu y+A_\nu^{-1}(z-z_\nu)\right)
=s(z)+c\,Q_\nu(z),
\qquad z\in Y,\quad \nu\in\{\lambda,\mu\}.
\tag{26}
\]

这里 \(A_\nu:H\to M\) 是线性同构，\(Q_\nu:Y\to\mathbb F_2\) 的次数至多为二。由每个 \(\pi\)-纤维的两个点必须分别属于两份像，

\[
Q_\mu(z)=Q_\lambda(z)+1
\qquad(z\in Y).
\tag{27}
\]

对任意 \(m,n\in M\)，式（26）的二阶差分以及式（14）给出

\[
\begin{aligned}
&Q_\nu(z)+Q_\nu(z+m)+Q_\nu(z+n)+Q_\nu(z+m+n)\\
&\hspace{2em}=\sigma(A_\nu^{-1}m,A_\nu^{-1}n)=:\tau_\nu(m,n).
\end{aligned}
\tag{28}
\]

仿射截面在二阶差分中消失，故此式与 \(z\) 无关。每个 \(\tau_\nu\) 都非退化，而式（27）又表明

\[
\tau_\lambda=\tau_\mu=:\tau.
\tag{29}
\]

因此在同一个四维二元辛空间 \((M,\tau)\) 中，

\[
\mathcal S_\nu=
\{A_\nu(p):p\le H,\ \dim_K p=1\},
\qquad \nu\in\{\lambda,\mu\},
\tag{30}
\]

都是辛线 spread：每族有五个两两仅交于零的全迷向二维子空间，并将 \(M\setminus\{0\}\) 分割。

## 四维二元辛空间的 spread 必相交

下面完整证明所需有限几何引理。“辛线”在本节指全迷向二维子空间，其非零点有三个。

**引理。** 四维二元辛空间恰有六个辛线 spread。每条辛线属于其中两个；两个不同的 spread 恰有一条公共辛线。

**证明。** 全空间有十五个非零点。固定非零点 \(p\)，经过 \(p\) 的辛线对应于二维空间 \(p^\perp/\langle p\rangle\) 的一维子空间，故恰有三条。按点与线的关联计数，辛线总数为

\[
\frac{15\cdot3}{3}=15.
\tag{31}
\]

固定辛线 \(P\)。与 \(P\) 有非零交的辛线包括 \(P\) 自身，以及经过其三个非零点的各两条其他辛线，共七条。因此与 \(P\) 仅交于零的辛线恰有八条。

现固定两条仅交于零的辛线 \(P,Q\)。它们互为拉格朗日补空间，可选基将辛形式写成

\[
\tau((x,y),(x',y'))=x^{\mathsf T}y'+(x')^{\mathsf T}y,
\qquad P=\{(x,0)\},\quad Q=\{(0,y)\},
\tag{32}
\]

其中 \(x,y\in\mathbb F_2^2\)。与 \(Q\) 仅交于零的二维子空间都是图 \(\{(x,Ax):x\in\mathbb F_2^2\}\)。该图同时避开 \(P\) 当且仅当 \(A\) 可逆；它全迷向当且仅当 \(A\) 对称。对称矩阵 \(\left(\begin{smallmatrix}a&b\\b&d\end{smallmatrix}\right)\) 的行列式为 \(ad+b\)，所以所有可逆对称矩阵恰为以下四个：

\[
I=\begin{pmatrix}1&0\\0&1\end{pmatrix},\quad
J=\begin{pmatrix}0&1\\1&0\end{pmatrix},\quad
U=\begin{pmatrix}0&1\\1&1\end{pmatrix},\quad
V=\begin{pmatrix}1&1\\1&0\end{pmatrix}.
\tag{33}
\]

这也自含证明了：同时避开两条不交辛线的辛线恰有四条。

两个图只交于零，当且仅当对应矩阵的和可逆。全部六对如下：

| 矩阵对 | 和 | 是否可逆 |
| --- | --- | --- |
| \(I,J\) | \(\left(\begin{smallmatrix}1&1\\1&1\end{smallmatrix}\right)\) | 否 |
| \(I,U\) | \(V\) | 是 |
| \(I,V\) | \(U\) | 是 |
| \(J,U\) | \(\left(\begin{smallmatrix}0&0\\0&1\end{smallmatrix}\right)\) | 否 |
| \(J,V\) | \(\left(\begin{smallmatrix}1&0\\0&0\end{smallmatrix}\right)\) | 否 |
| \(U,V\) | \(I\) | 是 |

因此唯一的三个两两不交的图来自 \(I,U,V\)。连同 \(P,Q\)，它们组成唯一包含 \(P,Q\) 的五线 spread：五条线两两不交，共含十五个非零点。反过来，任何包含 \(P,Q\) 的 spread 都必须从式（33）的四个图中选择其余三条，所以唯一性已证。

不交辛线的无序对共有 \(15\cdot8/2=60\) 对，每个 spread 含十对，而每一对只属于一个 spread。因此 spread 数为

\[
\frac{15\cdot8/2}{\binom52}=6.
\tag{34}
\]

固定辛线 \(P\)，其八条不交辛线在包含 \(P\) 的 spread 中每四条分为一组，故 \(P\) 恰属于两个 spread。不同 spread 至多共享一条线，否则不交线对的唯一延拓性会使它们相同。于是十五条辛线分别确定十五个不同的 spread 无序对；而六个 spread 总共也只有 \(\binom62=15\) 对。因此每对不同 spread 都恰共享一条辛线。引理得证。

即使两个 spread 相同，也显然有公共线。应用引理于式（30），可取

\[
D\in\mathcal S_\lambda\cap\mathcal S_\mu.
\tag{35}
\]

## 四对平行像平面

令 \(p_\nu=A_\nu^{-1}(D)\)，\(\nu\in\{\lambda,\mu\}\)。由式（30），每个 \(p_\nu\) 都是 \(H\) 中的一维 \(K\)-子空间。仿射四维空间 \(Y\) 恰有四个 \(D\)-陪集。对每个这样的仿射平面 \(C\subset Y\)，式（26）中的源点构成一条仿射 \(K\)-直线

\[
\ell_{\nu,C}
=\{\nu y+A_\nu^{-1}(z-z_\nu):z\in C\}.
\tag{36}
\]

由式（26）和（27），它们的像满足

\[
F(\ell_{\mu,C})=F(\ell_{\lambda,C})+c.
\tag{37}
\]

这两份像都是二元仿射平面，也可以从 \(D\) 全迷向而二次图限制于 \(C\) 后变为仿射函数直接看出。它们不同且不相交，因为源直线分别位于两个不相交的 \(H\)-陪集中，\(F\) 又单射。式（37）说明两平面的方向相同。

四个不同的 \(C\) 给出八条不同源直线，因而得到四对不同像平面，每一对内部方向相同。结合式（12）的另一分支，奇异 \(T\) 的全部情形均已覆盖，主定理得证。

## 任意点重标号的联合推论

本节把主定理与两份独立新证明联合使用：[仿射四元线函数的二次刚性](affine-line-function-rigidity.md)给出其式（35）的完整向量正规形；[Gold 置换的一般二元线性扰动仍有重复方向](affine-gold-linear-perturbation.md)给出其式（39）的精确方向重数。本稿作者已实际全文读取这两个数学输入。本节不把它们当作本稿内已经重新证明的结论。

**联合推论。** 任意点双射 \(F:E\to E\) 对 \(\mathrm{AG}(3,4)\) 的三百三十六条直线进行重标号，都不可能同时满足：全部像块是二元仿射平面，而且它们的方向两两不同。

**证明。** 假定全部像块为二元仿射平面。每个二元仿射平面的四个点之和为零，所以 \(F\) 满足所有原仿射 \(K\)-直线上的向量四点和条件。刚性定理逐坐标排除三次及更高次，并给出唯一的形式

\[
F(x)=T(x^5)+L(x)+e,
\qquad T,L\in\operatorname{End}_{\mathbb F_2}(E).
\tag{38}
\]

若 \(T\) 奇异，由本稿主定理已有重复方向。若 \(T\) 可逆，在输出上作仿射归一化，得到置换

\[
\widetilde F(x)=T^{-1}(F(x)+e)
=x^5+R(x),
\qquad R=T^{-1}\circ L.
\tag{39}
\]

可逆二元线性映射双射地作用于二维子空间，输出平移又不改变方向，所以 \(F\) 与 \(\widetilde F\) 的方向重数完全一致。Gold 扰动定理说明后者恰有六十三个双重方向与二百一十个单重方向，共二百七十三个不同方向。因此可逆分支也必重复。两分支穷尽全部 \(T\)，联合推论得证。

这项结论限定于以 Desarguesian 仿射几何 \(\mathrm{AG}(3,4)\) 为底层设计的点重标号族。原来的三百三十六条四点线构成一个 \(2\text{-}(64,4,1)\) 设计，点双射保持每个点对恰被覆盖一次；这里排除的是该同构类在二元仿射六维空间中同时实现“全部块为仿射平面”和“方向互异”。本稿没有把任意 \(2\text{-}(64,4,1)\) 设计归入这个同构类，也没有排除所有弱仿射扩张或证明完整三百八十一块二元 \(q\)-Fano plane 不存在。
