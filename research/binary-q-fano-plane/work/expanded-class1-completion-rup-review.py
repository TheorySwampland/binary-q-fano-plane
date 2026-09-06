#!/usr/bin/env python3
"""One frozen proof, one bounded monotone RUP check; never launch a child."""

import sys
import time
import resource
import signal

START_WALL = time.monotonic()
import hashlib
import json
from pathlib import Path

WORK = Path(__file__).resolve().parent
DATA = WORK / "data"
PREFIX = "expanded-class1-completion-rup-review"
SOURCE = Path(__file__).resolve()
CONFIG = DATA / (PREFIX + ".config.json")
CLAIM = DATA / (PREFIX + ".started.json")
OUTPUT = DATA / (PREFIX + ".json")
RUN = "expanded-class1-completion-run"
ENC = "expanded-class1-completion"
GEO = "odd-cover-unselected-expanded-residual"
REVIEW = GEO + "-result-review"
VARIABLES = 1821
ORIGINAL_CLAUSES = 42987
POLICY = {
    "maximum_attempts": 1,
    "automatic_retry": False,
    "cpu_budget_seconds": 1.0,
    "early_cpu_stop_seconds": 0.68,
    "cpu_hard_limit_seconds": 1,
    "memory_budget_bytes": 150000000,
    "early_rss_stop_bytes": 130000000,
    "native_invocations": 0,
    "proof_format": "binary_drat_canonical_unsigned_leb128",
    "deletions": "parse_and_ignore",
    "addition_rule": "RUP_only",
    "last_record": "addition_of_empty_clause",
    "rat_fallback": False,
}
RUN_PIN = {
    WORK / (RUN + ".py"): "b53e482dba123493f2d2e2fcd455573710448681a9e35655a4dbcc78f98be152",
    DATA / (RUN + ".config.json"): "624b4f3e5f796c341613c9e70912666bb976ff6c5dc75339dfa612724501d744",
    DATA / (RUN + ".started.json"): "bc00e6c9873476883e6e8ed74afc0ba08a3f7088d72ea1a72c6e1b53dcbfd39a",
    DATA / (RUN + ".json"): "28e2cabafd2c89543708ed1711fc829a634c8c718c873e8d28434bf9132dd010",
    DATA / (RUN + ".execution.json"): "d23f7cebfca12b1816c1f83d94717831f3cc8757bcb098a90c1874299a6bf24f",
    DATA / (RUN + ".cnf-review.json"): "4881fe1786646f702e101c8abdf26c58af77e5841f1ecc328128c5f65f0abfeb",
    DATA / (RUN + ".drat"): "3b3b2c903eebc3e11255043eb984b97b8698709ab1ce5627b9e0df3a96ec9683",
    DATA / (RUN + ".model"): "bde6e1eede96772c07c8ce29fd18088863815bd043aa59a06f11f5838cf8a162",
    DATA / (RUN + ".solver.started.json"): "6b183520cd277d03e9e6961a1d67a7065df4c3b9f206b99bee5beb97ee5f2c7d",
    DATA / (RUN + ".solver.json"): "4a1cff164bd6057e1ff77223649399da2d6faf26adbb90cdaa1eaf66ee3c1a37",
    DATA / (RUN + ".solver.log"): "df6a8784a41eaf4ebbca1c3f83b2224b1e5556c56c40df79c13630ca4175472a",
    DATA / (RUN + ".drat.started.json"): "52573fb804f8a0adbe3439ebf047325d26ed7c96505568601e10a72b2f4707d8",
    DATA / (RUN + ".drat.json"): "b19e7405b4114b4c77a7c5c958aaf0303032076b27fbbf73c67a4aef4f09c016",
    DATA / (RUN + ".drat.log"): "6cf0c6d4e5f7c8f905a3099c28966285ff70e43c89209e6f72e18f1394ee0a03",
}


class CheckFailure(Exception):
    pass


def require(condition, message):
    if not condition:
        raise CheckFailure(message)


def rss_bytes():
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(peak if sys.platform == "darwin" else peak * 1024)


