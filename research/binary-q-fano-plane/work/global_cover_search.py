"""Run one monitored native-XOR search of the complete global cover model."""

from __future__ import annotations

import argparse
from importlib.metadata import version
import json
import os
from pathlib import Path
import re
import resource
import sys
from time import monotonic, process_time

import affine_cover_search as runtime
import affine_search as io
from finite_geometry import verify_blocks


DATA = Path(__file__).parent.resolve() / "data"


def checked_inputs(prefix):
    encoding = json.loads(prefix.with_suffix(".encoding.json").read_text())
    assert encoding["source_sha256"] == io.file_hash(Path(__file__).with_name("global_cover.py"))
    for suffix, record in encoding["file"].items():
        path = prefix.with_suffix(suffix)
        assert path.name == record["name"] and path.stat().st_size == record["bytes"]
        assert io.file_hash(path) == record["sha256"]
    config = json.loads(prefix.with_suffix(".run-config.json").read_text())
    assert config["runner_sha256"] == io.file_hash(Path(__file__))
    assert config["runtime_sha256"] == io.file_hash(Path(runtime.__file__))
    assert config["base_io_sha256"] == io.file_hash(Path(io.__file__))
    assert config["geometry_verifier_sha256"] == io.file_hash(Path(__file__).with_name("finite_geometry.py"))
    assert config["encoding_sha256"] == io.file_hash(prefix.with_suffix(".encoding.json"))
    return encoding, config


def prepare(prefix):
    config_path = prefix.with_suffix(".run-config.json")
    if config_path.exists():
        raise FileExistsError("Run configuration already exists")
    config = {"runner_sha256": io.file_hash(Path(__file__)),
              "runtime_sha256": io.file_hash(Path(runtime.__file__)),
              "base_io_sha256": io.file_hash(Path(io.__file__)),
              "geometry_verifier_sha256": io.file_hash(Path(__file__).with_name("finite_geometry.py")),
              "encoding_sha256": io.file_hash(prefix.with_suffix(".encoding.json")),
              "pycryptosat_version": runtime.PINNED_VERSION,
              "pycryptosat_binary_sha256": runtime.PINNED_BINARY_SHA256,
              "threads": 1, "time_limit_seconds": runtime.SECONDS,
              "proof_enabled": False}
    io.save_json(config_path, config)
    checked_inputs(prefix)
    print(json.dumps({"event": "prepared", "tag": prefix.name, **config}), flush=True)


def worker(prefix):
    import pycryptosat

    started, cpu_started = monotonic(), process_time()
    encoding, config = checked_inputs(prefix)
    assert version("pycryptosat") == runtime.PINNED_VERSION
    assert io.file_hash(Path(pycryptosat.__file__)) == runtime.PINNED_BINARY_SHA256
    variables, clauses = runtime.read_cnf(prefix.with_suffix(".cnf"))
    xors = json.loads(prefix.with_suffix(".xor.json").read_text())
    assert variables == encoding["variables"] and len(clauses) == encoding["cnf_clauses"]
    assert xors["variables"] == 11811 and len(xors["row_variables"]) == 2667
    assert xors["all_right_sides"] is True
    solver = pycryptosat.Solver(verbose=3, time_limit=runtime.SECONDS, threads=1)
    for clause in clauses:
        solver.add_clause(clause)
    for row in xors["row_variables"]:
        solver.add_xor_clause(row, True)
    report = {"worker_pid": os.getpid(), "scope": encoding["scope"],
              "python_version": sys.version, "pycryptosat_version": version("pycryptosat"),
              "pycryptosat_binary_sha256": config["pycryptosat_binary_sha256"],
              "variables": variables, "ordinary_clauses": len(clauses), "native_xor_rows": 2667,
              "solver_threads": 1, "input_load_wall_seconds": monotonic() - started,
              "solver_time_limit_seconds": runtime.SECONDS, "proof_enabled": False}
    print(json.dumps({"event": "global_input_loaded", **report}), flush=True)
    solving, solving_cpu = monotonic(), process_time()
    status, model = solver.solve(time_limit=runtime.SECONDS)
    report.update({"native_status": "SAT" if status is True else "UNSAT" if status is False else "UNKNOWN",
                   "solve_wall_seconds": monotonic() - solving,
                   "solve_cpu_seconds": process_time() - solving_cpu})
    if status is True:
        assert model is not None and len(model) > variables
        # Preserve every returned value before any potentially longer validation.
        io.save_json(prefix.with_suffix(".model.json"), {"values": model})
        assert all(any(bool(model[abs(v)]) == (v > 0) for v in clause) for clause in clauses)
        assert all(sum(bool(model[v]) for v in row) % 2 == 1 for row in xors["row_variables"])
        selected = [i for i in range(1, 11812) if model[i]]
        assert len(selected) == 381
        blocks = [xors["plane_bases"][i - 1] for i in selected]
        io.save_json(prefix.with_suffix(".candidate.json"), {"blocks": blocks})
        report["status"] = "SAT input checks passed; independent geometric validation pending"
        report["selected_block_count"] = len(blocks)
    elif status is False:
        report["status"] = "UNSAT solver response without a checked proof; no nonexistence conclusion"
    else:
        report["status"] = "UNKNOWN; no existence or nonexistence conclusion"
    report.update({"worker_wall_seconds": monotonic() - started,
                   "worker_cpu_seconds": process_time() - cpu_started,
                   "worker_peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss *
                                             (1 if sys.platform == "darwin" else 1024)})
    io.save_json(prefix.with_suffix(".worker-result.json"), report)
    print(json.dumps({"event": "global_native_finished", **report}), flush=True)


