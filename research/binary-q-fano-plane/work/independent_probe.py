"""Verify explicit hyperplane packings and their affine extension constraints.

Uses Python's standard library. Optional extension search uses CaDiCaL with a
strict per-candidate wall-clock limit. An UNSAT solver response is explicitly
reported as unverified; it is not an impossibility certificate.
"""

import argparse
from collections import Counter
from itertools import combinations
import json
import subprocess
from time import monotonic


SEEDS = ((1, 2, 3, 16, 17, 18, 19), (1, 2, 3, 48, 49, 50, 51))


def mul(a, b):
    """Multiply in F_2[t]/(t^6+t+1), with little-endian polynomial bits."""
    result = 0
    while b:
        if b & 1:
            result ^= a
        b >>= 1
        a <<= 1
        if a & 64:
            a ^= 67
    return result


def dot(a, x):
    return (a & x).bit_count() & 1


def all_lines():
    return {frozenset((a, b, a ^ b)) for a, b in combinations(range(1, 64), 2)}


def candidate_section(seed):
    assert len(seed) == 7 and all(a ^ b in seed for a, b in combinations(seed, 2))
    powers = [1]
    for _ in range(62):
        powers.append(mul(powers[-1], 2))
    assert len(set(powers)) == 63 and mul(powers[-1], 2) == 1
    orbit = [frozenset(mul(s, x) for x in seed) for s in powers]
    assert len(set(orbit)) == 63
    assert all(len(b & c) <= 1 for b, c in combinations(orbit, 2))
    spreads = [[orbit[j + 7 * k] for k in range(9)] for j in range(7)]
    assert all(sum(p in b for b in spread) == 1 for spread in spreads for p in range(1, 64))
    section = [b for spread in spreads[:5] for b in spread]
    assert len(section) == 45
    assert all(sum(p in b for b in section) == 5 for p in range(1, 64))
    assert all(len(b & c) <= 1 for b, c in combinations(section, 2))
    return section


def row_reduce(rows):
    """Return rank, consistency, and one solution of binary augmented rows."""
    pivot = {}
    consistent = True
    for row, rhs in rows:
        while row:
            lead = row.bit_length() - 1
            if lead in pivot:
                pr, pv = pivot[lead]
                row ^= pr
                rhs ^= pv
            else:
                pivot[lead] = (row, rhs)
                break
        if not row and rhs:
            consistent = False
    solution = 0
    if consistent:
        for lead, (row, rhs) in sorted(pivot.items()):
            if rhs ^ ((row & solution).bit_count() & 1):
                solution |= 1 << lead
        assert all(((row & solution).bit_count() & 1) == rhs for row, rhs in rows)
    return len(pivot), consistent, solution


def parity_check(section, full_directions=False):
    lines = all_lines()
    covered = {line for line in lines if any(line <= b for b in section)}
    directions = sorted(lines if full_directions else lines - covered, key=lambda line: tuple(sorted(line)))
    assert len(covered) == 315
    assert len(directions) == (651 if full_directions else 336)
    complement = []
    for line in directions:
        generated = set(line) | {0}
        extra = []
        for j in range(6):
            unit = 1 << j
            if unit not in generated:
                extra.append(unit)
                generated |= {v ^ unit for v in generated}
        assert len(extra) == 4
        complement.append(extra)
    rows = []
    per_direction = {d: [] for d in range(1, 64)}
    labels = []
    common_point_count = 0
    for a in range(1, 64):
        contained = [b for b in section if all(dot(a, x) == 0 for x in b)]
        assert len(contained) == 5
        common_point_count += bool(frozenset.intersection(*contained))
        for d in range(1, 64):
            if dot(a, d):
                continue
            rhs = (1 + sum(d in b for b in contained)) & 1
            row = 0
            incident = []
            for j, line in enumerate(directions):
                if d in line and all(dot(a, x) == 0 for x in line):
                    incident.append(j)
                    for k, unit in enumerate(complement[j]):
                        if dot(a, unit):
                            row ^= 1 << (4 * j + k)
            rows.append((row, rhs))
            per_direction[d].append((row, rhs))
            labels.append((a, d, incident))
    rank, consistent, solution = row_reduce(rows)
    result = {"variables": 4 * len(directions), "rows": len(rows), "rank": rank, "consistent": consistent, "five_flat_with_common_point_count": common_point_count}
    if not full_directions:
        local_results = [row_reduce(local) for local in per_direction.values()]
        result["local_rank_distribution"] = dict(sorted(Counter(r[0] for r in local_results).items()))
        result["all_local_systems_consistent"] = all(r[1] for r in local_results)
        if consistent:
            offsets = []
            for j, basis in enumerate(complement):
                x = 0
                for k, unit in enumerate(basis):
                    if solution & (1 << (4 * j + k)):
                        x ^= unit
                offsets.append(x)
            signed_sums = [sum((-1) ** dot(a, offsets[j]) for j in incident) for a, _, incident in labels]
            assert all(value % 4 == 0 for value in signed_sums)
            result["particular_solution_nonzero_fourier_sum_count"] = sum(value != 0 for value in signed_sums)
            result["particular_solution_max_abs_fourier_sum"] = max(map(abs, signed_sums))
    return result


