"""Read-only audit of one completed native run; no imports of its modules."""

from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import resource
import signal
import sys
from time import process_time


DATA = Path(__file__).resolve().parent
WORK = DATA.parent
NAME = "odd-cover-unselected-completion"
OUTPUT = DATA / (NAME + "-run-review.json")
SCOPE = "Completion of only the frozen 119-block partial odd cover; no imposed symmetry"
PINS = {
    WORK / "odd_cover_unselected_completion_run.py": "a15374db5582124cc0aed31f0f0adcdb37cc1d344b229662d714a31ee1b8acb0",
    WORK / "odd_cover_section_run.py": "026048f7a8f037657b97ffb9f4dd7e6c6272832f9b1ffe97eda442e8ddab9065",
    DATA / (NAME + ".run-config.json"): "f1999963f00498ecb458e60b51a390e5f4020ba6d0a8ce212196fbf188676d58",
    Path("/opt/homebrew/Cellar/cadical/3.0.1/bin/cadical"): "601c9fa8ba5d09fd81bb00c89b3e54832f138bccc3422bd8652e8cda4d74d1fa",
    Path("/Users/Reiko/.local/bin/drat-trim"): "f58f63b0f76945d4c4c9ff6e87afaf870f579e67c0f7cca589492df8fc7ebd47",
}


def require(condition, description):
    if not condition:
        raise ValueError(description)


def read(path):
    return json.loads(path.read_text())


def artifact(path):
    digest, size = sha256(), 0
    with path.open("rb") as source:
        while chunk := source.read(1 << 20):
            size += len(chunk)
            digest.update(chunk)
    return {"path": str(path), "bytes": size, "sha256": digest.hexdigest()}


def rss():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)


class BudgetStop(Exception):
    pass


