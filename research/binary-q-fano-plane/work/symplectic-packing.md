# 六维二元辛空间的 Lagrangian packing

在标准非退化交替型

\[
\omega(x,y)=x_0y_1+x_1y_0+x_2y_3+x_3y_2+x_4y_5+x_5y_4
\]

下，\(\mathbb F_2^6\) 中两两不含公共二维子空间的 Lagrangian 三维子空间，最大数量恰为 **36**。

上界具有独立的纯几何证明和经 drat-trim 检查的 SAT 不可满足证书。下界由明确的 36 个基组成的实例给出。此结论只针对局部辛空间 packing，不是 \(S_2(2,3,7)\) 的构造或不存在性证明。没有查询外部研究文献，也没有进行文献新颖性判断。

## 有限对象与编码

按 [finite_geometry.py](finite_geometry.py) 的确定性 RREF 顺序枚举三维和二维子空间，再检验基向量两两正交，得到 135 个 Lagrangian planes 和 315 条各向同性线。把 Lagrangian planes 作为顶点，两块交于一条线时连边，得到 135 个顶点、945 条边的 14 正则图。

脚本 [symplectic_probe.py](symplectic_probe.py) 用变量 \(x_i\) 表示第 \(i\) 个 Lagrangian 是否入选。每条冲突边给子句 \(\neg x_i\lor\neg x_j\)。至少 \(k\) 块的条件使用完整等价的一元计数器：\(s_{i,j}\) 表示前 \(i\) 个变量至少有 \(j\) 个为真，并编码

\[
s_{i,j}\ \longleftrightarrow\
s_{i-1,j}\lor(s_{i-1,j-1}\land x_i),
\qquad s_{i,0}=1,\qquad s_{i,j}=0\quad(j>i).
\]

最后添加 \(s_{135,k}\)。每个递推等价由四个常规 CNF 子句表示；程序另对 \(n\le6\)、所有阈值和全部输入赋值检验计数器。

添加了 \(x_1=1\) 的对称归一化。这不会改变非空 packing 的可行性：任一 Lagrangian 的基都能延伸为辛基，因此辛群在这些三维子空间上传递；任一非空 packing 经某个保型线性变换后都包含枚举中的第一块。

## 计算结果与独立验证

| 阈值 \(k\) | 变量数 | 子句数 | 求解结果 | 求解秒数 |
| --- | --- | --- | --- | --- |
| 30 | 3750 | 15242 | SAT，实例已独立验证 | 0.019 |
| 37 | 4464 | 18091 | UNSAT，DRAT 已验证 | 4.309 |
| 36 | 4365 | 17696 | SAT，实例已独立验证 | 0.445 |

每次 CaDiCaL 均设 30 秒上限，单进程运行。37 的 DRAT 检查另耗约 4.167 秒。全部求解与检查合计约 8.989 秒，低于三分钟总预算，没有继续搜索更大阈值。

36 块实例见 [data/symplectic-k36.json](data/symplectic-k36.json) 的 `blocks` 字段；每块用三个整数的二进制展开表示基向量。验证不使用 SAT 冲突表：逐块重建八元素向量集合、检查所有向量对正交，再逐对 blocks 检查交集至多包含两个向量，最后用块内向量对生成全部线。该实例有 36 个不同的三维 blocks，覆盖 252 条不同的各向同性线，两块交维至多一。

另一个独立子任务只读取上述 36 个基，使用自行实现的二元消元、集合展开与交替型函数重复核验，得到块对交维分布 \(\{0:252,\ 1:378\}\)，全部 63 个点的块重数均为四。它没有调用本 probe 的几何对象生成器或验证函数。

37 的否定证书由 [data/symplectic-k37.cnf](data/symplectic-k37.cnf) 与无损压缩的 [data/symplectic-k37.drat.gz](data/symplectic-k37.drat.gz) 组成。检查日志 [data/symplectic-k37.check.log](data/symplectic-k37.check.log) 明确输出 `s VERIFIED`；检验了 9,022,252 字节的二进制 DRAT，核心使用 99,441 个引理和 10,285,573 个 resolution 步。压缩文件为 3,843,731 字节，另已验证解压后逐字节等于原证书。SAT 阶段生成的 DRAT 不作为证明材料保留。总记录见 [data/symplectic-summary.json](data/symplectic-summary.json)。

