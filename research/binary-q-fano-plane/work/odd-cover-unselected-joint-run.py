"""PREPARE ONLY: one bounded solve of the independently certified joint model.

Root alone may invoke --run-prepared after actual static review. No research
module is imported. A normal UNSAT permits one bounded independent DRAT check;
SAT requires all original rows, all actual CNF clauses, and direct 383-block
geometry. No solver retry, additional assumption, or symmetry restriction.
"""

from time import monotonic, process_time, sleep

START = monotonic()

from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations
import json
from math import isfinite
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys


SOURCE = Path(__file__).resolve()
WORK = SOURCE.parent
ROOT = SOURCE.parents[3]
PREFIX = "odd-cover-unselected-joint-run"
CONFIG = WORK / (PREFIX + ".config.json")
MODEL_PREFIX = "odd-cover-unselected-joint-model"
REVIEW_PREFIX = MODEL_PREFIX + "-review"
SCOPE = "all_completions_of_fixed_21_eta_zero"
INPUTS = {
    "data/odd-cover-unselected-35.json": "7d8663220d9e33afb3d8c7ddc6ba891cfd93d58c835059267d8551086cd51d5e",
    "data/odd-cover-unselected-lift.json": "3bfc4c4d30508c57fde481f7536d575fa485418e625987aa8ecb79d71768635c",
    "odd-cover-unselected-local-count.md": "fe64b351d63069824c81c6a1d9a446b43b9fac351d90fe13dc694979c1ddbb8a",
    "odd-cover-unselected-local-pair.md": "75f9c38bed18b8e5e82fbef62215ed3616b9fc9ccfe1cf632c7e8303bd2fe27c",
    "odd-cover-unselected-joint-model.py": "bb198c57f5e3f750bb0df85c726c422fca96ac12695bb59dd2cdd99230c2e6af",
    "odd-cover-unselected-joint-model.config.json": "fe7921cb6af231f429cf3b7c9a6524fdb7950ac333fb2d174581383dca29471d",
    "data/odd-cover-unselected-joint-model.started.json": "fe95517d3862e3642351ce4ba914f5bf1cbf24d37432068172d1dffe49b8f5a3",
    "data/odd-cover-unselected-joint-model.json": "5fb99cb080e0883bcc5b4497e634fc927eba77c398f075c958ece9129a50839f",
    "data/odd-cover-unselected-joint-model.execution.json": "c9aeefe50f420a19e34a458898e758b2d4273061f5bfed528da09dc2834d83dd",
    "data/odd-cover-unselected-joint-model.geometry.json": "68c7050a98b09e7f5fd5965006470a2adb4f272575088100351e70e621a76250",
    "data/odd-cover-unselected-joint-model.cnf": "af54bbe34db71a135197da1b3963100fe3b5ebb40cd3af5759871c673289dc74",
    "odd-cover-unselected-joint-model-review.py": "87a573953109232417299952bc5f040d765bf32a16b137f454744148e59892d4",
    "odd-cover-unselected-joint-model-review.config.json": "a2e92895d4e84479bc6c1f52c85cdeb3e8291841c6c943d1e57688e1ace9f33c",
    "data/odd-cover-unselected-joint-model-review.started.json": "cb5c8bf5cf31c571018c307d2132419e300003ffd1f1c64b43d9f8cd6158a340",
    "data/odd-cover-unselected-joint-model-review.json": "03dfa2ad1906217dfa95891819a87434a7209dc31980ae01f62c4b1575c2ad49",
    "data/odd-cover-unselected-joint-model-review.execution.json": "978ed52019cf0997d120d35edefded9ef22d1df3d81e0a54a5b01c5ec4628615",
}
CADICAL = "/opt/homebrew/Cellar/cadical/3.0.1/bin/cadical"
DRAT = "/Users/Reiko/.local/bin/drat-trim"
DRAT_SHA = "f58f63b0f76945d4c4c9ff6e87afaf870f579e67c0f7cca589492df8fc7ebd47"
BINARIES = {
    CADICAL: "601c9fa8ba5d09fd81bb00c89b3e54832f138bccc3422bd8652e8cda4d74d1fa",
    DRAT: DRAT_SHA,
}
SUFFIXES = {
    "claim": ".started.json", "result": ".json", "model": ".model", "proof": ".drat",
    "candidate": ".candidate.json", "solver_claim": ".solver.started.json",
    "solver_result": ".solver.json", "solver_log": ".solver.log",
    "drat_claim": ".drat.started.json", "drat_result": ".drat.json", "drat_log": ".drat.log",
    "root_execution": ".execution.json",
}
OUTPUTS = {name: "data/" + PREFIX + suffix for name, suffix in SUFFIXES.items()}
PATHS = {name: WORK / relative for name, relative in OUTPUTS.items()}
CNF = WORK / "data" / (MODEL_PREFIX + ".cnf")
GEOMETRY = WORK / "data" / (MODEL_PREFIX + ".geometry.json")
COUNTS = {"variables": 8926, "rows": 2534, "clauses": 767550,
          "literals": 1592514, "cnf_bytes": 10865056, "incidences": 62482}
