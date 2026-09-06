"""Catalog four type2 blocks per new quotient direction over one focal section.

This performs 1820 small binary linear systems and 758296 support-pair
checks.  It parametrizes offsets, without enumerating them, and computes
the weighted count through all 12870 eight-edge masks.  No SAT solver,
graph extension, or Cartesian product of complete block sets is used.
"""

from __future__ import annotations

import argparse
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
INPUT = WORK / "data" / "focal-fourspace-completion-catalog.json"
INPUT_SHA256 = "8a131cf39163ba5c0580d154193be10c3e9dd9cdbbe2839fcb48b76d0f54c457"
CPU_HARD_SECONDS = 2
CPU_ANALYSIS_DEADLINE = 1.5
RSS_STOP_BYTES = 135_000_000
RSS_CHECK_BYTES = 150_000_000
FULL_MASK = (1 << 16) - 1


class ResourceStop(Exception):
    pass


def stop_cpu(signum, frame):
    raise ResourceStop("analysis CPU deadline reached")


def peak_rss():
    value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(value if sys.platform == "darwin" else value * 1024)


def guard():
    if process_time() >= CPU_ANALYSIS_DEADLINE:
        raise ResourceStop("analysis CPU deadline reached")
    if peak_rss() >= RSS_STOP_BYTES:
        raise ResourceStop("resident memory sampling threshold reached")


def parity(value):
    return value.bit_count() & 1


def points(basis):
    answer = {0}
    for x in basis:
        answer |= {y ^ x for y in answer}
    assert len(answer) == 1 << len(basis)
    return tuple(sorted(answer - {0}))


def line(x, y):
    assert x and y and x != y
    return tuple(sorted((x, y, x ^ y)))


def all_lines(values):
    return tuple(sorted({line(x, y) for x, y in combinations(values, 2)}))


def block_lines(basis):
    answer = all_lines(points(basis))
    assert len(answer) == 7
    return answer


def edge_line(edge):
    r, s = divmod(edge, 4)
    return line(8 | r, 12 | s)


def reduce_system(rows):
    """RREF of eight variables; bit 8 stores the right-hand side."""
    reduced = [row | (1 << 8) for row in rows]
    pivots = []
    for col in range(8):
        pivot = next((i for i in range(len(pivots), len(reduced))
                      if reduced[i] & (1 << col)), None)
        if pivot is None:
            continue
        k = len(pivots)
        reduced[k], reduced[pivot] = reduced[pivot], reduced[k]
        for i in range(len(reduced)):
            if i != k and reduced[i] & (1 << col):
                reduced[i] ^= reduced[k]
        pivots.append(col)
    inconsistent = any(row == (1 << 8) for row in reduced)
    if inconsistent:
        return {"consistent": False, "rank": len(pivots),
                "augmented_rank": len(pivots) + 1}
    assert all(row == 0 for row in reduced[len(pivots):])
    particular = sum(1 << col for i, col in enumerate(pivots)
                     if reduced[i] & (1 << 8))
    free = [col for col in range(8) if col not in pivots]
    null_basis = []
    for col in free:
        v = 1 << col
        for i, pivot_col in enumerate(pivots):
            if reduced[i] & (1 << col):
                v |= 1 << pivot_col
        null_basis.append(v)
    assert all(parity(row & particular) == 1 for row in rows)
    assert all(parity(row & v) == 0 for row in rows for v in null_basis)
    assert all(((v >> col) & 1) == (i == j)
               for i, v in enumerate(null_basis) for j, col in enumerate(free))
    return {"consistent": True, "rank": len(pivots),
            "augmented_rank": len(pivots), "pivot_columns": pivots,
            "free_columns": free, "rref_augmented_masks": reduced[:len(pivots)],
            "particular_offset_mask": particular,
            "nullspace_offset_masks": null_basis, "weight": 1 << len(free)}


