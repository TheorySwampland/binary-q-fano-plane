"""Prepare the complete residual exact-cover model of one frozen 119-block set.

This is deterministic candidate enumeration, not a solver. Root schedules its
unique execution after static review. No candidate family or seed is varied.
"""

from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import resource
import signal
import sys
from time import process_time


WORK = Path(__file__).resolve().parent
DATA = WORK / "data"
RESULT = DATA / "odd-cover-unselected-residual.json"
CLAIM = DATA / "odd-cover-unselected-residual.started.json"
INPUTS = {
    DATA / "odd-cover-unselected-coupling.json": "22a64922616f307a795deaaacc5ee140eab8752f6d5c9c09e0a5cfc57e6afe4c",
    WORK / "odd-cover-unselected-coupling.py": "b8b4f6e976dc9b2b4ada59e5e6e506fea4de21248ab4c140a7e68b79d880ae08",
}
EARLY_CPU_STOP = 0.70
MEMORY_STOP = 100_000_000


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def span(basis):
    points = {0}
    for vector in basis:
        points |= {point ^ vector for point in tuple(points)}
    return frozenset(points)


def lines(points):
    nonzero = sorted(points - {0})
    return {tuple(sorted((a, b, a ^ b))) for a, b in combinations(nonzero, 2)}


def peak_rss():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)


class BudgetStop(Exception):
    pass


