# 二元 q-Fano 平面中的 α 点

本地审阅版。四份 PDF 分别保留完整论文和面向邻近领域读者的说明。每份均可单独阅读。英文稿与中文稿共用定理编号、参考文献和外部链接。

| 文种 | 中文 | English |
| --- | --- | --- |
| 论文 | [PDF](output/pdf/paper-zh.pdf) · [TeX](tex/paper-zh.tex) | [PDF](output/pdf/paper-en.pdf) · [TeX](tex/paper-en.tex) |
| 成果重要性 | [PDF](output/pdf/significance-zh.pdf) · [TeX](tex/significance-zh.tex) | [PDF](output/pdf/significance-en.pdf) · [TeX](tex/significance-en.tex) |

## 核验结论

完整设计公理推出 **α 点至多 21 个，非 α 点至少 106 个**。主声明为 [BinaryFano.binary_q_fano_21](https://github.com/TheorySwampland/binary-q-fano-plane--lean/blob/main/research/alpha-point-bound-lean/output/AlphaPointBound/Bound21.lean)。这是设计存在的必要条件。证明没有判定存在性，也没有说明等号能否达到。

假设有 22 个 α 点。由于一个截面至多有 21 个局部焦点，这批点必张成全空间。对块取商可知其中没有三点共线，每个块至多含三点。对这类所选点，奇偶性与三阶矩给出每个超平面交数至多 15。另一方面，商投影的重数限制迫使某个超平面至多漏掉六点，即交数至少 16。两者矛盾。这里的局部焦点和全局 α 点有不同的量词。

* [文献、代码与版本核查](REVIEW.md) 说明此前已有的数学、复用代码和本地证明。早期 35 界有独立短证。`e880554` 已将局部 18、16 的几何前提分别接回码论证明，得到仅以设计公理为假设的 32、28 界。局部 16 和 15 只限制满足帽集条件且每块至多占三点的焦点子集。附录 D 至 G 保留经由关联计数得到 28、27、26 的另一条路线。
* [锁定记录](check/proof.json) 同时固定研究仓的提交及其中 `research/alpha-point-bound-lean/output` 的树。[正式 Lean 项目](https://github.com/TheorySwampland/binary-q-fano-plane--lean/tree/main/research/alpha-point-bound-lean/output)的主定理来自 `3a70d59`，最终入口锁定 `33a7f41`。打包时对照该提交的 90 文件清单逐一校验，不依赖工作树的后续状态。
* [展开题面](check/Statement.lean) 给出 α 点定义中的全部量词，核对三条设计条件、非零补集和结论。另附[实测输出](check/Statement.expected)。[有限检验](check/spread.py) 另按无序线分划对及直接张成空间两种方法检查四维引理。[算术检验](check/arithmetic.py) 核对三阶矩数值、逐线不等式及 28 点和 23 点的两个对照例子。[附录表格核对](check/table.py) 读取附录 H 的排版数据，检查两个代表、六种补法和十二个见证点。

## 审阅包

[复现说明](release/README.md) 和 [Lean 源码映射](release/MAP.md) 是压缩包的顶层文档，文内链接按解压后的目录布局解析。压缩包 [output/alpha-point-bound.zip](output/alpha-point-bound.zip) 仅为本地生成物，不入版本库。它可供单独审阅或准备新的 GitHub 源码树，不含 Git 历史、旧研究原稿、构建日志、Lake 缓存、私有依赖覆盖、SyncTeX 或本地调度记录。没有创建远程仓库或执行上传。

包中 `lean/` 取自锁定的 Git 树。移植组件和依赖的来源记录与许可文本随源码保留。没有为本地新增内容擅定对外许可。对外分发前需由权利人决定这些内容的许可。

## 本机复现

在本目录运行。前四个命令使用本机 latexmk 的引擎标记和默认输出目录。复现包使用同样编号的标准 amsthm 分支，不要求本机定理宏包。最后一步只写本地 ZIP，不调用任何发布服务。

```sh
latexmk -interaction=nonstopmode -halt-on-error tex/paper-en.tex
latexmk -interaction=nonstopmode -halt-on-error tex/paper-zh.tex
latexmk -interaction=nonstopmode -halt-on-error tex/significance-en.tex
latexmk -interaction=nonstopmode -halt-on-error tex/significance-zh.tex
uv run --no-project python check/review.py --copy
uv run --no-project python check/spread.py
uv run --no-project python check/table.py
uv run --no-project python check/arithmetic.py
uv run --no-project python check/bundle.py
```

[审阅检查](check/review.py) 检查日志、缺字、引用、溢出、字体嵌入、题名、作者字段、外链和双语编号。Lean 构建命令列在包内说明。此处只对已有模块做轻量导入核验，不触发研究目录中的构建。
