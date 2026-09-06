"""One prepared class-1 solve, preceded by independent original-row CNF replay.

The fixed input geometry was independently certified. This driver imports no
research or encoding module and never regenerates geometry. --run-prepared is
the only entry. Root alone schedules the one actual invocation after review.
"""

from time import monotonic, process_time, sleep

START = monotonic()

from hashlib import sha256
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys


SOURCE = Path(__file__).resolve()
WORK, DATA = SOURCE.parent, SOURCE.parent / "data"
ROOT = SOURCE.parents[3]
PREFIX = "expanded-class1-completion-run"
CONFIG = DATA / (PREFIX + ".config.json")
CLAIM = DATA / (PREFIX + ".started.json")
RESULT = DATA / (PREFIX + ".json")
CNF_REVIEW = DATA / (PREFIX + ".cnf-review.json")
SAT_CANDIDATE = DATA / (PREFIX + ".candidate.json")
MODEL = DATA / (PREFIX + ".model")
PROOF = DATA / (PREFIX + ".drat")
GEOMETRY = DATA / "odd-cover-unselected-expanded-residual.class1.geometry.json"
PRODUCER = WORK / "odd-cover-unselected-expanded-residual.py"
PRODUCER_CLAIM = DATA / "odd-cover-unselected-expanded-residual.started.json"
PRODUCER_RESULT = DATA / "odd-cover-unselected-expanded-residual.json"
PRODUCER_EXECUTION = DATA / "odd-cover-unselected-expanded-residual.execution.json"
REVIEW_SOURCE = DATA / "odd-cover-unselected-expanded-residual-result-review.py"
REVIEW_CLAIM = DATA / "odd-cover-unselected-expanded-residual-result-review.started.json"
REVIEW_RESULT = DATA / "odd-cover-unselected-expanded-residual-result-review.json"
REVIEW_EXECUTION = DATA / "odd-cover-unselected-expanded-residual-result-review.execution.json"
ENCODER = WORK / "expanded-class1-completion.py"
ENCODER_CLAIM = DATA / "expanded-class1-completion.started.json"
ENCODER_RESULT = DATA / "expanded-class1-completion.json"
ENCODER_EXECUTION = DATA / "expanded-class1-completion.execution.json"
CNF = DATA / "expanded-class1-completion.cnf"
INPUTS = {
    GEOMETRY: "4ae9016b40805e9d5d5d1cb28d233c47ef4eb9bc654662bca6ec50a3da34dcf7",
    PRODUCER: "1d269e3a53cc0371c4532eca632bfac6ada5bf535bed25cd8e6c7942cdc66b95",
    PRODUCER_CLAIM: "0ccc688f7a3096a0ca2b40c2b42dbb18ef30cb6db63a1c5bfd56cc32ba2b15da",
    PRODUCER_RESULT: "1c9dcfed2c9f93746bbc3c25067460eec745fca888cf7e5c60950e62ed6f11b3",
    PRODUCER_EXECUTION: "bd73668c8fe26ce0e169e8f357b5e49dbb1703308dd814f0278b74cd9330c6e8",
    REVIEW_SOURCE: "3b9c7749eb18cbbbaa7272b8bebacc3d8eba8b1e99f1b9606ec9e481559eec4e",
    REVIEW_CLAIM: "e7dc82e2bfca6b1fb483b52ea250389413ad7f3b67efd256e84ceec47f474e5a",
    REVIEW_RESULT: "f3831068123d75ca9d92cc853dd943c30f992698ca2fd5e64bb373ca3eb9b2e7",
    REVIEW_EXECUTION: "3da8a59218d6b4a8adab6f4e764926954d170bdf427d6b7e4a98ddc4998057ad",
    ENCODER: "33ebbd2e77d47fb1ca324386d54352fa8d1bd72adcff7d42847b4f5e93255241",
    ENCODER_CLAIM: "4798a2531a371a30d44d133fc9f9b1c02249ce0e286c3fa2410246d15f6fa15e",
    ENCODER_RESULT: "1d04778482c9a0c08d5ea2ee3740d8da93b3fb34664cc9756ed2b7c2c67ea47c",
    ENCODER_EXECUTION: "55f6488f21f09e5e4a5e56ff43801a418b4d0fdd63a7c99efe0ee4d99081e3e1",
    CNF: "a3178ad828ace2507833145725885f63b6fa27bf3098eeeb23855552d77d3f24",
}
CADICAL = Path("/opt/homebrew/Cellar/cadical/3.0.1/bin/cadical")
DRAT_TRIM = Path("/Users/Reiko/.local/bin/drat-trim")
BINARIES = {
    CADICAL: "601c9fa8ba5d09fd81bb00c89b3e54832f138bccc3422bd8652e8cda4d74d1fa",
    DRAT_TRIM: "f58f63b0f76945d4c4c9ff6e87afaf870f579e67c0f7cca589492df8fc7ebd47",
}
REPRESENTATIVE = [32, 39, 34, 38, 36, 37, 35]
POLICY = {
    "maximum_solver_invocations": 1, "maximum_drat_invocations": 1,
    "automatic_retry": False, "initial_probe": False, "solver_threads": 1,
    "combined_cpu_budget_seconds": 5.0, "combined_cpu_stop_seconds": 4.45,
    "supervisor_cpu_stop_seconds": 0.5, "supervisor_cpu_soft_seconds": 1,
    "supervisor_cpu_hard_seconds": 2, "native_cpu_hard_seconds_each": 2,
    "combined_rss_budget_bytes": 200_000_000, "combined_rss_stop_bytes": 180_000_000,
    "wall_budget_seconds": 6.0, "wall_stop_seconds": 4.5,
    "native_wall_stop_seconds_each": 1.75, "native_term_wait_seconds": 0.12,
    "kill_reap_wait_seconds": 0.25, "sampler_timeout_seconds": 0.15,
    "sampling_interval_seconds": 0.1, "proof_sampled_stop_bytes": 10_000_000,
    "final_internal_wall_accept_seconds": 5.7,
}
CHILDREN = []
STOP = {"reason": None}


