# 源文结构与二元局部加强

本记录完整研读了根入口 `ENTRY.md` 和锁定输入 `input/arxiv-2105.00365v1/source/fano_alpha_point.tex` 的全部 573 行。没有查询外部研究文献。以下所有维数均为向量空间维数；点、线、block 分别为一、二、三维子空间。

已确立的结论均以假设存在 \(S_2(2,3,7)\) 为前提。没有得到该系统的构造或不可能性证明。本文末尾明确列出仍需解决的缺口。

## 源文主线

源文的关键定义和论证位置如下。

| 对象或结论 | 本地源文位置 | 用途 |
| --- | --- | --- |
| alpha 点：派生 line spread 是 geometric spread | 第 261–269 行 | 任意两条派生 spread 线所张成四维空间仍被 spread 完全分割 |
| beta flat：五维空间中的五个 blocks 共点 | 第 331–340 行 | 焦点唯一 |
| 固定超平面内，同一点至多为一个 beta flat 的焦点 | Lemma `beta_flat_unique`，第 342–355 行 | 焦点映射单射 |
| beta flat 内的覆盖、poor solid 和 spread | Lemma `beta_flat`，第 357–386 行 | 将 blocks 截到四维 poor solid |
| 在 alpha 点相交的两块张成 beta flat | Lemma `alpha_to_beta`，第 388–399 行 | alpha 条件的实际使用位置 |
| 全 alpha 的五维空间是 beta flat | Lemma `4flat_to_point`，第 401–418 行 | 源文附带指出一个 non-alpha 点也足够 |
| 超平面内每个 alpha 点对应唯一 beta flat | Lemma `6-1-chain`，第 420–432 行 | 点与五维空间对应 |
| 三个不交 spreads 及逐点 pencil | 第 467–515 行 | 二元情况下的有限局部障碍 |
| 识别为 \(W(q)\) 并排除 spread 分割 | 第 517–566 行 | 源文依赖外部广义四边形分类与 ovoid 定理 |

源文的内部推理可以重建。二元情况不必调用末步的外部分类：下文给出交替双线性型的直接构造和一个只有 3003 个候选子集的穷举证书。

## 基础计数的独立推导

设 \(D\) 为假想设计。两个不同 blocks 至多交一点，否则它们重复覆盖一条线。固定六维超平面 \(H\)、五维空间 \(F\) 和 \(H\) 中点 \(P\)，有

\[
|D|=381,\qquad |D|_P=21,\qquad |D|^H=45,\qquad |D|_P^H=5,\qquad |D|^F=5.
\]

前两式来自 \(2667/7=381\) 和 \(63/3=21\)。若 \(a=|D|^H\)，则 \(H\) 中 651 条线分别由 contained block 覆盖七条、其他 block 覆盖一条，因此 \(651=7a+(381-a)\)，得到 \(a=45\)。若 \(b=|D|_P^H\)，则 \(H\) 中过 \(P\) 的 31 条线给出 \(31=3b+(21-b)\)，得到 \(b=5\)。

