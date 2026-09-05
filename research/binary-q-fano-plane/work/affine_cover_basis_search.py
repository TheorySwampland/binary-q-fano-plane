"""Sparse original-row XOR basis plus one bounded matrix-initialization probe.

The 1737 selected equations span all 2352 original augmented cover rows.
All selected rows still have weight16 and RHS True. This batch permits only
one conflict / one second of native solving, with a two-second outer budget;
it does not automatically continue into the previously proposed 30s search.
"""

from __future__ import annotations

import argparse
from collections import Counter
from importlib.metadata import version
import json
import os
from pathlib import Path
import re
import resource
import shutil
import signal
import sys
from time import monotonic, process_time

import affine_cover_search as runtime
from affine_obstruction import bits
import affine_search as base


DATA = Path(__file__).resolve().parent / "data"
SOURCE_PREFIX = DATA / "affine-cover-search-native-30"
RUNTIME_SHA256 = "c072a540df153d5a87fc6167df6efafc697c299245eef23a09558bc7321d00fb"


class ProbeLimit(Exception):
    pass


def select_original_basis(rows):
    """Greedy independent ORIGINAL rows, with each full row's basis expansion."""
    pivots, selected, expansions = {}, [], [None] * len(rows)
    order = list(range(336, 2352)) + list(range(336))
    for index in order:
        row, rhs, combination = rows[index], 1, 0
        while row:
            lead = row.bit_length() - 1
            if lead not in pivots:
                position = len(selected)
                selected.append(index)
                pivots[lead] = row, rhs, combination ^ (1 << position)
                expansions[index] = 1 << position
                break
            old, old_rhs, old_combination = pivots[lead]
            row, rhs = row ^ old, rhs ^ old_rhs
            combination ^= old_combination
        if not row:
            assert rhs == 0
            expansions[index] = combination
    assert len(pivots) == len(selected) == 1737
    assert sum(index >= 336 for index in selected) == 1631
    assert sum(index < 336 for index in selected) == 106
    original_basis = [rows[index] for index in selected]
    assert all(row.bit_count() == 16 for row in original_basis)
    for index, source in enumerate(expansions):
        actual = 0
        for j in bits(source):
            actual ^= original_basis[j]
        assert actual == rows[index] and source.bit_count() % 2 == 1
    return selected, expansions, sorted(pivots)