class BudgetStop(Exception):
    pass


def require(condition, message):
    if not condition:
        raise ValueError(message)


def peak(who=resource.RUSAGE_SELF):
    return int(resource.getrusage(who).ru_maxrss * (1 if sys.platform == "darwin" else 1024))


def child_cpu():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def elapsed():
    return monotonic() - START


def stop_requested(number, _frame):
    # Never interrupt wait4 between reaping a child and recording its rusage.
    if STOP["reason"] is None:
        STOP["reason"] = "Supervisor signal " + str(number)


def rss_upper():
    native = max((child["peak_rss_bytes"] or 0 for child in CHILDREN if child["kind"] != "sampler"), default=0)
    sampler = max((child["peak_rss_bytes"] or 0 for child in CHILDREN if child["kind"] == "sampler"), default=0)
    return peak() + native + sampler


def guard():
    if STOP["reason"]:
        raise BudgetStop(STOP["reason"])
    if process_time() >= POLICY["supervisor_cpu_stop_seconds"]:
        raise BudgetStop("Absolute supervisor CPU reserve guard")
    # Frozen CaDiCaL, DRAT-trim and ps execute one thread each. An unreaped
    # child's elapsed wall time bounds its CPU, conservatively including idle.
    live_cpu_upper = sum(monotonic() - child["started"] for child in CHILDREN
                         if not child["reaped"] and not child["lost_wait_status"])
    if process_time() + child_cpu() + live_cpu_upper >= POLICY["combined_cpu_stop_seconds"]:
        raise BudgetStop("Combined CPU reserve guard")
    if elapsed() >= POLICY["wall_stop_seconds"]:
        raise BudgetStop("Shared outer wall reserve guard")
    if rss_upper() >= POLICY["combined_rss_stop_bytes"]:
        raise BudgetStop("Combined observed RSS reserve guard")


def digest(path, guarded=True):
    result = sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(262144):
            result.update(chunk)
            if guarded:
                guard()
    return result.hexdigest()


def load(path):
    require(path.stat().st_size < 10_000_000, "Bounded JSON input: " + path.name)
    value = json.loads(path.read_text())
    require(type(value) is dict, "JSON object: " + path.name)
    guard()
    return value


def save_new(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, separators=(",", ":"), sort_keys=True, allow_nan=False)
        stream.write("\n")


def stage_path(name, suffix):
    return DATA / (PREFIX + "." + name + suffix)


def outputs():
    return [CLAIM, RESULT, CNF_REVIEW, SAT_CANDIDATE, MODEL, PROOF,
            *[stage_path(name, suffix) for name in ("solver", "drat")
              for suffix in (".started.json", ".json", ".log")]]


