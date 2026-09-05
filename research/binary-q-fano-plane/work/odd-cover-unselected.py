"""One authorized small lift diagnostic for one fixed quotient-line prototype.

No SAT library or native solver is used. The source fixes eta=0 and P0. It
enumerates at most 192 candidate lines in V/P0, then performs a single bounded
exact-cover search. A persistent exclusive claim prevents a repeated attempt.
"""

from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import resource
import signal
import sys
from time import process_time


WORK = Path(__file__).resolve().parent
PREFIX = WORK / "data/odd-cover-unselected-lift"
OUTPUT = PREFIX.with_suffix(".json")
CLAIM = PREFIX.with_suffix(".started.json")
MEMORY_BUDGET = 100_000_000
SEARCH_CPU_STOP = 0.80
# U is F8 + <h>, with F8 encoded by bits 0,1,2 and h by bit 3.
H = 8
PROTOTYPE = [(H, 4, 1), (H, 5, 2), (H, 7, 1),
             (6, 7, 1), (4, 7, 1), (5, 6, 1), (5, 7, 1),
             (H ^ 4, H ^ 5, 1), (H ^ 6, H ^ 7, 2),
             (H ^ 4, H ^ 7, 1), (H ^ 5, H ^ 6, 1),
             (H ^ 4, H ^ 6, 1)]


def save_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def peak_rss():
    scale = 1 if sys.platform == "darwin" else 1024
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * scale


class BudgetStop(Exception):
    def __init__(self, reason, prefix):
        super().__init__(reason)
        self.reason = reason
        self.prefix = list(prefix)


def validate(neighbor_lines, selected_lines):
    """Check all original 63 nonzero points, independently of search masks."""
    all_lines = neighbor_lines + selected_lines
    assert len(neighbor_lines) == 9 and len(selected_lines) == 14
    assert len(all_lines) == len(set(all_lines)) == 23
    for line in all_lines:
        assert len(line) == 3 and all(type(x) is int and 0 < x < 64 for x in line)
        assert len(set(line)) == 3 and line[0] ^ line[1] ^ line[2] == 0
    degrees = Counter(point for line in all_lines for point in line)
    assert set(degrees) == set(range(1, 64))
    assert all(degrees[p] == (3 if p <= 3 else 1) for p in range(1, 64))
    assert (1, 2, 3) not in all_lines
    assert all(sum(p <= 3 for p in line) == 1 for line in neighbor_lines)
    assert all(all(p > 3 for p in line) for line in selected_lines)
    expected = Counter({tuple(sorted((u, v, u ^ v))): count for u, v, count in PROTOTYPE})
    actual = Counter(tuple(sorted(p >> 2 for p in line)) for line in selected_lines)
    assert actual == expected
    return {"valid": True, "original_ambient_dimension": 6,
            "distinct_lines": 23, "Q_line_not_selected": True,
            "Q_points": [1, 2, 3], "Q_point_degree": 3,
            "all_other_60_point_degrees": 1,
            "all_fourteen_lifted_lines_avoid_Q": True,
            "prototype_projection_multiplicity_verified": True,
            "scope": "One local point quotient V/P0 only; no compatible global 383-block lift."}


