"""Thin one-attempt runner; all native monitoring comes from the frozen stage.

Default: prepare a hash-bound configuration after independent CNF review.
--run-prepared: one10s CaDiCaL call; only normal UNSAT permits one10s DRAT check.
"""

import argparse
import json
from pathlib import Path
import re
import resource
import sys
from time import monotonic, process_time

import odd_cover_unselected_completion as generator
import odd_cover_section_run as stage


WORK = Path(__file__).resolve().parent
PREFIX = generator.PREFIX
SOLVE = PREFIX.with_name(PREFIX.name + "-solve")
CHECK = PREFIX.with_name(PREFIX.name + "-check")
CONFIG = generator.path_for(".run-config.json")
CLAIM = generator.path_for(".run-started.json")
RESULT = generator.path_for(".run-result.json")
CNF = generator.path_for(".cnf")
MODEL = SOLVE.with_suffix(".model")
PROOF = SOLVE.with_suffix(".drat")
REVIEW = generator.path_for(".review.json")
STAGE_HASH = "026048f7a8f037657b97ffb9f4dd7e6c6272832f9b1ffe97eda442e8ddab9065"
BINARIES = {
    "cadical": (Path("/opt/homebrew/Cellar/cadical/3.0.1/bin/cadical"),
                "601c9fa8ba5d09fd81bb00c89b3e54832f138bccc3422bd8652e8cda4d74d1fa"),
    "drat_trim": (Path("/Users/Reiko/.local/bin/drat-trim"),
                  "f58f63b0f76945d4c4c9ff6e87afaf870f579e67c0f7cca589492df8fc7ebd47"),
}
SETTINGS = {"NATIVE_SECONDS": 10, "OUTER_SECONDS": 15, "MEMORY_LIMIT": 400_000_000,
            "MEMORY_STOP": 380_000_000, "PROOF_STOP": 50_000_000, "PROOF_PATH": PROOF}
require, artifact, read_json, save_new = generator.require, generator.artifact, generator.read_json, generator.save_new


def outputs():
    return [CLAIM, RESULT, *[generator.path_for(suffix) for suffix in
                            (".candidate.json", ".packing.json", ".validation.json")],
            *[SOLVE.with_suffix(suffix) for suffix in (".log", ".heartbeat.json", ".result.json", ".model", ".drat")],
            *[CHECK.with_suffix(suffix) for suffix in (".log", ".heartbeat.json", ".result.json")]]


def bound_paths():
    sources = set(stage.source_paths().values()) | {Path(__file__).resolve(), Path(generator.__file__).resolve()}
    inputs = set(generator.INPUTS) | {generator.path_for(suffix) for suffix in
                                      (".cnf", ".geometry.json", ".encoding.json", ".review.json")}
    return {"sources": sources, "inputs": inputs, "binaries": {path for path, _ in BINARIES.values()}}


def policy():
    return {"maximum_solver_invocations": 1, "maximum_checker_invocations": 1,
            "initial_solver_probe": False, "automatic_retry": False, "solver_threads": 1,
            "native_solver_wall_seconds": 10, "native_checker_limit_seconds": 10,
            "outer_seconds_per_stage": 15, "watchdog_stop_seconds": 14, "supervisor_alarm_seconds": 14.5,
            "combined_rss_budget_bytes": 400_000_000, "combined_rss_sampled_stop_bytes": 380_000_000,
            "proof_sampled_stop_bytes": 50_000_000, "sampling_interval_seconds": 0.5,
            "resource_boundary": "RSS and proof thresholds are sampled; native/outer limits include the frozen stage's cleanup behavior",
            "checker_condition": "Normal code20, no external stop, child reaped, existing proof smaller than50MB",
            "unsat_condition": "Independent checker code0, no external stop, child reaped, exact s VERIFIED; all input and proof hashes unchanged",
            "sat_validation": "Full original CNF and1848 rows;383 original blocks/all2667 lines; fresh369 packing/all2583 lines",
            "negative_scope": "Only this frozen119-block seed cannot be completed",
            "symmetry_constraints": False, "complete_381_block_design_claimed": False}


def commands():
    return {"solver": [str(BINARIES["cadical"][0]), "-t", "10", "-w", str(MODEL), str(CNF), str(PROOF)],
            "checker": [str(BINARIES["drat_trim"][0]), str(CNF), str(PROOF), "-t", "10"]}


def check_model_and_review():
    require(sys.flags.optimize == 0, "The reused audited monitor requires Python assertions enabled")
    require(generator.digest(Path(stage.__file__)) == STAGE_HASH, "frozen stage hash")
    generator.checked_inputs()
    review = read_json(REVIEW)
    require(review["verdict"] == "PASS" and review["cnf_sha256"] == generator.digest(CNF)
            and review["generator_source_sha256"] == generator.digest(Path(generator.__file__))
            and review["geometry_sha256"] == generator.digest(generator.path_for(".geometry.json")),
            "independent CNF review binding")
    for path, expected in BINARIES.values():
        require(generator.digest(path) == expected, "native binary hash")


def current_binding():
    check_model_and_review()
    return {category: {str(path): artifact(path) for path in sorted(paths)}
            for category, paths in bound_paths().items()}


def checked_config():
    config = read_json(CONFIG)
    require(config["binding"] == current_binding(), "prepared binding changed")
    require(config["policy"] == policy() and config["commands"] == commands(), "prepared policy or command changed")
    require(config["reserved_outputs"] == [str(path) for path in outputs()], "prepared output paths changed")
    require(config["scope"] == generator.SCOPE and config["prepare_invokes_solver"] is False, "prepared scope")
    return config


