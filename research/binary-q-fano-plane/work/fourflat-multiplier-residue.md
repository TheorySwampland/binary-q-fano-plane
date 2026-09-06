# 自然六维源的一个不变三次代表

本记录只针对原 `SEEDS[0]` 的 \(C_9\) 截面及其 \(X=X_{510}\) 仿射空间。[十五项成员证书](fourflat-multiplier-membership.md)已经把相对导数秩闭合为 \(309\)；这里进一步给出一个严格 \(C_9\) 等变的 **\(85\) 项几何代表**，其平移导数为零。

唯一主检验已经完成：保存的第一个立方就有非零三阶差分，因此这个代表在 \(X\) 上的实际次数 **恰为三**，不属于二次空间 \(J\)。该单一非零立方已通过独立八顶点直接回代；没有重跑六十四个立方。它是否属于旧的不变三次空间或其他新源余式，仍未判断。

## 定义与已经认证的补偿

令 \(H=\mathbb F_2^6\)，\(\mathcal C\) 为固定的四十五块截面，\(\mathcal R\) 为其 \(336\) 个残余二维方向。每个 \(L\in\mathcal R\) 带偏移 \(x_L\in H/L\)。若 \(a\in L^\perp\)，记 \(z_{L,a}=a(x_L)\)。共同平移 \(t\in H\) 把它变为 \(z_{L,a}+a(t)\)。

