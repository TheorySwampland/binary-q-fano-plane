# Alpha-points in a binary q-Fano plane · 二元 q-Fano 平面中的 α 点

For any binary subspace design $2$-$(7,3,1)_2$, the number of α-points is at most **21** and the number of non-α-points is at least **106**. This is a necessary condition. The existence of such a design is a separate question.

对每个二元 $2$-$(7,3,1)_2$ 子空间设计，α 点至多有 **21** 个，非 α 点至少有 **106** 个。此为设计存在的必要条件，未判定设计是否存在。

| | English | 中文 |
| --- | --- | --- |
| Paper · 论文 | [PDF](output/pdf/paper-en.pdf) · [TeX](tex/paper-en.tex) | [PDF](output/pdf/paper-zh.pdf) · [TeX](tex/paper-zh.tex) |
| Significance · 重要性 | [PDF](output/pdf/significance-en.pdf) · [TeX](tex/significance-en.tex) | [PDF](output/pdf/significance-zh.pdf) · [TeX](tex/significance-zh.tex) |

## Statement · 题面

The coordinate-space theorem is [`BinaryFano.binary_q_fano_21`](lean/AlphaPointBound/Bound21.lean). [Statement.lean](check/Statement.lean) expands the predicates and proves the target with the three explicit design hypotheses. An α-point is nonzero. The two-dimensional images of **all** incident blocks in the quotient by that point form a spread. For **every** pair of distinct spread lines and **every** nonzero vector of their sum, its spread line must be contained in the sum.

坐标空间主定理见 [Bound21](lean/AlphaPointBound/Bound21.lean)。[独立核验入口](check/Statement.lean) 展开三个设计条件，检验 α 点谓词与正式定义按定义相等，并把非 α 点写成满足非零且不具有 α 性质的向量。对每个非零点，用过它的**所有**块在商空间中的像定义派生线分划。对其中**任意两个不同成员**，它们之和中的**每个非零向量**都必须由一个完全包含于该和的分划成员覆盖。

See the [proof map](MAP.md) for the dependencies, conditional coding statements, and the division between imported and new arguments. 证明与源码的逐项对应、条件性码界及复用范围见[映射表](MAP.md)。

## Reproduction · 复现

