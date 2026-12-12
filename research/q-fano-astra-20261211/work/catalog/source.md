# Spread 目录说明

[Topalova 的页面](https://www.moi.math.bas.bg/~svetlana/)提供 [PG(5,2) 线 spread 目录](https://www.moi.math.bas.bg/~svetlana/resPG52allLineSpreads.zip)。2026-12-12 UTC 取得的压缩包 SHA-256 为 `41913ec9ad4a7c1080f0132a5b2fe4a153609472a9cbc0f79e56b6184fa84585`。对应[分类论文](https://www.moi.math.bas.bg/~svetlana/PubSprPG52rev.pdf)表 4、5 给出 131044 个等价类和相关仿射设计的秩。

[读入脚本](catalog.py)以包头 63 行的补向量作点编码，取六个独立列，并逐项检查每个 spread 的 21 条线确实分别有三点和为零及全体点无重无漏。按外积张成维数 $15-k$ 和消去空间内秩六型数 $s$，本次所得分布如下。相关仿射设计的秩也对每个条目检查为 $22-k$。

| $k$ | $s$ 与类数 |
| ---: | --- |
| 0 | 0 对应 124703 |
| 1 | 0 对应 4975，1 对应 1126 |
| 2 | 0 对应 155，1 对应 12，2 对应 21，3 对应 4 |
| 3 | 0 对应 28，4 对应 1 |
| 4 | 0 对应 14 |
| 5 | 0 对应 3 |
| 6 | 0 对应 2 |

原始目录仅在本机使用。复现时将指定压缩包存到本目录下 `local/spread.zip`，运行 `nice -n 15 uv run --no-project python -B catalog.py`。这项探索指向了辛线 spread 的限制。[外积秩界](../pair/pair.md)所需的交替型组合另行遍历，无需此目录的完备性。[七方向零和排除](../signature/zero.md)使用全部目录，依赖已发表分类的完备性。
