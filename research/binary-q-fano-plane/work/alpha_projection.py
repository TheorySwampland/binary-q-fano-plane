"""A determinant-class projection experiment with one fixed geometric alpha star.

This is a restricted construction family, not an exhaustive q-Fano search.
The default runs exact finite checks only. Optional SAT is time and size limited.
"""

from __future__ import annotations

import argparse
from collections import Counter
import gzip
import hashlib
from itertools import combinations, permutations
import json
from pathlib import Path
import subprocess
import time

from finite_geometry import enumerate_subspaces, reduced_basis, span_vectors, verify_blocks


def multiply(a, b):
    result = 0
    while b:
        if b & 1:
            result ^= a
        a <<= 1
        b >>= 1
        if a & 4:
            a ^= 7
    return result


def scale(vector, scalar):
    return sum(multiply((vector >> (2 * i)) & 3, scalar) << (2 * i)
               for i in range(3))


def determinant(basis):
    entries = [[(vector >> (2 * i)) & 3 for vector in basis] for i in range(3)]
    result = 0
    for order in permutations(range(3)):
        result ^= multiply(multiply(entries[0][order[0]], entries[1][order[1]]),
                           entries[2][order[2]])
    return result


def parity_rank(rows):
    pivots = {}
    for row in rows:
        while row:
            lead = row.bit_length() - 1
            if lead in pivots:
                row ^= pivots[lead]
            else:
                pivots[lead] = row
                break
    return len(pivots)


def build_model():
    all_planes = tuple(enumerate_subspaces(6, 3))
    determinant_counts = Counter(determinant(basis) for basis in all_planes)
    assert determinant_counts == {0: 315, 1: 360, 2: 360, 3: 360}
    planes = tuple(basis for basis in all_planes if determinant(basis) == 1)
    spread = sorted({reduced_basis((v, scale(v, 2)), 6) for v in range(1, 64)})
    assert len(spread) == 21
    assert all(sum(p in span_vectors(s) for s in spread) == 1 for p in range(1, 64))
    excluded = set(spread)
    lines = tuple(line for line in enumerate_subspaces(6, 2) if line not in excluded)
    line_index = {basis: i for i, basis in enumerate(lines)}
    assert len(lines) == 630
    incidence = [[] for _ in lines]
    for j, basis in enumerate(planes):
        coordinates = {}
        for mask in range(1, 8):
            vector = 0
            for k, unit in enumerate(basis):
                if (mask >> k) & 1:
                    vector ^= unit
            coordinates[vector] = mask
        contained_lines = {reduced_basis(pair, 6)
                           for pair in combinations(coordinates, 2)}
        assert len(contained_lines) == 7
        for line in contained_lines:
            incidence[line_index[line]].append((j, coordinates[line[0]], coordinates[line[1]]))
    assert set(map(len, incidence)) == {4}
    rows = []
    for entries in incidence:
        for coordinate in (1, 2):
            row = 0
            for entry in entries:
                row ^= entry[coordinate] << (3 * entry[0])
            rows.append(row)
    rank = parity_rank(rows)
    assert rank == 810
    plane_index = {basis: j for j, basis in enumerate(planes)}
    first = planes[0]
    second = reduced_basis(tuple(scale(v, 2) for v in first), 6)
    assert set(span_vectors(first)) & set(span_vectors(second)) == {0}
    fixed_indices = (0, plane_index[second])
    report = {
        "family_scope": "one determinant class only, with one prescribed geometric alpha star",
        "determinant_histogram": dict(sorted(determinant_counts.items())),
        "projected_planes": len(planes), "derived_spread_lines": len(spread),
        "other_quotient_lines": len(lines), "planes_per_other_line": 4,
        "functional_bit_variables": 1080, "parity_equations": len(rows),
        "parity_rank": rank, "parity_nullity": 1080 - rank,
        "normalized_projected_plane_indices": list(fixed_indices),
        "normalized_plane_bases": [list(planes[i]) for i in fixed_indices],
    }
    return planes, spread, incidence, fixed_indices, report