记 \(n_i=\#\{B\in D:\dim(B\cap F)=i\}\)。维数公式保证 \(i\in\{1,2,3\}\)。总块数、点块关联和线数分别给出

\[
n_1+n_2+n_3=381,\qquad
n_1+3n_2+7n_3=31\cdot21=651,\qquad
n_2+7n_3=155.
\]

解得 \((n_1,n_2,n_3)=(256,120,5)\)。所以任一五维空间中的五块两两恰交一点。

称四维空间为 rich，若它包含一个 block；否则称为 poor。四维空间不可能包含两个 blocks。每个五维空间含 31 个四维空间，其中 \(5\cdot3=15\) 个 rich，故恰有 16 个 poor。超平面 \(H\) 含 651 个四维空间，其中 \(45\cdot7=315\) 个 rich，故恰有 336 个 poor。

## beta flat 的局部性质

若 \(F\) 中五块共同通过 \(P\)，则每块在 \(P\) 外包含六点，且这些点两两不重复。共覆盖 \(5\cdot6=30\) 点，恰为 \(F\setminus\{P\}\)。因此 \(F/P\) 中五条派生线构成 spread。

含 \(P\) 的四维子空间共有 15 个；五块各延伸到三个四维子空间，给出互不重复的 15 个 rich solid。因此 \(S<F\) 为 poor 当且仅当 \(P\notin S\)。在这种情形，五条 \(B\cap S\) 分割 \(S\) 的 15 点，形成 line spread。

固定 \(H\)。若 \(P\) 同时为 \(F,F'<H\) 两个 beta flat 的焦点，则 \(H\) 中全部五个过 \(P\) 的 blocks 都包含在 \(F\cap F'\) 中。若 \(F\ne F'\)，交空间仅四维，不能包含两块。因此 \(F=F'\)。

若 \(P\) 为 alpha 点，任取两个过 \(P\) 的 blocks \(B,B'\)。geometric spread 的定义保证 \(B/P+B'/P\) 内有完整的五线 spread，故 \(B+B'\) 内五块全部通过 \(P\)。因此在每个含 \(P\) 的 \(H\) 中，\(P\) 都是某个 beta flat 的焦点。

## 非 beta 空间中的交点

令 \(F\) 为非 beta 五维空间，其中五块为 \(B_1,\ldots,B_5\)。每个两块交点都不是 alpha 点：否则上一节立即强迫 \(F=B_i+B_j\) 为 beta flat。

更强地，固定包含 \(F\) 的 \(H\)，这些交点均不是 \(H\) 内任何 beta flat 的焦点。若 \(P=B_i\cap B_j\) 是另一 beta flat \(F'\) 的焦点，则 \(H\) 中过 \(P\) 的五块全部在 \(F'\)，所以 \(F=B_i+B_j\subseteq F'\)，即 \(F=F'\)，矛盾。

不同交点数至少为五。证明如下：把五块视为 \(K_5\) 的顶点。一个恰在 \(r\) 个 blocks 中的点覆盖相应的 \(K_r\) 边；这些完全子图分割全部十条边。非 beta 排除了 \(K_5\)。若出现 \(K_4\)，余下四边只能各自覆盖，恰有五个交点。否则只能出现 \(K_3\) 和单边，且边不交三角形至多两个：若有三个，则只剩一条边，但从每个顶点的度四减去三角形贡献的偶数，剩余度仍须全为偶数，矛盾。因此这种情形至少有 \(10-2\cdot2=6\) 个交点。允许的交点数仅为 \(5,6,8,10\)。

五点等号型必为四块共点 \(P\)，第五块 \(B\) 不含 \(P\)。第五块与前四块的交点 \(Q_1,\ldots,Q_4\) 互异；四个不同非零向量必张成三维 \(B\)，因为二维空间仅有三个非零向量。又 \(P\notin B\)，所以全部五个交点恰张成四维空间。

这个局部等号型确实可实现，并不是计数伪影。用整数二进制编码 \(\mathbb F_2^5\) 向量，五块的基可取

\[
(1,2,4),\quad(1,8,16),\quad(1,10,20),\quad
(1,12,22),\quad(2,12,16).
\]

它们的五个交点为 \(\{1,2,12,16,30\}\)，张成四维。此例仅是五维局部配置，不是设计的构造。上述组合证明和例子经过独立子任务复核。

## 全 beta 超平面的二元自足排除

假设 \(H\) 中全部 63 个五维空间都是 beta flat。焦点映射是到 \(H\) 中 63 个点的单射，因此为双射。记点 \(P\) 对应的 beta flat 为 \(\beta(P)\)。任意 \(B\in D|^H\) 和 \(P\le B\) 都满足 \(B\le\beta(P)\)，因为 \(H\) 内过 \(P\) 的五块恰是 \(\beta(P)\) 内的五块。这一步只用所有五维空间为 beta；不需要另假定所有点为 alpha。

取一个 poor solid \(S<H\)。其上方恰有三个五维空间 \(F_1,F_2,F_3\)。每个给出 spread

\[
\mathcal L_i=\{B\cap S:B\in D|^{F_i}\}.
\]

三个 spreads 两两没有公共线，因为一条公共线将使两个 blocks 重复覆盖它；唯一 block 又由 \(F_i=B+S\) 唯一确定所属 \(F_i\)。记它们的并为 \(\mathcal L\)，共有 15 条线，每点恰在三条线上。

对于任意 \(P\in S\)，令 \(E_P=\beta(P)\cap S\)。因为 \(S\) poor 且 \(P\in S\)，它不能包含在焦点为 \(P\) 的 beta flat 内；维数公式因此给出 \(\dim E_P=3\)。所有 \(\mathcal L\) 中过 \(P\) 的线都位于 \(E_P\)，于是它们恰为 \(E_P\) 中过 \(P\) 的三线 pencil。

### 直接构造交替型

把 \(S\) 认作 \(\mathbb F_2^4\)。每个非零向量就是唯一的对应点。对每个非零 \(p\)，三维超平面 \(E_p\) 有唯一非零法向量 \(f(p)\in S^*\)，即 \(E_p=\ker f(p)\)；定义 \(f(0)=0\)。pencil 性质给出

\[
q\in E_p
\Longleftrightarrow \langle p,q\rangle\in\mathcal L
\Longleftrightarrow p\in E_q
\]

对于不同非零 \(p,q\) 成立。因为 \(p\in E_p\)，加入相等或零向量的情形后仍有 \(f(p)(q)=f(q)(p)\)。于是对任意 \(p,q,r\)，

\[
f(p+q)(r)=f(r)(p+q)=f(r)(p)+f(r)(q)
=f(p)(r)+f(q)(r).
\]

故 \(f:S\to S^*\) 线性。双线性型 \(b(p,q)=f(p)(q)\) 满足 \(b(p,p)=0\)，因此交替；又非零 \(p\) 的 \(f(p)\ne0\)，所以非退化。\(\mathcal L\) 恰为该型的全部各向同性线。任选配对值一的一对向量，再在其正交补内选另一对，即可把 \(b\) 化为

\[
b(x,y)=x_0y_1+x_1y_0+x_2y_3+x_3y_2.
\]

这避开了源文第 547 行所引用的广义四边形分类。

### 十五线证书

仍用整数二进制编码向量。标准型的十五条各向同性线依次为

| 编号 | 非零向量 | 编号 | 非零向量 | 编号 | 非零向量 |
| --- | --- | --- | --- | --- | --- |
| 1 | 1, 4, 5 | 6 | 2, 12, 14 | 11 | 5, 11, 14 |
| 2 | 1, 8, 9 | 7 | 3, 4, 7 | 12 | 6, 9, 15 |
| 3 | 1, 12, 13 | 8 | 3, 8, 11 | 13 | 6, 11, 13 |
| 4 | 2, 4, 6 | 9 | 3, 12, 15 | 14 | 7, 9, 14 |
| 5 | 2, 8, 10 | 10 | 5, 10, 15 | 15 | 7, 10, 13 |

只存在以下六个 spreads，以线编号表示：

\[
\begin{aligned}
&(1,5,9,13,14),\quad (1,6,8,12,15),\\
&(2,4,9,11,15),\quad (2,6,7,10,13),\\
&(3,4,8,10,14),\quad (3,5,7,11,12).
\end{aligned}
\]

它们任意两者恰交一条线，所以不可能出现三个两两不交 spreads。下面的独立脚本穷尽 \(\binom{15}{5}=3003\) 个候选，验证列表完整性与交数。已通过 `UV_CACHE_DIR=/tmp/binary-q-fano-uv-cache uv run --no-project python` 的标准输入执行，不下载依赖。

```python
from itertools import combinations


def beta(x, y):
    return (
        (x & 1) * ((y >> 1) & 1)
        + ((x >> 1) & 1) * (y & 1)
        + ((x >> 2) & 1) * ((y >> 3) & 1)
        + ((x >> 3) & 1) * ((y >> 2) & 1)
    ) % 2


lines = sorted({
    tuple(sorted((a, b, a ^ b)))
    for a, b in combinations(range(1, 16), 2)
    if beta(a, b) == 0
})
spreads = [
    tuple(i + 1 for i in indices)
    for indices in combinations(range(15), 5)
    if len(set().union(*(set(lines[i]) for i in indices))) == 15
]
assert len(lines) == 15
assert spreads == [
    (1, 5, 9, 13, 14), (1, 6, 8, 12, 15),
    (2, 4, 9, 11, 15), (2, 6, 7, 10, 13),
    (3, 4, 8, 10, 14), (3, 5, 7, 11, 12),
]
assert all(len(set(s) & set(t)) == 1
           for s, t in combinations(spreads, 2))
```

因此每个 \(H\) 至少含一个非 beta 五维空间。这一结论严格强于仅把“所有点为 alpha”作为矛盾假设的表述。

## 焦点缺陷与定量加强

固定 \(H\)，令 \(A_H\) 为不是任何 beta flat 焦点的点集，令 \(C_H\) 为非 beta 五维空间的集合。焦点单射和两侧总数均为 63 给出

\[
|A_H|=|C_H|=:m_H.
\]

每个 \(A_H\) 点都是 non-alpha 点。上一节保证 \(m_H>0\)；非 beta 空间交点论证给出 \(m_H\ge5\)。若等于五，则每个 \(F\in C_H\) 都包含全部五点 \(A_H\)，而等号构型中它们张成四维空间。六维 \(H\) 中包含固定四维空间的五维空间只有三个，与 \(|C_H|=5\) 矛盾。因此 \(m_H\ge6\)。此加强由研究负责人独立提出，局部子任务另行审查了五点等号型及该推断；不能遗漏先证明 \(m_H>0\) 的步骤。

研究负责人进一步在 [`spread_obstruction.py`](spread_obstruction.py) 中独立枚举四维二元空间的全部 56 个 line spreads，以及 4200 组三个两两不交 spreads。结果为：pencil 点数只能是 2 或 7，分别出现 3360 和 840 次，记录见 [`data/spread-obstruction.json`](data/spread-obstruction.json)。本记录已审查该脚本的有限空间生成、spread 完整枚举和 pencil 的秩三判定；上述六个 symplectic spreads 另由不同的 3003 子集枚举确认。

另一个独立子任务直接遍历全部 \(\binom{35}{5}=324632\) 个五线子集，得到完全相同的 56 个 spreads 和 4200 组三元组。除了 pencil 点数外，还验证其张成空间维数分布为：维数二 3360 次、维数三 840 次。因此每组三个 spreads 的全部 pencil 点都位于某个三维子空间内。完整的独立程序与输出附后。

更强的定量界由研究负责人记录于 [`defect-bound.md`](defect-bound.md)。本文负责保留来源重建、解析基础界与有限枚举的独立复核，避免两处同步维护逐步加强的最终常数。这里的“加强”只表示相对于锁定输入中展示的每超平面至少一个 non-alpha 点；没有进行外部文献查新，不能据此宣称文献新颖性。

该增强中的仿射立方体双计数也经过独立审查：good poor solid \(S\) 中，pencil 点落在三维空间 \(X_S\) 内，故八点仿射集合 \(S\setminus X_S\) 全部为 nonfocal 点。此八点集中独立四点子集数为 \(8\cdot7\cdot6\cdot4/24=56\)。每个独立四点集唯一张成 \(S\)，故不同 \(S\) 的贡献不重复。结合 good poor solid 数 \(G\ge336-16m_H\)，得到 \(56(336-16m_H)\le\binom{m_H}{4}\)；在 \(m_H=17\) 时为 \(3584\le2380\)，矛盾，且所有更小非负整数也被排除。

## 源文修读

以下是排版或省略条件的问题，不是已发现的实质反例。

* 第 205–210 行的旗标计数 `lambda_{i,j}` 需要 \(I\le J\)；若 \(I\not\le J\)，相应包含计数为零。本文使用的旗标均满足包含条件，并已独立推导所需数值。
* 第 227 行块数公式中的 `x^2` 应为 `q^2`。
* 第 266–267 行讲述 `PG(5,2)` 和 131044 个 spread 类型的语句只适用于二元情况，不能直接作为一般 \(q\) 的说明。
* 第 316 行假设中的 `D` 应属于三维而不是七维 Grassmannian。
* 第 361 行的 “Each point” 需理解为 \(F\) 内的点。
* 第 436、447 行的五维空间和点应限定在已固定的 \(H\) 内，而不是全部 \(V\)。
* 第 480 行应把 blocks \(B,B'\) 归入相应的 \(D|^F,D|^{F'}\)，而不是归入由线组成的 `L_F`。

源文末步的外部广义四边形分类与 ovoid 不可分割定理没有在锁定输入中证明。二元情况下上文已用自足有限证书替代它们；一般 \(q\) 的结论仍不能仅凭本记录视为独立验证。

## 未闭合缺口与下一子问题

**已证范围。** 本记录给出了 alpha 到 beta 的完整局部推理、非 beta 五维空间的至少五交点障碍、全 beta 超平面的二元排除，每超平面至少六个 nonfocal 点的解析必要条件，以及用于更强定量界的四维 spread 枚举复核。

**尚无证明。** 这些条件没有排除大量 non-alpha 点的设计；也没有给出满足全部全局兼容条件的 blocks。特别地，“没有全 beta 超平面”本身距离不存在性结论仍很远。

**可验证下一子问题。** 非 beta 五维空间的交点型只有 \(5,6,8,10\)，而 poor solid 上的三个 spread 只有两种 pencil 点数。可以继续记录一个 poor solid 上方恰有一、二、三个非 beta 五维空间时，非focal 点数与它们的交点型能否同时实现。定量双计数中用到了粗糙并集上界 \(16m_H\)；这些局部共同出现条件若给出更精确的覆盖重数限制，就可能进一步收紧它。此方向尚是待检验子问题，不是已证排除。

## 独立枚举附录

此程序与研究负责人采用的首未覆盖点回溯算法不同：它直接检查全部五线子集；逐点 pencil 判定只取各条线的一个额外向量。它没有借用任何假想设计、spread 分类表或外部文献。已用 uv 执行全部断言。

~~~python
from collections import Counter
from itertools import combinations
from math import comb


def rank(vectors):
    basis = {}
    for vector in vectors:
        while vector:
            pivot = vector.bit_length() - 1
            if pivot in basis:
                vector ^= basis[pivot]
            else:
                basis[pivot] = vector
                break
    return len(basis)


points = tuple(range(1, 16))
lines = tuple(sorted({
    tuple(sorted((a, b, a ^ b)))
    for a, b in combinations(points, 2)
}))
line_masks = tuple(
    sum(1 << (p - 1) for p in line)
    for line in lines
)
full_mask = (1 << 15) - 1
spreads = []

for chosen in combinations(range(len(lines)), 5):
    covered = 0
    for index in chosen:
        mask = line_masks[index]
        if covered & mask:
            break
        covered |= mask
    else:
        if covered == full_mask:
            spreads.append(chosen)

spread_sets = [frozenset(spread) for spread in spreads]
point_representatives = []

for spread in spreads:
    representative = {}
    for index in spread:
        line = lines[index]
        for p in line:
            representative[p] = next(q for q in line if q != p)
    assert set(representative) == set(points)
    point_representatives.append(representative)

triple_count = 0
pencil_size_histogram = Counter()
pencil_rank_histogram = Counter()

for i, j, k in combinations(range(len(spreads)), 3):
    if (spread_sets[i] & spread_sets[j]
            or spread_sets[i] & spread_sets[k]
            or spread_sets[j] & spread_sets[k]):
        continue
    triple_count += 1
    pencil_points = tuple(
        p for p in points
        if rank((
            p,
            point_representatives[i][p],
            point_representatives[j][p],
            point_representatives[k][p],
        )) == 3
    )
    pencil_size_histogram[len(pencil_points)] += 1
    pencil_rank_histogram[rank(pencil_points)] += 1
    assert rank(pencil_points) <= 3

cube = tuple(range(8, 16))
cube_basis_count = sum(
    rank(subset) == 4 for subset in combinations(cube, 4)
)

print("line_count =", len(lines))
print("five_line_subsets_checked =", comb(len(lines), 5))
print("spread_count =", len(spreads))
print("pairwise_disjoint_spread_triples =", triple_count)
print("pencil_point_count_histogram =",
      dict(sorted(pencil_size_histogram.items())))
print("pencil_point_span_rank_histogram =",
      dict(sorted(pencil_rank_histogram.items())))
print("independent_four_subsets_in_affine_cube =", cube_basis_count)

assert len(spreads) == 56
assert triple_count == 4200
assert pencil_size_histogram == {2: 3360, 7: 840}
assert pencil_rank_histogram == {2: 3360, 3: 840}
assert cube_basis_count == 56
assert all(
    56 * (336 - 16 * m) > comb(m, 4)
    for m in range(18)
)
print("all_assertions_passed")
~~~

输出为：

~~~text
line_count = 35
five_line_subsets_checked = 324632
spread_count = 56
pairwise_disjoint_spread_triples = 4200
pencil_point_count_histogram = {2: 3360, 7: 840}
pencil_point_span_rank_histogram = {2: 3360, 3: 840}
independent_four_subsets_in_affine_cube = 56
all_assertions_passed
~~~