def support_rows(edges):
    rows = []
    for i, j in combinations(range(4), 2):
        ri, si = divmod(edges[i], 4)
        rj, sj = divmod(edges[j], 4)
        dr, ds = ri ^ rj, si ^ sj
        if dr and ds and dr != ds:
            assert not set(edge_line(edges[i])) & set(edge_line(edges[j]))
            continue
        d = dr or ds
        assert d in (1, 2, 3)
        gamma = ((d & 1) << 1) | ((d >> 1) & 1)
        normal = gamma | (parity(gamma & (ri ^ si)) << 2) | (parity(gamma & ri) << 3)
        assert all(parity(normal & p) == 0
                   for edge in (edges[i], edges[j]) for p in edge_line(edge))
        assert len(set(edge_line(edges[i])) & set(edge_line(edges[j]))) == 1
        row = (gamma << (2 * i)) | (gamma << (2 * j))
        rows.append({"support_positions": [i, j], "edge_ids": [edges[i], edges[j]],
                     "J_hyperplane_normal": normal, "variable_mask": row, "rhs": 1})
    return rows


def prepare_section(report):
    input_bytes = INPUT.read_bytes()
    assert sha256(input_bytes).hexdigest() == INPUT_SHA256
    source = json.loads(input_bytes)
    assert source["complete"] and source["witness"]["verified"]
    assert source["coordinate_values"] == [1, 2, 4, 8, 16, 32]
    witness = source["witness"]
    assert [item["column"] for item in witness["matching_choices"]] == [1, 0, 3, 2]
    assert [item["option_index"] for item in witness["matching_choices"]] == [1, 1, 1, 1]
    section = [tuple(item["construction_basis"]) for item in witness["blocks"]]
    assert len(section) == 45
    assert all(len(b) == 3 and all(0 < x < 64 for x in b) for b in section)
    section_points = [points(b) for b in section]
    assert len(set(section_points)) == 45
    assert Counter(x for ps in section_points for x in ps) == Counter({x: 5 for x in range(1, 64)})
    assert Counter(sum(p < 16 for p in ps) for ps in section_points) == {7: 1, 3: 12, 1: 32}
    old_lines = set()
    for basis in section:
        lines = set(block_lines(basis))
        assert not old_lines & lines
        old_lines |= lines
    assert len(old_lines) == 315
    residual_j = set(all_lines(range(1, 16))) - old_lines
    assert len(residual_j) == 16
    assert residual_j == {edge_line(edge) for edge in range(16)}
    assert all(not set(ell) & {1, 2, 3} for ell in residual_j)
    report["section_input_sha256"] = INPUT_SHA256
    report["section_validation"] = {"block_count": 45, "distinct_line_count": 315,
                                    "point_degree": 5, "residual_J_line_count": 16}
    return section, old_lines


