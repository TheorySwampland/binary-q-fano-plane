# 自然张量成员检验的单分量化

本说明只针对原 \(\texttt{SEEDS[0]}\) 的 \(C_9\) 截面与 \(X_{510}\)。自然张量属于真实旧导数空间；唯一主计算给出的成员证书仅有 **\(15\) 项**，已通过独立直接回代。因此此前的 \(309/315\) 二分闭合为 **\(309\)**。

旧导数空间维数为 \(1581\)，加入新乘子导数后的联合维数为 \(1890\)。这完成了全部新源的一阶相对导数核识别，尚未判定这些源的三次符号是否产生新的低次后果。原导数核历史文件与 JSON 保持冻结，本记录保存后续成员判定及复核。

## 一个字符方向与三十一条新行

沿用[平移核记录](fourflat-multiplier-kernel.md)的

\[
D_{\mathrm{old}}=\operatorname{span}\{a\otimes Q_{a,d}\},
\qquad
T_\lambda=\sum_{a\ne0,\lambda}
a\otimes Q'_{\ker a\cap\ker\lambda,a}.
\]

这里 \(D_{\mathrm{old}}\) 已证明是旧 \(P+C+J\) 的全部导数空间，包括三次矩的导数。

任选 \(v\in H\) 使 \(\lambda(v)=1\)，置 \(B=\{b\in H^*:b(v)=0\}\)。新的因子化为

\[
\boxed{
T_\lambda=\lambda\otimes S_\lambda,
\qquad
S_\lambda=
\sum_{\substack{a(v)=1\\a\ne\lambda}}
Q'_{\ker a\cap\ker\lambda,a}.
}
\tag{1}
\]

右侧恰有三十一条新行。\(S_\lambda\) 与 \(v\) 的选择无关，且既有自然核证书给出 \(S_\lambda\in U\)。

证明如下。将 \(a\) 与 \(a+\lambda\) 配对，写为 \(b,b+\lambda\)，其中 \(0\ne b\in B\)。记 \(E_b=\ker b\cap\ker\lambda\)、\(w_L=\lambda(x_L)\)，以及新行常数 \(\kappa_E=1-c_E\)。三字符恒等式给出

\[
Q'_{E_b,b}+Q'_{E_b,b+\lambda}
=Q'_{E_b,\lambda}
+\sum_{L\le E_b}b(x_L)w_L+\kappa_{E_b}.
\]

因此 \(T_\lambda\) 除式 (1) 的 \(\lambda\) 分量外，只剩以下三个和；它们都为零：

* \(\sum_{b\ne0}b\otimes Q'_{E_b,\lambda}\)：固定字符的下降公式把 \(Q'_{E_b,\lambda}\) 扩展成五个 \(b\) 坐标上的次数至多二多项式，零点处取 \(Q_{\mathrm{tot},\lambda}\)。乘上 \(b\) 后次数至多三，低于五，故对全部 \(B\) 求和为零。
* \(\sum_b b\otimes\sum_{L\le E_b}b(x_L)w_L\)：交换求和后，每个 \(L\le\ker\lambda\) 对应三维的 \(\{b\in B:b(L)=0\}\)。其被加项关于 \(b\) 的次数至多二，故和为零。
* \(\sum_b b\otimes\kappa_{E_b}\)：\(\kappa_{E_b}=1+\sum_{C\in\mathcal C,\ C\le\ker\lambda}\mathbf1_{b|C=0}\)。每个指示函数次数至多三，乘 \(b\) 后次数至多四，仍低于五。

这里使用的求和事实是：\(\mathbb F_2^n\) 上次数小于 \(n\) 的 Boolean 多项式，其全部取值之和为零。于是式 (1) 成立。它还给出具体等价判据：

\[
\boxed{
T_\lambda\in D_{\mathrm{old}}
\iff
S_\lambda\in U_\lambda^{\mathrm{slice}},
\qquad
U_\lambda^{\mathrm{slice}}
=\{q\in U:\lambda\otimes q\in D_{\mathrm{old}}\}.
}
\tag{2}
\]

