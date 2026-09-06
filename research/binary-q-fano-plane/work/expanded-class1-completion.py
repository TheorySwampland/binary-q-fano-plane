"""Encode the certified class-1 residual exact cover with direct pairwise CNF.

PREPARED for Root's unique --encode invocation, which has not yet occurred.
The independent geometry review passed and its actual execution chain is frozen.
No research imports, geometry enumeration, symmetry reduction, solver or DRAT.
"""

from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations
import json
from math import isfinite
from pathlib import Path
import resource
import signal
import sys
from time import process_time


SOURCE = Path(__file__).resolve()
WORK, DATA = SOURCE.parent, SOURCE.parent / "data"
ROOT = SOURCE.parents[3]
PREFIX = "expanded-class1-completion"
CLAIM = DATA / (PREFIX + ".started.json")
RESULT = DATA / (PREFIX + ".json")
CNF = DATA / (PREFIX + ".cnf")
GEOMETRY = DATA / "odd-cover-unselected-expanded-residual.class1.geometry.json"
PRODUCER = WORK / "odd-cover-unselected-expanded-residual.py"
PRODUCER_CLAIM = DATA / "odd-cover-unselected-expanded-residual.started.json"
PRODUCER_RESULT = DATA / "odd-cover-unselected-expanded-residual.json"
PRODUCER_EXECUTION = DATA / "odd-cover-unselected-expanded-residual.execution.json"
REVIEW = DATA / "odd-cover-unselected-expanded-residual-result-review.json"
REVIEW_SOURCE = DATA / "odd-cover-unselected-expanded-residual-result-review.py"
REVIEW_CLAIM = DATA / "odd-cover-unselected-expanded-residual-result-review.started.json"
REVIEW_EXECUTION = DATA / "odd-cover-unselected-expanded-residual-result-review.execution.json"
INPUTS = {
    GEOMETRY: "4ae9016b40805e9d5d5d1cb28d233c47ef4eb9bc654662bca6ec50a3da34dcf7",
    PRODUCER: "1d269e3a53cc0371c4532eca632bfac6ada5bf535bed25cd8e6c7942cdc66b95",
    PRODUCER_CLAIM: "0ccc688f7a3096a0ca2b40c2b42dbb18ef30cb6db63a1c5bfd56cc32ba2b15da",
    PRODUCER_RESULT: "1c9dcfed2c9f93746bbc3c25067460eec745fca888cf7e5c60950e62ed6f11b3",
    PRODUCER_EXECUTION: "bd73668c8fe26ce0e169e8f357b5e49dbb1703308dd814f0278b74cd9330c6e8",
    REVIEW: "f3831068123d75ca9d92cc853dd943c30f992698ca2fd5e64bb373ca3eb9b2e7",
    REVIEW_SOURCE: "3b9c7749eb18cbbbaa7272b8bebacc3d8eba8b1e99f1b9606ec9e481559eec4e",
    REVIEW_CLAIM: "e7dc82e2bfca6b1fb483b52ea250389413ad7f3b67efd256e84ceec47f474e5a",
    REVIEW_EXECUTION: "3da8a59218d6b4a8adab6f4e764926954d170bdf427d6b7e4a98ddc4998057ad",
}
PREPARATION_COMPLETE = True
REPRESENTATIVE = [32, 39, 34, 38, 36, 37, 35]
CPU_BUDGET, CPU_GUARD = 1.0, 0.68
RSS_BUDGET, RSS_GUARD = 150_000_000, 130_000_000


class BudgetStop(Exception):
    pass


def require(condition, message):
    if not condition:
        raise ValueError(message)


def peak_rss():
    return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
               * (1 if sys.platform == "darwin" else 1024))


def guard():
    if process_time() >= CPU_GUARD:
        raise BudgetStop("Absolute process CPU guard reached")
    if peak_rss() >= RSS_GUARD:
        raise BudgetStop("Sampled RSS guard reached")


def digest(path):
    value = sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            value.update(chunk)
    return value.hexdigest()


def load(path):
    require(path in INPUTS and path.stat().st_size < 10_000_000, "Bounded frozen input required")
    document = json.loads(path.read_text())
    require(type(document) is dict, "Expected JSON object: " + path.name)
    guard()
    return document


