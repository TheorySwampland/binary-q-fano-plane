"""Prepare one separately authorized search for the new fixed section extension.

Default execution only freezes commands and inputs. --run-prepared allows one
20-second CaDiCaL attempt and, only after normal UNSAT, one bounded DRAT check.
The old local-section wrapper contributes only its audited run_stage monitor.
"""

from __future__ import annotations

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import resource
import sys
from time import monotonic, process_time

import odd_cover_section_extension as generator
import odd_cover_section_run as legacy


WORK = Path(__file__).resolve().parent
DATA = WORK / "data"
MODEL_PREFIX = DATA / "odd-cover-section-extension"
SOLVE_PREFIX = DATA / "odd-cover-section-extension-solve"
CHECK_PREFIX = DATA / "odd-cover-section-extension-check"
CONFIG_PATH = generator.artifact(MODEL_PREFIX, ".run-config.json")
CLAIM_PATH = generator.artifact(MODEL_PREFIX, ".run-started.json")
RESULT_PATH = generator.artifact(MODEL_PREFIX, ".run-result.json")
MODEL_PATH = SOLVE_PREFIX.with_suffix(".model")
PROOF_PATH = SOLVE_PREFIX.with_suffix(".drat")
CNF_PATH = generator.artifact(MODEL_PREFIX, ".cnf")
NATIVE_SECONDS = 20
OUTER_SECONDS = 25
MEMORY_LIMIT = 400_000_000
MEMORY_STOP = 380_000_000
PROOF_STOP = 50_000_000
PINNED_GENERATOR = "76cf027dec40fa142e08275827d23d27a661718c6ee630f3787bfac08bffb7ff"
PINNED_LEGACY = "026048f7a8f037657b97ffb9f4dd7e6c6272832f9b1ffe97eda442e8ddab9065"
PINNED_CNF = "6dbd2fa55106883f7a2010a081304b9e12f230631de6d340df3cb3b428bc3ea2"
PINNED_ENCODING = "a79e46e6524403314327900ca39c20d25159e62a66be0cc46ce31260693b6522"
BINARY_SPEC = {
    "cadical": (Path("/opt/homebrew/Cellar/cadical/3.0.1/bin/cadical"),
                "601c9fa8ba5d09fd81bb00c89b3e54832f138bccc3422bd8652e8cda4d74d1fa"),
    "drat_trim": (Path("/Users/Reiko/.local/bin/drat-trim"),
                  "f58f63b0f76945d4c4c9ff6e87afaf870f579e67c0f7cca589492df8fc7ebd47"),
}
INPUT_SUFFIXES = (".cnf", ".base.cnf", ".geometry.json", ".basis-certificate.json",
                  ".xor.json", ".xor-chain.json", ".encoding.json", ".review.json")
STAGE_SETTINGS = ("NATIVE_SECONDS", "OUTER_SECONDS", "MEMORY_LIMIT", "MEMORY_STOP",
                  "PROOF_STOP", "PROOF_PATH")


def file_hash(path):
    return sha256(path.read_bytes()).hexdigest()


def artifact(path):
    return {"path": str(path), "bytes": path.stat().st_size, "sha256": file_hash(path)}


def read_json(path):
    return json.loads(path.read_text())