证书 SHA-256：

~~~text
symplectic-k37.cnf
4ee35ce5a3191256b7cef42f3ad8a537dd99cc24395d490d5afcfcccd7066bca

symplectic-k37.drat
b4d6cb37f70d279b4010f0bbe0108d0c01bc47a5b3f5e230a7c52401bbfd5b25

symplectic-k37.drat.gz
b122430849b376a02bad623bbb702ecbf09182cffefa52409b455fb0321bd3f6
~~~

从研究单元目录可复核既有否定证书：

~~~sh
gzip -dc work/data/symplectic-k37.drat.gz > /tmp/symplectic-k37.drat
drat-trim work/data/symplectic-k37.cnf /tmp/symplectic-k37.drat
~~~

完整重算命令会重写本 probe 的同名前缀结果，生成新的未压缩 DRAT：

~~~sh
UV_CACHE_DIR=/tmp/binary-q-fano-uv-cache uv run --no-project work/symplectic_probe.py --sizes 30 37 36 --seconds 30 --total-seconds 100
~~~

## 三个 partial spreads 的几何引理

四维二元非退化辛空间中，设 \(\mathcal S_1,\mathcal S_2,\mathcal S_3\) 分别为各向同性 partial line spreads，而且三者的线集两两不重复。则

\[
|\mathcal S_1|+|\mathcal S_2|+|\mathcal S_3|\le12.
\]

所需的十五线及六个 full spreads 已由 [source-structure.md](source-structure.md) 的两种独立有限枚举验证：每个 full spread 有五条线，任意两个 full spreads 恰交一条线，每条各向同性线恰属于两个 full spreads。

先证明任意四条两两不交的各向同性线都唯一补成 full spread。它们覆盖 12 点，余三点之和为零，因为全空间 15 个非零向量之和为零且每条线的三个非零向量之和为零。因此余三点组成一条线 \(R\)。任取 \(p\in R\)，已选各向同性线不可能包含于 \(p^\perp\)，否则该线与不在线上的 \(p\) 张成三维全各向同性空间，违反四维非退化交替型的最大各向同性维数为二。于是四条线各贡献 \(p^\perp\) 中恰一个点，其余三点恰为 \(R\)，故 \(R\subseteq p^\perp\)，证明 \(R\) 也各向同性。

若三组中有一组至多三条，则其余两组不能同时为五条，因为任意两个 full spreads 有公共线。所以总数至多 \(3+5+4=12\)。

若三组均至少四条，把它们分别补成 full spreads。这三个 full spreads 必不同，否则两个原 partial spreads 至少共享三条线。三个 full spreads 的三条两两公共线互不相同，因为每条线仅属于两个 full spreads。要让原三组线集不重复，这三条不同公共线各至少删去一次；因此总数至多 \(15-3=12\)。

## 六维 packing 上界

上述几何引理由另一独立研究子任务用于建立上界；本记录逐步独立审查了其证明。

设 \(\mathcal P\) 是六维辛空间中的 packing，大小为 \(a\)。任取非退化二维空间 \(L\)，则

\[
V=L\oplus L^\perp,
\qquad \dim L^\perp=4.
\]

对 \(L\) 中每个点 \(p\)，每个含 \(p\) 的 Lagrangian \(B\) 都可唯一写成

\[
B=p\oplus(B\cap L^\perp).
\]

事实上 \(B\subseteq p^\perp=p\oplus L^\perp\)，所以交空间为二维且各向同性。同一点 \(p\) 的这些交线构成 partial spread，否则两个原 blocks 将共享一条过 \(p\) 的线。不同点所产生的线集也没有公共线，否则两个原 blocks 就共享该二维空间。

设 \(a_p\) 为 packing 中经过 \(p\) 的块数。对 \(L\) 的三个点应用上节引理，得到

\[
\sum_{p\in L}a_p\le12.
\]

六维空间中非退化线共 \(651-315=336\) 条；每点经过的全部线有 31 条，其中 15 条各向同性，故有 16 条非退化线。把上述不等式对全部非退化 \(L\) 求和，每块的七点各被计 16 次，得

\[
112a\le336\cdot12,
\qquad a\le36.
\]

与已验证的 36 块实例结合，得到精确最大值 36。纯几何上界与 CNF/DRAT 上界互相独立，二者一致。

## 固定完整各向同性星

