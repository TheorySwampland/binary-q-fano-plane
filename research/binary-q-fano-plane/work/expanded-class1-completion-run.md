# 类一的单次求解与条件证明检查

**唯一实际尝试的结果为 UNKNOWN。** [运行器](expanded-class1-completion-run.py)已独立核对全部原行编码字节并唯一调用 CaDiCaL；求解器正常返回 20 后，唯一 DRAT-trim 调用正常返回 **1**。虽然其日志含有 `s VERIFIED`，这不满足执行前已经冻结的“DRAT 退出码必须为 0”规则。完整尝试退出码为 **2**；数学成功标志保持为假，不能把此次记录改写成已认证 UNSAT。

[配置](data/expanded-class1-completion-run.config.json)只处理认证类一代表 $(32,39,34,38,36,37,35)$，其实际 CNF 有 **1821 个变量、42987 条子句**。源码、配置及原先接受规则均保持冻结，没有重跑 native 程序。[执行前准备说明](expanded-class1-completion-run-preparation.md)按原文存档，SHA-256 为 `9d1be1a47085b94cd43840621dc2a5fd010282475998759f67aaec5108dbab8a`。

冻结源码 SHA-256 为 `b53e482dba123493f2d2e2fcd455573710448681a9e35655a4dbcc78f98be152`，配置 SHA-256 为 `624b4f3e5f796c341613c9e70912666bb976ff6c5dc75339dfa612724501d744`。配置直接绑定这个源码、十四项真实输入、两个冻结本地二进制、精确命令、资源策略和所有新输出。本前缀属于后续独立批次，不修改已冻结的原几何和编码材料。

## 已完成的输入

[完整原几何](data/odd-cover-unselected-expanded-residual.class1.geometry.json)已经[独立回代](data/odd-cover-unselected-expanded-residual-result-review.json)及[实际执行记录](data/odd-cover-unselected-expanded-residual-result-review.execution.json)认证。类一有 1821 个合法原始块变量、1848 条残余行，每个变量关联七条原线。回代对两类共 15360 个保存候选和 3696 条原行实际 PASS；类一的补全状态仍为空值。类二的三行排除不适用于类一。

[实际编码报告](data/expanded-class1-completion.json)与[唯一执行记录](data/expanded-class1-completion.execution.json)确认：1848 条 ALO、41139 条逐对 AMO，共 42987 条子句；[CNF](data/expanded-class1-completion.cnf)为 630568 字节。Root 唯一编码退出码为零，完整及预算通过，写后 CPU 为 0.101925 秒，RSS 为 42041344 字节。

十四项输入是类一几何，其生产源码、声明、报告及实际执行记录，独立几何检查源码、声明、报告及实际执行记录，以及编码源码、声明、报告、实际执行记录与 CNF。运行器重新核对三个前置实际退出链、写后预算、类一身份、独立几何 PASS 与编码的九项输入绑定。

关键散列为：

* 几何：`4ae9016b40805e9d5d5d1cb28d233c47ef4eb9bc654662bca6ec50a3da34dcf7`。
* 编码源码：`33ebbd2e77d47fb1ca324386d54352fa8d1bd72adcff7d42847b4f5e93255241`。
* CNF：`a3178ad828ace2507833145725885f63b6fa27bf3098eeeb23855552d77d3f24`。
* 编码报告：`1d04778482c9a0c08d5ea2ee3740d8da93b3fb34664cc9756ed2b7c2c67ea47c`。
* 编码实际执行记录：`55f6488f21f09e5e4a5e56ff43801a418b4d0fdd63a7c99efe0ee4d99081e3e1`。

## 启动前的独立 CNF 回查

新源码不导入编码器、旧运行器或任何研究模块，也不重新枚举几何。它从已认证几何的原始行读取变量列表，独立遍历每行及其所有变量对，逐字节比较实际 CNF 的完整头部、几何和编码源码散列注释、每条原行编号、ALO、每个 AMO、终止零、换行和文件末尾。

这一步必须核对全部 1848 行、42987 条子句与 630568 字节，并将 PASS 写入新的 `.cnf-review.json`，然后才可能创建求解器进程。该独立实现使用直接后缀遍历，不调用编码器的写出或读回函数。没有辅助变量、附加假设、对称性约束、去重或化简。

## 数学验收

CaDiCaL 最多调用一次。正常退出 10 后，必须读取和保存全部 1821 个变量的完整一致赋值，逐一核对 1848 条原行恰覆盖一次，确认恰选 264 个新原始块，并回代全部 42987 条实际 CNF 子句。新的 `.candidate.json`保存全赋值、264 个原始块记录及固定 119 块基。结合已认证原几何，这给出该固定种子的 383 块目标奇覆盖；不宣称得到 381 块设计。

