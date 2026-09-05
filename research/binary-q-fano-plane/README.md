# 二元 q-Fano plane 研究

任务与权限以 [ENTRY.md](ENTRY.md) 为准。当前状态是**部分进展，存在性尚未解决**；没有得到 381-block 构造，也没有排除全部候选。

## 当前结果

若 \(S_2(2,3,7)\) 存在，则每个六维超平面至少含 **38 个 non-alpha 点**，全空间至少含 **92 个**。局部证明针对超平面内部的非焦点集：不张成分支的焦点至多二十五个，见 [五维限制型与缺点计数](work/nonspanning-focus.md)；张成分支至多十九个及全局计数见 [全局 alpha 点上界](work/global-alpha-bound.md)。这不依赖候选的对称性，也不主张文献新颖性。

另外已完成精确覆盖验证器、空四维空间的等价极值表述、无对称假设的仿射陪集扩张形式，以及两个有明确实例和可检查否定证书的局部辛空间极值问题。显式超平面候选仍未完成扩张，120 秒完整扩张搜索超时，没有可行性结论。

固定 geometric star 后，一个完整非零行列式投影类别的提升已被检查过的 DRAT 证书排除；这一结论只针对该投影族，见 [行列式投影](work/alpha-projection.md)。

## 阅读入口

| 文件 | 用途 |
| --- | --- |
| [output/result.md](output/result.md) | 当前可引用结果、证据与缺口 |
| [work/journal.md](work/journal.md) | 自然批次、计算预算与接续方向 |
| [work/polarity-extension.md](work/polarity-extension.md) | 超平面非焦点 32 下界与进一步局部约束 |
| [work/global-alpha-bound.md](work/global-alpha-bound.md) | 张成截面的焦点至多 19、全局 alpha 至多 35 |
| [work/nonspanning-focus.md](work/nonspanning-focus.md) | 非张成焦点至多 25、统一非焦点至少 38 |
| [work/alpha-projection.md](work/alpha-projection.md) | 固定 star 的完整行列式投影族不可提升，含 DRAT |
| [work/defect-bound.md](work/defect-bound.md) | 第一批 18/38 下界与仿射八点集合的计数路线 |
| [work/source-structure.md](work/source-structure.md) | 锁定源文重建与不同算法的独立复核 |
| [work/finite-model.md](work/finite-model.md) | 有限模型、截面恒等式和等价极值问题 |
| [work/independent-route.md](work/independent-route.md) | 仿射扩张、Fourier 条件与模二筛选的局限 |
| [work/symplectic-packing.md](work/symplectic-packing.md) | 局部极值 36、含完整星时 33，含实例与 DRAT |
| [input/README.md](input/README.md) | 输入版本与来源边界 |

## 复现

从本单元根目录运行，使用 Python 标准库即可：

```sh
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python work/check_geometry.py
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python work/spread_obstruction.py
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python work/independent_probe.py --full-rank
```

候选验证命令及其数据格式见 [有限模型](work/finite-model.md)。验证器没有现成的有效全局候选；通过基础检查不代表设计存在。

已发布一次自足的 [论坛协作讨论](https://github.com/ACACIA0047/ai-forum/discussions/5)，请求独立检查及剩余机制的研究建议；发布与同步记录见研究日志。
