"""Prepare or execute one separately authorized regular-section SAT attempt.

Default invocation only binds files and commands. --run-prepared executes at
most one ten-second CaDiCaL search, followed only after normal UNSAT by a
separately bounded DRAT-trim check. It never regenerates the prepared model.
"""

from __future__ import annotations

import argparse
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import re
import resource
import shutil
import sys
from time import monotonic, process_time

import affine_cover_basis_search
import affine_cover_cli_probe as cli_monitor
import affine_cover_search as runtime
import affine_search as shared_base
import finite_geometry
import global_cover


WORK = Path(__file__).resolve().parent
DATA = WORK / "data"
MODEL_PREFIX = DATA / "odd-cover-section"
SOLVE_PREFIX = DATA / "odd-cover-section-solve"
CHECK_PREFIX = DATA / "odd-cover-section-check"
CONFIG_PATH = MODEL_PREFIX.with_suffix(".run-config.json")
CLAIM_PATH = MODEL_PREFIX.with_suffix(".run-started.json")
RESULT_PATH = MODEL_PREFIX.with_suffix(".run-result.json")
GENERATOR_PATH = WORK / "odd-cover-section.py"
MODEL_PATH = SOLVE_PREFIX.with_suffix(".model")
PROOF_PATH = SOLVE_PREFIX.with_suffix(".drat")
NATIVE_SECONDS = 10
OUTER_SECONDS = 15
MEMORY_LIMIT = 300_000_000
MEMORY_STOP = 285_000_000
PROOF_STOP = 50_000_000


class ProofSizeStop(RuntimeError):
    pass


def file_hash(path):
    return sha256(path.read_bytes()).hexdigest()


def artifact(path):
    return {"path": str(path), "bytes": path.stat().st_size, "sha256": file_hash(path)}


def read_json(path):
    return json.loads(path.read_text())


def save_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def source_paths():
    return {"wrapper": Path(__file__).resolve(), "generator": GENERATOR_PATH,
            "cli_monitor_adapter": Path(cli_monitor.__file__).resolve(),
            "stable_monitor": Path(runtime.__file__).resolve(),
            "shared_base": Path(shared_base.__file__).resolve(),
            "basis_import": Path(affine_cover_basis_search.__file__).resolve(),
            "geometry_library": Path(finite_geometry.__file__).resolve(),
            "counter_library": Path(global_cover.__file__).resolve()}


def reserved_outputs():
    return [CLAIM_PATH, RESULT_PATH,
            MODEL_PREFIX.with_suffix(".candidate.json"), MODEL_PREFIX.with_suffix(".validation.json"),
            *[SOLVE_PREFIX.with_suffix(suffix) for suffix in
              (".log", ".heartbeat.json", ".result.json", ".model", ".drat")],
            *[CHECK_PREFIX.with_suffix(suffix) for suffix in
              (".log", ".heartbeat.json", ".result.json")]]


def prepare():
    if CONFIG_PATH.exists() or any(path.exists() for path in reserved_outputs()):
        raise FileExistsError("Preserve the configured run and all existing output")
    encoding = read_json(MODEL_PREFIX.with_suffix(".encoding.json"))
    assert encoding["source_sha256"] == file_hash(GENERATOR_PATH)
    assert encoding["counter_source_sha256"] == file_hash(Path(global_cover.__file__))
    assert encoding["geometry_source_sha256"] == file_hash(Path(finite_geometry.__file__))
    for suffix, record in encoding["file"].items():
        path = MODEL_PREFIX.with_suffix(suffix)
        assert file_hash(path) == record["sha256"] and path.stat().st_size == record["bytes"]
    cadical_found, drat_found = shutil.which("cadical"), shutil.which("drat-trim")
    if cadical_found is None or drat_found is None:
        raise FileNotFoundError("Both installed tools are required before preparing this run")
    cadical, drat = Path(cadical_found).resolve(), Path(drat_found).resolve()
    config = {
        "status": "prepared; solver execution awaits separate authorization",
        "created_utc": shared_base.stamp(), "scope": encoding["scope"],
        "sources": {name: artifact(path) for name, path in source_paths().items()},
        "inputs": {suffix: artifact(MODEL_PREFIX.with_suffix(suffix)) for suffix in
                   (".cnf", ".geometry.json", ".counter.json", ".encoding.json")},
        "binaries": {"cadical": artifact(cadical), "drat_trim": artifact(drat)},
        "solver_command": [str(cadical), "-t", "10", "-w", str(MODEL_PATH),
                           str(MODEL_PREFIX.with_suffix(".cnf")), str(PROOF_PATH)],
        "checker_command": [str(drat), str(MODEL_PREFIX.with_suffix(".cnf")),
                            str(PROOF_PATH), "-t", "10"],
        "single_solver_process": True, "solver_threads": 1,
        "maximum_solver_invocations": 1, "initial_probe_before_solver": False,
        "native_solver_limit_seconds": NATIVE_SECONDS,
        "solver_outer_wall_seconds": OUTER_SECONDS,
        "native_checker_limit_seconds": NATIVE_SECONDS,
        "checker_outer_wall_seconds": OUTER_SECONDS,
        "watchdog_stop_seconds_per_stage": OUTER_SECONDS - 1,
        "supervisor_alarm_seconds_per_stage": OUTER_SECONDS - 0.5,
        "combined_rss_limit_bytes": MEMORY_LIMIT, "combined_rss_stop_bytes": MEMORY_STOP,
        "proof_file_sampled_stop_bytes": PROOF_STOP,
        "sampling_interval_seconds": 0.5,
        "proof_file_limit_note": "Sampled stop threshold, not an exact hard file-size cap; sampling and final shutdown can overshoot it.",
        "proof_check_condition": "Only normal solver UNSAT (code 20, no external stop) with an existing proof file",
        "mathematical_unsat_condition": "Independent DRAT-trim code 0, no external stop, and exact s VERIFIED status line",
        "sat_validation": "Preserve original CaDiCaL model, then run the pinned generator's original-CNF and direct 45-plane verifier",
        "no_checkpoint_claim": "No native learned-clause or heuristic state is retained after child exit",
        "reserved_outputs": [str(path) for path in reserved_outputs()],
    }
    save_json(CONFIG_PATH, config)
    print(json.dumps({"status": config["status"], "config": str(CONFIG_PATH),
                      "config_sha256": file_hash(CONFIG_PATH), "binaries": config["binaries"]}, indent=2))


