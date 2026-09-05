# 四维截面乘子的平移核与六维缺口

本文固定此前 \(\texttt{SEEDS[0]}\) 给出的原显式 \(C_9\) 四十五块截面，以及它的 \(510\) 位空间 \(X\)。全部数值秩、自然核认证和不可约二分均限定于这个模型，不迁移到其他新构造的合法截面。

该模型中新四维截面乘子的一阶全局平移导数可以完整压缩。模去旧二次空间 \(U\) 后，它的精确秩为 **\(309\)**，因此新三次方向超出旧 \(14970\) 维空间的下界从 \(274\) 提高到 \(309\)。这个导数商有自然的精确序列：

\[
0\longrightarrow H^*
\xrightarrow{\lambda\mapsto(\lambda+\langle a\rangle)_a}
\bigoplus_{a\in H^*\setminus\{0\}}H^*/\langle a\rangle
\longrightarrow D\longrightarrow0,
\qquad \dim D=315-6=309.
\tag{1}
\]

这里处理的是完整新族的导数商，不是全部三次符号核。进一步的纯理论还把模去**真实旧导数空间**后的维数缩为仅有 \(309\) 或 \(315\) 两种可能。下一项最小精确实验只需判断一个自然张量是否属于 \(1953\) 条旧导数张量的张成空间，无需重做旧三次矩阵。

本批两次获准小检查合计 \(0.408740\) CPU 秒，峰值 \(36798464\) 字节。未运行旧 \(14970\) 维系统的矩阵、完整新乘子矩阵、短轨道分批或 SAT。尚未由新乘子得到新的二次、线性或常数后果。

## 空间与平移导数

沿用已审查的非空 \(510\) 位仿射空间 \(X\)，以及

