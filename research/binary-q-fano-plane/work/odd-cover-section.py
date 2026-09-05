"""Prepare one regular six-dimensional section with fourteen forced generators.

All 1395 binary planes are candidates. Each line has at most one owner and
each nonzero point belongs to exactly five selected planes. The fixed fourteen
generators are included and the omitted plane B is excluded. This module never
starts a SAT solver. A later SAT model can be checked as an explicit 45-plane
regular section, which is only a necessary local object for a global repair.
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import resource
import sys
from time import monotonic, process_time

import finite_geometry as geometry_library
from finite_geometry import build_geometry, enumerate_subspaces, reduced_basis, span_vectors
import global_cover as counter_library
from global_cover import CounterEncoder, check_adder, clauses_hold


DATA = Path(__file__).resolve().parent / "data"
PREFIX = DATA / "odd-cover-section"
MEMORY_LIMIT = 300_000_000
CPU_LIMIT = 2


def file_hash(path):
    return sha256(path.read_bytes()).hexdigest()


def save_json(path, data, *, compact=False):
    path.write_text(json.dumps(data, indent=None if compact else 2,
                               separators=(",", ":") if compact else None) + "\n")


def wedge(t, x):
    """Coordinates in the basis (e1^e2, e1^e3, e2^e3) of Lambda^2(F2^3)."""
    t0, t1, t2 = ((t >> i) & 1 for i in range(3))
    x0, x1, x2 = ((x >> i) & 1 for i in range(3))
    return ((t0 * x1 ^ t1 * x0)
            | ((t0 * x2 ^ t2 * x0) << 1)
            | ((t1 * x2 ^ t2 * x1) << 2))


def quadric(vector):
    b, f = vector & 7, vector >> 3
    return (((b >> 0) & 1) * ((f >> 2) & 1)
            ^ ((b >> 1) & 1) * ((f >> 1) & 1)
            ^ ((b >> 2) & 1) * ((f >> 0) & 1))


def forced_generators():
    generators = []
    for u, v in enumerate_subspaces(3, 2):
        space = set(span_vectors((u, v)))
        outside = next(t for t in range(1, 8) if t not in space)
        p = wedge(u, v)
        for t in (0, outside):
            basis = reduced_basis((p, (u << 3) ^ wedge(t, u),
                                   (v << 3) ^ wedge(t, v)), n=6)
            assert len(basis) == 3
            generators.append({"W_basis": [u, v], "coset_representative": t,
                               "vertical_point": p, "plane_basis": list(basis)})
    assert len(generators) == 14
    assert len({tuple(item["plane_basis"]) for item in generators}) == 14
    return generators


def prepare(prefix=PREFIX):
    started, cpu_started = monotonic(), process_time()
    if any(prefix.parent.glob(prefix.name + ".*")):
        raise FileExistsError("Preserve existing prepared files; no overwrite or solver launch")
    checks = check_adder()
    geometry = build_geometry(6)
    assert len(geometry.plane_basis) == 1395 and len(geometry.line_basis) == 651
    plane_index = {basis: i for i, basis in enumerate(geometry.plane_basis, 1)}
    line_rows = [[] for _ in geometry.line_basis]
    point_rows = [[] for _ in range(64)]
    for variable, line_ids in enumerate(geometry.plane_lines, 1):
        assert len(line_ids) == 7
        for line in line_ids:
            line_rows[line].append(variable)
        for point in span_vectors(geometry.plane_basis[variable - 1])[1:]:
            point_rows[point].append(variable)
    assert Counter(map(len, line_rows)) == {15: 651}
    assert Counter(map(len, point_rows[1:])) == {155: 63}

    generators = forced_generators()
    forced = [plane_index[tuple(item["plane_basis"])] for item in generators]
    excluded = plane_index[(1, 2, 4)]
    assert excluded not in forced
    family_masks = [geometry.plane_mask[i - 1] for i in (*forced, excluded)]
    assert all((a & b).bit_count() == 1 for a, b in combinations(family_masks, 2))
    assert sum(quadric(v) == 0 for v in range(1, 64)) == 35
    assert all(quadric(v) == 0 for i in (*forced, excluded)
               for v in span_vectors(geometry.plane_basis[i - 1]))

    clauses = [(-a, -b) for row in line_rows for a, b in combinations(row, 2)]
    line_clause_count = len(clauses)
    assert line_clause_count == 68355 and len(set(clauses)) == line_clause_count
    fixed_units = [(variable,) for variable in forced] + [(-excluded,)]
    clauses.extend(fixed_units)

    variables = 1395
    counters = []
    gate_counts = Counter()
    boundary_checks = []
    for point in range(1, 64):
        encoder = CounterEncoder(point_rows[point])
        encoder.variables = variables
        outputs = encoder.build()
        assert len(outputs) == 8 and encoder.variables == variables + 300
        target = [variable if 5 & (1 << i) else -variable
                  for i, variable in enumerate(outputs)]
        assert len(encoder.clauses) == 2079
        if point == 1:
            for weight in (0, 1, 4, 5, 6, 154, 155):
                assignment = encoder.assignment([i < weight for i in range(155)])
                assert clauses_hold(encoder.clauses, assignment)
                assert sum(int(assignment[v]) << i for i, v in enumerate(outputs)) == weight
                assert clauses_hold([(v,) for v in target], assignment) == (weight == 5)
                boundary_checks.append(weight)
        clauses.extend(encoder.clauses)
        clauses.extend((literal,) for literal in target)
        gate_counts.update(len(gate) - 2 for gate in encoder.gates)
        counters.append({"point": point, "input_variables": point_rows[point],
                         "first_auxiliary_variable": variables + 1,
                         "last_auxiliary_variable": encoder.variables,
                         "gates": encoder.gates, "output_bits_low_first": outputs,
                         "target_unit_literals": target, "target": 5})
        variables = encoder.variables
    assert variables == 20295 and len(clauses) == 199851
    assert gate_counts == {2: 189, 3: 9261}
    assert max(abs(lit) for clause in clauses for lit in clause) == variables

    forced_lines = {line for variable in forced for line in geometry.plane_lines[variable - 1]}
    assert len(forced_lines) == 98
    conflicting = {v for line in forced_lines for v in line_rows[line]} - set(forced)
    assert excluded not in conflicting
    unforced_allowed = set(range(1, 1396)) - set(forced) - conflicting - {excluded}
    forced_degrees = [sum(v in forced for v in row) for row in point_rows[1:]]
    assert Counter(forced_degrees) == {0: 28, 2: 7, 3: 28}
    residual_counts = [{"point": point, "forced_degree": forced_degrees[point - 1],
                        "remaining_target": 5 - forced_degrees[point - 1],
                        "compatible_unforced_candidates": sum(v in unforced_allowed for v in point_rows[point])}
                       for point in range(1, 64)]
    assert process_time() - cpu_started < 1.7

    prefix.parent.mkdir(parents=True, exist_ok=True)
    cnf_path = prefix.with_suffix(".cnf")
    with cnf_path.open("w") as stream:
        stream.write(f"p cnf {variables} {len(clauses)}\n")
        for clause in clauses:
            stream.write(" ".join(map(str, clause)) + " 0\n")
    geometry_record = {
        "ambient_dimension": 6, "plane_bases": geometry.plane_basis,
        "line_bases": geometry.line_basis, "plane_line_indices_zero_based": geometry.plane_lines,
        "line_choice_variables": line_rows, "point_choice_variables_1_through_63": point_rows[1:],
        "primary_variable_convention": "1-based index in plane_bases",
        "B_basis": [1, 2, 4], "excluded_B_variable": excluded,
        "forced_generator_construction": generators, "forced_generator_variables": forced,
        "forced_line_indices_zero_based": sorted(forced_lines),
        "candidates_conflicting_with_forced_generators": sorted(conflicting),
        "unforced_candidates_compatible_with_all_fixed_units": sorted(unforced_allowed),
        "point_residual_count": residual_counts,
        "compatible_candidate_reduction_is_diagnostic_only": True,
    }
    save_json(prefix.with_suffix(".geometry.json"), geometry_record, compact=True)
    save_json(prefix.with_suffix(".counter.json"), {
        "counter_source": "global_cover.CounterEncoder",
        "gate_convention": "2 or 3 input variable IDs followed by parity ID and carry ID",
        "point_counters": counters,
    }, compact=True)
    peak_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)
    assert peak_rss < MEMORY_LIMIT
    report = {
        "status": "prepared, not solved", "solver_started": False,
        "scope": "Six-dimensional regular 45-plane section containing the specified 14 generators of one hyperbolic-quadric ruling and excluding B. A necessary local model for distance-30 repair, not a global design.",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "primary_variables": 1395, "auxiliary_variables": variables - 1395,
        "variables": variables, "cnf_clauses": len(clauses), "native_xor_rows": 0,
        "line_count": 651, "line_candidate_count": 15, "line_at_most_one_clauses": line_clause_count,
        "line_exactly_one_imposed": False, "point_count": 63, "point_candidate_count": 155,
        "point_target": 5, "point_adder_clauses": 63 * 2079, "point_target_units": 63 * 8,
        "forced_positive_units": forced, "forced_negative_unit": -excluded,
        "total_fixed_plane_units": 15, "total_selected_planes_implied_by_point_counts": 45,
        "covered_lines_implied_by_model": 315, "uncovered_lines_implied_by_model": 336,
        "gate_size_histogram": dict(gate_counts), "local_adder_checks": checks,
        "155_input_counter_checked_weights": boundary_checks,
        "forced_degree_histogram": dict(Counter(forced_degrees)),
        "forced_line_count": len(forced_lines), "conflicting_candidate_count": len(conflicting),
        "unforced_compatible_candidate_count": len(unforced_allowed),
        "unforced_candidates_selected_in_any_solution": 31,
        "source_sha256": file_hash(Path(__file__)),
        "counter_source_sha256": file_hash(Path(counter_library.__file__)),
        "geometry_source_sha256": file_hash(Path(geometry_library.__file__)),
        "preparation_cpu_limit_seconds": CPU_LIMIT, "preparation_memory_limit_bytes": MEMORY_LIMIT,
        "peak_rss_bytes": peak_rss,
        "solver_budget_estimate": {
            "recommendation_only_no_run_authorized_here": True,
            "threads": 1, "initial_cpu_seconds": 2, "suggested_total_search_cpu_seconds": 10,
            "proof_check_separate_cpu_seconds": 10, "outer_wall_seconds_including_cleanup": 25,
            "memory_limit_bytes": MEMORY_LIMIT, "proof_file_stop_bytes": 50_000_000,
            "note": "Estimates are based on formula size, not a measured solve. Root coordinates any unique run and proof-check budget. SAT requires the direct 45-plane verifier; UNSAT requires an independent checked proof.",
        },
        "file": {suffix: {"name": prefix.with_suffix(suffix).name,
                          "bytes": prefix.with_suffix(suffix).stat().st_size,
                          "sha256": file_hash(prefix.with_suffix(suffix))}
                 for suffix in (".cnf", ".geometry.json", ".counter.json")},
    }
    report["cpu_seconds"] = process_time() - cpu_started
    report["wall_seconds"] = monotonic() - started
    assert report["cpu_seconds"] < CPU_LIMIT
    save_json(prefix.with_suffix(".encoding.json"), report)
    print(json.dumps(report, indent=2), flush=True)


def verify_candidate(blocks):
    """Direct span, point, and line checks without the SAT incidence tables."""
    assert isinstance(blocks, list) and len(blocks) == 45
    spans, bases = [], []
    for basis in blocks:
        assert len(basis) == 3 and all(type(v) is int and 0 < v < 64 for v in basis)
        span = {0}
        for vector in basis:
            span |= {old ^ vector for old in tuple(span)}
        assert len(span) == 8
        spans.append(span)
        bases.append(reduced_basis(basis, n=6))
    assert len(set(bases)) == 45
    required = {tuple(item["plane_basis"]) for item in forced_generators()}
    assert required <= set(bases) and (1, 2, 4) not in bases
    point_counts = Counter(point for span in spans for point in span if point)
    assert set(point_counts) == set(range(1, 64)) and set(point_counts.values()) == {5}
    line_counts = Counter()
    for span in spans:
        lines = {tuple(sorted((a, b, a ^ b))) for a, b in combinations(span - {0}, 2)}
        assert len(lines) == 7
        line_counts.update(lines)
    assert len(line_counts) == 315 and set(line_counts.values()) == {1}
    assert all(len(a & b) <= 2 for a, b in combinations(spans, 2))
    return {"valid": True, "selected_planes": 45, "forced_generators_included": 14,
            "B_excluded": True, "point_degree_histogram": {5: 63},
            "covered_lines": 315, "uncovered_lines": 336,
            "maximum_line_multiplicity": 1,
            "scope": "regular six-dimensional section only; global repair not verified"}


def verify_model(path, prefix=PREFIX):
    encoding = json.loads(prefix.with_suffix(".encoding.json").read_text())
    for suffix, record in encoding["file"].items():
        assert file_hash(prefix.with_suffix(suffix)) == record["sha256"]
    text = path.read_text()
    assert "s SATISFIABLE" in text
    literals = [int(v) for line in text.splitlines() if line.startswith("v ")
                for v in line.split()[1:] if int(v)]
    assert all(1 <= abs(v) <= encoding["variables"] for v in literals)
    assert len({abs(v) for v in literals}) == len(literals)
    assignment = {abs(v): v > 0 for v in literals}
    clause_count = 0
    for line in prefix.with_suffix(".cnf").read_text().splitlines():
        if line.startswith(("c", "p")) or not line:
            continue
        clause = list(map(int, line.split()))
        assert clause[-1] == 0
        assert any(abs(v) in assignment and assignment[abs(v)] == (v > 0) for v in clause[:-1])
        clause_count += 1
    assert clause_count == encoding["cnf_clauses"]
    geometry = json.loads(prefix.with_suffix(".geometry.json").read_text())
    blocks = [basis for variable, basis in enumerate(geometry["plane_bases"], 1)
              if assignment.get(variable, False)]
    verification = verify_candidate(blocks)
    verification.update(cnf_sha256=encoding["file"][".cnf"]["sha256"],
                        model_sha256=file_hash(path), original_cnf_verified=True)
    save_json(prefix.with_suffix(".candidate.json"), {"blocks": blocks})
    save_json(prefix.with_suffix(".validation.json"), verification)
    print(json.dumps(verification, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-model", type=Path,
                        help="Read and verify an already produced SAT model; never solve")
    args = parser.parse_args()
    if args.verify_model:
        verify_model(args.verify_model)
    else:
        prepare()


if __name__ == "__main__":
    main()
