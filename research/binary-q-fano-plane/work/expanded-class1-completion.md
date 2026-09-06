# 新类一的完整原行 CNF

**Root 已唯一完成完整原行编码：1821 个变量、1848 条 ALO、41139 条逐对 AMO，共 42987 条子句，实际逐字读回全部通过。** [编码结果](data/expanded-class1-completion.json)及其[实际执行记录](data/expanded-class1-completion.execution.json)显示完整退出码零，最终 `complete`、`within_budget` 均为真；写报告并取散列后的绝对进程 CPU 为 0.101925 秒，峰值 RSS 为 42,041,344 字节。尚未执行 SAT 或 DRAT，新类一的可补全性仍未决定。

[执行前说明](expanded-class1-completion-preparation.md)已按原字节保留，SHA-256 为 `c7974cdc8c9cb93384978d7f00f752a0be6d379d8d5b3444a0357cf20a2a7525`。[编码源码](expanded-class1-completion.py)保持冻结，已经绑定独立检查器的源码、PASS 报告、启动声明与实际成功退出记录；九项输入均在编码结束时再次确认原散列。

本批只处理完整七变体编号为 $(32,39,34,38,36,37,35)$ 的认证类一。其[原始几何](data/odd-cover-unselected-expanded-residual.class1.geometry.json)由[双种子生产程序](odd-cover-unselected-expanded-residual.py)实际生成，保存 1821 个合法原始块变量及 1848 条原始残余覆盖行。几何文件 SHA-256 为 `4ae9016b40805e9d5d5d1cb28d233c47ef4eb9bc654662bca6ec50a3da34dcf7`。完整原几何已经[独立回代](data/odd-cover-unselected-expanded-residual-result-review.json)及其[实际成功执行记录](data/odd-cover-unselected-expanded-residual-result-review.execution.json)确认，不能只用生产文件内部的 `complete` 字段代替。

## 绑定边界

编码源码绑定九项直接输入：类一几何；其生产源码、启动声明、汇总结果与实际执行记录；独立完整几何回代源码、启动声明、结果与实际执行记录。既有生产链必须满足实际唯一退出码零、写后完整与资源标志通过，并明确绑定类一代表、几何散列与维数。

独立回代文件前缀为 `data/odd-cover-unselected-expanded-residual-result-review`。Root 的唯一实际执行完整退出码为零，最终 `complete`、`audit_complete`、`within_budget` 均为真，`verdict` 为 `PASS`；写报告并取散列后的绝对进程 CPU 为 0.263369 秒，峰值 RSS 为 47,415,296 字节。两份保存目录共 15360 个候选和 3696 条残余行通过回代；类一的 1821 个变量、1848 条原行及全部七线关联均通过，其可补全性仍明确未知。

回代绑定散列为：

* 源码：`3b9c7749eb18cbbbaa7272b8bebacc3d8eba8b1e99f1b9606ec9e481559eec4e`。
* 启动声明：`e7dc82e2bfca6b1fb483b52ea250389413ad7f3b67efd256e84ceec47f474e5a`。
* PASS 报告：`f3831068123d75ca9d92cc853dd943c30f992698ca2fd5e64bb373ca3eb9b2e7`。
* 实际执行记录：`3da8a59218d6b4a8adab6f4e764926954d170bdf427d6b7e4a98ddc4998057ad`。

编码源码同时核对回代覆盖完整类一原几何、源与启动声明、类一几何输入散列，以及实际执行记录中的源码／声明／结果散列、退出码与写后预算。回代报告还确认了类二的固定三行矛盾；这个总体排除标志不适用于类一，本批不为类二生成 CNF，也不读取其几何内容。

## 原行编码

每个原变量 $x_v$ 对应几何文件中同编号的一个原始三维块，编号仍为 $1,\ldots,1821$。对于原残余行 $\ell$ 的变量列表 $R_\ell$，仅写出

\[
\bigvee_{v\in R_\ell}x_v
\]

及所有不同变量对的子句

\[
\neg x_u\lor\neg x_v,
\qquad u,v\in R_\ell,\quad u<v.
\]

第一条是至少一个条件，逐对负子句是至多一个条件。它们合起来与该原行恰被一个新增块覆盖严格等价。全部 1848 条原行均保留，无轨道合并、对称性假设、辅助变量、额外支点条件或附加基数约束。即使不同原行产生相同负子句，也按原行顺序保留，不做去重或化简。

源码先比较几何文件的行列表与全部原变量七条线列表的精确转置，核对编号、互异性、每个变量的七条原始关联、12747 次总关联以及保存的行度分布。该步是已认证关联的格式与转录核对，不重新展开七维几何或枚举候选。已存候选目录的几何正确性与完整性由前置独立回代负责。