def run(prefix):
    encoding, config = checked_inputs(prefix)
    for suffix in (".log", ".heartbeat.json", ".worker-result.json", ".result.json", ".model.json",
                   ".candidate.json", ".validation.json"):
        if prefix.with_suffix(suffix).exists():
            raise FileExistsError("Prepared prefix already run; do not repeat a native solve")
    result = runtime.monitor([sys.executable, str(Path(__file__).resolve()), "--worker", str(prefix)], prefix)
    result.update({"scope": encoding["scope"], "proof_enabled": False,
                   "native_state_retained": False,
                   "checkpoint_limit": "Files reproduce the formula, not the exited solver's learned or Gaussian state."})
    worker_path = prefix.with_suffix(".worker-result.json")
    if worker_path.exists():
        native = json.loads(worker_path.read_text())
        result["native_worker"] = native
        result["status"] = native["status"]
    else:
        result["status"] = "UNKNOWN; worker stopped without a complete result"
    candidate = prefix.with_suffix(".candidate.json")
    if candidate.exists():
        # This independent check runs after the timed native worker has exited.
        validation = verify_blocks(json.loads(candidate.read_text())["blocks"], include_sections=True)
        io.save_json(prefix.with_suffix(".validation.json"), validation)
        result["independent_global_validation"] = validation
        result["status"] = ("SAT; complete design independently verified" if validation["valid"]
                            else "SAT response with invalid geometric candidate; no existence conclusion")
    log = prefix.with_suffix(".log").read_text()
    result["native_gaussian_diagnostic_lines"] = [line for line in log.splitlines()
        if line.startswith("c") and re.search(r"gauss|matrix|matrices|\[g[ ]|xor", line, re.I)]
    result["artifacts"] = {}
    for suffix in (".cnf", ".xor.json", ".counter.json", ".encoding.json", ".run-config.json",
                   ".model.json", ".candidate.json", ".worker-result.json", ".validation.json"):
        path = prefix.with_suffix(suffix)
        if path.exists():
            result["artifacts"][suffix] = {"path": str(path), "bytes": path.stat().st_size,
                                            "sha256": io.file_hash(path)}
    io.save_json(prefix.with_suffix(".result.json"), result)
    print(json.dumps({"event": "global_finished", "tag": prefix.name,
                      "status": result["status"], "elapsed_seconds": result["elapsed_seconds"],
                      "return_code": result["return_code"], "stop_reason": result["stop_reason"],
                      "peak_combined_rss_bytes": result["peak_combined_rss_bytes"]}), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", default="global-cover-native-30")
    parser.add_argument("--run-prepared", action="store_true")
    parser.add_argument("--worker", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.worker:
        worker(args.worker)
        return
    if not re.fullmatch(r"[a-z0-9-]+", args.tag):
        parser.error("tag must contain lowercase letters, digits and hyphens")
    prefix = DATA / args.tag
    if args.run_prepared:
        run(prefix)
    else:
        prepare(prefix)


if __name__ == "__main__":
    main()