def commands():
    return {"solver": [str(CADICAL), "-t", "2", "-w", str(MODEL), str(CNF), str(PROOF)],
            "drat": [str(DRAT_TRIM), str(CNF), str(PROOF), "-t", "2"]}


def verify_pins(source_hash, config_hash):
    for path, expected in {**INPUTS, **BINARIES}.items():
        require(digest(path) == expected, "Frozen file hash: " + path.name)
    require(digest(SOURCE) == source_hash and digest(CONFIG) == config_hash, "Frozen driver and configuration")
    config = load(CONFIG)
    require(config["prepared"] is True and config["source_sha256"] == source_hash
            and config["input_sha256"] == {str(path): value for path, value in INPUTS.items()}
            and config["binary_sha256"] == {str(path): value for path, value in BINARIES.items()}
            and config["policy"] == POLICY and config["commands"] == commands()
            and config["reserved_outputs"] == [str(path) for path in outputs()],
            "Prepared command, input, output and budget contract")


def execution_ok(execution_path, source, claim, result):
    record = load(execution_path)
    require(record["invocations"] == 1 and record["exit_code"] == 0
            and record["source_mutated_after_run"] is False, "Actual unique normal prerequisite execution")
    for label, path in (("source", source), ("claim", claim), ("result", result)):
        require((ROOT / record[label + "_path"]).resolve() == path
                and record[label + "_sha256"] == INPUTS[path], "Actual prerequisite path and hash")
    footer = record["stdout_json"]
    require(footer["complete"] is True and footer["within_budget"] is True and footer["exit_code"] == 0
            and footer["result_sha256"] == INPUTS[result], "Accepted prerequisite postwrite footer")
    require(0 <= footer["total_process_cpu_seconds_after_report_write_and_hash"] < 1
            and 0 <= footer["peak_rss_bytes_after_report_write_and_hash"] < 150_000_000,
            "Prerequisite postwrite resource budget")
    if "stdout_raw" in record:
        require(json.loads(record["stdout_raw"]) == footer, "Actual raw footer transcription")
    return footer


def verify_provenance():
    execution_ok(PRODUCER_EXECUTION, PRODUCER, PRODUCER_CLAIM, PRODUCER_RESULT)
    review_footer = execution_ok(REVIEW_EXECUTION, REVIEW_SOURCE, REVIEW_CLAIM, REVIEW_RESULT)
    encoding_footer = execution_ok(ENCODER_EXECUTION, ENCODER, ENCODER_CLAIM, ENCODER_RESULT)
    review, initial = load(REVIEW_RESULT), load(REVIEW_CLAIM)
    require(all(review[key] is True for key in ("complete", "audit_complete", "input_binding_complete",
                "input_binding_unchanged_at_end", "execution_chain_verified")), "Complete independent original geometry")
    require(review["verdict"] == review_footer["verdict"] == "PASS" and review_footer["audit_complete"] is True
            and review["source_sha256"] == initial["source_sha256"] == INPUTS[REVIEW_SOURCE]
            and review["claim_sha256"] == INPUTS[REVIEW_CLAIM], "Independent geometry PASS bindings")
    require(review["input_sha256"] == initial["input_sha256"], "Independent geometry claim input map")
    for path in (GEOMETRY, PRODUCER, PRODUCER_CLAIM, PRODUCER_RESULT, PRODUCER_EXECUTION):
        require(review["input_sha256"][str(path)] == INPUTS[path], "Independent geometry input binding")
    classes = review["classes"]
    require([item["class_index"] for item in classes] == [1, 2]
            and all(item["geometry_audit_complete"] is True and item["verdict"] == "PASS" for item in classes),
            "Both complete independently checked models")
    first = classes[0]
    require(first["geometry_sha256"] == INPUTS[GEOMETRY] and first["representative_variants_6bit"] == REPRESENTATIVE
            and first["extendibility"] is None and first["fixed_seed_infeasibility_certified"] is False
            and first["verified_allowed_variable_count"] == 1821 and first["verified_residual_row_count"] == 1848
            and first["verified_raw_candidate_count"] == 7680, "Certified class-1 identity and complete model")
    encoding, initial = load(ENCODER_RESULT), load(ENCODER_CLAIM)
    require(all(encoding[key] is True for key in ("complete", "input_binding_complete", "input_binding_unchanged_at_end",
                "geometry_review_accepted", "original_incidence_transpose_complete", "cnf_written", "cnf_readback_complete")),
            "Complete actual encoding")
    require(encoding["source_sha256"] == initial["source_sha256"] == INPUTS[ENCODER]
            and encoding["claim_sha256"] == INPUTS[ENCODER_CLAIM]
            and encoding["cnf_sha256"] == encoding_footer["cnf_sha256"] == INPUTS[CNF],
            "Actual encoding source, claim and CNF")
    expected_inputs = {str(path): value for path, value in INPUTS.items()
                       if path not in (ENCODER, ENCODER_CLAIM, ENCODER_RESULT, ENCODER_EXECUTION, CNF)}
    require(encoding["input_sha256"] == initial["input_sha256"] == expected_inputs, "Nine encoding prerequisite pins")
    require(encoding["variable_count"] == encoding_footer["variable_count"] == 1821
            and encoding["residual_row_count"] == encoding["alo_clause_count"] == 1848
            and encoding["pairwise_amo_clause_count"] == 41139
            and encoding["total_clause_count"] == encoding["readback_clause_count"] == encoding_footer["total_clause_count"] == 42987
            and encoding["cnf_bytes"] == CNF.stat().st_size == 630568, "Actual encoding counts and bytes")
    require(encoding_footer["report_complete"] is True and encoding["auxiliary_variables"] == 0
            and encoding["additional_assumptions"] == [] and encoding["symmetry_restriction_applied"] is False
            and encoding["extendibility"] is None, "Encoding has only original cover conditions")