def checked_config():
    config = read_json(CONFIG_PATH)
    for category in ("sources", "inputs", "binaries"):
        for name, record in config[category].items():
            path = Path(record["path"])
            assert path.stat().st_size == record["bytes"] and file_hash(path) == record["sha256"], (category, name)
    assert config["sources"]["wrapper"]["path"] == str(Path(__file__).resolve())
    assert config["solver_command"] == [config["binaries"]["cadical"]["path"], "-t", "10", "-w",
                                         str(MODEL_PATH), str(MODEL_PREFIX.with_suffix(".cnf")), str(PROOF_PATH)]
    assert config["checker_command"] == [config["binaries"]["drat_trim"]["path"],
                                          str(MODEL_PREFIX.with_suffix(".cnf")), str(PROOF_PATH), "-t", "10"]
    assert config["native_solver_limit_seconds"] == config["native_checker_limit_seconds"] == NATIVE_SECONDS
    assert config["solver_outer_wall_seconds"] == config["checker_outer_wall_seconds"] == OUTER_SECONDS
    assert config["combined_rss_limit_bytes"] == MEMORY_LIMIT and config["combined_rss_stop_bytes"] == MEMORY_STOP
    assert config["proof_file_sampled_stop_bytes"] == PROOF_STOP
    return config


def child_cpu():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def run_stage(command, prefix, *, watch_proof=False):
    """Temporarily adapt the fixed monitor; restore every shared setting."""
    old_memory = runtime.base.MEMORY_LIMIT, runtime.base.MEMORY_STOP
    old_sampler = runtime.process_memory
    proof_samples = {"largest_sampled_proof_bytes": 0, "proof_limit_triggered": False}
    cpu_started, child_started, wall_started = process_time(), child_cpu(), monotonic()

    def sampled_memory(pids):
        usage = old_sampler(pids)
        if watch_proof and PROOF_PATH.exists():
            size = PROOF_PATH.stat().st_size
            proof_samples["largest_sampled_proof_bytes"] = max(size, proof_samples["largest_sampled_proof_bytes"])
            if size >= PROOF_STOP:
                proof_samples["proof_limit_triggered"] = True
                raise ProofSizeStop(f"Proof file reached sampled stop threshold: {size} bytes")
        return usage

    try:
        runtime.base.MEMORY_LIMIT, runtime.base.MEMORY_STOP = MEMORY_LIMIT, MEMORY_STOP
        runtime.process_memory = sampled_memory
        try:
            state = cli_monitor.run_monitored_cli(command, prefix, NATIVE_SECONDS, OUTER_SECONDS)
        except ProofSizeStop as error:
            state = read_json(prefix.with_suffix(".heartbeat.json"))
            assert state["solver_process_reaped"]
            state["raw_monitor_stop_reason"] = state.get("stop_reason")
            state["stop_reason"] = "proof_size_limit"
            state["proof_size_exception"] = repr(error)
    finally:
        runtime.process_memory = old_sampler
        runtime.base.MEMORY_LIMIT, runtime.base.MEMORY_STOP = old_memory

    units = 1 if sys.platform == "darwin" else 1024
    self_peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * units
    all_children_peak = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss * units
    state.update(proof_samples)
    state.update({"supervisor_cpu_seconds": process_time() - cpu_started,
                  "child_cpu_seconds_including_ps_samples": child_cpu() - child_started,
                  "stage_wall_seconds_including_monitor_setup": monotonic() - wall_started,
                  "supervisor_peak_rss_bytes": self_peak,
                  "all_reaped_children_peak_rss_bytes": all_children_peak,
                  "supervisor_plus_child_peak_upper_bound_bytes": self_peak + all_children_peak,
                  "memory_measurement_note": "Sampled combined RSS is not an exact peak. Sum of self and all-reaped-child high-water marks is a conservative bound; in the checker stage the child maximum also includes the earlier solver and all ps samples.",
                  "native_state_retained": False,
                  "shared_memory_constants_and_sampler_restored": runtime.process_memory is old_sampler
                  and (runtime.base.MEMORY_LIMIT, runtime.base.MEMORY_STOP) == old_memory})
    if watch_proof:
        state["final_proof_bytes"] = PROOF_PATH.stat().st_size if PROOF_PATH.exists() else 0
    log = prefix.with_suffix(".log").read_text()
    state["statistics"] = shared_base.statistics(log)
    state["log_sha256"] = file_hash(prefix.with_suffix(".log"))
    save_json(prefix.with_suffix(".result.json"), state)
    return state


