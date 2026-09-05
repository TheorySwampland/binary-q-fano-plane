"""One monitored native-XOR affine extension search using pycryptosat.

The exact model consists of 336 direction exactly-one constraints, all 2352
choice parity rows, and the validated full translation gauge. Pair parity
plus the fixed total number of selected affine planes forces exact coverage.
No proof is enabled; an UNSAT response is only an uncertified solver lead.
"""

from __future__ import annotations

import argparse
from importlib.metadata import version
import json
import os
from pathlib import Path
import re
import resource
import signal
import subprocess
import sys
from time import monotonic, process_time, sleep

import affine_search as base


DATA = Path(__file__).resolve().parent / "data"
MATRIX = DATA / "affine-cover-parity-linear.matrix.json"
PINNED_VERSION = "5.14.7"
PINNED_BINARY_SHA256 = "6b5a03f8f78b40ccb194f7d24cf89212757d94a65c82e25f869259c9befaf487"
SECONDS = 30
EXTERNAL_STOP_SECONDS = 33
OUTER_LIMIT_SECONDS = 35


def read_cnf(path):
    clauses, variables, declared = [], None, None
    with path.open() as source:
        for line in source:
            if line.startswith("c") or not line.strip():
                continue
            if line.startswith("p"):
                fields = line.split()
                assert fields[:2] == ["p", "cnf"]
                variables, declared = map(int, fields[2:])
                continue
            values = list(map(int, line.split()))
            assert values[-1] == 0 and all(0 < abs(v) <= variables for v in values[:-1])
            clauses.append(values[:-1])
    assert len(clauses) == declared
    return variables, clauses


def prepare(prefix):
    started, cpu_started = monotonic(), process_time()
    section, residual, cells, _, by_line = base.geometry()
    matrix = json.loads(MATRIX.read_text())
    assert matrix["row_variables"] == cells
    assert matrix["variables"] == 5376 and matrix["all_right_sides"] is True
    cnf = base.CNF(prefix.with_suffix(".cnf"), 5376)
    for cell in cells[:336]:
        base.exactly_one(cnf, cell, "product")
    direction_component = {"variables": cnf.variables, "clauses": cnf.clauses}
    gauge = base.translation_gauge(cnf, residual, cells, by_line, "full")
    summary = cnf.finish()
    assert summary == {"variables": 8064, "clauses": 15133}
    xor_path = prefix.with_suffix(".xor.json")
    xor_path.write_text(json.dumps({"variables": 5376, "rows": cells, "rhs": True},
                                   separators=(",", ":")) + "\n")
    summary.update({
        "scope": "Exact full extension of the fixed 45-block section: direction EO plus all choice-cover XOR rows and full translation gauge. No invariant-solution assumption.",
        "mode": "product-direction-eo-and-native-cover-xor", "primary_variables": 5376,
        "direction_component": direction_component, "translation_normalization": gauge,
        "native_xor_rows": 2352, "native_xor_row_weight": 16,
        "external_pair_exactly_one_clauses": 0,
        "source_parity_matrix": str(MATRIX), "source_parity_matrix_sha256": base.file_hash(MATRIX),
        "source_matrix_exactly_matches_original_geometry": True,
        "cnf_sha256": base.file_hash(prefix.with_suffix(".cnf")),
        "cnf_bytes": prefix.with_suffix(".cnf").stat().st_size,
        "xor_sha256": base.file_hash(xor_path), "xor_bytes": xor_path.stat().st_size,
        "runner_sha256": base.file_hash(Path(__file__)),
        "base_encoder_sha256": base.file_hash(Path(base.__file__)),
        "pycryptosat_version": PINNED_VERSION, "pycryptosat_binary_sha256": PINNED_BINARY_SHA256,
        "solver_threads": 1, "solver_time_limit_seconds": SECONDS,
        "external_stop_seconds": EXTERNAL_STOP_SECONDS, "outer_limit_seconds": OUTER_LIMIT_SECONDS,
        "proof_enabled": False,
        "preparation_cpu_seconds": round(process_time() - cpu_started, 6),
        "preparation_wall_seconds": round(monotonic() - started, 6),
        "preparation_peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024),
    })
    assert summary["preparation_cpu_seconds"] < 5
    base.save_json(prefix.with_suffix(".encoding.json"), summary)
    print(json.dumps({"event": "prepared", "tag": prefix.name, **summary}), flush=True)