def catalog(report):
    guard()
    section, old_lines = prepare_section(report)
    edge_records = [{"edge_id": edge, "X_index": edge // 4,
                     "Y_index": edge % 4, "P_index": (edge // 4) ^ (edge % 4),
                     "line_points": edge_line(edge)} for edge in range(16)]
    report["edge_catalog"] = edge_records
    rectangles = []
    for normal in range(1, 16):
        if not normal & 3:
            continue
        edges = [edge for edge in range(16)
                 if all(parity(normal & p) == 0 for p in edge_line(edge))]
        assert len(edges) == 4
        rectangles.append({"J_hyperplane_normal": normal, "edge_ids": edges,
                           "support_mask": sum(1 << edge for edge in edges)})
    assert len(rectangles) == 12
    report["forbidden_rectangle_catalog"] = rectangles

    supports = []
    valid = []
    distribution = Counter()
    for index, edges in enumerate(combinations(range(16), 4)):
        if index % 64 == 0:
            guard()
        mask = sum(1 << edge for edge in edges)
        rows = support_rows(edges)
        reduced = reduce_system([row["variable_mask"] for row in rows])
        bad = next((rect for rect in rectangles
                    if (mask & rect["support_mask"]).bit_count() >= 3), None)
        assert reduced["consistent"] == (bad is None)
        item = {"support_index": index, "edge_ids": edges, "support_mask": mask,
                "meeting_pair_count": len(rows), "linear_rows": rows, **reduced}
        if bad is not None:
            item["weight"] = 0
            item["inconsistency_certificate"] = {
                "J_hyperplane_normal": bad["J_hyperplane_normal"],
                "three_edge_ids": [edge for edge in edges
                                   if edge in bad["edge_ids"]][:3]}
        else:
            expected_rank = 5 if len(rows) == 6 else len(rows)
            assert reduced["rank"] == expected_rank
            assert reduced["weight"] == 1 << (8 - expected_rank)
            if len(rows) == 6:
                shared = set.intersection(*(set(edge_line(edge)) for edge in edges))
                assert len(shared) == 1
                item["four_line_star_point"] = next(iter(shared))
            valid.append(item)
        distribution[(len(rows), item["rank"], item["weight"])] += 1
        supports.append(item)
    assert len(supports) == 1820 and len(valid) == 1232
    assert sum(not item["consistent"] for item in supports) == 588
    stars = [item["four_line_star_point"] for item in valid if item["meeting_pair_count"] == 6]
    assert sorted(stars) == list(range(4, 16))
    report["support_catalog"] = supports
    report["support_distribution"] = [
        {"meeting_pair_count": m, "rank": rank, "weight": weight, "count": count}
        for (m, rank, weight), count in sorted(distribution.items())]
    report["support_count"] = 1820
    report["valid_support_count"] = 1232
    report["invalid_support_count"] = 588
    report["support_catalog_complete"] = True

    eight_counts = {sum(1 << edge for edge in edges): 0
                    for edges in combinations(range(16), 8)}
    assert len(eight_counts) == 12870
    pair_checks = 0
    disjoint_pairs = 0
    mask_weight = [(item["support_mask"], item["weight"]) for item in valid]
    for i, (mask_a, weight_a) in enumerate(mask_weight):
        if i % 16 == 0:
            guard()
        for j in range(i + 1, len(mask_weight)):
            mask_b, weight_b = mask_weight[j]
            pair_checks += 1
            if not mask_a & mask_b:
                disjoint_pairs += 1
                eight_counts[mask_a | mask_b] += 2 * weight_a * weight_b
    assert pair_checks == 758296
    assert all(0 <= value <= 70 * 256 ** 2 for value in eight_counts.values())
    total = sum(value * eight_counts[FULL_MASK ^ mask]
                for mask, value in eight_counts.items())
    assert total <= 63063000 * (1 << 32)
    report["support_pair_check_count"] = pair_checks
    report["disjoint_unordered_valid_support_pair_count"] = disjoint_pairs
    report["eight_edge_weight_catalog"] = [
        {"edge_mask": mask, "ordered_two_direction_count": eight_counts[mask]}
        for mask in sorted(eight_counts)]
    report["eight_edge_mask_count"] = len(eight_counts)
    report["zero_eight_edge_mask_count"] = sum(value == 0 for value in eight_counts.values())
    report["four_labeled_direction_extension_count"] = total
    report["four_labeled_direction_extension_count_decimal"] = str(total)
    report["weighted_count_complete"] = True

    by_mask = {item["support_mask"]: item for item in valid}
    new_blocks = []
    selected_supports = []
    for color in range(4):
        mask = 15 << (4 * color)
        item = by_mask[mask]
        particular = item["particular_offset_mask"]
        selected_supports.append({"quotient_direction": 4 + color,
                                  "original_direction_vector": (4 + color) << 4,
                                  "support_mask": mask, "support_index": item["support_index"],
                                  "particular_offset_mask": particular})
        for position, edge in enumerate(item["edge_ids"]):
            r, s = divmod(edge, 4)
            offset = (particular >> (2 * position)) & 3
            basis = (8 | r, 12 | s, ((4 + color) << 4) | offset)
            ps = points(basis)
            assert tuple(p for p in ps if p < 64) == edge_line(edge)
            assert tuple(p for p in ps if p < 16) == edge_line(edge)
            new_blocks.append({"edge_id": edge, "quotient_direction": 4 + color,
                               "offset_R_coordinate": offset, "construction_basis": basis})
    assert len(new_blocks) == 16
    combined = section + [tuple(item["construction_basis"]) for item in new_blocks]
    combined_points = [points(basis) for basis in combined]
    assert len(set(combined_points)) == 61
    occupied = set(old_lines)
    for item in new_blocks:
        lines = set(block_lines(item["construction_basis"]))
        assert not occupied & lines
        occupied |= lines
    assert len(occupied) == 427
    assert Counter(item["quotient_direction"] for item in new_blocks) == {4: 4, 5: 4, 6: 4, 7: 4}
    assert set(all_lines(range(1, 16))) <= occupied
    assert total > 0
    report["witness"] = {"verified": True, "block_count": 61,
                         "distinct_line_count": 427,
                         "selected_support": selected_supports, "new_type2_blocks": new_blocks,
                         "all_original_construction_bases": combined,
                         "covered_line_points": sorted(occupied)}
    guard()
    assert sha256(INPUT.read_bytes()).hexdigest() == INPUT_SHA256
    assert sha256(Path(__file__).read_bytes()).hexdigest() == report["source_sha256"]
    report["complete"] = True
    report["status"] = "TYPE2_SUPPORT_AND_WEIGHT_CATALOG_COMPLETE_WITH_61_BLOCK_WITNESS"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise SystemExit("Refusing to overwrite an existing output file")
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_HARD_SECONDS, CPU_HARD_SECONDS))
    signal.signal(signal.SIGPROF, stop_cpu)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, CPU_ANALYSIS_DEADLINE - process_time()))
    report = {"complete": False, "status": "INCOMPLETE",
              "scope": "Fixed canonical focal 45-block section; all sixteen missing type2 blocks only",
              "counts_are_for_labeled_quotient_directions": True,
              "full_design_completion_is_not_asserted": True,
              "source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
              "budget": {"hard_cpu_seconds": CPU_HARD_SECONDS,
                         "analysis_cpu_deadline_seconds": CPU_ANALYSIS_DEADLINE,
                         "rss_sample_stop_bytes": RSS_STOP_BYTES,
                         "peak_rss_check_bytes": RSS_CHECK_BYTES,
                         "memory_limit_method": "peak RSS monitoring, not a hard address-space limit"}}
    code = 0
    try:
        catalog(report)
    except ResourceStop as error:
        report["complete"] = False
        report["status"] = "INCOMPLETE_RESOURCE_STOP"
        report["error"] = str(error)
        code = 2
    except Exception as error:
        report["complete"] = False
        report["status"] = "ERROR"
        report["error"] = f"{type(error).__name__}: {error}"
        code = 1
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    report["process_cpu_seconds_before_serialization"] = process_time()
    report["peak_rss_before_serialization_bytes"] = peak_rss()
    if report["peak_rss_before_serialization_bytes"] >= RSS_CHECK_BYTES:
        report["complete"] = False
        report["status"] = "INCOMPLETE_RESOURCE_STOP"
        report["error"] = "peak RSS exceeds budget before serialization"
        code = 2
    with args.output.open("x") as output:
        json.dump(report, output, sort_keys=True, separators=(",", ":"))
        output.write("\n")
    after_write_cpu = process_time()
    after_write_rss = peak_rss()
    within_budget = after_write_cpu < CPU_HARD_SECONDS and after_write_rss < RSS_CHECK_BYTES
    if not within_budget:
        code = 2
    summary = {key: report.get(key) for key in (
        "complete", "status", "support_count", "valid_support_count", "invalid_support_count",
        "support_pair_check_count", "eight_edge_mask_count", "zero_eight_edge_mask_count",
        "four_labeled_direction_extension_count_decimal", "source_sha256", "error")}
    summary.update({"process_cpu_seconds_after_write": after_write_cpu,
                    "peak_rss_after_write_bytes": after_write_rss,
                    "within_budget": within_budget, "exit_code": code})
    print(json.dumps(summary))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