def prepare(prefix):
    started, cpu_started = monotonic(), process_time()
    assert base.file_hash(Path(runtime.__file__)) == RUNTIME_SHA256
    old_encoding = runtime.checked_inputs(SOURCE_PREFIX)
    matrix = json.loads(runtime.MATRIX.read_text())
    cells = matrix["row_variables"]
    assert len(cells) == 2352 and matrix["variables"] == 5376 and matrix["all_right_sides"] is True
    rows = [sum(1 << (variable - 1) for variable in cell) for cell in cells]
    assert all(row.bit_count() == 16 for row in rows)
    selected, expansions, pivots = select_original_basis(rows)
    certificate = {
        "source_matrix_sha256": base.file_hash(runtime.MATRIX),
        "selected_original_row_indices": selected,
        "selected_original_row_count": 1737,
        "selected_row_type_count": {"direction": 106, "external_pair": 1631},
        "row_index_convention": "Zero-based original matrix rows: direction0..335, external-pair336..2351.",
        "combination_encoding": "Bit j selects original row selected_original_row_indices[j], including its RHS one.",
        "all_original_row_combination_hex": [hex(source) for source in expansions],
        "echelon_leading_variables": [lead + 1 for lead in pivots],
        "all_2352_augmented_row_identities_checked": True,
        "selected_original_rows_are_independent": True,
    }
    certificate_path = prefix.with_suffix(".basis-certificate.json")
    certificate_path.write_text(json.dumps(certificate, separators=(",", ":")) + "\n")
    xor_path = prefix.with_suffix(".xor.json")
    xor_path.write_text(json.dumps({"variables": 5376, "rows": [cells[index] for index in selected],
                                    "rhs": True}, separators=(",", ":")) + "\n")
    cnf_path = prefix.with_suffix(".cnf")
    shutil.copyfile(SOURCE_PREFIX.with_suffix(".cnf"), cnf_path)
    assert base.file_hash(cnf_path) == old_encoding["cnf_sha256"]
    encoding = {
        "scope": "Exact fixed-section full extension formulation using the same 336 direction EO and translation gauge CNF, plus 1737 independent original cover XOR rows equivalent to all 2352 augmented rows.",
        "variables": 8064, "cnf_clauses": 15133, "primary_variables": 5376,
        "native_xor_rows": 1737, "native_xor_weight_histogram": {"16": 1737},
        "all_native_xor_right_sides": True,
        "source_matrix_sha256": base.file_hash(runtime.MATRIX),
        "source_encoding_sha256": base.file_hash(SOURCE_PREFIX.with_suffix(".encoding.json")),
        "basis_certificate_sha256": base.file_hash(certificate_path),
        "cnf_sha256": base.file_hash(cnf_path), "cnf_bytes": cnf_path.stat().st_size,
        "xor_sha256": base.file_hash(xor_path), "xor_bytes": xor_path.stat().st_size,
        "runner_sha256": base.file_hash(Path(__file__)), "stable_runtime_sha256": RUNTIME_SHA256,
        "base_geometry_sha256": base.file_hash(Path(base.__file__)),
        "pycryptosat_version": runtime.PINNED_VERSION,
        "pycryptosat_binary_sha256": runtime.PINNED_BINARY_SHA256,
        "probe_conflict_limit": 1, "probe_native_seconds": 1,
        "probe_external_seconds": 2, "automatic_30_second_search": False,
        "preparation_cpu_seconds": round(process_time() - cpu_started, 6),
        "preparation_wall_seconds": round(monotonic() - started, 6),
        "preparation_peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024),
    }
    assert encoding["preparation_cpu_seconds"] < 5
    base.save_json(prefix.with_suffix(".encoding.json"), encoding)
    print(json.dumps({"event": "prepared", "tag": prefix.name, **encoding}), flush=True)


def checked_inputs(prefix):
    encoding = json.loads(prefix.with_suffix(".encoding.json").read_text())
    for key, path in (
        ("source_matrix_sha256", runtime.MATRIX),
        ("source_encoding_sha256", SOURCE_PREFIX.with_suffix(".encoding.json")),
        ("basis_certificate_sha256", prefix.with_suffix(".basis-certificate.json")),
        ("cnf_sha256", prefix.with_suffix(".cnf")),
        ("xor_sha256", prefix.with_suffix(".xor.json")),
        ("runner_sha256", Path(__file__)),
        ("stable_runtime_sha256", Path(runtime.__file__)),
        ("base_geometry_sha256", Path(base.__file__)),
    ):
        assert encoding[key] == base.file_hash(path), key
    assert encoding["stable_runtime_sha256"] == RUNTIME_SHA256
    return encoding


