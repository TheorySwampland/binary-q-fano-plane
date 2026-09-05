"""Find local external-point stars in eighteen explicit regular sections.

A star is a 21-line spread in the residual directions, not a full extension.
This deterministic exact-cover backtrack imposes no symmetry. One CPU budget
covers input verification, every representative, search, and certificates.
"""

from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import resource
import signal
from time import monotonic, process_time


DATA = Path(__file__).resolve().parent / "data"
ALL_POINTS = (1 << 63) - 1


class SearchStop(Exception):
    pass


def bits(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def span(basis):
    result = {0}
    for vector in basis:
        assert 0 < vector < 64
        result |= {point ^ vector for point in tuple(result)}
    return frozenset(result)


def line_catalog():
    lines = sorted({tuple(sorted((a, b, a ^ b)))
                    for a in range(1, 64) for b in range(a + 1, 64)})
    assert len(lines) == 651
    return lines


def residual_geometry(record, lines):
    blocks = [span(basis) for basis in record["blocks"]]
    assert len(blocks) == len(set(blocks)) == 45
    assert all(len(block) == 8 for block in blocks)
    degrees = Counter(point for block in blocks for point in block if point)
    assert len(degrees) == 63 and set(degrees.values()) == {5}
    coverage = [sum(set(line) <= block for block in blocks) for line in lines]
    assert Counter(coverage) == {0: 336, 1: 315}
    residual = [line for line, count in zip(lines, coverage) if not count]
    masks = [sum(1 << (point - 1) for point in line) for line in residual]
    by_point = [0] * 63
    for index, line in enumerate(residual):
        for point in line:
            by_point[point - 1] |= 1 << index
    assert all(mask.bit_count() == 16 for mask in by_point)
    conflicts = [by_point[a - 1] | by_point[b - 1] | by_point[c - 1]
                 for a, b, c in residual]
    return blocks, residual, masks, by_point, conflicts


class CoverSearch:
    def __init__(self, masks, by_point, conflicts, node_limit):
        self.masks = masks
        self.by_point = by_point
        self.conflicts = conflicts
        self.node_limit = node_limit
        self.nodes = self.branches = self.memo_hits = 0
        self.closed = set()
        self.proof = []
        self.path = []
        self.best = []

    def visit(self, uncovered, available):
        self.nodes += 1
        if self.nodes > self.node_limit:
            raise SearchStop("per-representative node guard")
        if len(self.path) > len(self.best):
            self.best = list(self.path)
        if not uncovered:
            return list(self.path)
        if uncovered in self.closed:
            self.memo_hits += 1
            return None
        selected_point = selected_rows = None
        fewest = 337
        for point in bits(uncovered):
            choices = available & self.by_point[point]
            count = choices.bit_count()
            if count < fewest:
                fewest = count
                selected_point, selected_rows = point, choices
                if count <= 1:
                    break
        for index in bits(selected_rows):
            self.branches += 1
            self.path.append(index)
            result = self.visit(uncovered ^ self.masks[index],
                                available & ~self.conflicts[index])
            self.path.pop()
            if result is not None:
                return result
        self.closed.add(uncovered)
        # Postorder proof: every possible child is already a closed state.
        self.proof.append([hex(uncovered), selected_point + 1])
        return None

    def statistics(self):
        return {"visited_nodes": self.nodes, "branch_attempts": self.branches,
                "memo_hits": self.memo_hits, "closed_states": len(self.closed),
                "deepest_partial_spread_size": len(self.best)}


def verify_spread(indices, residual, blocks, complete):
    selected = [residual[index] for index in indices]
    assert len(selected) == len(set(selected))
    covered = set()
    bases = []
    for line in selected:
        a, b, c = line
        assert a ^ b == c
        assert not (covered & set(line))
        assert all(not set(line) <= block for block in blocks)
        basis = [a, b]
        assert span(basis) == frozenset((0, a, b, c))
        bases.append(basis)
        covered.update(line)
    if complete:
        assert len(selected) == 21 and covered == set(range(1, 64))
    return {"line_indices": indices, "line_bases": bases,
            "line_vectors": [list(line) for line in selected],
            "covered_points": sorted(covered),
            "point_partition_verified": complete,
            "pairwise_disjoint_verified": True,
            "all_directions_residual_verified": True}


def verify_closed_proof(proof, masks, by_point):
    closed = set()
    for encoded, point in proof:
        uncovered = int(encoded, 16)
        assert uncovered and uncovered & (1 << (point - 1))
        choices = [index for index in bits(by_point[point - 1])
                   if masks[index] & uncovered == masks[index]]
        assert all(uncovered ^ masks[index] in closed for index in choices)
        assert uncovered not in closed
        closed.add(uncovered)
    assert ALL_POINTS in closed


def run(args):
    started, cpu_started = monotonic(), process_time()
    source = args.input.read_bytes()
    data = json.loads(source)
    assert len(data["representatives"]) == 18
    lines = line_catalog()
    report = {"scope": "Residual line spreads for the eighteen listed regular H sections; a local 21-block external-point star only, no full 381-block extension claim.",
              "input_sha256": sha256(source).hexdigest(),
              "runner_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
              "cpu_limit_seconds": args.cpu_seconds,
              "search_symmetry_restrictions": None,
              "line_order": "Lexicographically sorted nonzero vector triples; per-section residual subsequence.",
              "representatives": [], "status": "in progress"}

    def stop(*_):
        raise SearchStop("total CPU alarm")

    signal.signal(signal.SIGPROF, stop)
    # Reserve time for final certificate serialization within the total limit.
    current = search = geometry = None
    try:
        remaining = args.cpu_seconds - (process_time() - cpu_started) - 0.35
        if remaining <= 0:
            raise SearchStop("input exhausted the CPU allowance")
        signal.setitimer(signal.ITIMER_PROF, remaining)
        for index, record in enumerate(data["representatives"]):
            current = {"representative_index": index,
                       "orbit_representative": record["orbit_representative"]}
            search = geometry = None
            geometry = residual_geometry(record, lines)
            blocks, residual, masks, by_point, conflicts = geometry
            search = CoverSearch(masks, by_point, conflicts, args.node_limit)
            solution = search.visit(ALL_POINTS, (1 << 336) - 1)
            current.update(search.statistics())
            if solution is not None:
                current.update(status="spread found",
                               witness=verify_spread(solution, residual, blocks, True))
            else:
                verify_closed_proof(search.proof, masks, by_point)
                current.update(status="exhaustive no-spread result; external review required",
                               proof_convention="Postorder [uncovered-point-mask hex, branch point]; all residual lines through the branch point contained in the mask must lead to previously closed masks.",
                               closed_state_proof=search.proof)
            report["representatives"].append(current)
            print(json.dumps({"representative_index": index, "status": current["status"],
                              **search.statistics()}), flush=True)
            current = None
        report["status"] = "all eighteen representative checks completed"
    except SearchStop as error:
        report["status"] = "bounded prefix only; no claim for unfinished representative"
        report["stop_reason"] = str(error)
        if current is not None:
            current["status"] = "unfinished"
            if search is not None:
                current.update(search.statistics())
                if geometry is not None:
                    blocks, residual, *_ = geometry
                    current["partial_witness"] = verify_spread(search.best, residual, blocks, False)
            report["representatives"].append(current)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    report.update(cpu_seconds=round(process_time() - cpu_started, 6),
                  wall_seconds=round(monotonic() - started, 6),
                  peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                  complete_design_found=False)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    assert process_time() - cpu_started < args.cpu_seconds
    print(json.dumps({key: report[key] for key in
                      ("status", "cpu_seconds", "wall_seconds", "peak_rss_bytes")}), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DATA / "section-diversity.json")
    parser.add_argument("--output", type=Path, default=DATA / "residual-star.json")
    parser.add_argument("--cpu-seconds", type=float, default=5)
    parser.add_argument("--node-limit", type=int, default=100000)
    args = parser.parse_args()
    if not 0.5 <= args.cpu_seconds <= 5:
        parser.error("CPU budget must be between 0.5 and five seconds")
    if not 1 <= args.node_limit <= 100000:
        parser.error("node limit must be between one and 100000 per representative")
    if args.output.exists():
        parser.error("output exists; preserve it and choose a fresh output path")
    run(args)


if __name__ == "__main__":
    main()
