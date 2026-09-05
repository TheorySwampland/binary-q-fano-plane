"""Orbit diagnostic for the fixed natural shear action on one 45-plane section.

The action fixes e7 and sends (b,p,s) to (b+t wedge p,p,s). Other lifts of
the action on the six-space are outside this model. No solver is invoked.
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
import resource
import signal
import sys
import time


class BudgetExceeded(Exception):
    pass


def rss_bytes():
    value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return value if sys.platform == "darwin" else value*1024


def guard():
    if rss_bytes() >= 90_000_000:
        raise BudgetExceeded("resident_memory_guard")


def timeout(signum, frame):
    raise BudgetExceeded("cpu_guard")


def wedge(a, b):
    return sum(((((a >> i) & 1) & ((b >> j) & 1)) ^
                (((a >> j) & 1) & ((b >> i) & 1))) << k
               for k, (i, j) in enumerate(((0, 1), (0, 2), (1, 2))))


def span(basis):
    values = [0]
    for v in basis:
        values += [x ^ v for x in values]
    return tuple(sorted(set(values)))


def block_lines(nonzero_points):
    return frozenset(tuple(sorted((a, b, a ^ b)))
                     for a, b in combinations(nonzero_points, 2))


def small_orbits(size, action):
    seen, answer = set(), []
    for first in range(size):
        if first in seen:
            continue
        orbit = sorted({action(t, first) for t in range(8)})
        assert first in orbit and not (set(orbit) & seen)
        seen.update(orbit)
        answer.append(orbit)
    assert len(seen) == size
    return answer


def prepare(report):
    source = Path(__file__).parent / "data" / "odd-cover-section-construction.json"
    raw = source.read_bytes()
    data = json.loads(raw)
    blocks = data["blocks"]
    assert len(blocks) == 45 and all(len(b) == 3 and all(0 < v < 64 for v in b) for b in blocks)
    point_sets = [span(b)[1:] for b in blocks]
    assert all(len(ps) == 7 for ps in point_sets) and len(set(point_sets)) == 45
    point_counts = Counter(p for ps in point_sets for p in ps)
    assert point_counts == Counter({p: 5 for p in range(1, 64)})
    covered = {}
    for i, ps in enumerate(point_sets):
        incident = block_lines(ps)
        assert len(incident) == 7
        for line in incident:
            assert line not in covered
            covered[line] = i
    assert len(covered) == 315
    ambient_lines = {tuple(sorted((a, b, a ^ b))) for a, b in combinations(range(1, 64), 2)}
    assert len(ambient_lines) == 651
    residual = sorted(ambient_lines-covered.keys())
    assert len(residual) == 336 and residual == [tuple(row) for row in data["uncovered_lines"]]
    maps = [[v ^ wedge(t, (v >> 3) & 7) for v in range(128)] for t in range(8)]
    assert all(len(set(row)) == 128 for row in maps)
    assert all(maps[t][maps[u][v]] == maps[t ^ u][v]
               for t in range(8) for u in range(8) for v in range(128))
    point_index = {ps: i for i, ps in enumerate(point_sets)}
    block_actions = [[point_index[tuple(sorted(maps[t][v] for v in ps))] for ps in point_sets]
                     for t in range(8)]
    assert all(len(set(row)) == 45 for row in block_actions)
    section_orbits = small_orbits(45, lambda t, i: block_actions[t][i])
    fixed = [v for v in range(128) if all(row[v] == v for row in maps)]
    b_lines = sorted(block_lines(tuple(range(1, 8))))
    assert all(line in covered for line in b_lines)
    report.update({"source_path": source.name, "source_sha256": hashlib.sha256(raw).hexdigest(),
                   "section_invariance_checked_on_original_bases": True,
                   "section_block_count": 45, "section_covered_line_count": 315,
                   "section_point_degree": 5,
                   "section_orbits": section_orbits,
                   "section_orbit_size_histogram": dict(sorted(Counter(map(len, section_orbits)).items())),
                   "shear_matrix_columns": [[row[1 << j] for j in range(7)] for row in maps],
                   "common_fixed_vectors_including_zero": fixed,
                   "nonidentity_shear_rank": [(len({row[v] ^ v for v in range(128)})).bit_length()-1
                                               for row in maps[1:]],
                   "B_line_covering_section_blocks": [{"line": list(line), "block_index": covered[line]}
                                                        for line in b_lines]})
    return residual, maps


def enumerate_model(residual, maps, report):
    residual_index = {line: i for i, line in enumerate(residual)}
    direction_actions = [[residual_index[tuple(sorted(row[v] for v in line))] for line in residual]
                         for row in maps]
    assert all(len(set(row)) == 336 for row in direction_actions)
    cosets, coset_position, canonical = [], [], []
    for line in residual:
        subspace = (0,) + line
        reps = sorted({min(x ^ v for v in subspace) for x in range(64)})
        assert len(reps) == 16
        cosets.append(reps)
        coset_position.append({rep: i for i, rep in enumerate(reps)})
        canonical.append([min(x ^ v for v in subspace) for x in range(64)])
    outside, outside_index = [], {}
    for d in range(1, 64):
        for x in range(64):
            if x < (x ^ d):
                outside_index[d, x] = 336+len(outside)
                outside.append((d, x))
    assert len(outside) == 2016
    candidate_bases, candidate_cells, projection_rank = [], [], []
    for i, line in enumerate(residual):
        for x in cosets[i]:
            basis = (line[0], line[1], 64 | x)
            external_points = [x ^ v for v in (0,) + line]
            cells = [i]
            for a, b in combinations(external_points, 2):
                cells.append(outside_index[a ^ b, min(a, b)])
            assert len(cells) == len(set(cells)) == 7
            candidate_bases.append(basis)
            candidate_cells.append(tuple(sorted(cells)))
            projection_rank.append(len(span([(v >> 3) & 7 for v in basis])).bit_length()-1)
    assert len(candidate_bases) == 5376
    report.update({"candidate_count": 5376,
                   "candidate_index_convention": "16*residual_direction_index + index_in_that_direction_coset_representatives",
                   "residual_directions": residual,
                   "coset_representatives": cosets,
                   "cell_index_convention": "0..335 are residual H-lines; 336+j is the external line with points d,64+x,64+(x xor d) from external_line_parameters[j]",
                   "external_line_parameters": outside,
                   "required_cell_count": 2352,
                   "raw_orbits": [], "legal_orbits": [], "completed_candidate_count": 0})

    def candidate_action(t, identifier):
        direction, j = divmod(identifier, 16)
        new_direction = direction_actions[t][direction]
        rep = canonical[new_direction][maps[t][cosets[direction][j]]]
        return 16*new_direction + coset_position[new_direction][rep]

    seen = set()
    candidate_orbit = [-1] * 5376
    cell_options = [[] for _ in range(2352)]
    for first in range(5376):
        if first in seen:
            continue
        orbit = sorted({candidate_action(t, first) for t in range(8)})
        assert first in orbit and not (set(orbit) & seen)
        seen.update(orbit)
        orbit_id = len(report["raw_orbits"])
        owner, collision = {}, None
        for identifier in orbit:
            candidate_orbit[identifier] = orbit_id
            for cell in candidate_cells[identifier]:
                if cell in owner and collision is None:
                    collision = {"cell": cell, "candidate_pair": [owner[cell], identifier]}
                owner[cell] = identifier
        assert len({projection_rank[i] for i in orbit}) == 1
        item = {"orbit_id": orbit_id, "size": len(orbit), "candidate_indices": orbit,
                "projection_rank_to_F": projection_rank[first], "internally_line_disjoint": collision is None}
        if collision is not None:
            item["repeated_line_witness"] = collision
        else:
            assert len(owner) == 7*len(orbit)
            legal_id = len(report["legal_orbits"])
            item["legal_orbit_id"] = legal_id
            report["legal_orbits"].append({"legal_orbit_id": legal_id, "raw_orbit_id": orbit_id,
                                             "candidate_indices": orbit,
                                             "block_bases": [candidate_bases[i] for i in orbit],
                                             "covered_cells": sorted(owner)})
            for cell in owner:
                cell_options[cell].append(legal_id)
        report["raw_orbits"].append(item)
        report["completed_candidate_count"] = len(seen)
        if orbit_id & 31 == 0:
            guard()
    assert len(seen) == 5376 and all(i >= 0 for i in candidate_orbit)
    report["orbit_enumeration_complete"] = True

    def cell_action(t, cell):
        if cell < 336:
            return direction_actions[t][cell]
        d, x = outside[cell-336]
        new_d, new_x = maps[t][d], maps[t][x]
        return outside_index[new_d, min(new_x, new_x ^ new_d)]

    cell_orbits = small_orbits(2352, cell_action)
    compressed_rows = []
    for orbit in cell_orbits:
        options = cell_options[orbit[0]]
        assert all(cell_options[cell] == options for cell in orbit)
        compressed_rows.append({"cells": orbit, "legal_orbit_options": options})
    fixed_line = outside_index[1, 0]
    fixed_line_candidates = [i for i, cells in enumerate(candidate_cells) if fixed_line in cells]
    zero = [cell for cell, options in enumerate(cell_options) if not options]
    histogram = dict(sorted(Counter(len(row) for row in cell_options).items()))
    legal_size = Counter(len(row["candidate_indices"]) for row in report["legal_orbits"])
    report.update({"all_cell_orbits_complete": True,
                   "candidate_orbit_count": len(report["raw_orbits"]),
                   "candidate_orbit_size_histogram": dict(sorted(Counter(row["size"] for row in report["raw_orbits"]).items())),
                   "candidate_orbit_projection_rank_histogram": dict(sorted(Counter(row["projection_rank_to_F"] for row in report["raw_orbits"]).items())),
                   "residual_direction_projection_rank_histogram": dict(sorted(Counter(
                       len(span([(v >> 3) & 7 for v in line[:2]])).bit_length()-1 for line in residual).items())),
                   "external_line_projection_rank_histogram": dict(sorted(Counter(
                       len(span([(d >> 3) & 7, (x >> 3) & 7])).bit_length()-1 for d, x in outside).items())),
                   "legal_orbit_count": len(report["legal_orbits"]),
                   "legal_orbit_size_histogram": dict(sorted(legal_size.items())),
                   "invalid_orbit_count": len(report["raw_orbits"])-len(report["legal_orbits"]),
                   "cell_legal_option_histogram": histogram,
                   "uncovered_cells": zero,
                   "uncovered_residual_direction_count": sum(cell < 336 for cell in zero),
                   "uncovered_external_line_count": sum(cell >= 336 for cell in zero),
                   "all_external_lines_have_a_legal_orbit": all(cell_options[cell] for cell in range(336, 2352)),
                   "cell_orbits": compressed_rows,
                   "cell_orbit_count": len(cell_orbits),
                   "cell_orbit_size_histogram": dict(sorted(Counter(map(len, cell_orbits)).items())),
                   "residual_direction_orbit_size_histogram": dict(sorted(Counter(len(row) for row in cell_orbits if row[0] < 336).items())),
                   "external_line_orbit_size_histogram": dict(sorted(Counter(len(row) for row in cell_orbits if row[0] >= 336).items())),
                   "zero_option_cell_orbit_count": sum(not row["legal_orbit_options"] for row in compressed_rows),
                   "fixed_external_line_witness": {"line_points": [1, 64, 65], "cell": fixed_line,
                                                     "candidate_indices": fixed_line_candidates,
                                                     "candidate_raw_orbits": sorted({candidate_orbit[i] for i in fixed_line_candidates}),
                                                     "legal_orbit_options": cell_options[fixed_line]},
                   "integer_orbit_count": {"required_external_blocks": 336,
                                             "available_orbit_sizes": sorted(legal_size),
                                             "equation": "sum(size(O)*z_O)=336, z_O in {0,1}",
                                             "if_all_legal_orbits_have_size_8_then_required_count": 42 if set(legal_size) == {8} else None},
                   "prediction_checks": {"728_raw_orbits": len(report["raw_orbits"]) == 728,
                                           "224_legal_size8_orbits": legal_size == {8: 224},
                                           "784_zero_cells": len(zero) == 784,
                                           "434_cell_orbits": len(cell_orbits) == 434,
                                           "112_zero_internal_672_zero_external": (sum(c < 336 for c in zero), sum(c >= 336 for c in zero)) == (112, 672)}})
    report["status"] = ("FIXED_NATURAL_SHEAR_BRANCH_EXCLUDED_BY_ZERO_CELLS" if zero
                        else "COMPLETE_ORBIT_DIAGNOSTIC_WITHOUT_FEASIBILITY_DECISION")


def main():
    started = time.process_time()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).parent / "data" / "odd-cover-shear.json")
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (1, 1))
    signal.signal(signal.SIGPROF, timeout)
    signal.setitimer(signal.ITIMER_PROF, max(0.01, 0.70-time.process_time()))
    report = {"status": "UNKNOWN_INCOMPLETE_ORBIT_DIAGNOSTIC",
              "scope": "Only the fixed action g_t(b,p,s)=(b+t wedge p,p,s), fixing e7; no claim about cocycle lifts or unrestricted seven-dimensional extensions",
              "source_code_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "hard_cpu_limit_seconds": 1, "resident_memory_limit_bytes": 100_000_000,
              "orbit_enumeration_complete": False,
              "solver_called": False, "full_design_found": False}
    try:
        residual, maps = prepare(report)
        enumerate_model(residual, maps, report)
    except BudgetExceeded as error:
        report["interruption"] = str(error)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    report["cpu_seconds"] = time.process_time()-started
    report["peak_rss_bytes"] = rss_bytes()
    assert report["peak_rss_bytes"] <= 100_000_000
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    summary_keys = ("status", "candidate_orbit_count", "candidate_orbit_size_histogram", "legal_orbit_count",
                    "invalid_orbit_count", "cell_legal_option_histogram", "uncovered_residual_direction_count",
                    "uncovered_external_line_count", "cell_orbit_count", "zero_option_cell_orbit_count",
                    "orbit_enumeration_complete", "cpu_seconds", "peak_rss_bytes", "interruption")
    print(json.dumps({key: report[key] for key in summary_keys if key in report}, indent=2))


if __name__ == "__main__":
    main()
