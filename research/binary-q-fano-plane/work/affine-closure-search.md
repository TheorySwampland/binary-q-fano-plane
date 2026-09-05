# 仿射闭包后的一次有限 SAT 检查

本轮把 [八十五条必要仿射线性后果](affine-obstruction.md) 加入固定四十五块超平面截面的完整扩张模型，完成一次三十秒、单 CPU 的构造搜索，结果为 **UNKNOWN**。原始偏移坐标与陪集选择一一对应；本轮只采用已经验证的平移规范，没有编码额外的 \(C_9\) 字典序条件，也没有要求解保持任何非平凡自同构。

没有找到完整设计，也没有不可扩张证书。新增线性条件是已核验的必要条件，但这次有限运行没有解决该截面的扩张问题，更没有解决全局存在性问题。

## 变量对应

复用 [affine_search.py](affine_search.py) 的固定截面、方向排序、\(5376\) 个候选、\(2352\) 个恰选一约束及 product 编码。对每个残余二维方向 \(L_j\)，按顺序检查标准单位向量 \(1,2,4,8,16,32\)，每遇到不在已生成空间中的向量便加入，得到四个补空间基向量 \(c_{j,0},\ldots,c_{j,3}\)。原始偏移位 \(4j+i\) 是 \(c_{j,i}\) 的系数，与 [affine_obstruction.py](affine_obstruction.py) 完全相同。

枚举每个方向的十六个四位取值 \(m\)，直接构造陪集

\[
\left(\sum_{i=0}^{3}m_i c_{j,i}\right)+L_j.
\]

把这一集合与原模型的十六个陪集匹配，逐方向核对所得映射为双射。每个候选变量与对应四位模式用双向 CNF 等价相连，每个方向增加八十条子句。没有直接从陪集最小代表元的二进制位推断商空间坐标。

闭包记录中 bit0 是常数项，bit \(i+1\) 是自由变量 \(i\) 的系数。自由变量 \(i\) 通过第一轮 `free_original_indices[i]` 映回原始 \(1344\) 位坐标，因此新增方程为所列原始坐标位之 XOR 等于 bit0。完整扩张约束本身蕴含原 parity 方程，故在该 parity 解空间上取得的八十五条线性后果可直接加入。

## 稀疏化与编码

仅用 \(r_i\leftarrow r_i+r_j\) 的可逆初等行操作严格降低系数总重量，同时携带相对于原八十五条方程的组合 mask，以及相对于原 \(1953\) 个二次式的 source mask。逐条重建核对两个 mask，并独立计算组合矩阵与新系数矩阵的秩都为 \(85\)。这一变换保持整个方程组等价。

总计 \(462\) 次行 XOR 将系数出现总数由 \(13820\) 降至 \(10048\)，方程最小及最大重量由 \(16,307\) 变为 \(15,248\)。没有声称此基达到最优稀疏度。

每条 XOR 方程使用二元 XOR 链，最后两个变量直接编码相等或不等。对长度一至五、两个 RHS 值的全部 \(124\) 个输入赋值，枚举辅助位验证 CNF 可满足性恰好等于目标奇偶条件。

求解前，`alpha_projection_review` 已独立数值核验全部八十五条二次式组合证书及原坐标秩增量；`independent_route` 又逐项读审本次方向排序、补空间坐标、双向陪集链接、自由位映回、稀疏行变换来源及 XOR 子句，确认未发现删去实际扩张的映射错误或范围缺口。

| 分量 | 新变量数 | 新子句数 |
| --- | ---: | ---: |
| 原完整 exact-cover product 编码 | 24192 | 105840 |
| 完整平移规范 | 0 | 13 |
| 原始偏移位与候选的双向连接 | 1344 | 26880 |
| 八十五条必要线性式的 XOR 链 | 9878 | 39682 |
| 合计 | 35414 | 172415 |

CNF 为 \(2978382\) bytes。准备阶段用时 \(0.15665\) CPU 秒、\(0.160852\) 墙钟秒，峰值 RSS 为 \(34979840\) bytes，低于额外准备五秒的预算。完整生成记录、变量映射、每条稀疏方程及两个来源 mask 均已保存。

## 有限搜索

仅运行一次 CaDiCaL，内置限时三十秒，复用原监控器每半秒记录 solver 与 supervisor 的实际 PID、CPU 百分比及合计 RSS；合计 RSS 达到 \(950000000\) bytes 时停止，绝对预算为 \(1000000000\) bytes。关闭 DRAT 输出。本轮没有新增大规模证明生成或证明检查任务。

这次求解的墙钟耗时为 \(30.172\) 秒，CaDiCaL 自报进程 CPU 时间为 \(29.92\) 秒，合计峰值 RSS 为 \(404946944\) bytes。返回码为 \(0\)，停止原因是 solver 自身三十秒限时，见 [完整结果](data/affine-closure-search-sparse-30.result.json) 及 [原始日志](data/affine-closure-search-sparse-30.log)。共记录 \(515606\) 次冲突、\(1781593\) 次决策、\(308689223\) 次传播。没有生成 DRAT，也没有 SAT 候选。

supervisor 的实际 PID 是 \(74885\)，solver 的实际 PID 是 \(74887\)。完成后用 `ps` 独立确认两者均已退出，见 [终止核查](data/affine-closure-search-sparse-30.termination.json)。默认 sandbox 首先阻止了 `ps` 预检，该次尝试没有启动 solver；获得所需进程读取权限后才启动这里唯一的一次搜索。

SAT 输出必须先选出原始候选，重建全部 \(381\) 个三维 blocks，再经 [finite_geometry.py](finite_geometry.py) 的全局独立检验；仅凭 SAT 返回码不能报告构造成功。没有经过独立证明检查的 UNSAT 响应也不能报告截面不可扩张。UNKNOWN 或资源停止不产生存在性或不存在性结论。

## 复现与记录

实现为 [affine_closure_search.py](affine_closure_search.py)。准备与求解分离，使独立审查可以在实际搜索前检查偏移映射和行操作。

```sh
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/affine_closure_search.py --tag <fresh-tag>
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/affine_closure_search.py --tag <prepared-tag> --run-prepared
```

本次标识为 `sparse-30`。主要记录为 [模型大小及哈希](data/affine-closure-search-sparse-30.encoding.json) 和 [坐标映射及行变换证书](data/affine-closure-search-sparse-30.basis.json)。旧前缀不可覆写，同一个已运行前缀不可重复启动。

保留原始 CNF、变量及来源证书、编码记录、日志、结果与终止核查。为避免重复保存大型归约文件，把 simplified CNF 与 extension stack 移至 `/private/tmp/binary-q-fano-affine-closure-search-sparse-30-archive/`；结果 JSON 保留实际归档路径、原路径、字节数及 SHA-256。它们只保存等价的归约公式和模型重建信息，不保存学习子句数据库或搜索启发式状态，也没有产生新的 UNSAT 证明链。
