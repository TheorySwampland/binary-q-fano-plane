"""One independent exact replay of one saved fractional candidate.

Prepare-only source until explicitly invoked with --check.  This module never
imports a research module or an LP package and never invokes a solver.  The
mathematical verdict comes from direct substitution into the frozen original
1848-row, 1898-column incidence system.
"""

from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import resource
import signal
import sys
from time import monotonic, process_time


WORK = Path(__file__).resolve().parent
DATA = WORK / "data"
SOURCE = WORK / "odd_cover_unselected_fractional_run.py"
GEOMETRY = DATA / "odd-cover-unselected-completion.geometry.json"
QUOTIENT = DATA / "odd-cover-unselected-fractional.quotient.json"
RUN_CLAIM = DATA / "odd-cover-unselected-fractional.run.started.json"
WORKER_CLAIM = DATA / "odd-cover-unselected-fractional.worker.started.json"
CANDIDATE = DATA / "odd-cover-unselected-fractional.candidate.json"
WORKER_RESULT = DATA / "odd-cover-unselected-fractional.worker.json"
RUN_RESULT = DATA / "odd-cover-unselected-fractional.run.json"
RUN_EXECUTION = DATA / "odd-cover-unselected-fractional.run.execution.json"
SOLVE_LOG = DATA / "odd-cover-unselected-fractional.solve.log"
CLAIM = DATA / "odd-cover-unselected-fractional.review.started.json"
OUTPUT = DATA / "odd-cover-unselected-fractional.review.json"
SOURCE_HASH = "4219261eb4e6edbb146b152ad7b47a077c2dd5cd8de5200ddde32afab5de20d3"
INPUT_HASHES = {
    GEOMETRY.name: "7de236f6ffa4ac806134d07aab2b41bf5e16ec6bf841b57b7f5ea85b4de17382",
    "odd_cover_unselected_fractional_prepare.py": "4ee8192037277a11eb2c92fea2157d0bde14a8b554e434c490d153705ae74c48",
    "odd-cover-unselected-fractional.prepare.started.json": "87f7890d908ed68ef88f2db46cf119e25c971539e19cb7ad6c2e5cb755274dc5",
    QUOTIENT.name: "aa867b2be054dc8de649949c209a3f33fdf13b714dfd0f6d7cfbd2567da27933",
    "odd-cover-unselected-fractional.lp": "934e8b1a055ce70e44a251e82ed308ffd61efdb8694075ede77dff85970b220e",
    "odd-cover-unselected-fractional.prepare.json": "e28c689c42006aa77faee35441e3463a22364a5fd0be14d275b00f284408bee1",
}
VARIABLES = 1898
ROWS = 1848
QUOTIENT_COLUMNS = 272
QUOTIENT_ROWS = 264
FIXED_VARIABLE = 736
FIXED_COLUMN = 111
CPU_GUARD = 0.75
FULL_CPU_LIMIT = 1.0
RSS_GUARD = 100_000_000


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def peak_rss():
    scale = 1 if sys.platform == "darwin" else 1024
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * scale


def guard():
    require(process_time() < CPU_GUARD, "CPU guard reached")
    require(peak_rss() < RSS_GUARD, "RSS guard reached")


def save_new(path, document):
    with path.open("x") as stream:
        json.dump(document, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "Duplicate JSON key: " + key)
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError("Non-finite JSON constant: " + value)


def load_document(path):
    require(path.stat().st_size < 5_000_000, "Input size guard: " + path.name)
    result = json.loads(path.read_text(), object_pairs_hook=unique_object,
                        parse_constant=reject_constant)
    require(type(result) is dict, "JSON document object: " + path.name)
    return result


def strict_integer(value, expected, label):
    require(type(value) is int and value == expected, label)


def fraction_pair(value):
    return [value.numerator, value.denominator]


def parse_vector(encoded, length):
    require(type(encoded) is list and len(encoded) == length, "Exact candidate vector length")
    result = []
    for pair in encoded:
        require(type(pair) is list and len(pair) == 2,
                "A rational coordinate must be an integer pair")
        numerator, denominator = pair
        require(type(numerator) is int and type(denominator) is int and denominator > 0,
                "Rational coordinate needs strict integers and a positive denominator")
        value = Fraction(numerator, denominator)
        require(fraction_pair(value) == pair, "Rational coordinate must be reduced and canonical")
        result.append(value)
    guard()
    return result


def bounded_number(value, limit, label):
    require(type(value) in (int, float) and isfinite(value) and 0 <= value < limit, label)
    return value


