"""Bounded SAT probe for line-disjoint Lagrangian planes in binary dimension six.

The packing is a local necessary object, not a q-Fano plane.
Run: uv run work/symplectic_probe.py --sizes 30 37 --seconds 30
"""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
import subprocess
import time

from finite_geometry import enumerate_subspaces, reduced_basis, span_vectors


def alternating(x, y):
    return sum(
        ((x >> i) & 1) * ((y >> (i + 1)) & 1)
        + ((x >> (i + 1)) & 1) * ((y >> i) & 1)
        for i in (0, 2, 4)
    ) % 2


def objects():
    planes = tuple(
        basis for basis in enumerate_subspaces(6, 3)
        if all(alternating(x, y) == 0 for x, y in combinations(basis, 2))
    )
    masks = [sum(1 << x for x in span_vectors(basis) if x) for basis in planes]
    edges = tuple(
        (i + 1, j + 1) for i, j in combinations(range(len(planes)), 2)
        if (masks[i] & masks[j]).bit_count() >= 3
    )
    lines = tuple(
        basis for basis in enumerate_subspaces(6, 2)
        if alternating(*basis) == 0
    )
    degree = Counter(x for edge in edges for x in edge)
    assert len(planes) == 135 and len(lines) == 315
    assert len(edges) == 945 and set(degree.values()) == {14}
    return planes, edges


def cardinality(n, k):
    """Full equivalence unary counter: s[i,j] iff first i inputs contain >= j."""
    clauses = []
    variables = n
    states = {}

    def add(*literals):
        if True in [v for v in literals if isinstance(v, bool)]:
            return
        clause = tuple(v for v in literals if not isinstance(v, bool))
        clauses.append(clause)

    def negate(value):
        return not value if isinstance(value, bool) else -value

    def state(i, j):
        if j == 0:
            return True
        if j > i:
            return False
        return states[i, j]

    for i in range(1, n + 1):
        for j in range(1, min(i, k) + 1):
            variables += 1
            states[i, j] = y = variables
            a, b = state(i - 1, j), state(i - 1, j - 1)
            # y <=> a or (b and input_i).
            add(negate(a), y)
            add(negate(b), -i, y)
            add(-y, a, b)
            add(-y, a, i)
    add(state(n, k))
    return variables, clauses, states


def validate_counter():
    for n in range(1, 7):
        for k in range(n + 1):
            _, clauses, states = cardinality(n, k)
            for bits in product((0, 1), repeat=n):
                values = {i + 1: bool(bit) for i, bit in enumerate(bits)}
                values.update({
                    variable: sum(bits[:i]) >= j
                    for (i, j), variable in states.items()
                })
                satisfied = all(any(
                    values[abs(lit)] == (lit > 0) for lit in clause
                ) for clause in clauses)
                assert satisfied == (sum(bits) >= k)


def verify_candidate(blocks, target):
    """Direct vector-set verification, without the SAT conflict table."""
    vectors = []
    for basis in blocks:
        assert len(basis) == 3 and all(0 < x < 64 for x in basis)
        span = {0}
        for x in basis:
            span |= {old ^ x for old in tuple(span)}
        assert len(span) == 8
        assert all(alternating(x, y) == 0 for x in span for y in span)
        vectors.append(span)
    assert len(vectors) >= target
    assert len({tuple(sorted(span)) for span in vectors}) == len(vectors)
    assert all(len(a & b) <= 2 for a, b in combinations(vectors, 2))
    line_counts = Counter()
    for span in vectors:
        lines = {
            tuple(sorted((a, b, a ^ b)))
            for a, b in combinations(span - {0}, 2)
        }
        assert len(lines) == 7
        line_counts.update(lines)
    assert set(line_counts.values()) == {1}
    return {
        "valid": True,
        "selected_count": len(blocks),
        "covered_isotropic_line_count": len(line_counts),
        "maximum_pairwise_intersection_dimension": max(
            (len(a & b).bit_length() - 1 for a, b in combinations(vectors, 2)),
            default=0,
        ),
    }


def fixed_star(planes):
    """Lift one full symplectic quotient spread through point 1.

    Point 1 has perp x_1=0; quotient coordinates are original bits 2,...,5.
    The five quotient lines are the first spread in source-structure.md.
    """
    quotient_lines = ((1, 4), (2, 8), (3, 12), (6, 11), (7, 9))
    plane_index = {basis: i + 1 for i, basis in enumerate(planes)}
    indices = tuple(
        plane_index[reduced_basis((1, a << 2, b << 2), n=6)]
        for a, b in quotient_lines
    )
    assert len(set(indices)) == 5
    verify_candidate([planes[i - 1] for i in indices], 5)
    return indices