def save_new(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


def source_paths():
    paths = {Path(__file__).resolve(), Path(generator.__file__).resolve(), Path(legacy.__file__).resolve()}
    paths.update(legacy.source_paths().values())
    paths.update(WORK / name for name in read_json(generator.artifact(MODEL_PREFIX, ".encoding.json"))["source_bindings"])
    return {path.name: path for path in sorted(paths)}


def input_paths():
    result = {suffix: generator.artifact(MODEL_PREFIX, suffix) for suffix in INPUT_SUFFIXES}
    result.update(new_section=generator.SECTION, new_parity=generator.PARITY)
    return result


def reserved_outputs():
    return [CLAIM_PATH, RESULT_PATH,
            generator.artifact(MODEL_PREFIX, ".candidate.json"),
            generator.artifact(MODEL_PREFIX, ".validation.json"),
            *[SOLVE_PREFIX.with_suffix(suffix) for suffix in
              (".log", ".heartbeat.json", ".result.json", ".model", ".drat")],
            *[CHECK_PREFIX.with_suffix(suffix) for suffix in
              (".log", ".heartbeat.json", ".result.json")]]


def policy_record():
    return {
        "maximum_solver_invocations": 1, "maximum_checker_invocations": 1,
        "single_solver_process": True, "solver_threads": 1,
        "initial_solver_probe": False, "automatic_retry": False,
        "native_solver_wall_seconds": NATIVE_SECONDS,
        "solver_outer_wall_seconds": OUTER_SECONDS,
        "native_checker_limit_seconds": NATIVE_SECONDS,
        "checker_outer_wall_seconds": OUTER_SECONDS,
        "watchdog_stop_seconds_per_stage": OUTER_SECONDS - 1,
        "supervisor_alarm_seconds_per_stage": OUTER_SECONDS - 0.5,
        "combined_rss_budget_bytes": MEMORY_LIMIT, "combined_rss_stop_bytes": MEMORY_STOP,
        "proof_file_sampled_stop_bytes": PROOF_STOP, "sampling_interval_seconds": 0.5,
        "resource_limit_scope": "Native solver -t is WALL time; outer budgets include monitor setup. RSS and proof thresholds are sampled stops, not OS hard caps; cleanup can overshoot a threshold.",
        "proof_check_condition": "Normal solver code20, no stop reason, reaped process, and existing proof file; at most one check",
        "mathematical_unsat_condition": "DRAT-trim code0, no stop reason, reaped process, exact s VERIFIED line; input and proof hashes unchanged",
        "sat_validation": "Preserve raw model; pinned generator checks all2352 original cells and independently verifies all381 reconstructed original7D blocks",
        "negative_scope": "Only this fixed new45-plane section is nonextendible; no global nonexistence or exclusion of all distance30 repairs",
        "checkpoint_limit": "No native learned clauses or heuristic state are retained",
    }


def commands():
    return {
        "solver_command": [str(BINARY_SPEC["cadical"][0]), "-t", str(NATIVE_SECONDS),
                           "-w", str(MODEL_PATH), str(CNF_PATH), str(PROOF_PATH)],
        "checker_command": [str(BINARY_SPEC["drat_trim"][0]), str(CNF_PATH),
                            str(PROOF_PATH), "-t", str(NATIVE_SECONDS)],
    }


def check_fixed_model():
    assert file_hash(Path(generator.__file__)) == PINNED_GENERATOR
    assert file_hash(Path(legacy.__file__)) == PINNED_LEGACY
    assert file_hash(CNF_PATH) == PINNED_CNF
    assert file_hash(generator.artifact(MODEL_PREFIX, ".encoding.json")) == PINNED_ENCODING
    encoding = generator.checked_inputs(MODEL_PREFIX)
    assert encoding["pure_cnf"] == {"variables": 27018, "clauses": 138817}
    review = read_json(generator.artifact(MODEL_PREFIX, ".review.json"))
    assert review["status"].startswith("PASS:")
    assert review["bindings"]["pure_cnf"]["sha256"] == PINNED_CNF
    assert review["bindings"]["encoder_source"]["sha256"] == PINNED_GENERATOR
    assert review["independent_augmented_identity_verification"]["full_augmented_identities_checked"] == 1953
    for path, expected in BINARY_SPEC.values():
        assert path.is_file() and file_hash(path) == expected
    return encoding


def prepare():
    if CONFIG_PATH.exists() or any(path.exists() for path in reserved_outputs()):
        raise FileExistsError("Preserve the existing run configuration and output")
    encoding = check_fixed_model()
    config = {
        "status": "PREPARED ONLY: actual solver execution is a separate action",
        "created_utc": legacy.shared_base.stamp(), "scope": encoding["scope"],
        "sources": {name: artifact(path) for name, path in source_paths().items()},
        "inputs": {name: artifact(path) for name, path in input_paths().items()},
        "binaries": {name: artifact(path) for name, (path, _) in BINARY_SPEC.items()},
        "policy": policy_record(), **commands(),
        "reserved_outputs": [str(path) for path in reserved_outputs()],
        "default_prepare_calls_solver": False,
    }
    save_new(CONFIG_PATH, config)
    return config


def checked_config():
    config = read_json(CONFIG_PATH)
    expected_paths = {"sources": source_paths(), "inputs": input_paths(),
                      "binaries": {name: path for name, (path, _) in BINARY_SPEC.items()}}
    for category, paths in expected_paths.items():
        assert set(config[category]) == set(paths)
        for name, path in paths.items():
            assert artifact(path) == config[category][name], (category, name)
    assert config["policy"] == policy_record()
    assert config["reserved_outputs"] == [str(path) for path in reserved_outputs()]
    for name, expected in commands().items():
        assert config[name] == expected, name
    encoding = check_fixed_model()
    assert config["scope"] == encoding["scope"]
    assert config["default_prepare_calls_solver"] is False
    return config


def run_stage(command, prefix, *, watch_proof=False):
    """Adapt only six settings of the frozen stage and restore them on all exits."""
    previous = {name: getattr(legacy, name) for name in STAGE_SETTINGS}
    try:
        for name in STAGE_SETTINGS:
            setattr(legacy, name, globals()[name])
        result = legacy.run_stage(command, prefix, watch_proof=watch_proof)
    finally:
        for name, value in previous.items():
            setattr(legacy, name, value)
    result["legacy_stage_settings_restored"] = all(getattr(legacy, name) == value for name, value in previous.items())
    assert result["solver_process_reaped"]
    legacy.save_json(prefix.with_suffix(".result.json"), result)
    return result


def read_stage_after_exception(prefix):
    for suffix in (".result.json", ".heartbeat.json"):
        path = prefix.with_suffix(suffix)
        if path.exists():
            try:
                return read_json(path)
            except (OSError, ValueError):
                pass
    return None


def run():
    config = checked_config()
    if any(path.exists() for path in reserved_outputs()):
        raise FileExistsError("A run claim or reserved output exists; repeated execution is forbidden")
    summary = {
        "status": "Starting the separately authorized fixed-section extension attempt",
        "started_utc": legacy.shared_base.stamp(), "config_sha256": file_hash(CONFIG_PATH),
        "scope": config["scope"], "solver_stage_attempts": 0, "checker_stage_attempts": 0,
        "solver_invocations": 0, "checker_invocations": 0,
        "complete_global_design_verified": False, "fixedsection_nonextendible": False,
        "global_nonexistence_claimed": False, "all_distance30_repairs_excluded": False,
        "native_state_retained": False,
    }
    descriptor = os.open(CLAIM_PATH, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "w") as stream:
        json.dump(summary, stream, indent=2)
        stream.write("\n")
    started, cpu_started, children_started = monotonic(), process_time(), legacy.child_cpu()
    try:
        summary["solver_stage_attempts"] = 1
        solver = run_stage(config["solver_command"], SOLVE_PREFIX, watch_proof=True)
        summary["solver"] = solver
        summary["solver_invocations"] = int(solver.get("solver_pid") is not None)
        summary["status"] = "UNKNOWN bounded extension search; no mathematical conclusion"
        if solver["return_code"] == 10:
            summary["status"] = "SAT response; original global design verification pending"
            try:
                checked_config()
                summary["raw_model_before_validation"] = artifact(MODEL_PATH)
                validation = generator.validate_witness(MODEL_PREFIX, MODEL_PATH, MODEL_PREFIX)
                assert artifact(MODEL_PATH) == summary["raw_model_before_validation"]
                checked_config()
                assert validation["valid"] and validation["input_block_count"] == 381
                assert validation["original_exact_cover_cells_checked"] == 2352
                summary["global_validation"] = validation
                summary["complete_global_design_verified"] = True
                summary["status"] = "SAT: all2352 original cells and381 original7D blocks independently verified"
            except (AssertionError, OSError, ValueError, IndexError, KeyError) as error:
                summary.update(status="SAT response but independent original-design verification failed", validation_error=repr(error))
        elif solver["return_code"] == 20:
            summary["status"] = "UNSAT solver response; no independently checked proof"
            if solver.get("stop_reason") is None and PROOF_PATH.exists():
                checked_config()
                summary["proof_before_check"] = artifact(PROOF_PATH)
                summary["checker_stage_attempts"] = 1
                checker = run_stage(config["checker_command"], CHECK_PREFIX)
                summary["checker"] = checker
                summary["checker_invocations"] = int(checker.get("solver_pid") is not None)
                assert artifact(PROOF_PATH) == summary["proof_before_check"]
                checked_config()
                log = CHECK_PREFIX.with_suffix(".log").read_text()
                verified = (checker["return_code"] == 0 and checker.get("stop_reason") is None
                            and re.search(r"^s VERIFIED[ \t]*$", log, re.M) is not None)
                if verified:
                    summary["fixedsection_nonextendible"] = True
                    summary["status"] = "UNSAT verified: this fixed new45-plane section is nonextendible"
    except BaseException as error:
        summary.update(status="Incomplete run after an exception; no mathematical conclusion",
                       exception=repr(error), complete_global_design_verified=False, fixedsection_nonextendible=False)
        for name, prefix in (("solver", SOLVE_PREFIX), ("checker", CHECK_PREFIX)):
            if name not in summary:
                state = read_stage_after_exception(prefix)
                if state is not None:
                    summary[name] = state
                    summary[name + "_invocations"] = int(state.get("solver_pid") is not None)
        raise
    finally:
        units = 1 if sys.platform == "darwin" else 1024
        self_peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * units
        child_peak = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss * units
        summary.update({
            "finished_utc": legacy.shared_base.stamp(), "wall_seconds": monotonic() - started,
            "supervisor_cpu_seconds": process_time() - cpu_started,
            "child_cpu_seconds_including_ps_samples": legacy.child_cpu() - children_started,
            "supervisor_peak_rss_bytes_including_validation": self_peak,
            "all_reaped_children_peak_rss_bytes": child_peak,
            "supervisor_plus_child_peak_upper_bound_bytes": self_peak + child_peak,
            "rss_note": "Sum of separate high-water marks is a conservative bound, not a simultaneous combined peak",
            "artifacts": {path.name: artifact(path) for path in reserved_outputs()
                          if path.exists() and path != RESULT_PATH},
        })
        save_new(RESULT_PATH, summary)
        print(json.dumps({key: summary[key] for key in ("status", "solver_invocations", "checker_invocations",
                                                       "complete_global_design_verified", "fixedsection_nonextendible", "wall_seconds")}), flush=True)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-prepared", action="store_true")
    args = parser.parse_args()
    if args.run_prepared:
        run()
    else:
        config = prepare()
        print(json.dumps({"status": config["status"], "config": str(CONFIG_PATH),
                          "config_sha256": file_hash(CONFIG_PATH), "solver_called": False}), flush=True)


if __name__ == "__main__":
    main()