Begin at the root of the extracted directory. The proof uses Lean 4.35.0 and Mathlib `56a005855ea17e0b0958f73ec801ae140b0a1679`. Install [Elan](https://github.com/leanprover/elan) and Git. The first build needs the toolchain and the locked dependencies, or an existing cache of these versions. Keep [lake-manifest.json](lean/lake-manifest.json). A fresh copy does not include compiled modules.

以下命令从解压后的顶层目录运行。依赖由 [lean-toolchain](lean/lean-toolchain) 和 [lake-manifest.json](lean/lake-manifest.json) 固定。首次运行需要 Elan、Git，以及网络或对应版本的已有缓存。不需要原工作环境的路径覆盖文件。已有相同源码版本的构建时，可以只重放导入和检查命令。

```sh
cd lean
export LEAN_NUM_THREADS=1
elan toolchain install "$(cat lean-toolchain)"
lean --version
lake exe cache get $(grep -rh '^import Mathlib\.' D5 AlphaPointBound | cut -d' ' -f2 | sort -u)
lake build AlphaPointBound
lake env lean -j1 Audit21.lean
lake env lean -j1 --stdin < ../check/Statement.lean
```

Compare the last command's output with [Statement.expected](check/Statement.expected). This is the printed α predicate, the type of `Statement.from_design` and the two axiom reports from the import check. It must show the bound 21 together with the complementary lower bound 106. The transitive axioms for that statement and the main theorem are `propext`, `Classical.choice` and `Quot.sound`. No separate upper bound on a section is a hypothesis. The following optional inspections reuse the same build.

将最后一条命令显示的 α 点谓词、`Statement.from_design` 的类型和两项公理记录与[实测输出](check/Statement.expected)对照。结论同时含上界 21 和下界 106。该声明和主定理只依赖上述三项标准公理。下面是同一构建上的分项检查。

```sh
lake env lean -j1 Audit22.lean
lake env lean -j1 AuditBoundary.lean
lake env lean -j1 Audit26.lean
lake env lean -j1 Audit27.lean
lake env lean -j1 Audit28.lean
lake env lean -j1 Audit35.lean
lake env lean -j1 AuditSection.lean
lake env lean -j1 AuditCode.lean
lake env lean -j1 Upstream.lean
cd ..
```

[The Lean project guide](lean/README.md) also describes building with an existing, revision-matched Mathlib checkout. The optional [serial replay helper](lean/script/replay.py) checks dependency revisions and keeps its configuration inside the build directory. Use a fresh source tree for a clean build. [Audit.lean](lean/Audit.lean) reports both predicate definitions and the global theorem types. To check them all at once, run `lake env lean -j1 Audit.lean` from `lean/` after building.

若已有版本完全相同的 Mathlib 构建，可按 [Lean 项目说明](lean/README.md) 使用串行复现脚本。已有构建的导入审计不会重新检查每个已编译模块的证明。需要独立核验源码时，请从干净的解压目录重新构建。构建后可在 `lean/` 中用 `lake env lean -j1 Audit.lean` 一并查看定义和各个全局结论。

The two independent calculations and the optional table check use only the Python standard library (Python 3.10 or later). They can also be run with `uv run --no-project python` in place of `python3`. They check the spread counts, both ways of detecting a repeated projection, the cubic arithmetic, the weight estimates and the 23- and 28-point examples. The optional table check reads the typeset data for Appendix H in [hand-table.tex](tex/hand-table.tex). Lean does not read their output.

以下补充检验只用 Python 3.10 及以上版本的标准库。第一项计算分划、共面点集的秩及可能出现重复投影的位置。第二项检查三阶矩中的数值、逐线不等式及 23 点和 28 点例子。可选的第三项直接核对附录 H 的 [TeX 表格](tex/hand-table.tex)。它们不向 Lean 提供前提。最后一条命令用 SHA-256 校验原始文件。

```sh
python3 check/spread.py
python3 check/arithmetic.py
python3 check/table.py
shasum -a 256 -c SHA256SUMS
```

## Typesetting · 排版

Use XeLaTeX with a current full TeX Live installation, including CTeX, Fandol, STIX Two and Libertinus. Each language has its own entry point. Bibliographies are embedded, so no bibliography database or external font download is needed when the listed packages are present.

采用 XeLaTeX。若本机 latexmk 识别文件首行指定的引擎并自动进入源目录，可直接用 `latexmk tex/paper-zh.tex` 等命令。标准环境可从顶层按下列方式运行。输出目录由本机 latexmk 配置决定。

```sh
cd tex
latexmk -xelatex -halt-on-error paper-en.tex
latexmk -xelatex -halt-on-error paper-zh.tex
latexmk -xelatex -halt-on-error significance-en.tex
latexmk -xelatex -halt-on-error significance-zh.tex
```

The checksum list covers all files in this source copy except the list itself. Regenerated PDFs can differ in build date and font embedding. Verify the original files before replacing them. 清单校验的是原始分发文件。编译日期和字体嵌入可能使自行重排的 PDF 在字节上有差异。

The license files in [lean](lean/) cover the indicated third-party components. No additional license for the new material has been assigned in this review copy. See [ORIGIN.md](lean/ORIGIN.md) for version and patch details. 第三方材料的版本、移植说明和许可分别见 [ORIGIN.md](lean/ORIGIN.md)、[LICENSE.paperlib](lean/LICENSE.paperlib) 和 [LICENSE.trureturing](lean/LICENSE.trureturing)，各自仅适用于其所述组件。这份审阅包尚未为新增内容另行指定许可。
