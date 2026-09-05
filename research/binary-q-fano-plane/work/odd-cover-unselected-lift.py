"""Lift the saved local witness once; inspect all 35 blocks in F2^7.

V uses B in bits 0,1,2 and U in bits 3,4,5,6. P0 is the point 4.
The saved six-bit quotient uses B/P0 in bits 0,1 and U in bits 2,3,4,5.
Its section is j(x)=(x&3)|((x>>2)<<3), and the quotient projection is
pi(v)=(v&3)|((v>>3)<<2). No search is performed and no input is modified.
"""

from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import resource
import signal
import sys
from time import process_time


WORK = Path(__file__).resolve().parent
INPUT = WORK / "data/odd-cover-unselected-lift.json"
INPUT_SOURCE = WORK / "odd-cover-unselected.py"
OUTPUT = WORK / "data/odd-cover-unselected-35.json"
EXPECTED_INPUT = "3bfc4c4d30508c57fde481f7536d575fa485418e625987aa8ecb79d71768635c"
EXPECTED_INPUT_SOURCE = "e9d6920b853a31805fd93f9721ea66fe0187ab6fff23e4434e8f107724292893"
P0 = 4


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def section(x):
    return (x & 3) | ((x >> 2) << 3)


def quotient(v):
    return (v & 3) | ((v >> 3) << 2)


def expand(basis):
    points = [0]
    for vector in basis:
        points += [p ^ vector for p in points]
    return frozenset(points)


def main():
    if OUTPUT.exists():
        raise FileExistsError("Preserve the completed deterministic lift")
    started = process_time()

    def budget(*_):
        raise TimeoutError("The authorized 0.01 CPU-second data-lift budget was reached")

    old_handler = signal.signal(signal.SIGPROF, budget)
    signal.setitimer(signal.ITIMER_PROF, 0.009)
    try:
        assert digest(INPUT) == EXPECTED_INPUT
        assert digest(INPUT_SOURCE) == EXPECTED_INPUT_SOURCE
        data = json.loads(INPUT.read_text())
        assert data["source_sha256"] == EXPECTED_INPUT_SOURCE
        assert data["decision_complete"] and data["validation"]["valid"]
        assert all(quotient(section(x)) == x for x in range(64))
        assert quotient(P0) == 0
        blocks = []
        for a in range(1, 8):
            line_points = [b for b in range(1, 8) if (a & b).bit_count() % 2 == 0]
            horizontal_basis = line_points[:2]
            assert expand(horizontal_basis) == frozenset([0, *line_points])
            double_u = 8 ^ a
            single_u = (a << 1) ^ (11 if a & 4 else 0)
            for epsilon in (0, 1):
                offset = next(b for b in range(8) if (a & b).bit_count() % 2 == epsilon)
                blocks.append({"kind": "double_neighbor", "label_a": a,
                               "epsilon": epsilon,
                               "basis": [*horizontal_basis, (double_u << 3) | offset]})
            blocks.append({"kind": "single_neighbor_eta_zero", "label_a": a,
                           "basis": [*horizontal_basis, single_u << 3]})
        assert len(blocks) == 21
        for line in data["selected_lines"]:
            x, y, z = line
            assert x ^ y ^ z == 0
            blocks.append({"kind": "point_block", "B_intersection_point": P0,
                           "quotient_points": line,
                           "basis": [P0, section(x), section(y)]})
        assert len(blocks) == 35

        spans = [expand(record["basis"]) for record in blocks]
        assert len(set(spans)) == 35
        assert all(len(span) == 8 and all(0 <= p < 128 for p in span) for span in spans)
        B = frozenset(range(8))
        assert B not in spans
        assert Counter(len(span & B) for span in spans) == {4: 21, 2: 14}
        assert all(span & B == {0, P0} for span in spans[21:])
        actual_neighbor_quotients = {tuple(sorted({quotient(v) for v in span} - {0}))
                                     for span in spans[:21] if P0 in span}
        expected_neighbor_quotients = {tuple(row["points"]) for row in data["neighbor_lines"]}
        assert len(actual_neighbor_quotients) == 9 and actual_neighbor_quotients == expected_neighbor_quotients
        assert [tuple(sorted({quotient(v) for v in span} - {0})) for span in spans[21:]] == [tuple(line) for line in data["selected_lines"]]

        # Reconstruct every original line from original seven-dimensional points.
        line_counts = Counter()
        point_counts = Counter()
        for span in spans:
            nonzero = sorted(span - {0})
            lines = {tuple(sorted((a, b, a ^ b))) for a, b in combinations(nonzero, 2)}
            assert len(lines) == 7
            line_counts.update(lines)
            point_counts.update(nonzero)
        expected_B_lines = {tuple(sorted((a, b, a ^ b))) for a, b in combinations(range(1, 8), 2)}
        assert len(expected_B_lines) == 7
        assert all(line_counts[line] == 3 for line in expected_B_lines)
        outside_lines = {line: count for line, count in line_counts.items() if line not in expected_B_lines}
        assert len(outside_lines) == 224 and set(outside_lines.values()) == {1}
        assert len(line_counts) == 231 and sum(line_counts.values()) == 245 == 35 * 7
        assert point_counts[P0] == 23
        assert all(point_counts[p] == 9 for p in range(1, 8) if p != P0)
        assert Counter(point_counts[p] for p in range(8, 128)) == {1: 72, 2: 48}
        elapsed = process_time() - started
        assert elapsed < 0.01
        report = {
            "status": "PASS: explicit 35-block partial odd cover, not a 383-block cover",
            "search_performed": False,
            "ambient_dimension": 7, "B_basis": [1, 2, 4], "P0": P0,
            "quotient_coordinate_map": "pi(v)=(v&3)|((v>>3)<<2)",
            "quotient_section_map": "j(x)=(x&3)|((x>>2)<<3)",
            "input_path": str(INPUT), "input_sha256": EXPECTED_INPUT,
            "input_source_path": str(INPUT_SOURCE), "input_source_sha256": EXPECTED_INPUT_SOURCE,
            "lift_source_sha256": digest(Path(__file__)),
            "blocks": blocks, "distinct_three_dimensional_blocks": 35,
            "B_not_selected": True,
            "B_intersection_dimension_histogram": {"2": 21, "1": 14},
            "nine_containing_P0_neighbor_quotients_match_original_certificate": True,
            "all_fourteen_new_block_quotients_match_original_certificate": True,
            "original_line_incidences_checked": 245,
            "B_line_count": 7, "B_line_multiplicity": 3,
            "outside_B_line_count": 224, "outside_B_line_multiplicity": 1,
            "P0_block_degree": 23, "other_six_B_point_degrees": 9,
            "outside_B_point_degree_histogram": {"1": 72, "2": 48},
            "cpu_seconds_before_report_write": elapsed,
            "cpu_budget_seconds": 0.01,
            "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024),
            "scope": "One explicit partial configuration; 84 other point blocks and 264 disjoint blocks remain unconstructed."
        }
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, old_handler)
    OUTPUT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: report[k] for k in
                      ("status", "distinct_three_dimensional_blocks", "original_line_incidences_checked",
                       "outside_B_line_count", "cpu_seconds_before_report_write", "peak_rss_bytes")}, indent=2))


if __name__ == "__main__":
    main()
