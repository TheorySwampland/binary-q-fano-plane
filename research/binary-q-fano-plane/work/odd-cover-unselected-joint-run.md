# 固定二十一邻块联合模型的单次有界求解记录

**唯一正式运行已结束，结果 UNKNOWN，SAT/UNSAT 未决。** Root 对已独立认证的 8926 变量、2534 条原行模型实际启动一次受限求解。证明文件触发预定证据提前停止条件，solver 经 SIGTERM 回收；没有取得正常 SAT 或 UNSAT，也未启动 DRAT 检查或 SAT 回代。实际报告和执行记录见末节；本次结果转录已由指定同一独立审者与 Root 对照实际记录全文核对通过。

本次范围是[完整联合模型](odd-cover-unselected-joint-model.md)中的固定二十一邻块、固定 eta=0 分支；模型未施加十四线投影原型、投影配额、剪切规范化或对称性。作者、指定唯一独立审者及 Root 在运行前已实际全文静读并通过[运行器](odd-cover-unselected-joint-run.py)、[配置](odd-cover-unselected-joint-run.config.json)和准备说明。Root 保存的[冻结准备记录](odd-cover-unselected-joint-run-preparation.md)保留当时尚未执行的状态及全部接受协议，以下各节据此保留预先固定的条件。源码、配置、准备副本与全部实际数据保持冻结；此次只转录已发生的运行，不授权后续实际计算。

## 已认证的原模型

[生产报告](data/odd-cover-unselected-joint-model.json)及[生产执行记录](data/odd-cover-unselected-joint-model.execution.json)保存 11600 个原候选、8926 个接受变量、2534 条实际原行和 62482 个关联。实际 CNF 含 767550 条子句、1592514 个文字、10865056 字节，没有辅助变量或额外假设。

[独立检查报告](data/odd-cover-unselected-joint-model-review.json)与[独立执行记录](data/odd-cover-unselected-joint-model-review.execution.json)已经实际 PASS，`model_equivalence_certified=true`。它从保存基独立重建实际空间、固定邻块、全部行列关联和每条 CNF 子句；原候选完备性来自实际交维、空间互异及理论全数。参数和枚举次序注释的语义未被独立认证，runner 不使用这些注释。

运行器绑定十六项冻结文件：两份旧坐标证书、两份局部证明、生产源码与配置、生产 claim、报告、执行记录、原几何与 CNF，以及独立检查的源码、配置、claim、报告和执行记录。两套真实执行链按各自 schema 核验：生产记录使用 `exit_code` 与 `tool_wall_time_seconds`；独立检查记录使用 `actual_exit_code` 与 `tool_wall_seconds`。两者的原样 stdout、解析对象、实际退出、写后资源采样、全部文件摘要和模型身份必须一致。

关键输入是：

| 输入 | SHA-256 |
| --- | --- |
| [原 CNF](data/odd-cover-unselected-joint-model.cnf) | `af54bbe34db71a135197da1b3963100fe3b5ebb40cd3af5759871c673289dc74` |
| [原几何](data/odd-cover-unselected-joint-model.geometry.json) | `68c7050a98b09e7f5fd5965006470a2adb4f272575088100351e70e621a76250` |
| [独立检查报告](data/odd-cover-unselected-joint-model-review.json) | `03dfa2ad1906217dfa95891819a87434a7209dc31980ae01f62c4b1575c2ad49` |
| [独立执行记录](data/odd-cover-unselected-joint-model-review.execution.json) | `978ed52019cf0997d120d35edefded9ef22d1df3d81e0a54a5b01c5ec4628615` |

原生程序也只使用以下已保存摘要的安装文件；不调用其 help/version 作为额外探测：

| 程序 | 路径及 SHA-256 |
| --- | --- |
| CaDiCaL | `/opt/homebrew/Cellar/cadical/3.0.1/bin/cadical`；`601c9fa8ba5d09fd81bb00c89b3e54832f138bccc3422bd8652e8cda4d74d1fa` |
| DRAT-trim | `/Users/Reiko/.local/bin/drat-trim`；`f58f63b0f76945d4c4c9ff6e87afaf870f579e67c0f7cca589492df8fc7ebd47` |

## 单次阶段与退出语义

通过全部前置绑定后，runner 最多启动一次 CaDiCaL，命令为固定二进制、`-t 18 -w <本次.model> <原CNF> <本次.drat>`。仅在正常 UNSAT 后，最多启动一次 DRAT-trim，命令为固定二进制、`<同一原CNF> <同一证明> -t 8`。不传入任何附加假设，不重写 CNF，不重新生成候选目录，不自动重试或更换求解器。

