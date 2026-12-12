# 续接入口

这里的材料独立于正式项目。任何一篇都没有作为 Lean 前提导入。[构建记录](../work/STATE.md)与[正式定理](../output/)给出已验收的范围。

* [CapSection17.lean](CapSection17.lean) 探索只假定所选焦点是 cap 时的 17 界。依赖已编译的 [CapSectionPair](../output/AlphaPointBound/CapSectionPair.lean)。首次试编遇到两处多余的 `decide`，已编辑，修改后尚未正式重编。已核验的 [18 界](../output/AlphaPointBound/CapSection.lean) 足以用于 32 点证明。设计的 [16 界](../output/AlphaPointBound/CapSection16.lean) 还用到每个块至多三个所选点。
* [非张成的 21 点](NonSpanning21.md) 使用三个截面都来自同一个设计的条件。它只是一份未形式化的数学推导。原稿选集和版本在 [input](../input/README.md)。
* [张成的 21 点](Spanning21.md) 给出尚未形式化的五维空间交数、三点块及最大截面限制。该分支仍未排除。
* `scratch/` 是本机忽略的临时编译和调试区。独立恢复正式项目不依赖该目录。正式项目所需版本、许可与命令见 [output](../output/README.md)。