def guard():
    require(time.process_time() < POLICY["early_cpu_stop_seconds"], "CPU soft stop")
    require(rss_bytes() < POLICY["early_rss_stop_bytes"], "RSS soft stop")


def alarm_handler(signum, frame):
    raise CheckFailure("CPU timer or hard-limit signal")


def digest(path):
    value = hashlib.sha256()
    with path.open("rb") as stream:
        while True:
            piece = stream.read(1048576)
            if not piece:
                break
            value.update(piece)
            guard()
    return value.hexdigest()


def read_json(path):
    value = json.loads(path.read_bytes())
    guard()
    return value


def write_exclusive(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, sort_keys=True, separators=(",", ":"))
        stream.write("\n")


def check_pins(pins):
    for name, expected in pins.items():
        require(digest(Path(name)) == expected, "Input hash changed: " + name)
    guard()


def accepted_execution(record, source, claim, result, pins):
    require(record["invocations"] == 1 and record["exit_code"] == 0,
            "Prior unique accepted execution")
    require(record["source_mutated_after_run"] is False, "Prior source frozen")
    for field, path in (("source_sha256", source), ("claim_sha256", claim),
                        ("result_sha256", result)):
        require(record[field] == pins[str(path)], "Prior execution digest: " + field)
    footer = record["stdout_json"]
    if "stdout_raw" in record:
        require(json.loads(record["stdout_raw"]) == footer, "Prior raw footer")
    require(footer["exit_code"] == 0 and footer["complete"] is True
            and footer["within_budget"] is True, "Prior accepted footer")
    require(footer["result_sha256"] == pins[str(result)], "Prior result footer hash")
    require(footer["total_process_cpu_seconds_after_report_write_and_hash"] < 1
            and footer["peak_rss_bytes_after_report_write_and_hash"] < 150000000,
            "Prior CPU/RSS budget")