def load_generator():
    spec = importlib.util.spec_from_file_location("odd_cover_section_generator", GENERATOR_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run():
    config = checked_config()
    if any(path.exists() for path in reserved_outputs()):
        raise FileExistsError("This prepared run was started already or output exists; no repeated solve")
    summary = {"status": "starting authorized bounded local-section attempt",
               "started_utc": shared_base.stamp(), "config_sha256": file_hash(CONFIG_PATH),
               "scope": config["scope"], "solver_invocations": 0, "checker_invocations": 0,
               "complete_global_design_verified": False,
               "local_nonexistence_certified": False, "native_state_retained": False}
    with CLAIM_PATH.open("x") as stream:
        stream.write(json.dumps(summary, indent=2) + "\n")
    started, cpu_started, children_started = monotonic(), process_time(), child_cpu()
    try:
        summary["solver_invocations"] = 1
        solver = run_stage(config["solver_command"], SOLVE_PREFIX, watch_proof=True)
        summary["solver"] = solver
        summary["status"] = "UNKNOWN bounded local-section search; no mathematical exclusion"
        if solver["return_code"] == 10:
            summary["status"] = "SAT response; explicit regular-section verification pending"
            try:
                checked_config()
                generator = load_generator()
                generator.verify_model(MODEL_PATH, MODEL_PREFIX)
                summary["local_validation"] = read_json(MODEL_PREFIX.with_suffix(".validation.json"))
                summary["status"] = "SAT, original CNF and explicit 45-plane regular section independently verified; global repair remains unresolved"
            except (AssertionError, OSError, ValueError, IndexError, KeyError) as error:
                summary.update(status="SAT response but independent local verification failed", validation_error=repr(error))
        elif solver["return_code"] == 20:
            summary["status"] = "UNSAT solver response without an independently checked proof"
            if solver.get("stop_reason") is None and PROOF_PATH.exists():
                checked_config()
                summary["proof_bound_before_check"] = artifact(PROOF_PATH)
                summary["checker_invocations"] = 1
                checker = run_stage(config["checker_command"], CHECK_PREFIX)
                summary["checker"] = checker
                assert artifact(PROOF_PATH) == summary["proof_bound_before_check"]
                checked_config()
                checked_log = CHECK_PREFIX.with_suffix(".log").read_text()
                verified = (checker["return_code"] == 0 and checker.get("stop_reason") is None
                            and re.search(r"^s VERIFIED[ \t]*$", checked_log, re.M) is not None)
                summary["local_nonexistence_certified"] = verified
                if verified:
                    summary["status"] = "UNSAT, independent DRAT certificate verified for the specified local section; excludes distance-30 repair under the reviewed template reduction"
    except BaseException as error:
        summary["status"] = "Incomplete run after an exception; no mathematical conclusion"
        summary["exception"] = repr(error)
        raise
    finally:
        summary.update({"finished_utc": shared_base.stamp(),
                        "wall_seconds": monotonic() - started,
                        "supervisor_cpu_seconds": process_time() - cpu_started,
                        "child_cpu_seconds_including_ps_samples": child_cpu() - children_started,
                        "artifacts": {path.name: artifact(path) for path in reserved_outputs()
                                      if path.exists() and path != RESULT_PATH}})
        save_json(RESULT_PATH, summary)
        print(json.dumps({"status": summary["status"], "solver_invocations": summary["solver_invocations"],
                          "checker_invocations": summary["checker_invocations"],
                          "wall_seconds": summary["wall_seconds"], "result": str(RESULT_PATH)}, indent=2), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-prepared", action="store_true")
    args = parser.parse_args()
    if args.run_prepared:
        run()
    else:
        prepare()


if __name__ == "__main__":
    main()