def independent_cnf_review(source_hash, config_hash, claim_hash):
    geometry = load(GEOMETRY)
    require(geometry["class_index"] == 1 and geometry["representative_variants_6bit"] == REPRESENTATIVE
            and geometry["model_complete"] is True and geometry["source_sha256"] == INPUTS[PRODUCER],
            "Original certified geometry identity")
    rows, variables, seed_bases = geometry["rows"], geometry["variables"], geometry["fixed_119_bases"]
    del geometry
    require(len(rows) == 1848 and len(variables) == 1821 and len(seed_bases) == 119, "Original model dimensions")
    require([item["variable"] for item in variables] == list(range(1, 1822)), "Original variable numbering")
    line_ids = [row["residual_line_id"] for row in rows]
    require(line_ids == sorted(set(line_ids)), "Original residual row ordering")
    clauses, amo = 0, 0
    with CNF.open("rb") as stream:
        expected_header = (
            "c direct class-1 original-row exact cover; no auxiliary variables or assumptions\n"
            "c geometry_sha256 " + INPUTS[GEOMETRY] + "\n"
            "c encoder_sha256 " + INPUTS[ENCODER] + "\n"
            "p cnf 1821 42987\n").encode("ascii")
        require(stream.read(len(expected_header)) == expected_header, "Actual complete DIMACS header bytes")
        for row in rows:
            members = row["variables"]
            require(members and members == sorted(set(members))
                    and all(type(value) is int and 1 <= value <= 1821 for value in members), "Original row members")
            require(stream.readline() == ("c original_line_id " + str(row["residual_line_id"]) + "\n").encode("ascii"),
                    "Actual original-row comment bytes")
            require(stream.readline() == (" ".join(str(value) for value in members) + " 0\n").encode("ascii"),
                    "Actual original-row ALO bytes")
            clauses += 1
            # Independent direct suffix traversal, with no encoder import.
            for position, first in enumerate(members):
                for second in members[position + 1:]:
                    require(stream.readline() == ("-" + str(first) + " -" + str(second) + " 0\n").encode("ascii"),
                            "Actual original-row pairwise AMO bytes")
                    clauses += 1
                    amo += 1
            guard()
        require(stream.read(1) == b"" and stream.tell() == 630568 and clauses == 42987 and amo == 41139,
                "Every original CNF byte and clause checked, with exact end of file")
    require(digest(CNF) == INPUTS[CNF], "Actual independently reviewed CNF hash")
    report = {"verdict": "PASS", "complete": True, "source_sha256": source_hash, "config_sha256": config_hash,
              "run_claim_sha256": claim_hash, "geometry_sha256": INPUTS[GEOMETRY], "cnf_sha256": INPUTS[CNF],
              "variable_count": 1821, "original_rows_checked": 1848, "alo_checked": 1848,
              "pairwise_amo_checked": 41139, "total_clauses_checked": clauses, "actual_bytes_checked": 630568,
              "encoder_imported": False, "geometry_regenerated": False, "solver_invocations_so_far": 0}
    save_new(CNF_REVIEW, report)
    return rows, variables, seed_bases, digest(CNF_REVIEW)