def save_new(path, document):
    with path.open("x") as stream:
        json.dump(document, stream, sort_keys=True, separators=(",", ":"), allow_nan=False)
        stream.write("\n")
    return digest(path)


def verify_inputs():
    for path, expected in INPUTS.items():
        require(digest(path) == expected, "Frozen input hash: " + path.name)
        guard()


def bounded(value, upper, label):
    require(type(value) in (int, float) and isfinite(value) and 0 <= value < upper, label)


def check_execution(execution, source, claim, result):
    require(execution["invocations"] == 1 and execution["exit_code"] == 0
            and execution["source_mutated_after_run"] is False, "Actual unique successful execution")
    for label, path in (("source", source), ("claim", claim), ("result", result)):
        require((ROOT / execution[label + "_path"]).resolve() == path,
                "Actual execution path: " + label)
        require(execution[label + "_sha256"] == INPUTS[path], "Actual execution hash: " + label)
    footer = execution["stdout_json"]
    require(footer["complete"] is True and footer["within_budget"] is True
            and footer["exit_code"] == 0 and footer["result_sha256"] == INPUTS[result],
            "Actual successful postwrite footer")
    bounded(footer["total_process_cpu_seconds_after_report_write_and_hash"], 1, "Actual postwrite CPU")
    bounded(footer["peak_rss_bytes_after_report_write_and_hash"], RSS_BUDGET, "Actual postwrite RSS")
    return footer


def verify_producer():
    result, claim = load(PRODUCER_RESULT), load(PRODUCER_CLAIM)
    footer = check_execution(load(PRODUCER_EXECUTION), PRODUCER, PRODUCER_CLAIM, PRODUCER_RESULT)
    require(result["complete"] is True and result["input_binding_complete"] is True
            and result["input_binding_unchanged_at_end"] is True, "Complete producer input binding")
    require(result["source_sha256"] == claim["source_sha256"] == INPUTS[PRODUCER]
            and result["claim_sha256"] == INPUTS[PRODUCER_CLAIM]
            and result["input_sha256"] == claim["input_sha256"], "Producer claim binding")
    require(result["maximum_attempts"] == claim["maximum_attempts"] == 1
            and result["symmetry_restriction_applied"] is False
            and result["native_solver_invocations"] == 0, "Producer scope")
    require(footer["class_complete"] == {"1": True, "2": True}, "Complete two-class producer footer")
    classes = result["classes"]
    require(len(classes) == 2 and [row["class_index"] for row in classes] == [1, 2]
            and all(row["complete"] is True for row in classes), "Complete producer class records")
    first = classes[0]
    require(Path(first["geometry_path"]).resolve() == GEOMETRY
            and first["geometry_sha256"] == INPUTS[GEOMETRY]
            and first["representative_variants_6bit"] == REPRESENTATIVE
            and first["variable_count"] == 1821 and first["residual_row_count"] == 1848,
            "Class-1 producer identity")


