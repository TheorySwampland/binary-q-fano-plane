"""Bounded, logged SAT comparison for one explicit affine extension problem.

The SAT model is exact for the fixed 45-block hyperplane section. Timeouts and
resource stops are not nonexistence results. Completed UNSAT proofs are checked;
SAT models go through finite_geometry.verify_blocks, independently of the CNF.
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations, product
import json
from math import ceil, isqrt
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
from time import monotonic, sleep

from independent_probe import SEEDS, all_lines, candidate_section, dot
from finite_geometry import reduced_basis, verify_blocks


DATA = Path(__file__).resolve().parent / "data"
MEMORY_LIMIT = 1_000_000_000
MEMORY_STOP = 950_000_000
PROOF_LIMIT = 250_000_000


def stamp():
    return datetime.now(timezone.utc).isoformat()


def save_json(path, value):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    temporary.replace(path)


def file_hash(path):
    digest = sha256()
    with path.open("rb") as source:
        while chunk := source.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


class CNF:
    def __init__(self, path=None, initial_variables=0):
        self.variables = initial_variables
        self.clauses = 0
        self.path = path
        self.memory = [] if path is None else None
        self.body_path = path.with_suffix(".cnf.body") if path else None
        self.body = self.body_path.open("w") if path else None

    def new(self):
        self.variables += 1
        return self.variables

    def add(self, literals):
        clause = tuple(literals)
        assert all(type(x) is int and x and abs(x) <= self.variables for x in clause)
        self.clauses += 1
        if self.body:
            self.body.write(" ".join(map(str, clause)) + " 0\n")
        else:
            self.memory.append(clause)

    def finish(self):
        if self.body:
            self.body.close()
            with self.path.open("w") as target, self.body_path.open() as source:
                target.write(f"p cnf {self.variables} {self.clauses}\n")
                shutil.copyfileobj(source, target)
            self.body_path.unlink()
        return {"variables": self.variables, "clauses": self.clauses}


def exactly_one(cnf, xs, encoding):
    assert xs
    cnf.add(xs)
    if len(xs) == 1:
        return
    if encoding == "pairwise":
        for x, y in combinations(xs, 2):
            cnf.add((-x, -y))
    elif encoding == "ladder":
        ss = [cnf.new() for _ in xs[:-1]]
        cnf.add((-xs[0], ss[0]))
        for i in range(1, len(xs) - 1):
            cnf.add((-xs[i], ss[i]))
            cnf.add((-ss[i - 1], ss[i]))
            cnf.add((-xs[i], -ss[i - 1]))
        cnf.add((-xs[-1], -ss[-1]))
    elif encoding == "product":
        width = isqrt(len(xs) - 1) + 1
        height = ceil(len(xs) / width)
        rows = [cnf.new() for _ in range(height)]
        cols = [cnf.new() for _ in range(width)]
        for i, x in enumerate(xs):
            cnf.add((-x, rows[i // width]))
            cnf.add((-x, cols[i % width]))
        for x, y in combinations(rows, 2):
            cnf.add((-x, -y))
        for x, y in combinations(cols, 2):
            cnf.add((-x, -y))
    else:
        raise ValueError(encoding)


def exactly_k(cnf, xs, k):
    assert 0 <= k <= len(xs)
    for subset in combinations(xs, k + 1):
        cnf.add(tuple(-x for x in subset))
    for subset in combinations(xs, len(xs) - k + 1):
        cnf.add(subset)


def self_test():
    checked = Counter()
    for encoding in ("pairwise", "ladder", "product"):
        for n in range(1, 7):
            cnf = CNF(initial_variables=n)
            exactly_one(cnf, list(range(1, n + 1)), encoding)
            for inputs in product((False, True), repeat=n):
                satisfiable = False
                for extra in product((False, True), repeat=cnf.variables - n):
                    values = (False,) + inputs + extra
                    if all(any(values[abs(x)] == (x > 0) for x in clause) for clause in cnf.memory):
                        satisfiable = True
                        break
                assert satisfiable == (sum(inputs) == 1)
                checked[encoding] += 1
    for n in range(0, 11):
        cnf = CNF(initial_variables=n)
        k = n // 2
        exactly_k(cnf, list(range(1, n + 1)), k)
        for inputs in product((False, True), repeat=n):
            values = (False,) + inputs
            holds = all(any(values[abs(x)] == (x > 0) for x in clause) for clause in cnf.memory)
            assert holds == (sum(inputs) == k)
            checked["balanced_cardinality"] += 1
    return dict(checked)


def geometry():
    section = candidate_section(SEEDS[0])
    residual = sorted(
        (line for line in all_lines() if not any(line <= b for b in section)),
        key=lambda line: tuple(sorted(line)),
    )
    assert len(residual) == 336
    cells = [[] for _ in range(2352)]
    pair_index = {pair: 336 + j for j, pair in enumerate(combinations(range(64), 2))}
    candidates = []
    by_line = []
    for j, line in enumerate(residual):
        cosets = sorted(
            {frozenset({x} | {x ^ d for d in line}) for x in range(64)},
            key=lambda a: tuple(sorted(a)),
        )
        assert len(cosets) == 16
        by_line.append(cosets)
        for affine in cosets:
            variable = len(candidates) + 1
            candidates.append((j, affine))
            cells[j].append(variable)
            for pair in combinations(sorted(affine), 2):
                cells[pair_index[pair]].append(variable)
    assert len(candidates) == 5376 and all(len(cell) == 16 for cell in cells)
    return section, residual, cells, candidates, by_line


def translation_gauge(cnf, residual, cells, by_line, normalization):
    if normalization == "none":
        return {"normalization": "none", "clauses": 0}
    cnf.add((cells[0][0],))
    assert 0 in by_line[0][0]
    if normalization == "one":
        return {"normalization": "one", "clauses": 1}
    first = residual[0] | {0}
    second = next(j for j, line in enumerate(residual) if not (line & residual[0]))
    canonical = []
    for j, affine in enumerate(by_line[second]):
        images = [
            tuple(sorted(x ^ t for x in affine))
            for t in first
        ]
        if tuple(sorted(affine)) == min(images):
            canonical.append(j)
        else:
            cnf.add((-cells[second][j],))
    assert len(canonical) == 4
    # All 256 choices for the first two directions have exactly one
    # translation satisfying both normalization conditions.
    for initial in by_line[0]:
        for other in by_line[second]:
            good = 0
            for t in initial:
                shifted = frozenset(x ^ t for x in other)
                good += by_line[second].index(shifted) in canonical
            assert good == 1
    return {
        "normalization": "full",
        "clauses": 13,
        "second_direction_index": second,
        "second_direction": sorted(residual[second]),
        "allowed_second_coset_indices": canonical,
        "checked_translation_orbits": 256,
    }


def fourier_balance(cnf, section, residual, cells, by_line):
    start_vars, start_clauses = cnf.variables, cnf.clauses
    signs = {}
    for j, line in enumerate(residual):
        for a in range(1, 64):
            if any(dot(a, x) for x in line):
                continue
            z = signs[a, j] = cnf.new()
            yes, no = [], []
            for variable, affine in zip(cells[j], by_line[j]):
                value = dot(a, min(affine))
                assert all(dot(a, x) == value for x in affine)
                cnf.add((-variable, z if value else -z))
                (yes if value else no).append(variable)
            assert len(yes) == len(no) == 8
            cnf.add((-z, *yes))
            cnf.add((z, *no))
    row_sizes = Counter()
    rows = 0
    for a in range(1, 64):
        contained = [b for b in section if all(dot(a, x) == 0 for x in b)]
        assert len(contained) == 5
        for d in range(1, 64):
            if dot(a, d):
                continue
            variables = [signs[a, j] for j, line in enumerate(residual) if d in line and (a, j) in signs]
            target = 5 - sum(d in b for b in contained)
            assert len(variables) == 2 * target
            exactly_k(cnf, variables, target)
            row_sizes[len(variables)] += 1
            rows += 1
    assert len(signs) == 5040 and rows == 1953
    return {
        "variables_added": cnf.variables - start_vars,
        "clauses_added": cnf.clauses - start_clauses,
        "integer_balance_rows": rows,
        "row_size_histogram": dict(sorted(row_sizes.items())),
    }


def build(prefix, mode, normalization):
    section, residual, cells, candidates, by_line = geometry()
    path = prefix.with_suffix(".cnf")
    cnf = CNF(path, 5376)
    eo_mode = mode.removesuffix("-fourier")
    for cell in cells:
        exactly_one(cnf, cell, eo_mode)
    eo_stats = {"variables": cnf.variables, "clauses": cnf.clauses}
    gauge = translation_gauge(cnf, residual, cells, by_line, normalization)
    fourier = fourier_balance(cnf, section, residual, cells, by_line) if mode.endswith("-fourier") else None
    summary = cnf.finish()
    summary.update({
        "mode": mode,
        "normalization": gauge,
        "seed": list(SEEDS[0]),
        "section_bases": [list(reduced_basis(b, 6)) for b in section],
        "primary_variables": 5376,
        "exactly_one_objects": 2352,
        "exactly_one_component": eo_stats,
        "fourier_component": fourier,
        "cnf_sha256": file_hash(path),
        "cnf_bytes": path.stat().st_size,
        "runner_sha256": file_hash(Path(__file__)),
    })
    save_json(prefix.with_suffix(".encoding.json"), summary)
    return summary, (section, residual, cells, candidates)


def process_memory(pids):
    output = subprocess.check_output(
        ["ps", "-o", "pid=,rss=,pcpu=", "-p", ",".join(map(str, pids))],
        text=True,
    )
    rows = []
    for line in output.splitlines():
        pid, rss, cpu = line.split()
        rows.append({"pid": int(pid), "rss_bytes": int(rss) * 1024, "cpu_percent": float(cpu)})
    return rows


def run_monitored(command, prefix, seconds, proof=None):
    log_path = prefix.with_suffix(".log")
    heartbeat = prefix.with_suffix(".heartbeat.json")
    started = monotonic()
    state = {
        "command": command,
        "started_utc": stamp(),
        "wall_seconds": seconds,
        "supervisor_pid": os.getpid(),
        "memory_limit_bytes": MEMORY_LIMIT,
        "memory_stop_bytes": MEMORY_STOP,
        "proof_limit_bytes": PROOF_LIMIT,
    }
    # Probe access before launching; do not run without working RSS monitoring.
    process_memory([os.getpid()])
    with log_path.open("w") as log:
        process = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
        state["solver_pid"] = process.pid
        state["process_group"] = process.pid
        save_json(heartbeat, state)
        print(json.dumps({"event": "started", **state}), flush=True)
        peak_rss, last_report, last_sample = 0, -15, -1
        stop_reason = None
        while process.poll() is None:
            elapsed = monotonic() - started
            proof_bytes = proof.stat().st_size if proof and proof.exists() else 0
            if elapsed - last_sample >= 0.5:
                last_sample = elapsed
                try:
                    usage = process_memory([process.pid, os.getpid()])
                    rss = sum(row["rss_bytes"] for row in usage)
                    peak_rss = max(peak_rss, rss)
                    state["process_usage"] = usage
                    if rss >= MEMORY_STOP:
                        stop_reason = "memory_limit"
                except (subprocess.SubprocessError, ValueError):
                    if process.poll() is None:
                        stop_reason = "memory_monitor_unavailable"
                state.update({
                    "elapsed_seconds": round(elapsed, 3),
                    "peak_combined_rss_bytes": peak_rss,
                    "proof_bytes": proof_bytes,
                    "updated_utc": stamp(),
                })
                save_json(heartbeat, state)
            if proof_bytes > PROOF_LIMIT:
                stop_reason = "proof_size_limit"
            if elapsed > seconds + 3:
                stop_reason = "external_wall_limit"
            if stop_reason:
                state["stop_reason"] = stop_reason
                process.send_signal(signal.SIGINT)
                try:
                    process.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    process.terminate()
                    try:
                        process.wait(timeout=2)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait()
                break
            if elapsed - last_report >= 15:
                last_report = elapsed
                print(json.dumps({
                    "event": "progress", "tag": prefix.name,
                    "solver_pid": process.pid,
                    "elapsed_seconds": round(elapsed, 3),
                    "peak_combined_rss_bytes": peak_rss,
                    "proof_bytes": proof_bytes,
                }), flush=True)
            sleep(0.1)
        state.update({
            "return_code": process.wait(),
            "elapsed_seconds": round(monotonic() - started, 3),
            "finished_utc": stamp(),
            "peak_combined_rss_bytes": peak_rss,
            "proof_bytes": proof.stat().st_size if proof and proof.exists() else 0,
            "stop_reason": stop_reason,
        })
    save_json(heartbeat, state)
    return state


def statistics(log):
    result = {}
    for name in ("conflicts", "decisions", "propagations", "restarts", "learned", "fixed", "eliminated"):
        # One space selects top-level counters, excluding indented walk,
        # sweep and other component counters that reuse these names.
        matches = re.findall(r"^c " + name + r":\s+([0-9]+)", log, flags=re.M)
        if matches:
            result[name] = int(matches[-1])
    result["status_lines"] = re.findall(r"^s .*$", log, flags=re.M)
    return result


def validate_witness(prefix, section, residual, cells, candidates):
    """Persist an independent global check of a completed SAT witness."""
    witness = prefix.with_suffix(".witness").read_text()
    if "s SATISFIABLE" not in witness:
        raise ValueError("SAT exit code without a SAT witness status")
    chosen = {
        int(v) for line in witness.splitlines() if line.startswith("v ")
        for v in line.split()[1:] if int(v) > 0
    }
    if not all(sum(v in chosen for v in cell) == 1 for cell in cells):
        raise ValueError("SAT witness does not satisfy the original exact cover")
    blocks = [list(reduced_basis(b)) for b in section]
    for variable, (j, affine) in enumerate(candidates, 1):
        if variable in chosen:
            blocks.append(list(reduced_basis(set(residual[j]) | {64 | x for x in affine})))
    validation = verify_blocks(blocks)
    save_json(prefix.with_suffix(".candidate.json"), {"blocks": blocks})
    save_json(prefix.with_suffix(".validation.json"), validation)
    if not validation["valid"]:
        raise ValueError("Independent global verifier rejected the SAT model")
    return validation


def review_result(path):
    """Recheck persisted diagnostics without launching another SAT search."""
    result = json.loads(path.read_text())
    prefix = path.with_name(path.name.removesuffix(".result.json"))
    result["statistics"] = statistics(prefix.with_suffix(".log").read_text())
    witness_path = prefix.with_suffix(".witness")
    witness = witness_path.read_text() if witness_path.exists() else ""
    result["statistics"]["status_lines"] += re.findall(r"^s .*$", witness, flags=re.M)
    if result["return_code"] == 10:
        try:
            section, residual, cells, candidates, _ = geometry()
            validate_witness(prefix, section, residual, cells, candidates)
            result["status"] = "SAT, independent global verification passed"
        except (OSError, ValueError, AssertionError) as error:
            result["status"] = "SAT response, witness missing or verification failed"
            result["validation_error"] = repr(error)
    elif result["return_code"] == 20 and "verified" not in result["status"].lower():
        result["status"] = "UNSAT solver response, no independently checked proof"
    elif result["return_code"] == 0 and not result["stop_reason"]:
        result["stop_reason"] = "solver_wall_limit"
    save_json(path, result)
    return result


def restore_checkpoint(result_path, prefix):
    """Reinsert extension clauses without claiming a new UNSAT certificate."""
    record = json.loads(result_path.read_text())
    if record["return_code"] not in (0, 10) or record.get("stop_reason") in (
        "memory_limit", "memory_monitor_unavailable", "proof_size_limit", "external_wall_limit",
    ):
        raise ValueError("Checkpoint was not written by a normal completed solver call")
    paths = {}
    for kind in ("cnf", "simplified_cnf", "extension_stack"):
        item = record["artifacts"][kind]
        path = Path(item["path"])
        if path.stat().st_size != item["bytes"] or file_hash(path) != item["sha256"]:
            raise ValueError(f"Checkpoint artifact mismatch: {kind}")
        paths[kind] = path
    with paths["cnf"].open() as source:
        header = next(line for line in source if line.startswith("p cnf "))
    cnf = CNF(prefix.with_suffix(".cnf"), int(header.split()[2]))
    remaining_count = 0
    with paths["simplified_cnf"].open() as source:
        pending, declared = [], None
        for line in source:
            if line.startswith("c") or not line.strip():
                continue
            if line.startswith("p"):
                fields = line.split()
                if fields[:2] != ["p", "cnf"]:
                    raise ValueError("Invalid simplified DIMACS header")
                declared = int(fields[3])
                cnf.variables = max(cnf.variables, int(fields[2]))
                continue
            for literal in map(int, line.split()):
                if literal:
                    pending.append(literal)
                else:
                    cnf.add(pending)
                    remaining_count += 1
                    pending = []
        if pending or declared != remaining_count:
            raise ValueError("Incomplete simplified DIMACS file")
    restored_count = 0
    with paths["extension_stack"].open() as source:
        for line in source:
            if line.startswith("c") or not line.strip():
                continue
            values = list(map(int, line.split()))
            if values.count(0) != 2 or values[-1] != 0:
                raise ValueError("Malformed CaDiCaL extension record")
            cnf.add(values[:values.index(0)])
            restored_count += 1
    metadata = cnf.finish()
    metadata.update({
        "source_result": str(result_path),
        "source_artifact_hashes": {kind: record["artifacts"][kind]["sha256"] for kind in paths},
        "remaining_clauses": remaining_count,
        "extension_clauses_restored": restored_count,
        "cnf_sha256": file_hash(prefix.with_suffix(".cnf")),
        "cnf_bytes": prefix.with_suffix(".cnf").stat().st_size,
        "certificate_scope": "No new UNSAT claim; an original-CNF proof bridge remains necessary.",
        "state_limit": "Restores clauses, not redundant learned clauses or search heuristic state.",
    })
    save_json(prefix.with_suffix(".restore.json"), metadata)
    return metadata


def solve(prefix, seconds, geometry_data, proof_enabled):
    section, residual, cells, candidates = geometry_data
    cnf = prefix.with_suffix(".cnf")
    proof = prefix.with_suffix(".drat") if proof_enabled else None
    witness = prefix.with_suffix(".witness")
    simplified = prefix.with_suffix(".simplified.cnf")
    extension = prefix.with_suffix(".extension")
    command = [
        "cadical", "--report", "--stats", "--no-colors",
        "-t", str(seconds), "-w", str(witness),
        "-o", str(simplified), "-e", str(extension), str(cnf),
    ]
    if proof:
        command.append(str(proof))
    result = run_monitored(command, prefix, seconds, proof)
    log = prefix.with_suffix(".log").read_text()
    witness_text = witness.read_text() if witness.exists() else ""
    result["statistics"] = statistics(log)
    result["statistics"]["status_lines"] += re.findall(r"^s .*$", witness_text, flags=re.M)
    result["status"] = "unknown; no existence or nonexistence conclusion"
    if result["return_code"] == 10:
        try:
            validate_witness(prefix, section, residual, cells, candidates)
            result["status"] = "SAT, independent global verification passed"
        except (OSError, ValueError, AssertionError) as error:
            result["status"] = "SAT response, witness missing or verification failed"
            result["validation_error"] = repr(error)
    elif result["return_code"] == 20:
        assert "s UNSATISFIABLE" in (witness_text + log)
        result["status"] = "UNSAT solver response, not yet certified"
        if proof:
            check_prefix = prefix.with_name(prefix.name + "-check")
            check = run_monitored(
                ["drat-trim", str(cnf), str(proof), "-t", "600"],
                check_prefix, 600,
            )
            check_log = check_prefix.with_suffix(".log").read_text()
            result["proof_check"] = check
            if check["return_code"] == 0 and "s VERIFIED" in check_log:
                result["status"] = "UNSAT, DRAT independently verified for this fixed section"
    elif result["return_code"] == 0 and not result["stop_reason"]:
        result["stop_reason"] = "solver_wall_limit"
    result["artifacts"] = {}
    for kind, path in (
        ("cnf", cnf), ("proof", proof), ("witness", witness),
        ("simplified_cnf", simplified), ("extension_stack", extension),
    ):
        if path and path.exists():
            result["artifacts"][kind] = {
                "path": str(path), "bytes": path.stat().st_size,
                "sha256": file_hash(path),
            }
    result["checkpoint_limit"] = (
        "Simplified CNF plus extension stack retain an equivalent residual "
        "problem, not the learned-clause database or search heuristic state. "
        "Any resumed SAT model must be reconstructed and globally verified."
    )
    save_json(prefix.with_suffix(".result.json"), result)
    print(json.dumps({"event": "finished", "tag": prefix.name, **result}), flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("pairwise", "ladder", "product", "product-fourier", "pairwise-fourier"), default="product")
    parser.add_argument("--normalization", choices=("none", "one", "full"), default="full")
    parser.add_argument("--seconds", type=int, default=30)
    parser.add_argument("--tag")
    parser.add_argument("--review-result", type=Path)
    parser.add_argument("--restore-checkpoint", type=Path)
    parser.add_argument("--generate-only", action="store_true")
    parser.add_argument("--no-proof", action="store_true")
    args = parser.parse_args()
    if args.review_result:
        print(json.dumps(review_result(args.review_result), sort_keys=True), flush=True)
        return
    if not args.tag:
        parser.error("--tag is required except with --review-result")
    if not 1 <= args.seconds <= 600:
        parser.error("--seconds must be between 1 and 600")
    if not re.fullmatch(r"[a-z0-9-]+", args.tag):
        parser.error("--tag must contain only lowercase ASCII letters, digits and hyphens")
    prefix = DATA / ("affine-" + args.tag)
    if any(DATA.glob(prefix.name + ".*")):
        parser.error("tag already exists; use a fresh tag to preserve evidence")
    if args.restore_checkpoint:
        if not args.generate_only:
            parser.error("--restore-checkpoint currently requires --generate-only")
        print(json.dumps(restore_checkpoint(args.restore_checkpoint, prefix), sort_keys=True), flush=True)
        return
    tests = self_test()
    encoding, data = build(prefix, args.mode, args.normalization)
    print(json.dumps({"event": "built", "tag": prefix.name, "encoder_self_test": tests, **encoding}), flush=True)
    if not args.generate_only:
        solve(prefix, args.seconds, data, not args.no_proof)


if __name__ == "__main__":
    main()
