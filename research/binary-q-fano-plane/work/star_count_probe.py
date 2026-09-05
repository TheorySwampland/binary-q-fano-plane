"""Bounded SAT check for many degree-five points in a symplectic plane packing.

Only local six-dimensional packing is modeled; this is not a q-Fano search.
All candidate and certificate files use the star-count- prefix.
"""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import combinations
import gzip
import json
from pathlib import Path
import subprocess
import time

from finite_geometry import span_vectors
from symplectic_probe import cardinality, objects, validate_counter, verify_candidate


def build_formula(target: int):
    planes, conflicts = objects()
    conflict_set = {frozenset(pair) for pair in conflicts}
    point_planes = {
        point: tuple(i for i, basis in enumerate(planes, 1)
                     if point in span_vectors(basis))
        for point in range(1, 64)
    }
    assert all(len(indices) == 15 for indices in point_planes.values())
    stars = {
        point: tuple(
            candidate for candidate in combinations(indices, 5)
            if all(frozenset(pair) not in conflict_set
                   for pair in combinations(candidate, 2))
        )
        for point, indices in point_planes.items()
    }
    assert all(len(group) == 6 for group in stars.values())

    clauses = [(-i, -j) for i, j in conflicts]
    variables = len(planes)
    flags = {}
    selectors = {}
    for point in range(1, 64):
        variables += 1
        flags[point] = variables
        selectors[point] = []
        for star in stars[point]:
            variables += 1
            selector = variables
            selectors[point].append(selector)
            clauses.append((-selector, flags[point]))
            clauses.extend((-selector, index) for index in star)
        # A flagged point must have one complete five-plane star.
        clauses.append((-flags[point], *selectors[point]))

    local_count, local_clauses, states = cardinality(63, target)
    relabel = {i: flags[i] for i in range(1, 64)}
    for local in range(64, local_count + 1):
        variables += 1
        relabel[local] = variables
    clauses.extend(
        tuple(relabel[abs(lit)] if lit > 0 else -relabel[-lit] for lit in clause)
        for clause in local_clauses
    )
    return planes, variables, clauses, flags, stars


def check_candidate(blocks, target):
    report = verify_candidate(blocks, 0)
    degrees = Counter()
    for basis in blocks:
        span = {0}
        for vector in basis:
            span |= {old ^ vector for old in tuple(span)}
        degrees.update(span - {0})
    full_points = [p for p in range(1, 64) if degrees[p] == 5]
    assert all(degrees[p] <= 5 for p in range(1, 64))
    assert len(full_points) >= target
    report["degree_histogram"] = dict(sorted(Counter(
        degrees[p] for p in range(1, 64)).items()))
    report["degree_five_points"] = full_points
    report["degree_five_count"] = len(full_points)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=int, default=25)
    parser.add_argument("--seconds", type=int, default=30)
    parser.add_argument("--check-seconds", type=int, default=30)
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).parent / "data")
    args = parser.parse_args()
    assert 1 <= args.target <= 63
    assert 1 <= args.seconds <= 30
    assert 1 <= args.check_seconds <= 30
    validate_counter()
    started = time.monotonic()
    planes, variables, clauses, flags, stars = build_formula(args.target)
    args.output.mkdir(parents=True, exist_ok=True)
    prefix = args.output / f"star-count-{args.target}"
    cnf = prefix.with_suffix(".cnf")
    proof = prefix.with_suffix(".drat")
    model = prefix.with_suffix(".model")
    log = prefix.with_suffix(".log")
    cnf.write_text(
        f"p cnf {variables} {len(clauses)}\n"
        + "".join(" ".join(map(str, clause)) + " 0\n" for clause in clauses)
    )
    command = ["cadical", "--sat", "-t", str(args.seconds),
               "-w", str(model), str(cnf), str(proof)]
    solver_start = time.monotonic()
    with log.open("w") as output:
        try:
            solved = subprocess.run(command, stdout=output,
                                    stderr=subprocess.STDOUT,
                                    timeout=args.seconds, check=False)
            solver_code = solved.returncode
        except subprocess.TimeoutExpired:
            solver_code = None
    result = {
        "ambient_dimension": 6,
        "target_degree_five_points": args.target,
        "lagrangian_plane_count": 135,
        "line_conflict_count": 945,
        "point_count": 63,
        "complete_stars_per_point": 6,
        "variable_count": variables,
        "clause_count": len(clauses),
        "symmetry_breaking": "none",
        "plane_cardinality_restriction": "none",
        "counter_small_exhaustive_check": True,
        "solver_command": command,
        "solver_time_limit_seconds": args.seconds,
        "solver_elapsed_wall_seconds": time.monotonic() - solver_start,
        "solver_returncode": solver_code,
        "status": "SAT" if solver_code == 10 else
                  "UNSAT_UNCHECKED" if solver_code == 20 else "UNKNOWN",
    }
    if solver_code == 10:
        positive = {
            int(lit) for line in model.read_text().splitlines()
            if line.startswith("v ") for lit in line.split()[1:]
            if int(lit) > 0
        }
        blocks = [list(basis) for index, basis in enumerate(planes, 1)
                  if index in positive]
        result["blocks"] = blocks
        result["independent_verification"] = check_candidate(blocks, args.target)
        assert sum(flag in positive for flag in flags.values()) >= args.target
    elif solver_code == 20:
        check_log = prefix.with_suffix(".check.log")
        check_start = time.monotonic()
        with check_log.open("w") as output:
            try:
                checked = subprocess.run(
                    ["drat-trim", str(cnf), str(proof)], stdout=output,
                    stderr=subprocess.STDOUT, timeout=args.check_seconds,
                    check=False)
                check_code = checked.returncode
            except subprocess.TimeoutExpired:
                check_code = None
        verified = "s VERIFIED" in check_log.read_text()
        result["proof_check"] = {
            "returncode": check_code,
            "verified": verified,
            "time_limit_seconds": args.check_seconds,
            "elapsed_wall_seconds": time.monotonic() - check_start,
        }
        if verified:
            result["status"] = "UNSAT_VERIFIED"
    if proof.exists():
        result["proof_bytes"] = proof.stat().st_size
        if result["status"] == "UNSAT_VERIFIED":
            compressed = prefix.with_suffix(".drat.gz")
            with proof.open("rb") as source, compressed.open("wb") as destination:
                with gzip.GzipFile(filename="", mode="wb", fileobj=destination,
                                   mtime=0) as archive:
                    while chunk := source.read(1024 * 1024):
                        archive.write(chunk)
            result["compressed_proof_bytes"] = compressed.stat().st_size
            # Keep only the verified lossless compressed certificate.
            proof.unlink()
    result["total_elapsed_wall_seconds"] = time.monotonic() - started
    prefix.with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "blocks"}), flush=True)


if __name__ == "__main__":
    main()
