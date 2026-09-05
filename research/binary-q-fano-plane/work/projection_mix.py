"""Verify an explicit mixed determinant cover and optionally test its lifts.

The cover uses det=1 planes meeting H={x_3=0} in binary dimension 1,
and det=omega planes meeting H in binary dimension 2.
This is a quotient cover, not a construction of a q-Fano plane.
"""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import tempfile
import time

from alpha_projection import determinant, run_solver, scale
from finite_geometry import enumerate_subspaces, reduced_basis, span_vectors


def intersection_dimension(basis):
    """Dimension of the binary subspace intersected with H={x_3=0}."""
    count = sum(v < 16 for v in span_vectors(basis))
    assert count and count & (count - 1) == 0
    return count.bit_length() - 1


def build_cover():
    spread = tuple(sorted({reduced_basis((v, scale(v, 2)), 6) for v in range(1, 64)}))
    excluded = set(spread)
    lines = tuple(line for line in enumerate_subspaces(6, 2) if line not in excluded)
    assert len(spread) == 21 and len(lines) == 630
    candidates = tuple(b for b in enumerate_subspaces(6, 3) if determinant(b))
    assert Counter(map(determinant, candidates)) == {1: 360, 2: 360, 3: 360}
    parts = Counter((determinant(b), intersection_dimension(b)) for b in candidates)
    assert parts == {(a, k): 240 if k == 1 else 120
                     for a in (1, 2, 3) for k in (1, 2)}
    selected = tuple(b for b in candidates if
                     (determinant(b), intersection_dimension(b)) in ((1, 1), (2, 2)))
    removed = tuple(b for b in candidates if
                    (determinant(b), intersection_dimension(b)) == (1, 2))
    added = tuple(b for b in candidates if
                  (determinant(b), intersection_dimension(b)) == (2, 2))
    index = {line: i for i, line in enumerate(lines)}
    incidence_parts = [Counter() for _ in lines]
    for basis in candidates:
        points = set(span_vectors(basis)) - {0}
        contained = {reduced_basis(pair, 6) for pair in combinations(points, 2)}
        assert len(contained) == 7 and contained.isdisjoint(spread)
        for line in contained:
            incidence_parts[index[line]][determinant(basis), intersection_dimension(basis)] += 1
    expected = {0: (4, 0), 1: (2, 2), 2: (0, 4)}
    for line, count in zip(lines, incidence_parts):
        assert all(tuple(count[a, k] for k in (1, 2)) == expected[intersection_dimension(line)]
                   for a in (1, 2, 3))

    # Verify the selected cover independently from point triples.
    count = Counter()
    for basis in selected:
        points = set(span_vectors(basis)) - {0}
        count.update({tuple(sorted((u, v, u ^ v))) for u, v in combinations(points, 2)})
    required = {tuple(sorted(set(span_vectors(line)) - {0})) for line in lines}
    assert len(selected) == 360 and len(set(selected)) == 360
    assert set(count) == required and set(count.values()) == {4}

    # Build graph-functional coordinates for the optional lift problem.
    incidence = [[] for _ in lines]
    for j, basis in enumerate(selected):
        coordinates = {}
        for mask in range(1, 8):
            vector = 0
            for k, unit in enumerate(basis):
                if mask >> k & 1:
                    vector ^= unit
            coordinates[vector] = mask
        contained = {reduced_basis(pair, 6) for pair in combinations(coordinates, 2)}
        for line in contained:
            incidence[index[line]].append((j, coordinates[line[0]], coordinates[line[1]]))
    assert set(map(len, incidence)) == {4}
    second = reduced_basis((scale(v, 2) for v in selected[0]), 6)
    fixed = (0, selected.index(second))
    assert set(span_vectors(selected[0])) & set(span_vectors(second)) == {0}
    report = {
        "scope": "explicit projected cover; lifting is a separate problem",
        "field_polynomial_binary": "111", "omega_encoding": 2,
        "coordinate_encoding": "x_1 + (x_2 << 2) + (x_3 << 4), each x_i in {0,1,omega,omega+1}",
        "H_binary_basis": [1, 2, 4, 8],
        "selection_rule": "det=1 and dim(U cap H)=1, or det=omega and dim(U cap H)=2",
        "status": "mixed projected cover exactly verified",
        "plane_count": len(selected), "line_count": len(lines), "line_multiplicity": 4,
        "determinant_histogram": dict(sorted(Counter(map(determinant, selected)).items())),
        "trade_volume": len(removed),
        "line_intersection_histogram": dict(sorted(Counter(map(intersection_dimension, lines)).items())),
        "per_fiber_incidence_by_line_intersection_dimension": expected,
        "normalized_plane_indices": list(fixed),
        "normalized_plane_bases": [list(selected[j]) for j in fixed],
        "planes": [list(b) for b in selected],
        "removed_det1": [list(b) for b in removed],
        "added_det2": [list(b) for b in added],
    }
    return selected, spread, incidence, fixed, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solve-seconds", type=int, default=0)
    args = parser.parse_args()
    if not 0 <= args.solve_seconds <= 30:
        parser.error("--solve-seconds must be in [0, 30]")
    started = time.monotonic()
    selected, spread, incidence, fixed, report = build_cover()
    out = Path(__file__).parent / "data"
    out.mkdir(parents=True, exist_ok=True)
    report["elapsed_seconds"] = time.monotonic() - started
    (out / "projection-mix.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: v for k, v in report.items()
                      if k not in ("planes", "removed_det1", "added_det2")}, indent=2), flush=True)
    if args.solve_seconds:
        with tempfile.TemporaryDirectory(prefix="projection-mix-lift-", dir="/private/tmp") as tmp:
            lift = run_solver(selected, spread, incidence, fixed, args.solve_seconds, Path(tmp))
            for path in Path(tmp).iterdir():
                path.replace(out / path.name.replace("alpha-projection-det1", "projection-mix-lift"))
        if lift["status"] == "UNSAT_VERIFIED for determinant-class construction family":
            lift["status"] = "UNSAT_VERIFIED for this mixed projected cover"
        if "sha256" in lift:
            lift["sha256"] = {name.replace("alpha-projection-det1", "projection-mix-lift"): digest
                              for name, digest in lift["sha256"].items()}
        lift["scope"] = "only this 240 det1 + 120 detomega projected cover"
        lift["projection_witness"] = "projection-mix.json"
        lift["normalized_plane_indices"] = list(fixed)
        lift["normalized_plane_bases"] = [list(selected[j]) for j in fixed]
        (out / "projection-mix-lift.json").write_text(json.dumps(lift, indent=2) + "\n")
        print(json.dumps(lift, indent=2), flush=True)


if __name__ == "__main__":
    main()