CaDiCaL 的 `-w` 将状态写入 `.model`；已保存的旧运行中，`.model` 含 `s UNSATISFIABLE`，原生 stdout 不含该状态行。因此新 runner 在 `.model` 中解析状态，不错误要求它同时出现在日志中。

| 实际原生退出 | 后续动作 |
| --- | --- |
| CaDiCaL 正常 10 | `.model` 必须精确报告 SAT，并进入完整正证书回代 |
| CaDiCaL 正常 20 | `.model` 必须精确报告 UNSAT，保存并绑定现有证明，才可启动唯一独立检查 |
| CaDiCaL 0、其他退出、信号或外部停止 | UNKNOWN，保留现场，不重跑 |
| DRAT-trim 正常 0 | 完整日志必须含恰好一条精确 `s VERIFIED`，且满足全部预算、回收及绑定条件 |
| DRAT-trim 正常 1 | 只允许下述预先固定的 trivial-UNSAT 窄分支 |

DRAT 的退出 1 例外只适用于表中固定 SHA 的二进制，并要求完整日志同时含恰好一条逐字节精确的 `c trivial UNSAT` 和 `s VERIFIED`。日志只把 CRLF 与 CR 作为换行边界处理，不删除行尾空格或 tab，不接受子串或部分行；也不得出现其他 `s ` 状态行。退出 0 同样要求完整精确 VERIFIED 状态。两种接受路径都必须正常回收、没有停止原因、没有清理信号或清理错误、实际 native CPU 合格，并且证明、原 CNF、二进制、日志、源码、配置和前置输入的摘要保持绑定。

这一窄例外来自[先前实际运行记录](expanded-class1-completion-run.md)所保存的同二进制正常退出 1、完整 trivial/VERIFIED 输出及其已记录静态分支说明。先前冻结协议要求 DRAT 退出 0，因此那个原生尝试仍保持 UNKNOWN；本次不倒改旧规则或旧记录，也不泛化接受任意非零退出码。

证明文件必须实际存在并小于上限。零字节并不自动代表成功或失败：任何文件仍须由独立检查真正验证；单独的求解器 20 永远不构成认证 UNSAT。检查未通过、真正超预算或证据不完整时保留 UNKNOWN，不能据此扩大结论或重新运行求解器。

## SAT 的完整原几何回代

SAT 分支保存 `.model` 原始字节及全部 8926 个变量的一致完整赋值，要求末尾零终止、无越界或冲突变量。它从冻结原几何中读取实际变量、基和原行，不读取未认证的参数注释。

* 逐一核对全部 2534 条原行恰有一个选中变量。
* 从实际 CNF 头开始核对全部 767550 条子句均满足，检查文字范围、终止零、规范字节、1592514 个文字、10865056 字节、EOF 和冻结摘要。
* 确认选中 98 个点交块与 264 个零交块，连同 21 个固定块得到 383 组七维基。
* 从这 383 组基重新展开实际空间，核对全部块互异；直接构造每块七条实际线及整个环境的 2667 条线。
* 核对七条 B 内线的重数恰为三，其余 2660 条线的重数恰为一；交 B 的非零点数直方图恰为 21 块各三点、98 块各一点、264 块零点。

只有全部回代、输入与原始模型文件的最终摘要检查通过，才保存 `SAT_VERIFIED` 和 `odd_cover_383_verified=true`。新的 `.candidate.json` 保存全赋值、362 个选中补块的实际基及原行关联、21 个固定块基和验证计数。这个正结果是指定分支的 383 块奇覆盖，不声称得到 381 块设计。

独立 DRAT 通过时，才保存 `UNSAT_VERIFIED` 和 `fixed_21_branch_nonextendible=true`。它排除的是这个明确固定二十一邻块分支；不据此断言全部全局配置不存在。

## 共享资源预算

全部启动、绑定、求解、条件 DRAT 或 SAT 回代、RSS 采样、清理、散列及报告写出共用 **30 CPU 秒**。预算按进程类别划分，阶段之间不重置。

| 项目 | 上限与提前停止 |
| --- | --- |
| 唯一 CaDiCaL | native CPU 硬上限 18 秒，命令另带 `-t 18` |
| 条件唯一 DRAT-trim | native CPU 硬上限 8 秒，命令另带 `-t 8` |
| parent | 绝对 CPU 接受上限 3 秒，提前停止 2.6 秒 |
| 所有 RSS sampler 合计 | CPU 接受上限 1 秒，提前停止 0.85 秒；每个 sampler 自身硬上限 1 秒 |
| 整次 CPU | 30 秒；共享保守提前停止 28.5 秒 |
| 合计 RSS | 接受上限 700000000 字节，采样提前停止 650000000 字节 |
| 内部 watchdog | 总体 36 秒；solver/checker 阶段分别 19/9 秒 |
| RSS 采样 | 间隔约 0.25 秒，单次 sampler 最长等待 0.2 秒 |
| 清理与 EOF | TERM 后至多 0.15 秒，再 KILL 后至多 0.35 秒；正常回收后日志 EOF 最长等待 0.15 秒 |

