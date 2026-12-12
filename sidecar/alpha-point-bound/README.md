# 二元 q-Fano 平面中的 α 点

本地审阅版。四份 PDF 分别保留完整论文和面向邻近领域读者的说明。每份均可单独阅读。英文稿与中文稿共用定理编号、参考文献和外部链接。

| 文种 | 中文 | English |
| --- | --- | --- |
| 论文 | [PDF](output/pdf/paper-zh.pdf) · [TeX](tex/paper-zh.tex) | [PDF](output/pdf/paper-en.pdf) · [TeX](tex/paper-en.tex) |
| 成果重要性 | [PDF](output/pdf/significance-zh.pdf) · [TeX](tex/significance-zh.tex) | [PDF](output/pdf/significance-en.pdf) · [TeX](tex/significance-en.tex) |

## 核验结论

当前版本由完整设计公理推出 α 点至多 **26** 个、非 α 点至少 **101** 个。主声明为 `BinaryFano.binary_q_fano_26`。这是必要条件，不是对存在性的判定。选择任意 27 个 α 点，块商空间对重复投影的限制给出每个中心的权至少 165。对同一总权按超平面计数至多为 4418，和下界 4455 矛盾。

* [文献、代码与版本核查](REVIEW.md) 说明此前已有的数学、复用代码和本地证明。早期 35 界有独立短证。`e880554` 已将局部 18、16 的几何前提分别接回码论证明，得到仅以设计公理为假设的 32、28 界。局部 16 只限制满足帽集条件且每块至多占三点的焦点子集。
* [锁定记录](check/proof.json) 同时固定研究仓的提交及其中 `research/alpha-point-bound-lean/output` 的树。只读来源是[正式 Lean 项目](../../research/alpha-point-bound-lean/output/)。工作树可能比论文版本超前。
* [展开题面](check/Statement.lean) 给出 α 点的每一重量词，核对选定设计公理、非零补集和结论。[有限检验](check/spread.py) 另按无序线分划对及直接张成空间两种方法检查四维引理。[算术检验](check/arithmetic.py) 独立核对逐线不等式与说明中的 28 点集。

## 审阅包

[复现说明](release/README.md) 和 [Lean 源码映射](release/MAP.md) 是压缩包的顶层文档，文内链接按解压后的目录布局解析。压缩包 `output/alpha-point-bound.zip` 仅为本地生成物，不入版本库。它可供单独审阅或准备新的 GitHub 源码树，不含 Git 历史、旧研究原稿、运行日志、Lake 缓存、私有依赖覆盖、SyncTeX 或本地核查记录。没有创建远程仓库或执行上传。

包中 `lean/` 取自锁定的 Git 树。两个第三方组件的许可和来源记录随源码保留。没有为本地新增内容擅定对外许可。对外分发前需由权利人决定这些内容的许可。

## 本机复现

在本目录运行。前四个命令使用本机 latexmk 的引擎标记和默认输出目录。复现包使用同样编号的标准 amsthm 分支，不要求本机定理宏包。最后一步只写本地 ZIP，不调用任何发布服务。

```sh
latexmk -interaction=nonstopmode -halt-on-error tex/paper-en.tex
latexmk -interaction=nonstopmode -halt-on-error tex/paper-zh.tex
latexmk -interaction=nonstopmode -halt-on-error tex/significance-en.tex
latexmk -interaction=nonstopmode -halt-on-error tex/significance-zh.tex
uv run --no-project python check/review.py --copy
uv run --no-project python check/spread.py
uv run --no-project python check/arithmetic.py
uv run --no-project python check/bundle.py
```

[审阅检查](check/review.py) 检查日志、缺字、引用、溢出、字体嵌入、题名、作者字段、外链和双语编号。Lean 构建命令列在包内说明。此处只对已有模块做轻量导入核验，不触发研究目录中的构建。