def formula(planes, incidence, fixed_indices):
    cells = [list(range(8 * j + 1, 8 * j + 9)) for j in range(len(planes))]
    for entries in incidence:
        for restriction in range(4):
            cell = []
            for j, left, right in entries:
                for functional in range(8):
                    actual = ((functional & left).bit_count() & 1)
                    actual |= ((functional & right).bit_count() & 1) << 1
                    if actual == restriction:
                        cell.append(8 * j + functional + 1)
            assert len(cell) == 8
            cells.append(cell)
    assert len(cells) == 2880
    clauses = [(8 * j + 1,) for j in fixed_indices]
    for cell in cells:
        clauses.append(tuple(cell))
        clauses.extend((-x, -y) for x, y in combinations(cell, 2))
    assert len(clauses) == 83522
    return 2880, clauses, cells


def run_solver(planes, spread, incidence, fixed_indices, seconds, output):
    variable_count, clauses, cells = formula(planes, incidence, fixed_indices)
    prefix = output / "alpha-projection-det1"
    cnf, proof = prefix.with_suffix(".cnf"), prefix.with_suffix(".drat")
    log, model = prefix.with_suffix(".log"), prefix.with_suffix(".model")
    cnf.write_text(f"p cnf {variable_count} {len(clauses)}\n" + "".join(
        " ".join(map(str, clause)) + " 0\n" for clause in clauses))
    started = time.monotonic()
    limit_reason = None
    with log.open("w") as stream:
        process = subprocess.Popen(["cadical", "--sat", "-t", str(seconds),
                                    "-w", str(model), str(cnf), str(proof)],
                                   stdout=stream, stderr=subprocess.STDOUT)
        while process.poll() is None:
            if time.monotonic() - started > seconds + 1:
                limit_reason = "wall-clock limit"
            if proof.exists() and proof.stat().st_size > 100 * 1024 * 1024:
                limit_reason = "100 MiB proof-size limit"
            if limit_reason:
                process.terminate()
                try:
                    process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
                break
            time.sleep(0.1)
    result = {"variables": variable_count, "clauses": len(clauses),
              "time_limit_seconds": seconds, "elapsed_seconds": time.monotonic() - started,
              "return_code": process.returncode, "limit_reason": limit_reason,
              "status": "unknown; no existence or nonexistence conclusion"}
    if process.returncode == 10:
        selected = {int(value) for line in model.read_text().splitlines()
                    if line.startswith("v ") for value in line.split()[1:] if int(value) > 0}
        assert all(sum(v in selected for v in cell) == 1 for cell in cells)
        blocks = [list(line) + [64] for line in spread]
        for j, basis in enumerate(planes):
            chosen = [f for f in range(8) if 8 * j + f + 1 in selected]
            assert len(chosen) == 1
            functional = chosen[0]
            blocks.append([vector | (64 if (functional >> k) & 1 else 0)
                           for k, vector in enumerate(basis)])
        verification = verify_blocks(blocks, include_sections=True)
        assert verification["valid"]
        result.update(status="SAT; full Steiner system independently verified",
                      blocks=blocks, verification=verification)
    if process.returncode == 20:
        check_log = prefix.with_suffix(".check.log")
        check_started = time.monotonic()
        with check_log.open("w") as stream:
            try:
                checked = subprocess.run(["drat-trim", str(cnf), str(proof)],
                                         stdout=stream, stderr=subprocess.STDOUT, timeout=60)
                checked_code = checked.returncode
            except subprocess.TimeoutExpired:
                checked_code = None
        verified = checked_code == 0 and "s VERIFIED" in check_log.read_text()
        result["proof_check"] = {"verified": verified, "return_code": checked_code,
                                 "elapsed_seconds": time.monotonic() - check_started}
        result["status"] = ("UNSAT_VERIFIED for determinant-class construction family"
                            if verified else "UNSAT response without checked certificate")
    if proof.exists():
        raw = proof.read_bytes()
        compressed = prefix.with_suffix(".drat.gz")
        compressed.write_bytes(gzip.compress(raw, mtime=0))
        result["proof_bytes"] = len(raw)
        result["compressed_proof_bytes"] = compressed.stat().st_size
        result["sha256"] = {
            path.name: hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (cnf, proof, compressed)
        }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solve-seconds", type=int, default=0)
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "data")
    args = parser.parse_args()
    if not 0 <= args.solve_seconds <= 60:
        parser.error("--solve-seconds must be in [0, 60]")
    args.output.mkdir(parents=True, exist_ok=True)
    planes, spread, incidence, fixed_indices, report = build_model()
    if args.solve_seconds:
        report["search"] = run_solver(planes, spread, incidence, fixed_indices,
                                      args.solve_seconds, args.output)
        output = args.output / "alpha-projection-det1.json"
        output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