def child_limits(native=True):
    resource.setrlimit(resource.RLIMIT_CPU, (2, 2) if native else (1, 1))
    for number in (signal.SIGPROF, signal.SIGALRM, signal.SIGXCPU):
        signal.signal(number, signal.SIG_DFL)


def spawn(command, kind, stdout, stderr):
    environment = dict(os.environ)
    environment.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")
    started = monotonic()
    process = subprocess.Popen(command, stdout=stdout, stderr=stderr, start_new_session=True,
                               env=environment, preexec_fn=lambda: child_limits(kind != "sampler"))
    child = {"process": process, "kind": kind, "pid": process.pid, "started": started,
             "return_code": None, "reaped": False, "lost_wait_status": False,
             "cpu_seconds": None, "peak_rss_bytes": None, "cleanup_signals": []}
    CHILDREN.append(child)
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
        # Signal handlers only set flags, so this transaction completes before
        # a subsequent explicit guard may stop the supervisor.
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
    # No ordinary guard is allowed between TERM, KILL and the bounded waits.
    if graceful:
        signal_group(child, signal.SIGTERM)
        if reap_until(child, monotonic() + POLICY["native_term_wait_seconds"]):
            return True
    signal_group(child, signal.SIGKILL)
    return reap_until(child, monotonic() + POLICY["kill_reap_wait_seconds"])


def child_record(child):
    return {key: value for key, value in child.items() if key != "process"}


def sample_rss(native):
    sampler = None
    try:
        sampler = spawn(["/bin/ps", "-o", "rss=", "-p", str(native["pid"])],
                        "sampler", subprocess.PIPE, subprocess.PIPE)
        deadline = monotonic() + POLICY["sampler_timeout_seconds"]
        while not observe(sampler):
            guard()
            if monotonic() >= deadline:
                raise BudgetStop("RSS sampler timeout")
            sleep(0.005)
        process = sampler["process"]
        output, error = process.stdout.read(1024), process.stderr.read(1024)
        fields = output.split()
        if not fields and sampler["return_code"] in (0, 1) and observe(native):
            return None
        require(sampler["return_code"] == 0 and len(fields) == 1 and fields[0].isdigit(),
                "RSS sample unavailable: " + error.decode("utf-8", errors="replace"))
        sampler_peak = max((child["peak_rss_bytes"] or 0 for child in CHILDREN if child["kind"] == "sampler"), default=0)
        combined = peak() + int(fields[0]) * 1024 + sampler_peak
        require(combined < POLICY["combined_rss_stop_bytes"], "Sampled combined RSS guard")
        return combined
    finally:
        if sampler is not None:
            cleanup(sampler, graceful=False)
            sampler["process"].stdout.close()
            sampler["process"].stderr.close()


def run_stage(name, source_hash, config_hash):
    state = {"stage": name, "command": commands()[name], "attempts": 1, "native_invocations": 0,
             "source_sha256": source_hash, "config_sha256": config_hash, "stop_reason": None,
             "reaped": False, "return_code": None, "largest_sampled_proof_bytes": 0,
             "sampled_combined_peak_rss_bytes": 0}
    child = None
    try:
        guard()
        with stage_path(name, ".log").open("xb") as log:
            child = spawn(state["command"], name, log, subprocess.STDOUT)
            state.update(native_invocations=1, native_pid=child["pid"])
            save_new(stage_path(name, ".started.json"), state)
            next_sample = 0.0
            while not observe(child):
                guard()
                if monotonic() - child["started"] >= POLICY["native_wall_stop_seconds_each"]:
                    raise BudgetStop("Native wall reserve guard")
                if PROOF.exists():
                    size = PROOF.stat().st_size
                    state["largest_sampled_proof_bytes"] = max(state["largest_sampled_proof_bytes"], size)
                    if size >= POLICY["proof_sampled_stop_bytes"]:
                        raise BudgetStop("Sampled proof size guard")
                if monotonic() >= next_sample:
                    sampled = sample_rss(child)
                    if sampled is not None:
                        state["sampled_combined_peak_rss_bytes"] = max(state["sampled_combined_peak_rss_bytes"], sampled)
                    next_sample = monotonic() + POLICY["sampling_interval_seconds"]
                sleep(0.01)
    except BaseException as error:
        state.update(stop_reason=repr(error))
    finally:
        if child is not None:
            cleanup(child)
            state.update(reaped=child["reaped"], return_code=child["return_code"],
                         native_cpu_seconds=child["cpu_seconds"], native_peak_rss_bytes=child["peak_rss_bytes"],
                         native_wait4_record=child_record(child))
        state["wall_seconds_at_stage_report"] = elapsed()
        state["proof_bytes_at_stage_report"] = PROOF.stat().st_size if PROOF.exists() else None
        save_new(stage_path(name, ".json"), state)
    return state