parent 的 CPU hard 保持为 18 秒，使 native 子进程能在继承后合法降设为 18 或 8 秒；parent 自身仍必须满足更早的绝对 CPU guard 和最终三秒验收。不能先把 parent hard 降为三秒，再让子进程提高继承到的 hard。

所有 native 与 sampler 都由 `wait4` 唯一回收，不混用 `poll`、`wait` 或 `communicate`。信号处理只置标志，避免在 `wait4` 成功而资源尚未记账时抛异常。清理期间不调用会抛出的普通 guard；未完成回收或丢失等待状态时，资源账目不能通过。

CPU 总账取逐子进程 `wait4` CPU 之和与 `RUSAGE_CHILDREN` 累计值的较大者，再加 parent 全进程 CPU；只允许每个子进程两微秒加一微秒的总舍入差。活跃的固定单线程 native 和 sampler 用其 wall time 作为保守 CPU 上界，而不把它称为实际 CPU 观测。最终还分别核对 solver、DRAT、parent 和所有 sampler 的分类上限。

RSS 验收采用 parent 峰值、顺序 native 中最大峰值与 sampler 中最大峰值之和，是并存 RSS 的保守上界。采样停止点不是操作系统硬 RSS 配额，采样间隙可能越界；最终 `wait4` 峰值与总账仍必须合格。内部 watchdog 与工具返回的 wall time 各按其记录保留，不互相换算或推断一致性。

## 证据与日志边界

本次新增证据总量必须严格小于 **50000000 字节**。输入 CNF 属于已冻结前置文件，不计入本次新增输出。

| 证据 | 边界 |
| --- | --- |
| `.drat` | native 每文件硬限制 48000000 字节，采样提前停止 46000000；接受时严格小于 48000000 |
| 其余全部输出合计 | 严格小于 2000000 字节；提前停止 1650000 |
| 每个 native 日志 | 最多 500000 字节 |
| `.model` | 严格小于 128000 字节 |
| `.candidate.json` | 严格小于 500000 字节 |
| 每份 JSON 元数据 | 严格小于 250000 字节 |
| Root 实际执行记录 | 预留最多 128000 字节，计入其余输出额度 |

stdout/stderr 合并到 PIPE，parent 以非阻塞方式每轮最多复制 65536 字节到独占日志，避免持续输出饿死资源采样。超出日志上限时截断保存到边界、记录停止并有界清理，不再追加大日志。成功路径必须在 native 正常回收后继续读到真实 EOF，确认 `log_complete=true` 后才解析 DRAT 状态；当前可读片段中的 VERIFIED 不够。

proof 使用 native `RLIMIT_FSIZE`，其余大小采用专门输出限制、采样与最终合计检查；尤其 `.model` 的单独边界不是额外操作系统硬配额。各类 guard 及最终接受条件不承诺采样之间绝不会暂时越界。快速正常 SAT 或 UNSAT 也必须经过最终证明与其他证据大小核验，不能绕过循环采样。失败文件保留；部分、截断、过量、丢失或未回收的证据都不能支持数学成功。

## 独占输出与实际验收

所有新运行文件使用 `work/data/odd-cover-unselected-joint-run` 前缀：全局 `.started.json/.json`、`.model/.drat`、可选 `.candidate.json`、solver 与条件 DRAT 各自的 `.started.json/.json/.log`。Root 另行写 `.execution.json`。任一保留路径已存在或为符号链接就拒绝启动；所有文件首先独占新建，native 只填写该次自己预留的空 `.model/.drat`。全部失败现场保留，无自动重试。

正常结束后，runner 保存全部已启动进程的真实状态、资源记账、两阶段实际调用数、证据大小及摘要。成功路径重新核对全部十六输入、两个 native 二进制、源码、配置、全局 claim 和正证书或证明的最终绑定。报告写入并散列后才取得最终 parent/child CPU 与 RSS 样本；它明确不含末尾 footer 的序列化与打印。Root 必须保存实际退出、原样 footer、解析对象、精确工具 wall time 和不超过预留大小的执行记录，不声称额外终止时 CPU/RSS 观测。