另一个更强、但有额外条件的局部结果是：若某点经过五个已选各向同性 blocks，则整个 Lagrangian packing 的最大数量恰为 **33**。

固定点 \(p=1\)。取商空间 \(p^\perp/p\) 的坐标为原空间的位二至位五，指定其中的完整各向同性 spread，其五条线分别由以下向量对生成：

\[
(1,4),\quad(2,8),\quad(3,12),\quad(6,11),\quad(7,9).
\]

将每对 \((u,v)\) 提升为基 \((1,4u,4v)\)，得到通过 \(p\) 的五个 Lagrangian blocks，即固定的完整星。它们在确定性枚举中对应从一开始的编号 \(103,119,109,93,101\)。star 模式添加这五个正单位子句，替代普通模式的单块归一化。

这一固定星不损失一般性。辛群在非零点上传递；固定点的稳定子在 \(p^\perp/p\) 上包含全部四维辛群，因为任意商空间辛变换可在与 \(p\) 配对的二维非退化直和分量上取恒等来提升。程序 `validate_star_orbit` 直接枚举四维空间全部 720 个辛基，计算指定 spread 的轨道，得到全部六个完整各向同性 spreads，每个像有 120 个基。因此任意完整各向同性星都能归一化到指定星。此轨道计算也由另一独立子任务重新实现并确认。

| 阈值 | 变量数 | 子句数 | 结果 | 求解秒数 | DRAT 检查秒数 |
| --- | --- | --- | --- | --- | --- |
| 34 | 4164 | 16898 | UNSAT，DRAT 已验证 | 0.238 | 0.182 |
| 33 | 4062 | 16491 | SAT，两次独立向量验证通过 | 0.037 | 不适用 |

额外计算合计不到半秒，未继续运行 32。数据见 [data/symplectic-star-summary.json](data/symplectic-star-summary.json)。33 块明确实例位于 [data/symplectic-star-k33.json](data/symplectic-star-k33.json)。第二次独立验证得到块对交维分布 \(\{0:212,\ 1:316\}\)，点块度分布 \(\{3:22,\ 4:40,\ 5:1\}\)；唯一度五点恰为指定的 \(p=1\)。

否定证书为 [data/symplectic-star-k34.cnf](data/symplectic-star-k34.cnf) 和 [data/symplectic-star-k34.drat.gz](data/symplectic-star-k34.drat.gz)，检查日志 [data/symplectic-star-k34.check.log](data/symplectic-star-k34.check.log) 输出 `s VERIFIED`。原 DRAT 为 648,294 字节，无损压缩后为 309,808 字节。

~~~text
symplectic-star-k34.cnf
5094e6b481525ca1ad4b5cb4be22199acdb00844f63de80ae7f1497775bc50fa

symplectic-star-k34.drat
5d5388acebc6f5942d942fa9df0210e730469bf8c541edc6c149639e904d94ae

symplectic-star-k34.drat.gz
c835760d98e5a84901c110a7b1bf46daaee2ed22be662a0ed31ca44d20f90c55
~~~

复核既有证书：

~~~sh
gzip -dc work/data/symplectic-star-k34.drat.gz > /tmp/symplectic-star-k34.drat
drat-trim work/data/symplectic-star-k34.cnf /tmp/symplectic-star-k34.drat
~~~

完整重算：

~~~sh
UV_CACHE_DIR=/tmp/binary-q-fano-uv-cache uv run --no-project work/symplectic_probe.py --star --sizes 34 33 32 --stop-at-first-sat --seconds 30 --total-seconds 115
~~~

## 研究意义与缺口

对假想 \(q\)-Fano plane 的超平面结构，若其他已证条件迫使某个非退化交替型下至少存在 37 个两两不含公共线的各向同性 blocks，就立即矛盾。具体由 nonfocal 数推出该阈值的全局论证由研究负责人单独记录。

局部最大值 36 同时表明：仅排除 30 个各向同性 blocks 的路线不可行，因为 30 和 36 的明确实例均存在。这里没有构造剩余非各向同性 blocks，也没有解决整个超平面 section 的兼容或完整 \(S_2(2,3,7)\) 的存在性问题。

若其他截面条件保证某点位于五个各向同性 blocks，则可使用更强的 33 上界。该附加条件的存在性必须另行证明，不能仅由任意 Lagrangian packing 假设推出。