def main():
    if OUTPUT.exists() or CLAIM.exists():
        raise FileExistsError("This fixed diagnostic has already been attempted")
    started = process_time()
    source_hash = sha256(Path(__file__).read_bytes()).hexdigest()
    claim = {"created_utc": datetime.now(timezone.utc).isoformat(),
             "source_sha256": source_hash, "maximum_attempts": 1,
             "scope": "Fixed eta=0, P0 and fourteen-line prototype only",
             "cpu_budget_seconds": 1, "search_cpu_stop_seconds": SEARCH_CPU_STOP,
             "memory_budget_bytes": MEMORY_BUDGET, "maximum_candidates": 192}
    with CLAIM.open("x") as stream:
        stream.write(json.dumps(claim, indent=2, sort_keys=True) + "\n")
    resource.setrlimit(resource.RLIMIT_CPU, (1, 2))
    selected = []
    nodes = 0
    candidates = []
    report = {**claim, "outcome": "UNKNOWN", "decision_complete": False,
              "candidate_enumeration_complete": False,
              "exhaustive_search_complete": False, "native_solver_invocations": 0}

    def check_budget():
        if process_time() - started >= SEARCH_CPU_STOP:
            raise BudgetStop("cpu_budget", selected)
        if peak_rss() >= MEMORY_BUDGET:
            raise BudgetStop("memory_budget", selected)

    def interrupted(*_):
        raise BudgetStop("cpu_timer", selected)

    previous_handler = signal.signal(signal.SIGPROF, interrupted)
    signal.setitimer(signal.ITIMER_PROF, SEARCH_CPU_STOP)
    try:
        # V/P0 uses low bits for B/P0=F2^2 and the next four for U.
        # P0 is the functional with kernel K0={0,1,2,3} in the F8 labels.
        neighbors = []
        neighbor_records = []
        for a, single_u in ((1, 2), (2, 4), (3, 6)):
            kernel_point = next(q for q in (1, 2, 3) if (a & q).bit_count() % 2 == 0)
            for u, epsilon, kind in ((H ^ a, 0, "double_zero"),
                                      (H ^ a, 1, "double_one"),
                                      (single_u, 0, "single_eta_zero")):
                q = next(q for q in range(4) if (a & q).bit_count() % 2 == epsilon)
                line = tuple(sorted((kernel_point, (u << 2) | q,
                                     (u << 2) | (q ^ kernel_point))))
                neighbors.append(line)
                neighbor_records.append({"label_a": a, "kind": kind, "points": line})
        removed = [p for line in neighbors for p in line if p > 3]
        assert len(removed) == len(set(removed)) == 18
        remaining_points = sorted(set(range(4, 64)) - set(removed))
        assert len(remaining_points) == 42
        point_index = {p: i for i, p in enumerate(remaining_points)}
        point_candidates = [[] for _ in remaining_points]
        group_candidates = [[] for _ in PROTOTYPE]
        for group, (u, v, count) in enumerate(PROTOTYPE):
            assert count in (1, 2)
            for qu in range(4):
                for qv in range(4):
                    line = tuple(sorted(((u << 2) | qu, (v << 2) | qv,
                                         ((u ^ v) << 2) | (qu ^ qv))))
                    if not all(p in point_index for p in line):
                        continue
                    mask = sum(1 << point_index[p] for p in line)
                    index = len(candidates)
                    candidates.append({"group": group, "points": line, "mask": mask})
                    group_candidates[group].append(index)
                    for p in line:
                        point_candidates[point_index[p]].append(index)
            check_budget()
        assert len(candidates) <= 192
        assert len({c["points"] for c in candidates}) == len(candidates)
        report.update(candidate_enumeration_complete=True,
                      candidate_count=len(candidates),
                      candidate_count_by_group=list(map(len, group_candidates)),
                      neighbor_lines=neighbor_records,
                      remaining_points=remaining_points,
                      prototype=[{"u": u, "v": v, "multiplicity": n} for u, v, n in PROTOTYPE])
        full_mask = (1 << 42) - 1
        required = [n for _, _, n in PROTOTYPE]

        def search(covered):
            nonlocal nodes
            nodes += 1
            check_budget()
            if covered == full_mask:
                assert not any(required) and len(selected) == 14
                return list(selected)
            # Every remaining group copy must still have an available line.
            for group, count in enumerate(required):
                if count and sum(not (candidates[i]["mask"] & covered)
                                 for i in group_candidates[group]) < count:
                    return None
            best = None
            uncovered = full_mask ^ covered
            while uncovered:
                bit = uncovered & -uncovered
                point = bit.bit_length() - 1
                options = [i for i in point_candidates[point]
                           if required[candidates[i]["group"]]
                           and not (candidates[i]["mask"] & covered)]
                if not options:
                    return None
                if best is None or len(options) < len(best):
                    best = options
                uncovered ^= bit
            for i in best:
                item = candidates[i]
                group = item["group"]
                required[group] -= 1
                selected.append(i)
                answer = search(covered | item["mask"])
                selected.pop()
                required[group] += 1
                if answer is not None:
                    return answer
            return None

        answer = search(0)
        if answer is None:
            report.update(outcome="UNSAT for this fixed local lift prototype",
                          decision_complete=True, exhaustive_search_complete=True,
                          stop_reason="entire_search_tree_exhausted")
        else:
            # Disable the early search timer before validating a complete witness.
            signal.setitimer(signal.ITIMER_PROF, 0)
            lines = [candidates[i]["points"] for i in answer]
            verification = validate(neighbors, lines)
            report.update(outcome="SAT: one explicit local point-quotient lift",
                          decision_complete=True, exhaustive_search_complete=False,
                          stop_reason="verified_witness_found",
                          selected_candidate_indices=answer,
                          selected_lines=lines, validation=verification)
    except BudgetStop as error:
        report.update(outcome="UNKNOWN bounded fixed-prototype diagnostic",
                      stop_reason=error.reason,
                      unfinished_selected_candidate_prefix=error.prefix,
                      decision_complete=False, exhaustive_search_complete=False)
    except BaseException as error:
        report.update(outcome="INCOMPLETE after an exception", exception=repr(error),
                      decision_complete=False, exhaustive_search_complete=False)
        raise
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, previous_handler)
        report.update(search_nodes=nodes, cpu_seconds=process_time() - started,
                      peak_rss_bytes=peak_rss(),
                      native_solver_invocations=0,
                      claim_sha256=sha256(CLAIM.read_bytes()).hexdigest())
        save_json(OUTPUT, report)
        print(json.dumps({key: report[key] for key in
                          ("outcome", "decision_complete", "exhaustive_search_complete",
                           "search_nodes", "cpu_seconds", "peak_rss_bytes")}, indent=2))


if __name__ == "__main__":
    main()