def verify_independent_review():
    # This contract follows the frozen independent checker and Root's actual
    # successful report/claim/execution; it checks class 1's own scope.
    result, claim = load(REVIEW), load(REVIEW_CLAIM)
    footer = check_execution(load(REVIEW_EXECUTION), REVIEW_SOURCE, REVIEW_CLAIM, REVIEW)
    require(result["verdict"] == footer["verdict"] == "PASS" and footer["audit_complete"] is True,
            "Actual independent PASS footer")
    require(all(result[key] is True for key in ("complete", "audit_complete", "input_binding_complete",
                                               "input_binding_unchanged_at_end", "execution_chain_verified")),
            "Complete independently accepted original geometry audit")
    require(result["source_sha256"] == claim["source_sha256"] == INPUTS[REVIEW_SOURCE]
            and result["producer_source_sha256"] == claim["producer_source_sha256"] == INPUTS[PRODUCER]
            and result["claim_sha256"] == INPUTS[REVIEW_CLAIM], "Independent source and claim binding")
    frozen = result["input_sha256"]
    require(frozen == claim["input_sha256"] and len(frozen) == 16
            and all(Path(name).is_absolute() for name in frozen), "Complete independent frozen-input map")
    for path in (GEOMETRY, PRODUCER, PRODUCER_CLAIM, PRODUCER_RESULT, PRODUCER_EXECUTION):
        require(frozen[str(path)] == INPUTS[path], "Independent class-1 and producer input binding")
    require(result["maximum_attempts"] == claim["maximum_attempts"] == 1
            and result["models_checked_sequentially"] is True
            and result["raw_catalog_regenerated"] is False
            and result["ambient_catalog_regenerated"] is False
            and result["research_modules_imported"] == 0 and result["native_solver_invocations"] == 0,
            "Independent saved-geometry review scope")
    bounded(result["total_process_cpu_seconds_before_report_write"], 1, "Independent report CPU")
    bounded(result["peak_rss_bytes_before_report_write"], RSS_BUDGET, "Independent report RSS")
    require(result["total_process_cpu_seconds_before_report_write"]
            <= footer["total_process_cpu_seconds_after_report_write_and_hash"]
            and result["peak_rss_bytes_before_report_write"]
            <= footer["peak_rss_bytes_after_report_write_and_hash"], "Independent postwrite resource order")
    classes = result["classes"]
    require(len(classes) == 2 and [row["class_index"] for row in classes] == [1, 2]
            and all(row["geometry_audit_complete"] is True and row["verdict"] == "PASS" for row in classes),
            "Both independent original-geometry audits complete")
    first = classes[0]
    require(first["geometry_sha256"] == INPUTS[GEOMETRY]
            and first["representative_variants_6bit"] == REPRESENTATIVE
            and first["extendibility"] is None and first["fixed_seed_infeasibility_certified"] is False,
            "Independent class-1 identity and unresolved completion scope")
    for key, value in (("verified_seed_block_count", 119), ("verified_raw_candidate_count", 7680),
                       ("verified_ambient_line_count", 2240), ("verified_raw_owner_count_each", 24),
                       ("verified_allowed_variable_count", 1821), ("verified_rejected_candidate_count", 5859),
                       ("verified_residual_row_count", 1848), ("verified_allowed_incidence_count", 12747),
                       ("verified_zero_row_count", 0)):
        require(type(first[key]) is int and first[key] == value, "Independent original-geometry count: " + key)


def original_rows(model):
    require(model["class_index"] == 1 and model["representative_variants_6bit"] == REPRESENTATIVE,
            "Exact new class-1 representative")
    require(all(model[key] is True for key in ("complete", "model_complete", "seed_geometry_verified",
                                              "raw_candidate_enumeration_complete", "original_incidence_complete")),
            "Complete saved original model")
    require(model["source_sha256"] == INPUTS[PRODUCER]
            and model["preparation_claim_sha256"] == INPUTS[PRODUCER_CLAIM]
            and model["symmetry_restriction_applied"] is False
            and model["old_residual_model_reused"] is False, "Original model provenance and scope")
    require(model["variable_count"] == 1821 and model["residual_row_count"] == 1848
            and model["raw_candidate_count"] == 7680 and model["zero_row_count"] == 0
            and model["allowed_incidence_count"] == 12747
            and model["required_selected_candidates"] == 264 and model["target_total_blocks"] == 383,
            "Saved original model dimensions")
    variables, rows = model["variables"], model["rows"]
    require(len(variables) == 1821 and len(rows) == 1848, "Actual variable and row dimensions")
    line_ids = [row["residual_line_id"] for row in rows]
    require(all(type(line) is int and 1 <= line <= 2240 for line in line_ids)
            and line_ids == sorted(set(line_ids)), "Original row identity and order")
    dual = {line: [] for line in line_ids}
    raw_ids = set()
    for expected_variable, candidate in enumerate(variables, 1):
        require(type(candidate["variable"]) is int and candidate["variable"] == expected_variable,
                "Original one-block variable numbering")
        lines = candidate["line_ids"]
        require(len(lines) == 7 and all(type(line) is int and line in dual for line in lines)
                and lines == sorted(set(lines)), "Seven distinct original residual lines per variable")
        raw_id = candidate["raw_candidate_id"]
        require(type(raw_id) is int and 1 <= raw_id <= 7680 and raw_id not in raw_ids,
                "Distinct original candidate identity")
        raw_ids.add(raw_id)
        for line in lines:
            dual[line].append(expected_variable)
    for row in rows:
        members = row["variables"]
        require(type(members) is list and members and len(members) <= 24
                and all(type(variable) is int and 1 <= variable <= 1821 for variable in members),
                "Nonempty original row of valid variables")
        require(members == sorted(set(members)) == dual[row["residual_line_id"]],
                "Exact transpose of all original candidate incidences")
    histogram = dict(sorted(Counter(len(row["variables"]) for row in rows).items()))
    require({str(key): value for key, value in histogram.items()} == model["residual_row_degree_histogram"],
            "Actual row-degree histogram agrees with saved model")
    incidence_count = sum(len(row["variables"]) for row in rows)
    require(incidence_count == 7 * len(variables) == 12747, "Complete incidence sum")
    guard()
    return rows, histogram