def check_provenance(pins, old_config):
    """Bind the accepted geometry/CNF chain and preserve the failed run as UNKNOWN."""
    geometry = DATA / (GEO + ".class1.geometry.json")
    cnf = DATA / (ENC + ".cnf")
    proof = DATA / (RUN + ".drat")
    review = read_json(DATA / (REVIEW + ".json"))
    accepted_execution(read_json(DATA / (REVIEW + ".execution.json")),
                       DATA / (REVIEW + ".py"), DATA / (REVIEW + ".started.json"),
                       DATA / (REVIEW + ".json"), pins)
    require(review["complete"] is True and review["audit_complete"] is True
            and review["verdict"] == "PASS" and review["execution_chain_verified"] is True
            and review["input_binding_complete"] is True
            and review["input_binding_unchanged_at_end"] is True, "Geometry review PASS")
    require(review["source_sha256"] == pins[str(DATA / (REVIEW + ".py"))]
            and review["claim_sha256"] == pins[str(DATA / (REVIEW + ".started.json"))],
            "Geometry report provenance")
    class_one = [item for item in review["classes"] if item["class_index"] == 1]
    require(len(class_one) == 1, "One class-1 geometry review")
    item = class_one[0]
    require(item["verdict"] == "PASS" and item["geometry_audit_complete"] is True
            and item["geometry_sha256"] == pins[str(geometry)]
            and item["verified_allowed_variable_count"] == VARIABLES
            and item["verified_residual_row_count"] == 1848
            and item["verified_raw_candidate_count"] == 7680
            and item["verified_seed_block_count"] == 119, "Complete original class-1 model")
    encoding = read_json(DATA / (ENC + ".json"))
    accepted_execution(read_json(DATA / (ENC + ".execution.json")),
                       WORK / (ENC + ".py"), DATA / (ENC + ".started.json"),
                       DATA / (ENC + ".json"), pins)
    require(encoding["complete"] is True and encoding["geometry_review_accepted"] is True
            and encoding["cnf_readback_complete"] is True
            and encoding["input_binding_complete"] is True
            and encoding["input_binding_unchanged_at_end"] is True
            and encoding["source_sha256"] == pins[str(WORK / (ENC + ".py"))]
            and encoding["claim_sha256"] == pins[str(DATA / (ENC + ".started.json"))]
            and encoding["cnf_sha256"] == pins[str(cnf)]
            and encoding["variable_count"] == VARIABLES
            and encoding["total_clause_count"] == ORIGINAL_CLAUSES
            and encoding["cnf_bytes"] == 630568
            and encoding["additional_assumptions"] == []
            and encoding["symmetry_restriction_applied"] is False, "Accepted full original CNF")
    run = read_json(DATA / (RUN + ".json"))
    execution = read_json(DATA / (RUN + ".execution.json"))
    claim = read_json(DATA / (RUN + ".started.json"))
    old_source = pins[str(WORK / (RUN + ".py"))]
    old_config_sha = pins[str(DATA / (RUN + ".config.json"))]
    old_claim_sha = pins[str(DATA / (RUN + ".started.json"))]
    require(run["complete"] is False and run["fixed_seed_nonextendible"] is False
            and run["status"] == "UNKNOWN: incomplete bounded attempt", "Prior run stays UNKNOWN")
    require(run["source_sha256"] == old_source and run["config_sha256"] == old_config_sha
            and run["claim_sha256"] == old_claim_sha
            and run["input_sha256"] == old_config["input_sha256"], "Run report provenance")
    require(claim["source_sha256"] == old_source and claim["config_sha256"] == old_config_sha
            and claim["input_sha256"] == old_config["input_sha256"], "Prior run claim")
    require(execution["invocations"] == 1 and execution["exit_code"] == 2
            and execution["source_mutated_after_run"] is False
            and execution["whole_tool_wall_within_six_seconds"] is True
            and execution["tool_wall_time_seconds"] < 6, "Actual failed bounded run")
    for field, path in (("source_sha256", WORK / (RUN + ".py")),
                        ("config_sha256", DATA / (RUN + ".config.json")),
                        ("claim_sha256", DATA / (RUN + ".started.json")),
                        ("result_sha256", DATA / (RUN + ".json")),
                        ("cnf_sha256", cnf), ("proof_sha256", proof)):
        require(execution[field] == pins[str(path)], "Actual run artifact: " + field)
    footer = execution["stdout_json"]
    require(json.loads(execution["stdout_raw"]) == footer, "Actual run raw footer")
    require(footer["complete"] is False and footer["report_complete"] is False
            and footer["exit_code"] == 2 and footer["resource_accounting_complete"] is True
            and footer["within_budget"] is True
            and footer["result_sha256"] == pins[str(DATA / (RUN + ".json"))]
            and footer["combined_cpu_seconds_after_report_and_hash"] < 5
            and footer["combined_peak_rss_upper_bound_bytes_after_report_and_hash"] < 200000000,
            "Original UNKNOWN footer preserved")
    require(len(run["artifact"]) == 10, "All ten prior artifacts")
    for name, meta in run["artifact"].items():
        require(meta["sha256"] == pins[name] and Path(name).stat().st_size == meta["bytes"],
                "Prior artifact binding: " + name)
    for stage, code in (("solver", 20), ("drat", 1)):
        stage_report = read_json(DATA / (RUN + "." + stage + ".json"))
        started = read_json(DATA / (RUN + "." + stage + ".started.json"))
        require(stage_report == run[stage], "Native stage report identity")
        require(stage_report["return_code"] == code and stage_report["reaped"] is True
                and stage_report["stop_reason"] is None
                and stage_report["native_invocations"] == 1
                and stage_report["native_cpu_seconds"] <= 2
                and stage_report["command"] == old_config["commands"][stage]
                and started["native_pid"] == stage_report["native_pid"]
                and started["source_sha256"] == old_source
                and started["config_sha256"] == old_config_sha, "Native stage provenance")
    observations = run["child_observations"]
    require(len(observations) == 4 and run["resource_accounting_complete"] is True
            and all(x["reaped"] is True and x["lost_wait_status"] is False
                    and x["cleanup_signals"] == [] for x in observations), "All native children reaped")
    require(run["proof_sha256_before_check"] == pins[str(proof)]
            and proof.stat().st_size == 1385, "Fixed existing proof")
    cnf_review = read_json(DATA / (RUN + ".cnf-review.json"))
    require(cnf_review["verdict"] == "PASS" and cnf_review["complete"] is True
            and cnf_review["source_sha256"] == old_source
            and cnf_review["config_sha256"] == old_config_sha
            and cnf_review["run_claim_sha256"] == old_claim_sha
            and cnf_review["cnf_sha256"] == pins[str(cnf)]
            and cnf_review["geometry_sha256"] == pins[str(geometry)]
            and cnf_review["solver_invocations_so_far"] == 0
            and cnf_review["actual_bytes_checked"] == 630568
            and cnf_review["original_rows_checked"] == 1848
            and cnf_review["alo_checked"] == 1848
            and cnf_review["pairwise_amo_checked"] == 41139
            and cnf_review["total_clauses_checked"] == ORIGINAL_CLAUSES
            and cnf_review["variable_count"] == VARIABLES, "Original-row byte replay before solver")
    guard()


