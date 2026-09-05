"""Verify focal-defect normal forms and the exact Boolean Fourier lift.

Standard library only. Default checks are finite and deterministic; they do not
solve the q-Fano existence problem. --emit-smt exports one exact focal subproblem
without assuming an automorphism of the unknown block configuration.
"""
from __future__ import annotations
import argparse
from collections import Counter, deque
from itertools import combinations, product
import json
from pathlib import Path


def parity(a: int, b: int) -> int:
    return (a & b).bit_count() & 1


def symplectic(a: int, b: int) -> int:
    return parity(((a & 5) << 1) | ((a & 10) >> 1), b)


def span(basis) -> frozenset[int]:
    values = {0}
    for v in basis:
        values |= {x ^ v for x in tuple(values)}
    return frozenset(values)


def binary_rank(rows) -> int:
    pivots = {}
    for row in rows:
        while row:
            p = row.bit_length() - 1
            if p not in pivots:
                pivots[p] = row
                break
            row ^= pivots[p]
    return len(pivots)


LINEAR = [sum(((x >> i) & 1) << (x - 1) for x in range(1, 16)) for i in range(4)]
POSITIONS = [x for x in range(1, 16) if x & (x - 1)]


def normal(h: int) -> int:
    """Unique representative modulo linear functions, zero on the four units."""
    for i in range(4):
        if (h >> ((1 << i) - 1)) & 1:
            h ^= LINEAR[i]
    return h


def action(h: int, permutation: tuple[int, ...]) -> int:
    return normal(sum(((h >> (px - 1)) & 1) << (x - 1)
                      for x, px in enumerate(permutation, 1)))


def anf(h: int) -> list[int]:
    values = [0] + [(h >> (x - 1)) & 1 for x in range(1, 16)]
    for i in range(4):
        for x in range(16):
            if x & (1 << i):
                values[x] ^= values[x ^ (1 << i)]
    return [x for x in range(1, 16) if values[x]]


def symplectic_group() -> set[tuple[int, ...]]:
    """Enumerate via symplectic bases, independently of transvections."""
    group = set()
    for u in range(1, 16):
        for v in range(1, 16):
            if symplectic(u, v) != 1:
                continue
            orthogonal = [w for w in range(1, 16)
                          if not symplectic(u, w) and not symplectic(v, w)]
            assert len(orthogonal) == 3
            for w in orthogonal:
                for z in orthogonal:
                    if symplectic(w, z) != 1:
                        continue
                    basis = (u, v, w, z)
                    image = []
                    for x in range(1, 16):
                        y = 0
                        for i, b in enumerate(basis):
                            if x & (1 << i):
                                y ^= b
                        image.append(y)
                    perm = tuple(image)
                    assert len(set(perm)) == 15
                    assert all(symplectic(x, y) == symplectic(perm[x-1], perm[y-1])
                               for x in range(1, 16) for y in range(1, 16))
                    group.add(perm)
    assert len(group) == 720
    return group


def orbit_check() -> dict:
    transvections = [tuple(x ^ (v if symplectic(x, v) else 0)
                            for x in range(1, 16)) for v in range(1, 16)]
    group = symplectic_group()
    assert set(transvections) <= group
    remaining = {normal(h) for h in range(1 << 15)}
    assert len(remaining) == 2048
    orbits = []
    while remaining:
        root = min(remaining)
        seen, queue = {root}, deque([root])
        remaining.remove(root)
        while queue:
            h = queue.popleft()
            for perm in transvections:
                nh = action(h, perm)
                if nh not in seen:
                    seen.add(nh)
                    queue.append(nh)
                    remaining.remove(nh)
        # Independent whole-group check, not merely generator closure.
        assert seen == {action(root, perm) for perm in group}
        terms = anf(root)
        orbits.append({"mask": root, "size": len(seen), "anf_monomial_masks": terms,
                       "degree": max((v.bit_count() for v in terms), default=0)})
    # Burnside's lemma: count fixed vectors by eleven-dimensional linear algebra.
    for orbit in orbits:
        normals = {p: focal_normal(orbit["mask"], p) for p in range(1, 32)}
        assert len(set(normals.values())) == 31 and all(normals.values())
        assert all(not parity(normals[p], p) for p in normals)
        assert all(parity(normals[p], q) == parity(normals[q], p)
                   for p in normals for q in normals)
    fixed_distribution = Counter()
    for perm in group:
        columns = []
        for i, x in enumerate(POSITIONS):
            image = action(1 << (x - 1), perm)
            coordinate = sum(((image >> (y - 1)) & 1) << j
                             for j, y in enumerate(POSITIONS))
            columns.append(coordinate ^ (1 << i))
        fixed_distribution[1 << (11 - binary_rank(columns))] += 1
    fixed_sum = sum(n * count for n, count in fixed_distribution.items())
    assert fixed_sum % 720 == 0
    assert fixed_sum // 720 == len(orbits) == 32
    assert sum(o["size"] for o in orbits) == 2048
    return {"group_order": 720, "quotient_size": 2048, "orbit_count": 32,
            "orbit_degree_distribution": dict(sorted(Counter(o["degree"] for o in orbits).items())),
            "burnside_fixed_sum": fixed_sum,
            "burnside_fixed_distribution": dict(sorted(fixed_distribution.items())),
            "orbits": orbits}