def affine_extension(section, seconds):
    lines = all_lines()
    residual = sorted((line for line in lines if not any(line <= b for b in section)), key=lambda line: tuple(sorted(line)))
    cells = [[] for _ in range(336 + 2016)]
    pair_index = {pair: 336 + j for j, pair in enumerate(combinations(range(64), 2))}
    candidates = []
    for j, line in enumerate(residual):
        cosets = {frozenset({x} | {x ^ d for d in line}) for x in range(64)}
        assert len(cosets) == 16
        for affine in sorted(cosets, key=lambda a: tuple(sorted(a))):
            variable = len(candidates) + 1
            candidates.append((line, affine))
            cells[j].append(variable)
            for pair in combinations(sorted(affine), 2):
                cells[pair_index[pair]].append(variable)
    assert len(candidates) == 5376
    assert all(len(cell) == 16 for cell in cells)
    # The first affine plane contains 0. A global translation can always put
    # that first direction's chosen plane at this coset, so this is WLOG.
    clauses = [(1,)]
    for cell in cells:
        clauses.append(tuple(cell))
        clauses.extend((-a, -b) for a, b in combinations(cell, 2))
    formula = f"p cnf {len(candidates)} {len(clauses)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in clauses)
    started = monotonic()
    summary = {"variables": len(candidates), "clauses": len(clauses), "limit_seconds": seconds}
    try:
        result = subprocess.run(["cadical", "-q"], input=formula, text=True, capture_output=True, timeout=seconds)
        summary["return_code"] = result.returncode
        if "s SATISFIABLE" in result.stdout:
            model = {int(v) for line in result.stdout.splitlines() if line.startswith("v ") for v in line.split()[1:] if int(v) > 0}
            assert all(sum(v in model for v in cell) == 1 for cell in cells)
            blocks = list(section) + [frozenset(set(line) | {64 | x for x in affine}) for j, (line, affine) in enumerate(candidates, 1) if j in model]
            assert len(blocks) == 381
            incidence = Counter(frozenset((x, y, x ^ y)) for block in blocks for x, y in combinations(block, 2))
            assert len(incidence) == 2667 and set(incidence.values()) == {3}
            summary["status"] = "SAT, independently verified"
            summary["blocks"] = [sorted(block) for block in blocks]
        elif "s UNSATISFIABLE" in result.stdout:
            summary["status"] = "UNSAT solver response, no checked proof; not a certified exclusion"
        else:
            summary["status"] = "unknown"
            summary["solver_output"] = result.stdout + result.stderr
    except subprocess.TimeoutExpired:
        summary["status"] = "timeout; no existence or nonexistence conclusion"
    summary["elapsed_seconds"] = round(monotonic() - started, 6)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extension-seconds", type=float, default=0)
    parser.add_argument("--full-rank", action="store_true")
    parser.add_argument("--print-section", action="store_true")
    args = parser.parse_args()
    if not 0 <= args.extension_seconds <= 20:
        parser.error("--extension-seconds must be between 0 and 20 (two candidates)")
    for seed in SEEDS:
        section = candidate_section(seed)
        result = {"seed": seed, "section_size": len(section), "parity": parity_check(section)}
        if args.full_rank:
            result["full_direction_parity"] = parity_check(section, True)
        if args.print_section:
            result["section"] = [sorted(b) for b in section]
        print(json.dumps(result, sort_keys=True), flush=True)
        if args.extension_seconds:
            print(json.dumps({"seed": seed, "extension": affine_extension(section, args.extension_seconds)}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