def prepare():
    require(not CONFIG.exists() and not any(path.exists() for path in outputs()), "Preserve existing configured run")
    config = {"status": "PREPARED ONLY; actual solver execution is a separate action",
              "created_utc": stage.shared_base.stamp(), "binding": current_binding(), "policy": policy(),
              "commands": commands(), "reserved_outputs": [str(path) for path in outputs()],
              "scope": generator.SCOPE, "prepare_invokes_solver": False}
    save_new(CONFIG, config)
    print(json.dumps({"status": config["status"], "config": artifact(CONFIG)}, indent=2))


def run_stage(command, prefix, watch_proof=False):
    previous = {name: getattr(stage, name) for name in SETTINGS}
    try:
        for name, value in SETTINGS.items():
            setattr(stage, name, value)
        result = stage.run_stage(command, prefix, watch_proof=watch_proof)
    finally:
        for name, value in previous.items():
            setattr(stage, name, value)
    require(result.get("solver_process_reaped") is True, "native stage was not reaped")
    result["all_six_adapter_settings_restored"] = all(getattr(stage, name) == value for name, value in previous.items())
    stage.save_json(prefix.with_suffix(".result.json"), result)
    return result


def run():
    config = checked_config()
    require(not any(path.exists() for path in outputs()), "Prepared attempt already started; no retry")
    summary = {"status": "Starting the authorized single attempt", "started_utc": stage.shared_base.stamp(),
               "config": artifact(CONFIG), "scope": generator.SCOPE,
               "solver_stage_attempts": 0, "checker_stage_attempts": 0, "solver_invocations": 0, "checker_invocations": 0,
               "odd_cover_383_verified": False, "packing_369_verified": False,
               "fixed_seed_nonextendible": False, "complete_381_block_design_claimed": False}
    save_new(CLAIM, summary)
    wall_started, cpu_started, child_started = monotonic(), process_time(), stage.child_cpu()
    try:
        summary["solver_stage_attempts"] = 1
        solver = run_stage(config["commands"]["solver"], SOLVE, True)
        summary.update(solver=solver, solver_invocations=int(solver.get("solver_pid") is not None),
                       status="UNKNOWN bounded search; no mathematical conclusion")
        if solver["return_code"] == 10:
            checked_config()
            summary["validation"] = generator.verify_witness(MODEL)
            checked_config()
            require(summary["validation"]["valid"] and summary["validation"]["packing_valid"], "positive validation failed")
            summary.update(odd_cover_383_verified=True, packing_369_verified=True,
                           status="SAT verified:383-block odd cover and369-block packing; no381-block design claimed")
        elif solver["return_code"] == 20:
            summary["status"] = "UNSAT response without independently checked proof"
            if solver.get("stop_reason") is None and PROOF.exists() and PROOF.stat().st_size < SETTINGS["PROOF_STOP"]:
                checked_config()
                summary["proof_before_check"] = artifact(PROOF)
                summary["checker_stage_attempts"] = 1
                checker = run_stage(config["commands"]["checker"], CHECK)
                summary.update(checker=checker, checker_invocations=int(checker.get("solver_pid") is not None))
                require(artifact(PROOF) == summary["proof_before_check"], "proof changed during check")
                checked_config()
                verified = (checker["return_code"] == 0 and checker.get("stop_reason") is None
                            and re.search(r"^s VERIFIED[ \t]*$", CHECK.with_suffix(".log").read_text(), re.M) is not None)
                if verified:
                    summary.update(fixed_seed_nonextendible=True,
                                   status="UNSAT independently verified:only this fixed119-block seed is nonextendible")
    except BaseException as error:
        summary.update(status="INCOMPLETE after exception; no mathematical conclusion", exception=repr(error),
                       odd_cover_383_verified=False, packing_369_verified=False, fixed_seed_nonextendible=False)
        for name, prefix in (("solver", SOLVE), ("checker", CHECK)):
            if name not in summary:
                for suffix in (".result.json", ".heartbeat.json"):
                    try:
                        state = read_json(prefix.with_suffix(suffix))
                    except (OSError, ValueError):
                        continue
                    summary[name] = state
                    summary[name + "_invocations"] = int(state.get("solver_pid") is not None)
                    break
        raise
    finally:
        units = 1 if sys.platform == "darwin" else 1024
        self_peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * units
        child_peak = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss * units
        summary.update(finished_utc=stage.shared_base.stamp(), wall_seconds=monotonic() - wall_started,
                       supervisor_cpu_seconds=process_time() - cpu_started,
                       child_cpu_seconds_including_ps_samples=stage.child_cpu() - child_started,
                       supervisor_peak_rss_bytes=self_peak, child_peak_rss_bytes=child_peak,
                       supervisor_plus_child_peak_upper_bound_bytes=self_peak + child_peak,
                       artifacts={str(path): artifact(path) for path in outputs() if path.exists() and path != RESULT})
        save_new(RESULT, summary)
        print(json.dumps({key: summary[key] for key in ("status", "solver_invocations", "checker_invocations",
                          "odd_cover_383_verified", "packing_369_verified", "fixed_seed_nonextendible")}, indent=2), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-prepared", action="store_true")
    if parser.parse_args().run_prepared:
        run()
    else:
        prepare()
