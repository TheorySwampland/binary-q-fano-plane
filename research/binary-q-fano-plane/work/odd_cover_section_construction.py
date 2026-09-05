"""Construct a regular 45-plane section containing the repair ruling.

No solver is called. The complete primary and adder assignment is checked
against the previously frozen local CNF, and all geometric incidences are
checked directly. This does not construct a seven-dimensional design.
"""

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
import odd_cover_template as template


WORK = Path(__file__).resolve().parent
DATA = WORK / "data"
MAP_COLUMNS = ((4, 6, 0), (1, 2, 1), (5, 4, 1))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def point_set(basis):
    values = {0}
    for vector in basis:
        values |= {v ^ vector for v in values}
    assert len(values) == 1 << len(basis)
    return values - {0}


def line_count(blocks):
    counts = Counter()
    for basis in blocks:
        points = point_set(basis)
        lines = {tuple(sorted((x, y, x ^ y))) for x, y in combinations(points, 2)}
        assert len(lines) == 7
        counts.update(lines)
    return counts


def linear(columns, value):
    answer = 0
    for i, column in enumerate(columns):
        if value & (1 << i):
            answer ^= column
    return answer


def construct():
    previous_path = DATA / "odd-cover-template.json"
    previous = json.loads(previous_path.read_text())
    prescribed = [tuple(b) for b in previous["added_blocks"]]
    assert len(prescribed) == 14
    linear_blocks, linear_labels = [], []
    for p in range(1, 8):
        c = next(c for c in range(8) if template.quadratic(c | (p << 3)))
        basis = geometry.reduced_basis([template.wedge(p, e) for e in (1, 2, 4)] + [c | (p << 3)])
        linear_blocks.append(basis)
        linear_labels.append({"quotient_point": p, "chosen_first_coordinate": c, "basis": basis})
    graph_blocks, graph_labels = [], []
    for index, columns in enumerate(MAP_COLUMNS, 1):
        for t in range(8):
            basis = geometry.reduced_basis((e << 3) ^ linear(columns, e) ^ template.wedge(t, e)
                                           for e in (1, 2, 4))
            graph_blocks.append(basis)
            graph_labels.append({"quadratic_index": index, "alternating_parameter": t, "basis": basis})
    blocks = prescribed + linear_blocks + graph_blocks
    assert len(blocks) == len(set(blocks)) == 45
    assert all(len(b) == 3 and all(0 < v < 64 for v in b) for b in blocks)
    assert (1, 2, 4) not in blocks
    points = [point_set(b) for b in blocks]
    degree = Counter(p for ps in points for p in ps)
    assert degree == Counter({p: 5 for p in range(1, 64)})
    lines = line_count(blocks)
    assert len(lines) == 315 and set(lines.values()) == {1}
    pair_histogram = Counter(len(a & b) for a, b in combinations(points, 2))
    assert set(pair_histogram) <= {0, 1}
    all_lines = {tuple(sorted((x, y, x ^ y))) for x, y in combinations(range(1, 64), 2)}
    assert len(all_lines) == 651
    uncovered = sorted(all_lines - lines.keys())
    assert len(uncovered) == 336
    assert all(len(point_set(a) & point_set(b)) == 1 for a, b in combinations(prescribed, 2))

    zero_sets = [[p for p in range(1, 8) if not template.quadratic(linear(c, p) | (p << 3))]
                 for c in MAP_COLUMNS]
    assert sorted(p for values in zero_sets for p in values) == list(range(1, 8))
    assert sorted(map(len, zero_sets)) == [1, 3, 3]
    singular_histogram = Counter(sum(template.quadratic(p) == 0 for p in ps) for ps in points)
    assert singular_histogram == {7: 14, 3: 23, 1: 8}
    focal = []
    for p in range(1, 64):
        star_basis = geometry.reduced_basis(v for b, ps in zip(blocks, points) if p in ps for v in b)
        assert len(star_basis) in (5, 6)
        if len(star_basis) == 5:
            focal.append(p)
    hyperplane_counts = [sum(all((normal & v).bit_count() % 2 == 0 for v in b) for b in blocks)
                         for normal in range(1, 64)]
    assert set(hyperplane_counts) == {5}

    odd_blocks = linear_blocks + graph_blocks + [tuple(b) for b in previous["removed_blocks"]]
    assert len(odd_blocks) == len(set(odd_blocks)) == 47
    odd_lines = line_count(odd_blocks)
    defect_lines = set(line_count([(1, 2, 4)]))
    assert set(odd_lines) == set(lines)
    assert all(odd_lines[line] == 1 + 2 * (line in defect_lines) for line in lines)
    assert Counter(odd_lines.values()) == {1: 308, 3: 7}
    return {
        "status": "PASS: explicit regular 45-plane local section; no global design",
        "ambient_dimension": 6, "support_basis_in_dimension_seven": [1, 2, 4, 8, 16, 32],
        "blocks": blocks, "prescribed_fourteen": prescribed,
        "seven_linear_restriction_blocks": linear_labels,
        "graph_blocks": graph_labels, "map_columns": MAP_COLUMNS,
        "quadratic_zero_sets_in_nonzero_F": zero_sets,
        "point_degrees": [degree[p] for p in range(1, 64)],
        "pair_intersection_point_histogram": dict(sorted(pair_histogram.items())),
        "singular_point_count_per_block_histogram": dict(sorted(singular_histogram.items())),
        "covered_line_count": len(lines), "uncovered_lines": uncovered,
        "focal_points": focal, "five_flat_contained_block_counts": hyperplane_counts,
        "local_47_block_odd_cover_section": odd_blocks,
        "local_47_line_multiplicity_histogram": {"1": 308, "3": 7},
        "local_47_has_same_uncovered_lines": True,
        "full_381_design_constructed": False, "full_383_odd_cover_constructed": False,
        "source_sha256": digest(Path(__file__)),
        "geometry_source_sha256": digest(Path(geometry.__file__)),
        "template_source_sha256": digest(Path(template.__file__)),
        "template_input_sha256": digest(previous_path),
    }


