"""Generate and check the local 16-to-14 odd-cover repair template."""

from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import resource
import signal
from time import monotonic, process_time

import finite_geometry as geometry


def wedge(left: int, right: int) -> int:
    """Coordinates in the basis (e1^e2, e1^e3, e2^e3)."""
    result = 0
    for index, (i, j) in enumerate(((0, 1), (0, 2), (1, 2))):
        value = (((left >> i) & 1) & ((right >> j) & 1)) ^ (
            ((left >> j) & 1) & ((right >> i) & 1)
        )
        result |= value << index
    return result


def quadratic(vector: int) -> int:
    """q(b,x)=b wedge x, where b occupies bits 0..2 and x bits 3..5."""
    b, x = vector & 7, vector >> 3
    return ((b & 1) * ((x >> 2) & 1)) ^ (
        ((b >> 1) & 1) * ((x >> 1) & 1)
    ) ^ (((b >> 2) & 1) * (x & 1))


def lines(basis):
    points = geometry.span_vectors(basis)[1:]
    return {tuple(sorted((a, b, a ^ b))) for a, b in combinations(points, 2)}


def incidence(blocks):
    result = Counter()
    for block in blocks:
        result.update(lines(block))
    return result


def generate():
    b_space = (1, 2, 4)
    graphs = [geometry.reduced_basis((x << 3) ^ wedge(t, x) for x in (1, 2, 4))
              for t in range(8)]
    neighbors = [geometry.reduced_basis([wedge(p, x) for x in (1, 2, 4)] + [p << 3])
                 for p in range(1, 8)]
    new_blocks, new_labels = [], []
    for w in geometry.enumerate_subspaces(3, 2):
        u, v = w
        points = set(geometry.span_vectors(w))
        outside = min(x for x in range(8) if x not in points)
        for t in (0, outside):
            block = geometry.reduced_basis((wedge(u, v), (u << 3) ^ wedge(t, u),
                                             (v << 3) ^ wedge(t, v)))
            new_blocks.append(block)
            new_labels.append({"quotient_basis": w, "coset_representative": t, "basis": block})
    return b_space, graphs, neighbors, new_blocks, new_labels


def check():
    b_space, graphs, neighbors, added, labels = generate()
    left, right = graphs + neighbors, [b_space] + added
    removed = [b_space] + left
    assert len(set(left)) == len(set(right)) == 15 and not set(left) & set(right)
    assert len(set(removed)) == 16 and len(set(added)) == 14
    assert all(len(b) == 3 for b in removed + added)
    singular_planes = [b for b in geometry.enumerate_subspaces(6, 3)
                       if all(quadratic(v) == 0 for v in geometry.span_vectors(b))]
    singular_lines = {tuple(geometry.span_vectors(b)[1:])
                      for b in geometry.enumerate_subspaces(6, 2)
                      if all(quadratic(v) == 0 for v in geometry.span_vectors(b))}
    assert len(singular_planes) == 30 and set(singular_planes) == set(left + right)
    assert len(singular_lines) == 105
    left_count, right_count = incidence(left), incidence(right)
    assert left_count == right_count == Counter({line: 1 for line in singular_lines})
    b_lines = lines(b_space)
    removed_count, added_count = incidence(removed), incidence(added)
    assert set(removed_count) == singular_lines
    assert set(added_count) == singular_lines - b_lines
    all_lines = {tuple(geometry.span_vectors(b)[1:]) for b in geometry.enumerate_subspaces(6, 2)}
    assert len(all_lines) == 651
    assert all(removed_count[line] - added_count[line] == 2 * (line in b_lines)
               for line in all_lines)
    assert set(added_count.values()) == {1}
    assert Counter(removed_count.values()) == Counter({1: 98, 2: 7})
    b_points = set(geometry.span_vectors(b_space))
    assert all(len(set(geometry.span_vectors(g)) & b_points) == 1 for g in graphs)
    assert all(len(set(geometry.span_vectors(g)) & b_points) == 4 for g in neighbors)
    assert all(len(set(geometry.span_vectors(g)) & b_points) == 2 for g in added)
    return {
        "status": "PASS: exact local incidence identity, not a global design",
        "ambient_dimension": 7, "support_basis": [1, 2, 4, 8, 16, 32],
        "defect_basis": b_space,
        "coordinate_convention": "B=Lambda^2(F) uses bits 0,1,2 for e1^e2,e1^e3,e2^e3; F uses bits 3,4,5.",
        "quadratic_form": "q(b,x)=b0*x2+b1*x1+b2*x0 over F2",
        "removed_blocks": removed, "added_blocks": added,
        "graph_blocks_by_t": graphs, "neighbor_blocks_by_nonzero_p": neighbors,
        "added_block_labels": labels,
        "first_ruling": left, "second_ruling": right,
        "all_singular_planes": len(singular_planes), "all_singular_lines": len(singular_lines),
        "checked_ambient_lines_in_support": len(all_lines),
        "removed_line_multiplicity_histogram": {str(k): v for k, v in sorted(Counter(removed_count.values()).items())},
        "added_distinct_lines": len(added_count),
        "line_incidence_difference": "I(removed)-I(added)=2*I(B) on every line; all blocks lie in the six-space",
        "global_consequence": "If a 383-block odd cover with defect B contains all 16 removed blocks, replacing them by these 14 blocks yields a full 381-block design. No such odd cover is supplied.",
        "source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "geometry_source_sha256": sha256(Path(geometry.__file__).read_bytes()).hexdigest(),
        "solver_called": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError("Choose a fresh output filename")
    started, cpu_started = monotonic(), process_time()
    signal.alarm(5)
    try:
        result = check()
    finally:
        signal.alarm(0)
    result.update(cpu_seconds=round(process_time() - cpu_started, 6),
                  wall_seconds=round(monotonic() - started, 6),
                  peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: result[key] for key in ("status", "all_singular_planes", "all_singular_lines",
                                                  "cpu_seconds", "wall_seconds", "peak_rss_bytes")}))


if __name__ == "__main__":
    main()