LIMITS = {
    "combined_cpu_seconds": 30.0, "combined_cpu_early_seconds": 28.5,
    "native_cpu_seconds": {"solver": 18, "drat": 8},
    "parent_cpu_seconds": 3.0, "parent_cpu_early_seconds": 2.6,
    "parent_cpu_hard_seconds": 18, "sampler_cpu_seconds_total": 1.0,
    "sampler_cpu_early_seconds_total": 0.85, "sampler_cpu_hard_seconds_each": 1,
    "combined_rss_bytes": 700_000_000, "combined_rss_early_bytes": 650_000_000,
    "proof_bytes": 48_000_000, "proof_early_bytes": 46_000_000,
    "other_evidence_bytes": 2_000_000, "other_evidence_early_bytes": 1_650_000,
    "root_execution_reserved_bytes": 128_000, "all_evidence_bytes": 50_000_000,
    "log_bytes_each": 500_000, "model_bytes": 128_000, "candidate_bytes": 500_000,
    "metadata_file_bytes": 250_000, "json_input_bytes": 16_000_000,
    "outer_wall_stop_seconds": 36.0, "native_wall_stop_seconds": {"solver": 19.0, "drat": 9.0},
    "sampler_wall_seconds": 0.2, "sampling_interval_seconds": 0.25,
    "term_wait_seconds": 0.15, "kill_wait_seconds": 0.35,
    "log_eof_wait_seconds": 0.15, "drain_bytes_each_call": 65536,
}
POLICY = {
    "maximum_solver_invocations": 1, "maximum_drat_invocations": 1,
    "automatic_retry": False, "initial_probe": False, "solver_threads": 1,
    "research_module_imports": False, "additional_assumptions": [],
    "symmetry_restriction": False, "projection_quota": False,
    "candidate_parameter_annotations_used": False,
    "native_status_location": "model_file_written_by_cadical_w",
    "drat_exit_zero_requires_exact_verified": True,
    "drat_exit_one_requires_pinned_trivial_unsat_and_exact_verified": DRAT_SHA,
    "proof_minimum_bytes": 0,
    "root_execution_is_written_only_by_root": True,
}
CHILDREN = []
STOP = {"reason": None}


class BudgetStop(Exception):
    pass


def require(condition, message):
    if not condition:
        raise ValueError(message)


def elapsed():
    return monotonic() - START


def peak(who=resource.RUSAGE_SELF):
    return int(resource.getrusage(who).ru_maxrss * (1 if sys.platform == "darwin" else 1024))


def child_cpu():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def stop_requested(number, _frame):
    # Do not throw between wait4's successful reap and the rusage transaction.
    if STOP["reason"] is None:
        STOP["reason"] = "Supervisor signal " + str(number)


def rss_upper():
    native = max((child["peak_rss_bytes"] or 0 for child in CHILDREN if child["kind"] != "sampler"), default=0)
    sampler = max((child["peak_rss_bytes"] or 0 for child in CHILDREN if child["kind"] == "sampler"), default=0)
    return peak() + native + sampler


def guard():
    if STOP["reason"]:
        raise BudgetStop(STOP["reason"])
    if process_time() >= LIMITS["parent_cpu_early_seconds"]:
        raise BudgetStop("Absolute parent CPU reserve guard")
    live_cpu_upper = sum(monotonic() - child["started"] for child in CHILDREN
                         if not child["reaped"] and not child["lost_wait_status"])
    # All pinned native tools and ps are single-threaded; live wall time is a
    # conservative CPU upper bound, not an observed CPU measurement.
    if process_time() + child_cpu() + live_cpu_upper >= LIMITS["combined_cpu_early_seconds"]:
        raise BudgetStop("Shared total CPU reserve guard")
    sampler_cpu = sum(child["cpu_seconds"] or 0 for child in CHILDREN if child["kind"] == "sampler")
    sampler_live = sum(monotonic() - child["started"] for child in CHILDREN
                       if child["kind"] == "sampler" and not child["reaped"] and not child["lost_wait_status"])
    if sampler_cpu + sampler_live >= LIMITS["sampler_cpu_early_seconds_total"]:
        raise BudgetStop("Aggregate sampler CPU reserve guard")
    if rss_upper() >= LIMITS["combined_rss_early_bytes"]:
        raise BudgetStop("Observed combined RSS reserve guard")
    if elapsed() >= LIMITS["outer_wall_stop_seconds"]:
        raise BudgetStop("Internal wall watchdog")


def digest(path, guarded=True):
    checksum = sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(262144), b""):
            checksum.update(chunk)
            if guarded:
                guard()
    return checksum.hexdigest()


def load(path, guarded=True):
    require(path.stat().st_size < LIMITS["json_input_bytes"], "Bounded JSON input: " + path.name)
    value = json.loads(path.read_text())
    require(type(value) is dict, "JSON object: " + path.name)
    if guarded:
        guard()
    return value


def evidence_sizes():
    sizes = {name: path.stat().st_size for name, path in PATHS.items()
             if name != "root_execution" and path.exists()}
    proof = sizes.get("proof", 0)
    other = sum(size for name, size in sizes.items() if name != "proof")
    return sizes, proof, other