def load_cnf():
    raw = (DATA / (ENC + ".cnf")).read_bytes()
    require(len(raw) == 630568, "Fixed CNF byte length")
    clauses = []
    header_seen = False
    used = set()
    for number, line in enumerate(raw.splitlines(), 1):
        if number % 256 == 0:
            guard()
        fields = line.split()
        if not fields or fields[0] == b"c":
            continue
        if fields[0] == b"p":
            require(not header_seen and not clauses
                    and fields == [b"p", b"cnf", b"1821", b"42987"], "Exact CNF header")
            header_seen = True
            continue
        require(header_seen and fields[-1] == b"0", "Terminated CNF clause")
        literals = [int(token) for token in fields[:-1]]
        require(all(str(lit).encode("ascii") == token and 1 <= abs(lit) <= VARIABLES
                    for lit, token in zip(literals, fields[:-1])), "CNF literal range/format")
        clause = tuple(dict.fromkeys(literals))
        used.update(abs(lit) for lit in clause)
        clauses.append(clause)
    require(header_seen and len(clauses) == ORIGINAL_CLAUSES
            and used == set(range(1, VARIABLES + 1)), "Full CNF clause and variable count")
    guard()
    return clauses


class MonotoneDatabase:
    def __init__(self, clauses):
        self.clauses = []
        self.occurrence = [[] for _ in range(2 * VARIABLES + 1)]
        self.units = []
        self.empty_clause_id = None
        for index, clause in enumerate(clauses):
            if index % 256 == 0:
                guard()
            self.append(clause)

    def append(self, clause):
        clause_id = len(self.clauses) + 1
        self.clauses.append(clause)
        for literal in clause:
            self.occurrence[literal + VARIABLES].append(clause_id)
        if len(clause) == 1:
            self.units.append(clause[0])
        elif not clause:
            self.empty_clause_id = clause_id

    def rup(self, clause):
        """Fresh unit propagation under all negated literals; no decisions or RAT."""
        values = bytearray(VARIABLES + 1)
        pending = self.units.copy() + [-literal for literal in clause]
        assigned = 0
        visits = 0
        if self.empty_clause_id is not None:
            return {"conflict": "existing_empty_clause", "clause_id": self.empty_clause_id,
                    "assigned_variable_count": 0, "affected_clause_visits": 0}
        while pending:
            literal = pending.pop()
            variable = abs(literal)
            truth = 1 if literal > 0 else 2
            if values[variable]:
                if values[variable] != truth:
                    return {"conflict": "opposite_assignments", "literal": literal,
                            "assigned_variable_count": assigned, "affected_clause_visits": visits}
                continue
            values[variable] = truth
            assigned += 1
            for clause_id in self.occurrence[-literal + VARIABLES]:
                visits += 1
                if visits % 128 == 0:
                    guard()
                unknown = 0
                last_unknown = 0
                satisfied = False
                for member in self.clauses[clause_id - 1]:
                    value = values[abs(member)]
                    if value == 0:
                        unknown += 1
                        last_unknown = member
                    elif value == (1 if member > 0 else 2):
                        satisfied = True
                        break
                if satisfied:
                    continue
                if unknown == 0:
                    return {"conflict": "falsified_clause", "clause_id": clause_id,
                            "assigned_variable_count": assigned, "affected_clause_visits": visits}
                if unknown == 1:
                    pending.append(last_unknown)
        raise CheckFailure("Addition is not verified by RUP; no RAT fallback or retry")