def validate_star_orbit():
    """Exhaust symplectic bases to certify all six quotient spreads share an orbit."""
    lines = tuple(sorted({
        tuple(sorted((x, y, x ^ y)))
        for x, y in combinations(range(1, 16), 2)
        if alternating(x, y) == 0
    }))
    full_spreads = {
        tuple(sorted(chosen))
        for chosen in combinations(lines, 5)
        if len(set().union(*(set(line) for line in chosen))) == 15
    }
    fixed = tuple(sorted(
        tuple(sorted((x, y, x ^ y)))
        for x, y in ((1, 4), (2, 8), (3, 12), (6, 11), (7, 9))
    ))
    orbit = Counter()
    basis_count = 0
    for u, v in combinations(range(1, 16), 2):
        if not alternating(u, v):
            continue
        for first, second in ((u, v), (v, u)):
            complement = [
                w for w in range(1, 16)
                if not alternating(w, first) and not alternating(w, second)
            ]
            for third in complement:
                for fourth in complement:
                    if not alternating(third, fourth):
                        continue
                    columns = (first, second, third, fourth)

                    def image(x):
                        value = 0
                        for bit, column in enumerate(columns):
                            if x & (1 << bit):
                                value ^= column
                        return value

                    transformed = tuple(sorted(
                        tuple(sorted(image(x) for x in line))
                        for line in fixed
                    ))
                    orbit[transformed] += 1
                    basis_count += 1
    assert len(lines) == 15 and len(full_spreads) == 6
    assert basis_count == 720
    assert set(orbit) == full_spreads and set(orbit.values()) == {120}
    return {
        "symplectic_basis_count": basis_count,
        "full_isotropic_spread_count": len(full_spreads),
        "fixed_spread_orbit_size": len(orbit),
        "orbit_fibre_size_histogram": dict(Counter(orbit.values())),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sizes", type=int, nargs="+", default=[30, 37])
    parser.add_argument("--seconds", type=int, default=30)
    parser.add_argument("--total-seconds", type=int, default=175)
    parser.add_argument("--star", action="store_true",
                        help="Fix a full five-plane isotropic star through point 1")
    parser.add_argument("--stop-at-first-sat", action="store_true")
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "data")
    args = parser.parse_args()
    assert 1 <= args.seconds <= 30
    assert 1 <= args.total_seconds <= 180
    validate_counter()
    planes, edges = objects()
    star = fixed_star(planes) if args.star else ()
    star_orbit = validate_star_orbit() if star else None
    args.output.mkdir(parents=True, exist_ok=True)
    start = time.monotonic()
    results = []
    for target in args.sizes:
        remaining = args.total_seconds - (time.monotonic() - start)
        if remaining < 2:
            break
        seconds = min(args.seconds, int(remaining))
        name = f"symplectic-{'star-' if args.star else ''}k{target}"
        prefix = args.output / name
        variables, counter, _ = cardinality(len(planes), target)
        # The symplectic group is transitive on Lagrangian planes.
        # A nonempty packing can therefore be normalized to contain plane 0.
        units = [(i,) for i in star] if star else [(1,)]
        clauses = [(-i, -j) for i, j in edges] + units + counter
        cnf = prefix.with_suffix(".cnf")
        proof = prefix.with_suffix(".drat")
        model = prefix.with_suffix(".model")
        log = prefix.with_suffix(".log")
        cnf.write_text(
            f"p cnf {variables} {len(clauses)}\n"
            + "".join(" ".join(map(str, c)) + " 0\n" for c in clauses)
        )
        command = [
            "cadical", "--sat", "-t", str(seconds), "-w", str(model),
            str(cnf), str(proof),
        ]
        before = time.monotonic()
        with log.open("w") as output:
            try:
                process = subprocess.run(
                    command, stdout=output, stderr=subprocess.STDOUT,
                    timeout=min(remaining, seconds + 1), check=False,
                )
                returncode = process.returncode
            except subprocess.TimeoutExpired:
                returncode = None
        elapsed = time.monotonic() - before
        result = {
            "target": target,
            "time_limit_seconds": seconds,
            "elapsed_wall_seconds": elapsed,
            "solver_returncode": returncode,
            "status": "SAT" if returncode == 10 else
                      "UNSAT_UNCHECKED" if returncode == 20 else "UNKNOWN",
            "variable_count": variables,
            "clause_count": len(clauses),
            "command": command,
            "proof_bytes": proof.stat().st_size if proof.exists() else 0,
            "fixed_star_indices": star,
        }
        if returncode == 10:
            literals = [
                int(literal) for line in model.read_text().splitlines()
                if line.startswith("v ") for literal in line.split()[1:]
            ]
            positive = {lit for lit in literals if lit > 0}
            blocks = [list(plane) for i, plane in enumerate(planes, 1) if i in positive]
            result["blocks"] = blocks
            result["independent_verification"] = verify_candidate(blocks, target)
            if star:
                assert set(star) <= positive
        elif returncode == 20:
            remaining = args.total_seconds - (time.monotonic() - start)
            if remaining >= 1:
                check_log = prefix.with_suffix(".check.log")
                check_start = time.monotonic()
                with check_log.open("w") as output:
                    try:
                        check = subprocess.run(
                            ["drat-trim", str(cnf), str(proof)],
                            stdout=output, stderr=subprocess.STDOUT,
                            timeout=min(30, remaining), check=False,
                        )
                        check_code = check.returncode
                    except subprocess.TimeoutExpired:
                        check_code = None
                checked = "s VERIFIED" in check_log.read_text()
                result["proof_check"] = {
                    "returncode": check_code, "verified": checked,
                    "elapsed_wall_seconds": time.monotonic() - check_start,
                }
                if checked:
                    result["status"] = "UNSAT_VERIFIED"
        prefix.with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
        results.append({k: v for k, v in result.items() if k != "blocks"})
        print(json.dumps(results[-1]), flush=True)
        if args.stop_at_first_sat and returncode == 10:
            break
    summary = {
        "ambient_dimension": 6,
        "lagrangian_count": len(planes),
        "isotropic_line_count": 315,
        "conflict_edge_count": len(edges),
        "conflict_degree": 14,
        "cardinality_small_exhaustive_check": True,
        "fixed_star_indices": star,
        "star_orbit_verification": star_orbit,
        "total_elapsed_wall_seconds": time.monotonic() - start,
        "runs": results,
    }
    summary_name = "symplectic-star-summary.json" if star else "symplectic-summary.json"
    (args.output / summary_name).write_text(
        json.dumps(summary, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
