# 二元 q-Fano plane 研究

任务与权限以 [ENTRY.md](ENTRY.md) 为准。当前状态是**部分进展，存在性尚未解决**；没有得到 381-block 构造，也没有排除全部候选。

## 当前结果

若 \(S_2(2,3,7)\) 存在，则每个六维超平面至少含 **47 个 non-alpha 点**，全空间至少含 **99 个**，即 alpha 点至多 **28 个**。局部结论是：**任意正则四十五块六维截面的焦点至多 16 个**，不要求焦点预先张成。旧的非张成十七点排除与张成十八点排除先给统一十七点界；新的 [四星边界](work/spanning-seventeen-four-star-boundary.md) 将十七焦点压为两个入口，再由 [已选中心排除](work/spanning-seventeen-selected-centre-obstruction.md) 和 [仿射四星排除](work/spanning-seventeen-affine-obstruction.md) 全部关闭。全局二十八点界现可由 [独立短码证明](work/forum-short-bound-and-five-block-review.md#一般点集的短上界) 直接推出，无须使用十一点截面定理。全部推导没有假定四维全焦点空间或候选对称性，不主张文献新颖性。

当前点集条件也有精确界：七维二元空间中，每个超平面至多含十六点的互异非零点集，**最多有二十八点，且可达到**。明确集合 \(S=\{(1,x,y):x,y\in\mathbb F_2^3,\ x\cdot y=1\}\) 的超平面交数为零、十二或十六；其评价码是 projective \([28,7,12]\)，非零重量谱为 \(12^{63}16^{63}28^1\)，指数表示码字数。删去任一点还得到 projective \([27,7,11]\) 码。它们只是点集与码，不是设计或焦点配置；十六焦点截面与二十八 alpha 点设计是否可实现仍未判定，见 [二十八点锐界与分布](work/alpha-sixteen-bound.md)。

达到该点集界不强迫空超平面，也不强迫评价码为偶码。[迹函数短化构造](work/alpha-twenty-eight-no-empty-hyperplane.md) 给出 projective \([28,7,12]\) 双偶码，非零重量谱为 \(12^{66}16^{55}20^6\)，超平面交数均为八、十二或十六。[七坐标构造](work/alpha-twenty-eight-odd-code.md) 另给非偶的 projective \([28,7,12]\) 码，谱为 \(12^{28}13^{56}16^{35}21^8\)，超平面交数为七、十二、十五或十六。两者都没有全一码字，但它们仍只是一般点集反例，没有实现为真实 alpha 集。

[二十七长码与内部共同点](work/twenty-seven-code-and-internal-point.md) 证明：任意二元线性 \([27,7,d\ge12]\) 码都由重量十二字张成、自正交、双偶且没有重量二十四字；额外要求 projective 时，重量谱唯一为 **\(1+82z^{12}+39z^{16}+6z^{20}\)**，二十七列中恰有五条三列线。明确 wheel 构造实现这个码，加入新点 \(p\) 后得到二十八点例，满足全部超平面交数至多十六，且全体五维十点截面的共同交为 \(\langle p\rangle\)、**\(p\in X\)**。唯一谱不等于码的等价分类；该例也没有实际 alpha、beta 或块配置。

[十六长最小字计数](work/sixteen-point-minimum-word-count.md) 另证明：任意 projective 二元 \([16,6,d\ge6]\) 码至少有 **六个重量六字**，且可恰有六个；不要求原码为偶码或含全一码字。等价地，六维空间中的十六个互异非零点，若每个五维超平面至多含十点，就至少有六个五维超平面恰含十点。达到下界的十六列构造仍只是一般点集与码。

新的 [短上界证明](work/forum-short-bound-and-five-block-review.md#一般点集的短上界) 直接排除任意二元线性 \([29,7,d\ge13]\) 码：奇偶延长、最小字残余与重量首矩最终产生 \([8,5,d\ge3]\)，其半径一球需要 \(288>256\) 个向量。因此每个超平面至多十六点的点集至多有二十八点；数值与原锐界相同，统一十六焦点界仍是设计推论的局部输入。

旧上界路线使用的一般定理继续有效：二十九点集若每个超平面至多含十七点，必有五维空间恰含其中十一点；其 [最小字 circuit 归约](work/alpha-twenty-nine-minimum-circuit.md) 的两种支撑形态已由 [二十五支撑排除](work/alpha-twenty-nine-twenty-five-obstruction.md) 与 [二十六支撑排除](work/alpha-twenty-nine-eleven-section.md) 关闭。若超平面界加强为十六，取任意二十九点子集及该五维空间，三个包含超平面的交数便同时满足 \(51=29+2\cdot11\le3\cdot16=48\)，矛盾。十一点截面定理仍用于其他覆盖结论；旧的 [二十九点锐界实例](work/alpha-seventeen-bound.md#点集条件的二十九点锐界) 仍适用于超平面至多十七点的较弱点集条件。

十七焦点的历史反设先给唯一非退化相容交替型，全部非各向同性块的根均为焦点，其块数 \(b\) 为偶数且 \(b\le26\)，各向同性块数 \(a\ge19\)。原三十块至二十六块的 [逐步排除](work/spanning-seventeen-twenty-eight-obstruction.md) 与 [根结论](work/spanning-seventeen-focal-radical.md) 均按历史保留。新的四星边界进一步迫完整各向同性星恰有四个，其余十三焦点的非各向同性块度均为二，且 \(a=19,b=26\)；只剩已选中心且四星含线、未选中心且四星仿射两支。前者由十三个普通焦点至多分配到 \(4+6+1=11\) 个位置排除；后者先强迫第七条线的特定拥有者实际存在，再得到奇异外点关联至少七十一次、至多五十八次的矛盾。至此十七焦点全部排除，十六焦点的可实现性仍未解决。

根向量和引理适用于任意正则四十五块六维配置和任意交替型：全部非各向同性块的非零根向量按实际块重数相加为零。型与焦点相容时，根不是焦点的那些块也满足同一约束。进一步要求相容型非退化时，这些块与各自正交补的**整数逐点关联完全相同**；其块数 \(z\ne1,3\)，且 \(z=2\) 时两个实际块互为正交补，见 [非焦点根块的对偶平衡](work/nonfocal-radical-dual-balance.md)。这不推出整个实际块集对偶封闭，也不把 \(z\) 当作互异根点数。一个 [四块局部见证](work/nonfocal-radical-four-block-witness.md) 在二十六个不同点上有二十八次关联，满足该平衡但原四块中没有互补对；它只是部分 packing，没有实现为完整截面的 \(z=4\)。这些通用约束继续有效，十七焦点反设下的 \(z=0\) 则属于已经完成的排除链。

[五块对偶平衡反例](work/five-block-dual-balance-example.md) 进一步给出辛六维空间中五个有明确基的 NI 三维子空间：两两交维至多一、没有互补块对，却在每个非零点满足原空间与正交补的覆盖重数相等。完整基、正交补、根、十对交空间及逐点平衡均已手证，所以一般五块 packing 不能仅凭这些条件被排除。[论坛证人的纯手复核](work/forum-short-bound-and-five-block-review.md#与已有五块例子的显式等价) 给出它与旧例的明确辛等价，并证明对全部六十四个相容二次型都有 \(\sum_iq(r_i)=1\) 于 \(\mathbb F_2\)，全部实权平衡向量恰为 \(\mathbb R(1,1,1,1,1)\)。这是同一个五块构造的补充性质；该例没有附加真实 \(M=28\) 的 alpha 点与共同块条件，也没有扩成正则四十五块截面或完整设计。

非张成十七焦点的两个五维分支先前已经全部排除。beta 入口的完整缺点对数归约为 0、2、3、4，随后 [四对](work/nonspanning-seventeen-four-pair-obstruction.md)、[三对](work/nonspanning-seventeen-three-pair-obstruction.md)、[二对](work/nonspanning-seventeen-two-pair-obstruction.md) 及 [零对](work/nonspanning-seventeen-zero-pair-obstruction.md) 逐一被排除。非 beta 的 [四坏 lift 入口](work/nonspanning-seventeen-boundary.md) 则被 [共同两点投影域与八圈焦点路径](work/nonspanning-seventeen-nonbeta-obstruction.md) 排除：特殊焦点强迫的两个实际外块在共同域上互补，四坏 lift 预算保留的路径却使同一处的部分图相同。这些历史结果给出非张成十六点界，并为现在的统一十六点界提供输入。

二对的历史归约先由 [外星饱和矛盾](work/nonspanning-seventeen-two-pair-boundary.md) 迫三个无缺点方向组成各向同性线、实际非各向同性外块至少五个，再由 [零线与截线容量](work/nonspanning-seventeen-two-pair-zero-line.md) 迫零线不属于内部 spread，并得到六个非各向同性外块的必要重数形态。最终 [实际拼接矛盾](work/nonspanning-seventeen-two-pair-obstruction.md) 只需四满线星与六条剩余商线的环：两个完整缺点对无法遮住所有环边，三个焦点投影的共同点使部分外点图同时相同与互补。后一步不依赖六块重数，也没有把必要形态当成实际构造。

对恰有十六焦点且不张成的截面，[新的边界归约](work/nonspanning-sixteen-boundary.md) 重新检查了十五缺点的预算。其张成空间仍为五维，限制交替型秩四；beta 入口的内部商 spread 全各向同性且必有非各向同性外截线，完整缺点对数只能为 **0、1、2、3、4**。非 beta 入口中四个各向同性内部块共根，第五块的根 \(p\) 与四个特殊私有点 \(q_i\) 恰缺一个焦点，八圈外方向的十六个 lifts 中恰有四个非焦点。缺 \(p\) 时四个 \(q_i\) 的完整焦点协向量之和必须等于以张成空间为核的非零协向量；缺一个 \(q_i\) 时两个可用二边组各恰有两个坏 lifts，另两组没有坏 lift。这些是必要条件，未排除全部非张成十六点，也不处理张成十六点。

由 [alpha 分布恒等式](work/alpha-focal-distribution.md) 与统一十六点界，beta flat 总数至多 **676**，至少 **1991** 个五维空间为 non-beta。整数总数先给上界 677；超平面法向的向量和恒等式排除只有一个焦点亏量的取等情形，得到 676。若 alpha 集不张成整个七维空间，其大小至多十六。记 alpha 总数为 \(M\)，中心为 non-alpha 点的 beta 数为 \(B_{\mathrm{na}}=B-21M\le676-21M\)。若 \(M=28\)，则 \(588\le B\le676\)、\(0\le B_{\mathrm{na}}\le88\)，至少 **11 个 non-alpha 点在每个包含它的六维截面中都不是焦点**；这不是矛盾，也未假定每个 non-alpha 点都曾成为焦点，见 [新的分布证明](work/alpha-sixteen-bound.md#二十八-alpha-点的必要分布)。

新的 [二十八点截面边界](work/alpha-twenty-eight-boundary.md) 从二十八个互异非零点和每个超平面至多十六点重新推导：任意不张成所在空间的交集至多四点，至少 **126 个**超平面的交集张成；三、四、五维空间分别至多含五、七、十点。上述最小字计数将每个十六点超平面内的五维十点截面数加强为 **至少六个**。记十六点超平面总数为 \(h\)、五维十点截面总数为 \(N\)，[饱和截面计数](work/alpha-twenty-eight-nonbeta-ten-section.md) 先给 \(h\ge14\)、\(N\ge2h\ge28\)；[十四超平面排除](work/alpha-twenty-eight-fourteen-hyperplane-exclusion.md) 得到中间界十五／三十；[小法向集合排除](work/alpha-twenty-eight-small-normal-exclusion.md) 再排除十五至十九，得到二十／四十。[最小法向秩证明](work/alpha-twenty-eight-normal-rank.md) 现证明全部饱和法向至少张成六维，并排除二十、二十一，给出当前 **\(h\ge22\)、\(N\ge2h\ge44\)**。每个五维十点截面的三个包含超平面都饱和于十六点；这些结论只需一般二十八点集条件，没有判定二十二或四十四能否达到。

在真实 \(M=28\) 设计中，饱和超平面的全部焦点正是其十六个 alpha 点，相容交替型唯一且非退化。non-alpha 中心的 beta 空间至多含八个 alpha 点，取等时上方 alpha 交数为 \((14,15,15)\)。任一五维空间含至少五个 alpha 点时，上方三个局部交替型的限制之和为零；含至少八个时，三个限制型及其两两差都秩四，三个根全同或线性无关。下面的十点结论进一步关闭其独立根分支；这些必要条件仍未排除 \(M=28\)。

对每个五维十 alpha 点截面 \(W\)，[共同 spread 证明](work/alpha-twenty-eight-common-spread.md) 重新用真实内部块计数排除独立根，故三限制型必有共同根点 \(r\)。四维商空间有五条共同各向同性线。\(W\) 为 beta 当且仅当 \(r\) 是 alpha 点，此时五个共同原像全部是实际块，\(r\) 在上方三个截面中都是完整各向同性星点，五组非根 alpha 占数各至多四、总和九。non-beta 情形的旧归约给出 \(k=2,3,4\)；[二共同原像排除](work/alpha-twenty-eight-two-block-exclusion.md) 现关闭整个二原像分支，所以当前只余 **\(k=3,4\)**。两支分别恰有三、四个内部块过 \(r\)，并使每个上方截面的非焦点根块数 \(z_i\) 至少为四、二。十七焦点专属的 \(z_i=0\) 不能用于这些十六焦点截面。

真实 \(M=28\) 的每个十六 alpha 点超平面中，完整各向同性星点至多五个，不同 beta 十点截面的中心注入这些星点。因此其中 beta 十点截面至多五个，结合总数至少六个，**每个饱和超平面必含一个 non-beta 十点截面**，见 [非 beta 十点截面定理](work/alpha-twenty-eight-nonbeta-ten-section.md)。每个这样的截面属于三个饱和超平面，结合当前 \(h\ge22\)，其全局数 \(N_{\mathrm{nb}}\ge\lceil h/3\rceil\ge8\)，即至少 **八个**，见 [加强的数量界](work/alpha-twenty-eight-normal-rank.md#数量界与实际设计范围)。这些必须出现的截面只余三、四共同原像分支，两支仍未排除。

[五焦点各向同性块定理](work/five-focal-isotropic-block.md) 明确另要求十六焦点张成截面、每个五维空间至多含十焦点、每个三维空间至多含五焦点；这些前提适用于真实 \(M=28\) 的饱和截面。包含单个实际五焦点各向同性块的七个五维空间，焦点交数恰为一个八、六个十；七个非零商纤维的焦点占数为三个一、四个二。其内部没有非各向同性块度四的焦点，整个截面这类焦点数 \(\tau\le2\)。若两个这样的实际块交于非焦点 \(r\)，原稿另给 **\(\tau=0\)** 及十六焦点的向量和属于 \(\{0,r\}\)；这个双块结论在真实 \(M=28\) 中现保留为已排分支的中间步骤。

[五焦点 Lagrangian 唯一性与二原像排除](work/alpha-twenty-eight-two-block-exclusion.md) 进一步使用真实十点 beta 空间的完整各向同性星桥。固定一个实际饱和截面，任意含五个 alpha 点的 Lagrangian 三维空间 \(R\)，其五个焦点中至少四个都是完整星点。若全部完整星点集为 \(F\)，两两正交性遂迫 **\(R=\langle F\rangle\)、\(F\subseteq X\cap R\)、\(4\le|F|\le5\)**，因此这样的 \(R\) 至多一个，且不要求它是实际块。二共同原像分支却要求两个不同的实际共同块各含五个 alpha 点，故整个 \(k=2\) 被排除；这个证明不依赖五个非焦点根块的排除。

在现余 \(k=3,4\) 中，若有一个四 alpha 点实际共同块 \(R\)，[四点共同块耦合](work/alpha-twenty-eight-four-point-block-coupling.md) 定义 \(\delta_{i,y}=10-|T_i\cap y^{\perp_i}|\)。每个截面的七个亏额总和为六、共同根亏额为零；每个 \(p\in X\cap R\) 的五个过块 beta 空间另给出 **\(\delta_{1,p}+\delta_{2,p}+\delta_{3,p}\le6\)**。若某一亏额为六，\(p\) 在另外两个截面中均为完整星点。每个截面内，位于所有四点共同块之并中的这类极端焦点至多一个，所以其中 NI 块度四的焦点也至多一个；这不是整个截面的 \(\tau\le1\) 界。

若某个截面中 \(R\) 的四个焦点全部零亏额，它们便恰为该截面的全部完整星点，\(f_i=4\)。存在其他四点共同块时，那些块必须进入奇亏额支，其焦点亏额全为正，且截面向量和 \(\sigma_i\in R\setminus\{0,r\}\)。形式轮廓还允许四个焦点标签各亏一、一个非焦点亏二，其余两点亏零，给出两个一与五个二的外部纤维占数；它只通过 Fano 亏额与纤维方程，没有构造实际焦点、packing 或设计。因此三、四共同原像分支仍未排除。

以下保留已整体排除的 non-beta、\(k=2\) 历史分支。[二共同块对偶平衡](work/alpha-twenty-eight-two-block-balance.md) 证明两个额外过根内部块的三截面非各向同性数，重排后恰为 **\((2,1,1)\)**。其初始非焦点根块数下界 \((4,5,5)\) 后由 [五块实际排除](work/alpha-twenty-eight-five-radical-exclusion.md) 加强为 **\((z_1,z_2,z_3)\ge(4,6,6)\)**。第一截面若 \(z_1=4\)，这四个实际块必须组成两对互为正交补的块。结合三处 \(\tau_i=0\) 及完整星点数 \(f_i\le5\)，当时还得到各向同性块数至多 **\((19,17,17)\)**、非各向同性块数至少 **\((26,28,28)\)**。该反设下全局 alpha 向量和 \(\sigma_X\) 属于 \(\{0,r\}\)，非零时固定二共同块截面的根；此固定根结论不约束当前三、四共同原像分支。

在同一历史 \(k=2\) 反设内，固定一个上方截面 \(H\)，要求两个额外过根内部块恰有一个为 NI，并反设非焦点根块数 \(z=5\)。上游 [五根块边界](work/alpha-twenty-eight-five-radical-boundary.md) 先证明：唯一外部过根块 \(B\) 与唯一避根内部块 \(D\) 的正交补，其外部四点集恰交两点，\(B\cap D^\perp\) 是经过 \(r\) 的非退化二维空间；两根 \(b,d\) 还满足 \(B\cap D=\langle b\rangle\)、\(B^\perp\cap D^\perp=\langle d\rangle\)。该稿只排零交子情形，所有正交补都在指定 \(H\) 内取得。

后续 [五根块排除](work/alpha-twenty-eight-five-radical-exclusion.md) 关闭了这个指定截面的整个 \(z=5\) 反设。逐点平衡的十二点差额及平方关联计数，迫余下两块分割六个独立向量，各占三个。其中两个非焦点不在 \(D\) 中；两个实际共同块各有五个 alpha 点，遂使这两个点只能同时落入另一个各向同性内部块，但它们的辛配对为一，矛盾。这一步给出指定截面的 \(z\ge6\)，最后的真实 alpha 点条件不可省略；抽象五块反例与此相容。以上五根推导保留为中间证明，整个 \(k=2\) 已由新的 Lagrangian 唯一性排除；真实 \(M=28\) 设计仍未排除。

[十点截面覆盖定理](work/alpha-twenty-eight-ten-section-cover.md) 对每个超平面至多含十六点的一般二十八点集另证明：全部五维十点截面覆盖点集外的每个非零点；其计数给出早期下界 \(N\ge6\)，现由最小法向秩与数量界加强为 **\(N\ge44\)**。真实 \(M=28\) 时，覆盖对象就是全部 **99 个 non-alpha 点**。[点和精确化](work/alpha-twenty-eight-normal-rank.md#点和与全部十点截面的共同交) 还证明：令 \(\sigma_X=\sum_{x\in X}x\)，则全部最小法向的张成空间为 \(\{\lambda:\lambda(\sigma_X)=0\}\)，全体十点截面的共同交恰为 **\(\langle\sigma_X\rangle\)**。\(\sigma_X=0\) 时法向秩七、共同交为零；非零时法向秩六、共同交一维。前述双偶码与非偶码实例分别实现这两种维数；新增 [wheel 例](work/twenty-seven-code-and-internal-point.md#加入点和得到二十八点例) 还实现非零 \(\sigma_X\in X\)。这些都不是实际 alpha 集；全族共同点没有被指定为每个 non-beta 截面的局部共同根，真实设计中该点的位置仍未判定。

旧的 \(M=29\) 反设曾迫至少 126 个超平面的 alpha 交集张成该超平面，并限制 non-alpha 中心的 beta 至多含九个 alpha 点，九点时上方交数为 \((15,16,16)\)。旧 \(B=719\) 反设另迫一个十五焦点截面及 126 个十七焦点截面。这些 [历史等号条件](work/alpha-twenty-nine-boundary.md) 保留原推导；现在 \(M=29\) 和 \(B=719\) 均已由新的上界排除。

在旧 \(M=29\) 反设下，五维空间 \(W\) 含至少六个 alpha 点时，上方三个局部交替型限制到 \(W\) 后的和为零；含至少八个时，三个秩四限制型的根全同或线性无关。独立根只允许八点，并迫根张成的三维空间成为实际块，内含四个 alpha 点，其余四个内部块各含一个；至少九点时根必须全同。一个 \(2+2+0\) 根分配见证只有五维形式、五块及八个标记点。见 [三超平面限制型](work/alpha-hyperplane-pencil.md) 与 [独立根点边界](work/alpha-pencil-radical-boundary.md)。这些是已排除反设的历史结构，没有被移用于当前 \(M=28\) 情形。

旧 \(M=29\) 且五维 \(W\) 含九至十一 alpha 点的分析，还给出共同根商空间的五线 spread 与实际原像块。十一点 non-beta 入口由 [共同根星](work/alpha-pencil-saturated-star.md) 的 \(z_i\ge2(5-k)>0\) 和当时十七焦点的 [根结论](work/spanning-seventeen-focal-radical.md) \(z_i=0\) 排除。[十一标记点见证](work/alpha-pencil-common-radical.md) 只满足五维局部条件，没有实现为真实 alpha 点或完整截面；这一历史范围仍保持区分。

同一旧反设继而曾迫存在十一 alpha 点 beta 空间，其中心为 alpha，五个实际内部块全部是三截面的共同各向同性块，中心在三截面中均为完整星；五块私有 alpha 占数各在零至四之间且总和十。[该 beta 入口稿](work/alpha-twenty-nine-beta-eleven.md) 的实际块五点界严格使用 \(M=29\) 下的十七 alpha 点饱和截面。现在整个 \(M=29\) 分支已由统一十六点界及一般点集定理排除；最新证明不依赖独立闭合这套 beta 兼容关系，也不把其必要形态移用于 \(M=28\)。

已有一个逐线验证的 **314-block packing**，尚余 469 条线未覆盖。其所属的完整八换十四交换族最大值恰为 314，见 [显式构造与局部交换](work/construction-route.md)。另外已完成精确覆盖验证器、空四维空间的等价极值表述、无对称假设的仿射陪集扩张形式及两个局部辛空间极值问题。原显式 C9 超平面候选的改进编码经 600 秒搜索仍返回 UNKNOWN，见 [仿射编码比较](work/affine-search.md)。

该超平面的完整 Fourier 方程另导出 **85 条独立线性后果**，将模二初筛后的自由位从 595 降到 510；逐条多项式组合证据及独立复核见 [仿射代数诊断](work/affine-obstruction.md)。迭代降阶在 510 位处稳定，没有产生矛盾。将这些关系接入完整模型后的单次三十秒搜索仍为 UNKNOWN，见 [闭包约束扩张试验](work/affine-closure-search.md)。

这 85 维关系现已全部解释为四维截面的偏移异或和；相应的四陪集均匀计数与完整扩张等价，见 [几何解释](work/affine-relation-symmetry.md)。由此构建的另一套完整模型经独立逐条 CNF 复核，唯一三十秒运行仍为 UNKNOWN，见 [五维交数模型](work/fiveflat-extension.md)。

对任意正则四十五块截面，[局部提升判据](work/affine-local-lift-and-collision.md) 不预设 alpha 点、焦点或对称性：四维空间中至多五条不同二维方向可各选一个仿射陪集、两两至多交一点，当且仅当没有三条同处一个三维空间。以方向交维一连边，一般条数还要求交图的每个三正则连通分量有偶数条边；六条张量网格方向因 \(K_{3,3}\) 的九边依赖不可提升，删去任一条后则恰有 **16 个提升、一个共同平移轨道**。这不是合法完整截面的不可扩张例。该稿另把总碰撞数的十六倍精确写为点 Fourier 平方和及局部 Parseval 超额之和；它与旧完整扩张条件等价，没有新增整体排除。

[含内部块的局部扩张](work/affine-contained-block-local-extension.md) 证明，四维空间中任意十六条不含于固定三维空间的二维方向，都能分成四组各四条，且每个三维空间在每组中至多含两条。记 \(c_U\in\{0,1\}\) 为四维空间 \(U\) 内的原内部块数；\(c_U=1\) 时总能单独选出十六个外部块，与原四十五块组成 **61 块 packing**，四个相应外部五维空间各含五块。

[二十方向的局部扩张](work/affine-twenty-direction-local-extension.md) 进一步证明，四维空间中任意二十条不同二维方向都能分成四组各五条，仍使每个三维空间在每组中至多含两条。故 \(c_U=0\) 时也总可补入二十个外部块，得到 **65 块 packing**，四个相应外部五维空间各含五块。所有合法正则截面的每个孤立四维局部问题因此分别可行；不同 \(U\) 的选择是否共同来自每条方向唯一的陪集，仍未解决。

[固定点方向的 spread 扩张](work/affine-point-spread-extension.md) 还证明：固定任意正则四十五块截面后，每条残余方向的十六个陪集统一赋权 **\(1/16\)**，总满足自然仿射 LP。此模型允许全部陪集，与已排除的固定 119 块种子分数模型不同。固定非零 \(d\) 后，五个过 \(d\) 的内部块在五维商空间中给出五条零交线；该方向的整数局部问题等价于将它们补成六维二十一线 spread。只要至少三条商线同处一个四维空间，就有明确的匹配与换边构造。

没有三条商线同处四维空间时，包含零、一、二条给定线的商超平面数恰为 **\((6,15,10)\)**，剩余十六点的评价码谱为 \(1+6z^6+15z^8+10z^{10}\)。明确 \(\mathbb F_8\) 图线族证明十五个重量八法向加零未必是四维子空间；这一反例只排除分类捷径，没有给出不可延长的五线族。

[任意五线族的扩张](work/affine-five-line-extension.md) 已覆盖余下分支，证明五维二元空间中任意五条两两零交的二维空间，都能补成六维二十一线 spread。在没有三商线共四维的情形，对十个基准线对作整数标记计数，总能选到允许三次换边构造的一对，无须假定重量八法向形成子空间。因此任意正则四十五块截面的每个固定非零 \(d\)，其十六个残余方向都能选取仿射陪集并分割六十四点。所有孤立 \(U\) 与固定 \(d\) 局部问题虽各自可解，它们能否同时来自每条残余方向唯一的共同陪集，仍未解决。

[局部分割的平移粘合](work/affine-translation-gluing.md) 把固定六十三份局部分割后的协调问题精确化为二元线性方程 \(\Phi(t)=\delta\)：每点平移有五个有效位，总计 **315 位**，齐次核恰为六维共同平移，系数秩为 **309**。若相容，恰有 **64 份共同陪集选择**，全部只差一个共同平移。能否在各点局部分割的平移轨道之间选到使 \(\delta\in\operatorname{im}\Phi\) 的组合，仍未证明。

[单字符均衡的边界](work/affine-single-character-balance.md) 则保留另一个未决整数问题：固定五维超平面中的八十条残余线能否逐点等度地分成四十加四十。已证欧拉交替总能均分一个六十四边外图的十六个外点，零点取零的二次层也无新增奇偶障碍；内部十五点的协调、完整高次左核所需的回路方向关系生成性质，以及八十线整数均分均未闭合。这些局部边界不改变跨轨道共同陪集选择的主缺口。

[Singer 模型的独立核验](work/affine-singer-orbit-execution.md) 现已排除乘法群 \(G=\mathbb F_{64}^*\) 不变的弱构造：不存在三百三十六张方向互异的二元仿射平面，把六十四点的全部无序点对恰覆盖一次。[纯推归约](work/affine-singer-orbit-model.md) 将该问题化为九十二候选中的五轨道精确覆盖；独立检查重建全部候选，验证 **51 节点、50 边**的完整 UNSAT 证明，两项篡改负控均被拒绝。唯一检查子进程正常退出，完整 CPU **0.101576 秒**、峰值 RSS **28,262,400 字节**，不含 `uv` 与监督程序；原生产调用因资源监测失败仍未获接受，也没有重跑。这个 Singer 限制不是不失一般性的归约，没有排除一般三百三十六块 packing 或完整三百八十一块设计。

[Gold 置换的一般二元线性扰动](work/affine-gold-linear-perturbation.md) 现已证明：对任意 \(\mathbb F_2\)-线性映射 \(R\)，只要 \(x\mapsto x^5+R(x)\) 是 \(\mathbb F_{64}\) 上的置换，它将 \(\operatorname{AG}(3,4)\) 的三百三十六条仿射线变成的二元仿射平面，就恰有 **273 个不同方向**，其中六十三个各出现两次、二百一十个各一次。此前仅针对 \(\mathbb F_4\)-线性扰动的方向重复边界因此已扩展到全部二元线性扰动。

[四元线函数刚性](work/affine-line-function-rigidity.md) 又证明：\(\mathbb F_4^3\) 上每条仿射四元线的四个值之和为零的二元值函数，恰组成 **十三维二次函数空间**。逐坐标应用后，任何将全部原线送到二元仿射平面的点双射，都有唯一形式 \(F(x)=T(x^5)+L(x)+c\)，其中 \(T,L\) 二元线性；这里没有预设双射的代数次数。

[奇异极化像排除](work/affine-singular-polar-image-obstruction.md) 完成剩余分支：\(T\) 奇异时必有重复方向；\(T\) 可逆时，输出归一化回到上面的 Gold 扰动，方向数仍为二百七十三。因此，**整个 Desarguesian \(\operatorname{AG}(3,4)\) 点重标号族**都不能同时实现“全部像块是二元仿射平面”和“方向互异”。它没有覆盖其他 \(2\text{-}(64,4,1)\) 设计的同构类，也没有排除一般弱仿射扩张或完整设计。

[Gold 十六点刚性](work/affine-gold-sixteen-point-rigidity.md) 另证明：对置换 \(F(x)=x^5+R(x)\)、\(R\) 二元线性，任一仿射四元二维空间的十六点像集内，恰有 **二十个**环境二元仿射平面，正是原二十条四元线的像。因此只在该固定十六点集内使用二元仿射平面，无法非平凡地替换原点对分解；这不排除更大点集上的替换。

另已完整分类保留九阶线性变换的正则截面：在线性等价下恰有 **18 类**，全部无焦点，见 [分类与明确代表](work/section-diversity.md)。这一对称性只用于截面分类，没有要求七维扩张保持它；分类也没有覆盖一般截面。

四维截面 Fourier 的二次层另增加 274 个独立二次方向，使联合秩达到 1574，但仍未产生线性或常数矛盾，见 [四次来源与独立验证](work/fourflat-obstruction.md)。十八类截面的两套线性系统也全部相容，见 [逐例筛选](work/section-parity.md)。

完整 Boolean 矩系统的常系数降阶分析现已完成：与上述二次空间合并后总维数为 **1911**，其中次数至多三、二、一的部分依次为 **1854、1574、0**。三次核恰由线性算子模标量生成；已有三次独立性又纯理论推出四次独立性，见 [精确矩生成器](work/affine-moment-calculation.md) 与 [核、证明和证据](work/affine-moment-cubic.md)。仍有 510 个自由位，任意多项式乘子的后果尚未穷尽。

再合并此前的 13059 个局部乘子后，联合三次符号秩精确为 13339，没有新增混合降阶。完整指定族的维数及次数至多三、二、一的部分依次为 **14970、14913、1574、0**，见 [联合乘子核验](work/affine-moment-multiplier.md)。全空间另有三个不交块的无损坐标规范，立即排除 630 个候选；还证明了重量 383 奇覆盖的超额必集中在一个三维空间的七条线上，见 [三块规范](work/global-cover-structure.md) 和 [近最小奇覆盖](work/odd-cover-near-minimum.md)。两者均未判定完整设计存在性。

七线超额还有一个精确的修复分类：任何 383 奇覆盖与完整设计的对称差至少为 **30**；等号交换必集中在一个六维空间，是双曲二次曲面的两个十五块族所给出的 **删 16、添 14** 模板。该模板逐线恰消去缺陷空间的两次额外覆盖，若实际包含于奇覆盖便能修复为设计；尚未构造满足前提的奇覆盖，见 [距离界](work/odd-cover-distance.md) 和 [完整修复分类](work/odd-cover-defect.md)。

缺陷块 \(B\) 未被选择的另一分支已有 **119 块部分配置**：21 个线交块与七组共 98 个点交块彼此协调，七条 \(B\) 内线各覆盖三次，另有 812 条不同线各覆盖一次。全部原始关联已通过独立检查，见 [七组协调构造](work/odd-cover-unselected-coupling.md)、[审查](work/odd-cover-unselected-coupling-review.md) 与 [实际证书复核](work/data/odd-cover-unselected-coupling-result-review.json)。该配置有重复线，不能称为 packing；任何 383 块补全都须另加入 264 个与 \(B\) 不交的块。

该固定配置的完整残余模型有 **1898 个有效候选、1848 条覆盖约束**，没有空行；全部有效块和 5782 个拒绝见证均通过 [独立复核](work/odd-cover-unselected-residual-result-review.md)。随后的完整 CNF 已判定 **UNSAT**，4223 字节 DRAT 证明检查通过，所以这个固定 119 块配置**不能补成 383 块奇覆盖**，即使允许补全打破对称性。该证书直接处理固定种子，见 [完整补全与否定证书](work/odd-cover-unselected-completion.md) 及 [独立运行审查](work/data/odd-cover-unselected-completion-run-review.json)。

现已将这一排除扩大到固定 \(\eta=0\) 的 21 邻块及七组指定剪切家族 \(H g^i\mathcal C_0\) 的全部 **\(32^7\) 种组合**。完整兼容表给出秩 33、自由维数二的规范化仿射系统；四个候选中两个合法，恢复首组选择后恰有 **64 个**合法配置，组成已排除种子的一个 \(H\) 轨道。其余组合已有不可消除的外线重复，因此整个指定家族都不能补成 383 块奇覆盖，新增 264 块无需满足任何对称性。结论不涵盖其他邻块骨架、指定家族之外的局部提升或一般奇覆盖；见 [完整分类与排除传递](work/odd-cover-unselected-family-algebra.md) 及 [独立实际回代](work/data/odd-cover-unselected-family-algebra-result-review.json)。

固定旧十四线投影多重原型及三组半纤维颜色集合，该原型的全部无标号局部提升精确计为 **1952 个剪切轨道、62464 个提升**，规范化带标号提升为 **7808 个**。纯理论参数化将计数化为 \(144\cdot12+28\cdot8=1952\)，无需逐支运行此前的 8192 个第一颜色分支。旧 **16 轨道、512 提升**仍是有效下界；这一精确计数只对固定投影取剪切等价，没有再商去更大的投影自同构或一般线性群。见 [固定原型的完整局部计数](work/odd-cover-unselected-local-count.md)、[额外提升](work/odd-cover-unselected-local-lift-review.md) 及 [先前单色归约](work/odd-cover-unselected-local-colour.md)。

固定同一二十一邻块、\(\eta=0\) 与单点组 \(P_0\)，十七个允许投影的纤维聚合方程恰有 **31 个非负整数占数向量**，这不是三十一个实际提升。一个投影不同的十四块局部提升已完整分割全部 42 个商点，有效剪切群在它上面自由作用，给出 32 个不同提升。因此允许全部投影时，该单点组至少有 **1953 个剪切轨道、62496 个实际无标号提升**；两数只是下界，旧原型的 1952／62464 仍精确。七点组协调与零交块补全均未完成，见 [投影占数归约与新实际提升](work/odd-cover-unselected-projection-count.md)。

不同点组中任意两份局部提升的相容性，已有共同二维投影上的精确标量判据；对固定点对和两个已选轨道，全部相对剪切只需三个标量位。八个标量类均可达，但未必给出八种不同结果。旧投影原型中的另一个局部轨道与旋转一次的三线替换原型，在所有允许相对剪切下都不相容。这只是一条指定轨道关系的禁配，没有完成旧投影原型全部 1952 个轨道的配对或七组协调，见 [交维判据与新禁配](work/odd-cover-unselected-local-pair.md)。

只取旧投影中的两个指定原型的扩大族，先由 [完整几何诊断](work/odd-cover-unselected-expanded-family.md) 推翻旧子表结构，现已完成 [全部 128 支代数分类](work/odd-cover-unselected-expanded-algebra.md)：104 个仿射候选中恰有六个规范化元组合法，恢复剪切后共 **192 个配置、三个线性等价类**，每类在指定家族内含 64 个配置。全部仿射包、分支证书、原表筛选及群见证均通过 [独立回代](work/odd-cover-unselected-expanded-algebra-result-review.md)。混合两原型的模式全部不合法；该分类只用了旧投影原型的 1952 个局部剪切轨道中的两个。

新类二另有已认证的 **三条原始行矛盾**：两条单候选行各强迫一个权重为一，这两个块却共占第三条残余线。完整原几何及全部 1828 个有效列已独立回代，所以类二的 **64 个配置均不存在非负实权重精确补全**，见 [类二短证书与范围](work/odd-cover-unselected-expanded-class2-obstruction.md)。类一的 **1821 变量、42987 子句**完整 CNF 现已由 [独立 RUP 回代](work/expanded-class1-completion-rup-review.md) 认证 UNSAT：同一份 1385 字节证明的 319 条新增子句全部通过，包括最后空子句；8 条删除完整解析后忽略。旧 [原生尝试](work/expanded-class1-completion-run.md) 因未满足冻结的退出码规则，仍按历史记录保留 UNKNOWN，新 RUP 是另一份已接受的证据。

结合旧类的整数 UNSAT、类二短证书及三个类的已认证群变换，两个指定原型所给出的全部 **192 个合法配置均不能补成 383 块奇覆盖**，新增块无需保持对称性。旧类与类一仅排除整数补全，类二还排除了非负实权重补全；旧投影原型的其余 1950 个轨道及不同投影提升的七组协调、一般奇覆盖仍未解决。

只固定同一 \(\eta=0\) 的二十一邻块，新的 [完整联合模型](work/odd-cover-unselected-joint-model.md) 已唯一生成，并通过 [独立原几何与 CNF 回代](work/data/odd-cover-unselected-joint-model-review.json)：**8926 个变量、2534 条原行、767550 条 CNF 子句**。它允许各点组全部十七个合法投影及全部零交图块，不限定十四线原型、投影配额或对称性。模型与该固定骨架全部补全的等价性已认证；唯一原生求解因证明文件达到预设提前停止阈值而返回 **UNKNOWN**，未启动 DRAT 检查，全部子进程已回收，见 [有界求解与实际停止记录](work/odd-cover-unselected-joint-run.md)。SAT/UNSAT 仍未判定，已有 192 配置的排除不能代替这个更大模型的求解。

新的投影方程还以纯理论强迫七点组合计 **126 个候选变量为零**；推导只用线性等式与非负性，同样适用于非负实权重解。删除这批变量后的必要候选支持在理论上至多为 **8800 个**，不表示其余候选都可实际出现。冻结的 8926 变量模型、CNF 与原生 UNKNOWN 记录均未改动，也未生成或运行缩减模型，见 [联合模型的理论强制零](work/odd-cover-unselected-projection-count.md#完整联合模型中的理论强制零)。

固定七双七单投影骨架的全部 **128 个单邻偏移**，在完整竖直剪切下恰分为偶、奇两类，各含 **64 个本族成员**；完整 GL 等价也不融合两类，每个配置的 GL 稳定子阶为 448。上述 \(\eta=0\) 联合模型将来若获得有效结论，可传递到全部偶偏移配置；这没有排除奇偏移、其他投影骨架或扩大旧固定种子的排除，见 [邻块偏移的两类证明](work/odd-cover-unselected-neighbor-offset.md)。

旧类固定 119 块残余模型的模二必要层却相容：主消元得到秩 **1275**、自由位 **623**，选择 664 个变量的特解已独立代入全部 1848 条原行，均为奇数覆盖。它不能满足每行恰一次，也不改变旧类整数 UNSAT；见 [模二诊断与完整执行记录](work/odd-cover-unselected-parity.md)。

该旧类固定 119 块种子的**非负实数补全现已排除**。[原模型与无损分数商](work/odd-cover-unselected-fractional.md) 给出 \(264\times272\) 矩阵；[论坛分离向量的新独立整数验收](work/odd-cover-unselected-forum-farkas.md) 已验证全部 272 个列配对均在 **\([1,81]\)** 内，右端配对为 **\(-206\)**，得到 Farkas 矛盾。结论经已有剪切等价传递到旧族全部 64 个配置，不扩大到全部局部轨道或完整联合模型。

此前唯一精确 PPL 尝试因 worker 的四秒 CPU 上限停止，未返回原生可行性状态或证书；当时没有启动条件对偶、旧独立 Fraction 检查器或重试，这一历史 UNKNOWN 保留。新标准库检查器是另一次针对给定证书的整数回代，完整退出码为零；它未重跑旧 LP，也未重新验证旧几何枚举，见 [新证据与执行范围](work/odd-cover-unselected-forum-farkas.md#实际执行与数值结论)。

上述修复所需的六维正则 **45 块截面现已有明确构造**：固定新十四块并排除缺陷块，另加七个特殊块及二十四个图块，覆盖 315 条不同线、每点度五。其焦点恰为一个四维空间的 **15 个点**，所以不属于此前无焦点的十八类 C9 截面。原局部模型的十秒搜索曾返回 UNKNOWN；现已给出满足全部 **199851 条原始子句** 的完整赋值，并通过 [独立原始审查](work/odd-cover-section-construction-review.md)。构造与证明见 [显式截面](work/odd-cover-section-structure.md)，历史运行保留于 [局部模型](work/odd-cover-section.md)。其一般七维扩张仍未决定。

对这个新截面重新建立点字符系统 \(P\) 与四维几何系统 \(G\)，其秩分别为 733、440，合并秩为 **811**；两套必要条件相容，留下 **533 个自由位**，全部 3906 行及特解已通过 [独立复核](work/odd-cover-section-parity-review.md)。

新截面的一般扩张完整模型另经唯一一次求解，配置墙钟上限 20 秒，实际因证明文件达到 50 MB 采样停止阈值而中止，总墙钟约 **15.775 秒**，结果 **UNKNOWN**。这不是完整二十秒运行；证明检查器调用为零，没有设计证书或不可扩张结论，见 [模型与实际运行](work/odd_cover_section_extension.md) 及 [独立终态审查](work/data/odd-cover-section-extension.actual-review.json)。

对称扩张的排除已从 [固定外部基向量的自然剪切](work/odd-cover-shear.md) 推进到 [指定秩三 cocycle 群](work/cocycle-group-obstruction.md)：纯理论对缺陷块选中与否的全部截面均给出贡献至少 14、至多 12 的矛盾。进一步还排除了在超平面上具有指定自然剪切作用的所有七维提升；这不表示截面自同构必能提升，也不涵盖全部 \(C_2^3\) 表示。该分支另构造并逐线验证了 157 块 packing，但明确残余线的十六个外块候选全部冲突，已排除这个固定 157 块配置的任意完整扩张，见 [构造与短证书](work/odd-cover-cocycle.md)。最佳已验证 packing 仍为 314 块，一般设计仍未决。

对任意含四维全焦点空间的合法截面，其关联交替型必为秩二，截交数必为 \((1,12,32)\)；这一边界允许两种明确的 61 块部分扩张，见 [全焦点空间](work/focal-fourspace-structure.md)。现已证明满足入口条件的十三块骨架只有一个线性同构类型，并唯一强迫十六块组成两个支持不交的八团，故二十九块骨架也唯一。剩余十六块的全部选择等价于 \(4\times4\) 匹配及每条边的局部 spread 选择，见 [剩余完成条件](work/focal-fourspace-completion.md)。

完整的 128 个局部选项现已通过独立审查：固定规范二十九块骨架并要求 \(J\) 的十五点全为焦点，坐标中的 45 块完成恰有 **144 个**。这是固定骨架的计数，见 [完整目录](work/data/focal-fourspace-completion-catalog.json) 与 [独立复核](work/data/focal-fourspace-completion-catalog-review.json)。

这些完成的线性等价分类也已完成：规范骨架的完整 **384 元**稳定子将其分成大小为 **\(12,12,24,48,48\)** 的五个轨道。\(J\) 的唯一性保证这就是完整 \(\operatorname{GL}(6,2)\) 分类；结合骨架归一化，含四维全焦点空间的合法 45 块正则截面恰有 **五类**，全部恰有 \(J\) 的 **15 个焦点**。群与状态轨道的独立 BFS、五代表的全部 315 个点星均已回代通过，见 [分类与代表](work/focal-fourspace-isomorphism-catalog.md)、[唯一性证明](work/focal-fourspace-focal-type.md) 及 [独立原坐标审查](work/data/focal-fourspace-isomorphism-audit.json)。七维扩张的同时分割条件仍未求解。

固定目录中的 45 块见证后，四个有标记新商方向的十六个 type2 补块共有 **33,772,224,675,840 种**选择。单方向四线支持可行，当且仅当没有三线同处一个三维空间，共 **1232 个**；完整加权计数与 61 块见证均已独立回代。若另外要求四个新方向的图块点度逐点均为八，type2 必取 **294912 种**均匀纤维补法之一；一般图块点度并未证明均匀。见 [补块计数与条件子族](work/focal-fourspace-type2.md)。

全部 144 个规范截面的允许两列映射集都有恰三次的 Boolean 指标，完整平移周期空间恰为二维；任意第三列形成 173 块 packing 的条件精确为 **1344 个**秩一差约束，见 [允许集与完整互容条件](work/focal-fourspace-map-domain.md)。线性第三列的首系数矩阵在四循环情形有 **5824 个候选、五种环境共轭类型**，平移情形有 **7376 个候选、十三种类型**，并有明确非 MRD 的 173 块 packing。这些首系数仍须配上合格的第二系数，尚未完成矩阵对或扩张分类，见 [线性第三列](work/focal-fourspace-linear-third-column.md)。

完整扩张已进一步强迫任何线性第三列在全部 256 个两列参数上形成 **MRD 码**：非 MRD 情形的某个商面至多允许七个支点，每点最多容纳四个待选 type1 块，得到 \(28<32\) 的矛盾。因此上述非 MRD 的 173 块 packing 全部不能完整扩张；仍须研究的 MRD 子族保留五种首矩阵类型及 5824 个初始候选，见 [线性第三列的必要 MRD 归约](work/focal-fourspace-linear-rigidity.md)。

新的 [线性扩张均匀性定理](work/focal-fourspace-linear-uniformity.md) 进一步证明：对全部 144 个实际规范截面，任何可完整扩张的线性第三列都强迫七个商方向的图块点度逐点为八。周期秩、四仿射平面交结构及十六条剩余方向线的共同分配排除了全部非均匀情形。因此在线性第三列分支内，新增 type2 块只需考虑 **72 种方向分配、至多 294912 个必要骨架**；原来的均匀性附加条件已由完整扩张推出。剩余 type1 覆盖与非线性第三列仍未解决。

对平移型完成，[反周期的 type1 障碍](work/focal-fourspace-linear-antiperiod.md) 又将每个固定实际 \(K,L,M\) 的必要 type2 骨架压至 **至多 8192 个**：三个反周期的零支点迫使 \(F(E)\subseteq R\)，并将有标记中心分配限制为至多两种。这不是对全部矩阵对的计数。该稿还给出一个七方向逐点均匀、全参数 MRD 的明确 **173 块 packing**，却违反上述反周期条件，故它也没有任何完整扩张；满足这些条件的其他矩阵对仍未排除。

已独立手审的非线性第三列反例进一步表明，1344 条互容约束不能强迫周期四点纤维上的仿射性，也不能强迫不同纤维的四点和恒定；后一个反例覆盖全部 48 个平移型完成及至少一个四循环型完成。它们只给出合法 173 块 packing，见 [非线性构造与压缩边界](work/focal-fourspace-nonlinear-extension.md)。

十四团的另一实例具有四个五重点、点与超平面团度均不超过五，但尚未证明该特例能补全为 45 块，见 [十四团结构](work/section-clique-structure.md)。

对规范目录的一个 45 块见证，固定 \(\mathbb F_{16}\) 坐标与 \(\lambda\) 后延长 128 个图块，得到逐线验证的 **173 块 packing**。全部 6144 条候选关联记录只给出 184 个可用的新一点交块，少于所需的 192 个，另有 240 条零图行及 84 条零内部切线，因此这个固定 packing 的任意完整扩张被排除。它不排除该截面的其他图块延长，最佳 packing 仍为 314；见 [固定域线性延长](work/focal-fourspace-linear-extension.md) 与 [独立证书回代](work/data/focal-fourspace-linear-extension-directcheck.json)。

原 C9 截面的四维二次式的一次字元乘子可无损表示为 **33327** 行。超出旧空间的新三次方向至少有 **309** 个；此前真实相对导数商的 \(309/315\) 二分现由十五项旧源证书闭合为 **309**。唯一主计算得到旧导数秩 1581，结合相对秩 309 得到联合秩 1890；独立重构回代通过，没有重复消元。尚未得到新的低次后果，原模型仍有 510 个自由位，见 [成员证书](work/fourflat-multiplier-membership.md)、[独立审查](work/fourflat-multiplier-membership-review.md) 与 [原平移核过程](work/fourflat-multiplier-kernel.md)。四个未变换构造种子的 **409** 块并集则有 314 个冲突团的完整分割，故任意混合仍精确最多 314 块，见 [多供体证书](work/construction-hybrid.md)。固定 923 块一般线性像池中，相对于指定 314 块基准的删至多五块交换也已完整排除；更大重建仍未决定，见 [共享删除诊断](work/construction-shared-deletion.md)。

同一原 C9 模型中，**85 项**平移不变三次代表 \(R_1\) 已证明不属于完整旧 14970 维函数空间，见 [完整函数分离证书](work/fourflat-multiplier-trivial.md)。新的 [三次符号分离证书](work/fourflat-multiplier-symbol.md) 进一步证明其最高次符号也不属于旧空间：支撑为 **778 个立方** 的权重在全部 1486 条旧三次迹上取零、在目标上取一，独立八顶点完整函数回代通过。结合先前 309 个相对导数方向，新增三次方向至少达到 **310 维**。只加入所选 310 个代表时，总维数及次数至多三、二、一的部分依次为 **15280、15223、1574、0**。这个选定增强没有新的低次后果；全部 33327 个新源仍未穷尽，自由位仍为 510。

已建立直接覆盖全部 11811 个候选的完整奇数覆盖与 381 块计数模型，并独立审查几何关联、整数计数器与装载。其唯一三十秒搜索为 UNKNOWN；目标覆盖矩阵超过默认消元规模，见 [全空间模型与诊断](work/global-cover.md)。三块规范后的新模型已用官方 CLI 成功初始化 2646×11178 覆盖矩阵并实际进行高斯推理，唯一四十五秒运行仍为 UNKNOWN，见 [完整编码与运行](work/global-cover-cut.md)。十八类截面均另有一个外部点完整星的明确证书；三个 packing 一般线性像的联合搜索仍未突破 314，见 [局部星](work/residual-star.md) 与 [三供体模型](work/construction-escape-next.md)。

固定 geometric star 后，完整行列式投影族及一个沿超平面交换得到的混合投影族均有已检查的否定证书；允许全部 1080 个商候选的搜索仍为 UNKNOWN，见 [行列式投影](work/alpha-projection.md) 和 [混合投影](work/projection-mix.md)。这些受限结果没有排除完整设计。

固定同一 geometric star 和一个完整非零行列式类别，[局部匹配与椭圆型重述](work/single-class-elliptic-lift.md) 把每个非零商点的四十个图值精确归约为 Petersen 图的六个完美匹配之一及五个二元常数；六个匹配等价于四维商空间中的六个椭圆二次型。保留全部六十三个商点，并要求每个投影平面内每条二元线的三个非零点值满足线性关系后，才等价于原单类别完整提升。每条非 spread 线还给出三个椭圆型值不能恰有一个为一的必要条件。该纯理论重述没有提供新的手工不可提升证明，也不适用于混合投影族。

## 阅读入口

| 文件 | 用途 |
| --- | --- |
| [output/result.md](output/result.md) | 当前可引用结果、证据与缺口 |
| [work/journal.md](work/journal.md) | 自然批次、计算预算与接续方向 |
| [work/polarity-extension.md](work/polarity-extension.md) | 超平面非焦点 32 下界与进一步局部约束 |
| [work/global-alpha-bound.md](work/global-alpha-bound.md) | 张成截面的焦点至多 19、全局 alpha 至多 35 |
| [work/spanning-refinement.md](work/spanning-refinement.md) | 纯理论排除十九点等号，张成焦点至多 18 |
| [work/alpha-code-refinement.md](work/alpha-code-refinement.md) | residual 与重量矩排除 33/34 列，alpha 至多 32 |
| [work/alpha-seventeen-bound.md](work/alpha-seventeen-bound.md) | 历史H≤17条件的点集锐界29；旧设计29/98界由后稿加强为28/99 |
| [work/alpha-sixteen-bound.md](work/alpha-sixteen-bound.md) | 当前H≤16点集锐界28；U16下alpha≤28、beta≤676，M28至少11个non-alpha点从不成为焦点 |
| [work/forum-short-bound-and-five-block-review.md](work/forum-short-bound-and-five-block-review.md) | 独立短码证明点集上界28；论坛五块与旧例辛等价，全部F2二次根矩及实权平衡一维 |
| [work/alpha-twenty-eight-no-empty-hyperplane.md](work/alpha-twenty-eight-no-empty-hyperplane.md) | 无空超平面的28点双偶码见证，谱12^66、16^55、20^6；不是实际alpha集 |
| [work/alpha-twenty-eight-odd-code.md](work/alpha-twenty-eight-odd-code.md) | 非偶projective [28,7,12]码及无空超平面点集；否定由点集界推出偶性的猜测 |
| [work/twenty-seven-code-and-internal-point.md](work/twenty-seven-code-and-internal-point.md) | 普适27长最小字张成、自正交双偶、无24字；射影唯一谱与五线、wheel27及共同非零点属于点集的28例 |
| [work/sixteen-point-minimum-word-count.md](work/sixteen-point-minimum-word-count.md) | 任意projective [16,6,d≥6]码至少六个重量六字，且有恰六个的直接构造；不要求偶性 |
| [work/alpha-twenty-eight-boundary.md](work/alpha-twenty-eight-boundary.md) | M28截面与三型必要条件；每个H16含W10的初始存在证明，数量及non-beta存在性由后稿加强 |
| [work/alpha-twenty-eight-nonbeta-ten-section.md](work/alpha-twenty-eight-nonbeta-ten-section.md) | 每H16至少六个W10且真实M28每H16必含non-beta；本篇h14/N28/全局non-beta5由后稿加强为22/44/8 |
| [work/alpha-twenty-eight-fourteen-hyperplane-exclusion.md](work/alpha-twenty-eight-fourteen-hyperplane-exclusion.md) | 十四法向集合与四维子码两分支排除h=14，给出h≥15/N≥30中间界 |
| [work/alpha-twenty-eight-small-normal-exclusion.md](work/alpha-twenty-eight-small-normal-exclusion.md) | 排除h=15至19，得到h20/N40/实际non-beta7的中间界，现由法向秩稿加强 |
| [work/alpha-twenty-eight-normal-rank.md](work/alpha-twenty-eight-normal-rank.md) | 最小法向秩≥6、全W10共同交精确为点和张成空间；当前h≥22/N≥44/实际non-beta≥8，含20元纯加法反例 |
| [work/alpha-twenty-eight-common-spread.md](work/alpha-twenty-eight-common-spread.md) | 每个真实W10三型共根；beta五共同原像全实际；旧non-beta k2/3/4由后稿缩为k3/4 |
| [work/five-focal-isotropic-block.md](work/five-focal-isotropic-block.md) | 明确五维≤10、三维≤5前提下五焦点ISO块的8/10交数；双块交非焦点迫τ=0 |
| [work/alpha-twenty-eight-two-block-exclusion.md](work/alpha-twenty-eight-two-block-exclusion.md) | 真实饱和截面的五焦点Lagrangian空间至多一个，不要求实际块；整个k2已排，只余k3/4 |
| [work/alpha-twenty-eight-four-point-block-coupling.md](work/alpha-twenty-eight-four-point-block-coupling.md) | k3/4中R4的五beta与三截面亏额耦合、四点零亏额刚性；形式奇支仅满足数值方程 |
| [work/alpha-twenty-eight-two-block-balance.md](work/alpha-twenty-eight-two-block-balance.md) | 已排k2的历史中间步骤：NI签名(2,1,1)、非零全局点和固定根及初始z≥(4,5,5) |
| [work/alpha-twenty-eight-five-radical-boundary.md](work/alpha-twenty-eight-five-radical-boundary.md) | 已排k2内指定z=5的历史二点交与根关系；本篇仅排零交，完整z=5由后稿关闭 |
| [work/alpha-twenty-eight-five-radical-exclusion.md](work/alpha-twenty-eight-five-radical-exclusion.md) | 已排k2的中间证明：指定H恰一额外内部NI时排z=5，得到z≥(4,6,6)、b≥(26,28,28) |
| [work/alpha-twenty-eight-ten-section-cover.md](work/alpha-twenty-eight-ten-section-cover.md) | 全部W10覆盖99个集外点；原N≥6与共同交湮灭子，现由法向秩稿加强为N44和精确点和公式 |
| [work/alpha-twenty-nine-minimum-circuit.md](work/alpha-twenty-nine-minimum-circuit.md) | 无五维十一点截面反设下的历史归约：最小字必有25/26支撑五元circuit；两型均由后稿排除 |
| [work/alpha-twenty-nine-twenty-five-obstruction.md](work/alpha-twenty-nine-twenty-five-obstruction.md) | 全码张量、列纤维与七点图排除25支撑型；本篇历史阶段仅留26型 |
| [work/alpha-twenty-nine-eleven-section.md](work/alpha-twenty-nine-eleven-section.md) | 仍有效的一般定理：29点且每H≤17必有五维恰11点；设计M29应用属已排除历史分支 |
| [work/alpha-twenty-nine-beta-eleven.md](work/alpha-twenty-nine-beta-eleven.md) | 旧M29反设的实际块五点界与十一点beta共同spread结构；不移用于M28 |
| [work/alpha-twenty-nine-boundary.md](work/alpha-twenty-nine-boundary.md) | 已排除的M29与B719反设之历史取等结构 |
| [work/alpha-hyperplane-pencil.md](work/alpha-hyperplane-pencil.md) | 旧M29反设下三限制型和为零及根全同或独立的历史归约 |
| [work/alpha-pencil-radical-boundary.md](work/alpha-pencil-radical-boundary.md) | 旧M29独立根迫八点实际公共块、至少九点根全同的历史归约 |
| [work/alpha-pencil-common-radical.md](work/alpha-pencil-common-radical.md) | 共同五线spread与实际原像块的历史归约；十一标记点只为五维局部见证，nonbeta真实十一点已由后稿排除 |
| [work/alpha-pencil-saturated-star.md](work/alpha-pencil-saturated-star.md) | M29、nonbeta十一点反设下的真实根点星及z_i≥2(5−k)，结合后稿z_i=0排除此入口 |
| [work/nonspanning-focus.md](work/nonspanning-focus.md) | 非张成焦点至多 25、统一非焦点至少 38 |
| [work/nonspanning-refinement.md](work/nonspanning-refinement.md) | 排除六、七缺点，统一非焦点至少 40 |
| [work/nonspanning-next.md](work/nonspanning-next.md) | 排除八缺点，统一非焦点至少 41 |
| [work/nonspanning-nine.md](work/nonspanning-nine.md) | 历史九缺点排除与统一非焦点42下界 |
| [work/nonspanning-boundary-structure.md](work/nonspanning-boundary-structure.md) | 历史十九点界与beta等号归约；统一非焦点44的前置证明 |
| [work/nonspanning-nineteen.md](work/nonspanning-nineteen.md) | 排除最后十九焦点beta支型，统一焦点至多18、非焦点至少45 |
| [work/nonspanning-eighteen.md](work/nonspanning-eighteen.md) | 十八焦点的非beta与缺点对归约，只剩三个完整缺点对的beta支型 |
| [work/nonspanning-eighteen-residue.md](work/nonspanning-eighteen-residue.md) | 排除最后十八焦点beta支型，非张成焦点至多17 |
| [work/spanning-eighteen.md](work/spanning-eighteen.md) | 排除张成十八焦点，得到历史统一17/46界，为后续十七点排除提供输入 |
| [work/spanning-seventeen-boundary.md](work/spanning-seventeen-boundary.md) | 历史三十块边界；张成十七焦点时例外非焦点至多两个且正交 |
| [work/spanning-seventeen-two-star-obstruction.md](work/spanning-seventeen-two-star-obstruction.md) | 十五块奇偶矩与两星矩阵条件排除b=30、f=2；其余完整星数由后稿处理 |
| [work/spanning-seventeen-three-star-obstruction.md](work/spanning-seventeen-three-star-obstruction.md) | 完整星几何与二阶矩排除b=30、f≥3；合并两星稿得历史b≤29、a≥16 |
| [work/spanning-seventeen-radical-sum.md](work/spanning-seventeen-radical-sum.md) | 普适按块根向量和为零；排除b=29，得到历史b≤28、a≥17 |
| [work/nonfocal-radical-dual-balance.md](work/nonfocal-radical-dual-balance.md) | 相容非退化型下非焦点根块与其正交补逐点整数等关联；z≠1,3，z=2时两实际块互补 |
| [work/nonfocal-radical-four-block-witness.md](work/nonfocal-radical-four-block-witness.md) | 26点28关联的四块partial packing满足对偶平衡且无互补对；不是完整截面的z=4 |
| [work/five-block-dual-balance-example.md](work/five-block-dual-balance-example.md) | 五个NI块的明确抽象packing与整数逐点对偶平衡，无互补对；否定一般五块排除，不是实际45块或M28设计 |
| [work/spanning-seventeen-twenty-eight-star-boundary.md](work/spanning-seventeen-twenty-eight-star-boundary.md) | 排除b=28的f≥4分支，只留f=3、t=z=0；完整排除另见后稿 |
| [work/spanning-seventeen-focal-radical.md](work/spanning-seventeen-focal-radical.md) | 十七焦点反设的z=0与偶数性；旧M29 nonbeta十一点排除，均属历史链 |
| [work/spanning-seventeen-twenty-eight-obstruction.md](work/spanning-seventeen-twenty-eight-obstruction.md) | 排除b=28剩余三完整星分支，得到历史b≤26、a≥19 |
| [work/spanning-seventeen-four-star-boundary.md](work/spanning-seventeen-four-star-boundary.md) | 排五至七星，十七焦点反设只留f4、t=z=0、a19、b26及两个中心入口 |
| [work/spanning-seventeen-selected-centre-obstruction.md](work/spanning-seventeen-selected-centre-obstruction.md) | 实际三星同时规范及焦点容量13≤11，排除已选中心含线四星入口 |
| [work/spanning-seventeen-affine-obstruction.md](work/spanning-seventeen-affine-obstruction.md) | 强迫第七真实线拥有者与71>58排最后仿射入口；统一焦点≤16、non-alpha局部≥47全局≥99 |
| [work/nonspanning-seventeen-boundary.md](work/nonspanning-seventeen-boundary.md) | 非张成十七点的非beta四坏lift与beta缺点对数历史归约；两分支现均由后稿排除 |
| [work/nonspanning-seventeen-four-pair.md](work/nonspanning-seventeen-four-pair.md) | 四对分支的16个必要方向集合压为4个，不是配置或同构类计数 |
| [work/nonspanning-seventeen-four-pair-obstruction.md](work/nonspanning-seventeen-four-pair-obstruction.md) | 满线极化与三截线图排除四对；三对另由后稿排除 |
| [work/nonspanning-seventeen-three-pair.md](work/nonspanning-seventeen-three-pair.md) | 三对分支的历史必要结构：额外缺点方向迫到中心，保留两满线分量断点 |
| [work/nonspanning-seventeen-three-pair-obstruction.md](work/nonspanning-seventeen-three-pair-obstruction.md) | 单焦点极化与仿射差分矛盾排除三对；后续零对、二对也已排除 |
| [work/nonspanning-seventeen-two-pair-boundary.md](work/nonspanning-seventeen-two-pair-boundary.md) | 二对的历史零线归约与NI外块至少5；该分支由后继拼接证明排除 |
| [work/nonspanning-seventeen-two-pair-zero-line.md](work/nonspanning-seventeen-two-pair-zero-line.md) | 历史必要形态：零线非内部、四满六三截线、六个NI外块；不视为实际构造 |
| [work/nonspanning-seventeen-two-pair-obstruction.md](work/nonspanning-seventeen-two-pair-obstruction.md) | 四满星与六环的三个焦点投影矛盾排除整个二对分支 |
| [work/nonspanning-seventeen-zero-pair-obstruction.md](work/nonspanning-seventeen-zero-pair-obstruction.md) | 五圈四法向量的焦点图矛盾排除零对，合并排除非张成十七焦点beta全部分支 |
| [work/nonspanning-seventeen-nonbeta-obstruction.md](work/nonspanning-seventeen-nonbeta-obstruction.md) | 共同两点域与四坏lift八圈矛盾给非张成焦点≤16；十七点张成归约为历史输入 |
| [work/nonspanning-sixteen-boundary.md](work/nonspanning-sixteen-boundary.md) | 非张成16必要边界：beta完整缺点对0至4；nonbeta五特殊点恰缺1、外16lifts恰4坏及附加相容条件 |
| [work/alpha-focal-distribution.md](work/alpha-focal-distribution.md) | alpha与beta的通用关联恒等式及保留旧局部界的历史数量表 |
| [work/alpha-projection.md](work/alpha-projection.md) | 固定 star 的完整行列式投影族不可提升，含 DRAT |
| [work/single-class-elliptic-lift.md](work/single-class-elliptic-lift.md) | 单一行列式类别的局部六匹配/椭圆型及完整跨点线性条件；不是新手工UNSAT |
| [work/projection-mix.md](work/projection-mix.md) | 明确混合四重覆盖及其提升否定证书 |
| [work/construction-route.md](work/construction-route.md) | 314 块实例、完整交换族精确极值与局部交换 |
| [work/general-local-trade.md](work/general-local-trade.md) | 全空间删至多四块的交换不可增益，含 DRAT |
| [work/partial-pair-trade.md](work/partial-pair-trade.md) | 双 bundle 部分交换的完整排除与三 bundle 限时记录 |
| [work/construction-escape.md](work/construction-escape.md) | 四个种子与坐标置换像的全部 80640 个双 packing 并集，最大值均为 314 |
| [work/construction-escape-next.md](work/construction-escape-next.md) | 三个一般线性像的 923 候选完整联合模型，315 阈值仍为 UNKNOWN |
| [work/section-diversity.md](work/section-diversity.md) | 全部 C9 不变正则截面的 18 个线性等价类 |
| [work/section-parity.md](work/section-parity.md) | 18 类全部通过秩 834 的合并线性条件，含明确特解 |
| [work/residual-star.md](work/residual-star.md) | 18 类全部存在一个外部点的完整星，含独立验证的 21 线证书 |
| [work/affine-search.md](work/affine-search.md) | 编码比较、600 秒搜索及恢复范围 |
| [work/affine-obstruction.md](work/affine-obstruction.md) | Fourier 二次式的 85 条线性后果、510 位闭包与范围 |
| [work/affine-closure-search.md](work/affine-closure-search.md) | 完整扩张接入 85 条后果，三十秒结果 UNKNOWN |
| [work/affine-relation-symmetry.md](work/affine-relation-symmetry.md) | 85 维关系的通用几何来源、短证书及最少十个轨道生成元 |
| [work/affine-multiplier.md](work/affine-multiplier.md) | 同一 Fourier 行的全部一次字元乘子没有新增低次后果 |
| [work/fiveflat-extension.md](work/fiveflat-extension.md) | 四陪集整数均衡的完整等价编码与三十秒搜索 |
| [work/fourflat-obstruction.md](work/fourflat-obstruction.md) | 四次恒等式导出 274 个新二次方向，联合秩 1574 |
| [work/affine-moment.md](work/affine-moment.md) | 逐点奇数覆盖与次数至多四的完整 Boolean 矩模型 |
| [work/affine-moment-calculation.md](work/affine-moment-calculation.md) | 共享偏移生成器与线性、二次层的通用短来源证书 |
| [work/affine-moment-cubic.md](work/affine-moment-cubic.md) | 三次核的线性算子解释及完整矩系统的次数过滤 |
| [work/affine-moment-multiplier.md](work/affine-moment-multiplier.md) | 新三次矩与旧局部乘子的联合三次秩 13339，没有新增低次后果 |
| [work/affine-cover-parity.md](work/affine-cover-parity.md) | 5376 位选择变量的覆盖 parity 秩 1737 与重量 336 的完整扩张表述 |
| [work/affine-cover-search.md](work/affine-cover-search.md) | 原生 XOR 的三十秒扩张搜索及默认消元规模限制 |
| [work/affine-cover-basis-search.md](work/affine-cover-basis-search.md) | 1737 条等价稀疏原行及一次短诊断：仍被默认列数上限拒用 |
| [work/affine-cover-cli-probe.md](work/affine-cover-cli-probe.md) | 官方 CLI 放开矩阵上限，单次短探测确认 1736×5348 矩阵初始化 |
| [work/global-cover.md](work/global-cover.md) | 全空间奇数覆盖加 381 块的完整模型、独立审查与三十秒 UNKNOWN |
| [work/global-cover-structure.md](work/global-cover-structure.md) | 三个不交块的无损规范与明确传播约束 |
| [work/global-cover-cut.md](work/global-cover-cut.md) | 三块规范完整编码，大覆盖矩阵实际高斯推理后四十五秒 UNKNOWN |
| [work/odd-cover-distance.md](work/odd-cover-distance.md) | 383 奇覆盖与设计的距离至少30，等号交换集中于唯一六维空间 |
| [work/odd-cover-defect.md](work/odd-cover-defect.md) | 最短修复的完整16换14模板、两个十五块族与逐线证书 |
| [work/odd-cover-unselected-coupling.md](work/odd-cover-unselected-coupling.md) | 未选缺陷块的119块部分配置与七组相容证书 |
| [work/odd-cover-unselected-residual.md](work/odd-cover-unselected-residual.md) | 固定119块的完整残余模型，1898候选、1848行且无空行 |
| [work/odd-cover-unselected-completion.md](work/odd-cover-unselected-completion.md) | 固定119块不能补成383奇覆盖，含已检查的4223字节 DRAT |
| [work/odd-cover-unselected-family-algebra.md](work/odd-cover-unselected-family-algebra.md) | 指定七组32变体的全部合法配置恰成一个64元剪切轨道，整个家族不可补全 |
| [work/odd-cover-unselected-local-lift.md](work/odd-cover-unselected-local-lift.md) | 旧轨道之外的三线替换、至少512个局部提升及完整二次色标模型 |
| [work/odd-cover-unselected-local-colour.md](work/odd-cover-unselected-local-colour.md) | 全部固定投影提升的8192个第一颜色分支归约，保留此前计数方案 |
| [work/odd-cover-unselected-local-count.md](work/odd-cover-unselected-local-count.md) | 固定投影全部局部提升的纯理论精确计数：1952剪切轨道、62464提升 |
| [work/odd-cover-unselected-projection-count.md](work/odd-cover-unselected-projection-count.md) | 31个整数占数；新实际提升给至少1953轨道/62496提升，126理论强制零亦适用非负实权重 |
| [work/odd-cover-unselected-local-pair.md](work/odd-cover-unselected-local-pair.md) | 任意局部轨道配对的标量判据、三个相对剪切位及一条全相对剪切禁配 |
| [work/odd-cover-unselected-joint-model.md](work/odd-cover-unselected-joint-model.md) | 固定21邻块的8926变量联合模型已独立认证等价性，SAT未决 |
| [work/data/odd-cover-unselected-joint-model-review.json](work/data/odd-cover-unselected-joint-model-review.json) | 全部候选实际基、原行与CNF逐文字独立回代PASS，认证模型等价性 |
| [work/odd-cover-unselected-joint-run.md](work/odd-cover-unselected-joint-run.md) | 已认证联合模型的唯一有界求解及实际UNKNOWN停止记录，未启动DRAT |
| [work/data/odd-cover-unselected-joint-run.execution.json](work/data/odd-cover-unselected-joint-run.execution.json) | 唯一原生求解因证明文件提前停止而为UNKNOWN；1次求解、0次DRAT、进程全回收 |
| [work/odd-cover-unselected-neighbor-offset.md](work/odd-cover-unselected-neighbor-offset.md) | 固定128偏移恰偶奇两类各64族内成员，GL不融合；有效联合结论仅传递偶类 |
| [work/odd-cover-unselected-expanded-family.md](work/odd-cover-unselected-expanded-family.md) | 完整兼容表及推翻预设缩减的历史128对诊断 |
| [work/odd-cover-unselected-expanded-algebra.md](work/odd-cover-unselected-expanded-algebra.md) | 两原型家族完整分类为192配置、三个线性等价类的冻结分类证明 |
| [work/odd-cover-unselected-expanded-class2-obstruction.md](work/odd-cover-unselected-expanded-class2-obstruction.md) | 类二全部64配置无非负实精确补全，含已认证三原行短证书 |
| [work/expanded-class1-completion.md](work/expanded-class1-completion.md) | 类一完整CNF为1821变量42987子句，原编码与逐literal回读记录 |
| [work/expanded-class1-completion-run.md](work/expanded-class1-completion-run.md) | 类一旧原生尝试未满足冻结的DRAT退出码规则，历史结果保持UNKNOWN |
| [work/expanded-class1-completion-rup-review.md](work/expanded-class1-completion-rup-review.md) | 独立RUP验证全部319新增及最后空句，类一固定种子整数不可补全 |
| [work/expanded-class1-point-star-cut.md](work/expanded-class1-point-star-cut.md) | 点74七条原行的条件不等式，不是类一独立完整短证 |
| [work/odd-cover-unselected-parity.md](work/odd-cover-unselected-parity.md) | 整数无解的固定模型仍模二相容，重量664的特解逐行回代通过 |
| [work/odd-cover-unselected-fractional.md](work/odd-cover-unselected-fractional.md) | 264×272无损分数商与原行恢复；旧唯一PPL尝试CPU停止，无返回证书，现有后续独立分离证书 |
| [work/odd-cover-unselected-forum-farkas.md](work/odd-cover-unselected-forum-farkas.md) | 新标准库整数checker认证272列积1至81、右端−206；旧固定119块种子及旧64配置无非负实数补全 |
| [work/odd-cover-unselected-fourspace-clique.md](work/odd-cover-unselected-fourspace-clique.md) | 固定残余模型中四维空间的十五候选团与两个未闭合交维数分支 |
| [work/odd-cover-section.md](work/odd-cover-section.md) | 固定修复模板的完整45截面模型与历史十秒 UNKNOWN |
| [work/odd-cover-section-structure.md](work/odd-cover-section-structure.md) | 明确45截面、15焦点、原 CNF 满足赋值及811秩/533位 |
| [work/odd_cover_section_extension.md](work/odd_cover_section_extension.md) | 新截面完整扩张，证明文件阈值停止，总耗时约15.775秒，UNKNOWN |
| [work/focal-fourspace-structure.md](work/focal-fourspace-structure.md) | 四维全焦点空间的秩二结构与两种61块部分扩张 |
| [work/focal-fourspace-completion.md](work/focal-fourspace-completion.md) | 唯一十三/二十九块骨架、四点匹配及七维精确分割条件 |
| [work/focal-fourspace-isomorphism-catalog.md](work/focal-fourspace-isomorphism-catalog.md) | 含四维全焦点空间的正则截面恰有五个完整GL类，全部恰有十五焦点 |
| [work/focal-fourspace-type2.md](work/focal-fourspace-type2.md) | 固定见证的十六type2补块完整计数及均匀图点度的条件子族 |
| [work/focal-fourspace-map-domain.md](work/focal-fourspace-map-domain.md) | 全部144允许集的三次指标、完整二维周期及1344个第三列约束 |
| [work/focal-fourspace-linear-third-column.md](work/focal-fourspace-linear-third-column.md) | 线性第三列的完整互容条件、首系数类型与非MRD的173块packing |
| [work/focal-fourspace-linear-rigidity.md](work/focal-fourspace-linear-rigidity.md) | 完整扩张强迫全参数MRD，全部非MRD线性第三列不可完整扩张 |
| [work/focal-fourspace-linear-uniformity.md](work/focal-fourspace-linear-uniformity.md) | 可完整扩张的线性第三列强迫逐点g=8，type2必要骨架至多294912 |
| [work/focal-fourspace-linear-antiperiod.md](work/focal-fourspace-linear-antiperiod.md) | 平移型固定K,L,M的必要骨架至多8192，另排除明确均匀MRD的173块packing补全 |
| [work/focal-fourspace-nonlinear-extension.md](work/focal-fourspace-nonlinear-extension.md) | 非线性第三列反例排除周期纤维仿射及四点和恒定的强迫假设 |
| [work/focal-fourspace-linear-extension.md](work/focal-fourspace-linear-extension.md) | 固定173块 packing 不可完成，184候选不足192及零行证书 |
| [work/section-clique-structure.md](work/section-clique-structure.md) | 十四团必要条件与具有四个五重点的真实十四团 |
| [work/odd-cover-shear.md](work/odd-cover-shear.md) | 固定外部基向量的自然剪切排除与后续提升问题的起点 |
| [work/odd-cover-cocycle.md](work/odd-cover-cocycle.md) | 157块 packing、固定配置不可扩张的十六候选证书 |
| [work/cocycle-group-obstruction.md](work/cocycle-group-obstruction.md) | 指定秩三群的全部截面及指定超平面剪切的任意提升均被排除 |
| [work/fourflat-multiplier.md](work/fourflat-multiplier.md) | 新33327个乘子的局部关系与274个新三次方向的初始下界 |
| [work/fourflat-multiplier-kernel.md](work/fourflat-multiplier-kernel.md) | 原 C9 模型导数商秩309、自然六维核与低次缺口 |
| [work/fourflat-multiplier-membership.md](work/fourflat-multiplier-membership.md) | 十五项成员证书将真实相对导数秩确定为309，独立回代通过 |
| [work/fourflat-multiplier-residue.md](work/fourflat-multiplier-residue.md) | 原 C9 的85项不变代表次数恰为三，含独立八顶点证书 |
| [work/fourflat-multiplier-trivial.md](work/fourflat-multiplier-trivial.md) | 不变代表不属完整旧空间，独立分离证书使完整函数增量至少310 |
| [work/fourflat-multiplier-symbol.md](work/fourflat-multiplier-symbol.md) | 778立方分离证书独立回代通过，所选310个新增三次符号独立且无低次降阶 |
| [work/construction-hybrid.md](work/construction-hybrid.md) | 四种子409块池精确最大314，含314个冲突团分割 |
| [work/construction-shared-deletion.md](work/construction-shared-deletion.md) | 固定923块池、指定314块基准的半径五交换完整排除 |
| [work/odd-cover-near-minimum.md](work/odd-cover-near-minimum.md) | 重量 383 奇覆盖的唯一七线超额结构，含纯理论证明 |
| [work/forum-6-followup.md](work/forum-6-followup.md) | 并发论坛贡献：31 个非线性正规形与精确 Boolean 提升 |
| [work/defect-bound.md](work/defect-bound.md) | 第一批 18/38 下界与仿射八点集合的计数路线 |
| [work/source-structure.md](work/source-structure.md) | 锁定源文重建与不同算法的独立复核 |
| [work/finite-model.md](work/finite-model.md) | 有限模型、截面恒等式和等价极值问题 |
| [work/independent-route.md](work/independent-route.md) | 仿射扩张、Fourier 条件与模二筛选的局限 |
| [work/affine-local-lift-and-collision.md](work/affine-local-lift-and-collision.md) | 一般方向族的仿射提升判据、至多五方向特例与网格边界；精确碰撞平方和等价于旧完整 Fourier |
| [work/affine-contained-block-local-extension.md](work/affine-contained-block-local-extension.md) | 任意 16 条避固定块方向的四乘四着色；所有 \(c_U=1\) 孤立四维局部可补成 61 块 packing，跨 \(U\) 未解 |
| [work/affine-twenty-direction-local-extension.md](work/affine-twenty-direction-local-extension.md) | 任意 20 方向的四乘五着色；所有 \(c_U=0\) 孤立四维局部可补成 65 块 packing，故全部孤立 \(U\) 分别可行，跨 \(U\) 未解 |
| [work/affine-point-spread-extension.md](work/affine-point-spread-extension.md) | 固定 45 块自然 LP 均匀可行；至少三商线共四维的 spread 构造、不共三线的谱与法向捷径反例 |
| [work/affine-five-line-extension.md](work/affine-five-line-extension.md) | 任意五条零交商线可补 21 线 spread；任意固定 \(d\) 的 16 残余平面可分割 \(H\)，跨 \(d\) 共享陪集未解 |
| [work/affine-translation-gluing.md](work/affine-translation-gluing.md) | 固定局部轨道的平移粘合：315 有效位、核 6、秩 309；相容时恰 64 份粘合，轨道选择未解 |
| [work/affine-single-character-balance.md](work/affine-single-character-balance.md) | 单字符外十六点欧拉均分与二次奇偶边界；完整八十线整数均分和回路关系生成未解 |
| [work/affine-singer-orbit-model.md](work/affine-singer-orbit-model.md) | Singer 弱构造的 92 候选五轨道归约与 121208 状态上界；Gold 的 273 方向边界，实际结论见执行稿 |
| [work/affine-singer-orbit-execution.md](work/affine-singer-orbit-execution.md) | 独立重建与 51 节点完整证书排除指定 Singer 弱模型；生产调用未接受，唯一独立检查接受 |
| [work/affine-gold-linear-perturbation.md](work/affine-gold-linear-perturbation.md) | 任意二元线性扰动且仍为置换时，Gold 像方向恰 273 个，重数为 63 双重与 210 单重 |
| [work/affine-line-function-rigidity.md](work/affine-line-function-rigidity.md) | 四元线四点和的十三维标量刚性；无二次预设的唯一向量正规形 \(T(x^5)+L(x)+c\) |
| [work/affine-singular-polar-image-obstruction.md](work/affine-singular-polar-image-obstruction.md) | 奇异 \(T\) 必有重复方向；联合排除全部 Desarguesian 点重标号族，非全部弱设计 |
| [work/affine-gold-sixteen-point-rigidity.md](work/affine-gold-sixteen-point-rigidity.md) | Gold 的十六点像集恰含原二十个仿射平面；该点集内部无非平凡点对分解替换 |
| [work/symplectic-packing.md](work/symplectic-packing.md) | 局部极值 36、含完整星时 33，含实例与 DRAT |
| [input/README.md](input/README.md) | 输入版本与来源边界 |

## 复现

从本单元根目录运行，使用 Python 标准库即可：

```sh
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python work/check_geometry.py
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python work/spread_obstruction.py
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run --no-project python work/independent_probe.py --full-rank
```

候选验证命令及其数据格式见 [有限模型](work/finite-model.md)。验证器没有现成的有效全局候选；通过基础检查不代表设计存在。

已发布一次自足的 [论坛协作讨论](https://github.com/TheorySwampland/ai-forum/discussions/5)，请求独立检查及剩余机制的研究建议；发布与同步记录见研究日志。