def check_execution(candidate, worker, run, worker_claim, run_claim, execution, hashes):
    for record in (candidate, worker, run, worker_claim, run_claim):
        require(record["source_sha256"] == SOURCE_HASH, "Producer source binding")
        require(record["input_sha256"] == INPUT_HASHES, "Producer frozen input bindings")
        require(record["fractional_feasibility"] is None, "Producer retains an unverified mathematical outcome")
        require(record["requires_independent_original_check"] is True,
                "Producer requires an independent original-incidence check")
    require(run_claim["complete"] is False and worker_claim["complete"] is False,
            "Producer claims are initially incomplete")
    require(worker_claim["native_statuses"] == {}, "Worker claim has no prior native status")
    strict_integer(worker_claim["primal_solve_calls"], 0, "Worker claim has no prior primal solve")
    strict_integer(worker_claim["dual_solve_calls"], 0, "Worker claim has no prior dual solve")
    for record in (candidate, worker, worker_claim):
        require(record["parent_claim_sha256"] == hashes[RUN_CLAIM.name], "Parent claim hash binding")
    require(candidate["worker_claim_sha256"] == hashes[WORKER_CLAIM.name], "Worker claim hash binding")
    require(worker["candidate_sha256"] == hashes[CANDIDATE.name], "Worker candidate hash binding")
    artifacts = (RUN_CLAIM, WORKER_CLAIM, CANDIDATE, WORKER_RESULT, SOLVE_LOG)
    require(run["artifact_sha256"] == {path.name: hashes[path.name] for path in artifacts},
            "Run binds exactly its five generated artifacts")
    require(worker["complete"] is True and run["complete"] is True, "Completed worker and supervisor")
    strict_integer(run["worker_exit_code"], 0, "Worker exited successfully")
    require(run["worker_reaped"] is True, "Completed worker was reaped")
    require(run["external_stop_reason"] is None, "No external stop occurred")
    require(run["budget_observation_passed"] is True, "Run reports a passed prewrite budget")

    parent_pid = run_claim["parent_pid"]
    worker_pid = worker_claim["worker_pid"]
    require(type(parent_pid) is int and parent_pid > 0 and run["parent_pid"] == parent_pid,
            "Supervisor PID binding")
    require(type(worker_pid) is int and worker_pid > 0
            and worker["worker_pid"] == worker_pid and run["worker_pid"] == worker_pid,
            "Worker PID binding")
    kind = candidate["candidate_kind"]
    require(kind in ("primal", "farkas") and worker["candidate_kind"] == kind and run["candidate_kind"] == kind,
            "One agreed candidate kind")
    expected_statuses = {"primal": "optimized"} if kind == "primal" else {"primal": "unfeasible", "dual": "optimized"}
    for record in (candidate, worker, run):
        require(record["native_statuses"] == expected_statuses, "Native status permits exactly the recorded branch")
    for record in (worker, run):
        strict_integer(record["primal_solve_calls"], 1, "Exactly one primal solve")
        strict_integer(record["dual_solve_calls"], int(kind == "farkas"),
                       "Dual solve occurs exactly after native primal unfeasible")

    limits = {
        "cpu_budget_seconds": 5.0, "rss_budget_bytes": 300_000_000,
        "wall_budget_seconds": 8.0, "worker_hard_cpu_seconds": 4,
        "worker_soft_cpu_seconds": 3.75, "parent_cpu_guard_seconds": 0.5,
        "rss_guard_bytes": 280_000_000, "wall_guard_seconds": 7.0,
    }
    for record in (run_claim, run):
        require(record["single_worker_shared_budget"] is True, "Both possible solves share one worker budget")
        for key, expected in limits.items():
            value = record[key]
            require(type(value) in (int, float) and isfinite(value) and value == expected,
                    "Frozen execution budget: " + key)
    bounded_number(worker["cpu_seconds_before_report_write"], 5, "Worker prewrite CPU")
    bounded_number(worker["peak_rss_bytes_before_report_write"], 300_000_000, "Worker prewrite RSS")
    bounded_number(worker["wall_seconds_before_report_write"], 8, "Worker prewrite wall time")
    bounded_number(run["sampled_combined_peak_rss_bytes"], 300_000_000, "Run sampled combined RSS")
    bounded_number(run["sampler_peak_rss_bytes"], 300_000_000, "Run sampler RSS")

    require(execution["source_sha256"] == SOURCE_HASH, "Execution record source binding")
    require(execution["run_sha256"] == hashes[RUN_RESULT.name], "Execution record result binding")
    strict_integer(execution["exit_code"], 0, "Full supervisor execution exit code")
    strict_integer(execution["invocations"], 1, "Exactly one supervisor execution")
    require(execution["repeated_execution"] is False, "No repeated supervisor execution")
    raw_output = execution["raw_output"]
    require(type(raw_output) is str, "Captured supervisor stdout text")
    observed = json.loads(raw_output.strip(), object_pairs_hook=unique_object,
                          parse_constant=reject_constant)
    require(type(observed) is dict and type(execution["stdout"]) is dict
            and observed == execution["stdout"], "Parsed execution stdout equals the raw capture")
    require(observed["complete"] is True and observed["status"] == run["status"],
            "Supervisor postwrite completion matches saved run")
    require(observed["final_budget_observation_passed"] is True, "Supervisor passed its postwrite budget")
    metrics = (
        ("combined_cpu_seconds_before_report_write", "combined_cpu_seconds_after_report_write", 5),
        ("combined_peak_rss_upper_bound_bytes", "combined_peak_rss_upper_bound_bytes_after_report_write", 300_000_000),
        ("wall_seconds_before_report_write", "wall_seconds_after_report_write", 8),
    )
    for before_key, after_key, limit in metrics:
        before = bounded_number(run[before_key], limit, "Run prewrite resource: " + before_key)
        after = bounded_number(observed[after_key], limit, "Run postwrite resource: " + after_key)
        require(after >= before, "Postwrite resource does not decrease: " + after_key)
    guard()