单凭 \(S_\lambda\in U\) 不能推出式 (2) 的更强条件。下文的明确旧源完成了所需成员证明。

## 四百二十项明确旧源

令 \(g\) 为阶九对称的正确字符作用，即有限域标量 \(\mu=6\) 的逆转置；域使用既有 \(\mathbb F_2[t]/(t^6+t+1)\) 编码。取

\[
b=g^3\lambda,\qquad c=g^6\lambda,\qquad b+c=\lambda.
\]

由[七点恒等式](fourflat-multiplier-kernel.md)，有精确旧源表达

\[
\boxed{
(1+g^3+g^6)T_\lambda
=\sum_{a\notin\langle b,c\rangle}
\sum_{\substack{0\ne d\in\ker a\cap\ker b\cap\ker c}}
a\otimes Q_{a,d}.
}
\tag{3}
\]

外层有六十个字符，内层恰有七个点，故右侧为 \(420\) 个指定旧行，每个系数为一。对于 \(a\in\langle b,c\rangle\setminus\{0\}\)，三个目标中的有效两项是同一四维行，恰好抵消；其余字符直接使用七点式。因此这不仅是一个维数判断，而是可逐项重建的成员证书。

\(e_9=g^3+g^6\) 是本原九阶分量的投影：在阶一、阶三分量上为零，在本原九阶分量上为一。式 (3) 于是证明

\[
T_\lambda\in D_{\mathrm{old}}
\iff e_9T_\lambda\in e_9D_{\mathrm{old}}.
\tag{4}
\]

纯理论准备阶段尚未消去式 (4) 右侧的本原分量。随后的一次二元成员检验给出了下面更短的完整旧源，不需要另外构造域表示。

## 十五项成员源与完整导数核

取六位内积编码的 \(\lambda_0=1\)、\(\eta=32\)。[保存的正证书](data/fourflat-multiplier-membership.json)为旧行源掩码 `0x7fff`，即源行零至十四，逐项都是 \(a=1\) 与 \(d=2,4,\ldots,30\)。它证明

\[
\boxed{
T_{\lambda_0}
=\lambda_0\otimes
\sum_{0\ne d\in\ker\lambda_0\cap\ker\eta}Q_{\lambda_0,d}.
}
\tag{5}
\]

由于 \(X\) 上的四维线性后果给出

\[
\sum_{\substack{d\in\ker\lambda_0\\\eta(d)=1}}Q_{\lambda_0,d}=0,
\]

式 (5) 也可写成 \(S_{\lambda_0}=Q_{\mathrm{tot},\lambda_0}\)。这两个表达均通过独立回代。十五项源可沿 \(C_9\) 传送；全部 \(\lambda\) 的成员性由下述线性论证统一得到。

令 \(\Psi:K\to\widetilde D\) 是[此前的 \(315\) 维压缩映射](fourflat-multiplier-kernel.md)。其核包含于六维对角子空间 \(i(H^*)\)，且对 \(C_9\) 不变。式 (5) 说明非零的 \(i(\lambda_0)\) 属于此核。由该六维表示的不可约性，

\[
\boxed{
\ker\Psi=i(H^*),\qquad
\dim\widetilde D=315-6=309,
\qquad T_\lambda\in D_{\mathrm{old}}\quad\forall\lambda.
}
\tag{6}
\]

主计算记录 \(\dim D_{\mathrm{old}}=1581\)，故

\[
\dim(D_{\mathrm{old}}+D_{\mathrm{new}})=1581+309=1890.
\tag{7}
\]

此前 \(33327\) 个新乘子源的一阶粗商条件，现在也成为“导数能由旧源匹配”的充要条件：各字符分量的行和投影必须来自同一个 \(\lambda\bmod\langle a\rangle\)。完整相对导数核的源维数恰为

\[
33327-309=33018=31374+1638+6.
\]

行内差、七点源以及十五项源的 \(C_9\) 像，分别提供这些源的旧导数补偿。补偿后仍需检查平移不变的三次余式；这个 \(33018\) 是源维数，不是函数维数，也不说明三次符号已经消失。

## 一次直接检验及证书