def save_new(path, value, limit=None, guarded=True):
    if guarded:
        guard()
    payload = (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")
    require(len(payload) < (limit or LIMITS["metadata_file_bytes"]), "Bounded new JSON file")
    _, proof, other = evidence_sizes()
    reserved = LIMITS["root_execution_reserved_bytes"]
    require(other + len(payload) + reserved < LIMITS["other_evidence_bytes"]
            and proof + other + len(payload) + reserved < LIMITS["all_evidence_bytes"],
            "New evidence and Root execution reserve")
    with path.open("xb") as stream:
        stream.write(payload)
    if guarded:
        guard()


def evidence_guard(early=True):
    sizes, proof, other = evidence_sizes()
    require(proof < LIMITS["proof_bytes"], "Proof final byte cap")
    require(sizes.get("model", 0) < LIMITS["model_bytes"], "Native model byte cap")
    require(other + LIMITS["root_execution_reserved_bytes"] < LIMITS["other_evidence_bytes"]
            and proof + other + LIMITS["root_execution_reserved_bytes"] < LIMITS["all_evidence_bytes"],
            "All evidence byte caps with Root record reserve")
    if early and (proof >= LIMITS["proof_early_bytes"] or other >= LIMITS["other_evidence_early_bytes"]):
        raise BudgetStop("Sampled proof or auxiliary-evidence reserve guard")


def commands():
    return {
        "solver": [CADICAL, "-t", "18", "-w", str(PATHS["model"]), str(CNF), str(PATHS["proof"])],
        "drat": [DRAT, str(CNF), str(PATHS["proof"]), "-t", "8"],
    }


def verify_pins(source_hash, config_hash):
    for relative, expected in INPUTS.items():
        require(digest(WORK / relative) == expected, "Frozen input hash: " + relative)
    for name, expected in BINARIES.items():
        require(digest(Path(name)) == expected, "Pinned native binary: " + name)
    require(digest(SOURCE) == source_hash and digest(CONFIG) == config_hash, "Runner and configuration unchanged")


def finite_nonnegative(value):
    return type(value) in (int, float) and isfinite(value) and value >= 0


def prerequisite_footer(footer):
    require(all(footer.get(key) is True for key in ("complete", "report_complete", "within_budget"))
            and footer["exit_code"] == 0, "Completed prerequisite actual footer")
    cpu = footer["total_process_cpu_seconds_after_report_write_and_hash"]
    rss = footer["peak_rss_bytes_after_report_write_and_hash"]
    require(finite_nonnegative(cpu) and cpu < 5 and type(rss) is int and 0 <= rss < 300_000_000,
            "Prerequisite after-report CPU/RSS samples")


def verify_provenance():
    old_inputs = {name: value for name, value in INPUTS.items()
                  if name in ("data/odd-cover-unselected-35.json", "data/odd-cover-unselected-lift.json",
                              "odd-cover-unselected-local-count.md", "odd-cover-unselected-local-pair.md")}
    producer_names = {
        "source": MODEL_PREFIX + ".py", "config": MODEL_PREFIX + ".config.json",
        "claim": "data/" + MODEL_PREFIX + ".started.json", "result": "data/" + MODEL_PREFIX + ".json",
        "geometry": "data/" + MODEL_PREFIX + ".geometry.json", "cnf": "data/" + MODEL_PREFIX + ".cnf",
    }
    producer = load(WORK / producer_names["result"])
    claim = load(WORK / producer_names["claim"])
    execution = load(WORK / "data" / (MODEL_PREFIX + ".execution.json"))
    require(execution["invocations"] == 1 and execution["exit_code"] == 0
            and execution["source_mutated_after_run"] is False
            and finite_nonnegative(execution["tool_wall_time_seconds"]), "Actual unique producer execution")
    for label, relative in producer_names.items():
        require((ROOT / execution[label + "_path"]).resolve() == WORK / relative
                and execution[label + "_sha256"] == INPUTS[relative], "Producer actual path and digest")
    footer = execution["stdout_json"]
    require(json.loads(execution["stdout_raw"]) == footer, "Producer raw actual footer")
    prerequisite_footer(footer)
    for label, relative in producer_names.items():
        require(footer[label + "_sha256"] == INPUTS[relative], "Producer actual footer digest: " + label)
    expected_binding = {"source_sha256": INPUTS[producer_names["source"]],
                        "config_sha256": INPUTS[producer_names["config"]], "inputs": old_inputs}
    require(claim["bindings"] == expected_binding and claim["scope"] == SCOPE
            and claim["status"] == "STARTED_NOT_ACCEPTED", "Producer starting claim binding")
    expected_binding["claim_sha256"] = INPUTS[producer_names["claim"]]
    require(producer["bindings"] == expected_binding and producer["complete"] is True
            and producer["scope"] == SCOPE and producer["phase"] == "complete"
            and producer["input_binding_unchanged_at_end"] is True
            and producer["status"] == footer["status"] == "MODEL_GENERATED_REQUIRES_INDEPENDENT_REVIEW",
            "Frozen complete producer report")
    require(producer["sat_status"] is None and producer["global_nonexistence_claimed"] is False
            and producer["independent_geometry_review_required"] is True, "Producer historical scope")
    cnf_info = producer["cnf"]
    require(cnf_info == {"variables": 8926, "clauses": 767550, "literals": 1592514,
                        "bytes": 10865056, "auxiliary_variables": 0, "strict_readback": True,
                        "encoding": "row_order_alo_then_lex_pairwise_amo",
                        "sha256": INPUTS[producer_names["cnf"]]}, "Actual original CNF identity")
    require(footer["counts"] == producer["counts"] and footer["strict_cnf_readback"] is True
            and footer["cnf_sha256"] == cnf_info["sha256"]
            and footer["geometry_sha256"] == producer["geometry_sha256"] == INPUTS[producer_names["geometry"]],
            "Producer actual result and geometry bindings")

    review_names = {"source": REVIEW_PREFIX + ".py", "config": REVIEW_PREFIX + ".config.json",
                    "claim": "data/" + REVIEW_PREFIX + ".started.json",
                    "result": "data/" + REVIEW_PREFIX + ".json"}
    review = load(WORK / review_names["result"])
    initial = load(WORK / review_names["claim"])
    actual = load(WORK / "data" / (REVIEW_PREFIX + ".execution.json"))
    require(actual["invocations"] == 1 and actual["actual_exit_code"] == 0
            and actual["source_mutated_after_run"] is False and finite_nonnegative(actual["tool_wall_seconds"]),
            "Actual unique independent review execution")
    for label, relative in review_names.items():
        require(actual[label] == relative and actual[label + "_sha256"] == INPUTS[relative],
                "Independent review actual path and digest")
    observed = actual["stdout_json"]
    require(json.loads(actual["stdout_raw"]) == observed, "Independent review raw actual footer")
    prerequisite_footer(observed)
    review_inputs = {**old_inputs, **{name: INPUTS[name] for name in producer_names.values()},
                     "data/" + MODEL_PREFIX + ".execution.json": INPUTS["data/" + MODEL_PREFIX + ".execution.json"]}
    require(review["input_sha256"] == initial["input_sha256"] == review_inputs,
            "All independent review original input bindings")
    for field, relative in (("source_sha256", review_names["source"]), ("config_sha256", review_names["config"])):
        require(review[field] == initial[field] == observed[field] == INPUTS[relative], "Independent source/config binding")
    require(review["claim_sha256"] == observed["claim_sha256"] == INPUTS[review_names["claim"]]
            and observed["result_sha256"] == INPUTS[review_names["result"]], "Independent actual claim/result binding")
    require(review["scope"] == actual["scope"] == initial["scope"] == observed["scope"] == SCOPE
            and initial["status"] == "STARTED_NOT_ACCEPTED"
            and review["verdict"] == observed["verdict"] == "PASS", "Independently reviewed branch identity")
    require(all(review[key] is True for key in ("complete", "model_equivalence_certified",
                "input_binding_unchanged_at_end", "producer_actual_execution_chain_verified", "no_child_resource_usage"))
            and observed["model_equivalence_certified"] is True and review["cnf_review"] == cnf_info,
            "Actual independent original-geometry and full-CNF PASS")
    geometry_review = review["geometry_review"]
    require(all(geometry_review[key] is True for key in (
        "all_acceptance_and_rejection_decisions_verified", "all_raw_spaces_distinct",
        "all_rejection_witnesses_verified", "all_saved_candidate_bases_replayed",
        "ambient_lines_independently_reconstructed", "complete_independent_row_column_transpose_verified",
        "fixed_blocks_independently_reconstructed", "old_certificate_first_21_spaces_verified",
        "raw_completeness_by_actual_intersection_and_theoretical_count")), "Complete independent geometry coverage")
    require(geometry_review["counts"] == producer["counts"]
            and geometry_review["raw_point_counts_by_P"] == [560] * 7
            and geometry_review["accepted_point_counts_by_P"] == [178] * 7, "All actual candidate groups")
    require(geometry_review["candidate_parameter_semantics_certified"] is False
            and geometry_review["candidate_order_annotation_semantics_certified"] is False
            and review["sat_status"] is None and review["global_nonexistence_claimed"] is False,
            "Use certified spaces and incidences, not parameter annotations or a prior SAT claim")
    require(review["policy"]["child_processes"] == review["policy"]["native_calls"]
            == review["policy"]["solver_calls"] == 0, "Independent checker launched no native child")
    guard()


def child_limits(kind):
    limit = LIMITS["sampler_cpu_hard_seconds_each"] if kind == "sampler" else LIMITS["native_cpu_seconds"][kind]
    resource.setrlimit(resource.RLIMIT_CPU, (limit, limit))
    if kind != "sampler":
        resource.setrlimit(resource.RLIMIT_FSIZE, (LIMITS["proof_bytes"], LIMITS["proof_bytes"]))
    for number in (signal.SIGPROF, signal.SIGALRM, signal.SIGXCPU, signal.SIGXFSZ):
        signal.signal(number, signal.SIG_DFL)


def spawn(command, kind):
    environment = dict(os.environ)
    environment.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")
    started = monotonic()
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, bufsize=0,
                               start_new_session=True, env=environment, preexec_fn=lambda: child_limits(kind))
    child = {"process": process, "kind": kind, "pid": process.pid, "started": started,
             "return_code": None, "reaped": False, "lost_wait_status": False,
             "cpu_seconds": None, "peak_rss_bytes": None, "cleanup_signals": []}
    CHILDREN.append(child)
    os.set_blocking(process.stdout.fileno(), False)
    return child