def normal_stage(state, code):
    return (state["native_invocations"] == 1 and state["reaped"] is True and state["return_code"] == code
            and state["stop_reason"] is None and state["native_cpu_seconds"] is not None
            and 0 <= state["native_cpu_seconds"] <= 2)


def validate_sat(rows, variables, seed_bases, source_hash, config_hash, claim_hash):
    require(MODEL.exists() and MODEL.stat().st_size < 1_000_000, "Complete bounded native SAT model")
    model_hash = digest(MODEL)
    assignment, status_seen = {}, False
    for line in MODEL.read_text().splitlines():
        words = line.split()
        if not words or words[0] == "c":
            continue
        if words[0] == "s":
            require(words == ["s", "SATISFIABLE"] and not status_seen, "Exact native SAT status")
            status_seen = True
        else:
            require(words[0] == "v", "Native assignment record")
            for word in words[1:]:
                literal = int(word)
                if literal:
                    variable = abs(literal)
                    require(1 <= variable <= 1821 and (variable not in assignment or assignment[variable] == (literal > 0)),
                            "Consistent original SAT variable")
                    assignment[variable] = literal > 0
    require(status_seen and set(assignment) == set(range(1, 1822)), "All 1821 variable assignments retained")
    selected = [record for record in variables if assignment[record["variable"]]]
    require(len(selected) == 264, "Exactly 264 new original blocks")
    for row in rows:
        require(sum(assignment[variable] for variable in row["variables"]) == 1, "Every original residual row covered once")
    checked = 0
    with CNF.open() as stream:
        for line in stream:
            if line.startswith(("c ", "p ")):
                continue
            literals = [int(word) for word in line.split()]
            require(literals and literals[-1] == 0 and 0 not in literals[:-1]
                    and all(1 <= abs(value) <= 1821 for value in literals[:-1])
                    and any(assignment[abs(value)] == (value > 0) for value in literals[:-1]), "Original CNF clause satisfied")
            checked += 1
            if checked % 256 == 0:
                guard()
    require(checked == 42987 and digest(MODEL) == model_hash, "All actual clauses and unchanged native assignment")
    candidate = {"source_sha256": source_hash, "config_sha256": config_hash, "run_claim_sha256": claim_hash,
                 "geometry_sha256": INPUTS[GEOMETRY], "cnf_sha256": INPUTS[CNF], "native_model_sha256": model_hash,
                 "assignment": [variable if assignment[variable] else -variable for variable in range(1, 1822)],
                 "selected_variables": [record["variable"] for record in selected], "new_original_blocks": selected,
                 "fixed_119_bases": seed_bases, "original_rows_verified": 1848, "original_cnf_clauses_verified": checked,
                 "new_block_count": 264, "total_block_count": 383, "complete_381_block_design_claimed": False}
    save_new(SAT_CANDIDATE, candidate)
    return digest(SAT_CANDIDATE)


def verified_drat_line():
    at_line_start = True
    with stage_path("drat", ".log").open("rb") as stream:
        while line := stream.readline(8192):
            if (at_line_start and line.rstrip(b"\r\n \t") == b"s VERIFIED"
                    and (line.endswith(b"\n") or len(line) < 8192)):
                return True
            at_line_start = line.endswith(b"\n")
            guard()
    return False


