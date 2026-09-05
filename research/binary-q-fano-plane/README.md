# 二元 q-Fano plane 研究

任务与权限以 [ENTRY.md](ENTRY.md) 为准。当前状态是**部分进展，存在性尚未解决**；没有得到 381-block 构造，也没有排除全部候选。

## 当前结果

若 \(S_2(2,3,7)\) 存在，则每个六维超平面至少含 18 个 non-alpha 点，全空间至少含 38 个。更强的局部表述针对超平面内部的非焦点集，完整证明与可重跑枚举见 [焦点缺陷下界](work/defect-bound.md)。这不依赖候选的对称性，也不主张文献新颖性。

另外已完成全体二维、三维子空间的独立双枚举、精确覆盖候选验证器，以及用空四维子空间表述的等价极值问题。已知局部必要结构仍未闭合为全局设计。

## 阅读入口

| 文件 | 用途 |
| --- | --- |
| [output/result.md](output/result.md) | 当前可引用结果、证据与缺口 |
| [work/journal.md](work/journal.md) | 自然批次、计算预算与接续方向 |
| [work/defect-bound.md](work/defect-bound.md) | 超平面 18、全局 38 下界的完整证明 |
| [work/source-structure.md](work/source-structure.md) | 锁定源文重建与不同算法的独立复核 |
| [work/finite-model.md](work/finite-model.md) | 有限模型、截面恒等式和等价极值问题 |
| [input/README.md](input/README.md) | 输入版本与来源边界 |

## 复现

从本单元根目录运行，使用 Python 标准库即可：

```sh
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python work/check_geometry.py
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python work/spread_obstruction.py
```

候选验证命令及其数据格式见 [有限模型](work/finite-model.md)。验证器没有现成的有效全局候选；通过基础检查不代表设计存在。