\[
U=\operatorname{span}\{Q_{a,d}\},\quad \dim U=1300,
\qquad
J=U+\operatorname{span}\{Q'_{E,a}\},\quad \dim J=1574.
\]

[既有二次证书](fourflat-obstruction.md) 给出

\[
J\cap\mathcal B_{\le1}(X)=\{0\},\qquad \dim(J/U)=274.
\tag{2}
\]

\(H=\mathbb F_2^6\) 的全局平移 \(x_L\mapsto x_L+h\) 保持 \(X\)，并保持所有旧 \(Q\) 与新 \(Q'\)。这个作用是自由的：固定全部陪集的 \(h\) 必须属于全部残余方向，而其中已有两个不交的二维方向。因此它给出六维平移子空间 \(T\cong H\)。选择一个仿射截面，写成

\[
X\cong T\oplus Y,\qquad \dim Y=504.
\]

这里的选择只用于证明与分解，不要求未知扩张具有对称性。\(J\) 中的函数只依赖 \(Y\)，而同一字符行的任意偏移值可写为

\[
z_{L,a}(t,y)=a(t)+\beta_{L,a}(y),
\]

其中 \(\beta\) 为仿射线性函数。故

\[
\Delta_h(z_{L,a}Q'_{E,a})=a(h)Q'_{E,a}.
\tag{3}
\]

所有本批新旧至多三次生成行的平移差分都属于 \(J\)，再次平移差分则为零。因此其导数可视作 \(H^*\otimes J\) 中的张量。若这类生成行的某个组合降为二次，则其平移差分同时属于 \(J\) 和 \(\mathcal B_{\le1}(X)\)，由式 (2) 必为零。换言之，任何可能的新二次后果都必须是全局平移不变的函数。

## 旧三次矩没有扩大旧导数空间

记 \(O\) 为旧局部乘子、全部三次矩及 \(J\) 的张成空间。它是[旧完整空间的至多三次部分](affine-moment-multiplier.md)。每条旧点行至少有一个保留乘子，且

\[
\Delta_h(z_{L,a}Q_{a,d})=a(h)Q_{a,d}.
\]

于是旧局部乘子的导数张成

\[
D_{\mathrm{old}}=
\operatorname{span}\{a\otimes Q_{a,d}:a\ne0,\ d\in\ker a\setminus\{0\}\}
\subseteq H^*\otimes U.
\tag{4}
\]

三次矩的导数也属于这个更小的空间。固定 \(d\)，一条三次矩使用四个独立测试字符 \(a_1,\ldots,a_4\)，令 \(A=\langle a_1,\ldots,a_4\rangle\)。[矩差分与七行恒等式](affine-moment-cubic.md) 给出

\[
\delta M=
\sum_{i=1}^4 a_i\otimes
\sum_{0\ne v\in\langle a_j:j\ne i\rangle}Q_{v,d}.
\]

写 \(v=\sum_i v_i a_i\)，其系数为

\[
\sum_{i:v_i=0}a_i=\sum_i a_i+v.
\]

同一旧 parity 空间上已有精确恒等式 \(\sum_{0\ne v\in A}Q_{v,d}=0\)。因此

\[
\boxed{\delta M=\sum_{0\ne v\in A}v\otimes Q_{v,d}\in D_{\mathrm{old}}.}
\tag{5}
\]

又因 \(\delta J=0\)，式 (4) 恰为整个 \(O\) 的导数空间；不需要再添加 \(315\) 条矩导数行。

## 固定字符的五维压缩

固定非零 \(a\)，记 \(F_a=\ker a\)。四维截面由

\[
E_b=\ker a\cap\ker b
\]

给出，其中 \(b\) 是 \(H^*/\langle a\rangle\) 的非零元；每个 \(a\) 恰有三十一个这样的行。令

\[
S_b=\{d\in F_a:b(d)=1\},\quad
P_b=\sum_{d\in S_b}Q_{a,d},\quad
Q_{\mathrm{tot},a}=\sum_{d\in F_a\setminus\{0\}}Q_{a,d}.
\]

[八十五条线性后果的几何恒等式](affine-relation-symmetry.md) 说明，在旧 parity 空间上 \(P_b\) 等于相应四维行的线性必要条件。因此在 \(X\) 上

\[
P_b=0\quad\text{对全部 }b.
\tag{6}
\]

当 \(b=0\) 时，这只是空和为零，不把 \(E_0=F_a\) 当成四维空间。

置 \(c_{a,d}=\binom{k_{a,d}}2\bmod2\)，定义

\[
F_a(b)=
\sum_{d\in S_b}(R_{a,d}+c_{a,d}Q_{a,d})
+E_2\bigl((b(d)Q_{a,d})_{d\in F_a\setminus\{0\}}\bigr).
\tag{7}
\]

此定义对 \(b=0\) 也适用，且 \(F_a(0)=0\)。[旧 parity 上的四维截面下降恒等式](fourflat-obstruction.md)，加上式 (6)，给出

\[
Q'_{E_b,a}=Q_{\mathrm{tot},a}+F_a(b)
\quad(b\ne0).
\tag{8}
\]

式 (7) 的显式四次表达在这里实际是二次函数。对两个字符 \(b,c\) 极化，线性求和部分抵消，而第二初等对称式满足

\[
\begin{aligned}
F_a(b+c)+F_a(b)+F_a(c)
&=P_bP_c+\sum_d b(d)c(d)Q_{a,d}^{\,2}\\
&=\sum_d b(d)c(d)Q_{a,d}\in U_a,
\end{aligned}
\tag{9}
\]

其中 \(U_a=\operatorname{span}\{Q_{a,d}:d\in F_a\setminus\{0\}\}\)。第二步同时使用式 (6) 和 Boolean 恒等式 \(Q^2=Q\)，不能仅凭旧 parity 删去 \(P_bP_c\)。

所以 \(b\mapsto[Q'_{E_b,a}]\in J/U\) 严格线性。全部 \(1953\) 个导数源先经满射

\[
\pi:\mathbb F_2^{1953}\longrightarrow
K:=\bigoplus_{a\ne0}H^*/\langle a\rangle,
\qquad \dim K=63\cdot5=315.
\tag{10}
\]

其局部核维数为 \(63(31-5)=1638\)。若一条源行是 \((E_b,a)\)，\(\pi\) 将它映到第 \(a\) 个分量的 \(b+\langle a\rangle\)。

还有更短的几何源公式。若 \(b,c\) 在 \(H^*/\langle a\rangle\) 中独立，令 \(K_{a,b,c}=\ker a\cap\ker b\cap\ker c\)，则由式 (8)、式 (9) 并加入两个为零的 \(P_b,P_c\)，得到

\[
\boxed{
Q'_{E_b,a}+Q'_{E_c,a}+Q'_{E_{b+c},a}
=\sum_{d\in K_{a,b,c}\setminus\{0\}}Q_{a,d}.
}
\tag{10a}
\]

系数化简为 \(1+bc+b+c=(1+b)(1+c)\)，故右侧恰有七条旧点行。这是 \(X\) 上的精确恒等式，不只是商空间中的关系。

## 精确的三百零九维导数商

定义

\[
D=\operatorname{span}\{a\otimes[Q'_{E,a}]\}
\subseteq H^*\otimes(J/U).
\tag{11}
\]

[一次小探针](fourflat_multiplier_kernel.py) 使用确定性 \(2048\) 个评价点，先检查旧二次空间和联合二次空间的评价秩。它们分别达到已独立证明的实际上界 \(1300\) 与 \(1574\)，所以评价在 \(J\) 上单射，诱导了 \(J/U\) 的**精确** \(274\) 位坐标。此后构造的 \(1953\times1644\) 张量矩阵才可用于证明式 (11) 的真实秩。

结果为

\[
\operatorname{rank}D=309,
\qquad\dim\ker(\mathbb F_2^{1953}\to D)=1644.
\tag{12}
\]

全部 \(1644\) 个源核都保存并回代为零。这里只使用有限评价达到已知上界后获得的单射性，没有把任意抽样零值认定为恒等式。

由式 (10)，\(K\to D\) 的核恰为六维。[后处理](fourflat_multiplier_kernel_project.py) 在已保存的矩阵坐标中检验自然源

\[
s_\lambda=\sum_{a\ne0,\ a\ne\lambda}
e_{(\ker a\cap\ker\lambda,\,a)}.
\tag{13}
\]

对六个标准基字符 \(\lambda\)，每个 \(s_\lambda\) 都回代张量为零，也都约化进入已保存的完整源核。它在 \(K\) 中的投影正是

\[
i(\lambda)=(\lambda+\langle a\rangle)_{a\ne0}.
\]

\(i\) 是线性单射：任意非零 \(\lambda\) 都可选择 \(a\ne0,\lambda\)，使对应分量非零。故六个自然源压缩后独立，结合 \(315-309=6\) 证明

\[
\boxed{\ker(K\to D)=i(H^*).}
\tag{14}
\]

这给出了式 (1)，不是根据六维这个数值猜测自然核。六条关系的存在由完整源回代证明，其穷尽性由独立性及精确秩共同证明。

## 全部新乘子系数的必要条件

对每行保留前 \(M-1\) 个乘子，写新族中的任意源组合为

\[
f_{\mathrm{new}}=
\sum_{(E,a)}\sum_{L\text{ 为该行保留方向}}
b_{E,a,L}\,z_{L,a}Q'_{E,a}.
\]

令 \(s_{E,a}=\sum_L b_{E,a,L}\)。同一行的导数不依赖 \(L\)，所以式 (14) 给出精确判据：

\[
\boxed{
\delta f_{\mathrm{new}}\equiv0\pmod{H^*\otimes U}
\iff
\exists\lambda\in H^*,\quad
\sum_Es_{E,a}\,(b_E+\langle a\rangle)
=\lambda+\langle a\rangle\quad\forall a\ne0.
}
\tag{15}
\]

这里 \(E=\ker a\cap\ker b_E\)，选择 \(b_E\) 的另一代表不影响公式。完整 \(33327\) 维源空间的这个导数核维数为

\[
(33327-1953)+1638+6=33018.
\tag{16}
\]

其中 \(31374\) 维来自同一行内乘子系数和为零，\(1638\) 维来自固定字符的线性压缩，最后六维来自共同的 \(\lambda\)。这些是**源空间**维数；不宣称对应的函数或三次符号独立。

旧族导数模 \(U\) 为零，而本批全部可能的二次余项也有零导数。因此 \(309\) 个独立导数类证明新三次符号模旧族至少新增 \(309\) 维。式 (15) 也给出任意候选三次抵消必须满足的完整一阶约束。

## 真实旧导数商只有两种维数

式 (9) 的误差更具体地属于 \(U_a\)，所以乘上 \(a\) 后属于 \(D_{\mathrm{old}}\)。式 (8) 中的统一差 \(a\otimes Q_{\mathrm{tot},a}\) 也属于 \(D_{\mathrm{old}}\)。因此同一个 \(315\) 维空间 \(K\) 还自然映到

\[
\widetilde D=
\frac{D_{\mathrm{old}}+
\operatorname{span}\{a\otimes Q'_{E,a}\}}
{D_{\mathrm{old}}}.
\tag{17}
\]

记此满射为 \(\Psi\)。再模去 \(H^*\otimes U\) 得到式 (11)，所以

\[
\ker\Psi\subseteq i(H^*),\qquad
309\le\dim\widetilde D\le315.
\]

已有 \(C_9\) 标量对称保持全部这些空间与映射。\(\Psi\) 对它等变，故 \(\ker\Psi\) 是对角 \(H^*\) 的 \(C_9\) 子模。阶九标量在 \(H\) 上的最小多项式是

\[
\Phi_9(x)=x^6+x^3+1,
\]

它在 \(\mathbb F_2\) 上不可约，因为 \(2\) 模 \(9\) 的乘法阶为六。对偶表示同样不可约。因此

\[
\boxed{
\ker\Psi=0\ \text{或}\ i(H^*),
\qquad \dim\widetilde D=315\ \text{或}\ 309.
}
\tag{18}
\]

这里仅使用已固定模型的对称性来研究方程空间，没有假设扩张解保持 \(C_9\)。字符承受标量的逆转置作用；若实际生成字符轨道，不能直接把六位内积编码当成同一个有限域乘法作用。

## 下一项精确实验

取任意非零 \(\lambda\)，例如第一标准字符。只需检验

\[
T_\lambda=
\sum_{a\ne0,\ a\ne\lambda}
a\otimes Q'_{\ker a\cap\ker\lambda,a}
\quad\text{是否属于 }D_{\mathrm{old}}.
\tag{19}
\]

式 (14) 已证明它属于 \(H^*\otimes U\)，所以可用 \(6\cdot1300=7800\) 位精确坐标。旧导数空间由 \(1953\) 行生成；加入式 (19) 仅多一行。若它属于旧空间，不可约性迫使整个六维自然族属于旧空间，\(\dim\widetilde D=309\)；若不属于，则 \(\ker\Psi=0\)，\(\dim\widetilde D=315\)。

这一实验需重建旧二次行及式 (19) 的六十二条新二次行，使用与本批相同、已认证在 \(J\) 上单射的评价映射。先按六个字符分量分别求和，再取得这六个和的 \(U\) 坐标；单条新 \(Q'\) 本身不必属于 \(U\)。随后只需消元一个至多 \(1954\times7800\) 的位矩阵，并保存单行包含证书或非零商坐标。原始行位串约 \(1.91\) MB；总 CPU 与解释器内存仍应在下一次执行前独立估算和设限。

本批未执行式 (19) 的检验，也没有把 \(309/315\) 二分擅自选成其中一项。

## 导数核之后仍有三次障碍

即便式 (19) 已解决，一阶导数也不能穷尽三次符号核。令 \(q_{E,a}\) 是 \(Q'_{E,a}\) 的二次符号，\(\beta_{L,a,1}\) 是 \(\beta_{L,a}\) 的线性部分。在所选 \(T\oplus Y\) 坐标中，新乘子的三次符号分为两块：

\[
\sigma_3(z_{L,a}Q'_{E,a})
=a\otimes q_{E,a}
+\beta_{L,a,1}\wedge q_{E,a},
\tag{20}
\]

分别属于 \(T^*\otimes\Lambda^2Y^*\) 与 \(\Lambda^3Y^*\)。Boolean 最高次平方自由乘法对应这里的外积。

同一行两个乘子之和已消掉第一块：

\[
\sigma_3\bigl((z_{L,a}+z_{M,a})Q'_{E,a}\bigr)
=(\beta_{L,a,1}+\beta_{M,a,1})\wedge q_{E,a}.
\tag{21}
\]

这解释了式 (16) 中巨大的行内不可见部分。它可能是非零的平移不变三次函数，不能因为导数为零便认为次数已经降低。这 \(31374\) 维行内源部分由约束乘子空间中的外积映射

\[
\bigoplus_r W_r\otimes\langle q_r\rangle
\longrightarrow\Lambda^3Y^*,\qquad
\ell\otimes q_r\longmapsto\ell\wedge q_r
\]

描述。这里 \(W_r\) 由该行允许的乘子差给定，而非任意 \(Y^*\)。完整剩余还包括 \(1638\) 个固定字符跨行关系，以及在 \(\dim\widetilde D=309\) 情况下的六个自然 \(\lambda\) 源；它们需先减去具有相同导数的旧乘子组合，才成为平移不变的余式。若 \(\dim\widetilde D=315\)，则那六个非零源不进入完整导数核。

因此待检验的完整相对导数核有 \(33012\) 或 \(33018\) 个源维数，分别对应式 (18) 的两种情况；这些源的三次符号还要模去旧平移不变三次符号。行内外积映射只是其一部分。仅列出张量核或形式上的 Koszul 关系不能代替完整检查；只有确证三次符号消失后，才可计算所得二次残余并与 \(J\) 比较。

式 (10a) 也把部分剩余问题转为旧二次式的非局部乘子：若残余方向 \(L\le K_{a,b,c}\)，可将该式乘以 \(z_{L,a}\)。左边的三个乘子均属于新族，右边是七项 \(z_{L,a}Q_{a,d}\)，其中只有 \(d\in L\) 的项是旧同一行乘子。为每个其余 \(d\) 选择一个旧行内方向 \(J_d\ni d\)，减去相应旧乘子后，剩下的是

\[
\sum_{d\in K_{a,b,c}\setminus L}
(z_{L,a}+z_{J_d,a})Q_{a,d},
\]

每个系数都平移不变。这个等式给出了可追溯的受限乘子族，仍未证明其三次符号消失。

因此本批完成了自然导数核的完整识别及下一实验的缩小，仍未证明新乘子不产生低次后果，也未找到这样的后果。

## 证据与资源

* [导数商源码](fourflat_multiplier_kernel.py) 与[完整记录](data/fourflat-multiplier-kernel.json) 保存 \(2048\) 点规则、旧/联合二次秩、\(1953\) 个商坐标、\(1644\) 个完整源核、矩阵哈希及冻结源码与依赖哈希。
* [自然核后处理](fourflat_multiplier_kernel_project.py) 与[后处理记录](data/fourflat-multiplier-kernel-project.json) 保存六个 \(\lambda\) 的原始源、压缩源、完整核包含检查及张量回代。它只读已有记录，没有重建评价或三次矩阵。

评价规则固定为种子 binary-q-fano-fourflat-translation-tensor-v1，使用共享 `affine_multiplier.evaluate`：先放零点及 \(510\) 个单位点，再由 SHAKE256 对种子字节与四字节小端自由变量编号生成其余位，低位优先。式 (12) 的认证依赖评价达到既有精确秩上界，而非对种子的统计假设。

| 操作 | CPU 秒 | 墙钟秒 | 峰值字节 |
|---|---:|---:|---:|
| 导数商及完整源核 | 0.393622 | 0.395351 | 36798464 |
| 自然六维核回代 | 0.015118 | 0.015130 | 26738688 |
| 合计 | 0.408740 | 0.410481 | — |

第一项设置 \(0.94\) CPU 秒、三秒墙钟及 \(150\) MB 阶段守卫；第二项设置 \(0.09\) CPU 秒守卫。两者均正常完成，没有超时重启。计时在导入主要模块之前开始，记录为最终 JSON 序列化之前的进程 CPU 与墙钟时间。原有冻结代码与证书未修改。

单独入口为：

~~~sh
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/fourflat_multiplier_kernel.py
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/fourflat_multiplier_kernel_project.py
~~~

源码、精确证书承接及最终全文已通过[独立只读审查](fourflat-multiplier-kernel-review.md)。审查特别核对了旧 \(P+C+J\) 的全部导数、七点关系的统一项、六维自然核、不可约二分，以及完整剩余并不止于行内乘子差的界限；没有额外数值复算。
