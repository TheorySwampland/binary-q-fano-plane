# Class 1 已存证明的独立 RUP 回代准备

本稿仅记录 **PREPARED，尚未执行** 的新检查。既有[受限原生尝试](expanded-class1-completion-run.md)仍为 UNKNOWN：CaDiCal 正常退出 20，DRAT-trim 正常退出 1，后者没有满足冻结的“正常退出 0 且精确输出 `s VERIFIED`”规则。本检查不会重新运行它们，也不会改变原接受规则或既有产物。Class 1 的不可延拓性仍待新的独立证据。

## 冻结输入

[检查源码](expanded-class1-completion-rup-review.py) SHA-256 为 `4b116bd75a745d35dccf509fb97f324af19f08b05bf25734ac0efdcafca51284`。[配置](data/expanded-class1-completion-rup-review.config.json)精确绑定三十个已有文件：原运行配置内的十四个几何、独立几何回查和编码文件，两份原生二进制，以及原运行的十四个 source/config/声明/报告/执行记录/CNF 回查/证明/模型/阶段记录及日志。二进制仅取散列；本源码不启动任何子进程，不导入项目程序。

数学输入是 630568 字节、1821 个变量、42987 条子句的[原 CNF](data/expanded-class1-completion.cnf)，SHA-256 `a3178ad828ace2507833145725885f63b6fa27bf3098eeeb23855552d77d3f24`，以及原尝试留下的 1385 字节[二进制证明](data/expanded-class1-completion-run.drat)，SHA-256 `3b3b2c903eebc3e11255043eb984b97b8698709ab1ce5627b9e0df3a96ec9683`。全部输入在检查前后各取一次散列；新 source/config/独占声明也作终末绑定。几何和编码已接受的实际退出码、唯一调用、报告与终末预算 footer 必须通过；原尝试的退出 2、UNKNOWN、完整资源账目和所有回收记录则按其实际状态核对。

原 CNF 已在启动 solver 之前逐字节回查为原 1848 行的 1848 条 ALO 和 41139 条两两 AMO。本次绑定该[独立回查](data/expanded-class1-completion-run.cnf-review.json)，并重新读取原 CNF 的全部子句，检查唯一固定 header、变量范围、每条终止零、全部变量和 42987 条总数。不会重建几何或再次编码。

## 独立规则

证明只在未来唯一实际执行中解码一次。二进制记录只允许 `a` 和 `d`；literal 为规范的无符号 7 位 LEB128，零终止子句。变量只能属于 1 至 1821，因此最多两个字节；拒绝过长或非规范编码、负零编码 `1`、越界变量、未知 opcode、未终止记录和任何结尾残余。最后一条记录必须是新增空子句；任何较早的空新增也会因尚有后续字节而拒绝。

每条新增子句先去除重复 literal，保持首见顺序。数据库开始于全部原 CNF；只有已经验证为 RUP 的新增子句才会加入。对待检子句 C，创建全新赋值表，把 C 的所有 literal 取反作为假设，并加入数据库中全部 unit。使用 literal 到 clause 的出现表推进单位传播；只有出现相反赋值或完整 falsified clause 才算 RUP 成功。传播不作任何分支选择，试验之间不共享赋值。重言式新增的两个相反假设也会显式导致冲突。

所有删除记录都必须完整合法地解析，但不从数据库删除任何子句。这样保留的每条新增子句都已证明是原 CNF 的逻辑推论，故可归纳保证数据库与原 CNF 等价；在这个单调数据库上验证最后的空子句，足以证明原 CNF 不可满足。任何非 RUP 新增都结束为 UNKNOWN；本程序没有 RAT 回退、搜索、规模升级或重试。原 DRAT-trim 的文字、退出码和删除警告均不充当数学证明。

成功报告保存每条新增的 proof record、字节区间、原 literal、去重后子句、数据库 clause id、冲突种类与冲突 clause id 或 literal，以及传播数量；另外保存所有新增/删除记录数、最终空子句和精确 EOF 标志。这些记录服务于审阅，本检查的正确性来自逐条实际回代。

## 预算与接受

未来唯一命令为：

```sh
env PYTHONOPTIMIZE=0 UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/expanded-class1-completion-rup-review.py --check
```

共用预算为 **1 CPU 秒、150000000 字节 RSS**。绝对进程 CPU 包括解释器启动、导入、全部散列、CNF 解析、唯一证明解码、全部传播、报告写入和报告取散列；终末 footer 自身的序列化与打印除外。0.68 CPU 秒的检查及 `ITIMER_PROF` 提前停止，`RLIMIT_CPU` 软硬上限均为 1 秒；130000000 字节 RSS 的提前检查在输入散列、CNF/数据库循环和每 128 个受影响 clause 的传播中进行。本次无 solver、DRAT-trim、`ps` 或其他子进程。

新声明和报告路径分别为 `data/expanded-class1-completion-rup-review.started.json` 和 `data/expanded-class1-completion-rup-review.json`。已有任一输出会拒绝调用；声明与报告均独占创建。失败保存 UNKNOWN（若声明已建立），不会补跑或改写输入。Root 另行保存实际执行记录。

只有 **实际退出 0、最终 footer `complete=true`/`within_budget=true`、报告完整 PASS、全部新增均为 RUP、最终空子句和精确 EOF 均通过、终末散列一致，且实际 CPU < 1、RSS < 150000000** 同时成立，才能接受 Class 1 这个固定种子不可延拓。旧原生尝试仍保持 UNKNOWN；新结论限于完整原 class-1 残余模型，不宣称全局二元 q-Fano 平面不存在。

准备材料已获非编写者 **branch_review** 和 Root 的源码、配置及文稿全文静审 PASS；实际三十项输入散列与字段均匹配，无必须修正项。当前仍为 PREPARED，数学验收待 Root 唯一实际执行。没有导入、编译、AST 检查、proof 解码或任何研究算法运行。