def observe(child):
    if child["reaped"] or child["lost_wait_status"]:
        return child["reaped"]
    try:
        pid, status, usage = os.wait4(child["pid"], os.WNOHANG)
    except ChildProcessError:
        child["lost_wait_status"] = True
        return False
    if pid:
        code = os.waitstatus_to_exitcode(status)
        child["process"].returncode = code
        child.update(return_code=code, reaped=True, cpu_seconds=usage.ru_utime + usage.ru_stime,
                     peak_rss_bytes=int(usage.ru_maxrss * (1 if sys.platform == "darwin" else 1024)))
    return child["reaped"]


def signal_group(child, number):
    try:
        os.killpg(child["pid"], number)
        child["cleanup_signals"].append(int(number))
    except ProcessLookupError:
        pass
    except OSError as error:
        child["cleanup_signal_error"] = repr(error)


def reap_until(child, deadline):
    while not observe(child) and not child["lost_wait_status"] and monotonic() < deadline:
        sleep(0.005)
    return observe(child)


def cleanup(child, graceful=True):
    if observe(child) or child["lost_wait_status"]:
        return child["reaped"]
    # No ordinary throwing guard interrupts TERM/KILL and their bounded reap.
    if graceful:
        signal_group(child, signal.SIGTERM)
        if reap_until(child, monotonic() + LIMITS["term_wait_seconds"]):
            return True
    signal_group(child, signal.SIGKILL)
    return reap_until(child, monotonic() + LIMITS["kill_wait_seconds"])


def child_record(child):
    return {key: value for key, value in child.items() if key != "process"}


def sample_rss(native):
    sampler = None
    try:
        sampler = spawn(["/bin/ps", "-o", "rss=", "-p", str(native["pid"])], "sampler")
        deadline = monotonic() + LIMITS["sampler_wall_seconds"]
        while not observe(sampler):
            guard()
            if monotonic() >= deadline:
                raise BudgetStop("RSS sampler wall stop")
            sleep(0.005)
        chunks, count, eof = [], 0, False
        while count <= 1024:
            try:
                block = os.read(sampler["process"].stdout.fileno(), 1025 - count)
            except BlockingIOError:
                break
            if not block:
                eof = True
                break
            chunks.append(block)
            count += len(block)
        require(eof and count <= 1024, "Bounded complete sampler output")
        fields = b"".join(chunks).split()
        if not fields and sampler["return_code"] in (0, 1) and observe(native):
            return None
        require(sampler["return_code"] == 0 and len(fields) == 1 and fields[0].isdigit(), "Actual RSS sample")
        sampler_peak = max((child["peak_rss_bytes"] or 0 for child in CHILDREN if child["kind"] == "sampler"), default=0)
        combined = peak() + int(fields[0]) * 1024 + sampler_peak
        if combined >= LIMITS["combined_rss_early_bytes"]:
            raise BudgetStop("Sampled combined RSS reserve guard")
        return combined
    finally:
        if sampler is not None:
            cleanup(sampler, graceful=False)
            sampler["process"].stdout.close()


