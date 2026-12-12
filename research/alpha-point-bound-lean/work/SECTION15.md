# 截面中至多十五个所选焦点

## 结论及范围

设 $K$ 为二元六维空间 $H$ 的一个抽象截面。每块是三维子空间，任意两块至多交于一点，每个非零点在五块上。取焦点集的子集 $A$，要求它是 cap，即 $p,q\in A$ 推出 $p+q\notin A$，并且每个块至多含三个 $A$ 点。则 $|A|\le15$。允许其它焦点位于 $A$ 外。

在完整设计中，任取张成七维空间的一组 α 点 $X$。由[块商判据](INCIDENCE.md#由四维商得到的限制)，每个截面上的 $A=X\cap H$ 满足上述两条要求，因而 $|X\cap H|\le15$。结论只针对满足条件的所选点。不能据此给抽象截面的全部焦点设十五点界。

**English statement.** In a binary six-dimensional section, a cap of focal points meeting each block in at most three points has size at most fifteen. Consequently any spanning set of α points of a binary $q$-Fano plane meets each hyperplane in at most fifteen points.

## 十六点反设

由[十六点界](SECTION.md#对真实设计的十六点截面界)，只需排除 $|A|=16$。若 $A$ 落在五维空间 $W$ 中，取 $p\in A$。焦点的五块星保证 $W$ 内有过 $p$ 的块 $B$。按 $p$ 平移保持 $W\setminus B$，并将其中的 $A$ 点送到 $A$ 外。因此二十四个向量中至多十二个属于 $A$。再加上 $B$ 中至多三点，得到矛盾。

故 $A$ 张成 $H$。沿用 trureturing 的焦点极性延拓，记交替型为 $b$。所选焦点对应十六个不同的非零协向量，而秩至多四时只有至多十五个非零像。交替型秩为偶数，故 $b$ 非退化。每点的极性超平面记为 $x^\perp$。

## 偶数块

设 $k_B=|A\cap B|$，$r_x=|A\cap x^\perp|$，$u=\sum_{p\in A}p$。点 $x\ne0$ 与焦点 $p$ 共块当且仅当二者正交。若 $p=x$ 则共五块，故
$$
\sum_{B\ni x}k_B=r_x+4[x\in A].
$$
令 $E$ 由 $k_B$ 为偶数的块组成。每点度五，且 $r_x\equiv b(u,x)\pmod 2$。因此 $E$ 在 $x$ 处的度为奇数当且仅当 $x\in u^\perp$。

令 $f$ 为 $A$ 中全部五块均各向同性的点数，$n$ 为含 $A$ 点的非各向同性块数。后者各含一个 $A$ 点。令 $z$ 计 $k_B=0$ 的块，$l$ 计 $k_B=1$ 的各向同性块。分别对每块的 $3-k_B$ 求和，并用[完整星与偶性](SECTION.md#对-cap-的十八点界)，得到
$$
55=3\cdot45-5\cdot16=|E|+2(n+z+l),\qquad
n\ge2(16-f),\quad f\le4.
$$
故 $|E|\le7$。若 $u=0$ 则 $E$ 须覆盖全部六十三点，超过七块的容量。故 $W=u^\perp$ 为五维。为覆盖其中三十一点，$E$ 至少有三块包含在 $W$ 内，因为每块在 $W$ 中贡献七点或三点。若有外块，则它在 $W$ 外的四点都还需一个外块才能达到偶度。任两块至多交于一点，所以外块至少五个，与 $|E|\le7$ 矛盾。故 $E$ 全在 $W$ 内，且恰是其中五块。

每个所选焦点的非各向同性块度为偶数，且没有一个非各向同性块能被两个焦点重复计算。因此 $n$ 为偶数。与 $n+z+l=25$、$n\ge2(16-f)\ge24$ 合并得到 $f=4,n=24,z+l=1$。其余十二个 $A$ 点各在恰好两个非各向同性块上，这些点各至多在一块 $E$ 上。否则两个过点块已张成 $W$，五块星就全在 $W$ 内，与非各向同性块的奇数交数矛盾。

## 三阶矩

令 $P(r)=(r-5)(r-9)^2$，在含零向量的整个 $H$ 上定义
$$
w(x)=\sum_{p\in A}(-1)^{b(p,x)}=2r_x-16.
$$
非平凡字符求和为零，而 $A$ 不含零和三点组，允许重复点时也成立。由此 $\sum w=\sum w^3=0$，对角项给出 $\sum w^2=64\cdot16$。将 $8P(r_x)=w^3+2w^2-20w+24$ 求和，再减去 $P(16)=539$，得到
$$
\sum_{x\ne0}P(r_x)=448-539=-91.
$$

另一方面，每个 $A$ 外点有 $r_x\ge5$，除非在空块上，此时仍有 $r_x\ge4$。故所有外点贡献至少 $-25\cdot7z$。每个完整星点若在至少两个偶数块上，其五块都属于 $E$，且交数都为二。否则至多一个偶数块、至多一个各向同性单点块。因此四个完整星点都有 $r_x\ge6$，贡献非负。其余十二点若不在各向同性单点块上，五块交数为两个一、至多一个二，其余为三，故 $r_x=6$ 或 $7$，每点贡献至少八。若在各向同性单点块上，则仍有 $r_x\ge4$，每个这样的块至多降低三十三。因此
$$
\sum_{x\ne0}P(r_x)\ge96-175z-33l\ge-79,
$$
与 $-91$ 矛盾。

## 引理映射

| 论证 | Lean 声明 |
| --- | --- |
| [上游极性延拓](../output/D5/S3/Geometry/FiniteGeometry/BinaryHyperplaneSections/FocalForms.lean)与[偶性](../output/D5/S3/Geometry/FiniteGeometry/BinaryHyperplaneSections/SpanningFoci.lean) | `exists_focal_form`、`even_nonIsotropicThrough`、`dim_span_zero_foci_le_three` |
| [本地十六点界](../output/AlphaPointBound/CapSection16.lean)与[平移](../output/AlphaPointBound/CapSectionPair.lean) | `cap_foci_le_16`、`cap_difference` |
| [反设的张成及非退化](../output/AlphaPointBound/CapSection15.lean) | `sixteen_spans`、`sixteen_polarity` |
| [过点计数、偶数块与超平面](../output/AlphaPointBound/CapSection15.lean#L154) | `load_at_point`、`evenBlocks_parity`、`evenBlocks_inner` |
| [交数分类](../output/AlphaPointBound/CapSection15.lean#L373) | `load_balance`、`even_root_count`、`sixteen_loads`、`sixteen_root_degree`、`even_degree_of_root` |
| [三阶矩](../output/AlphaPointBound/CapSection15.lean#L95) | `cap_cubic_identity` |
| [逐点下界与结论](../output/AlphaPointBound/CapSection15.lean) | `outside_charge`、`inside_charge`、`Kurz42.Section.cap_foci_le_15`、`BinaryFano.Design.spanning_slice_le_15` |

上游模块与版本见[来源表](../input/README.md)。十六点取等的奇偶分类及三阶矩矛盾为本单元新增推导。正式验收包含[实际类型与公理](verification/bound21.log)及[分阶段记录](STATE.md)。