def main():
    require(not OUTPUT.exists(), "Preserve the previous one-attempt audit")
    started = process_time()
    report = {"verdict": "INCOMPLETE", "audit_complete": False,
              "created_utc": datetime.now(timezone.utc).isoformat(),
              "reviewer_source_sha256": artifact(Path(__file__))["sha256"],
              "maximum_attempts": 1, "cpu_budget_seconds": 1, "memory_budget_bytes": 100_000_000,
              "native_processes_launched": 0, "proof_checker_reexecuted": False,
              "process_query_performed_by_reviewer": False, "scope": SCOPE}

    def budget(*args):
        if args or process_time() - started >= 0.70 or rss() >= 85_000_000:
            raise BudgetStop("independent read-only audit budget")

    # Exclusive output creation is the persistent one-attempt guard. No native
    # run claim or native artifact is opened for writing.
    with OUTPUT.open("x") as destination:
        resource.setrlimit(resource.RLIMIT_CPU, (1, 2))
        old_handler = signal.signal(signal.SIGPROF, budget)
        signal.setitimer(signal.ITIMER_PROF, 0.70)
        try:
            checked = {}

            def check_record(record):
                path = Path(record["path"])
                actual = artifact(path)
                require(actual == record, "artifact mismatch: " + str(path))
                checked[str(path)] = actual
                return actual

            for path, expected in PINS.items():
                actual = artifact(path)
                require(actual["sha256"] == expected, "static pin: " + str(path))
                checked[str(path)] = actual
            config_path = DATA / (NAME + ".run-config.json")
            result_path = DATA / (NAME + ".run-result.json")
            claim_path = DATA / (NAME + ".run-started.json")
            config, result, claim = read(config_path), read(result_path), read(claim_path)
            require(set(config["binding"]) == {"sources", "inputs", "binaries"}, "binding categories")
            expected_sources = {WORK / name for name in (
                "affine_cover_basis_search.py", "affine_cover_cli_probe.py", "affine_cover_search.py",
                "affine_search.py", "finite_geometry.py", "global_cover.py", "odd-cover-section.py",
                "odd_cover_section_run.py", "odd_cover_unselected_completion.py", "odd_cover_unselected_completion_run.py")}
            expected_inputs = {DATA / (NAME + suffix) for suffix in (".cnf", ".geometry.json", ".encoding.json", ".review.json")}
            expected_inputs |= {DATA / "odd-cover-unselected-coupling.json", DATA / "odd-cover-unselected-residual.json", WORK / "odd-cover-unselected-residual.py"}
            expected_binaries = {path for path in PINS if path.name in ("cadical", "drat-trim")}
            for category, expected in (("sources", expected_sources), ("inputs", expected_inputs), ("binaries", expected_binaries)):
                records = config["binding"][category]
                require(set(records) == {str(path) for path in expected}, "complete binding: " + category)
                for path, record in records.items():
                    require(record["path"] == path, "binding key/path")
                    check_record(record)
            require(claim["config"] == result["config"], "claim/result config binding")
            check_record(result["config"])
            require(claim["scope"] == result["scope"] == config["scope"] == SCOPE, "fixed-seed scope")
            require(config["prepare_invokes_solver"] is False, "prepare native boundary")
            policy = config["policy"]
            for key in ("automatic_retry", "initial_solver_probe", "symmetry_constraints", "complete_381_block_design_claimed"):
                require(policy[key] is False, "policy flag: " + key)
            for key in ("maximum_solver_invocations", "maximum_checker_invocations", "solver_threads"):
                require(policy[key] == 1, "one native call policy")
            require(policy["native_solver_wall_seconds"] == policy["native_checker_limit_seconds"] == 10, "native limits")
            require((policy["outer_seconds_per_stage"], policy["watchdog_stop_seconds"], policy["supervisor_alarm_seconds"]) == (15, 14, 14.5), "outer limits")
            require((policy["combined_rss_budget_bytes"], policy["combined_rss_sampled_stop_bytes"], policy["proof_sampled_stop_bytes"]) == (400_000_000, 380_000_000, 50_000_000), "sampled resource policy")
            require(policy["sampling_interval_seconds"] == 0.5 and policy["negative_scope"] == "Only this frozen119-block seed cannot be completed", "sampling and negative scope")
            expected_outputs = [claim_path, result_path]
            sat_paths = [DATA / (NAME + suffix) for suffix in (".candidate.json", ".packing.json", ".validation.json")]
            expected_outputs += sat_paths
            expected_outputs += [DATA / (NAME + "-solve" + suffix) for suffix in (".log", ".heartbeat.json", ".result.json", ".model", ".drat")]
            expected_outputs += [DATA / (NAME + "-check" + suffix) for suffix in (".log", ".heartbeat.json", ".result.json")]
            require(config["reserved_outputs"] == list(map(str, expected_outputs)), "reserved paths")
            require(not any(path.exists() for path in sat_paths), "unexpected positive artifacts")
            expected_existing = {str(path) for path in expected_outputs if path.exists() and path != result_path}
            require(set(result["artifacts"]) == expected_existing, "complete final artifact manifest")
            for path, record in result["artifacts"].items():
                require(path == record["path"], "final artifact key")
                check_record(record)
            budget()

            cnf = DATA / (NAME + ".cnf")
            proof = DATA / (NAME + "-solve.drat")
            model = DATA / (NAME + "-solve.model")
            expected_commands = {
                "solver": ["/opt/homebrew/Cellar/cadical/3.0.1/bin/cadical", "-t", "10", "-w", str(model), str(cnf), str(proof)],
                "checker": ["/Users/Reiko/.local/bin/drat-trim", str(cnf), str(proof), "-t", "10"]}
            require(config["commands"] == expected_commands, "native commands")
            for key in ("solver_stage_attempts", "checker_stage_attempts", "solver_invocations", "checker_invocations"):
                require(claim[key] == 0 and result[key] == 1, "one-attempt transition: " + key)
            require(result["fixed_seed_nonextendible"] is True and claim["fixed_seed_nonextendible"] is False, "certified negative transition")
            for key in ("odd_cover_383_verified", "packing_369_verified", "complete_381_block_design_claimed"):
                require(result[key] is False and claim[key] is False, "no positive mathematical result")
            require("exception" not in result and result["status"] == "UNSAT independently verified:only this fixed119-block seed is nonextendible", "successful scoped outcome")
            for name, suffix, code in (("solver", "solve", 20), ("checker", "check", 0)):
                stage = result[name]
                saved_stage = read(DATA / (NAME + "-" + suffix + ".result.json"))
                heartbeat = read(DATA / (NAME + "-" + suffix + ".heartbeat.json"))
                require(saved_stage == stage and all(stage.get(key) == value for key, value in heartbeat.items()), "stage/heartbeat agreement")
                require(stage["return_code"] == code and stage["stop_reason"] is None and stage["solver_process_reaped"] is True, "normal reaped native exit")
                require(stage["command"] == expected_commands[name], "observed native command")
                require(stage["all_six_adapter_settings_restored"] is True and stage["shared_memory_constants_and_sampler_restored"] is True, "restored shared settings")
                require(stage["proof_limit_triggered"] is False and stage["native_state_retained"] is False, "no stop or retained native state")
                require((stage["solver_time_limit_seconds"], stage["external_stop_seconds"], stage["outer_limit_seconds"]) == (10, 14, 15), "observed time settings")
                require((stage["memory_limit_bytes"], stage["memory_stop_bytes"]) == (400_000_000, 380_000_000), "observed memory settings")
                require(stage["process_group"] == stage["solver_pid"], "native process group")
                log_path = DATA / (NAME + "-" + suffix + ".log")
                require(stage["log_sha256"] == artifact(log_path)["sha256"], "stage log binding")
                require(sum(row["rss_bytes"] for row in stage["process_usage"]) <= stage["peak_combined_rss_bytes"], "sampled RSS accounting")
                require(stage["supervisor_plus_child_peak_upper_bound_bytes"] == stage["supervisor_peak_rss_bytes"] + stage["all_reaped_children_peak_rss_bytes"], "stage high-water sum")
            solver, checker = result["solver"], result["checker"]
            require(solver["supervisor_pid"] == checker["supervisor_pid"] and len({solver["supervisor_pid"], solver["solver_pid"], checker["solver_pid"]}) == 3, "native PID chain")
            time_order = [config["created_utc"], claim["started_utc"], solver["started_utc"], solver["finished_utc"], checker["started_utc"], checker["finished_utc"], result["finished_utc"]]
            require(list(map(datetime.fromisoformat, time_order)) == sorted(map(datetime.fromisoformat, time_order)), "sequential stage chronology")
            require(result["started_utc"] == claim["started_utc"], "run start binding")
            require(model.read_text() == "s UNSATISFIABLE\n", "original native UNSAT result")
            solver_log = (DATA / (NAME + "-solve.log")).read_text()
            checker_log = (DATA / (NAME + "-check.log")).read_text()
            require(re.search(r"^c exit 20$", solver_log, re.M) is not None, "native exit log")
            require(len(re.findall(r"^s VERIFIED[ \t]*$", checker_log, re.M)) == 1, "exact checker VERIFIED status")
            require("1898 variables and 46585 clauses" in checker_log and "read 4223 bytes from proof file" in checker_log, "checker input dimensions")
            current_proof = check_record(result["proof_before_check"])
            require(current_proof == result["artifacts"][str(proof)] and current_proof["bytes"] == solver["final_proof_bytes"] == 4223, "proof before/after/current identity")
            require(0 < current_proof["bytes"] < 50_000_000 and solver["largest_sampled_proof_bytes"] < 50_000_000, "proof final gate")
            review = read(DATA / (NAME + ".review.json"))
            require(review["verdict"] == "PASS" and review["audit_complete"] is True, "independent CNF review PASS")
            for key, path in (("cnf_sha256", cnf), ("geometry_sha256", DATA / (NAME + ".geometry.json")),
                              ("encoding_sha256", DATA / (NAME + ".encoding.json")),
                              ("generator_source_sha256", WORK / "odd_cover_unselected_completion.py"),
                              ("reviewer_source_sha256", DATA / (NAME + ".review.py")),
                              ("claim_sha256", DATA / (NAME + ".review.started.json"))):
                actual = artifact(path)
                require(review[key] == actual["sha256"], "CNF reviewer source/input/claim binding")
                checked[str(path)] = actual
            for record in review["audited_artifacts"].values():
                check_record(record)
            encoding = read(DATA / (NAME + ".encoding.json"))
            require(encoding["source_sha256"] == review["generator_source_sha256"], "encoding source")
            for record in [*encoding["inputs"].values(), *encoding["files"].values()]:
                check_record(record)
            require(encoding["variables"] == 1898 and encoding["clauses"] == 46585 and encoding["symmetry_constraints"] == 0, "encoding dimensions and scope")
            termination_path = DATA / (NAME + ".termination.json")
            termination = read(termination_path)
            expected_pids = {"supervisor": solver["supervisor_pid"], "solver": solver["solver_pid"], "checker": checker["solver_pid"]}
            require(termination["queried_pid"] == expected_pids and termination["exit_code"] == 1 and termination["output"] == "" and termination["matching_process_count"] == 0, "Root process-query transcription")
            require(termination["query_performed_by"] == "Root" and termination["reviewer_repeated_process_query"] is False and termination["solver_or_checker_reexecuted"] is False, "termination observation ownership")
            require(datetime.fromisoformat(termination["observed_utc"]) > datetime.fromisoformat(result["finished_utc"]), "post-run observation chronology")
            checked[str(termination_path)] = artifact(termination_path)
            checked[str(result_path)] = artifact(result_path)
            require(result["supervisor_plus_child_peak_upper_bound_bytes"] == result["supervisor_peak_rss_bytes"] + result["child_peak_rss_bytes"], "overall high-water sum")
            budget()
            report.update(verdict="PASS", audit_complete=True, all_bound_artifacts_verified=checked,
                          native_invocations={"solver": 1, "checker": 1}, native_return_codes={"solver": 20, "checker": 0},
                          both_native_processes_recorded_reaped=True, proof=current_proof,
                          exact_checker_verified_status=True, sat_certificates_present=False,
                          fixed_seed_nonextendible=True, global_nonexistence_claimed=False,
                          root_termination_record=checked[str(termination_path)],
                          root_process_observation_independently_repeated=False,
                          native_resource_record={
                              "solver_stage_wall_seconds": solver["stage_wall_seconds_including_monitor_setup"],
                              "checker_stage_wall_seconds": checker["stage_wall_seconds_including_monitor_setup"],
                              "run_wall_seconds_before_final_artifact_collection": result["wall_seconds"],
                              "supervisor_cpu_seconds_before_final_artifact_collection": result["supervisor_cpu_seconds"],
                              "child_cpu_seconds_including_ps_samples": result["child_cpu_seconds_including_ps_samples"],
                              "sampled_solver_combined_rss_bytes": solver["peak_combined_rss_bytes"],
                              "sampled_checker_combined_rss_bytes": checker["peak_combined_rss_bytes"],
                              "supervisor_high_water_bytes": result["supervisor_peak_rss_bytes"],
                              "maximum_reaped_child_high_water_bytes": result["child_peak_rss_bytes"],
                              "sum_of_separate_high_waters_bytes": result["supervisor_plus_child_peak_upper_bound_bytes"],
                              "boundary": "Combined RSS values are samples. Separate high-water sum bounds supervisor plus one direct native child, is not a simultaneous measured peak, and the child maximum includes earlier children and ps samplers. Native run timing precedes final artifact collection/write."})
        except BaseException as error:
            report.update(verdict="INCOMPLETE", audit_complete=False, error=repr(error))
            raise
        finally:
            signal.setitimer(signal.ITIMER_PROF, 0)
            signal.signal(signal.SIGPROF, old_handler)
            report.update(audit_cpu_seconds_before_report_write=process_time() - started,
                          process_cpu_seconds_before_report_write=process_time(), peak_rss_bytes_before_report_write=rss(),
                          audit_measurement_boundary="Internal readings precede final JSON serialization and printing")
            json.dump(report, destination, indent=2, sort_keys=True)
            destination.write("\n")
            print(json.dumps({key: report[key] for key in ("verdict", "audit_complete", "audit_cpu_seconds_before_report_write", "process_cpu_seconds_before_report_write", "peak_rss_bytes_before_report_write")}, indent=2))


if __name__ == "__main__":
    main()
