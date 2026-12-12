"""Small independent checks for the paper. No numerical solver or extra package."""

from collections import Counter
from itertools import product
from math import comb


def require(test, example):
    if not test:
        raise ArithmeticError(example)


def marks():
    """Enumerate the 21 possible line types, never a putative design."""
    for i in range(6):
        for j in range(6 - i):
            h = 5 - i - j
            rich = i <= 1
            good = rich and h >= 2
            weight = 1 + j + 2 * h
            u = weight if good else 0
            label = (i, j, h)
            b = weight * (3 if good else int(rich))
            require(198 <= 6*b + 66*i + 18*j + 33*i*(i - 1) + 7*j*(j - 1), label)
            require(94 + 5*i*(i - 1) + 10*i*j <= 2*b + 52*i + 20*j + 6*h*(weight >= 10), label)
            if j <= 2:
                require(24 + 12*(i >= 3) + 12*(i >= 4) + 36*rich <= 2*b + 12*i + 3*j*(j - 1), label)
            if j == 0:
                require(b == 27*rich + 6*(i == 0), label)
            require(3 * good >= 3 * (h - 1) - comb(h, 2) - 3 * comb(i, 2), label)
            require(60 <= 6 * u + 30 * i + 5 * j * (j - 1), label)
            if j <= 1:
                require(u + j + 2*i >= 7*rich + 4 + 2*(i >= 3) + 2*(i >= 4), label)
    for k in range(6):
        s = 16 - 2*k
        require(21*198 - 330*k - 90*s - 33*k*(k - 1) - 7*s*(s - 1) >= 6*173, k)
        d = k + 7
        require(15*d - 63 - comb(d, 2) - 3*comb(k, 2) >= 21, k)
    for k in range(1, 7):
        s = 15 - 2*k
        require(21*60 - 150*k - 5*s*(s - 1) >= 6*55, k)
    require(94*21 + 5*30 + 10*24 - 52*30 - 20*20 - 6*11 == 338, 6)
    require(78 + 12*3 + 36*6 == 330, 7)
    for a3, a4, a5 in product(range(10), range(4), range(2)):
        z = 9 - a3 - 3*a4 - 6*a5
        g = -7 + 2*a3 + 5*a4 + 9*a5
        if 0 <= z <= 1:
            require(27*g + 6*z >= 168, (a3, a4, a5))
    print("21 line types and the lower bounds by number of empty points checked")
    require(27*165 > 2*27*63 + 8*127, 27)
    require(29*6*3 > 4*127, 29)
    require(28*165 > 2*28*63 + 8*127, 28)
    def length(k, d):
        return sum((d + (1 << i) - 1) >> i for i in range(k))

    require(length(7, 17) == 38 and length(7, 19) == 41, "Griesmer sums")
    residual = [w for w in range(17, 32) if length(6, 16 - w//2) <= 34 - w]
    require(residual == [17, 18, 20, 24], residual)
    require(32*9 > 2**8 and 64*10 > 2**9 and 127*16 + 33 < 33*64, "packing and column sums")
    print("Residual candidate weights", residual)


def moment():
    """Verify the bounds on the possible loads and the cubic identity's constants."""
    def cubic(r):
        return (r - 5)*(r - 9)**2

    for r in range(17):
        w = 2*r - 16
        require(8*cubic(r) == w**3 + 2*w**2 - 20*w + 24, r)
    total = (2*64*16 + 24*64)//8 - cubic(16)
    require(total == -91, total)

    # At most four fully isotropic chosen foci, at least two root blocks per other focus.
    loads = []
    for f, n, z, ell in product(range(5), range(0, 46, 2), range(26), range(26)):
        if n >= 2*(16 - f) and n + z + ell == 25:
            loads.append((f, n, z, ell))
    require(loads == [(4, 24, 0, 1), (4, 24, 1, 0)], loads)
    for f, n, z, ell in loads:
        require((16-f)*8 - 175*z - 33*ell >= -79 > total, (z, ell))
    for e in range(6):
        for n in (0, 2):
            for ell in range(2):
                if e + n + ell > 5 or (n > 0 and e > 1) or (1 < e < 5):
                    continue
                r = 2*e + n + ell + 3*(5-e-n-ell) - 4
                require(cubic(r) >= (8 if n else 0) - 33*ell, (e, n, ell))
    for r in range(4, 17):
        require(cubic(r) >= (-25 if r == 4 else 0), r)
    print("Sixteen-point moment", total, "and lower bound", -79)


def example():
    """All 127 hyperplanes of both examples in the appendix."""
    def dot(a, b):
        return (a & b).bit_count() % 2

    points = {(1, x, y) for x, y in product(range(8), repeat=2) if dot(x, y)}
    require(len(points) == 28, len(points))
    require(all(tuple(a ^ b for a, b in zip(p, q)) not in points for p in points for q in points), "cap")
    profile = Counter(
        sum((a*z ^ dot(s, x) ^ dot(t, y)) == 0 for z, x, y in points)
        for a, s, t in product(range(2), range(8), range(8)) if a or s or t
    )
    require(profile == {0: 1, 12: 63, 16: 63}, profile)
    print("28-point example, intersection size -> frequency", sorted(profile.items()))
    removed = {(1, e, e) for e in (1, 2, 4)} | {(1, 1, 3), (1, 1, 5)}
    require(len(removed) == 5 and removed <= points, removed)
    shorter = Counter(
        sum((a*z ^ dot(s, x) ^ dot(t, y)) == 0 for z, x, y in points - removed)
        for a, s, t in product(range(2), range(8), range(8)) if a or s or t
    )
    require(shorter == {0: 1, 8: 7, 9: 14, 10: 26, 11: 16, 12: 16, 13: 26, 14: 14, 15: 7}, shorter)
    print("23-point example, intersection size -> frequency", sorted(shorter.items()))


if __name__ == "__main__":
    marks()
    moment()
    example()
