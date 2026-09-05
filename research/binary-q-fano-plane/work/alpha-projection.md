# 固定 geometric star 的行列式投影

**已确立的部分结果：** 固定下面的二十一块 geometric star，并要求其余块的商投影恰为一个完整非零行列式类别时，不能构成二元 \(q\)-Fano plane。否定证书已由 `drat-trim` 检查，并经独立重建七维线关联的审查。此处预先选择了一个投影族；没有排除所有含 alpha 点的设计，也没有排除一般设计。

## 商空间模型

写 \(V=Q\oplus P\)，其中 \(P=\langle e\rangle_2\)，\(Q=\mathbb F_4^3\)，\(\omega^2=\omega+1\)。固定过 \(P\) 的块为

\[
\{P\oplus s:s\in\mathcal S\},\qquad
\mathcal S=\{\mathbb F_4v:v\in Q\setminus\{0\}\}.
\]

这二十一块覆盖全部含 \(P\) 的线，以及投影为 spread 线的其余线，共 \(147\) 条。任一其他块唯一是某个三维二元空间 \(U\le Q\) 上的线性函数图像 \(B(U,f)\)。它不能投影到含 spread 线的空间，否则会与固定块共线。同一 \(U\) 的两个不同图像也会共线，因为函数差的核二维。

给 \(Q\) 固定一个 \(\mathbb F_4\) 体积形式，定义 \(\delta(U)\) 为任意二元基的行列式。二元换基矩阵的行列式恒为一，所以定义良好。空间 \(U\) 不含 spread 线当且仅当 \(\delta(U)\ne0\)：反方向中，零行列式使 \(U\) 落在一个二维 \(\mathbb F_4\) 空间内，其五条 spread 线不足以分别容纳 \(U\) 的七个非零点。

三类非零行列式各有 \(360\) 个空间，零行列式类有 \(315\) 个。固定非 spread 线 \(L=\langle u,v\rangle_2\)，方程 \(\det(u,v,w)=1\) 有 \(16\) 个解。每个商陪集 \(w+L\) 有四个向量定义同一三维空间，故恰有四个行列式一的空间包含 \(L\)。

## 完整单类的提升

取全部 \(360\) 个 \(\delta(U)=1\) 的空间作为投影。对每个 \(U\) 选一个 \(f_U\in U^*\)，共有八种选择。剩余 \(2520\) 条七维线由 \(630\) 条非 spread 商线的四种函数图像给出。因此完整设计恰等价于

\[
\{f_U|_L:U\supseteq L,\ \delta(U)=1\}=L^*
\quad\text{对每条非 spread 线 }L.
\]

这里集合必须四项互异。任取 \(U_0\) 有 \(Q=U_0\oplus\omega U_0\)，而 \(\delta(\omega U_0)=1\)。两个选定的函数可唯一延拓为 \(h\in Q^*\)；剪切 \((q,t)\mapsto(q,t+h(q))\) 使这两个函数都为零，保持 star 及全部投影。这给出两条无损规范化约束，不要求设计有自同构。

## 有限证据

程序 [`alpha_projection.py`](alpha_projection.py) 使用 \(2880\) 个提升选择变量。约束是 \(360\) 个投影各选一次，以及 \(2520\) 条剩余线各覆盖一次；每个单元均含八个变量。用一个正子句与二十八个否定二元子句表达八选一，再加入两条规范化约束，共 \(83522\) 条子句。

| 项目 | 实际记录 |
| --- | --- |
| 商空间三维子空间数 | \(1395\) |
| 行列式 \(0,1,\omega,\omega^2\) 的数量 | \(315,360,360,360\) |
| 每条非 spread 线在固定类别中的重数 | \(4\) |
| 仅取模二限制时的变量、方程、秩 | \(1080,1260,810\) |
| CNF 变量与子句数 | \(2880,83522\) |
| CaDiCaL 求解 | 约 \(0.72\) 秒，UNSAT |
| `drat-trim` 首次验证 | 约 \(0.45\) 秒，`s VERIFIED` |
| DRAT 原始与压缩字节数 | \(1353759,511395\) |