只有实际退出码 `0`、最终 `complete=true`、`report_complete=true`、`within_budget=true`、`resource_accounting_complete=true` 和完整报告摘要绑定同时通过，才接受对应 SAT 或 UNSAT。正常但未决定的尝试退出 `2`，保留 UNKNOWN。未能写出最终报告、预算越界或缺少真正退出观察时也不能接受数学成功。

Root 已从仓库根目录实际执行以下唯一正式入口：

```sh
env PYTHONOPTIMIZE=0 UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/odd-cover-unselected-joint-run.py --run-prepared
```

这次调用在全部静审通过及准备记录冻结后由 Root 独占执行，没有提前 native、`ps` 或 version/help 探测。实际 UNKNOWN 不触发升级、proof 检查或重跑。

## 实际停止记录

[实际报告](data/odd-cover-unselected-joint-run.json)、[solver 阶段报告](data/odd-cover-unselected-joint-run.solver.json)和 [Root 执行记录](data/odd-cover-unselected-joint-run.execution.json)共同记录此次唯一调用。工具记录为 `eedeec`，runner 实际退出 `2`，`status=UNKNOWN`、`satisfiability=null`。`attempt_finished=true` 表示本次尝试已结束；`complete=false` 和 `report_complete=false` 表示未取得数学成功。

solver 的停止原因原文是 `BudgetStop('Sampled proof or auxiliary-evidence reserve guard')`。阶段报告记录 proof 为 46711530 字节，已经超过预定 46000000 字节提前阈值，仍小于 48000000 字节接受上限。solver 接收清理信号 `15`，以 `return_code=-15` 被 `wait4` 回收；没有正常退出 10 或 20。保存的十字节 `.model` 只有 `c UNKNOWN` 及换行，不含 SAT/UNSAT 状态或赋值。日志保存 12427 字节，`log_complete=false`、`log_truncated=false`，不能把该日志作为完整结果证据。

本次实际调用数为 solver 一次、DRAT 零次；SAT 回代未执行，未产生正证书。proof 保留为未完成、未验证的现场；冻结的有界 UNKNOWN 规则记录 `sha256=null` 和 `hash_omitted_for_bounded_unknown_attempt=true`，此次转录不读取、补散列或检查该 proof。

| 实际观察 | 保存值 |
| --- | --- |
| solver native CPU / 峰值 RSS | 14.488635 秒 / 460947456 字节 |
| RSS sampler | 55 个，均正常退出并回收；CPU 合计 0.138395 秒 |
| 全部 child | 56 个，全部回收，等待状态未丢失 |
| 写报告并散列后的 parent CPU | 0.205129 秒 |
| 写报告并散列后的合计 CPU | 14.832158999999999 秒 |
| 写报告并散列后的 RSS 保守上界 | 489209856 字节 |
| 写报告并散列后的新增证据量，含 Root 预留 | 46878690 字节 |
| Root 实际执行记录大小 | 7380 字节，小于 128000 字节预留 |
| footer 内部 wall time | 14.567599665999296 秒 |
| 工具实际 wall time | 14.4535625 秒 |

最终 footer 保存 `resource_accounting_complete=true`、`all_children_reaped=true` 和 `within_budget=true`；证据提前停止与最终资源仍在接受上限内并不冲突。CPU/RSS 样本明确不含末尾 footer 的序列化与打印，RSS 是既定进程峰值的保守和，不是额外的终止时观测。两项 wall time 按各自实际记录原样保留，不作换算或一致性推断。

| 冻结记录 | SHA-256 |
| --- | --- |
| [运行前准备副本](odd-cover-unselected-joint-run-preparation.md) | `4a95518eb5bd2b67fa032ea5048f8701f870b68e820e7c8dcb9af7707dacd847` |
| [本次 claim](data/odd-cover-unselected-joint-run.started.json) | `970784db672522191aa3f6ddd5841a390654d4062ba053e5abb75b6a02536f83` |
| [实际报告](data/odd-cover-unselected-joint-run.json) | `df627e2da05a42b191cee9aa76ec12cf09700c1de8de75be580433eba1d2aa1f` |
| [Root 执行记录](data/odd-cover-unselected-joint-run.execution.json) | `f14ada95f3a96ea21ee81cfe511a0449fb94a1deb99acf37f04a4afe8db15c38` |

两条前置模型执行链已核对，最终输入绑定保持不变。原模型仍只取得模型等价性认证，本次有界尝试未决定固定二十一邻块分支能否补全；`odd_cover_383_verified=false`、`fixed_21_branch_nonextendible=false`、`global_nonexistence_claimed=false` 和 `complete_381_block_design_claimed=false` 均保持原样。