def assign_and_check_cnf(blocks):
    geometry_path = DATA / "odd-cover-section.geometry.json"
    counter_path = DATA / "odd-cover-section.counter.json"
    cnf_path = DATA / "odd-cover-section.cnf"
    model_geometry = json.loads(geometry_path.read_text())
    counter = json.loads(counter_path.read_text())
    selected = set(map(tuple, blocks))
    assignment = {i: int(tuple(b) in selected) for i, b in enumerate(model_geometry["plane_bases"], 1)}
    assert sum(assignment.values()) == 45 and len(assignment) == 1395
    for pc in counter["point_counters"]:
        assert sum(assignment[v] for v in pc["input_variables"]) == 5
        for gate in pc["gates"]:
            assert gate[-2] not in assignment and gate[-1] not in assignment
            total = sum(assignment[v] for v in gate[:-2])
            assignment[gate[-2]], assignment[gate[-1]] = total % 2, total // 2
    assert set(assignment) == set(range(1, 20296))
    count = 0
    with cnf_path.open() as handle:
        assert handle.readline().strip() == "p cnf 20295 199851"
        for line in handle:
            literals = list(map(int, line.split()))
            assert literals[-1] == 0
            assert all(0 < abs(v) <= 20295 for v in literals[:-1])
            assert any(assignment[abs(v)] == (v > 0) for v in literals[:-1]), count
            count += 1
    assert count == 199851
    signed = [str(v if assignment[v] else -v) for v in range(1, 20296)]
    model_text = "s SATISFIABLE\n" + "".join("v " + " ".join(signed[i:i + 32]) + " 0\n"
                                             for i in range(0, len(signed), 32))
    return model_text, {
        "status": "PASS: complete explicit assignment satisfies every frozen original CNF clause",
        "assigned_variables": 20295, "checked_clauses": count,
        "selected_primary_planes": 45, "solver_called": False,
        "model_sha256": sha256(model_text.encode()).hexdigest(),
        "source_sha256": digest(Path(__file__)),
        "input": {p.name: {"bytes": p.stat().st_size, "sha256": digest(p)}
                  for p in (geometry_path, counter_path, cnf_path)},
        "scope": "Local six-dimensional section only; neither a 381-block design nor a 383-block ambient odd cover.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-prefix", type=Path, required=True)
    args = parser.parse_args()
    paths = [Path(str(args.output_prefix) + suffix) for suffix in (".json", ".model", ".validation.json")]
    if any(p.exists() for p in paths):
        raise FileExistsError("All output paths must be fresh")
    resource.setrlimit(resource.RLIMIT_CPU, (1, 2))
    signal.alarm(3)
    cpu, wall = process_time(), monotonic()
    result = construct()
    model, validation = assign_and_check_cnf(result["blocks"])
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    assert peak < 100_000_000
    elapsed = {"cpu_seconds": process_time() - cpu, "wall_seconds": monotonic() - wall,
               "peak_rss_bytes": peak}
    result.update(elapsed)
    validation.update(elapsed)
    for path, contents in zip(paths, (json.dumps(result, indent=2) + "\n", model,
                                     json.dumps(validation, indent=2) + "\n")):
        with path.open("x") as handle:
            handle.write(contents)
    signal.alarm(0)
    print(json.dumps({"status": result["status"], "local_cnf": validation["status"],
                      "focal_points": result["focal_points"], **elapsed}))


if __name__ == "__main__":
    main()
