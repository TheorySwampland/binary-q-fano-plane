"""Check one fixed F16 extension and its complete local type1 catalog.

The canonical witness and field coordinates are fixed.  No SAT solver,
completion search, field-parameter scan, or section scan is performed.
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
CPU_HARD_SECONDS = 1
CPU_ANALYSIS_DEADLINE = 0.65
RSS_STOP_BYTES = 90_000_000
RSS_CHECK_BYTES = 100_000_000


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


def multiply(a, b):
    answer = 0
    while b:
        if b & 1:
            answer ^= a
        a <<= 1
        b >>= 1
        if a & 16:
            a ^= 0b10011
    return answer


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


def evaluate(a, b, c, t):
    return ((a if t & 1 else 0) ^ (b if t & 2 else 0)
            ^ (c if t & 4 else 0))


def restricted_line(t, second, y, z):
    return line((t << 4) | y, (second << 4) | z)


def diagnose(report):
    guard()
    input_bytes = INPUT.read_bytes()
    source = json.loads(input_bytes)
    assert source["complete"] and source["witness"]["verified"]
    assert source["coordinate_values"] == [1, 2, 4, 8, 16, 32]
    witness = source["witness"]
    assert [item["column"] for item in witness["matching_choices"]] == [1, 0, 3, 2]
    assert [item["option_index"] for item in witness["matching_choices"]] == [1, 1, 1, 1]
    section = [tuple(item["construction_basis"]) for item in witness["blocks"]]
    assert len(section) == 45 and all(len(b) == 3 and all(0 < x < 64 for x in b) for b in section)
    section_points = [points(b) for b in section]
    assert len(set(section_points)) == 45
    assert Counter(x for ps in section_points for x in ps) == Counter({x: 5 for x in range(1, 64)})
    j_intersections = [sum(x < 16 for x in ps) for ps in section_points]
    assert Counter(j_intersections) == {7: 1, 3: 12, 1: 32}
    assert set(section_points[j_intersections.index(7)]) == set(range(1, 8))
    for x in range(16, 64):
        containing = [j_intersections[i] for i, ps in enumerate(section_points) if x in ps]
        assert Counter(containing) == {3: 1, 1: 4}

    line_catalog = all_lines(range(1, 128))
    assert len(line_catalog) == 2667
    line_id = {item: i for i, item in enumerate(line_catalog)}
    h_line_ids = [i for i, item in enumerate(line_catalog) if all(x < 64 for x in item)]
    assert len(h_line_ids) == 651
    old_owner = {}
    for i, basis in enumerate(section):
        for item in block_lines(basis):
            assert item not in old_owner
            old_owner[item] = i
    assert len(old_owner) == 315

    original_type1_maps = []
    original_allowed_maps = []
    original_map_owner = {}
    for a in range(16):
        for b in range(16):
            graph_line = line(16 | a, 32 | b)
            if graph_line in old_owner:
                owner = old_owner[graph_line]
                assert j_intersections[owner] == 1
                original_type1_maps.append((a, b))
                original_map_owner[(a, b)] = owner
            else:
                original_allowed_maps.append((a, b))
    assert len(original_type1_maps) == len(original_allowed_maps) == 128
    assert Counter(original_map_owner.values()) == Counter({i: 4 for i, k in enumerate(j_intersections) if k == 1})
    assert all(Counter(evaluate(a, b, 0, t) for a, b in original_allowed_maps)
               == Counter({x: 8 for x in range(16)}) for t in (1, 2, 3))

    graph_columns = [(a, b, multiply(2, a) ^ multiply(4, b)) for a, b in original_allowed_maps]
    graphs = [(16 | a, 32 | b, 64 | c) for a, b, c in graph_columns]
    packing = section + graphs
    packing_points = [points(b) for b in packing]
    assert len(set(packing_points)) == 173
    assert all(not any(x < 16 for x in ps) for ps in packing_points[45:])
    packing_owner = {}
    for i, basis in enumerate(packing):
        for item in block_lines(basis):
            assert item not in packing_owner, (item, packing_owner.get(item), i)
            packing_owner[item] = i
    assert len(packing_owner) == 1211
    h_remaining = [line_catalog[i] for i in h_line_ids if line_catalog[i] not in packing_owner]
    assert len(h_remaining) == 208
    cut_lines = [item for item in h_remaining if sum(x < 16 for x in item) == 1]
    j_remaining = [item for item in h_remaining if all(x < 16 for x in item)]
    assert len(cut_lines) == 192 and len(j_remaining) == 16

    report.update({"input": {"path": str(INPUT.relative_to(WORK)),
                              "sha256": sha256(input_bytes).hexdigest(),
                              "canonical_source_sha256": source["source_sha256"],
                              "matching_choices": witness["matching_choices"]},
                   "field": {"polynomial_binary": 0b10011, "polynomial": "X^4 + X + 1",
                             "lambda_integer": 2, "J_basis_field_values": [1, 2, 4, 8],
                             "Q_basis_original_values": [16, 32, 64]},
                   "line_catalog_dimension_seven": line_catalog,
                   "line_ids_in_original_H": h_line_ids,
                   "original_45_owner_by_651_lines": [old_owner.get(line_catalog[i]) for i in h_line_ids],
                   "packing_owner_by_2667_lines": [packing_owner.get(item) for item in line_catalog],
                   "packing": {"block_count": 173, "section_count": 45, "graph_count": 128,
                               "block_bases": packing, "graph_columns": graph_columns,
                               "covered_line_count": 1211,
                               "original_type1_map_pairs": original_type1_maps,
                               "original_allowed_map_pairs": original_allowed_maps,
                               "line_disjointness_verified": True},
                   "uncovered_J_line_ids": [line_id[item] for item in j_remaining]})
    guard()

    graph_degrees = []
    degree_obstructions = []
    for t in range(1, 8):
        for x in range(16):
            owners = [45 + i for i, (a, b, c) in enumerate(graph_columns) if evaluate(a, b, c, t) == x]
            item = {"quotient_point": t, "J_coordinate": x, "original_vector": (t << 4) | x,
                    "degree": len(owners), "graph_block_ids": owners}
            graph_degrees.append(item)
            if t in (1, 2, 3):
                assert len(owners) == 8
            if len(owners) not in (6, 8, 10, 12, 14):
                degree_obstructions.append(item)
    report["graph_point_degrees"] = graph_degrees
    report["graph_point_degree_obstructions"] = degree_obstructions

    plane_models = []
    rows = []
    row_lookup = {}
    for t in (1, 2, 3):
        other = min(s for s in (1, 2, 3) if s != t)
        for s in (0, other):
            second = 4 ^ s
            mid = len(plane_models)

            def transform(a, b):
                c = multiply(2, a) ^ multiply(4, b)
                return evaluate(a, b, c, t), evaluate(a, b, c, second)

            assert len({transform(a, b) for a in range(16) for b in range(16)}) == 256
            remaining_maps = {transform(a, b) for a, b in original_type1_maps}
            selected_maps = {transform(a, b): 45 + i for i, (a, b) in enumerate(original_allowed_maps)}
            assert len(remaining_maps) == len(selected_maps) == 128
            assert not (remaining_maps & selected_maps.keys())
            row_ids = []
            for y, z in sorted(remaining_maps):
                rid = len(rows)
                item = restricted_line(t, second, y, z)
                assert item not in packing_owner
                row_lookup[mid, y, z] = rid
                row_ids.append(rid)
                rows.append({"plane_id": mid, "map_pair": [y, z], "line_id": line_id[item],
                             "old_section_rejections": [], "eligible_proposals": [],
                             "legal_type1_candidate_ids": []})
            plane_models.append({"quotient_basis": [t, second], "t_in_A": t, "coset_s": s,
                                 "row_ids": row_ids, "remaining_maps": remaining_maps,
                                 "selected_maps": selected_maps})
    assert len(plane_models) == 6 and len(rows) == 768
    assert len({item["line_id"] for item in rows}) == 768
    report["graph_rows"] = rows
    report["quotient_planes"] = [{k: v for k, v in item.items() if k not in ("remaining_maps", "selected_maps")}
                                  for item in plane_models]

    cut_options = {item: [] for item in cut_lines}
    candidates = []
    candidate_by_key = {}
    report["legal_type1_candidates"] = candidates
    proposal_count = 0
    old_rejection_count = 0
    graph_rejection_count = 0
    accepted_associations = 0
    for rid, row in enumerate(rows):
        if rid % 32 == 0:
            guard()
        mid = row["plane_id"]
        model = plane_models[mid]
        t, second = model["quotient_basis"]
        y, z = row["map_pair"]
        remaining_maps = model["remaining_maps"]
        for p in range(1, 16):
            cut = line(p, (t << 4) | y)
            if cut in old_owner:
                row["old_section_rejections"].append({"J_point": p, "packing_block_id": old_owner[cut],
                                                       "conflict_line_id": line_id[cut]})
                old_rejection_count += 1
                continue
            assert cut in cut_options and cut not in packing_owner
            proposal_count += 1
            tile = [(y ^ (p if a else 0), z ^ (p if b else 0)) for a in range(2) for b in range(2)]
            failed = next((item for item in tile if item not in remaining_maps), None)
            if failed is not None:
                conflict = restricted_line(t, second, *failed)
                owner = model["selected_maps"][failed]
                assert packing_owner[conflict] == owner and owner >= 45
                row["eligible_proposals"].append({"J_point": p, "legal": False,
                                                   "covered_map_pair": failed,
                                                   "packing_block_id": owner,
                                                   "conflict_line_id": line_id[conflict]})
                graph_rejection_count += 1
                continue
            covered_rows = sorted(row_lookup[mid, a, b] for a, b in tile)
            assert len(set(covered_rows)) == 4 and rid in covered_rows
            key = (mid, p, min(tile))
            if key not in candidate_by_key:
                cid = len(candidates)
                candidate_by_key[key] = cid
                basis = (p, (t << 4) | y, (second << 4) | z)
                covered_lines = block_lines(basis)
                assert not (set(covered_lines) & packing_owner.keys())
                assert {x for x in points(basis) if x < 64} == set(cut)
                actual_graph_lines = {line_id[item] for item in covered_lines if not any(x < 16 for x in item)}
                assert actual_graph_lines == {rows[j]["line_id"] for j in covered_rows}
                candidates.append({"basis": basis, "plane_id": mid, "J_point": p,
                                   "graph_row_ids": covered_rows, "internal_cut_line_id": line_id[cut],
                                   "all_line_ids": [line_id[item] for item in covered_lines]})
                cut_options[cut].append(cid)
            cid = candidate_by_key[key]
            assert candidates[cid]["graph_row_ids"] == covered_rows
            row["eligible_proposals"].append({"J_point": p, "legal": True, "candidate_id": cid})
            row["legal_type1_candidate_ids"].append(cid)
            accepted_associations += 1
        assert len(row["old_section_rejections"]) == 7
        assert len(row["eligible_proposals"]) == 8
        assert {item["J_point"] for item in row["old_section_rejections"] + row["eligible_proposals"]} == set(range(1, 16))
    assert proposal_count == 6144 and old_rejection_count == 5376
    assert accepted_associations == 4 * len(candidates)
    assert graph_rejection_count + accepted_associations == 6144
    assert len(candidates) <= 1536
    zero_graph_rows = [i for i, row in enumerate(rows) if not row["legal_type1_candidate_ids"]]
    zero_cuts = [item for item in cut_lines if not cut_options[item]]
    obstruction_kinds = []
    if degree_obstructions:
        obstruction_kinds.append("graph_point_degree")
    if zero_graph_rows:
        obstruction_kinds.append("zero_graph_row")
    if zero_cuts:
        obstruction_kinds.append("zero_internal_type1_cut")
    report.update({"eligible_proposal_count": proposal_count,
                   "old_section_rejected_association_count": old_rejection_count,
                   "graph_rejected_association_count": graph_rejection_count,
                   "accepted_association_count": accepted_associations,
                   "legal_type1_candidate_count": len(candidates),
                   "legal_type1_count_by_plane": [sum(item["plane_id"] == m for item in candidates) for m in range(6)],
                   "zero_graph_row_ids": zero_graph_rows,
                   "zero_graph_row_witnesses": [{"row_id": i, "line_id": rows[i]["line_id"],
                                                  "all_fifteen_rejections_are_in_graph_row_record": True}
                                                 for i in zero_graph_rows],
                   "internal_type1_cuts": [{"line_id": line_id[item], "legal_type1_candidate_ids": cut_options[item]}
                                            for item in cut_lines],
                   "zero_internal_type1_cut_line_ids": [line_id[item] for item in zero_cuts],
                   "graph_row_option_histogram": dict(sorted(Counter(len(row["legal_type1_candidate_ids"]) for row in rows).items())),
                   "obstruction_kinds": obstruction_kinds,
                   "all_six_plane_models_complete": True, "all_6144_eligible_proposals_examined": True,
                   "status": ("FIXED_173_PACKING_HAS_EXTENSION_OBSTRUCTION" if obstruction_kinds
                              else "TYPE1_CANDIDATE_CATALOG_COMPLETE_NOT_SOLVED")})
    guard()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("output exists; choose a fresh path")
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_HARD_SECONDS, CPU_HARD_SECONDS))
    signal.signal(signal.SIGPROF, stop_cpu)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, CPU_ANALYSIS_DEADLINE - process_time()))
    report = {"status": "INCOMPLETE", "solver_called": False,
              "full_design_constructed": False, "new_type2_blocks_selected": False,
              "all_six_plane_models_complete": False, "all_6144_eligible_proposals_examined": False,
              "source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
              "scope": "one canonical 45 witness, fixed F16 coordinates, fixed 128 graph blocks",
              "resource_limit": {"hard_process_cpu_seconds": CPU_HARD_SECONDS,
                                 "analysis_process_cpu_deadline": CPU_ANALYSIS_DEADLINE,
                                 "rss_stop_bytes": RSS_STOP_BYTES, "rss_check_bytes": RSS_CHECK_BYTES}}
    code = 0
    try:
        diagnose(report)
    except ResourceStop as error:
        report["status"] = "INCOMPLETE_RESOURCE_LIMIT"
        report["interruption"] = str(error)
        code = 2
    except Exception as error:
        report["status"] = "ERROR"
        report["error"] = repr(error)
        code = 1
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        report["analysis_process_cpu_seconds"] = process_time()
        report["peak_rss_before_serialization_bytes"] = peak_rss()
        if report["peak_rss_before_serialization_bytes"] >= RSS_CHECK_BYTES:
            report["status"] = "INCOMPLETE_MEMORY_LIMIT"
            code = 2
    with args.output.open("x") as handle:
        json.dump(report, handle, indent=2)
        handle.write("\n")
    after_write_cpu = process_time()
    after_write_rss = peak_rss()
    within_budget = after_write_cpu < CPU_HARD_SECONDS and after_write_rss < RSS_CHECK_BYTES
    if not within_budget:
        code = 2
    summary = {key: report.get(key) for key in (
        "status", "eligible_proposal_count", "legal_type1_candidate_count",
        "legal_type1_count_by_plane", "obstruction_kinds", "analysis_process_cpu_seconds",
        "peak_rss_before_serialization_bytes", "source_sha256", "error")}
    summary.update({"process_cpu_seconds_after_write": after_write_cpu,
                    "peak_rss_after_write_bytes": after_write_rss,
                    "within_budget": within_budget})
    print(json.dumps(summary))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
