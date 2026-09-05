"""One bounded enumeration of normalized high-multiplicity clique quotients.

The three fixed pairwise-disjoint lines span F_2^5. Enumerate all additional
lines with every triple spanning F_2^5, and all three-spaces meeting each
chosen line in one point. No lifting or SAT feasibility is asserted.
"""

from __future__ import annotations

import argparse
from itertools import combinations
import json
from pathlib import Path
import resource
import signal
import sys
from time import monotonic, process_time


AMBIENT_DIMENSION = 5
CPU_LIMIT = 1.0
MEMORY_LIMIT_BYTES = 64_000_000


class ProbeLimit(Exception):
    pass


def subspaces(dimension):
    """Each subspace occurs once through its binary reduced row echelon basis."""
    for pivots in combinations(range(AMBIENT_DIMENSION), dimension):
        free = [(row, column) for row, pivot in enumerate(pivots)
                for column in range(pivot + 1, AMBIENT_DIMENSION)
                if column not in pivots]
        for choice in range(1 << len(free)):
            basis = [1 << pivot for pivot in pivots]
            for bit, (row, column) in enumerate(free):
                if choice & (1 << bit):
                    basis[row] |= 1 << column
            yield tuple(basis)


def span(basis):
    vectors = [0]
    for vector in basis:
        vectors += [old ^ vector for old in vectors]
    return tuple(sorted(vectors))


def mask(vectors):
    return sum(1 << vector for vector in vectors if vector)


def indices(bits):
    result = []
    while bits:
        low = bits & -bits
        result.append(low.bit_length() - 1)
        bits ^= low
    return result


def peak_memory():
    units = 1 if sys.platform == "darwin" else 1024
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * units


def check_resources():
    if process_time() >= 0.85:
        raise ProbeLimit("Reserved the final CPU margin for serializing the record")
    if peak_memory() >= MEMORY_LIMIT_BYTES:
        raise ProbeLimit("Memory guard reached")


def probe():
    started = monotonic()
    line_bases = list(subspaces(2))
    plane_bases = list(subspaces(3))
    line_points = [span(basis) for basis in line_bases]
    line_masks = [mask(points) for points in line_points]
    plane_masks = [mask(span(basis)) for basis in plane_bases]
    assert len(line_bases) == len(plane_bases) == 155
    assert len(set(line_masks)) == len(set(plane_masks)) == 155

    fixed_bases = ((1, 2), (4, 8), (5, 16))
    fixed = [line_masks.index(mask(span(basis))) for basis in fixed_bases]
    assert len(set(span(vector for basis in fixed_bases for vector in basis))) == 32
    assert all(not line_masks[i] & line_masks[j] for i, j in combinations(fixed, 2))

    pair_spans = {}
    for i, j in combinations(range(155), 2):
        if line_masks[i] & line_masks[j]:
            continue
        pair_spans[i, j] = mask({a ^ b for a in line_points[i] for b in line_points[j]})

    def triple_spans_five(i, j, k):
        total = pair_spans[tuple(sorted((i, j)))]
        return bool(line_masks[k] & ~total)

    assert triple_spans_five(*fixed)
    plane_compatibility = [
        sum(1 << k for k, plane in enumerate(plane_masks)
            if (plane & line).bit_count() == 1)
        for line in line_masks
    ]
    base_planes = (1 << 155) - 1
    for i in fixed:
        base_planes &= plane_compatibility[i]

    candidates = [i for i in range(155)
                  if all(not line_masks[i] & line_masks[j] for j in fixed)
                  and all(triple_spans_five(j, k, i) for j, k in combinations(fixed, 2))]
    four_records = [
        {"fourth_line": i,
         "transversal_three_space_indices": indices(base_planes & plane_compatibility[i]),
         "transversal_three_space_count": (base_planes & plane_compatibility[i]).bit_count()}
        for i in candidates
    ]
    five_records = []
    pair_count = 0
    for i, j in combinations(candidates, 2):
        pair_count += 1
        if line_masks[i] & line_masks[j]:
            continue
        if not all(triple_spans_five(i, j, k) for k in fixed):
            continue
        common = base_planes & plane_compatibility[i] & plane_compatibility[j]
        five_records.append({"fourth_and_fifth_lines": [i, j],
                             "transversal_three_space_indices": indices(common),
                             "transversal_three_space_count": common.bit_count()})
        check_resources()
    check_resources()
    return {
        "status": "Complete normalized quotient enumeration; no simultaneous lifting conclusion",
        "ambient_dimension": AMBIENT_DIMENSION,
        "line_index_convention": "Zero-based deterministic RREF order",
        "three_space_index_convention": "Zero-based deterministic RREF order",
        "all_line_bases": line_bases,
        "all_three_space_bases": plane_bases,
        "normalized_first_three_bases": fixed_bases,
        "normalized_first_three_indices": fixed,
        "all_fourth_line_candidates": candidates,
        "four_line_configurations": four_records,
        "five_line_configurations": five_records,
        "candidate_pairs_examined": pair_count,
        "candidate_pairs_expected": len(candidates) * (len(candidates) - 1) // 2,
        "four_line_configuration_count": len(four_records),
        "five_line_configuration_count": len(five_records),
        "maximum_transversal_count_four_lines": max(
            (item["transversal_three_space_count"] for item in four_records), default=0),
        "maximum_transversal_count_five_lines": max(
            (item["transversal_three_space_count"] for item in five_records), default=0),
        "complete": True,
        "fourth_and_fifth_are_unordered": True,
        "every_pair_intersection_zero": True,
        "every_three_lines_span_dimension_five": True,
        "transversal_intersection_dimension_exactly_one": True,
        "different_actual_blocks_require_different_projected_three_spaces": True,
        "simultaneous_lifts_examined": False,
        "solver_called": False,
        "cpu_limit_seconds": CPU_LIMIT,
        "memory_limit_bytes": MEMORY_LIMIT_BYTES,
        "cpu_seconds_total_before_write": process_time(),
        "wall_seconds_enumeration": monotonic() - started,
        "peak_rss_bytes_before_write": peak_memory(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError("Use a fresh output path; do not overwrite an earlier probe")
    def stop(*_):
        raise ProbeLimit("CPU alarm reached")
    signal.signal(signal.SIGPROF, stop)
    signal.setitimer(signal.ITIMER_PROF, max(0.01, 0.8 - process_time()))
    try:
        result = probe()
    except ProbeLimit as error:
        result = {"status": str(error), "complete": False, "solver_called": False,
                  "cpu_seconds_total_before_write": process_time(),
                  "peak_rss_bytes_before_write": peak_memory()}
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    assert process_time() < CPU_LIMIT
    assert peak_memory() < MEMORY_LIMIT_BYTES
    print(json.dumps({key: result[key] for key in (
        "status", "complete", "four_line_configuration_count", "five_line_configuration_count",
        "maximum_transversal_count_four_lines", "maximum_transversal_count_five_lines") if key in result}
        | {"cpu_seconds_total_after_write": process_time(), "peak_rss_bytes_after_write": peak_memory()}))


if __name__ == "__main__":
    main()
