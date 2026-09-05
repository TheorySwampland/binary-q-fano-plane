"""Exact five-deletion/six-addition search in the fixed 923-plane donor pool.

Shared new candidates are assigned to the first donor. Complete earlier
neutral-hybrid and radius-four certificates restrict a positive exchange to
positive-deficit splits 2+4, 3+3, or 4+2 with exactly five old neighbors.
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


class PackingFound(Exception):
    def __init__(self, witness):
        self.witness = witness


def rss_bytes():
    value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return value if sys.platform == "darwin" else value * 1024


def guard():
    if rss_bytes() >= 190_000_000:
        raise BudgetExceeded("resident_memory_guard")


def cpu_alarm(signum, frame):
    raise BudgetExceeded("cpu_guard")


def indices(mask):
    answer = []
    while mask:
        bit = mask & -mask
        answer.append(bit.bit_length()-1)
        mask ^= bit
    return answer


def submasks(mask, minimum, maximum):
    subset = mask
    while subset:
        if minimum <= subset.bit_count() <= maximum:
            yield subset
        subset = (subset-1) & mask


def image(v, columns):
    result = 0
    for i in indices(v):
        result ^= columns[i]
    return result


def points(basis):
    span = [0]
    for v in basis:
        span += [x ^ v for x in span]
    assert len(basis) == 3 and len(set(span)) == 8
    return tuple(sorted(set(span)-{0}))


def lines(block):
    return frozenset(tuple(sorted((a, b, a ^ b))) for a, b in combinations(block, 2))


def load_model(directory, report):
    source = directory / "construction-escape-next-singer-three.json"
    old_run = json.loads(source.read_text())
    assert [row["scalar"] for row in old_run["sources"]] == [1, 2, 3]
    parts, source_rows, basis_map = [], [], {}
    for item in old_run["sources"]:
        path = directory / item["path"]
        raw = path.read_bytes()
        assert hashlib.sha256(raw).hexdigest() == item["sha256"]
        columns = item["linear_map_columns"]
        assert len(columns) == 7 and len({image(v, columns) for v in range(128)}) == 128
        bases = [[image(v, columns) for v in basis] for basis in json.loads(raw)["blocks"]]
        part = [points(basis) for basis in bases]
        assert len(part) == len(set(part)) == 314
        assert len(set().union(*(lines(block) for block in part))) == 2198
        parts.append(part)
        basis_map.update(zip(part, bases))
        source_rows.append({"path": path.name, "sha256": item["sha256"],
                            "linear_map_columns": columns, "scalar": item["scalar"]})
    assert source_rows[0]["linear_map_columns"] == [1 << i for i in range(7)]
    # The old radius-four proof concerns this alias; verify literal bases.
    alias = directory / "construction-residual-0-k34.json"
    assert json.loads(alias.read_text())["blocks"] == json.loads(
        (directory / source_rows[0]["path"]).read_text())["blocks"]
    radius_path = directory / "general-local-trade-r4.json"
    radius_raw = radius_path.read_bytes()
    radius = json.loads(radius_raw)
    assert radius["source"] == alias.name
    assert radius["source_sha256"] == hashlib.sha256(alias.read_bytes()).hexdigest()
    assert radius["max_deleted_blocks"] == 4 and radius["proof_check"]["verified"]
    assert radius["status"] == "UNSAT_VERIFIED within deletion radius"
    neutral_path = directory / "construction-hybrid-singer-neutral.json"
    neutral_raw = neutral_path.read_bytes()
    neutral = json.loads(neutral_raw)
    assert [row["sha256"] for row in neutral["sources"]] == [row["sha256"] for row in source_rows]
    assert [row["scalar"] for row in neutral["sources"]] == [1, 2, 3]
    assert [row["matrix_columns"] for row in neutral["sources"]] == [row["linear_map_columns"] for row in source_rows]
    complete = neutral["neutral_hybrid"]
    assert complete["all_requested_closures_completed"]
    assert complete["unique_hybrids_checked"] == 11 and complete["positive_exchange"] is None
    assert len(complete["pair_summaries"]) == 3
    assert all(row["all_closed_sets_enumerated"] for row in complete["pair_summaries"])
    assert [row["pair"] for row in complete["pair_summaries"]] == [[0, 1], [0, 2], [1, 2]]
    old = parts[0]
    owner = {line: i for i, block in enumerate(old) for line in lines(block)}
    left = sorted(set(parts[1])-set(old))
    right = sorted(set(parts[2])-set(old)-set(parts[1]))
    assert len(set().union(*map(set, parts))) == 923
    assert (len(left), len(right)) == (309, 300)
    right_owner = {line: j for j, block in enumerate(right) for line in lines(block)}
    catalogs = []
    for side, blocks in enumerate((left, right)):
        rows = []
        for j, block in enumerate(blocks):
            incident = lines(block)
            neighbors = sum(1 << v for v in {owner[line] for line in incident if line in owner})
            assert 1 <= neighbors.bit_count() <= 7
            cross = (sum(1 << v for v in {right_owner[line] for line in incident if line in right_owner})
                     if side == 0 else 0)
            rows.append((j, neighbors, cross))
        catalogs.append(rows)
    report.update({"sources": source_rows,
                   "original_pool_record_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
                   "neutral_complete_record_sha256": hashlib.sha256(neutral_raw).hexdigest(),
                   "radius_four_old_base_alias": alias.name,
                   "radius_four_old_base_alias_sha256": hashlib.sha256(alias.read_bytes()).hexdigest(),
                   "radius_four_base_blocks_literal_equality": True,
                   "radius_four_verified_record_sha256": hashlib.sha256(radius_raw).hexdigest(),
                   "radius_four_status": radius["status"],
                   "radius_four_proof_verified": True,
                   "prior_radius_four_reference": "general-local-trade.md and data/general-local-trade-r4.json",
                   "candidate_assignment": "All new planes shared by donors 1 and 2 belong only to donor 1",
                   "candidate_pool_count": 923,
                   "left_candidate_count": 309, "right_candidate_count": 300,
                   "left_candidate_blocks": [basis_map[b] for b in left],
                   "right_candidate_blocks": [basis_map[b] for b in right],
                   "left_old_neighbor_masks": [hex(row[1]) for row in catalogs[0]],
                   "right_old_neighbor_masks": [hex(row[1]) for row in catalogs[1]],
                   "left_cross_conflict_masks": [hex(row[2]) for row in catalogs[0]]})
    return old, left, right, basis_map, catalogs


def subset_catalog(rows, statistics):
    eligible = [row for row in rows if row[1].bit_count() <= 5]
    by_size = {k: {} for k in (2, 3, 4)}
    statistics.update({"eligible_candidate_count": len(eligible),
                       "old_neighbor_degree_histogram": dict(sorted(Counter(row[1].bit_count() for row in eligible).items())),
                       "recursion_nodes": 0, "complete": False})

    def visit(start, selected, neighborhood, forbidden, depth):
        statistics["recursion_nodes"] += 1
        if statistics["recursion_nodes"] & 255 == 1:
            guard()
        for position in range(start, len(eligible)):
            j, old_mask, cross_mask = eligible[position]
            new_neighbors = neighborhood | old_mask
            cardinality = new_neighbors.bit_count()
            if cardinality > 5:
                continue
            new_selected, new_forbidden = selected | (1 << j), forbidden | cross_mask
            size = depth+1
            if size >= 2 and cardinality > size:
                by_size[size].setdefault(new_neighbors, []).append((new_selected, new_forbidden))
            # A zero-deficit prefix can extend to positive deficit; retain it.
            if size < 4:
                visit(position+1, new_selected, new_neighbors, new_forbidden, size)

    visit(0, 0, 0, 0, 0)
    statistics["complete"] = True
    statistics["subset_count_by_size"] = {k: sum(map(len, groups.values())) for k, groups in by_size.items()}
    statistics["subset_count_by_size_and_neighbor_count"] = {
        k: dict(sorted(Counter({n: sum(len(rows) for mask, rows in groups.items() if mask.bit_count() == n)
                                for n in range(k+1, 6)}).items())) for k, groups in by_size.items()}
    statistics["subsets"] = {k: [[hex(mask), hex(selected)] for mask, entries in sorted(groups.items())
                                 for selected, forbidden in entries] for k, groups in by_size.items()}
    return by_size


def examine_pairs(old, left, right, basis_map, left_catalog, right_catalog, report):
    checks, seen = [], set()
    report["pair_checks"] = checks
    splits = report["split_statistics"] = {}

    def check(split, lm, le, rm, re):
        selected_left, forbidden = le
        selected_right, unused = re
        key = selected_left, selected_right
        assert key not in seen
        seen.add(key)
        combined = lm | rm
        assert combined.bit_count() == 5
        collision = forbidden & selected_right
        row = {"split": list(split), "left_selection": hex(selected_left),
               "right_selection": hex(selected_right), "deleted_old_mask": hex(combined)}
        splits[split]["candidate_pair_count"] += 1
        if len(checks) & 255 == 0:
            guard()
        if collision:
            r = (collision & -collision).bit_length()-1
            for l in indices(selected_left):
                common = lines(left[l]) & lines(right[r])
                if common:
                    row["conflicting_candidate_pair"] = [l, r]
                    row["common_line_points"] = list(min(common))
                    break
            assert "common_line_points" in row
            checks.append(row)
            return
        added = [left[j] for j in indices(selected_left)] + [right[j] for j in indices(selected_right)]
        remaining = [block for j, block in enumerate(old) if not (combined & (1 << j))]
        packing = remaining + added
        assert len(added) == 6 and len(packing) == len(set(packing)) == 315
        covered = [line for block in packing for line in lines(block)]
        assert len(covered) == len(set(covered)) == 2205
        row["positive_gain"] = 1
        checks.append(row)
        raise PackingFound({"blocks": [basis_map[block] for block in packing],
                            "added_blocks": [basis_map[block] for block in added],
                            "removed_old_indices": indices(combined),
                            "block_count": 315, "covered_lines": 2205,
                            "uncovered_lines": 462, "partial_packing_valid": True,
                            "is_complete_design": False})

    for split in ((2, 4), (3, 3), (4, 2)):
        splits[split] = {"candidate_pair_count": 0, "complete": False}
        a, b = split
        if split == (2, 4):
            for rm, right_entries in right_catalog[4].items():
                assert rm.bit_count() == 5
                for lm in submasks(rm, 3, 5):
                    for le in left_catalog[2].get(lm, ()):
                        for re in right_entries:
                            check(split, lm, le, rm, re)
        elif split == (4, 2):
            for lm, left_entries in left_catalog[4].items():
                assert lm.bit_count() == 5
                for rm in submasks(lm, 3, 5):
                    for le in left_entries:
                        for re in right_catalog[2].get(rm, ()):
                            check(split, lm, le, rm, re)
        else:
            # First handle every pair whose left old neighborhood has size 5.
            for lm, left_entries in left_catalog[3].items():
                if lm.bit_count() != 5:
                    continue
                for rm in submasks(lm, 4, 5):
                    for le in left_entries:
                        for re in right_catalog[3].get(rm, ()):
                            check(split, lm, le, rm, re)
            # Then left-size-4/right-size-5 pairs.
            for rm, right_entries in right_catalog[3].items():
                if rm.bit_count() != 5:
                    continue
                for lm in submasks(rm, 4, 4):
                    for le in left_catalog[3].get(lm, ()):
                        for re in right_entries:
                            check(split, lm, le, rm, re)
            # Distinct four-masks have union size 5 iff they share three bits.
            right_by_three = {}
            for rm, entries in right_catalog[3].items():
                if rm.bit_count() == 4:
                    for common in submasks(rm, 3, 3):
                        right_by_three.setdefault(common, []).append((rm, entries))
            skipped = 0
            for lm, left_entries in left_catalog[3].items():
                if lm.bit_count() != 4:
                    continue
                skipped += len(left_entries)*len(right_catalog[3].get(lm, ()))
                for common in submasks(lm, 3, 3):
                    for rm, right_entries in right_by_three.get(common, ()):
                        if rm == lm:
                            continue  # Covered by the prior full-space radius-four proof.
                        for le in left_entries:
                            for re in right_entries:
                                check(split, lm, le, rm, re)
            splits[split]["same_four_neighbor_mask_pairs_covered_by_prior_proof"] = skipped
        splits[split]["complete"] = True


def main():
    started = time.process_time()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).parent / "data" / "construction-shared-deletion.json")
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (2, 2))
    signal.signal(signal.SIGPROF, cpu_alarm)
    signal.setitimer(signal.ITIMER_PROF, max(0.01, 1.40-time.process_time()))
    report = {"scope": "Exactly the fixed 923-plane pool, relative to P0: exclude five old deletions and six new additions, using the cited complete neutral and radius-four prerequisites",
              "source_code_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "hard_cpu_limit_seconds": 2, "resident_memory_limit_bytes": 200_000_000,
              "status": "UNKNOWN", "catalogs": [], "is_complete_design": False}
    try:
        model = load_model(Path(__file__).parent / "data", report)
        old, left, right, basis_map, rows = model
        catalogs = []
        for name, side in zip(("left", "right"), rows):
            statistics = {"side": name}
            report["catalogs"].append(statistics)
            catalogs.append(subset_catalog(side, statistics))
        examine_pairs(old, left, right, basis_map, *catalogs, report)
        assert all(row["complete"] for row in report["catalogs"])
        assert all(row["complete"] for row in report["split_statistics"].values())
        report["status"] = "ALL_RADIUS_FIVE_EXCHANGES_EXCLUDED_IN_FIXED_POOL"
    except PackingFound as result:
        report["status"] = "POSITIVE_PACKING_FOUND"
        report["packing_witness"] = result.witness
    except BudgetExceeded as error:
        report["interruption"] = str(error)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    if "split_statistics" in report:
        report["split_statistics"] = {f"{a}+{b}": value for (a, b), value in report["split_statistics"].items()}
    report["cpu_seconds"] = time.process_time()-started
    report["peak_rss_bytes"] = rss_bytes()
    assert report["peak_rss_bytes"] <= 200_000_000
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items()
                      if key in ("status", "cpu_seconds", "peak_rss_bytes", "split_statistics", "interruption")}, indent=2))


if __name__ == "__main__":
    main()