def drain_log(child, stream, state):
    if state["log_complete"]:
        return
    allowance = LIMITS["drain_bytes_each_call"]
    while allowance:
        try:
            block = os.read(child["process"].stdout.fileno(), min(8192, allowance))
        except BlockingIOError:
            return
        if not block:
            state["log_complete"] = True
            return
        room = LIMITS["log_bytes_each"] - state["log_bytes"]
        if len(block) > room:
            if room:
                stream.write(block[:room])
                state["log_bytes"] += room
            state["log_truncated"] = True
            raise BudgetStop("Native log byte cap")
        stream.write(block)
        state["log_bytes"] += len(block)
        allowance -= len(block)


def run_stage(name, source_hash, config_hash, claim_hash):
    state = {"stage": name, "command": commands()[name], "attempts": 1, "native_invocations": 0,
             "source_sha256": source_hash, "config_sha256": config_hash, "run_claim_sha256": claim_hash,
             "stop_reason": None, "reaped": False, "return_code": None,
             "log_bytes": 0, "log_complete": False, "log_truncated": False,
             "largest_sampled_proof_bytes": 0, "sampled_combined_peak_rss_bytes": 0}
    save_new(PATHS[name + "_claim"], state)
    child = None
    try:
        guard()
        if name == "solver":
            # These are first created exclusively; the one native process is
            # then allowed to fill its own reserved empty files.
            for key in ("model", "proof"):
                with PATHS[key].open("xb"):
                    pass
        with PATHS[name + "_log"].open("xb", buffering=0) as stream:
            try:
                child = spawn(state["command"], name)
                state.update(native_invocations=1, native_pid=child["pid"])
                next_sample = 0.0
                while True:
                    drain_log(child, stream, state)
                    if observe(child):
                        break
                    guard()
                    evidence_guard(early=True)
                    state["largest_sampled_proof_bytes"] = max(
                        state["largest_sampled_proof_bytes"], PATHS["proof"].stat().st_size)
                    if monotonic() - child["started"] >= LIMITS["native_wall_stop_seconds"][name]:
                        raise BudgetStop("Native stage wall reserve guard")
                    if monotonic() >= next_sample:
                        sampled = sample_rss(child)
                        if sampled is not None:
                            state["sampled_combined_peak_rss_bytes"] = max(state["sampled_combined_peak_rss_bytes"], sampled)
                        next_sample = monotonic() + LIMITS["sampling_interval_seconds"]
                    sleep(0.01)
                # A successful wait4 does not imply that the log pipe was
                # fully drained. Only actual EOF permits status parsing.
                deadline = monotonic() + LIMITS["log_eof_wait_seconds"]
                while not state["log_complete"]:
                    guard()
                    drain_log(child, stream, state)
                    if not state["log_complete"]:
                        if monotonic() >= deadline:
                            raise BudgetStop("No complete native log EOF after reap")
                        sleep(0.005)
            finally:
                if child is not None:
                    cleanup(child)
                    child["process"].stdout.close()
    except BaseException as error:
        state["stop_reason"] = repr(error)[:1000]
    finally:
        if child is not None:
            cleanup(child)
            state.update(reaped=child["reaped"], return_code=child["return_code"],
                         native_cpu_seconds=child["cpu_seconds"], native_peak_rss_bytes=child["peak_rss_bytes"],
                         native_wait4_record=child_record(child))
        state["wall_seconds_at_stage_report"] = elapsed()
        state["proof_bytes_at_stage_report"] = PATHS["proof"].stat().st_size if PATHS["proof"].exists() else None
        if PATHS[name + "_log"].exists():
            state["log_sha256"] = digest(PATHS[name + "_log"], guarded=False)
        save_new(PATHS[name + "_result"], state, guarded=False)
    return state


def normal_stage(state, code):
    child = state.get("native_wait4_record", {})
    cpu = state.get("native_cpu_seconds")
    return (state["native_invocations"] == 1 and state["reaped"] is True and state["return_code"] == code
            and state["stop_reason"] is None and state["log_complete"] is True and state["log_truncated"] is False
            and child.get("lost_wait_status") is False and child.get("cleanup_signals") == []
            and "cleanup_signal_error" not in child and finite_nonnegative(cpu)
            and cpu <= LIMITS["native_cpu_seconds"][state["stage"]])


def native_model():
    path = PATHS["model"]
    require(path.exists() and path.stat().st_size < LIMITS["model_bytes"], "Bounded native status/model file")
    raw = path.read_bytes()
    status, assignment, terminated = None, {}, False
    for line in raw.splitlines():
        words = line.split()
        if not words or words[0] == b"c":
            continue
        if words[0] == b"s":
            require(status is None and len(words) == 2
                    and words[1] in (b"SATISFIABLE", b"UNSATISFIABLE", b"UNKNOWN"), "Exact native status in model file")
            status = words[1].decode("ascii")
            continue
        require(words[0] == b"v" and status == "SATISFIABLE", "Native SAT assignment record")
        for word in words[1:]:
            require(not terminated, "No assignment token after terminal zero")
            literal = int(word)
            require(str(literal).encode("ascii") == word, "Canonical native model integer")
            if literal == 0:
                terminated = True
                continue
            variable = abs(literal)
            require(1 <= variable <= 8926 and (variable not in assignment or assignment[variable] == (literal > 0)),
                    "Complete consistent original SAT variable")
            assignment[variable] = literal > 0
    require(status is not None, "Native status retained by -w")
    if status == "SATISFIABLE":
        require(terminated and set(assignment) == set(range(1, 8927)), "All 8926 original variable assignments")
    else:
        require(not assignment and not terminated, "No assignment attached to non-SAT status")
    return status, assignment, sha256(raw).hexdigest()


