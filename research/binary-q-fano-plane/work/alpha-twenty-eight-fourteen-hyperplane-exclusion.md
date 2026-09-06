# 二十八点集的十四饱和超平面排除

**七维二元空间中，任意二十八个互异非零点若每个超平面至多含十六点，则至少有十五个超平面恰含十六点，至少有三十个五维空间恰含十点。** 本文排除先前十四个饱和超平面的取等情形，不判断十五或三十是否可达到。

证明先把十四个最小字法向识别为四维子空间的非零点删去一点，再用该四维子码的列重数，把缺失字的重量限制为十六或二十四。两个分支均由外部陪集的重量约束直接排除；原码不被假定为偶码，也不被假定含全一码字。

完整消息证明已经作者与主线逐桥纯手核对通过。本文件的全部二十九个编号式及推导也已通过作者、主线与指定唯一非作者的实际全文逐式纯手审查。本文仅新增这份证明记录，没有执行研究程序、枚举、求解器或网络检索，没有读取旧 native 记录，也没有修改冻结来源或规范摘要。

## 一般点集与已冻结输入

设

\[
V=\mathbb F_2^7,\qquad
X\subseteq V\setminus\{0\},\qquad
|X|=28,
\qquad |X\cap H|\le16
\tag{1}
\]

对每个六维超平面 \(H\le V\) 成立。记

\[
\begin{aligned}
\mathcal H_{16}&=\{H\le V:\dim H=6,\ |X\cap H|=16\},
&h&=|\mathcal H_{16}|,\\
\mathcal W_{10}&=\{W\le V:\dim W=5,\ |X\cap W|=10\},
&N&=|\mathcal W_{10}|.
\end{aligned}
\tag{2}
\]