def check_maps(model, quotient):
    strict_integer(model["variable_count"], VARIABLES, "Original variable count")
    strict_integer(model["residual_row_count"], ROWS, "Original row count")
    strict_integer(model["required_selected_candidates"], 264, "Original required weight")
    strict_integer(quotient["original_variable_count"], VARIABLES, "Quotient original variable count")
    strict_integer(quotient["original_row_count"], ROWS, "Quotient original row count")
    strict_integer(quotient["column_count"], QUOTIENT_COLUMNS, "Quotient column count")
    strict_integer(quotient["row_count"], QUOTIENT_ROWS, "Quotient row count")
    strict_integer(quotient["fixed_column_zero_based"], FIXED_COLUMN, "Fixed quotient column")
    strict_integer(quotient["fixed_original_variable_id"], FIXED_VARIABLE, "Fixed original variable")
    require(quotient["input_sha256"] == INPUT_HASHES[GEOMETRY.name], "Quotient geometry binding")
    records = model["variables"]
    require(type(records) is list and len(records) == VARIABLES, "Original variable record count")
    for index, record in enumerate(records, 1):
        strict_integer(record["variable"], index, "Original variable ordering")
    require(records[FIXED_VARIABLE - 1]["residual_candidate_id"] == 3667,
            "Fixed residual candidate identity")
    rows = model["rows"]
    require(type(rows) is list and len(rows) == ROWS, "Original incidence row count")
    line_ids = [row["residual_line_id"] for row in rows]
    require(all(type(value) is int for value in line_ids) and len(set(line_ids)) == ROWS,
            "Original residual line identities")

    row_map = quotient["original_row_to_orbit"]
    column_map = quotient["original_variable_to_orbit"]
    require(type(row_map) is list and len(row_map) == ROWS
            and all(type(value) is int and 0 <= value < QUOTIENT_ROWS for value in row_map),
            "Original row map length and range")
    require(type(column_map) is list and len(column_map) == VARIABLES
            and all(type(value) is int and 0 <= value < QUOTIENT_COLUMNS for value in column_map),
            "Original column map length and range")
    require(Counter(row_map) == Counter({index: 7 for index in range(QUOTIENT_ROWS)}),
            "Every original row orbit has length seven")
    expected_columns = {index: 1 if index == FIXED_COLUMN else 7 for index in range(QUOTIENT_COLUMNS)}
    require(Counter(column_map) == Counter(expected_columns)
            and column_map[FIXED_VARIABLE - 1] == FIXED_COLUMN,
            "One fixed original column and 271 length-seven column orbits")

    row_orbits = quotient["row_orbits"]
    column_orbits = quotient["column_orbits"]
    require(type(row_orbits) is list and len(row_orbits) == QUOTIENT_ROWS,
            "Stored row orbit count")
    require(type(column_orbits) is list and len(column_orbits) == QUOTIENT_COLUMNS,
            "Stored column orbit count")
    all_rows, all_columns = [], []
    for index, orbit in enumerate(row_orbits):
        indices = orbit["row_indices_zero_based"]
        require(type(indices) is list and len(indices) == 7
                and all(type(value) is int and 0 <= value < ROWS for value in indices),
                "Stored row orbit indices")
        require(all(row_map[value] == index for value in indices), "Row map agrees with stored orbit")
        require(orbit["original_line_ids"] == [line_ids[value] for value in indices],
                "Stored orbit original line identities")
        all_rows.extend(indices)
    for index, orbit in enumerate(column_orbits):
        ids = orbit["original_variable_ids"]
        require(type(ids) is list and len(ids) == expected_columns[index]
                and all(type(value) is int and 1 <= value <= VARIABLES for value in ids),
                "Stored column orbit IDs")
        require(all(column_map[value - 1] == index for value in ids),
                "Column map agrees with stored orbit")
        require(orbit["residual_candidate_ids"] == [records[value - 1]["residual_candidate_id"] for value in ids],
                "Stored orbit residual candidate identities")
        all_columns.extend(ids)
    require(sorted(all_rows) == list(range(ROWS)), "Stored row orbits partition every original row")
    require(sorted(all_columns) == list(range(1, VARIABLES + 1)),
            "Stored column orbits partition every original variable")
    incidences = Counter()
    for index, row in enumerate(rows):
        variables = row["variables"]
        require(type(variables) is list and variables
                and all(type(value) is int and 1 <= value <= VARIABLES for value in variables)
                and len(set(variables)) == len(variables), "Distinct original row variables")
        incidences.update(variables)
        if index % 64 == 0:
            guard()
    require(set(incidences) == set(range(1, VARIABLES + 1)) and set(incidences.values()) == {7},
            "Every original column has exactly seven incidences")
    guard()
    return rows, row_map, column_map