def encode(rows, source_hash, report):
    alo = len(rows)
    amo = sum(len(row["variables"]) * (len(row["variables"]) - 1) // 2 for row in rows)
    clause_count = alo + amo
    report.update(variable_count=1821, residual_row_count=alo, alo_clause_count=alo,
                  pairwise_amo_clause_count=amo, total_clause_count=clause_count,
                  anticipated_clause_counts={"alo": 1848, "pairwise_amo": 41139, "total": 42987},
                  anticipated_clause_counts_match=(alo, amo, clause_count) == (1848, 41139, 42987))
    written_alo = written_amo = 0
    with CNF.open("x", encoding="ascii") as stream:
        stream.write("c direct class-1 original-row exact cover; no auxiliary variables or assumptions\n")
        stream.write("c geometry_sha256 " + INPUTS[GEOMETRY] + "\n")
        stream.write("c encoder_sha256 " + source_hash + "\n")
        stream.write(f"p cnf 1821 {clause_count}\n")
        for row in rows:
            stream.write("c original_line_id " + str(row["residual_line_id"]) + "\n")
            members = row["variables"]
            stream.write(" ".join(map(str, members)) + " 0\n")
            written_alo += 1
            for first, second in combinations(members, 2):
                stream.write(f"-{first} -{second} 0\n")
                written_amo += 1
            guard()
    require((written_alo, written_amo) == (alo, amo), "Written ALO and AMO counts")
    report.update(cnf_written=True, written_alo_clause_count=written_alo,
                  written_pairwise_amo_clause_count=written_amo)
    return clause_count


def readback(rows, clause_count):
    # Read the actual file. Index-pair loops below are separate from the
    # combinations iterator used to write clauses; compare every literal.
    read_clauses = 0
    with CNF.open(encoding="ascii") as stream:
        line = stream.readline()
        while line.startswith("c "):
            line = stream.readline()
        require(line.split() == ["p", "cnf", "1821", str(clause_count)], "Actual DIMACS header")
        for row in rows:
            require(stream.readline().split() == ["c", "original_line_id", str(row["residual_line_id"])],
                    "Actual row order and original line identity")
            members = row["variables"]
            require([int(word) for word in stream.readline().split()] == members + [0], "Actual ALO clause")
            read_clauses += 1
            for first_index in range(len(members)):
                for second_index in range(first_index + 1, len(members)):
                    require([int(word) for word in stream.readline().split()]
                            == [-members[first_index], -members[second_index], 0], "Actual pairwise AMO clause")
                    read_clauses += 1
            guard()
        require(stream.read() == "" and read_clauses == clause_count, "Exact actual DIMACS length")
    return read_clauses


def main():
    require(sys.argv[1:] == ["--encode"], "Execution requires exactly --encode")
    require(PREPARATION_COMPLETE and all(type(value) is str and len(value) == 64 for value in INPUTS.values()),
            "PREPARATION_INCOMPLETE: final independent review PASS and actual execution binding are required")
    require(not any(path.exists() for path in (CLAIM, CNF, RESULT)), "Preserve the unique encoding attempt")
    resource.setrlimit(resource.RLIMIT_CPU, (1, 1))
    source_hash = digest(SOURCE)
    report = {
        "created_utc": datetime.now(timezone.utc).isoformat(), "source_path": str(SOURCE),
        "source_sha256": source_hash, "input_sha256": {str(path): value for path, value in INPUTS.items()},
        "class_index": 1, "representative_variants_6bit": REPRESENTATIVE,
        "maximum_attempts": 1, "cpu_budget_seconds": CPU_BUDGET, "memory_budget_bytes": RSS_BUDGET,
        "early_total_process_cpu_stop_seconds": CPU_GUARD, "early_rss_stop_bytes": RSS_GUARD,
        "complete": False, "outcome": "INCOMPLETE: encoding has not completed", "phase": "input_validation",
        "input_binding_complete": False, "input_binding_unchanged_at_end": False,
        "geometry_review_accepted": False, "cnf_path": str(CNF), "cnf_written": False,
        "cnf_readback_complete": False, "auxiliary_variables": 0, "additional_assumptions": [],
        "symmetry_restriction_applied": False, "old_model_reused": False,
        "geometry_enumeration_performed": False, "project_modules_imported": [],
        "native_processes_launched": 0, "solver_invocations": 0, "drat_checker_invocations": 0,
        "extendibility": None, "fixed_class_infeasibility_claimed": False, "global_nonexistence_claimed": False,
        "scope": "Exactly the 1848 original residual cover rows for the certified class-1 representative; every variable is one original block",
        "acceptance_rule": "Actual exit 0 AND final footer complete=true AND within_budget=true, with bound CNF/report hashes; encoding alone does not decide satisfiability",
    }
    claim_hash = save_new(CLAIM, report)
    report["claim_sha256"] = claim_hash

    def stop(*_):
        raise BudgetStop("Absolute process CPU signal guard reached")

    signal.signal(signal.SIGPROF, stop)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, CPU_GUARD - process_time()))
    try:
        guard()
        verify_inputs()
        verify_producer()
        verify_independent_review()
        report.update(input_binding_complete=True, geometry_review_accepted=True, phase="original_incidence_validation")
        model = load(GEOMETRY)
        rows, histogram = original_rows(model)
        del model
        report.update(original_incidence_transpose_complete=True, residual_row_degree_histogram=histogram,
                      phase="cnf_encoding")
        clauses = encode(rows, source_hash, report)
        report["phase"] = "cnf_readback"
        report["readback_clause_count"] = readback(rows, clauses)
        report["cnf_readback_complete"] = True
        report["phase"] = "final_binding_validation"
        report.update(cnf_sha256=digest(CNF), cnf_bytes=CNF.stat().st_size)
        verify_inputs()
        require(digest(SOURCE) == source_hash and digest(CLAIM) == claim_hash, "Source and claim unchanged")
        guard()
        report.update(input_binding_unchanged_at_end=True, complete=True, phase="complete",
                      outcome="ENCODED full original-row class-1 CNF; satisfiability undecided")
    except BudgetStop as error:
        report.update(complete=False, outcome="INCOMPLETE: bounded encoding stopped", stop_reason=str(error))
    except Exception as error:
        report.update(complete=False, outcome="INCOMPLETE: encoding exception", exception=repr(error))
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    report.update(total_process_cpu_seconds_before_report_write=process_time(),
                  peak_rss_bytes_before_report_write=peak_rss())
    result_hash = save_new(RESULT, report)
    cpu_after, rss_after = process_time(), peak_rss()
    within_budget = cpu_after < CPU_BUDGET and rss_after < RSS_BUDGET
    complete = report["complete"] and within_budget
    exit_code = 0 if complete else 1
    print(json.dumps({"complete": complete, "report_complete": report["complete"],
                      "outcome": report["outcome"], "within_budget": within_budget, "exit_code": exit_code,
                      "result_sha256": result_hash, "cnf_sha256": report.get("cnf_sha256"),
                      "variable_count": report.get("variable_count"), "total_clause_count": report.get("total_clause_count"),
                      "total_process_cpu_seconds_after_report_write_and_hash": cpu_after,
                      "peak_rss_bytes_after_report_write_and_hash": rss_after,
                      "measurement_scope": "Absolute process CPU includes interpreter startup, imports, all inputs, CNF encoding and literal readback, final binding hashes, report write and report hash; excludes this footer serialization and printing"},
                     sort_keys=True), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
