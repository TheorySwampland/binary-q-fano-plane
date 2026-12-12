# 三个点商与十五个超平面

以下沿用[六点商定理](six-point.md)的设定，特别保留星内块与全部候选的线相容性。此稿只给完整设计的**充要检验条件**。它尚未产生满足这些条件的候选，也没有排除所有候选。

## 结论

取 $P\le B$ 为一条线，取 $r\in B\setminus P$。只需下述检验。

1. 对 $B\setminus(P\cup\{r\})$ 中的三个点，验证点商条件 $Q_p$。
2. 恰与 $B$ 交于 $P$ 的十六个超平面中，任选十四个，验证每个超平面的内部点度均为五。
3. 另取任一含 $r$ 而不含 $B$ 的超平面，验证其全部内部点度至多五。

这些条件合起来等价于完整设计。第一、二条就能推出除 $r$ 外所有 $B$ 中非零点的 $Q_p$。若没有以 $r$ 为中心且含 $B$ 的 $\beta$ 截面，可以免去第三条。若另行验证 $Q_r$，也可以免去第三条。

## 频率与度数

将 $B$ 写为 $P\oplus\langle r\rangle$。任意图线 $f:d\to B$ 写成 $f=X+rz$，其中 $X:d\to P$，$z\in d^*$。记 $e_d(f)=c(\operatorname{graph} f)-1$，采用展开

$$
e_d(f)=\sum_{A:B\to d} a_{d,A}(-1)^{\operatorname{Tr}(Af)}.
$$

三个已检验的点已经排除 $\ker A$ 含上述任一点的频率。秩零全部排除。秩一仅可能有核 $P$，因为 $B$ 中与 $P$ 不同的任何线至少含两个 $P$ 外的点。秩二只可能有核 $\langle r\rangle$ 或包含于 $P$ 的核。这三类记为

* $A|_P=0$、$Ar=w\ne0$，系数写成 $b_{d,w}$。
* $\ker A=\langle r\rangle$，其和记为 $R_d(X)$。它与 $z$ 无关，且固定任意非零 $v\in d$ 及 $X(v)$ 后，对 $X$ 的四个选择求和为零，因为 $A|_P$ 秩二。
* $A|_P=v\phi$、$Ar=w$，其中 $v,w$ 为 $d$ 的不同非零向量，$\phi\in P^*\setminus\{0\}$。对应字符为 $(-1)^{\phi(X(v))+z(w)}$。

十六个超平面均可写为

$$
H_\lambda=\{t+x+r\lambda(t):t\in T,\ x\in P\},\qquad \lambda\in T^*.
$$

通过剪切 $t\mapsto t+r\lambda_0(t)$，可令未检验的两个参数为 $0,\mu$。设 $K=\ker\mu$。固定 $v\in T\setminus\{0\}$ 和 $x\in P$，取 $y=v+x+r\lambda(v)$，并记

$$
F_{v,x}(\lambda)=\tfrac12(\deg_{H_\lambda}(y)-5).
$$

过 $y$ 的全部线缺陷和等于 $3(\deg(y)-21)$。过 $y$ 的 $H_\lambda$ 内线缺陷和等于 $\deg(y)-21+2(\deg_{H_\lambda}(y)-5)$。固定 $d\ni v$ 时，前一和中有十六个图映射 $f(v)=x+r\lambda(v)$，后一和中有四个图映射，另需 $z=\lambda|_d$。与 $B$ 非零交的线均无缺陷。将后一和减去前一和的三分之一，再除以四，得到

$$
F_{v,x}(\lambda)=
-\frac13\sum_{d\ni v} b_{d,v}(-1)^{\lambda(v)}
+\sum_{w\notin\langle v\rangle}
\left(b_{\langle v,w\rangle,w}
+\sum_{\phi\ne0}a_{\langle v,w\rangle,(v\phi,w)}(-1)^{\phi(x)}\right)(-1)^{\lambda(w)}.
\tag{1}
$$