def elementary(bits, degree: int) -> int:
    coefficients = [1] + [0] * degree
    for b in bits:
        for j in range(degree, 0, -1):
            coefficients[j] ^= b & coefficients[j - 1]
    return coefficients[degree]


def lift_check() -> dict:
    checked, quadratic_false_positives = 0, Counter()
    for k in range(6):
        for bits in product((0, 1), repeat=2 * k):
            exact = sum(bits) == k
            low = elementary(bits, 1) == (k & 1)
            mid = elementary(bits, 2) == ((k >> 1) & 1)
            high = elementary(bits, 4) == ((k >> 2) & 1)
            assert exact == (low and mid and high)
            if low and mid and not exact:
                quadratic_false_positives[k] += 1
            if k <= 3:
                assert exact == (low and mid)
            checked += 1
    assert checked == 1365
    return {"exhaustive_assignments": checked,
            "quadratic_false_positive_count_by_k": dict(quadratic_false_positives)}


def gf64_multiply(a: int, b: int) -> int:
    result = 0
    while b:
        if b & 1:
            result ^= a
        b >>= 1
        a <<= 1
        if a & 64:
            a ^= 67
    return result


def canonical_affine_check() -> dict:
    # Same coordinate convention and seed as the repository's independent_probe.py.
    powers = [1]
    for _ in range(62):
        powers.append(gf64_multiply(powers[-1], 2))
    assert len(set(powers)) == 63 and gf64_multiply(powers[-1], 2) == 1
    seed = span((1, 2, 16)) - {0}
    orbit = [frozenset(gf64_multiply(p, s) for s in seed) for p in powers]
    assert len(set(orbit)) == 63
    assert all(len(a & b) <= 1 for a, b in combinations(orbit, 2))
    blocks = [orbit[j + 7 * k] for j in range(5) for k in range(9)]
    assert len(blocks) == 45
    assert all(sum(p in b for b in blocks) == 5 for p in range(1, 64))
    lines = {frozenset((p, q, p ^ q)) for p, q in combinations(range(1, 64), 2)}
    residual = sorted((l for l in lines if not any(l <= b for b in blocks)), key=lambda l: tuple(sorted(l)))
    assert len(lines) == 651 and len(residual) == 336
    complements = []
    for line in residual:
        generated, basis = set(line) | {0}, []
        for i in range(6):
            e = 1 << i
            if e not in generated:
                basis.append(e)
                generated |= {v ^ e for v in tuple(generated)}
        assert len(basis) == 4 and len(generated) == 64
        complements.append(basis)
    rows, k_histogram, particular_weights = [], Counter(), []
    for a in range(1, 64):
        internal = [b for b in blocks if all(not parity(a, p) for p in b)]
        assert len(internal) == 5
        for d in range(1, 64):
            if parity(a, d):
                continue
            k = 5 - sum(d in b for b in internal)
            k_histogram[k] += 1
            incident = [j for j, l in enumerate(residual)
                        if d in l and all(not parity(a, p) for p in l)]
            assert len(incident) == 2 * k
            row = 0
            terms = []
            for j in incident:
                term = sum(parity(a, e) << (4 * j + i)
                           for i, e in enumerate(complements[j]))
                row ^= term
                terms.append(term)
            rows.append((row, k & 1))
            particular_weights.append((k, terms))
    pivots = {}
    for row, rhs in rows:
        while row:
            p = row.bit_length() - 1
            if p not in pivots:
                pivots[p] = row, rhs
                break
            old, val = pivots[p]
            row, rhs = row ^ old, rhs ^ val
        assert row or not rhs
    solution = 0
    for p, (row, rhs) in sorted(pivots.items()):
        if parity(row, solution) != rhs:
            solution ^= 1 << p
    assert all(parity(row, solution) == rhs for row, rhs in rows)
    integer_failures = quadratic_failures = quartic_failures = 0
    for k, terms in particular_weights:
        bits = [parity(term, solution) for term in terms]
        integer_failures += sum(bits) != k
        quadratic_failures += elementary(bits, 2) != ((k >> 1) & 1)
        quartic_failures += elementary(bits, 4) != ((k >> 2) & 1)
    assert len(rows) == 1953 and len(pivots) == 749
    assert integer_failures == 1366
    return {"variables_before_elimination": 1344, "parity_rank": len(pivots),
            "free_variables": 1344 - len(pivots), "balance_rows": len(rows),
            "k_histogram": dict(sorted(k_histogram.items())),
            "rows_needing_quartic_beyond_parity_and_quadratic": sum(v for k, v in k_histogram.items() if k >= 4),
            "particular_solution_integer_failures": integer_failures,
            "particular_solution_quadratic_failures": quadratic_failures,
            "particular_solution_quartic_failures": quartic_failures}


