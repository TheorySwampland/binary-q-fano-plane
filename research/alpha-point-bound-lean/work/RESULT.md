# 二元 q-Fano 平面的 α 点上界

**若二元 $S_2(2,3,7)$ 存在，则其 127 个点中至多 21 个是 α 点，至少 106 个是非 α 点。** 这里的 α 指该点的派生设计是一组 geometric line spread。证明未判定这种设计是否存在，也没有证明 21 可以达到。

**Every binary $q$-Fano plane has at most 21 α points and at least 106 non-α points.** An α point is one whose derived design is a geometric line spread. This is a necessary condition for existence. Sharpness is open in this work.

## 完整类型

以下取自 [Audit21 的实际输出](verification/bound21.log)，只调整换行。命名空间为 `BinaryFano`。固定坐标空间的定理没有其它隐式参数或类型类前提。

```lean
binary_q_fano_21 :
  ∀ (D : Finset (Submodule (ZMod 2) (Fin 7 → ZMod 2))),
    Submodule.IsSubspaceDesign 2 7 3 1 D →
      (alphas D).card ≤ 21 ∧ 106 ≤ (nonAlphas D).card
```

将设计谓词展开，三条输入分别为环境维数、块维数和每个二维子空间的唯一覆盖。计数只使用集合成员，未提供任何局部上界、坐标规范化见证或分类证书作为前提。

```lean
binary_q_fano_21_explicit :
  ∀ (D : Finset (Submodule (ZMod 2) (Fin 7 → ZMod 2))),
    Module.finrank (ZMod 2) (Fin 7 → ZMod 2) = 7 →
    (∀ B ∈ D, Module.finrank (ZMod 2) ↥B = 3) →
    (∀ (T : Submodule (ZMod 2) (Fin 7 → ZMod 2)),
      Module.finrank (ZMod 2) ↥T = 2 → {x ∈ D | T ≤ x}.card = 1) →
    (alphas D).card ≤ 21 ∧ 106 ≤ (nonAlphas D).card
```

一般有限向量空间的两个定理如下。`Kurz42.Binary` 是 `ZMod 2` 的缩写，`Fintype` 提供枚举，以便将非零点和 α 点表示成有限集合。

```lean
@alpha_le_21 :
  ∀ {V : Type u_1} [inst : AddCommGroup V] [inst_1 : Module Kurz42.Binary V]
    [inst_2 : Fintype V] (D : Finset (Submodule Kurz42.Binary V)),
    Submodule.IsSubspaceDesign 2 7 3 1 D → (alphas D).card ≤ 21

@nonAlpha_ge_106 :
  ∀ {V : Type u_1} [inst : AddCommGroup V] [inst_1 : Module Kurz42.Binary V]
    [inst_2 : Fintype V] (D : Finset (Submodule Kurz42.Binary V)),
    Submodule.IsSubspaceDesign 2 7 3 1 D → 106 ≤ (nonAlphas D).card
```

四条定理的 `#print axioms` 均报告 `[propext, Classical.choice, Quot.sound]`。它们分别是命题外延、经典选择与商类型的相容性公理。

## 证明

若 α 点集 $X$ 大小超过 21，一般六维截面的 21 焦点界迫使它张成七维空间。块商上的铺展限制于是给出两个事实，即 $X$ 不含三点共线，且每块至多含三个所选点。任一超平面上的 $X$ 都是满足这两条性质的焦点子集。

* [截面论证](SECTION15.md)排除 16 点取等。计数偶数交块并求极性计数的三阶矩，得任何超平面至多含 15 个所选点。
* [投影论证](PROJECTION25.md)给出某个超平面至多漏掉六个所选点。它包括总数等于 22 时无三点块的情形。
* 因此 $|X|\le15+6=21$，矛盾。余点数由 `alpha_partition` 得到。

**English proof summary.** More than 21 α points would span the ambient space by the general section theorem. The spreads induced in quotients by blocks force these points to form a cap meeting each block in at most three points. In every hyperplane they are foci. The parity of the blocks meeting this cap evenly, combined with a cubic moment of the polar intersection counts, rules out a section of size 16. A second argument in a block quotient finds a hyperplane missing at most six of the points. Hence the total is at most $15+6=21$.

## 核验入口

| 结论 | Lean 文件 | 真实类型及公理 |
| --- | --- | --- |
| 总入口、两条等价刻画和最终类型 | [Audit](../output/Audit.lean) | [final](verification/final.log) |
| 上游截面公理、局部 19 与一般 21 | [Upstream](../output/Upstream.lean) | [公开九项后的核验](verification/upstream-exposed.log) |
| 第一目标 35 与派生铺展定义 | [Audit35](../output/Audit35.lean) | [bound35](verification/bound35.log) |
| 三个一般点集条件界 | [AuditCode](../output/AuditCode.lean) | [code](verification/code.log) |
| 局部 18、16 及全局 39、32、28 的码论证明 | [AuditSection](../output/AuditSection.lean) | [section](verification/section.log) |
| 28 的独立关联证明 | [Audit28](../output/Audit28.lean) | [bound28](verification/bound28.log) |
| 27 与 26 | [Audit27](../output/Audit27.lean)、[Audit26](../output/Audit26.lean) | [bound27](verification/bound27.log)、[bound26](verification/bound26.log) |
| 四维商空间分类 | [AuditBoundary](../output/AuditBoundary.lean) | [boundary](verification/boundary.log) |
| 六点余集及 22 | [Audit22](../output/Audit22.lean) | [bound22](verification/bound22.log) |
| 局部 15 与全局 21 | [Audit21](../output/Audit21.lean) | [bound21](verification/bound21.log) |

[引理对照](MAP.md)区分已有数学、上游 Lean 复用和本单元新增证明。[来源记录](../input/README.md)说明 19 的张成条件及 39 的文献地位。本机没有对应的锁定 Comparator 题面，未运行 Comparator。未导入含目标占位的 Challenge。正式项目和恢复命令见[项目说明](../output/README.md)。本机实际执行的范围见[进度记录](STATE.md)。
