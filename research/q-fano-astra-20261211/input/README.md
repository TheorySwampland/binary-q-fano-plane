# 输入与证据

## 原题

[登记原件](status.toml) 取自 research-task 提交 `04c8d54a0360cb69a1a367f75580c1c4d5343076` 的 `problem/q-fano/status.toml`，与启动时工作树逐字节相同。[Kiermaier，2105.00365v1](https://arxiv.org/abs/2105.00365v1) 为登记文献。

维数均为向量空间维数。点、线、面分别指一、二、三维子空间。共有 $127\cdot126/6=2667$ 条线，每面含七条线，故需 381 面。两两交至多一点的 381 面也就充分。过每点的 63 条线按每面三条分组，故点度为 21。无需任何自同构或特殊点存在的假设。

## 本机

* 本仓 `d67a84e7300e692f10dab7ce3e08039b87d81070` 的 [旧入口](../../binary-q-fano-plane/ENTRY.md)、[摘要](../../binary-q-fano-plane/output/result.md) 与 [索引](../../binary-q-fano-plane/README.md) 明示原题未决。旧稿报告每个正则六维截面至多 16 个焦点，推出全局至多 28 个 α 点。参见两类末端论证的[非张成分支](../../binary-q-fano-plane/work/nonspanning-seventeen-nonbeta-obstruction.md)、[张成分支](../../binary-q-fano-plane/work/spanning-seventeen-affine-obstruction.md) 以及[短码论证的复核](../../binary-q-fano-plane/work/forum-short-bound-and-five-block-review.md)。这里沿用旧稿的纸面复核状态，未在新单元重验全链。
* 旧单元有明确 314 面 packing。[三块规范复核](../../binary-q-fano-plane/work/global-cover-cut-review.md) 涉及一般存在性的无损归约，限时求解无结论。[仿射扩张复核](../../binary-q-fano-plane/work/affine-obstruction-review.md) 只涵盖一个固定截面。383 面奇覆盖、给定骨架的不延拓和满足交数的点集均须另作区分。
* 本仓 `5550c1c6358df79313c970e14257865aad2c4615` 中 [Bound35.lean](https://github.com/TheorySwampland/binary-q-fano-plane--lean/blob/main/research/alpha-point-bound-lean/output/AlphaPointBound/Bound35.lean) 的 `BinaryFano.binary_q_fano_35` 由完整设计公理推出 α 点至多 35 和非 α 点至少 92。[核验日志](https://github.com/TheorySwampland/binary-q-fano-plane--lean/blob/main/research/alpha-point-bound-lean/work/verification/bound35.log) 列出三项标准公理，启动时已静读，未重建。该版 32、28 界各需要截面假设。α 点指过此点的块在商空间给出 Desarguesian 线 spread。上界允许全无 α 点。

## 查重

启动于 2026-12-12 UTC。research-task 的 [task/research-swarm/atlas/STATUS.state.md](https://github.com/ACACIA0047/research-task/blob/main/task/research-swarm/archive/atlas/STATUS.state.md) 登记本题由 `t155` 研究完整存在性。[task/research-swarm/lean/screen/discrete.md](https://github.com/ACACIA0047/research-task/blob/main/task/research-swarm/archive/lean/screen/discrete.md)（当时 SHA-256 为 `81a7a2b77350eb105d808a77473f7dde879183ce0004cea408b259d80d667624`）在下列范围未见精确覆盖。检索有时间和索引限制。

* [OpenAI math](https://github.com/openai/math/blob/231fff3d84657fd4e36282e32c099d048bbe6b68/CONTENTS.md)、[ten-proofs](https://github.com/openai/ten-proofs/blob/94bc0feb6a9ff12c7d31d6de640a725c9d43d2b6/formalization.yaml)、[Anthropic formal-math](https://github.com/anthropics/formal-math/blob/6bb031d7ecd6f25331359cd20e5d4333f389da9b/README.md) 与发布目录。
* [Google DeepMind PaperLib](https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Combinatorics/BlockDesign/SubspaceDesign.lean#L100-L103) 给出设计定义。[普通 Steiner 系统](https://github.com/google-deepmind/formal-conjectures/blob/9c07ad104a66d835e6318480010d5c17f940adec/FormalConjectures/Wikipedia/SteinerSystem.lean) 和 [Hexagon 2611.01247v1](https://hexagonmath.org/pdf/2611.01247v1) 的普通 Fano 对象不满足题面。
* [Kurz，2611.30333v1](https://arxiv.org/abs/2611.30333v1) 报告局部焦点至多 22，张成时至多 19，全局 α 点至多 42。[Codex 与 Zakharov，2611.00173](https://isitsolved.com/journal/2611.00173/the-41-bound-for-alpha-points-is-not-sharp-every-binary) 报告全局 39。[Bound42](https://github.com/the-omega-institute/trureturing/blob/a227424c6c10539c2a6825b32f70aba37ff6f2c2/D5/S3/Geometry/FiniteGeometry/BinaryHyperplaneSections/Bound42.lean#L274-L280) 处理局部非焦点至少 42。关于稿件评语与形式化范围见[本机输入记录](https://github.com/TheorySwampland/binary-q-fano-plane--lean/blob/main/research/alpha-point-bound-lean/input/README.md)。
* [自同构群阶限制](https://arxiv.org/abs/1605.03853) 允许平凡群及阶二群。[333 面构造](https://epub.uni-bayreuth.de/id/eprint/4096/1/fano_paper_333_arxiv.pdf) 和 [MIPLIB cdc7-4-3-2](https://miplib.zib.de/instance_details_cdc7-4-3-2.html) 提供一般 packing 下界与模型。此次以 q-Fano、binary q-analog of the Fano plane、q-Steiner 和常维码参数补检，未定位一般构造或一般排除。