def main():
    require(sys.argv[1:] == ["--run-prepared"], "Only the prepared single-run entry is available")
    require(sys.flags.optimize == 0, "Assertions remain enabled for the frozen native workflow")
    require(not any(path.exists() for path in outputs()), "Preserve every output from the unique attempted run")
    source_hash, config_hash = digest(SOURCE, False), digest(CONFIG, False)
    report = {"source_sha256": source_hash, "config_sha256": config_hash,
              "input_sha256": {str(path): value for path, value in INPUTS.items()}, "policy": POLICY,
              "complete": False, "attempt_finished": False, "status": "UNKNOWN: attempt starting",
              "fixed_seed_completion_verified": False, "fixed_seed_nonextendible": False,
              "class_index": 1, "representative_variants_6bit": REPRESENTATIVE,
              "scope": "Only the certified class-1 fixed seed; no restriction on completion symmetry",
              "complete_381_block_design_claimed": False, "global_nonexistence_claimed": False,
              "solver_invocations": 0, "drat_invocations": 0,
              "solver_stage_attempts": 0, "drat_stage_attempts": 0, "independent_cnf_review_complete": False}
    save_new(CLAIM, report)
    claim_hash = digest(CLAIM, False)
    report["claim_sha256"] = claim_hash
    # The parent's hard limit must stay at least 2 so native children can
    # legally inherit and set (2,2). The parent has its own earlier soft guards.
    resource.setrlimit(resource.RLIMIT_CPU, (1, 2))
    for number in (signal.SIGPROF, signal.SIGALRM, signal.SIGXCPU):
        signal.signal(number, stop_requested)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, POLICY["supervisor_cpu_stop_seconds"] - process_time()))
    signal.setitimer(signal.ITIMER_REAL, max(0.001, POLICY["wall_stop_seconds"] - elapsed()))
    try:
        guard()
        verify_pins(source_hash, config_hash)
        verify_provenance()
        rows, variables, seed_bases, cnf_review_hash = independent_cnf_review(source_hash, config_hash, claim_hash)
        report.update(independent_cnf_review_complete=True, independent_cnf_review_sha256=cnf_review_hash)
        guard()
        report["solver_stage_attempts"] = 1
        solver = run_stage("solver", source_hash, config_hash)
        report.update(solver=solver, solver_invocations=solver["native_invocations"])
        guard()
        require(not PROOF.exists() or PROOF.stat().st_size < POLICY["proof_sampled_stop_bytes"],
                "Final solver proof size, including an immediately completed SAT stage")
        if normal_stage(solver, 10):
            report["candidate_sha256"] = validate_sat(rows, variables, seed_bases, source_hash, config_hash, claim_hash)
            report.update(fixed_seed_completion_verified=True, complete=True,
                          status="SAT verified on all 1848 original rows and all 42987 actual clauses")
        elif normal_stage(solver, 20):
            require(PROOF.exists() and 0 < PROOF.stat().st_size < POLICY["proof_sampled_stop_bytes"],
                    "Only a normal UNSAT with a bounded existing proof permits the one DRAT check")
            verify_pins(source_hash, config_hash)
            proof_hash = digest(PROOF)
            report["proof_sha256_before_check"] = proof_hash
            report["drat_stage_attempts"] = 1
            checker = run_stage("drat", source_hash, config_hash)
            report.update(drat=checker, drat_invocations=checker["native_invocations"])
            guard()
            require(normal_stage(checker, 0) and verified_drat_line(), "Independent normal DRAT exit 0 and exact s VERIFIED")
            require(0 < PROOF.stat().st_size < POLICY["proof_sampled_stop_bytes"] and digest(PROOF) == proof_hash,
                    "Unchanged bounded proof after independent verification")
            report.update(fixed_seed_nonextendible=True, complete=True,
                          status="UNSAT independently verified for the certified class-1 fixed seed")
        else:
            report["status"] = "UNKNOWN: no accepted normal SAT or UNSAT result"
        verify_pins(source_hash, config_hash)
        require(digest(CLAIM) == claim_hash and digest(CNF_REVIEW) == cnf_review_hash, "Run and independent CNF claims unchanged")
        guard()
    except BaseException as error:
        report.update(complete=False, fixed_seed_completion_verified=False, fixed_seed_nonextendible=False,
                      status="UNKNOWN: incomplete bounded attempt", exception=repr(error))
    finally:
        for child in CHILDREN:
            if not child["reaped"] and not child["lost_wait_status"]:
                cleanup(child, graceful=False)
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.setitimer(signal.ITIMER_REAL, 0)
    all_reaped = all(child["reaped"] and not child["lost_wait_status"] for child in CHILDREN)
    accounted_cpu = sum(child["cpu_seconds"] or 0 for child in CHILDREN)
    # Per-child timeval rounding can differ from the rounded accumulated
    # RUSAGE_CHILDREN value. Never accept a missing child; use the larger CPU
    # observation for the budget and allow only a per-child rounding bound.
    cpu_rounding_tolerance = 0.000002 * len(CHILDREN) + 0.000001
    cpu_accounting_difference = abs(accounted_cpu - child_cpu())
    accounting = all_reaped and cpu_accounting_difference <= cpu_rounding_tolerance
    observed_child_cpu_upper = max(accounted_cpu, child_cpu())
    native_limits = all(child["cpu_seconds"] is not None and child["cpu_seconds"] <= 2
                        for child in CHILDREN if child["kind"] != "sampler")
    proof_size_ok = not PROOF.exists() or PROOF.stat().st_size < POLICY["proof_sampled_stop_bytes"]
    report.update(attempt_finished=all_reaped, resource_accounting_complete=accounting,
                  solver_invocations=sum(child["kind"] == "solver" for child in CHILDREN),
                  drat_invocations=sum(child["kind"] == "drat" for child in CHILDREN),
                  proof_final_size_within_limit=proof_size_ok,
                  native_cpu_limits_observed=native_limits, child_observations=[child_record(child) for child in CHILDREN],
                  observed_parent_cpu_seconds=process_time(), observed_reaped_child_cpu_seconds=child_cpu(),
                  summed_wait4_child_cpu_seconds=accounted_cpu, child_cpu_budget_value=observed_child_cpu_upper,
                  child_cpu_rounding_difference_seconds=cpu_accounting_difference,
                  child_cpu_rounding_tolerance_seconds=cpu_rounding_tolerance,
                  combined_rss_peak_upper_bound_bytes=rss_upper(), internal_wall_seconds_before_report=elapsed())
    before_budget = (accounting and native_limits and proof_size_ok and process_time() + observed_child_cpu_upper < 5
                     and rss_upper() < 200_000_000 and elapsed() < POLICY["final_internal_wall_accept_seconds"])
    if not before_budget:
        report.update(complete=False, fixed_seed_completion_verified=False, fixed_seed_nonextendible=False,
                      status="UNKNOWN: incomplete accounting or resource budget")
    report["budget_observation_passed_before_report"] = before_budget
    report["artifact"] = {}
    for path in outputs():
        if path.exists() and path != RESULT:
            record = {"bytes": path.stat().st_size}
            # Oversized or stopped-attempt evidence is retained without an
            # unbounded final hash pass. Mathematical successes hash all files.
            if report["complete"] or record["bytes"] <= 1_000_000:
                record["sha256"] = digest(path, False)
            else:
                record["sha256"] = None
                record["hash_omitted_for_bounded_unknown_attempt"] = True
            report["artifact"][str(path)] = record
    if (report["complete"] and report["fixed_seed_nonextendible"]
            and report["artifact"][str(PROOF)]["sha256"] != report["proof_sha256_before_check"]):
        report.update(complete=False, fixed_seed_completion_verified=False, fixed_seed_nonextendible=False,
                      status="UNKNOWN: final proof artifact differs from the independently checked proof")
    save_new(RESULT, report)
    result_hash = digest(RESULT, False)
    cpu, rss, wall = process_time() + observed_child_cpu_upper, rss_upper(), elapsed()
    final_budget = accounting and native_limits and proof_size_ok and cpu < 5 and rss < 200_000_000 and wall < POLICY["final_internal_wall_accept_seconds"]
    complete = report["complete"] and final_budget
    print(json.dumps({"complete": complete, "report_complete": report["complete"], "within_budget": final_budget,
                      "status": report["status"], "exit_code": 0 if complete else 2, "result_sha256": result_hash,
                      "resource_accounting_complete": accounting,
                      "combined_cpu_seconds_after_report_and_hash": cpu if accounting else None,
                      "observed_parent_plus_reaped_child_cpu_seconds": cpu,
                      "combined_peak_rss_upper_bound_bytes_after_report_and_hash": rss if accounting else None,
                      "internal_wall_seconds_after_report_and_hash": wall,
                      "root_actual_tool_wall_must_be_below_seconds": 6,
                      "measurement_scope": "CPU includes interpreter startup, imports, all children including ps, CNF replay, validation, final artifact hashes and report/hash; excludes footer serialization/printing. Internal wall starts before remaining stdlib imports; Root must also require actual whole-tool wall below 6 seconds."},
                     sort_keys=True), flush=True)
    return 0 if complete else 2


if __name__ == "__main__":
    raise SystemExit(main())