def check_binary_proof(database, result):
    """Decode exactly once; canonical 7-bit LEB128, including strict EOF checks."""
    proof = (DATA / (RUN + ".drat")).read_bytes()
    require(len(proof) == 1385, "Fixed binary proof size")
    position = 0
    step = 0
    additions = []
    deletions = 0
    deleted_literal_count = 0
    final_empty = False
    while position < len(proof):
        guard()
        step += 1
        begin = position
        opcode = proof[position]
        position += 1
        require(opcode in (97, 100), "Binary opcode must be a or d")
        literals = []
        while True:
            unsigned = 0
            shift = 0
            width = 0
            while True:
                require(position < len(proof), "Unterminated binary clause/varint")
                byte = proof[position]
                position += 1
                width += 1
                require(width <= 2, "Varint exceeds the fixed variable range")
                unsigned |= (byte & 127) << shift
                if byte < 128:
                    require(width == 1 or (byte & 127) != 0, "Noncanonical overlong varint")
                    break
                shift += 7
            if unsigned == 0:
                break
            require(unsigned != 1 and 1 <= unsigned >> 1 <= VARIABLES,
                    "Reject negative zero and literals outside 1..1821")
            variable = unsigned >> 1
            literals.append(-variable if unsigned & 1 else variable)
        clause = tuple(dict.fromkeys(literals))
        if opcode == 100:
            deletions += 1
            deleted_literal_count += len(literals)
            continue
        if not clause:
            require(position == len(proof), "Empty addition must be the last record")
            final_empty = True
        witness = database.rup(clause)
        guard()
        additions.append({"proof_record": step, "byte_start": begin, "byte_end": position,
                          "original_literals": literals, "normalized_clause": list(clause),
                          "database_clause_id": len(database.clauses) + 1, "rup": witness})
        database.append(clause)
    require(position == len(proof) and final_empty and additions
            and additions[-1]["normalized_clause"] == [], "Exact EOF after verified empty addition")
    result.update({"proof_bytes_decoded": len(proof), "proof_record_count": step,
                   "verified_addition_count": len(additions), "ignored_deletion_count": deletions,
                   "ignored_deleted_literal_count": deleted_literal_count,
                   "verified_additions": additions, "all_additions_rup": True,
                   "final_empty_clause_verified": True, "exact_proof_eof": True,
                   "database_clause_count_after_proof": len(database.clauses)})


