"""Exhaust the tiny binary solid obstruction using only the standard library.

Run from the research unit: uv run work/spread_obstruction.py
No hypothetical q-Fano plane or classification theorem is assumed here.
"""

import json
from collections import Counter
from itertools import combinations


def rank(vectors):
    basis = {}
    for value in vectors:
        while value:
            pivot = value.bit_length() - 1
            if pivot in basis:
                value ^= basis[pivot]
            else:
                basis[pivot] = value
                break
    return len(basis)


def main():
    lines = sorted({tuple(sorted((x, y, x ^ y))) for x in range(1, 16)
                    for y in range(x + 1, 16)})
    assert len(lines) == 35
    point_masks = [sum(1 << (p - 1) for p in line) for line in lines]
    spreads = []

    def extend(chosen, covered):
        if covered == (1 << 15) - 1:
            spreads.append(tuple(sorted(chosen)))
            return
        point = next(p for p in range(15) if not (covered >> p) & 1)
        for i, mask in enumerate(point_masks):
            if (mask >> point) & 1 and not covered & mask:
                extend(chosen + [i], covered | mask)

    extend([], 0)
    spreads.sort()
    assert len(spreads) == len(set(spreads)) == 56
    spread_masks = [sum(1 << i for i in spread) for spread in spreads]
    pencil_histogram = Counter()
    pencil_rank_histogram = Counter()
    witness = {}
    for indices in combinations(range(56), 3):
        a, b, c = (spread_masks[i] for i in indices)
        if a & b or a & c or b & c:
            continue
        selected = [i for j in indices for i in spreads[j]]
        pencil_points = [p for p in range(1, 16)
                         if rank([v for i in selected if p in lines[i]
                                  for v in lines[i]]) == 3]
        pencil_histogram[len(pencil_points)] += 1
        pencil_rank_histogram[rank(pencil_points)] += 1
        assert rank(pencil_points) <= 3
        witness.setdefault(len(pencil_points), {
            "spreads": [[lines[i] for i in spreads[j]] for j in indices],
            "pencil_points": pencil_points,
        })
    assert 15 not in pencil_histogram

    def alternating(x, y):
        return ((x & 1) * ((y >> 1) & 1)
                + ((x >> 1) & 1) * (y & 1)
                + ((x >> 2) & 1) * ((y >> 3) & 1)
                + ((x >> 3) & 1) * ((y >> 2) & 1)) % 2

    isotropic = {i for i, line in enumerate(lines)
                 if alternating(line[0], line[1]) == 0}
    symplectic_spreads = [s for s in spreads if set(s) <= isotropic]
    intersections = Counter(len(set(a) & set(b))
                            for a, b in combinations(symplectic_spreads, 2))
    assert len(isotropic) == 15
    assert len(symplectic_spreads) == 6
    assert intersections == {1: 15}
    cube = list(range(8, 16))
    independent_cube_quadruples = sum(rank(c) == 4
                                      for c in combinations(cube, 4))
    assert independent_cube_quadruples == 56
    result = {
        "ambient_dimension": 4,
        "line_count": len(lines),
        "spread_count": len(spreads),
        "disjoint_spread_triple_count": sum(pencil_histogram.values()),
        "pencil_point_histogram": dict(sorted(pencil_histogram.items())),
        "pencil_span_dimension_histogram": dict(sorted(pencil_rank_histogram.items())),
        "independent_quadruples_in_affine_cube": independent_cube_quadruples,
        "witness_by_pencil_count": witness,
        "symplectic_line_count": len(isotropic),
        "symplectic_spread_count": len(symplectic_spreads),
        "symplectic_spread_pair_intersection_histogram": dict(intersections),
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