def checked_inputs(prefix):
    encoding = json.loads(prefix.with_suffix(".encoding.json").read_text())
    for field, path in (
        ("cnf_sha256", prefix.with_suffix(".cnf")),
        ("xor_sha256", prefix.with_suffix(".xor.json")),
        ("runner_sha256", Path(__file__)),
        ("base_encoder_sha256", Path(base.__file__)),
        ("source_parity_matrix_sha256", MATRIX),
    ):
        assert encoding[field] == base.file_hash(path), field
    return encoding


def worker(prefix):
    """The only native solve call, executed in the monitored child process."""
    import pycryptosat

    started, cpu_started = monotonic(), process_time()
    encoding = checked_inputs(prefix)
    assert version("pycryptosat") == PINNED_VERSION
    binary_sha256 = base.file_hash(Path(pycryptosat.__file__))
    assert binary_sha256 == PINNED_BINARY_SHA256
    variables, clauses = read_cnf(prefix.with_suffix(".cnf"))
    xors = json.loads(prefix.with_suffix(".xor.json").read_text())
    assert variables == 8064 and len(clauses) == 15133
    assert len(xors["rows"]) == 2352 and xors["rhs"] is True
    report = {"worker_pid": os.getpid(), "python_version": sys.version,
              "pycryptosat_version": PINNED_VERSION, "pycryptosat_binary_sha256": binary_sha256,
              "solver_threads": 1, "solver_time_limit_seconds": SECONDS,
              "variables": variables, "cnf_clauses": len(clauses), "xor_rows": len(xors["rows"]),
              "scope": encoding["scope"], "proof_enabled": False}
    solver = pycryptosat.Solver(verbose=3, time_limit=SECONDS, threads=1)
    for clause in clauses:
        solver.add_clause(clause)
    for row in xors["rows"]:
        solver.add_xor_clause(row, True)
    report["input_load_wall_seconds"] = monotonic() - started
    print(json.dumps({"event": "native_input_loaded", **report}), flush=True)
    solving, solving_cpu = monotonic(), process_time()
    status, model = solver.solve(time_limit=SECONDS)
    report.update({"solve_wall_seconds": monotonic() - solving,
                   "solve_cpu_seconds": process_time() - solving_cpu,
                   "native_status": "SAT" if status is True else "UNSAT" if status is False else "UNKNOWN"})
    if status is True:
        try:
            assert model is not None and len(model) > variables
            assert all(any(model[abs(v)] == (v > 0) for v in clause) for clause in clauses)
            assert all(sum(bool(model[v]) for v in row) % 2 == 1 for row in xors["rows"])
            with prefix.with_suffix(".witness").open("w") as witness:
                witness.write("s SATISFIABLE\n")
                for start in range(1, variables + 1, 128):
                    witness.write("v " + " ".join(str(v if model[v] else -v)
                                                  for v in range(start, min(start + 128, variables + 1))) + " 0\n")
            section, residual, cells, candidates, _ = base.geometry()
            verification = base.validate_witness(prefix, section, residual, cells, candidates)
            report["status"] = "SAT, independent global verification passed"
            report["global_validation"] = verification
            report["prepared_cnf_and_all_native_xors_verified"] = True
        except (AssertionError, OSError, ValueError, IndexError) as error:
            report["status"] = "SAT response, original input or independent global validation failed"
            report["validation_error"] = repr(error)
    elif status is False:
        report["status"] = "UNSAT solver response without independently checked proof; no nonexistence conclusion"
    else:
        report["status"] = "UNKNOWN; no existence or nonexistence conclusion"
    report.update({"worker_wall_seconds": monotonic() - started,
                   "worker_cpu_seconds": process_time() - cpu_started,
                   "worker_peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)})
    base.save_json(prefix.with_suffix(".worker-result.json"), report)
    print(json.dumps({"event": "native_finished", **report}), flush=True)


def process_memory(pids):
    """Bound each ps sample so a stalled sampler triggers worker shutdown."""
    output = subprocess.check_output(
        ["ps", "-o", "pid=,rss=,pcpu=", "-p", ",".join(map(str, pids))],
        text=True, timeout=0.5,
    )
    rows = []
    for line in output.splitlines():
        pid, rss, cpu = line.split()
        rows.append({"pid": int(pid), "rss_bytes": int(rss) * 1024,
                     "cpu_percent": float(cpu)})
    return rows


def terminate_and_reap(child):
    """Graceful shutdown has two short waits; the final fallback always reaps."""
    try:
        if child.poll() is None:
            child.send_signal(signal.SIGINT)
            try:
                child.wait(timeout=0.15)
            except subprocess.TimeoutExpired:
                child.terminate()
                try:
                    child.wait(timeout=0.15)
                except subprocess.TimeoutExpired:
                    child.kill()
    finally:
        if child.poll() is None:
            child.kill()
        child.wait()


def monitor(command, prefix):
    """Real PID/RSS watchdog; every launched worker is reaped on every exit."""
    started = monotonic()
    state = {"command": command, "started_utc": base.stamp(), "supervisor_pid": os.getpid(),
             "solver_time_limit_seconds": SECONDS, "external_stop_seconds": EXTERNAL_STOP_SECONDS,
             "outer_limit_seconds": OUTER_LIMIT_SECONDS,
             "memory_limit_bytes": base.MEMORY_LIMIT, "memory_stop_bytes": base.MEMORY_STOP}
    process_memory([os.getpid()])
    heartbeat = prefix.with_suffix(".heartbeat.json")
    with prefix.with_suffix(".log").open("w") as log:
        child = None
        peak_rss, last_sample, last_report, stop_reason = 0, -1, -15, None
        try:
            child = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
            state.update({"solver_pid": child.pid, "process_group": child.pid})
            base.save_json(heartbeat, state)
            print(json.dumps({"event": "started", **state}), flush=True)
            while child.poll() is None:
                elapsed = monotonic() - started
                if elapsed - last_sample >= 0.5:
                    last_sample = elapsed
                    try:
                        usage = process_memory([os.getpid(), child.pid])
                        rss = sum(row["rss_bytes"] for row in usage)
                        peak_rss = max(peak_rss, rss)
                        state["process_usage"] = usage
                        if rss >= base.MEMORY_STOP:
                            stop_reason = "memory_limit"
                    except (OSError, subprocess.SubprocessError, ValueError):
                        if child.poll() is None:
                            stop_reason = "memory_monitor_unavailable"
                    state.update({"elapsed_seconds": round(elapsed, 3),
                                  "peak_combined_rss_bytes": peak_rss, "updated_utc": base.stamp()})
                    base.save_json(heartbeat, state)
                if monotonic() - started >= EXTERNAL_STOP_SECONDS:
                    stop_reason = "external_wall_limit"
                if stop_reason:
                    terminate_and_reap(child)
                    break
                if elapsed - last_report >= 15:
                    last_report = elapsed
                    print(json.dumps({"event": "progress", "tag": prefix.name, "solver_pid": child.pid,
                                      "elapsed_seconds": round(elapsed, 3), "peak_combined_rss_bytes": peak_rss}), flush=True)
                sleep(0.05)
        except BaseException as error:
            state["supervisor_exception"] = repr(error)
            stop_reason = stop_reason or "supervisor_exception"
            raise
        finally:
            # Includes heartbeat I/O errors, KeyboardInterrupt, and any other
            # supervisor exception after Popen. No child may outlive this scope.
            if child is not None:
                terminate_and_reap(child)
                state.update({"return_code": child.returncode,
                              "elapsed_seconds": round(monotonic() - started, 3),
                              "finished_utc": base.stamp(), "peak_combined_rss_bytes": peak_rss,
                              "stop_reason": stop_reason, "solver_process_reaped": True})
                base.save_json(heartbeat, state)
    base.save_json(heartbeat, state)
    return state


def run(prefix):
    encoding = checked_inputs(prefix)
    result = monitor([sys.executable, str(Path(__file__).resolve()), "--worker", str(prefix)], prefix)
    worker_path = prefix.with_suffix(".worker-result.json")
    if worker_path.exists():
        result["native_worker"] = json.loads(worker_path.read_text())
        result["status"] = result["native_worker"]["status"]
        if result["native_worker"]["native_status"] == "UNKNOWN" and not result["stop_reason"]:
            result["stop_reason"] = "native_solver_returned_unknown"
    else:
        result["status"] = "UNKNOWN; worker stopped without a complete result; no existence or nonexistence conclusion"
        if not result["stop_reason"]:
            result["stop_reason"] = "worker_error"
    log = prefix.with_suffix(".log").read_text()
    result["native_gaussian_diagnostic_lines"] = [line for line in log.splitlines()
                                                  if line.startswith("c") and re.search(r"gauss|matrix|matrices|\[g[ ]|xor", line, re.I)]
    result.update({"experiment_scope": encoding["scope"], "proof_enabled": False,
                   "native_state_retained": False,
                   "checkpoint_limit": "No resumable native learned clauses, Gaussian state, or heuristic state is preserved after this worker exits. Prepared inputs are reproducible, not a search checkpoint."})
    result["artifacts"] = {}
    for suffix in (".cnf", ".xor.json", ".encoding.json", ".worker-result.json", ".witness", ".candidate.json", ".validation.json"):
        path = prefix.with_suffix(suffix)
        if path.exists():
            result["artifacts"][suffix[1:]] = {"path": str(path), "bytes": path.stat().st_size,
                                               "sha256": base.file_hash(path)}
    base.save_json(prefix.with_suffix(".result.json"), result)
    print(json.dumps({"event": "finished", "tag": prefix.name, "status": result["status"],
                      "return_code": result["return_code"], "stop_reason": result["stop_reason"],
                      "elapsed_seconds": result["elapsed_seconds"],
                      "peak_combined_rss_bytes": result["peak_combined_rss_bytes"],
                      "solver_pid": result["solver_pid"], "supervisor_pid": result["supervisor_pid"]}), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag")
    parser.add_argument("--run-prepared", action="store_true")
    parser.add_argument("--worker", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.worker:
        worker(args.worker)
        return
    if not args.tag or not re.fullmatch(r"[a-z0-9-]+", args.tag):
        parser.error("--tag must use lowercase ASCII letters, digits and hyphens")
    prefix = DATA / ("affine-cover-search-" + args.tag)
    if args.run_prepared:
        if any(prefix.with_suffix(suffix).exists() for suffix in (".log", ".heartbeat.json", ".result.json", ".worker-result.json")):
            parser.error("prefix was already run; one native solve call per prepared prefix")
        run(prefix)
    else:
        if any(DATA.glob(prefix.name + ".*")):
            parser.error("existing prefix; choose a fresh tag")
        def stop(*_):
            raise TimeoutError("Native input preparation exceeded its five-second guard")
        signal.signal(signal.SIGALRM, stop)
        signal.setitimer(signal.ITIMER_REAL, 5)
        try:
            prepare(prefix)
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)


if __name__ == "__main__":
    main()
