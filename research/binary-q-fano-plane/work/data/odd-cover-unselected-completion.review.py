"""One independent bounded audit of saved CNF and geometric provenance.

Read frozen residual data; do not enumerate geometric candidates or run a solver.
The original candidate IDs are explicitly mapped to the prepared SAT variables.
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


DATA = Path(__file__).resolve().parent
WORK = DATA.parent
PREFIX = DATA / "odd-cover-unselected-completion"
GENERATOR = WORK / "odd_cover_unselected_completion.py"
GENERATOR_HASH = "f93e0b80597d3026eff2ae4ffa2ab60218d448cefb6b41d82c515a198e9d4165"
FROZEN = {
    DATA / "odd-cover-unselected-residual.json": "f01e3737ee09f7d8251385f155f075254556dbe323a911cdbbbd236b18f414e2",
    WORK / "odd-cover-unselected-residual.py": "e0df337725dde89ef268a6b46f4027899edf04f968d04ecea5382326172d1bcb",
    DATA / "odd-cover-unselected-coupling.json": "22a64922616f307a795deaaacc5ee140eab8752f6d5c9c09e0a5cfc57e6afe4c",
}
CNF = PREFIX.with_suffix(".cnf")
GEOMETRY = PREFIX.with_suffix(".geometry.json")
ENCODING = PREFIX.with_suffix(".encoding.json")
REPORT = PREFIX.with_suffix(".review.json")
CLAIM = PREFIX.with_suffix(".review.started.json")
CPU_STOP = 0.70
MEMORY_STOP = 100_000_000


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    hasher = sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def artifact(path):
    return {"path": str(path), "bytes": path.stat().st_size, "sha256": digest(path)}


def read_json(path):
    with path.open() as stream:
        return json.load(stream)


def rss():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)


class BudgetStop(Exception):
    pass


def main():
    require(not REPORT.exists() and not CLAIM.exists(), "This independent audit has already started")
    started = process_time()
    claim = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "reviewer_source_sha256": digest(Path(__file__)),
        "maximum_attempts": 1,
        "cpu_budget_seconds": 1,
        "early_cpu_stop_seconds": CPU_STOP,
        "memory_budget_bytes": MEMORY_STOP,
        "solver_invocations": 0,
        "geometric_candidate_enumeration": False,
    }
    with CLAIM.open("x") as stream:
        json.dump(claim, stream, indent=2, sort_keys=True)
        stream.write("\n")
    resource.setrlimit(resource.RLIMIT_CPU, (1, 2))
    report = {**claim, "verdict": "INCOMPLETE", "audit_complete": False}
    phase = "hash_binding"

    def check_budget():
        if process_time() - started >= CPU_STOP:
            raise BudgetStop("cpu_budget")
        if rss() >= MEMORY_STOP:
            raise BudgetStop("memory_budget")

    def timer_stop(*_):
        raise BudgetStop("cpu_timer")

    old_handler = signal.signal(signal.SIGPROF, timer_stop)
    signal.setitimer(signal.ITIMER_PROF, CPU_STOP)
    try:
        tracked = [*FROZEN, GENERATOR, CNF, GEOMETRY, ENCODING]
        before = {str(path): artifact(path) for path in tracked}
        for path, expected in FROZEN.items():
            require(before[str(path)]["sha256"] == expected, "frozen input hash: " + str(path))
        require(before[str(GENERATOR)]["sha256"] == GENERATOR_HASH, "generator source hash")
        report.update(
            cnf_sha256=before[str(CNF)]["sha256"],
            generator_source_sha256=GENERATOR_HASH,
            geometry_sha256=before[str(GEOMETRY)]["sha256"],
            encoding_sha256=before[str(ENCODING)]["sha256"],
            audited_artifacts=before,
        )
        encoding = read_json(ENCODING)
        require(encoding["source_sha256"] == GENERATOR_HASH, "manifest generator hash")
        require(encoding["inputs"] == {str(path): before[str(path)] for path in FROZEN}, "manifest input binding")
        require(encoding["files"] == {".cnf": before[str(CNF)], ".geometry.json": before[str(GEOMETRY)]},
                "manifest prepared-file binding")
        for key, expected in {
            "variables": 1898, "clauses": 46585, "positive_row_clauses": 1848,
            "pairwise_at_most_one_clauses": 44737, "auxiliary_variables": 0,
            "symmetry_constraints": 0, "solver_invocations": 0,
        }.items():
            require(encoding[key] == expected, "manifest count: " + key)
        check_budget()

        phase = "variable_and_seed_provenance"
        residual = read_json(DATA / "odd-cover-unselected-residual.json")
        seed = read_json(DATA / "odd-cover-unselected-coupling.json")
        geometry = read_json(GEOMETRY)
        require(residual["model_complete"] is True and residual["incidence_complete"] is True
                and residual["zero_row_count"] == 0, "incomplete residual input")
        allowed = [row for row in residual["candidates"] if row["allowed"]]
        require(len(allowed) == 1898, "allowed candidate count")
        expected_variables = [
            {"variable": number, "residual_candidate_id": row["candidate_id"], "basis": row["basis"]}
            for number, row in enumerate(allowed, 1)
        ]
        require(geometry["variables"] == expected_variables, "variable-to-candidate or basis mapping")
        variable_for_candidate = {row["residual_candidate_id"]: row["variable"] for row in expected_variables}
        require(len(variable_for_candidate) == 1898, "variable mapping is not bijective")
        require(geometry["fixed_119_bases"] == seed["blocks"] and len(seed["blocks"]) == 119, "fixed seed provenance")
        require(geometry["variable_count"] == 1898 and geometry["residual_row_count"] == 1848
                and geometry["required_selected_candidates"] == 264, "geometry counts")
        ambient = {row["line_id"]: row for row in residual["ambient_disjoint_lines"]}
        residual_rows = residual["residual_rows"]
        require(len(ambient) == 2240 and len(residual_rows) == 1848, "original row universe")
        residual_ids = {row["line_id"] for row in residual_rows}
        require(len(residual_ids) == 1848 and residual_ids == {
            number for number, row in ambient.items() if row["occupied_by_old_block_id"] is None
        }, "residual row identity")
        check_budget()

        phase = "all_original_rows_and_cnf_clauses"
        expected_rows = []
        occurrences = Counter()
        clause_count = 0
        pair_count = 0

        def check_clause(stream, expected):
            nonlocal clause_count
            raw = stream.readline()
            require(raw != "", "CNF ended before all expected clauses")
            parsed = [int(word) for word in raw.split()]
            require(parsed == [*expected, 0], "CNF differs from exact original-row encoding")
            require(all(1 <= abs(value) <= 1898 for value in expected), "unexpected auxiliary variable")
            clause_count += 1

        with CNF.open() as stream:
            require(stream.readline().strip() == "p cnf 1898 46585", "CNF header")
            for row_number, row in enumerate(residual_rows, 1):
                line_id = row["line_id"]
                positive = [variable_for_candidate[candidate_id] for candidate_id in row["compatible_candidate_ids"]]
                require(positive and len(positive) == len(set(positive)), "empty or repeated residual variable")
                first_clause = clause_count + 1
                check_clause(stream, positive)
                for left, right in combinations(positive, 2):
                    check_clause(stream, [-left, -right])
                    pair_count += 1
                expected_rows.append({
                    "residual_line_id": line_id,
                    "nonzero_points": ambient[line_id]["nonzero_points"],
                    "variables": positive,
                    "first_clause_1based": first_clause,
                    "clause_count": clause_count - first_clause + 1,
                })
                occurrences.update(positive)
                if row_number % 16 == 0:
                    check_budget()
            require(stream.read() == "", "extra CNF clause or data")
        require(clause_count == 46585 and pair_count == 44737, "exact clause count")
        require(geometry["rows"] == expected_rows, "complete original-row provenance")
        require(set(occurrences) == set(range(1, 1899)) and set(occurrences.values()) == {7},
                "candidate must occur in seven original residual rows")
        require(sum(occurrences.values()) == 13286, "incidence count")

        phase = "final_file_binding"
        for path in tracked:
            require(artifact(path) == before[str(path)], "audited file changed: " + str(path))
        check_budget()
        report.update(
            verdict="PASS", audit_complete=True,
            variable_count=1898, variable_candidate_bijection_verified=True,
            fixed_119_bases_verified=True, original_residual_rows_checked=1848,
            original_clause_count_checked=46585, at_least_one_clauses_checked=1848,
            pairwise_at_most_one_clauses_checked=44737, incidence_count_checked=13286,
            every_variable_occurs_on_seven_rows=True,
            auxiliary_variables=0, symmetry_constraints=0,
            all_frozen_and_prepared_hashes_verified=True,
            scope="Only the exact CNF encoding of the frozen residual model; satisfiability undecided",
        )
    except BudgetStop as error:
        report.update(verdict="INCOMPLETE", audit_complete=False, stop_reason=str(error))
    except BaseException as error:
        report.update(verdict="FAIL", audit_complete=False, exception=repr(error))
        raise
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, old_handler)
        report.update(last_phase=phase, claim_sha256=digest(CLAIM),
                      cpu_seconds_before_report_write=process_time() - started,
                      peak_rss_bytes_before_report_write=rss(),
                      resource_measurement_boundary="Before final small JSON serialization and printing")
        with REPORT.open("x") as stream:
            json.dump(report, stream, indent=2, sort_keys=True)
            stream.write("\n")
        print(json.dumps({key: report[key] for key in (
            "verdict", "audit_complete", "cpu_seconds_before_report_write",
            "peak_rss_bytes_before_report_write")}, indent=2))


if __name__ == "__main__":
    main()