def worker(prefix, output_prefix):
    import pycryptosat

    started, cpu_started = monotonic(), process_time()
    encoding = checked_inputs(prefix)
    assert version("pycryptosat") == runtime.PINNED_VERSION
    assert base.file_hash(Path(pycryptosat.__file__)) == runtime.PINNED_BINARY_SHA256
    variables, clauses = runtime.read_cnf(prefix.with_suffix(".cnf"))
    xors = json.loads(prefix.with_suffix(".xor.json").read_text())
    all_rows = json.loads(runtime.MATRIX.read_text())["row_variables"]
    assert variables == 8064 and len(clauses) == 15133
    assert len(xors["rows"]) == 1737 and xors["rhs"] is True and len(all_rows) == 2352
    solver = pycryptosat.Solver(verbose=3, threads=1, time_limit=1, confl_limit=1)
    for clause in clauses:
        solver.add_clause(clause)
    for row in xors["rows"]:
        solver.add_xor_clause(row, True)
    report = {"worker_pid": os.getpid(), "scope": encoding["scope"], "probe_only": True,
              "solver_threads": 1, "native_time_limit_seconds": 1, "native_conflict_limit": 1,
              "variables": variables, "cnf_clauses": len(clauses), "native_xor_rows": 1737,
              "input_load_wall_seconds": monotonic() - started, "proof_enabled": False,
              "pycryptosat_version": runtime.PINNED_VERSION,
              "pycryptosat_binary_sha256": runtime.PINNED_BINARY_SHA256}
    print(json.dumps({"event": "probe_input_loaded", **report}), flush=True)
    solving, solving_cpu = monotonic(), process_time()
    status, model = solver.solve(time_limit=1, confl_limit=1)
    report.update({"native_status": "SAT" if status is True else "UNSAT" if status is False else "UNKNOWN",
                   "solve_wall_seconds": monotonic() - solving, "solve_cpu_seconds": process_time() - solving_cpu})
    if status is True:
        try:
            assert model is not None and len(model) > variables
            assert all(any(model[abs(v)] == (v > 0) for v in clause) for clause in clauses)
            assert all(sum(bool(model[v]) for v in row) % 2 == 1 for row in all_rows)
            with output_prefix.with_suffix(".witness").open("w") as witness:
                witness.write("s SATISFIABLE\n")
                for start in range(1, variables + 1, 128):
                    witness.write("v " + " ".join(str(v if model[v] else -v)
                                                   for v in range(start, min(start + 128, variables + 1))) + " 0\n")
            section, residual, cells, candidates, _ = base.geometry()
            validation = base.validate_witness(output_prefix, section, residual, cells, candidates)
            report.update({"status": "SAT, all original rows and global381-block verification passed",
                           "all_original_2352_xors_verified": True, "global_validation": validation})
        except (AssertionError, OSError, ValueError, IndexError) as error:
            report.update({"status": "SAT response, original model or global verification failed",
                           "validation_error": repr(error)})
    elif status is False:
        report["status"] = "UNSAT response without an independently checked proof; no nonexistence conclusion"
    else:
        report["status"] = "UNKNOWN bounded initialization diagnostic; no existence or nonexistence conclusion"
    report.update({"worker_wall_seconds": monotonic() - started,
                   "worker_cpu_seconds": process_time() - cpu_started,
                   "worker_peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)})
    base.save_json(output_prefix.with_suffix(".worker-result.json"), report)
    print(json.dumps({"event": "probe_native_finished", **report}), flush=True)


def probe(prefix):
    encoding = checked_inputs(prefix)
    output_prefix = prefix.with_name(prefix.name + "-probe")
    if any(DATA.glob(output_prefix.name + ".*")):
        raise ValueError("Probe prefix already exists; this batch permits only one probe")
    command = [sys.executable, str(Path(__file__).resolve()), "--worker-input", str(prefix),
               "--worker-output", str(output_prefix)]
    old_constants = runtime.SECONDS, runtime.EXTERNAL_STOP_SECONDS, runtime.OUTER_LIMIT_SECONDS
    old_handler = signal.getsignal(signal.SIGALRM)
    runtime.SECONDS, runtime.EXTERNAL_STOP_SECONDS, runtime.OUTER_LIMIT_SECONDS = 1, 1, 2
    def interrupt(*_):
        raise ProbeLimit("1.5-second supervisor alarm; remaining outer budget reserved for child cleanup")
    signal.signal(signal.SIGALRM, interrupt)
    signal.setitimer(signal.ITIMER_REAL, 1.5)
    try:
        try:
            result = runtime.monitor(command, output_prefix)
        except ProbeLimit:
            result = json.loads(output_prefix.with_suffix(".heartbeat.json").read_text())
            result["stop_reason"] = "probe_supervisor_alarm"
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old_handler)
        runtime.SECONDS, runtime.EXTERNAL_STOP_SECONDS, runtime.OUTER_LIMIT_SECONDS = old_constants
    worker_path = output_prefix.with_suffix(".worker-result.json")
    if worker_path.exists():
        result["native_worker"] = json.loads(worker_path.read_text())
        result["status"] = result["native_worker"]["status"]
        if result["native_worker"]["native_status"] == "UNKNOWN" and not result["stop_reason"]:
            result["stop_reason"] = "native_probe_returned_unknown"
    else:
        result["status"] = "UNKNOWN; worker stopped without completed initialization diagnostic"
    log = output_prefix.with_suffix(".log").read_text()
    use_counts = list(map(int, re.findall(r"^c\s+\[matrix\]\s+Using\s+(\d+)\s+matrices\b", log, re.M)))
    good_ids = list(map(int, re.findall(r"^c\s+\[matrix\]\s+Good\s+matrix\s+(\d+)", log, re.M)))
    used_records = [{"matrix_id": int(index), "rows": int(rows), "columns": int(columns)}
                    for index, rows, columns in re.findall(
                        r"^c\s+\[matrix\]\s+Good\s+matrix\s+(\d+)[ \t]+(\d+)[ \t]+x[ \t]*(\d+)", log, re.M)]
    skipped_shapes = [list(map(int, pair)) for pair in re.findall(r"^c \[matrix\] UNused matrix\s+(\d+) x (\d+)", log, re.M | re.I)]
    initialized = list(map(int, re.findall(r"^c\s+\[gauss\]\s+initialized\s+matrix\s+(\d+)", log, re.M)))
    result.update({"probe_only": True, "automatic_30_second_search": False,
                   "prepared_encoding_sha256": base.file_hash(prefix.with_suffix(".encoding.json")),
                   "basis_certificate_sha256": encoding["basis_certificate_sha256"],
                   "gaussian_activity": {"matrix_use_counts": use_counts,
                                         "selected_matrix_ids": good_ids,
                                         "used_matrix_records_with_uninterrupted_shape_lines": used_records,
                                         "shape_limit": "The first Good matrix line can be interrupted by SLS diagnostics; preserve matrix ID, initialization reports, and the raw log even when that shape is absent here.",
                                         "skipped_matrix_shapes": skipped_shapes,
                                         "positive_matrix_use_reported": any(use_counts),
                                         "initialized_matrix_ids": initialized,
                                         "positive_initialization_reported": bool(initialized),
                                         "row_cap_message": "Too many rows in matrix" in log,
                                         "column_cap_message": "Too many columns in matrix" in log},
                   "matrix_diagnostic_lines": [line for line in log.splitlines()
                                               if line.startswith("c") and re.search(r"matrix|matrices|gauss", line, re.I)],
                   "proof_enabled": False, "native_state_retained": False,
                   "checkpoint_limit": "Only prepared inputs and diagnostic logs remain; no native search state or learned clauses are retained."})
    base.save_json(output_prefix.with_suffix(".result.json"), result)
    print(json.dumps({"event": "probe_finished", "tag": output_prefix.name,
                      "status": result["status"], "elapsed_seconds": result["elapsed_seconds"],
                      "peak_combined_rss_bytes": result["peak_combined_rss_bytes"],
                      "gaussian_activity": result["gaussian_activity"]}), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", default="30")
    parser.add_argument("--probe-prepared", action="store_true")
    parser.add_argument("--worker-input", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--worker-output", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.worker_input:
        assert args.worker_output
        worker(args.worker_input, args.worker_output)
        return
    if not re.fullmatch(r"[a-z0-9-]+", args.tag):
        parser.error("--tag must use lowercase letters, digits and hyphens")
    prefix = DATA / ("affine-cover-basis-" + args.tag)
    if args.probe_prepared:
        probe(prefix)
    else:
        if any(DATA.glob(prefix.name + ".*")):
            parser.error("Prepared prefix exists; preserve it")
        def stop(*_):
            raise TimeoutError("Basis preparation exceeded its five-second guard")
        signal.signal(signal.SIGALRM, stop)
        signal.setitimer(signal.ITIMER_REAL, 5)
        try:
            prepare(prefix)
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)


if __name__ == "__main__":
    main()