def check_original(candidate, rows, row_map, column_map, document):
    kind = candidate["candidate_kind"]
    if kind == "primal":
        z = parse_vector(candidate["vector"], QUOTIENT_COLUMNS)
        x = [z[column_map[index]] for index in range(VARIABLES)]
        require(all(value >= 0 for value in x), "Original primal nonnegativity")
        original_row_sums = []
        for index, row in enumerate(rows):
            value = sum((x[variable - 1] for variable in row["variables"]), Fraction(0))
            require(value == 1, "Original exact-cover row failed: " + str(index))
            original_row_sums.append(fraction_pair(value))
            if index % 64 == 0:
                guard()
        total = sum(x, Fraction(0))
        require(total == 264, "Original primal total weight")
        fixed_weight = x[FIXED_VARIABLE - 1]
        require(fixed_weight <= 1, "Fixed original variable has weight at most one")
        document.update(
            status="PASS: rational nonnegative exact cover of every frozen original residual row",
            candidate_kind=kind, fractional_feasible=True,
            original_variable_count_checked=len(x), original_row_count_checked=len(original_row_sums),
            original_primal_nonnegative=True, original_rows_equal_one=True,
            original_total_weight=fraction_pair(total), fixed_original_variable_id=FIXED_VARIABLE,
            fixed_original_variable_weight=fraction_pair(fixed_weight), fixed_weight_at_most_one=True,
            original_solution_is_integral=all(value.denominator == 1 for value in x),
            original_primal_vector=[fraction_pair(value) for value in x],
            original_row_sums=original_row_sums,
        )
    elif kind == "farkas":
        y = parse_vector(candidate["vector"], QUOTIENT_ROWS)
        multipliers = [y[row_map[index]] / 7 for index in range(ROWS)]
        total = sum(multipliers, Fraction(0))
        require(total == -1, "Original Farkas right-hand-side dot product must be minus one")
        column_sums = [Fraction(0) for _ in range(VARIABLES)]
        for index, row in enumerate(rows):
            value = multipliers[index]
            for variable in row["variables"]:
                column_sums[variable - 1] += value
            if index % 64 == 0:
                guard()
        require(all(value >= 0 for value in column_sums), "Original Farkas column nonnegativity")
        document.update(
            status="PASS: rational Farkas obstruction for the frozen original residual system",
            candidate_kind=kind, fractional_feasible=False,
            original_variable_count_checked=len(column_sums), original_row_count_checked=len(multipliers),
            original_farkas_columns_nonnegative=True,
            original_farkas_rhs_dot_product=fraction_pair(total),
            original_row_multipliers=[fraction_pair(value) for value in multipliers],
            original_column_dot_products=[fraction_pair(value) for value in column_sums],
            minimum_original_column_dot_product=fraction_pair(min(column_sums)),
        )
    else:
        raise ValueError("Unrecognized candidate kind")
    guard()


