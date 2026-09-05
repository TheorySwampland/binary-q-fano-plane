"""One short official-CLI probe with explicit Gaussian matrix limits.

Reuse the certified 1737 original-row basis and unchanged direction-EO CNF.
The CLI receives extended DIMACS x-lines directly. This script never starts
a 30-second search; it tests initialization with tiny CPU/conflict budgets.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import resource
import signal
import sys
from time import monotonic, process_time

import affine_cover_basis_search as basis
import affine_cover_search as runtime
import affine_search as base


DATA = Path(__file__).resolve().parent / "data"
SOURCE = DATA / "affine-cover-basis-30"
BINARY = Path("/private/tmp/binary-q-fano-cms-cli-5.14.7-arm64/cryptominisat5")
BINARY_SHA256 = "b215aa202caf7ac0f172e940fe5c85b35709d53c9d77e3363d79ca453a8e4c3a"
ARCHIVE = Path("/private/tmp/cryptominisat5-v5.14.7-mac-arm64.tar.gz")
ARCHIVE_SHA256 = "3e410ed5bf9c030494a94b9a55682e605d25785fb074b80079ea9bc6c203b1cb"
ARCHIVE_URL = "https://github.com/msoos/cryptominisat/releases/download/release%2Fv5.14.7/cryptominisat5-v5.14.7-mac-arm64.tar.gz"


class OuterStop(Exception):
    pass


def read_extended(path):
    clauses, xors, variables, declared = [], [], None, None
    for line in path.read_text().splitlines():
        if not line or line.startswith("c"):
            continue
        if line.startswith("p"):
            fields = line.split()
            assert fields[:2] == ["p", "cnf"]
            variables, declared = map(int, fields[2:])
            continue
        is_xor = line.startswith("x")
        values = list(map(int, (line[1:] if is_xor else line).split()))
        assert values[-1] == 0 and all(0 < abs(v) <= variables for v in values[:-1])
        if is_xor:
            assert all(v > 0 for v in values[:-1])
            xors.append(values[:-1])
        else:
            clauses.append(values[:-1])
    assert declared == len(clauses) + len(xors)
    return variables, clauses, xors


def write_extended(path, variables, clauses, xors):
    """Write positive-literal RHS-one XORs and verify the complete roundtrip."""
    with path.open("w") as target:
        target.write(f"p cnf {variables} {len(clauses) + len(xors)}\n")
        for clause in clauses:
            target.write(" ".join(map(str, clause)) + " 0\n")
        for row in xors:
            target.write("x" + " ".join(map(str, row)) + " 0\n")
    assert read_extended(path) == (variables, clauses, xors)
    return {"variables": variables, "ordinary_clauses": len(clauses), "xor_rows": len(xors),
            "constraint_count": len(clauses) + len(xors), "bytes": path.stat().st_size,
            "sha256": base.file_hash(path)}


def prepare(prefix):
    started, cpu_started = monotonic(), process_time()
    source_encoding = basis.checked_inputs(SOURCE)
    assert base.file_hash(BINARY) == BINARY_SHA256
    assert base.file_hash(ARCHIVE) == ARCHIVE_SHA256
    variables, clauses = runtime.read_cnf(SOURCE.with_suffix(".cnf"))
    xor_record = json.loads(SOURCE.with_suffix(".xor.json").read_text())
    xors = xor_record["rows"]
    assert xor_record["rhs"] is True and len(xors) == 1737
    path = prefix.with_suffix(".cnf")
    write_extended(path, variables, clauses, xors)
    encoding = {
        "scope": source_encoding["scope"], "probe_only": True,
        "variables": variables, "ordinary_cnf_clauses": len(clauses),
        "native_xor_rows": len(xors), "extended_dimacs_constraint_count": len(clauses) + len(xors),
        "native_xor_semantics": "x-prefixed positive-literal DIMACS rows, terminated by0, mean XOR=True.",
        "independent_roundtrip_matches_source_cnf_and_all_selected_xors": True,
        "source_encoding_sha256": base.file_hash(SOURCE.with_suffix(".encoding.json")),
        "source_basis_certificate_sha256": source_encoding["basis_certificate_sha256"],
        "source_full_parity_matrix_sha256": source_encoding["source_matrix_sha256"],
        "source_cnf_sha256": source_encoding["cnf_sha256"],
        "source_xor_sha256": source_encoding["xor_sha256"],
        "extended_dimacs_sha256": base.file_hash(path), "extended_dimacs_bytes": path.stat().st_size,
        "runner_sha256": base.file_hash(Path(__file__)),
        "stable_monitor_sha256": base.file_hash(Path(runtime.__file__)),
        "basis_checker_sha256": base.file_hash(Path(basis.__file__)),
        "binary_path": str(BINARY), "binary_sha256": BINARY_SHA256,
        "tool_version": "5.14.7", "tool_commit": "3c8e228e8a48e41276e8ab039f763daa08d61161",
        "official_archive_url": ARCHIVE_URL, "official_archive_sha256": ARCHIVE_SHA256,
        "official_archive_bytes": ARCHIVE.stat().st_size,
        "maxmatrixrows": 2000, "maxmatrixcols": 6000, "autodisablegauss": False,
        "solver_threads": 1, "native_cpu_limit_seconds": 1, "native_conflict_budget": 1,
        "outer_budget_seconds": 2, "proof_enabled": False,
        "preparation_cpu_seconds": round(process_time() - cpu_started, 6),
        "preparation_wall_seconds": round(monotonic() - started, 6),
    }
    assert encoding["variables"] == 8064 and encoding["ordinary_cnf_clauses"] == 15133
    assert encoding["extended_dimacs_constraint_count"] == 16870
    base.save_json(prefix.with_suffix(".encoding.json"), encoding)
    print(json.dumps({"event": "prepared", "tag": prefix.name, **encoding}), flush=True)


def checked_inputs(prefix):
    encoding = json.loads(prefix.with_suffix(".encoding.json").read_text())
    basis.checked_inputs(SOURCE)
    for key, path in (
        ("source_encoding_sha256", SOURCE.with_suffix(".encoding.json")),
        ("source_basis_certificate_sha256", SOURCE.with_suffix(".basis-certificate.json")),
        ("source_full_parity_matrix_sha256", runtime.MATRIX),
        ("source_cnf_sha256", SOURCE.with_suffix(".cnf")),
        ("source_xor_sha256", SOURCE.with_suffix(".xor.json")),
        ("extended_dimacs_sha256", prefix.with_suffix(".cnf")),
        ("runner_sha256", Path(__file__)),
        ("stable_monitor_sha256", Path(runtime.__file__)),
        ("basis_checker_sha256", Path(basis.__file__)),
        ("binary_sha256", BINARY),
    ):
        assert base.file_hash(path) == encoding[key], key
    return encoding


def matrix_diagnostics(log, expected_shape=(1736, 5348)):
    lines = log.splitlines()
    use_counts = list(map(int, re.findall(r"^c\s+\[matrix\]\s+Using\s+(\d+)\s+matrices\b", log, re.M)))
    initialized = list(map(int, re.findall(r"^c\s+\[gauss\]\s+initialized\s+matrix\s+(\d+)", log, re.M)))
    selected = []
    for i, line in enumerate(lines):
        match = re.match(r"^c\s+\[matrix\]\s+Good\s+matrix\s+(\d+)", line)
        if not match:
            continue
        record = {"matrix_id": int(match.group(1)), "source_line": i + 1}
        # The first shape can follow an interposed SLS diagnostic. Stop before
        # the next matrix report and retain every literal source line used.
        nearby = [line[match.end():]]
        for following in lines[i + 1:i + 4]:
            if re.match(r"^c\s+\[matrix\]", following):
                break
            nearby.append(following)
        shape = re.search(r"\b(\d+)[ \t]+x[ \t]+(\d+)\b", "\n".join(nearby))
        if shape:
            record.update(rows=int(shape.group(1)), columns=int(shape.group(2)))
        record["literal_shape_context"] = nearby
        selected.append(record)
    intended = [item for item in selected if (item.get("rows"), item.get("columns")) == expected_shape
                and item["matrix_id"] in initialized]
    return {"matrix_use_counts": use_counts, "selected_matrices": selected,
            "initialized_matrix_ids": initialized,
            "expected_matrix_shape": list(expected_shape),
            "expected_matrix_selected_and_initialized": bool(intended),
            "positive_matrix_use_reported": any(use_counts),
            "row_cap_message": "Too many rows in matrix" in log,
            "column_cap_message": "Too many columns in matrix" in log}


def verify_sat(prefix, dump_path):
    text = dump_path.read_text()
    lines = text.splitlines()
    assert lines and lines[0].strip() == "SAT"
    assignment = list(map(int, " ".join(lines[1:]).split()))
    assert assignment[-1] == 0
    assignment = assignment[:-1]
    assert all(0 < abs(v) <= 8064 for v in assignment)
    assert len({abs(v) for v in assignment}) == len(assignment)
    positive = {v for v in assignment if v > 0}
    all_rows = json.loads(runtime.MATRIX.read_text())["row_variables"]
    assert all(sum(v in positive for v in row) % 2 == 1 for row in all_rows)
    with prefix.with_suffix(".witness").open("w") as target:
        target.write("s SATISFIABLE\n")
        for start in range(0, len(assignment), 128):
            target.write("v " + " ".join(map(str, assignment[start:start + 128])) + " 0\n")
    section, residual, cells, candidates, _ = base.geometry()
    return base.validate_witness(prefix, section, residual, cells, candidates)


def run_monitored_cli(command, prefix, native_seconds, outer_seconds):
    """Reusable stable monitor with a cleanup margin and no preexisting alarm."""
    assert native_seconds > 0 and outer_seconds >= 2
    assert signal.getitimer(signal.ITIMER_REAL)[0] == 0
    old_constants = runtime.SECONDS, runtime.EXTERNAL_STOP_SECONDS, runtime.OUTER_LIMIT_SECONDS
    old_handler = signal.getsignal(signal.SIGALRM)
    runtime.SECONDS, runtime.EXTERNAL_STOP_SECONDS, runtime.OUTER_LIMIT_SECONDS = native_seconds, outer_seconds - 1, outer_seconds
    def interrupt(*_):
        raise OuterStop("CLI probe supervisor alarm; remaining outer budget reserved for cleanup")
    signal.signal(signal.SIGALRM, interrupt)
    signal.setitimer(signal.ITIMER_REAL, outer_seconds - 0.5)
    try:
        try:
            result = runtime.monitor(command, prefix)
        except OuterStop:
            result = json.loads(prefix.with_suffix(".heartbeat.json").read_text())
            result["stop_reason"] = "cli_probe_supervisor_alarm"
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old_handler)
        runtime.SECONDS, runtime.EXTERNAL_STOP_SECONDS, runtime.OUTER_LIMIT_SECONDS = old_constants
    return result


def probe(prefix):
    encoding = checked_inputs(prefix)
    for suffix in (".log", ".heartbeat.json", ".result.json", ".cli-result"):
        if prefix.with_suffix(suffix).exists():
            raise ValueError("This prepared prefix was already probed")
    command = [str(BINARY), "--threads", "1", "--verb", "3", "--maxtime", "1",
               "--maxconfl", "1", "--maxmatrixrows", "2000", "--maxmatrixcols", "6000",
               "--autodisablegauss", "0", "--dumpresult", str(prefix.with_suffix(".cli-result")),
               str(prefix.with_suffix(".cnf"))]
    result = run_monitored_cli(command, prefix, native_seconds=1, outer_seconds=2)
    log = prefix.with_suffix(".log").read_text()
    result["gaussian_activity"] = matrix_diagnostics(log)
    result["reported_conflict_counts"] = list(map(int, re.findall(r"^c conflicts\s*:\s*(\d+)", log, re.M)))
    result["status"] = "UNKNOWN bounded CLI initialization probe; no existence or nonexistence conclusion"
    dump_path = prefix.with_suffix(".cli-result")
    dump = dump_path.read_text() if dump_path.exists() else ""
    if result["return_code"] == 10 or dump.startswith("SAT\n"):
        try:
            result["global_validation"] = verify_sat(prefix, dump_path)
            result["status"] = "SAT, all original cover rows and independent global381-block verification passed"
        except (AssertionError, OSError, ValueError, IndexError) as error:
            result.update(status="SAT response, independent validation failed", validation_error=repr(error))
    elif result["return_code"] == 20 or dump.startswith("UNSAT"):
        result["status"] = "UNSAT response without an independently checked proof; no nonexistence conclusion"
    units = 1 if sys.platform == "darwin" else 1024
    supervisor_peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * units
    child_peak = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss * units
    result.update({"probe_only": True, "automatic_large_search": False,
                   "prepared_encoding_sha256": base.file_hash(prefix.with_suffix(".encoding.json")),
                   "binary_sha256": BINARY_SHA256, "proof_enabled": False,
                   "supervisor_peak_rss_bytes": supervisor_peak,
                   "maximum_reaped_child_peak_rss_bytes": child_peak,
                   "supervisor_plus_solver_peak_upper_bound_bytes": supervisor_peak + child_peak,
                   "memory_note": "Sum of separate process high-water marks is a conservative bound for supervisor plus solver, not a simultaneous measured peak; reaped-child maximum also includes ps sampler children.",
                   "native_state_retained": False})
    base.save_json(prefix.with_suffix(".result.json"), result)
    print(json.dumps({"event": "cli_probe_finished", "tag": prefix.name, "status": result["status"],
                      "elapsed_seconds": result["elapsed_seconds"],
                      "gaussian_activity": result["gaussian_activity"],
                      "supervisor_plus_solver_peak_upper_bound_bytes": result["supervisor_plus_solver_peak_upper_bound_bytes"]}), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", default="init")
    parser.add_argument("--probe-prepared", action="store_true")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-z0-9-]+", args.tag):
        parser.error("--tag must use lowercase letters, digits and hyphens")
    prefix = DATA / ("affine-cover-cli-" + args.tag)
    if args.probe_prepared:
        probe(prefix)
    else:
        if any(DATA.glob(prefix.name + ".*")):
            parser.error("Prepared prefix exists; preserve it")
        prepare(prefix)


if __name__ == "__main__":
    main()