def space_points(basis):
    require(type(basis) is list and len(basis) == 3
            and all(type(value) is int and 1 <= value < 128 for value in basis), "Actual seven-dimensional basis")
    points = [0]
    for vector in basis:
        points += [point ^ vector for point in points]
    require(len(set(points)) == 8, "Independent three-dimensional block")
    return tuple(sorted(points[1:]))


def validate_sat(assignment, model_hash, bindings):
    geometry = load(GEOMETRY)
    rows = geometry["residual_rows"]
    raw = geometry["raw_candidates"]
    fixed = geometry["fixed_blocks"]
    require(geometry["scope"] == SCOPE and len(rows) == 2534 and len(raw) == 11600 and len(fixed) == 21,
            "Certified original joint model dimensions")
    variables = [record for record in raw if record["variable"] is not None]
    require([record["variable"] for record in variables] == list(range(1, 8927)), "Certified actual variable order")
    require([row["row_id"] for row in rows] == list(range(1, 2535)), "All original row identifiers")
    selected = [record for record in variables if assignment[record["variable"]]]
    require(len(selected) == 362 and sum(record["B_intersection_point"] is not None for record in selected) == 98,
            "Exactly 98 point-kernel and 264 zero-kernel selected blocks")
    for row in rows:
        require(sum(assignment[value] for value in row["variables"]) == 1, "Every original row covered exactly once")
    guard()
    clauses, literals, checksum, byte_count = 0, 0, sha256(), 0
    with CNF.open("rb") as stream:
        header = stream.readline()
        require(header == b"p cnf 8926 767550\n", "Frozen actual CNF header")
        checksum.update(header)
        byte_count += len(header)
        for line in stream:
            values = tuple(map(int, line.split()))
            require(values and values[-1] == 0 and all(1 <= abs(value) <= 8926 for value in values[:-1]),
                    "Every actual CNF clause and terminal zero")
            require(line == (" ".join(map(str, values)) + "\n").encode("ascii"), "Canonical actual CNF clause")
            require(any(assignment[abs(value)] == (value > 0) for value in values[:-1]), "Every actual CNF clause satisfied")
            checksum.update(line)
            byte_count += len(line)
            clauses += 1
            literals += len(values) - 1
            if clauses % 512 == 0:
                guard()
    require((clauses, literals, byte_count) == (767550, 1592514, 10865056)
            and checksum.hexdigest() == INPUTS["data/" + MODEL_PREFIX + ".cnf"], "All actual CNF clauses and exact EOF")
    all_lines = {tuple(sorted((a, b, a ^ b))) for a, b in combinations(range(1, 128), 2)}
    b_lines = {line for line in all_lines if line[-1] < 8}
    require(len(all_lines) == 2667 and len(b_lines) == 7, "Independent complete ambient line catalog")
    block_bases = [record["basis"] for record in fixed] + [record["basis"] for record in selected]
    distinct, incidence, intersection_histogram = set(), Counter(), Counter()
    for index, basis in enumerate(block_bases):
        points = space_points(basis)
        require(points not in distinct, "All 383 original blocks are distinct")
        distinct.add(points)
        intersection_histogram[sum(point < 8 for point in points)] += 1
        lines = {tuple(sorted((a, b, a ^ b))) for a, b in combinations(points, 2)}
        require(len(lines) == 7 and all(line in all_lines for line in lines), "Seven actual lines of each selected block")
        incidence.update(lines)
        if index % 32 == 0:
            guard()
    require(len(distinct) == 383 and set(incidence) == all_lines
            and intersection_histogram == {3: 21, 1: 98, 0: 264}, "Direct complete 383-block geometry")
    require(all(incidence[line] == (3 if line in b_lines else 1) for line in all_lines)
            and Counter(incidence.values()) == {1: 2660, 3: 7}, "All 2667 original line multiplicities")
    require(digest(PATHS["model"]) == model_hash and digest(GEOMETRY) == INPUTS["data/" + MODEL_PREFIX + ".geometry.json"],
            "Native assignment and certified geometry unchanged after direct validation")
    candidate = {
        "schema_version": 1, "scope": SCOPE, "bindings": bindings, "native_model_sha256": model_hash,
        "assignment": [value if assignment[value] else -value for value in range(1, 8927)],
        "selected_variables": [record["variable"] for record in selected],
        "selected_blocks": [{key: record[key] for key in ("variable", "basis", "row_ids", "ambient_line_ids",
                                                         "B_intersection_point")} for record in selected],
        "fixed_21_bases": [record["basis"] for record in fixed],
        "verified_original_rows": 2534, "verified_actual_cnf_clauses": clauses,
        "verified_actual_cnf_literals": literals, "verified_actual_cnf_bytes": byte_count,
        "verified_all_383_block_bases": True, "verified_all_2667_line_multiplicities": True,
        "point_kernel_selected": 98, "zero_kernel_selected": 264, "total_blocks": 383,
        "line_multiplicity_histogram": {"1": 2660, "3": 7},
        "complete_381_block_design_claimed": False, "candidate_parameter_annotations_used": False,
    }
    save_new(PATHS["candidate"], candidate, limit=LIMITS["candidate_bytes"])
    return digest(PATHS["candidate"])


def accept_drat(state):
    require(state["log_complete"] is True and state["log_truncated"] is False, "Complete DRAT log through actual EOF")
    raw = PATHS["drat_log"].read_bytes()
    require(len(raw) <= LIMITS["log_bytes_each"] and sha256(raw).hexdigest() == state["log_sha256"], "Unchanged bounded DRAT log")
    # Recognize only actual CR/LF record boundaries. Keep every other byte:
    # trailing spaces, tabs, and embedded status text are never normalized.
    lines = raw.replace(b"\r\n", b"\n").replace(b"\r", b"\n").split(b"\n")
    require(lines.count(b"s VERIFIED") == 1
            and not any(line.startswith(b"s ") and line != b"s VERIFIED" for line in lines),
            "Exactly one complete positive DRAT status and no contrary status")
    if normal_stage(state, 0):
        return "normal_exit_zero_verified"
    require(normal_stage(state, 1) and digest(Path(DRAT)) == DRAT_SHA
            and lines.count(b"c trivial UNSAT") == 1,
            "Only the pinned normal exit-one trivial-UNSAT branch is accepted")
    return "pinned_exit_one_trivial_unsat_verified"