只有求解器已回收、正常退出 20、无外部停止、实际 native CPU 不超过二秒，并有严格小于 10000000 字节的非空证明，才调用唯一一次 DRAT-trim。负面成功要求检查器同样正常回收、退出码零、无外部停止、日志存在完整的 `s VERIFIED` 状态行，以及证明在检查前后和最终产物中的散列一致。所有输入、配置和源码结束散列也必须一致。

SAT 分支同样在退出后检查证明文件大小，避免快速退出绕过采样门槛。异常、信号、超时、过量证明、未回收进程、非正常返回或仅有未经检查的 UNSAT 均保存为 UNKNOWN，不重试。若认证 UNSAT，结论只直接排除这个固定类一种子；已认证线性等价类中的传递需按原分类定理引用。

## 统一资源和回收

全部输入读取、独立 CNF 回查、求解、条件 DRAT、SAT 验证、采样子进程、产物散列及报告写出共用 **5 CPU 秒、200000000 字节 RSS、6 秒外层墙钟**。阶段之间不重置预算。

| 控制 | 预设 |
| --- | --- |
| 每个 native 进程 | CPU 硬上限 2 秒；命令另带 `-t 2` |
| 每个 native 的墙钟停止点 | 1.75 秒，为终止及回收留量 |
| supervisor | 绝对 CPU 软守卫 0.5 秒；原生 soft/hard 为 1/2 秒 |
| 整批 CPU 守卫 | 已回收 CPU 加活跃单线程进程墙钟上界达到 4.45 秒即停 |
| 整批墙钟守卫 | 内部 4.5 秒，保留清理、散列和报告余量 |
| RSS | 180000000 字节采样停止，最终接受严格小于 200000000 |
| 证明 | 10000000 字节采样停止，所有完成路径另有严格末尾门槛 |
| RSS 采样 | 间隔约 0.1 秒，单次 `ps` 至多等待 0.15 秒 |
| 回收 | native TERM 后至多等 0.12 秒，再 KILL；KILL 后至多等 0.25 秒 |

父进程的 CPU 硬上限保留为二秒，是为了允许 native 子进程继承后合法设为二秒；父进程仍受更早的绝对 CPU 守卫。不能将父 hard 先降到一秒，再要求子进程提高到二秒。

所有已启动 native 和采样器都使用 `wait4` 唯一回收，记录真实退出状态、各自 CPU 和峰值 RSS；不与 `poll`、`wait` 或 `communicate` 混用。信号处理只置停止标志，避免在内核回收完成但资源尚未入账时抛异常。清理阶段不调用会抛出的普通守卫，确保已经开始的 TERM/KILL 流程继续到有界回收观察。未确认回收时，资源账目明确不完整，不能接受数学结论。

CPU 验收取“各次 `wait4` CPU 之和”与 `RUSAGE_CHILDREN` 累计值的较大者，再加 supervisor 的全进程 CPU。两种子进程读数只允许每个子进程二微秒加一微秒的总舍入容差；全部子进程已回收仍是独立必要条件。活跃进程以墙钟估计 CPU 上界，依赖冻结 CaDiCaL、DRAT-trim 和 `ps` 各自单线程运行。

最终 RSS 上界是父进程峰值、所有 native 中最大峰值和所有采样器中最大峰值之和；至多一个 native 与一个采样器同时运行，因此这是并存 RSS 的保守上界，不是同时测得的精确峰值。RSS 与证明停止阈值都是采样门槛，不是操作系统硬配额；采样间隙可能越过门槛，最终验收会拒绝超限记录。

程序内部接受要求写报告及取散列后的墙钟严格小于 5.7 秒。内部时钟从其余标准库导入前开始，不含此前解释器启动，因此 Root 还必须检查整个实际工具调用墙钟严格小于六秒。最后 CPU/RSS 采样包含报告及散列，不包含末尾标准输出自身的序列化与打印。进程创建和操作系统调度不提供严格实时保证，未观察到完整退出或回收均不能冒充满足预算。

## 唯一输出和执行边界

所有新输出采用 `data/expanded-class1-completion-run` 前缀。配置已经写出；实际程序另排他创建 `.started.json`、`.cnf-review.json`、求解及条件 DRAT 的 `.started.json/.json/.log`、原始 `.model/.drat`、可选 `.candidate.json` 和总报告 `.json`。发现任一运行输出已存在便拒绝开始。所有失败产物保留，配置和源文件也不得在一次实际尝试后修改以重跑。