这里 $(v\phi,w)$ 表示给出本文第三类的 $A$。具体地，全空间求和只留下 $A(P)=0,Ar=v$。超平面求和只要求 $A(P)\subseteq\langle v\rangle$。两次求和对 $b_{d,v}$ 的系数分别为 $16,4$，故归一化后为 $(4-16/3)/4=-1/3$。

## 两个未检验的参数

式 (1) 没有常数频率，且函数只可能在 $0,\mu$ 处非零。因此其 Fourier 系数在 $w\in K$ 时为零，在 $w\notin K$ 时等于与 $w$ 无关的同一函数 $h_v(x)$。对 $x$ 取平均，记 $\overline h_v$ 为此平均值。若 $w\notin K$ 且 $w\ne v$，则

$$
b_{\langle v,w\rangle,w}=\overline h_v=\overline h_{v+w}.
$$

每个 $K$ 内非零点和每个 $K$ 外的点都能以上式连接，故全部 $\overline h_v$ 是同一个数 $h$。取 $v\notin K$，则 $b_{d,v}=h$ 对过 $v$ 的全部七个 $d$ 成立。比较式 (1) 在 $v$ 处的系数，得到 $-7h/3=h$，即 $h=0$。若 $w\in K$ 非零，任选 $v\in d\setminus\langle w\rangle$ 再看式 (1) 的 $w$ 项也得 $b_{d,w}=0$。所以秩一项全部消失。式 (1) 的 $v$ 项不含非平凡的 $x$ 字符，故 $v\notin K$ 时 $h_v(x)=0$。

于是 $d\subseteq K$ 时 $e_d(f)=R_d(X)$。其余 $d$ 写成 $\langle v,w\rangle$，其中 $v\in K$ 非零、$w\notin K$。第三类字符只能来自 $A(P)=\langle v\rangle$，而 $Ar=w$ 和 $Ar=v+w$ 时系数相同，得到

$$
e_d(f)=R_d(X)+[z(v)=0](-1)^{z(w)}g_v(X(v)),\qquad g_v=2h_v.
\tag{2}
$$

这里 $g_v$ 与过 $v$ 的穿出 $K$ 的 $d$ 无关。取 $z(v)=1$ 可见 $R_d(X)$ 是整数，进而 $g_v$ 亦为整数。

## 七个星内块的矛盾

若有 $g_v(x)\ne0$，则对每个过 $v$ 且穿出 $K$ 的 $d$，固定 $X(v)=x$，在式 (2) 中取 $z(v)=0$ 及使第二项为负的 $z(w)$。因为 $e_d(f)\ge-1$，有

$$
R_d(X)\ge |g_v(x)|-1\ge0.
$$

这些 $R_d(X)$ 的和为零，故每项为零。因此过 $y=v+x$ 且投影为此类 $d$ 的所有图线都具有非零缺陷。

过 $y$ 的全部线缺陷和为零，因为所有秩一项已消失。超平面 $B\oplus K$ 内过 $y$ 的线缺陷和也为零，因为其中只有 $R_d$，且每个 $d$ 单独求和即为零。故 $\deg(y)=21$、$\deg_{B\oplus K}(y)=5$。然而 $y$ 与 $B$ 的七个点分别确定的七条线有七个不同的星内拥有块。若某个拥有块投影穿出 $K$，则其中有过 $y$ 的图线，其缺陷非零，与星内相容性矛盾。七个块只能全部在 $B\oplus K$ 中，违反内部度五。

这就排除了所有 $g_v$。只余的 $R_d$ 频率全以 $\langle r\rangle$ 为核，故除 $r$ 外的六个 $Q_p$ 全部成立，亦包括与 $B$ 有交点的线，因为这些线已准确覆盖，而同一商线的四条提升同时与 $B$ 零交或同时与 $B$ 非零交。由[单超平面充分性](six-point.md#单个超平面的充分条件)完成证明。