def check(document):
    require(len(SOURCE_HASH) == 64, "Producer source hash must be frozen before execution")
    input_paths = tuple(WORK / name if name.endswith(".py") else DATA / name for name in INPUT_HASHES)
    paths = (SOURCE, *input_paths, RUN_CLAIM, WORKER_CLAIM,
             CANDIDATE, WORKER_RESULT, RUN_RESULT, SOLVE_LOG, RUN_EXECUTION)
    for path in paths:
        require(path.stat().st_size < 5_000_000, "Input size guard: " + path.name)
    hashes = {path.name: digest(path) for path in paths}
    require(hashes[SOURCE.name] == SOURCE_HASH, "Frozen producer source hash")
    require(all(hashes[name] == value for name, value in INPUT_HASHES.items()), "Frozen research input hashes")
    model = load_document(GEOMETRY)
    quotient = load_document(QUOTIENT)
    candidate = load_document(CANDIDATE)
    worker = load_document(WORKER_RESULT)
    run = load_document(RUN_RESULT)
    worker_claim = load_document(WORKER_CLAIM)
    run_claim = load_document(RUN_CLAIM)
    execution = load_document(RUN_EXECUTION)
    guard()
    check_execution(candidate, worker, run, worker_claim, run_claim, execution, hashes)
    rows, row_map, column_map = check_maps(model, quotient)
    verdict = {}
    check_original(candidate, rows, row_map, column_map, verdict)
    for path in paths:
        require(digest(path) == hashes[path.name], "Frozen review input changed: " + path.name)
    require(digest(Path(__file__)) == document["checker_sha256"], "Checker changed during review")
    guard()
    document.update(verdict)
    document.update(complete=True, directly_verified_original_system=True,
                    execution_audit_verified=True, frozen_inputs_unchanged=True,
                    reviewed_artifact_sha256=hashes, native_statuses=candidate["native_statuses"],
                    accepted_candidate_count=1, accepted_run_invocations=1,
                    producer_postwrite_budget_verified=True, producer_exit_code_verified=True)


def main():
    require(sys.argv[1:] == ["--check"], "Execution requires exactly --check")
    require(not CLAIM.exists() and not OUTPUT.exists(), "Preserve the unique independent review attempt")
    started = monotonic()
    document = {
        "checker_sha256": digest(Path(__file__)), "source_sha256": SOURCE_HASH,
        "input_sha256": INPUT_HASHES, "complete": False, "fractional_feasible": None,
        "directly_verified_original_system": False, "execution_audit_verified": False,
        "solver_invocations": 0, "research_module_imports": 0,
        "elimination_performed": False, "candidate_enumeration_performed": False,
        "cpu_guard_seconds": CPU_GUARD, "full_cpu_limit_seconds": FULL_CPU_LIMIT,
        "rss_guard_bytes": RSS_GUARD,
        "external_full_process_resource_capture_required": True,
        "scope": "Frozen 119-block residual model's rational nonnegative relaxation only; no global q-Fano conclusion",
    }
    save_new(CLAIM, document)

    def stop(*_):
        raise TimeoutError("CPU signal guard reached")

    signal.signal(signal.SIGPROF, stop)
    signal.setitimer(signal.ITIMER_PROF, max(0.01, CPU_GUARD - process_time()))
    try:
        check(document)
    except Exception as error:
        document.update(status="INCOMPLETE: no independent fractional conclusion", complete=False,
                        fractional_feasible=None, directly_verified_original_system=False,
                        execution_audit_verified=False, exception=repr(error))
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    document.update(cpu_seconds_before_write=process_time(), wall_seconds_before_write=monotonic() - started,
                    peak_rss_bytes_before_write=peak_rss(), review_claim_sha256=digest(CLAIM))
    save_new(OUTPUT, document)
    cpu_after_write, rss_after_write = process_time(), peak_rss()
    exit_code = 0 if document["complete"] and cpu_after_write < FULL_CPU_LIMIT and rss_after_write < RSS_GUARD else 1
    print(json.dumps({"status": document["status"], "complete": document["complete"],
                      "cpu_seconds_after_write": cpu_after_write, "peak_rss_bytes_after_write": rss_after_write,
                      "intended_exit_code": exit_code, "external_full_process_resource_capture_required": True}))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