def resource_summary():
    all_reaped = all(child["reaped"] and not child["lost_wait_status"] for child in CHILDREN)
    summed = sum(child["cpu_seconds"] or 0 for child in CHILDREN)
    cumulative = child_cpu()
    tolerance = 0.000002 * len(CHILDREN) + 0.000001
    accounting = all_reaped and abs(summed - cumulative) <= tolerance
    child_upper = max(summed, cumulative)
    sampler_cpu = sum(child["cpu_seconds"] or 0 for child in CHILDREN if child["kind"] == "sampler")
    native_ok = all(finite_nonnegative(child["cpu_seconds"])
                    and child["cpu_seconds"] <= LIMITS["native_cpu_seconds"][child["kind"]]
                    for child in CHILDREN if child["kind"] != "sampler")
    parent_cpu, rss = process_time(), rss_upper()
    sizes, proof, other = evidence_sizes()
    reserved_other = other + LIMITS["root_execution_reserved_bytes"]
    file_ok = (proof < LIMITS["proof_bytes"] and sizes.get("model", 0) < LIMITS["model_bytes"]
               and all(sizes.get(name, 0) <= LIMITS["log_bytes_each"] for name in ("solver_log", "drat_log"))
               and reserved_other < LIMITS["other_evidence_bytes"]
               and proof + reserved_other < LIMITS["all_evidence_bytes"])
    within = (accounting and native_ok and STOP["reason"] is None
              and parent_cpu < LIMITS["parent_cpu_seconds"] and sampler_cpu < LIMITS["sampler_cpu_seconds_total"]
              and parent_cpu + child_upper < LIMITS["combined_cpu_seconds"]
              and rss < LIMITS["combined_rss_bytes"] and file_ok)
    return {
        "resource_accounting_complete": accounting, "all_children_reaped": all_reaped,
        "summed_wait4_child_cpu_seconds": summed, "cumulative_reaped_child_cpu_seconds": cumulative,
        "child_cpu_rounding_difference_seconds": abs(summed - cumulative),
        "child_cpu_rounding_tolerance_seconds": tolerance, "child_cpu_budget_value": child_upper,
        "parent_cpu_seconds": parent_cpu, "sampler_cpu_seconds_total": sampler_cpu,
        "native_cpu_limits_observed": native_ok, "combined_cpu_seconds": parent_cpu + child_upper,
        "combined_peak_rss_upper_bound_bytes": rss, "proof_bytes": proof,
        "other_evidence_bytes_before_root_record": other, "root_execution_reserved_bytes": LIMITS["root_execution_reserved_bytes"],
        "all_evidence_bytes_with_root_reserve": proof + reserved_other,
        "evidence_size_observation_passed": file_ok, "within_budget": within,
    }