监督方式沿用[冻结旧种子运行器](odd_cover_unselected_completion_run.py)的单次调用、正常 UNSAT 条件证明检查和进程回收原则；新源将共享预算与独立字节回查写在本文件内。没有执行、导入或修改旧运行器。

Root 在全部静审完成后已唯一执行以下命令，**不得重跑**：

```sh
env PYTHONOPTIMIZE=0 UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/expanded-class1-completion-run.py --run-prepared
```

本环境已知沙箱会阻止 `/bin/ps` 查询，因此 Root 对上述唯一正式调用使用 `require_escalated`，自动审查允许后才执行，没有另作 `ps` 探测。这是已知执行环境要求，没有新增用户确认请求。

原验收规则要求实际退出码零、最终标准输出 `complete=true`、`within_budget=true`、`resource_accounting_complete=true`、报告散列绑定和 Root 的外层墙钟观测。本次虽然资源及回收通过，却没有得到前两项成功状态。Root 已保存[实际执行记录](data/expanded-class1-completion-run.execution.json)，包含真实原始标准输出及退出码。准备阶段没有调用求解器、DRAT、`ps`、旧程序、AST 或编译检查；本节所述唯一实际调用随后由 Root 完成。

现有独立审者 **branch_review** 已全文核验源码、最后补丁、完整配置和准备说明，并核对实际散列，执行前静审为 **PASS，无阻断**。父进程限制继承、逐子资源舍入、全部完成路径的证明大小、真实 DRAT 行边界、最终证明散列及有界回收均已复审。Root 完成最终静审后安排了上述唯一调用；此次尝试本身仍没有决定类一的数学状态。

## 唯一实际记录

[独立 CNF 回查](data/expanded-class1-completion-run.cnf-review.json)实际 PASS：1821 变量、1848 条原始行、42987 条子句、630568 字节全部通过。随后两个 native 进程及两个采样器共四个子进程全部由 `wait4` 回收，没有清理信号或遗失等待状态。

| 记录 | CaDiCaL | DRAT-trim |
| --- | ---: | ---: |
| 观察到的调用数 | 1 | 1 |
| 实际正常退出码 | 20 | 1 |
| native CPU 秒 | 0.017352 | 0.037269 |
| native 峰值 RSS 字节 | 7569408 | 50577408 |
| 外部停止原因 | 无 | 无 |

[DRAT 日志](data/expanded-class1-completion-run.drat.log)记录读取 1385 字节的二进制证明，并打印 `c trivial UNSAT` 和 `s VERIFIED`；另有一条“待删除子句未找到”的警告。运行器按冻结规则拒绝非零 DRAT 退出码，保存 `ValueError('Independent normal DRAT exit 0 and exact s VERIFIED')`，`complete` 和 `fixed_seed_nonextendible` 均为假。这里不根据删除警告推断证明有效或无效。

最终写报告并取散列后的合计 CPU 为 **0.159706 秒**，保守合计 RSS 上界为 **94339072 字节**，内部墙钟为 **0.241936542 秒**；Root 整个实际工具调用墙钟为 **0.256687458 秒**。两种子进程 CPU 读数完全一致，差为零；资源账目及全部预算观测通过。它们说明这是完整结束且受限的 UNKNOWN 尝试，不代表证明已按原协议验收。

关键实际产物 SHA-256 为：

* 唯一运行声明：`bc00e6c9873476883e6e8ed74afc0ba08a3f7088d72ea1a72c6e1b53dcbfd39a`。
* 原行 CNF 回查：`4881fe1786646f702e101c8abdf26c58af77e5841f1ecc328128c5f65f0abfeb`。
* 1385 字节证明：`3b3b2c903eebc3e11255043eb984b97b8698709ab1ce5627b9e0df3a96ec9683`。
* 运行报告：`28e2cabafd2c89543708ed1711fc829a634c8c718c873e8d28434bf9132dd010`。
* 实际执行记录：`d23f7cebfca12b1816c1f83d94717831f3cc8757bcb098a90c1874299a6bf24f`。

本地未找到 `drat-trim.c` 的源版本。对同一个冻结安装二进制的极小静态反汇编显示，主函数在打印 `c trivial UNSAT\ns VERIFIED` 的分支将返回寄存器设为一；这能解释日志文字与退出码并存，却不改变原验收协议，也不在本批重新执行该二进制。随后可另行准备独立的原 CNF 与已存证明回代；新检查若成功，将提供新的数学证据，不会倒改本次 UNKNOWN 记录。

**branch_review** 已独立静读本次报告、完整实际执行记录、两阶段记录及日志，状态、资源、回收、输入与产物绑定核对 PASS；本稿的实际结果转录也已通过最后全文复读。未解码证明或重跑任何算法。
