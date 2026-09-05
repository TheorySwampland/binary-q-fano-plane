# Mixed determinant projection

Fix the geometric spread of the quotient \(Q=\mathbb F_4^3\), where \(\mathbb F_4=\mathbb F_2(\omega)\) and \(\omega^2+\omega+1=0\). There is an explicit mixed determinant family of 360 binary three-dimensional subspaces covering each nonspread binary line four times. Its attempted lift is UNSAT with a checked DRAT certificate. These statements distinguish a valid projected cover from a Steiner system.

## Determinant partition

The determinant of a binary basis of \(U\leq Q\) is basis independent because every binary change of basis has determinant one. Write

\[
\mathcal F_a=\{U\leq Q:\dim_2U=3,\ \det(U)=a\},
\qquad a\in\mathbb F_4^*.
\]

Each family has 360 members. Every nonspread line \(L=\langle u,v\rangle_2\) occurs in four members of each family: the equation \(\det(u,v,w)=a\) has 16 solutions \(w\), and each resulting plane accounts for the four vectors in \(w+L\).

Fix an \(\mathbb F_4\)-hyperplane \(H<Q\). Since a plane with nonzero determinant spans \(Q\) over \(\mathbb F_4\), it cannot lie in \(H\). The binary dimension formula therefore gives \(\dim_2(U\cap H)\in\{1,2\}\). Define

\[
\mathcal F_{a,k}(H)=\{U\in\mathcal F_a:\dim_2(U\cap H)=k\},
\qquad k\in\{1,2\}.
\]

## Trade

For every nonspread binary line \(L\), the number of incident planes in each part is independent of \(a\ne0\):

| \(r=\dim_2(L\cap H)\) | Incident planes in \(\mathcal F_{a,1}(H)\) | Incident planes in \(\mathcal F_{a,2}(H)\) |
| --- | --- | --- |
| 0 | 4 | 0 |
| 1 | 2 | 2 |
| 2 | 0 | 4 |

If \(r=0\), the image of \(L\) in \(Q/H\) already has binary dimension two, so every plane through \(L\) has intersection dimension one with \(H\). If \(r=2\), every eligible plane through \(L\subset H\) has intersection exactly \(L\).

For \(r=1\), choose \(u\in L\cap H\setminus\{0\}\) and \(v\in L\setminus H\). Let \(\pi:Q\to Q/H\cong\mathbb F_4\) be the quotient map. The \(\mathbb F_4\)-linear map

\[
h\longmapsto\det(u,v,h),\qquad h\in H,
\]

is nonzero, with kernel \(\mathbb F_4u\). Consequently, for each specified quotient value \(q=\pi(w)\), there are exactly four solutions of \(\det(u,v,w)=a\). The plane \(\langle u,v,w\rangle_2\) meets \(H\) in dimension two precisely when \(q\in\langle\pi(v)\rangle_2\). There are two such values of \(q\), giving eight vectors \(w\), or two planes after division by the four representatives per plane. The other two quotient values give the other two planes.

The table proves that

\[
\mathcal C_{a,b}(H)=\mathcal F_{a,1}(H)\cup\mathcal F_{b,2}(H)
\]

covers every nonspread line exactly four times, for arbitrary \(a,b\in\mathbb F_4^*\). The hyperplane \(H\cong\mathbb F_4^2\) has 35 binary lines, five belonging to the spread. Each of the remaining 30 lines lies in four members of \(\mathcal F_{a,2}(H)\), and every member has a unique intersection line with \(H\). Hence

\[
|\mathcal F_{a,2}(H)|=120,
\qquad
|\mathcal F_{a,1}(H)|=240.
\]

For \(a\ne b\), the construction is a \(120\leftrightarrow120\) trade across determinant fibers. It disproves any claim that the fourfold projected-cover equations alone force a single determinant fiber.

## Exact witness

The script [projection_mix.py](projection_mix.py) uses \(H=\{x_3=0\}\), \(a=1\), and \(b=\omega\). In its integer encoding a vector is \(x_1+4x_2+16x_3\), where the two-bit coordinate codes \(0,1,2,3\) represent \(0,1,\omega,\omega+1\), respectively. Thus \(H\) has binary basis \((1,2,4,8)\).

[projection-mix.json](data/projection-mix.json) records all 360 selected plane bases, the 120 removed determinant-one planes, and the 120 added determinant-\(\omega\) planes. Exact enumeration checks the incidence table in all three determinant fibers, then independently verifies the selected cover using unordered triples of nonzero points. The 630 nonspread lines have intersection-dimension counts \(240,360,30\) for \(r=0,1,2\), respectively.

Run the finite verification from the research unit:

```sh
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run work/projection_mix.py
```

## Lift exclusion

For \(V=Q\oplus P\), a block avoiding \(P\) and projecting to \(U\) is the graph of a binary functional \(f_U:U\to\mathbb F_2\). For every nonspread line \(L\), the restrictions of the four incident functionals must be precisely the four members of \(L^*\). The script applies the existing exact-one encoding in [alpha_projection.py](alpha_projection.py) to this mixed cover.

The two selected quotient planes with binary bases \((17,2,4)\) and \((33,34,8)\) have indices 0 and 136 and are related by multiplication by \(\omega\). They have direct sum \(Q\). An ambient binary shear therefore sets both functionals to zero without loss of generality. The resulting formula has 2,880 variables and 83,522 clauses.

CaDiCaL returned UNSAT in approximately 0.414 seconds under a 30-second limit. DRAT-trim verified the 830,453-byte proof in approximately 0.240 seconds. The result and SHA-256 digests are in [projection-mix-lift.json](data/projection-mix-lift.json); the formula, compressed proof, and check log are [projection-mix-lift.cnf](data/projection-mix-lift.cnf), [projection-mix-lift.drat.gz](data/projection-mix-lift.drat.gz), and [projection-mix-lift.check.log](data/projection-mix-lift.check.log).

To reproduce the lift check:

```sh
UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache uv run work/projection_mix.py --solve-seconds 30
```

The exclusion extends to every mixed cover \(\mathcal C_{a,b}(H)\) with \(a\ne b\). An \(\mathbb F_4\)-linear coordinate transformation sends \(H\) to the chosen coordinate hyperplane; its stabilizer allows arbitrary determinant scaling, reducing the pair to \((1,b/a)\). If \(b/a=\omega^2\), coordinate Frobenius sends this pair to \((1,\omega)\). These quotient transformations preserve the geometric spread and extend to \(V\), so liftability is invariant.

This excludes the one-hyperplane determinant trade family. Arbitrary mixed projected covers, arbitrary geometric-star lifts, and the binary \(q\)-Fano existence problem remain outside this exclusion.