独立审查用不同有限域乘法和向量集合枚举，逐项核对所有三维空间及其行列式；再把候选图像真正展开到七维，按七维线重新生成关联，重建的 CNF 与保存文件按子句多重集完全一致。审查也重新检查 DRAT。详细推导、审查范围与 SHA-256 见 [`alpha-projection-review.md`](alpha-projection-review.md)。保存的结果为 [`data/alpha-projection-det1.json`](data/alpha-projection-det1.json)，CNF、压缩 DRAT 及原始求解与检查日志在同目录。

从单元根目录复核有限计数：

```sh
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python work/alpha_projection.py
```

默认命令只输出有限检查结果，不覆盖已保存的求解记录。将保存证书解压到临时路径并检查：

```sh
gzip -dc work/data/alpha-projection-det1.drat.gz > /private/tmp/binary-q-fano-alpha-det1-check.drat
drat-trim work/data/alpha-projection-det1.cnf /private/tmp/binary-q-fano-alpha-det1-check.drat
```

重新生成公式并在独立输出目录求解：

```sh
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python work/alpha_projection.py --solve-seconds 30 --output /private/tmp/binary-q-fano-alpha-replay
```

## 范围与接续

取任意行列式为 \(a\in\mathbb F_4^*\) 的坐标变换，便将行列式一的完整类别映到类别 \(a\)，保持固定 spread。因此另外两个完整类别也被排除。

一般固定 star 的设计可以从全部 \(1080\) 个非零行列式空间中混合选取 \(360\) 个，使每条非 spread 商线出现四次，再寻求相容的函数提升。当前证书没有覆盖这样的混合选集。自然的下一步是研究混合投影的交换结构，并求解允许全部候选图像的精确覆盖；即使这条分支全部排除，仍须研究没有 alpha 点的设计。

后续确实找到了混合投影：沿一个 \(\mathbb F_4\) 超平面进行一百二十换一百二十的交换，得到行列式数量为 \(240+120\) 的合法四重覆盖。它的提升也有已检查的否定证书，详见 [混合行列式投影](projection-mix.md)。所以四重覆盖方程本身不能迫使单一行列式类别。

## 允许全部商投影的搜索

[`alpha_star_search.py`](alpha_star_search.py) 进一步允许全部 \(1080\) 个 scattered 商空间及其八种图像，共 \(8640\) 个候选块。程序直接在七维展开它们的线，得到 \(2520\) 个覆盖单元，每单元有 \(24\) 个候选；加上固定 star，恰覆盖全部 \(2667\) 条线。相同商投影的不同图像至多选一个。覆盖单元使用 [仿射搜索实现](affine_search.py) 的网格 exactly-one 编码，最终共 \(33840\) 个变量、\(204121\) 条子句。

规范化只固定一个图块：\(\mathrm{GL}(3,4)\) 对 scattered 三维空间传递，并保持 spread；随后二元剪切消去该块的函数。因此固定首候选是无损的。候选完备性、规范化和同投影排斥经过另一条研究路线及其独立审查任务核对。这仍然只固定了上述明确 geometric star，不覆盖没有该 star 的设计。

一次六十秒搜索返回 UNKNOWN，峰值合并 RSS 为 \(280494080\) 字节，没有得到构造或否定证书；结果见 [alpha-star-full-60.result.json](data/alpha-star-full-60.result.json)。为限制没有结论的证明轨迹体积，本次未写 DRAT。如果未来得到 SAT，代码将恢复全部块并调用完整七维验证器；没有证书的 UNSAT 则仍需要另行认证。

从仓库根目录用尚不存在的新输出前缀复现：

```sh
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python research/binary-q-fano-plane/work/alpha_star_search.py --seconds 60 --output /private/tmp/alpha-star-fresh
```
