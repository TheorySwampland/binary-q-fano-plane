"""Find a 14-clique in the block-intersection graphs of 18 section seeds.

An exhaustive negative result excludes only these section classes as hosts
of the prescribed fourteen-plane ruling. A clique witness is not itself a
certificate of the ruling's projective type.
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import resource
import signal
import sys
import time


class BudgetExceeded(Exception):
    pass


def peak_rss_bytes():
    value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return value if sys.platform == "darwin" else value * 1024


def alarm_handler(signum, frame):
    raise BudgetExceeded("CPU guard")


def graph_from_bases(blocks):
    assert len(blocks) == 45
    masks, point_degrees = [], Counter()
    for basis in blocks:
        assert len(basis) == 3 and all(type(v) is int and 0 < v < 64 for v in basis)
        span = [0]
        for v in basis:
            span += [x ^ v for x in span]
        assert len(set(span)) == 8
        nonzero = set(span)-{0}
        masks.append(sum(1 << x for x in nonzero))
        point_degrees.update(nonzero)
    assert len(set(masks)) == 45
    assert len(point_degrees) == 63 and set(point_degrees.values()) == {5}
    adjacency = [0] * 45
    for i in range(45):
        for j in range(i):
            common = (masks[i] & masks[j]).bit_count()
            assert common in (0, 1)
            if common == 1:
                adjacency[i] |= 1 << j
                adjacency[j] |= 1 << i
    assert set(map(int.bit_count, adjacency)) == {28}
    return masks, adjacency


def target_clique(adjacency, target):
    nodes, color_prunes = 0, 0

    def color_sort(available):
        order, bounds = [], []
        remaining, color = available, 0
        while remaining:
            color += 1
            same_color = remaining
            while same_color:
                bit = same_color & -same_color
                v = bit.bit_length()-1
                order.append(v)
                bounds.append(color)
                remaining ^= bit
                same_color ^= bit
                same_color &= ~adjacency[v]
        return order, bounds

    def visit(chosen, available):
        nonlocal nodes, color_prunes
        nodes += 1
        if nodes & 255 == 1 and peak_rss_bytes() > 50_000_000:
            raise BudgetExceeded("resident memory guard")
        if len(chosen) + available.bit_count() < target:
            return None
        order, bounds = color_sort(available)
        for i in range(len(order)-1, -1, -1):
            if len(chosen) + bounds[i] < target:
                color_prunes += 1
                return None
            v = order[i]
            extended = chosen + [v]
            if len(extended) == target:
                return extended
            answer = visit(extended, available & adjacency[v])
            if answer is not None:
                return answer
            available &= ~(1 << v)
        return None

    root_order, root_bounds = color_sort((1 << len(adjacency))-1)
    root_coloring = [0] * len(adjacency)
    for v, color in zip(root_order, root_bounds):
        root_coloring[v] = color
    answer = visit([], (1 << len(adjacency))-1)
    return answer, {"search_nodes": nodes, "color_bound_prunes": color_prunes,
                    "initial_greedy_color_count": max(root_bounds),
                    "initial_greedy_coloring": root_coloring}


def main():
    started = time.process_time()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).parent / "data" / "odd-cover-section-clique.json")
    args = parser.parse_args()
    # The OS CPU limit includes interpreter startup. The earlier timer leaves
    # time to serialize completed cases if a graph's search is interrupted.
    resource.setrlimit(resource.RLIMIT_CPU, (1, 1))
    # macOS rejects setting RLIMIT_RSS in this execution environment. The
    # fixed-size graph uses little memory; enforce and record resident usage
    # at search entry, every 256 nodes, and before writing the result.
    signal.signal(signal.SIGPROF, alarm_handler)
    signal.setitimer(signal.ITIMER_PROF, max(0.01, 0.60-time.process_time()))
    source = Path(__file__).parent / "data" / "section-diversity.json"
    reports, interrupted, active_index = [], None, None
    report = {"scope": "Target 14-clique only in the 18 saved regular 45-block section representatives",
              "source_path": source.name,
              "target_clique_size": 14,
              "hard_cpu_limit_seconds": 1,
              "resident_memory_limit_bytes": 50_000_000,
              "representatives": reports,
              "is_complete_design": False}
    try:
        raw = source.read_bytes()
        data = json.loads(raw)
        assert len(data["representatives"]) == 18
        report["source_sha256"] = hashlib.sha256(raw).hexdigest()
        report["source_code_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        for index, representative in enumerate(data["representatives"]):
            active_index = index
            masks, adjacency = graph_from_bases(representative["blocks"])
            witness, metadata = target_clique(adjacency, 14)
            result = {"representative_index": index,
                      "orbit_representative": representative["orbit_representative"],
                      "status": "CLIQUE_FOUND" if witness is not None else "NO_CLIQUE_AT_LEAST_14",
                      "search_complete": True,
                      "vertex_count": 45,
                      "graph_degree": 28,
                      "adjacency_hex": [hex(row) for row in adjacency],
                      **metadata}
            if witness is not None:
                assert len(witness) == len(set(witness)) == 14
                assert all((masks[u] & masks[v]).bit_count() == 1
                           for position, u in enumerate(witness) for v in witness[:position])
                result["clique_vertex_indices"] = witness
                result["clique_blocks"] = [representative["blocks"][v] for v in witness]
                result["ruling_type_verified"] = False
            reports.append(result)
            if witness is not None:
                break
    except BudgetExceeded as error:
        interrupted = str(error)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    report["completed_representative_count"] = len(reports)
    report["unexamined_representative_indices"] = list(range(len(reports), 18))
    report["interruption"] = interrupted
    report["interrupted_representative_index"] = active_index if interrupted else None
    report["status"] = ("CLIQUE_FOUND" if any(row["status"] == "CLIQUE_FOUND" for row in reports)
                        else "ALL_18_EXCLUDED" if len(reports) == 18 else "UNKNOWN")
    report["cpu_seconds"] = time.process_time()-started
    report["peak_rss_bytes"] = peak_rss_bytes()
    assert report["peak_rss_bytes"] <= 50_000_000
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "representatives"}, indent=2))


if __name__ == "__main__":
    main()