记 \(Q_{a,d}\) 为旧点行二次方程，\(Q'_{E,a}\) 为四维截面行二次方程；两类方程均已证明在 \(X\) 上平移不变，并且是完整扩张的必要方程。它们的具体形式都是

\[
Q=E_2(z_1,\ldots,z_{2k})+\left\lfloor\frac{k}{2}\right\rfloor\pmod2,
\qquad E_1(z_1,\ldots,z_{2k})=k\pmod2.
\]

因而局部乘子满足

\[
\delta_t(z_{L,a}Q)=a(t)Q.
\tag{1}
\]

这里 \(L\) 必须属于该行所列的残余方向；其乘子是 \(X\) 上的仿射函数。记

\[
T_\lambda=\sum_{a\ne0,\lambda}a\otimes Q'_{\ker\lambda\cap\ker a,a},
\qquad
Q_{\mathrm{tot},\lambda}=\sum_{0\ne d\in\ker\lambda}Q_{\lambda,d}.
\]

[成员回代](data/fourflat-multiplier-membership.verification.json)已认证原始函数恒等式

\[
T_1=1\otimes Q_{\mathrm{tot},1}.
\tag{2}
\]

原四维线性后果还给出，对于任意 \(b\notin\langle\lambda\rangle\)，

\[
P_b=\sum_{\substack{d\in\ker\lambda\\b(d)=1}}Q_{\lambda,d}=0
\quad\text{于 }X.
\tag{3}
\]

因此 \(Q_{\mathrm{tot},\lambda}\) 等于任意四维 \(U<\ker\lambda\) 中十五个非零点对应的旧 \(Q\) 之和。这允许把已存证书所用的 \(\ker1\cap\ker32\) 换成下面由 \(\mathbb F_4\) 几何指定的四维空间。

## 五条 \(\mathbb F_4\) 线与八十五项代表

沿用 \(\mathbb F_2[t]/(t^6+t+1)\) 的有限域编码，阶九标量为 \(\mu=6\)，置 \(\omega=\mu^3\)。标量 \(\omega\) 的阶为三，\(\omega^2+\omega+1=0\)。它在 \(H\setminus\{0\}\) 上的二十一个轨道是 \(\mathbb F_4\) 线；[既有截面记录](affine-obstruction.md)已说明这些线全是残余方向。

令 \(F_\lambda=\ker\lambda\)，\(\mathcal S_\lambda\) 为完全包含于 \(F_\lambda\) 的 \(\mathbb F_4\) 线集。其并集连同零恰为

\[
U_\lambda=F_\lambda\cap\omega F_\lambda.
\]

这是 \(\mathbb F_4\) 上的二维子空间，作为 \(\mathbb F_2\) 空间维数为四，故 \(|\mathcal S_\lambda|=5\)。每个四维 \(E<F_\lambda\) 含一条这样的线，唯有 \(E=U_\lambda\) 含五条：两个不同的四维 \(\mathbb F_2\) 子空间 \(E,U_\lambda\) 在 \(F_\lambda\) 中交于三维空间，该空间在 \(\mathbb F_4^2\) 中恰含一条 \(\mathbb F_4\) 线。

对于当前 \(\lambda=1\)，既有字符作用给出 \(g^3 1=46\)，所以 \(U_1=\ker1\cap\ker46\)。它与原成员证书的 \(K=\ker1\cap\ker32\) 相差的旧二次和恰为 \(P_{46\mathbin\oplus32}=P_{14}=0\)，因此旧十五项补偿有一个指定的换源关系。

由于 \(U_\lambda\) 中任意三维空间都含一条残余 \(\mathbb F_4\) 线，\(U_\lambda\) 不含任何 \(\mathcal C\) 块。定义

\[
\boxed{
R_\lambda=
\sum_{L\in\mathcal S_\lambda}
\sum_{a\in L^\perp\setminus\{0,\lambda\}}
z_{L,a}Q'_{\ker\lambda\cap\ker a,a}
\;+
\sum_{L\in\mathcal S_\lambda}
z_{L,\lambda}\sum_{d\in L\setminus\{0\}}Q_{\lambda,d}.
}
\tag{4}
\]

第一部分有 \(5\cdot14=70\) 项，第二部分有 \(5\cdot3=15\) 项。对固定新 flag \((E,a)\)，第一部分的乘子数量是一或五，均为奇数；因此其导数恰为 \(T_\lambda\)。第二部分的导数为

\[
\lambda\otimes\sum_{d\in U_\lambda\setminus\{0\}}Q_{\lambda,d}
=\lambda\otimes Q_{\mathrm{tot},\lambda}.
\]

结合式 (2)，\(R_1\) 是平移不变的次数至多三函数。构造使用全部五条线，且只使用 \(\mathbb F_4\) 入射关系；所以它严格 \(C_9\) 等变。令 \(g\) 为 \(\mu\) 的逆转置字符作用，则 \(gR_\lambda=R_{g\lambda}\)，并且 \(R_\lambda\) 在已认证的九元字符轨道

\[
\lambda\in\{1,61,44,46,41,28,47,20,48\}
\tag{5}
\]

上均平移不变。

这里没有把式 (2) 的原始恒等式扩展为全部六十三个 \(\lambda\) 的公式。既有六维不可约性论证证明的是所有 \(T_\lambda\) 都能由某个旧导数补偿；它本身不证明每个 \(\lambda\) 都可使用式 (4) 的同一个几何补偿规则。

## 三十五个三字符块的分解

置

\[
w_L=z_{L,\lambda},\qquad
q_L=\sum_{d\in L\setminus\{0\}}Q_{\lambda,d},\qquad
W=\sum_{L\in\mathcal S_\lambda}w_L,
\]

并对 \(L\le E<F_\lambda\) 定义

\[
C_{E,L}=\sum_{0\ne\chi\in E^\perp}z_{L,\chi}Q'_{E,\chi}.
\]

固定 \(L\) 时，七点关系给出

\[
\sum_{\substack{L\le E<F_\lambda\\\dim E=4}}Q'_{E,\lambda}
=Q_{\mathrm{tot},\lambda}.
\tag{6}
\]

具体地，在三维 \(L^\perp/\langle\lambda\rangle\) 中对七个二维子空间应用七点式并求和。每条四维行出现三次；旧点 \(d\in L\setminus\{0\}\) 出现七次，其余 \(d\in F_\lambda\setminus\{0\}\) 出现一次。所有重数均为奇数；七点式已包含常数修正，因此式 (6) 无遗漏常数。

把式 (4) 第一部分按 \(E^\perp\) 的三个字符配对，再用式 (6) 与 \(Q_{\mathrm{tot},\lambda}=\sum_Lq_L\)，得到精确分解

\[
\boxed{
R_\lambda=
\sum_{L\in\mathcal S_\lambda}
\sum_{\substack{L\le E<F_\lambda\\\dim E=4}}C_{E,L}
\;+
\sum_{L\in\mathcal S_\lambda}(W+w_L)q_L.
}
\tag{7}
\]

共有三十五个 \((E,L)\) 入射：中央 \(E=U_\lambda\) 有五个，其余三十个 \(E\) 各有一个。第二部分的每个系数是另外四个 \(w\) 之和，因此逐组平移不变。第一部分在式 (5) 的范围内整体平移不变，单个 \(C_{E,L}\) 不必不变。

还能直接看出三字符块中的混合项。把两条字符在除 \(L\) 外各方向的值分别记为 \(x\) 与 \(y\)。新行的一阶和为零，消去 \(L\) 的字符后有

\[
z_{L,\chi}Q'_{E,\chi}=E_3(z_{\ne L,\chi})+c_Ez_{L,\chi}.
\]

三个字符的线性修正相消，故

\[
C_{E,L}=E_3(x)+E_3(y)+E_3(x+y).
\tag{8}
\]

每组三个不同方向仍留下六个混合三次单项。单条方向的 \(z_a z_b z_{a+b}=0\) 不会自动消去这些跨方向项。式 (8) 在原偏移变量中是齐次三次表达；限制到仿射空间 \(X\) 后仍可能降次，尚不能据此断言它非零或实际次数为三。

## 代表与六维源的范围

固定一个新二次行而改变其局部乘子选择，会给余式加上行内平移不变差 \((z_{L,a}+z_{M,a})Q'_{E,a}\)。因此新源代表的类只有在进一步模去这些行内余式后才不依赖选择。改变旧补偿的代表则加入旧的平移不变乘子组合。

“自然六维”指 \(315\) 维压缩源映射的六维核；原始新行源及式 (4) 的函数值并不因此成为线性的六维函数族。解释六维自然类时，还须模去既有 \(1638\) 维跨行源带来的余式。九个 \(C_9\) 像也未被证明只有六维函数张成空间。

式 (4) 的八十五项允许使用局部压缩基中省略的乘子。既有局部恒等式可将其改写为所选源与 \(J\) 中修正项；所以 \(85\) 是这个明确几何表达的项数，不是冻结源基中的支撑数，更不是独立维数。

## 一个代表的有界三阶差分

新[主源码](fourflat_multiplier_residue.py)只重建式 (4) 的 \(\lambda=1\)。它不构造或消元任何二次／三次函数矩阵，也不重做旧三次矩阵；`stable_geometry()` 会按已有闭包证书重新构造原线性参数化。

设 \(x_0\in X\) 是所有 \(510\) 个自由坐标为零的特解，\(A,B,C\) 是 \(X\) 的齐次方向。对任意次数至多三函数，记

\[
D^3_{A,B,C}R(x_0)=\sum_{\epsilon\in\mathbb F_2^3}
R(x_0+\epsilon_1A+\epsilon_2B+\epsilon_3C).
\tag{9}
\]

若式 (9) 非零，则 \(R\) 不可能是二次或更低次函数。本检验的方向来自全部 \(510\) 个自由坐标，不限于六维共同平移方向；后者会因已知不变性而恒为零。脚本还逐个验证所选 \(192\) 个方向都不属于共同平移子空间，且每个立方的八个顶点互不相同。

对一个乘子 \(z_mQ\)，设 \(Z_i(A)\) 是其行字符在齐次方向 \(A\) 上的值。齐次行和为零，所以其二次极化为 \(B_Q(B,C)=\sum_iZ_i(B)Z_i(C)\)，三阶差分为

\[
D^3_{A,B,C}(z_mQ)
=Z_m(A)B_Q(B,C)+Z_m(B)B_Q(A,C)+Z_m(C)B_Q(A,B).
\tag{10}
\]

脚本按式 (10) 对八十五项求和，再独立以显式 \(\sum_{i<j}z_i z_j\) 求出每个立方的八个函数值，检查式 (9) 与式 (10) 逐位相同。它还检查输入方向满足全部旧线性闭包行，并直接检查实际用到的每个旧／新二次行在八个顶点的一阶和与常数。

全部 \(64\) 组方向固定如下：种子为 `binary-q-fano-fourflat-natural-residue-v1`；分别拼接轴名 `a`、`b`、`c`，再拼接从零开始自由坐标索引的四字节小端表示，取 SHAKE256 的八个输出字节，以低位在前编码六十四个方向值。[主输出](data/fourflat-multiplier-residue.json)完整保存：

* 八十五项的旧／新行编号、字符、残余方向及乘子字符编号；
* 五条 \(\mathbb F_4\) 线与十五点核心，\(510\) 个自由坐标对应的原坐标索引；
* 全部六十四组三个 \(510\) 位自由方向以及 \(x_0\) 的 \(1344\) 位原坐标；
* 八个顶点的六十四位取值掩码、三阶差分掩码及第一个非零立方的完整见证；
* 当前源码、成员记录、独立回代记录及全部继承输入／几何源码的哈希。

非零分支的结论严格限定为“这个固定不变代表在 \(X\) 上的实际次数为三”，因此它不在二次空间 \(J\) 中。它仍可能属于旧平移不变三次空间，或由其他新源的不变余式表示。全部六十四个差分为零时只输出 UNKNOWN，不据此宣布恒等式、降次或新的多项式核。

## 实际主执行与独立回代

主检验由 Root 唯一执行一次，正常退出，`complete` 与 `within_budget` 均为真。三阶差分掩码为 `0xc82778e2ac75e421`，最低位为一；保存的第零个立方在顶点 \(0,A,B,A+B,C,A+C,B+C,A+B+C\) 上的八个值为

\[
(0,1,1,1,1,1,0,0),\qquad D^3_{A,B,C}R_1(x_0)=1.
\tag{11}
\]

所以自然源在消去平移导数后，当前代表仍保留真正的三次部分。六维源属于相对导数核，不等于已经得到降次源；本次也没有排除通过旧不变三次源或其他新余式进一步抵消这个三次部分的可能性。

主 JSON 在生成后冻结，SHA-256 为 `18cb147832d5b340768df202db15a9855d3be795a5d945ff3e013d0f191f1e4f`。旧成员源码、审查、JSON 与原导数核均未修改。

| 执行与统计范围 | CPU 秒 | 墙钟秒 | 峰值字节 |
|---|---:|---:|---:|
| 主执行，JSON 序列化前 | 0.262046 | 0.262337 | 32145408 |
| 主执行，JSON 写入后 | 0.262523 | 0.262811 | 32260096 |
| 单立方独立回代，JSON 序列化前 | 0.100737 | 0.100984 | 29589504 |
| 单立方独立回代，JSON 写入后 | 0.101214 | 0.101458 | 29589504 |

新[独立回代源码](fourflat_multiplier_residue_verify.py)只核对已保存的首个非零立方。它按原线性参数重建三个齐次方向与八个 \(1344\) 位顶点，独立从截面入射重建六十二个新行、十五个旧行及全部八十五项，不调用主脚本或 `fourflat_rows()`。每个顶点直接重建 \(H/L\) 中的偏移，再用行中一的数量 \(w\) 计算 \(E_2=\binom w2\pmod2\)，检查全部行的一阶和、八十五项乘积及最终八个值。

[独立回代记录](data/fourflat-multiplier-residue.verification.json)已实际通过，保存了全部重建行、顶点、行重量和源乘积。它只评价一个立方的八个顶点，确认式 (11) 与主记录完全一致，并核对冻结输入／源码哈希。此次同样仅执行一次，正常退出，完成及写后预算标志均为真；两次写后 CPU 合计 \(0.363737\) 秒，最大 RSS 为 \(32260096\) 字节。

独立回代 JSON 的冻结 SHA-256 为 `56c77f0b4fd9863e7a9b06694d47948db4e6d5b243f8de331e03fa89b920fda7`。

## 资源与冻结源码

单次配置为 \(64\) 个立方、\(0.85\) CPU 秒信号及进程计时守卫、四秒墙钟守卫和 \(100\) MB RSS 检测守卫。总执行预算为至多一 CPU 秒、\(100\) MB。RSS 是检测式守卫，不是操作系统硬内存上限；最终 JSON 写入在关闭信号之后。JSON 中原 CPU、墙钟及 RSS 字段仍统计至序列化之前；stdout 另存 `cpu_seconds_total`、`elapsed_seconds_total` 和 `peak_rss_bytes_postwrite`，统计至 JSON 写入之后，并明确排除最后 stdout 自身的序列化与打印。`within_budget` 必须同时满足总 CPU 不超过一秒及峰值 RSS 不超过 \(100\) MB，否则显式返回非零退出码。

主脚本 stdout 的 `complete` 仅在正常得到次数三见证或完整的六十四个零样本 UNKNOWN 时为真。超时分支删去未完成的非零见证并记为预算停止，且以非零退出；验证失败也自然以非零退出。独立回代使用同样的资源守卫和写后统计，并且只在八十五项、七十七个行定义及单立方八点的全部核对通过后设置 `complete=true`。两次实际运行均同时核对完成状态、写后预算标志及进程退出码。

主执行在准备与静态审查通过之后由 Root 唯一调度，输出为 `data/fourflat-multiplier-residue.json`，入口为：

~~~sh
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/fourflat_multiplier_residue.py
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/fourflat_multiplier_residue_verify.py
~~~

源码拒绝已有输出，并以排他创建模式写入新记录。[独立审查](fourflat-multiplier-residue-review.md)检查理论、实现与实际主记录。冻结主源码的 SHA-256 为：

~~~text
d190a4b940ba8dce70b08e15c2daafad74709a8d9509bac1e233b596f64ba35c
~~~

独立回代源码的 SHA-256 为：

~~~text
b6f284e0e6e8350dc4b367ff9680330472b348b4c097aa1f8e1caabfa8fb7eee
~~~