作者已实际阅读全文[二十八 alpha 点必有非 beta 十点截面](alpha-twenty-eight-nonbeta-ten-section.md)，并核对它所用的[十六长最小字计数定理范围](sixteen-point-minimum-word-count.md#一般十六点集的翻译与范围)。后者证明任意 projective 二元 \([16,6,d\ge6]\) 码至少有六个重量六字，不要求原码为偶码或含全一码字；其达到六个的实例只是一般码与点集。

前一来源在式 (1) 的一般点集前提下已证明：每个 \(W\in\mathcal W_{10}\) 的三个包含超平面都属于 \(\mathcal H_{16}\)，每个 \(H\in\mathcal H_{16}\) 至少包含六个 \(\mathcal W_{10}\) 成员。若以 \(\nu_H\) 计这个包含数，则

\[
\nu_H\ge6,\qquad
3N=\sum_{H\in\mathcal H_{16}}\nu_H\ge6h,
\qquad h\ge14.
\tag{3}
\]

本文只加强式 (3) 的一般数量界。beta 与 non-beta 的结论仍需另加实际设计假设，放在最后说明。

因为 \(28>16\)，\(X\) 张成 \(V\)。评价映射因而给出一个维数七的 projective 二元码

\[
c_\lambda=(\lambda(x))_{x\in X},\qquad
\operatorname{wt}(c_\lambda)=28-|X\cap\ker\lambda|\ge12
\quad(0\ne\lambda\in V^*).
\tag{4}
\]

定义全部重量十二字的非零法向集合

\[
\Lambda=\{\lambda\in V^*\setminus\{0\}:\operatorname{wt}(c_\lambda)=12\},
\qquad |\Lambda|=h.
\tag{5}
\]

固定 \(\lambda\in\Lambda\)。每个 \(W\in\mathcal W_{10}\)、\(W\subset\ker\lambda\)，都给出一个无序对 \(\{\mu,\lambda+\mu\}\subseteq\Lambda\setminus\{\lambda\}\)。这些对来自 \(W\) 的另外两个包含超平面；不同 \(W\) 的两元组互不相交，否则两个 \(W\) 同为两个给定超平面的交。式 (3) 因此保证每个 \(\lambda\) 至少有六个这样的无序对。

## 十四元法向集合的加法封闭

反设 \(h=14\)。对固定 \(\lambda\in\Lambda\)，满足 \(\lambda+\mu\in\Lambda\) 的 \(\mu\in\Lambda\setminus\{\lambda\}\)，在对合 \(\mu\mapsto\lambda+\mu\) 下两两配对。它们至少有十二个，而总共只有十三个候选，所以准确有十二个。

因此每个 \(\lambda\) 准确有一个不同的 \(\mu\in\Lambda\)，使 \(\lambda+\mu\notin\Lambda\)。这个关系对称，故这些不相加的无序对恰构成七对完美匹配。令 \(Q\) 为这七对的和所组成的集合，暂不假定这些和相同；只知道 \(|Q|\le7\)。

置

\[
A=\Lambda\cup\{0\},\qquad |A|=15,
\qquad C=A+A.
\]

两个相同元素的和为零，与零相加仍在 \(A\) 中；不同的非零元素若不是上述匹配对，其和就在 \(\Lambda\) 中。因此

\[
C\subseteq A\cup Q,
\qquad 15\le|C|\le22.
\tag{6}
\]

任取 \(x\in C\)，写成 \(x=a+b\)、\(a,b\in A\)。两个十五点集合 \(A+a\)、\(A+b\) 都包含于 \(C\)，所以

\[
|A\cap(A+x)|
=|(A+a)\cap(A+b)|
\ge30-|C|\ge8.
\tag{7}
\]

现在取任意 \(x,y\in C\)。\(A\cap(A+x)\) 与 \(A\cap(A+y)\) 都是十五点集合 \(A\) 中至少八点的子集，故存在共同点 \(t\)。于是 \(t+x,t+y\in A\)，并且

\[
x+y=(t+x)+(t+y)\in C.
\tag{8}
\]

因此 \(C\) 包含零且对加法封闭，是二元线性子空间。式 (6) 使其大小只能为十六。记该四维子空间为 \(L\)，则 \(A\) 只缺 \(L\) 的一个元素；这个元素非零，记为 \(q\)。得到

\[
\boxed{\dim L=4,\qquad \Lambda=L\setminus\{0,q\}.}
\tag{9}
\]

这也证明七对不相加元素的和全为 \(q\)，但式 (6)–(8) 没有预先使用这个结论。这里的集合引理只用十四点及每点恰有一个不相加对象，不调用外部加法组合定理。

## 四维子码的列重数

仍在 \(h=14\) 的反设下。令

\[
d=\operatorname{wt}(c_q).
\]

由于 \(q\notin\Lambda\)，且式 (4) 给出全码最小重量至少十二，故 \(13\le d\le28\)。式 (9) 又说明

\[
\operatorname{wt}(c_\ell)=12
\quad(\ell\in L\setminus\{0,q\}),
\qquad
\operatorname{wt}(c_a)\ge13
\quad(a\in V^*\setminus L).
\tag{10}
\]

置 \(K=\operatorname{ann}(L)\le V\)，则 \(\dim K=3\)。自然评价投影

\[
\pi:V\longrightarrow L^*,\qquad
\pi(x)(\ell)=\ell(x)
\]

的核为 \(K\)。对 \(v\in L^*\)，令 \(n_v=|X\cap\pi^{-1}(v)|\)。以下用 \(\ell(v)\) 简记自然配对 \(v(\ell)\)。这些是原点集按投影划分的列重数；限制到 \(L\) 后允许零列与重复列，不再假定这个四维子码本身 projective。

令 \(w_\ell=\operatorname{wt}(c_\ell)\)。各坐标的符号和给出

\[
\sum_{v\in L^*}n_v(-1)^{\ell(v)}=28-2w_\ell.
\tag{11}
\]

字符正交关系为

\[
\sum_{\ell\in L}(-1)^{\ell(v)}
=\begin{cases}16,&v=0,\\0,&v\ne0.\end{cases}
\]

对式 (11) 反演，当 \(v\ne0\) 时，常数项二十八消失，而十四个重量十二字与 \(q\) 给出

\[
\begin{aligned}
n_v
&=-\frac18\sum_{\ell\in L}w_\ell(-1)^{\ell(v)}\\
&=-\frac18\left(12\sum_{\ell\in L\setminus\{0\}}(-1)^{\ell(v)}
+(d-12)(-1)^{q(v)}\right)\\
&=\frac{12-(d-12)(-1)^{q(v)}}8.
\end{aligned}
\tag{12}
\]

因为 \(q\ne0\)，\(L^*\) 中有七个非零向量满足 \(q(v)=0\)，八个向量满足 \(q(v)=1\)。因此

\[
\boxed{
n_v=\begin{cases}
3-d/8,&v\ne0,\ q(v)=0,\\
d/8,&q(v)=1.
\end{cases}}
\tag{13}
\]

零投影列数也准确为

\[
n_0
=28-7(3-d/8)-8(d/8)
=7-d/8.
\tag{14}
\]

式 (13) 的整数性使 \(d\) 被八整除。结合 \(13\le d\le28\)，只有下列两个分支：

| \(d\) | 零投影列数 \(n_0\) | 七个非零 \(q(v)=0\) 纤维各含列数 | 八个 \(q(v)=1\) 纤维各含列数 |
| --- | ---: | ---: | ---: |
| \(16\) | \(5\) | \(1\) | \(2\) |
| \(24\) | \(4\) | \(0\) | \(3\) |

记 \(Z=X\cap K\)，即零投影列组成的原点集。原始 \(X\) 的 projective 性质保证 \(Z\) 中的点非零且互异。\(|Z|=4\) 或五，而 \(K\) 的任意真子空间至多有三个非零点，所以 \(Z\) 张成 \(K\)。

限制映射 \(V^*\to K^*\) 的核正是 \(L\)。故任意非零 \(\alpha\in K^*\) 的任意延拓 \(a\in V^*\)，以及全部 \(a+\ell\)、\(\ell\in L\)，都在 \(L\) 外，适用式 (10) 的重量至少十三。

## 重量二十四分支的平方和矛盾

先设 \(d=24\)，于是 \(|Z|=4\)。对 \(0\ne\alpha\in K^*\)，令 \(s_\alpha=|\{z\in Z:\alpha(z)=1\}|\)。每个非零 \(z\in K\) 被七个非零泛函中的四个取值一，因此

\[
\sum_{0\ne\alpha\in K^*}s_\alpha=4|Z|=16.
\tag{15}
\]

所以可选一个非零 \(\alpha\)，使其在 \(Z\) 上的重量 \(s\le2\)。取任意延拓 \(a\in V^*\)。现在只有八个 \(q(v)=1\) 的非零纤维，每个恰有三列。定义

\[
\varepsilon_v=\sum_{x\in X\cap\pi^{-1}(v)}(-1)^{a(x)},
\qquad
F(\ell)=\sum_{q(v)=1}\varepsilon_v(-1)^{\ell(v)}
\quad(\ell\in L).
\tag{16}
\]

每个 \(\varepsilon_v\) 是三个符号之和，因而是非零奇数。对陪集字，零投影列贡献固定重量 \(s\)，其余二十四列的符号和为 \(F(\ell)\)，所以

\[
\operatorname{wt}(c_{a+\ell})
=s+12-\frac12F(\ell)\ge13.
\tag{17}
\]

因此 \(F(\ell)\le2s-2\le2\)。全部参与求和的纤维满足 \(q(v)=1\)，又给出 \(F(\ell+q)=-F(\ell)\)。对所有 \(\ell\) 同时使用上界，便有

\[
|F(\ell)|\le2\qquad(\ell\in L).
\tag{18}
\]

另一方面，对式 (16) 的平方展开并使用字符正交，八个不同纤维的交叉项全部消失，得到

\[
\frac1{16}\sum_{\ell\in L}F(\ell)^2
=\sum_{q(v)=1}\varepsilon_v^2
\ge8.
\tag{19}
\]

式 (18) 却使左边至多四，矛盾。重量二十四分支被排除。

## 重量十六分支的两个限制泛函

以下设 \(d=16\)。三维空间 \(K\) 的七个非零点中，\(Z\) 占五个；以 \(u,v\) 表示另外两个点，即

\[
Z=(K\setminus\{0\})\setminus\{u,v\}.
\tag{20}
\]

不同非零向量 \(u,v\) 线性无关，条件 \(\alpha(u)=\alpha(v)=1\) 在三维 \(K^*\) 中准确有两个解，记为 \(\alpha_1,\alpha_2\)。它们都非零且不同。非零泛函在 \(K\) 的七个非零点上总共取一四次，所以

\[
\begin{aligned}
\operatorname{wt}(\alpha_i|_Z)&=4-1-1=2\qquad(i=1,2),\\
\alpha_0:=\alpha_1+\alpha_2&\ne0,
\qquad \alpha_0(u)=\alpha_0(v)=0,
\qquad \operatorname{wt}(\alpha_0|_Z)=4.
\end{aligned}
\tag{21}
\]

这里没有选择额外坐标规范，也没有对八个双列纤维作任何配置假设。

## 重二限制迫七个单列同时取一

取任意在 \(Z\) 上重量二的非零限制泛函 \(\alpha\in K^*\)，并任意延拓为 \(a\in V^*\)。令

\[
D=\{v\in L^*:q(v)=0\},\qquad \dim D=3.
\]

对每个 \(v\in D\setminus\{0\}\)，式 (13) 给出唯一原列 \(x_v\in X\cap\pi^{-1}(v)\)，共七个单列。其余八个非零纤维各有两列，共十六列；\(q\) 恰在这十六列上取一，在七个单列和 \(Z\) 上都取零。

对任意 \(\ell\in L\)，以 \(r_\ell\) 计 \(a+\ell\) 在七个单列上的重量。两个字 \(c_{a+\ell}\)、\(c_{a+\ell+q}\) 都在 \(L\) 外，因此各至少重十三。在 \(q\) 的十六位支持内，二者每个坐标合计贡献一次；在支持外，七个单列和五个零投影列合计贡献两倍原重量。于是

\[
26\le
\operatorname{wt}(c_{a+\ell})+
\operatorname{wt}(c_{a+\ell+q})
=16+2(2+r_\ell),
\qquad r_\ell\ge3.
\tag{22}
\]

七个单列上的符号和记为

\[
F_0(\ell)
=\sum_{v\in D\setminus\{0\}}(-1)^{a(x_v)+\ell(v)}
=7-2r_\ell\le1.
\tag{23}
\]

\(\ell\) 与 \(\ell+q\) 在 \(D\) 上相同，故 \(F_0\) 是八元商空间 \(L/\langle q\rangle\) 上的函数。七个非零 \(v\in D\) 恰对应其七个不同非平凡字符。因此它的八个取值 \(F_j\) 均为奇数，字符正交给出

\[
F_j\le1,\qquad
\sum_{j=1}^8F_j=0,
\qquad
\sum_{j=1}^8F_j^2=8\cdot7=56.
\tag{24}
\]

置 \(e_j=(1-F_j)/2\)。这些都是非负整数，并满足

\[
\sum_{j=1}^8e_j=4,
\qquad
\sum_{j=1}^8e_j^2=\frac{8+56}{4}=16.
\tag{25}
\]

第一式的平方也为十六，所以 \(2\sum_{j<k}e_je_k=0\)。全部 \(e_j\) 非负，遂只有一个为四，其余为零。因此八个 \(F_j\) 中恰有一个为 \(-7\)，其余七个为一。

取达到 \(-7\) 的代表 \(\ell_0\in L\)。式 (23) 的七个符号必须全部为负，故

\[
\boxed{(a+\ell_0)(x_v)=1
\qquad(v\in D\setminus\{0\}).}
\tag{26}
\]

该结论只用成对字的重量下界和七个单列的字符矩；没有反演或额外限制双列纤维。

## 两个重二限制的和给出矛盾

对式 (21) 的两个泛函 \(\alpha_1,\alpha_2\)，分别取延拓 \(a_1,a_2\)，并应用式 (26)，得到 \(\ell_1,\ell_2\in L\)。置

\[
b_1=a_1+\ell_1,\qquad
b_2=a_2+\ell_2,\qquad
b=b_1+b_2.
\]

两个 \(b_i\) 在七个单列上均取一，故 \(b\) 在七个单列上全为零。它限制到 \(K\) 后等于非零泛函 \(\alpha_0\)，所以 \(b\notin L\)，并且由式 (21)，它在 \(Z\) 上恰重四。\(b+q\) 也不在 \(L\) 中。

再次对 \(q\) 的十六位支持内外分别计数，得到

\[
\operatorname{wt}(c_b)+\operatorname{wt}(c_{b+q})
=16+2(0+4)=24.
\tag{27}
\]

式 (10) 却要求两字各至少重十三，左边至少二十六，矛盾。因此重量十六分支也被排除。

## 一般数量界与实际设计范围

两个可能重量分支均不成立，故 \(h=14\) 不可能。结合式 (3) 的已证一般界及包含关系双计数，得到

\[
\boxed{h\ge15,\qquad N\ge2h\ge30.}
\tag{28}
\]

这两个结论只用一般点集条件 (1)。本文不证明十五个饱和超平面或三十个十点截面能够达到，也没有把一般 point-code 条件解释为实际焦点与块配置。

若另外假设 \(X\) 是真实完整二元 \(q\)-Fano plane 的全部二十八个 alpha 点，前源[实际饱和截面的 beta 与 non-beta 计数](alpha-twenty-eight-nonbeta-ten-section.md#每个饱和超平面含非-beta-十点截面)仍给出：每个饱和超平面至少有六个十点截面，其中 beta 截面至多五个，因此 non-beta 截面至少一个。记其数为 \(\eta_H\)，全局 non-beta 十点截面数为 \(N_{\mathrm{nb}}\)，则

\[
\eta_H\ge1,
\qquad
3N_{\mathrm{nb}}=\sum_{H\in\mathcal H_{16}}\eta_H\ge h\ge15,
\qquad
N_{\mathrm{nb}}\ge\left\lceil\frac h3\right\rceil\ge5.
\tag{29}
\]

所以本次加强 \(h,N\) 后，已知数值下界 \(N_{\mathrm{nb}}\ge5\) 保持不变。每个饱和超平面都含 non-beta 十点截面的性质仍来自前源的实际块与完整各向同性星论证，不是本稿的一般码推理单独得到的结论。

本稿没有排除十五个以上饱和超平面的全部形态，没有构造或排除任意真实十六焦点截面、二十八 alpha 点设计或完整二元 \(q\)-Fano plane。它属于前源十四／二十八数量界之后的独立后续证明；前源与其既有规范摘要保持原批次内容。

## 审查状态

十四元集合引理、四维子码反演以及重量二十四与十六两支的完整消息推导，已经作者与主线从首到尾逐桥纯手核对通过。实际文件的作者、主线及指定唯一非作者全文审查也均已完成并通过。本次仅更新首尾审查状态，证明正文保持三方实际全文复核通过时的内容。