def main():
    require(sys.argv[1:] == ["--run-prepared"] and sys.flags.optimize == 0, "Only Root's prepared unoptimized single-run entry")
    require(not any(path.exists() or path.is_symlink() for path in PATHS.values()), "Preserve every reserved output; no retry")
    source_hash, config_hash = digest(SOURCE, False), digest(CONFIG, False)
    expected = {"schema_version": 1, "prepared": True, "scope": SCOPE, "source": SOURCE.name,
                "source_sha256": source_hash, "input_sha256": INPUTS, "binary_sha256": BINARIES,
                "outputs": OUTPUTS, "counts": COUNTS, "limits": LIMITS, "policy": POLICY, "commands": commands()}
    require(load(CONFIG, False) == expected, "Exact reviewed source, input, command, output and budget configuration")
    bindings = {"source_sha256": source_hash, "config_sha256": config_hash,
                "input_sha256": INPUTS, "binary_sha256": BINARIES}
    claim = {"schema_version": 1, "scope": SCOPE, "created_utc": datetime.now(timezone.utc).isoformat(),
             "status": "STARTED_NOT_ACCEPTED", "bindings": dict(bindings), "limits": LIMITS,
             "policy": POLICY, "outputs": OUTPUTS, "commands": commands()}
    save_new(PATHS["claim"], claim, guarded=False)
    claim_hash = digest(PATHS["claim"], False)
    bindings["claim_sha256"] = claim_hash
    report = {"schema_version": 1, "scope": SCOPE, "bindings": bindings, "limits": LIMITS, "policy": POLICY,
              "outputs": OUTPUTS, "counts": COUNTS, "complete": False, "status": "UNKNOWN",
              "phase": "preflight", "satisfiability": None, "odd_cover_383_verified": False,
              "fixed_21_branch_nonextendible": False, "complete_381_block_design_claimed": False,
              "global_nonexistence_claimed": False, "solver_invocations": 0, "drat_invocations": 0}
    # Parent hard >= 18 permits native children to inherit then lower their
    # hard limits to 18 or 8. Parent itself retains its absolute 3-second rule.
    resource.setrlimit(resource.RLIMIT_CPU, (3, LIMITS["parent_cpu_hard_seconds"]))
    for number in (signal.SIGPROF, signal.SIGALRM, signal.SIGXCPU):
        signal.signal(number, stop_requested)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, LIMITS["parent_cpu_early_seconds"] - process_time()))
    signal.setitimer(signal.ITIMER_REAL, max(0.001, LIMITS["outer_wall_stop_seconds"] - elapsed()))
    try:
        guard()
        verify_pins(source_hash, config_hash)
        verify_provenance()
        report["independent_model_execution_chain_verified"] = True
        report["phase"] = "solver"
        solver = run_stage("solver", source_hash, config_hash, claim_hash)
        report.update(solver=solver, solver_invocations=solver["native_invocations"])
        guard()
        evidence_guard(early=False)
        if normal_stage(solver, 10):
            status, assignment, model_hash = native_model()
            require(status == "SATISFIABLE", "Normal SAT code agrees with model-file status")
            report["phase"] = "direct_sat_validation"
            report["candidate_sha256"] = validate_sat(assignment, model_hash, bindings)
            report.update(complete=True, status="SAT_VERIFIED", satisfiability="SAT", odd_cover_383_verified=True,
                          native_model_sha256=model_hash)
        elif normal_stage(solver, 20):
            status, assignment, model_hash = native_model()
            require(status == "UNSATISFIABLE" and not assignment, "Normal UNSAT code agrees with model-file status")
            require(PATHS["proof"].exists(), "Actual proof file required before independent check")
            report.update(unverified_solver_status="UNSAT", native_model_sha256=model_hash)
            proof_hash = digest(PATHS["proof"])
            report["proof_sha256_before_check"] = proof_hash
            verify_pins(source_hash, config_hash)
            report["phase"] = "independent_drat_verification"
            checker = run_stage("drat", source_hash, config_hash, claim_hash)
            report.update(drat=checker, drat_invocations=checker["native_invocations"])
            guard()
            evidence_guard(early=False)
            accepted_path = accept_drat(checker)
            require(digest(PATHS["proof"]) == proof_hash and digest(PATHS["model"]) == model_hash,
                    "Proof and solver status unchanged throughout independent checking")
            report.update(complete=True, status="UNSAT_VERIFIED", satisfiability="UNSAT",
                          fixed_21_branch_nonextendible=True, drat_acceptance_path=accepted_path)
        else:
            report["unknown_reason"] = "No accepted normal solver SAT or UNSAT result"
        report["phase"] = "final_bindings"
        verify_pins(source_hash, config_hash)
        require(digest(PATHS["claim"]) == claim_hash, "Original unique attempt claim unchanged")
        evidence_guard(early=False)
        guard()
        report["input_binding_unchanged_at_end"] = True
    except BaseException as error:
        report.update(complete=False, status="UNKNOWN", satisfiability=None, odd_cover_383_verified=False,
                      fixed_21_branch_nonextendible=False, exception=repr(error)[:1000])
    finally:
        for child in CHILDREN:
            if not child["reaped"] and not child["lost_wait_status"]:
                cleanup(child, graceful=False)
            if child["process"].stdout is not None and not child["process"].stdout.closed:
                child["process"].stdout.close()
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.setitimer(signal.ITIMER_REAL, 0)
    observed = resource_summary()
    report.update(resource_before_report=observed, attempt_finished=observed["all_children_reaped"],
                  child_observations=[child_record(child) for child in CHILDREN],
                  solver_invocations=sum(child["kind"] == "solver" for child in CHILDREN),
                  drat_invocations=sum(child["kind"] == "drat" for child in CHILDREN),
                  internal_wall_seconds_before_report=elapsed())
    if not observed["within_budget"]:
        report.update(complete=False, status="UNKNOWN", satisfiability=None, odd_cover_383_verified=False,
                      fixed_21_branch_nonextendible=False, unknown_reason="Incomplete accounting or observed resource/evidence limit")
    report["artifact"] = {}
    try:
        for name, path in PATHS.items():
            if name in ("result", "root_execution") or not path.exists():
                continue
            size = path.stat().st_size
            record = {"path": OUTPUTS[name], "bytes": size}
            if report["complete"] or size <= 1_000_000:
                record["sha256"] = digest(path, False)
            else:
                record.update(sha256=None, hash_omitted_for_bounded_unknown_attempt=True)
            report["artifact"][name] = record
    except BaseException as error:
        report.update(complete=False, status="UNKNOWN", satisfiability=None,
                      odd_cover_383_verified=False, fixed_21_branch_nonextendible=False,
                      artifact_error=repr(error)[:1000])
    if report["complete"] and report["fixed_21_branch_nonextendible"]:
        if report["artifact"]["proof"]["sha256"] != report["proof_sha256_before_check"]:
            report.update(complete=False, status="UNKNOWN", satisfiability=None,
                          fixed_21_branch_nonextendible=False, unknown_reason="Final proof artifact changed")
    result_hash, report_written = None, False
    try:
        save_new(PATHS["result"], report, guarded=False)
        result_hash = digest(PATHS["result"], False)
        report_written = True
    except BaseException as error:
        report.update(complete=False, status="UNKNOWN", satisfiability=None,
                      odd_cover_383_verified=False, fixed_21_branch_nonextendible=False,
                      final_report_error=repr(error)[:1000])
    final = resource_summary()
    complete = report_written and report["complete"] and final["within_budget"]
    footer = {
        "complete": complete, "report_complete": report["complete"] if report_written else False,
        "attempt_finished": final["all_children_reaped"], "within_budget": final["within_budget"],
        "resource_accounting_complete": final["resource_accounting_complete"],
        "status": report["status"] if complete else "UNKNOWN", "exit_code": 0 if complete else 2,
        "source_sha256": source_hash, "config_sha256": config_hash, "claim_sha256": claim_hash,
        "result_sha256": result_hash, "solver_invocations": report["solver_invocations"],
        "drat_invocations": report["drat_invocations"], "resource_after_report_and_hash": final,
        "internal_wall_seconds_after_report_and_hash": elapsed(),
        "measurement_scope": "Absolute parent CPU plus all wait4/reaped-child CPU includes startup, bindings, solver, conditional checker or SAT validation, ps samples, artifact hashes, report write and hash; excludes this footer serialization/printing. RSS is parent peak plus maximum sequential-native peak plus maximum sampler peak, a conservative observed bound. Live CPU and RSS/proof stops are conservative/sampled guards, not external terminal CPU/RSS observations. Root records actual exit and exact tool wall independently, and writes at most the reserved 128000-byte execution record.",
    }
    if not report_written:
        footer["final_report_error"] = report.get("final_report_error")
    print(json.dumps(footer, sort_keys=True, allow_nan=False), flush=True)
    return 0 if complete else 2


if __name__ == "__main__":
    raise SystemExit(main())