def planes_six() -> list[frozenset[int]]:
    planes = {span(basis) - {0} for basis in combinations(range(1, 64), 3)}
    planes = sorted((p for p in planes if len(p) == 7), key=lambda p: tuple(sorted(p)))
    assert len(planes) == 1395
    return planes


def focal_normal(h: int, p: int) -> int:
    """H=(Q,r,e), with r=16 and e=32. Return the covector as a bit mask."""
    q, s = p & 15, (p >> 4) & 1
    value = ((h >> (q - 1)) & 1) if q else 0
    return ((q & 5) << 1) | ((q & 10) >> 1) | ((s ^ value) << 5)


def emit_smt(h: int, path: Path, target: int) -> dict:
    if not 0 <= h < 32768 or not 1 <= target <= 31:
        raise ValueError("mask must be in 0..32767 and target in 1..31")
    planes = planes_six()
    lines = sorted({frozenset((p, q, p ^ q)) for p, q in combinations(range(1, 64), 2)}, key=lambda l: tuple(sorted(l)))
    assert all(focal_normal(h, p) and not parity(focal_normal(h, p), p) for p in range(1, 32))
    assert len({focal_normal(h, p) for p in range(1, 32)}) == 31
    def total(names):
        return "(+ " + " ".join(f"(ite {name} 1 0)" for name in names) + ")"
    text = ["; Exact focal-completion subproblem; no automorphism imposed.",
            "; UNSAT requires an independently checked proof before exclusion.",
            "(set-logic QF_LIA)"]
    text += [f"(declare-fun b{i} () Bool)" for i in range(len(planes))]
    text += [f"(declare-fun t{p} () Bool)" for p in range(1, 32)]
    for p in range(1, 64):
        incident = [f"b{i}" for i, b in enumerate(planes) if p in b]
        assert len(incident) == 155
        text.append(f"(assert (= {total(incident)} 5))")
    for line in lines:
        incident = [f"b{i}" for i, b in enumerate(planes) if line <= b]
        assert len(incident) == 15
        text.append(f"(assert (<= {total(incident)} 1))")
    forbidden = 0
    for p in range(1, 32):
        normal_p = focal_normal(h, p)
        for i, block in enumerate(planes):
            if p in block and any(parity(normal_p, x) for x in block):
                text.append(f"(assert (or (not t{p}) (not b{i})))")
                forbidden += 1
    text.append(f"(assert (>= {total([f't{p}' for p in range(1, 32)])} {target}))")
    text.append("(check-sat)")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(text) + "\n")
    return {"path": str(path), "mask": h, "target": target, "block_variables": 1395,
            "focal_markers": 31, "forbidden_incidence_clauses": forbidden,
            "note": "encoding generated, not solved"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--emit-smt", type=Path)
    parser.add_argument("--mask", type=int, default=4)
    parser.add_argument("--target", type=int, default=20)
    args = parser.parse_args()
    if args.emit_smt:
        result = emit_smt(args.mask, args.emit_smt, args.target)
    else:
        result = {"focal_defect": orbit_check(), "boolean_lift": lift_check(),
                  "canonical_affine_configuration": canonical_affine_check()}
    data = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(data)
    print(data, end="")


if __name__ == "__main__":
    main()
