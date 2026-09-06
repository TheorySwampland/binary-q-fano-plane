# 补全 CNF 的独立实际审查

实际审查结论为 **PASS：保存的 CNF 精确编码了冻结残余模型的全部原始行，没有辅助变量或附加对称约束**。这只确认编码正确，可满足性仍未判定。本次没有启动求解器，没有重做 7680 个候选的几何枚举。

负责人批准本次单次、不超过一 CPU 秒和 100 MB 的独立编码审查。审查器经过静态检查后只执行一次；[启动声明](data/odd-cover-unselected-completion.review.started.json)使用独占创建，禁止重复运行。对应的[独立审查源码](data/odd-cover-unselected-completion.review.py)和[完整机器报告](data/odd-cover-unselected-completion.review.json)均已保存。此前对生成及正例提取程序的审查见[源码审查](odd-cover-unselected-completion-source-review.md)。

## 实际检查

审查器读取已冻结的残余数据和固定 119 块结果，独立重建 1898 个变量到原始有效候选 ID 及七维基的完整双射。它没有使用 CNF 几何文件中已有的变量映射作为正确性的依据，而是要求该文件逐项等于从残余数据重建的结果。固定 119 块基也逐项与冻结种子比较。

全部 1848 个残余行编号检查为 2240 个原始零交行中恰好未占用的行。每行的三个原始点、相容候选到变量的转换及子句位置记录均由残余数据重新生成，再与几何来源文件严格比较。

对每个原行，审查器依次重建一个至少一子句和该行变量的全部成对至多一子句，并与 CNF 逐子句精确比较。缺少子句、额外子句、不同文字或不同变量映射都会失败。最终结果为：

| 检查项 | 实际结果 |
| --- | ---: |
| 候选与变量双射 | 1898 |
| 原始残余行 | 1848 |
| 至少一子句 | 1848 |
| 成对至多一子句 | 44737 |
| 全部 CNF 子句 | 46585 |
| 行与变量关联 | 13286 |
| 每个变量关联的原行数 | 7 |
| 辅助变量 | 0 |
| 附加对称约束 | 0 |

因此满足赋值恰要求每条残余线被覆盖一次，并自动选择 \(1848/7=264\) 个候选。该 CNF 的存在性问题与固定 119 块补全严格等价；无解也只排除这个固定种子。

## 文件绑定

审查核对三个冻结输入及生成源码的预期散列，还检查编码清单中的完整输入、输出键集合，以及各文件的路径、长度和散列。全部来源、CNF、几何文件和编码记录在审查前后重新散列，确认没有变化。

| 文件 | SHA-256 |
| --- | --- |
| [CNF](data/odd-cover-unselected-completion.cnf) | `a57980e089cefa65a4f67e0a64ff9f5048a3ea796e34df00fd3b872fa73cccb4` |
| [几何来源](data/odd-cover-unselected-completion.geometry.json) | `7de236f6ffa4ac806134d07aab2b41bf5e16ec6bf841b57b7f5ea85b4de17382` |
| [生成源码](odd_cover_unselected_completion.py) | `f93e0b80597d3026eff2ae4ffa2ab60218d448cefb6b41d82c515a198e9d4165` |
| [编码记录](data/odd-cover-unselected-completion.encoding.json) | `02f46c0115a6a78d93833e6fb11254139d3b2b7a8dad6837bf84713f40e23cd0` |
| [独立审查源码](data/odd-cover-unselected-completion.review.py) | `4a41b8041a2220df2196d319b58f20c10731f81b938087e1db28a24ad7c0a774` |

CNF 为 637924 字节，几何来源为 814948 字节。完整机器报告保存全部受审文件的来源信息，并在顶层提供 `verdict: "PASS"`、`cnf_sha256`、`generator_source_sha256`、`geometry_sha256`，供后续运行器绑定本次审查对象。启动声明散列为 `82c3a856f6976238580afecf49660d697bd48589bd9ad3f3bda9b29d5ae2b96c`。

## 执行与资源

唯一执行命令为：

```sh
/usr/bin/time -p env UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/data/odd-cover-unselected-completion.review.py
```

进程退出码为零。审查器写最终报告前记录的 CPU 为 **0.060340 秒**，峰值 RSS 为 **44,040,192 字节**。外层 `time -p` 记录完整命令的 `real 0.09`、`user 0.08`、`sys 0.01` 秒。

审查器采用 0.70 CPU 秒提前停止及 100,000,000 字节 RSS 采样停止。只有全部原行、全部子句、文件前后绑定和最后预算检查通过，才设置 PASS。预算停止为 INCOMPLETE，其他异常为 FAIL，不会保留成功标志。

内部 CPU 和 RSS 字段早于末尾的小型 JSON 序列化及打印；外层时间记录覆盖了收尾，但不提供全进程 RSS。上述资源数据按其实际测量边界记录。本次实际审查没有自动重试或追加运行。