[成员源码](fourflat_multiplier_membership.py) 固定 \(\lambda=1\)，使用[原证书](data/fourflat-multiplier-kernel.json)已证明在 \(J\) 上单射的同一 \(2048\) 点评价映射。实际执行配置为：

* 点数 \(2048\)，种子 binary-q-fano-fourflat-translation-tensor-v1；原 `affine_multiplier.evaluate` 的坐标、零点和单位点规则全部复用。
* 旧矩阵仅有 \(1953\) 个 \(a\otimes Q_{a,d}\) 行，六个连续评价块，共 \(12288\) 列。原始位串约 \(3.0\) MB；不构造旧三次符号矩阵。
* 直接由六十二条原定义新行形成 \(T_1\)，再用三十一条式 (1) 行核对单分量因子化。还重建 \(g^3\lambda,g^6\lambda\) 的自然目标，逐位核对式 (3) 的 \(420\) 项旧源。
* 对旧矩阵只作一次带完整源系数的二元消元，然后约化一个目标。整个检验无需重新计算 \(J/U\) 坐标，也无需重求旧二次空间的秩。

执行前，脚本逐一核对线性闭包、原四维截面证书、导数核及自然核回代记录的哈希依赖，并要求当前几何、评价源码与原证书绑定的版本完全一致。正成员证书因评价在 \(J\) 上单射而提升为真实函数恒等式；负成员证书本身只需线性评价，即可排除真实包含关系。

源码为两种可能结果都准备了完整证书：

* **成员**：一个 \(1953\) 位旧源向量，逐项回代得到目标；由已有不可约二分，真实相对导数秩为 \(309\)。
* **非成员**：一个 \(12288\) 位线性函数，逐条检验其对全部旧行取零、对目标取一；真实相对导数秩为 \(315\)。

本次实际进入成员分支，得到式 (5) 的十五项源。这个结果只判定一阶相对导数商，不判定完整三次符号核或是否产生新的低次后果。

## 独立回代与资源

主线只执行了一次成员检验，正常完成。[独立回代源码](fourflat_multiplier_membership_verify.py) 随后仅针对已保存证书运行一次：自行重构相同自由点、原偏移与字符值，以显式逐对乘积之和计算每条 \(E_2\)，不调用主算的递推评价。它逐行流式核对旧矩阵哈希，未重做消元或存储完整张量矩阵。

[独立回代记录](data/fourflat-multiplier-membership.verification.json) 确认全部输入及冻结源码哈希、旧矩阵和目标哈希、十五项成员源、三十一项因子化、\(Q_{\mathrm{tot},1}\) 化简以及四百二十项旧源均一致。旧导数秩 \(1581\) 沿用已静审主程序的结果，本次独立回代没有另行重算该秩。

| 操作 | CPU 秒 | 墙钟秒 | 峰值字节 |
|---|---:|---:|---:|
| 唯一主成员检验 | 0.240631 | 0.253239 | 49250304 |
| 独立直接回代 | 0.190431 | 0.190497 | 36257792 |
| 合计 | 0.431062 | 0.443736 | — |

主程序设置 \(1.85\) CPU 秒信号和进程计时守卫、五秒墙钟守卫，在阶段间及每 \(128\) 个消元行检查峰值 RSS 是否达到 \(100\) MB。独立回代设置 \(0.90\) CPU 秒、四秒墙钟及 \(100\) MB RSS 守卫。两次均未触及限制；RSS 检查是程序守卫，不是操作系统硬内存上限。最终 JSON 序列化在关闭信号之后执行，计时截止点均明确保留。

可复现入口为：

~~~sh
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/fourflat_multiplier_membership.py
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/fourflat_multiplier_membership_verify.py
~~~

[独立审查](fourflat-multiplier-membership-review.md) 承接原静态审查和本次实际回代。原导数核文稿、旧审查与旧 JSON 未修改，两个运行记录分别绑定冻结源码。主成员源码的 SHA-256 为

~~~text
593a3611ceb1c54b1e17c0eb35e4b1103e6d0c0211fd866f06cb79f06619781c
~~~