def main():
    if RESULT.exists() or CLAIM.exists():
        raise FileExistsError("This fixed residual model preparation has already started")
    started = process_time()
    claim = {"created_utc": datetime.now(timezone.utc).isoformat(),
             "source_sha256": digest(Path(__file__)),
             "input_sha256": {str(path): value for path, value in INPUTS.items()},
             "maximum_attempts": 1, "cpu_budget_seconds": 1,
             "early_cpu_stop_seconds": EARLY_CPU_STOP, "memory_budget_bytes": MEMORY_STOP,
             "scope": "All B-disjoint blocks extending only the frozen 119-block partial configuration"}
    with CLAIM.open("x") as stream:
        stream.write(json.dumps(claim, indent=2, sort_keys=True) + "\n")
    resource.setrlimit(resource.RLIMIT_CPU, (1, 2))
    report = {**claim, "outcome": "INCOMPLETE", "model_complete": False,
              "fixed_seed_infeasibility_certified": False, "native_solver_invocations": 0,
              "search_invocations": 0, "target_additional_block_count": 264,
              "raw_candidate_enumeration_complete": False,
              "residual_row_enumeration_complete": False, "incidence_complete": False,
              "projection_spaces": [], "ambient_disjoint_lines": [],
              "candidates": [], "residual_rows": [], "zero_row_line_ids": []}
    phase = "input_validation"

    def check_budget():
        if process_time() - started >= EARLY_CPU_STOP:
            raise BudgetStop("cpu_budget")
        if peak_rss() >= MEMORY_STOP:
            raise BudgetStop("memory_budget")

    def timer_stop(*_):
        raise BudgetStop("cpu_timer")

    old_handler = signal.signal(signal.SIGPROF, timer_stop)
    signal.setitimer(signal.ITIMER_PROF, EARLY_CPU_STOP)
    try:
        for path, expected in INPUTS.items():
            require(digest(path) == expected, "input hash: " + str(path))
        saved = json.loads((DATA / "odd-cover-unselected-coupling.json").read_text())
        bases = saved["blocks"]
        require(len(bases) == 119, "input block count")
        old_spans = []
        old_lines = Counter()
        old_line_owner = {}
        old_points = Counter()
        B = frozenset(range(8))
        for block_id, basis in enumerate(bases, 1):
            require(len(basis) == 3 and all(type(v) is int and 0 < v < 128 for v in basis), "input basis")
            block = span(basis)
            require(len(block) == 8, "input rank")
            block_lines = lines(block)
            require(len(block_lines) == 7, "input block line count")
            old_spans.append(block)
            old_lines.update(block_lines)
            old_points.update(block - {0})
            for line in block_lines:
                if not set(line).intersection(B):
                    require(line not in old_line_owner, "old disjoint line repeated")
                    old_line_owner[line] = block_id
        require(len(set(old_spans)) == 119 and B not in old_spans, "input distinctness")
        require(Counter(len(block & B) for block in old_spans) == {4: 21, 2: 98}, "input intersection type")
        B_lines = lines(B)
        require(all(old_lines[line] == 3 for line in B_lines), "input B multiplicity")
        exterior = {line: count for line, count in old_lines.items() if line not in B_lines}
        require(len(exterior) == 812 and set(exterior.values()) == {1}, "input exterior multiplicity")
        require(len(old_line_owner) == 392 and all(old_points[p] == 23 for p in range(1, 8)), "input saturation")
        require(Counter(old_points[p] for p in range(8, 128)) == {5: 84, 7: 36}, "input point degree")
        check_budget()

        phase = "ambient_line_enumeration"
        # Enumerate original seven-dimensional lines from point pairs, then keep
        # exactly those having no nonzero point in B. This does not use graph maps.
        all_disjoint = sorted({tuple(sorted((a, b, a ^ b)))
                               for a, b in combinations(range(8, 128), 2) if a ^ b >= 8})
        require(len(all_disjoint) == 2240, "ambient disjoint line count")
        line_id = {line: index for index, line in enumerate(all_disjoint, 1)}
        require(set(old_line_owner) <= set(all_disjoint), "occupied universe")
        occupied_ids = {line_id[line] for line in old_line_owner}
        residual_ids = sorted(set(line_id.values()) - occupied_ids)
        require(len(residual_ids) == 1848, "residual line count")
        report["ambient_disjoint_lines"] = [
            {"line_id": index, "nonzero_points": line,
             "occupied_by_old_block_id": old_line_owner.get(line)}
            for index, line in enumerate(all_disjoint, 1)]
        raw_incidence = [[] for _ in range(2241)]
        allowed_incidence = [[] for _ in range(2241)]
        report["residual_rows"] = [{"line_id": index, "compatible_candidate_ids": allowed_incidence[index]}
                                   for index in residual_ids]
        report["residual_row_enumeration_complete"] = True
        check_budget()

        phase = "projection_space_enumeration"
        projection_keys = set()
        for normal in range(1, 16):
            J = frozenset(u for u in range(16) if (normal & u).bit_count() % 2 == 0)
            require(len(J) == 8, "projection dimension")
            chosen = []
            generated = frozenset({0})
            for u in sorted(J - {0}):
                if u not in generated:
                    chosen.append(u)
                    generated = span(chosen)
            require(len(chosen) == 3 and generated == J and J not in projection_keys, "projection basis")
            projection_keys.add(J)
            old_contained = sum(all(v >> 3 in J for v in block) for block in old_spans)
            report["projection_spaces"].append({"normal": normal, "basis": chosen,
                                                "nonzero_points": sorted(J - {0}),
                                                "old_contained_blocks": old_contained,
                                                "required_new_blocks": 47 - old_contained})
        require(len(projection_keys) == 15, "all projection spaces")
        require(Counter(row["required_new_blocks"] for row in report["projection_spaces"])
                == {12: 1, 16: 7, 20: 7}, "projection quota")
        check_budget()

        phase = "graph_candidate_enumeration"
        seen = set()
        allowed_by_projection = Counter()
        allowed_count = 0
        for projection in report["projection_spaces"]:
            normal, J_basis = projection["normal"], projection["basis"]
            for map_code in range(512):
                basis = [(u << 3) | ((map_code >> (3 * i)) & 7) for i, u in enumerate(J_basis)]
                block = span(basis)
                require(len(block) == 8 and block & B == {0}, "candidate rank or intersection")
                require(block not in seen, "repeated graph candidate")
                seen.add(block)
                block_lines = lines(block)
                require(len(block_lines) == 7 and block_lines <= line_id.keys(), "candidate original lines")
                ids = sorted(line_id[line] for line in block_lines)
                witnesses = occupied_ids.intersection(ids)
                witness = min(witnesses) if witnesses else None
                candidate_id = len(report["candidates"]) + 1
                record = {"candidate_id": candidate_id, "projection_normal": normal,
                          "map_code": map_code, "basis": basis, "line_ids": ids,
                          "allowed": witness is None, "rejection_occupied_line_id": witness}
                report["candidates"].append(record)
                for index in ids:
                    raw_incidence[index].append(candidate_id)
                    if witness is None:
                        allowed_incidence[index].append(candidate_id)
                if witness is None:
                    allowed_count += 1
                    allowed_by_projection[normal] += 1
                if candidate_id % 32 == 0:
                    check_budget()
        require(len(seen) == len(report["candidates"]) == 7680, "all graph candidates")
        require(all(len(row) == 24 for row in raw_incidence[1:]), "raw row degree")
        require(sum(map(len, raw_incidence)) == 7680 * 7, "raw incidence total")
        report["raw_candidate_enumeration_complete"] = True

        phase = "complete_incidence_validation"
        require(all(not allowed_incidence[index] for index in occupied_ids), "allowed occupied incidence")
        require(sum(len(allowed_incidence[index]) for index in residual_ids) == 7 * allowed_count,
                "allowed incidence total")
        require(all(len(allowed_incidence[index]) <= 24 for index in residual_ids), "filtered degree bound")
        require(allowed_count <= 6336, "filtered candidate bound")
        for projection in report["projection_spaces"]:
            projection["raw_candidate_count"] = 512
            projection["allowed_candidate_count"] = allowed_by_projection[projection["normal"]]
        zeros = [index for index in residual_ids if not allowed_incidence[index]]
        report["zero_row_line_ids"] = zeros
        if zeros:
            first = zeros[0]
            report["first_zero_row_certificate"] = {
                "line_id": first, "nonzero_points": all_disjoint[first - 1],
                "all_24_containing_raw_candidates": [
                    {"candidate_id": candidate_id,
                     "rejection_occupied_line_id": report["candidates"][candidate_id - 1]["rejection_occupied_line_id"]}
                    for candidate_id in raw_incidence[first]]}
            require(all(row["rejection_occupied_line_id"] in occupied_ids
                        for row in report["first_zero_row_certificate"]["all_24_containing_raw_candidates"]),
                    "zero row rejection witnesses")
        report["external_point_required_new_degree"] = {str(p): 21 - old_points[p] for p in range(8, 128)}
        report.update(raw_candidate_count=7680, allowed_candidate_count=allowed_count,
                      rejected_candidate_count=7680 - allowed_count,
                      occupied_disjoint_line_count=392, residual_line_count=1848,
                      allowed_incidence_count=7 * allowed_count,
                      residual_row_degree_histogram=dict(sorted(Counter(len(allowed_incidence[index])
                                                                        for index in residual_ids).items())),
                      zero_row_count=len(zeros))
        check_budget()
        report.update(model_complete=True, incidence_complete=True,
                      fixed_seed_infeasibility_certified=bool(zeros),
                      outcome=("INFEASIBLE fixed 119-block seed: a residual line has no compatible block"
                               if zeros else "PREPARED complete residual model; feasibility undecided"))
    except BudgetStop as error:
        report.update(outcome="INCOMPLETE bounded model preparation", stop_reason=str(error),
                      model_complete=False, fixed_seed_infeasibility_certified=False)
    except BaseException as error:
        report.update(outcome="INCOMPLETE after exception", exception=repr(error),
                      model_complete=False, fixed_seed_infeasibility_certified=False)
        raise
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, old_handler)
        report.update(last_phase=phase, claim_sha256=digest(CLAIM),
                      cpu_seconds_before_report_write=process_time() - started,
                      peak_rss_bytes_before_report_write=peak_rss(),
                      resource_measurement_boundary="Internal measurements precede final JSON serialization and printing")
        RESULT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps({key: report[key] for key in
                         ("outcome", "model_complete", "fixed_seed_infeasibility_certified",
                          "cpu_seconds_before_report_write", "peak_rss_bytes_before_report_write")}
                        | {key: report[key] for key in
                           ("raw_candidate_count", "allowed_candidate_count", "residual_line_count",
                            "zero_row_count", "residual_row_degree_histogram") if key in report}, indent=2))


if __name__ == "__main__":
    main()
