# 七组协调实际证书的独立审查

**PASS：保存的基确实给出 119 个三维块的部分奇覆盖。** 本次只复核唯一执行的正例，没有重跑协调搜索，也没有调用外部求解器。此前的[静态审查](odd-cover-unselected-coupling-review.md)保留其运行前范围，本记录另行审查实际证据。

## 原始几何

[独立检查程序](data/odd-cover-unselected-coupling-result-review.py)不导入作者的几何、剪切或搜索模块。它从[实际结果](data/odd-cover-unselected-coupling.json)的 119 组三维基，各取八个二元线性组合生成子空间，再把七个非零点中的零和三元组识别为原始二维线。检查结果为：

* 119 个秩三子空间互异，未选择 \(B\)；其中 21 块与 \(B\) 交维二，98 块交维一。
* 833 次线与块关联恰为七条 \(B\) 内线各三重，以及 812 条不同外线各单重。
* 外线中 420 条与 \(B\) 交于一点，392 条与 \(B\) 零交。
* \(B\) 的七个点块度均为 23；其余点中 84 个块度为五，36 个块度为七。
* 原始 21 个邻接块与冻结输入一致。选中变体 `(0,7,2,6,4,5,3)` 的全部基、各点标签、98 条外线以及 21 个被选组对的实际兼容关系均与保存记录一致。

本次正例复核不需要重建未选变体或全部兼容图，也没有这样做。每个被选块都已在原空间中核验，因此正例不依赖对未选数据的正确性假设。

## 记录绑定

独立检查重新计算了全部冻结输入、协调源码、实际结果、原启动声明和执行转录的 SHA-256，并核对启动声明字段、结果中的来源绑定及执行摘要。完整散列见[机器审查结果](data/odd-cover-unselected-coupling-result-review.json)。关键值如下：

| 证据 | SHA-256 |
| --- | --- |
| [协调源码](odd-cover-unselected-coupling.py) | `b8b4f6e976dc9b2b4ada59e5e6e506fea4de21248ab4c140a7e68b79d880ae08` |
| [实际结果及 119 组基](data/odd-cover-unselected-coupling.json) | `22a64922616f307a795deaaacc5ee140eab8752f6d5c9c09e0a5cfc57e6afe4c` |
| [原启动声明](data/odd-cover-unselected-coupling.started.json) | `b2eaa1dcda966c8a2f1f409387e425b153fb9ec80c6755d5e4d24f8b746de1d9` |
| [实际执行转录](data/odd-cover-unselected-coupling.execution.json) | `0cd79a4cd4de7daa8666e95a3a96b9c0c393a1dca465dc69c370e31b1fb87e3e` |
| [独立检查源码](data/odd-cover-unselected-coupling-result-review.py) | `8a86f3b5b6e67ea8d2608e24bb1281b4358edd4c785bbcb98eeb94308480249a` |

原程序记录变体枚举、兼容图和存在性决策均完成，搜索未穷尽，因为已经在八个节点找到正例。启动声明限制唯一尝试；源码的独占创建及已存在结果检查阻止重复启动。运行命令明确使用 `PYTHONOPTIMIZE=0`，保留原程序的断言。原程序记录原生求解器调用数为零。

## 时间与内存

原协调程序的内部测量为 0.027626 CPU 秒、25,624,576 字节峰值 RSS。执行转录中先出现成功摘要，然后外层 `/usr/bin/time -l` 输出 `kern.clockrate` 权限错误，最终工具返回码为 1。该错误发生在证书保存后，属于外层资源收集失败；没有由此重跑研究程序。

转录没有分别捕获标准输出和错误，也未获得完整的外层扩展资源报告。内部测量早于最终 JSON 序列化和打印，因而不作为完整进程 CPU 或峰值内存的上界。

本次独立证书复核只执行一次，内部测得 **0.004692 CPU 秒、25,542,656 字节峰值 RSS**；同样是在最终审查报告写出之前测量。复核工具正常返回零，未运行搜索、求解器或完整兼容图重算。

检查源码及[独立启动声明](data/odd-cover-unselected-coupling-result-review.started.json)保留在仓库。其唯一执行命令为：

```sh
env PYTHONOPTIMIZE=0 UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/data/odd-cover-unselected-coupling-result-review.py
```

已保存声明与结果会阻止再次执行；如需后来独立复现，应在新目录复制输入和检查源码，保留本次冻结产物。

## 数学范围

该正例完全解决了指定七组剪切家族之间的协调，构造了所需的全部 21 个二维交块和 98 个一点交块。仍有 1848 条未覆盖线，尚缺 264 个与 \(B\) 零交的块。它不证明存在完整 383 块奇覆盖，也不证明存在 381 块二元 \(q\)-Fano plane。