def main():
    if sys.argv[1:] != ["--check"]:
        raise SystemExit("Only --check is supported; there is no probe or retry mode")
    if CLAIM.exists() or OUTPUT.exists():
        raise SystemExit("Reserved output already exists; no second invocation")
    signal.signal(signal.SIGPROF, alarm_handler)
    signal.signal(signal.SIGXCPU, alarm_handler)
    resource.setrlimit(resource.RLIMIT_CPU, (1, 1))
    signal.setitimer(signal.ITIMER_PROF, max(0.001, 0.68 - time.process_time()))
    report = {"complete": False, "verdict": "UNKNOWN", "class_index": 1,
              "prior_driver_status": "UNKNOWN: incomplete bounded attempt",
              "prior_driver_acceptance_changed": False, "native_invocations": 0,
              "project_modules_imported": [], "geometry_regenerated": False,
              "fixed_seed_nonextendible": False, "global_nonexistence_claimed": False,
              "policy": POLICY, "scope": "Only the frozen full original class-1 CNF and fixed seed"}
    claimed = False
    try:
        guard()
        source_sha = digest(SOURCE)
        config_sha = digest(CONFIG)
        config = read_json(CONFIG)
        old_config_path = DATA / (RUN + ".config.json")
        require(digest(old_config_path) == RUN_PIN[old_config_path], "Frozen prior config")
        old_config = read_json(old_config_path)
        pins = {str(path): value for path, value in RUN_PIN.items()}
        pins.update(old_config["input_sha256"])
        pins.update(old_config["binary_sha256"])
        require(len(pins) == 30, "All thirty frozen input files")
        require(config == {"prepared": True, "source_sha256": source_sha,
                           "input_sha256": pins, "policy": POLICY,
                           "reserved_outputs": [str(CLAIM), str(OUTPUT)]}, "Exact prepared config")
        report.update({"source_sha256": source_sha, "config_sha256": config_sha,
                       "input_sha256": pins, "cnf_sha256": pins[str(DATA / (ENC + ".cnf"))],
                       "proof_sha256": pins[str(DATA / (RUN + ".drat"))]})
        write_exclusive(CLAIM, {"source_sha256": source_sha, "config_sha256": config_sha,
                               "input_sha256": pins, "policy": POLICY, "maximum_attempts": 1})
        claimed = True
        report["claim_sha256"] = digest(CLAIM)
        check_pins(pins)
        report["input_binding_complete"] = True
        check_provenance(pins, old_config)
        report["execution_chain_verified"] = True
        clauses = load_cnf()
        report.update({"original_variable_count": VARIABLES,
                       "original_clause_count": len(clauses), "original_cnf_parse_complete": True})
        database = MonotoneDatabase(clauses)
        del clauses
        check_binary_proof(database, report)
        del database
        check_pins(pins)
        require(digest(SOURCE) == source_sha and digest(CONFIG) == config_sha
                and digest(CLAIM) == report["claim_sha256"], "New source/config/claim unchanged")
        report["input_binding_unchanged_at_end"] = True
        guard()
        report.update({"complete": True, "verdict": "PASS", "fixed_seed_nonextendible": True})
    except Exception as error:
        report.update({"complete": False, "verdict": "UNKNOWN", "fixed_seed_nonextendible": False,
                       "exception": repr(error)})
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    report["total_process_cpu_seconds_before_report_write"] = time.process_time()
    report["peak_rss_bytes_before_report_write"] = rss_bytes()
    child = resource.getrusage(resource.RUSAGE_CHILDREN)
    no_children = child.ru_utime == 0 and child.ru_stime == 0 and child.ru_maxrss == 0
    report["no_child_resource_usage"] = no_children
    if not no_children:
        report.update({"complete": False, "verdict": "UNKNOWN", "fixed_seed_nonextendible": False})
    result_sha = None
    if claimed:
        write_exclusive(OUTPUT, report)
        result_sha = hashlib.sha256(OUTPUT.read_bytes()).hexdigest()
    cpu = time.process_time()
    peak = rss_bytes()
    within = cpu < 1.0 and peak < 150000000 and no_children
    accepted = claimed and report["complete"] and within
    footer = {"complete": bool(accepted), "report_complete": report["complete"],
              "verdict": "PASS" if accepted else "UNKNOWN", "within_budget": within,
              "fixed_seed_nonextendible": bool(accepted), "prior_driver_acceptance_changed": False,
              "result_sha256": result_sha, "exit_code": 0 if accepted else 2,
              "total_process_cpu_seconds_after_report_write_and_hash": cpu,
              "peak_rss_bytes_after_report_write_and_hash": peak,
              "internal_wall_seconds_after_report_write_and_hash": time.monotonic() - START_WALL,
              "measurement_scope": "Absolute process CPU includes interpreter startup, imports, all thirty input hashes twice, CNF parsing, one proof decoding and all RUP trials, final source/config/claim hashes, report write and report hash; excludes this footer serialization and printing. No child is launched."}
    print(json.dumps(footer, sort_keys=True), flush=True)
    return footer["exit_code"]


if __name__ == "__main__":
    raise SystemExit(main())