任何满足赋值自动选中 $1848/7=264$ 个新增块；加上固定 119 块得到该模型目标的 383 块奇覆盖。此数是原行计数的推论，没有作为附加子句。编码只针对这个固定种子的完整残余模型，不等同于构造或排除整个二元 $q$-Fano plane。

## 子句计数与读回

实际 ALO 数为 1848、逐对 AMO 数为 41139，总数为 42987，与执行前预计值一致。程序根据读取的原行独立计算

\[
m_{\mathrm{ALO}}=|\mathcal R|,
\qquad
m_{\mathrm{AMO}}=\sum_{\ell\in\mathcal R}\binom{|R_\ell|}{2},
\qquad
m=m_{\mathrm{ALO}}+m_{\mathrm{AMO}},
\]

并把实际 $m$ 写入 DIMACS 头部；写出时另计两类实际子句数。报告中的 `anticipated_clause_counts_match=true` 表示实际值与预计值相同，认证依据仍是实际计数与完整读回。

每组原行子句前保存原始 `residual_line_id` 注释。写出采用变量对组合迭代；随后从实际 CNF 文件读回，使用下标双循环逐字核对每条 ALO、每个 AMO、原行顺序、变量符号、终止零、头部总数及文件末尾。实际 `cnf_readback_complete=true`，读回子句数为 42987；原关联转置也完整通过。整个编码没有调用 SAT、DRAT 或研究模块。

## 唯一输出与资源

全部新输出采用 `data/expanded-class1-completion` 前缀：

* [启动声明](data/expanded-class1-completion.started.json)保存唯一尝试与冻结输入。
* [CNF](data/expanded-class1-completion.cnf)保存完整原行的直接编码，共 630568 字节。
* [结果报告](data/expanded-class1-completion.json)保存实际计数、逐字读回、散列、阶段与资源结果。
* [实际执行记录](data/expanded-class1-completion.execution.json)由 Root 在成功返回后另行保存，绑定真实退出码与最终标准输出。

编码程序仅创建前三件输出，全部排他创建；发现其中任一件已经存在便拒绝开始。中止后保留启动声明、部分 CNF 或已写报告，不能覆写或自动重试。旧模型、旧驱动及旧源码均保持冻结。

唯一编码共用 1 CPU 秒与 150,000,000 字节 RSS。绝对进程 CPU 软守卫为 0.68 秒，RSS 采样守卫为 130,000,000 字节；本机原生 CPU 硬上限为一秒。解释器启动、导入、输入、原关联转置、写 CNF、逐字读回、末尾绑定散列与报告写出均计入最终绝对 CPU 值；不在各阶段重置。RSS 是进程峰值采样，不是操作系统硬内存限制。

预留约 0.32 CPU 秒用于小型报告与收尾。实际报告写前 CPU 为 0.101579 秒，写报告并取散列后为 0.101925 秒，两次 RSS 均为 42,041,344 字节。验收同时取得实际退出码零、最终标准输出 `complete=true` 和 `within_budget=true`，以及对应 CNF 与报告散列；只看报告内部完成标志不够。最后资源采样排除末尾标准输出自身的序列化及打印。

Root 已唯一执行以下命令，**不得重跑**：

```sh
env PYTHONOPTIMIZE=0 UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/expanded-class1-completion.py --encode
```

实际冻结产物的 SHA-256 为：

* 源码：`33ebbd2e77d47fb1ca324386d54352fa8d1bd72adcff7d42847b4f5e93255241`。
* 启动声明：`4798a2531a371a30d44d133fc9f9b1c02249ce0e286c3fa2410246d15f6fa15e`。
* CNF：`a3178ad828ace2507833145725885f63b6fa27bf3098eeeb23855552d77d3f24`。
* 结果报告：`1d04778482c9a0c08d5ea2ee3740d8da93b3fb34664cc9756ed2b7c2c67ea47c`。
* 实际执行记录：`55f6488f21f09e5e4a5e56ff43801a418b4d0fdd63a7c99efe0ee4d99081e3e1`。

本批没有重建候选，也没有运行 SAT、DRAT 或传播搜索。编码完成只证明生成了固定类一完整原行问题的等价 CNF，可满足性继续未决。后续唯一求解驱动另行准备，使用新前缀，不重跑本编码源码。

现有独立审者 **extension_algebra_audit** 已全文静审源码与执行前说明，原行编码等价、七线转置、逐字读回、前置记录字段、唯一尝试及资源守卫均为 PASS，真实前置绑定的最后 delta 也已通过。Root 再次全文终审通过后完成上述唯一编码。同一现有审者已独立静读实际报告、执行记录和本稿，确认计数、资源、范围与结果转录全部 PASS；事后审查未重跑编码或其他研究程序，也未计算哈希。
