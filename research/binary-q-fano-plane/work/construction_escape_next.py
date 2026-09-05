"""Exact packing search in three general linear images of 314-plane seeds.

The field multiplier has order 127. The three donor packings are selected
simultaneously, with every line conflict retained and an equivalent sorting
network requiring at least 315 distinct planes.
"""

from __future__ import annotations

import argparse
from collections import Counter
import gzip
import hashlib
from itertools import combinations
import json
import os
from pathlib import Path
import resource
import shutil
import subprocess
import sys
import tempfile
import time

from construction_probe import Construction, profitable_subset
from finite_geometry import reduced_basis


def multiply(a, b):
    result = 0
    while b:
        if b & 1:
            result ^= a
        b >>= 1
        a <<= 1
        if a & 128:
            a ^= 0b10000011
    return result


class SortingCounter:
    """Equivalent AND/OR comparators, including simplification of false pads."""

    def __init__(self, count):
        self.variables = count
        self.clauses = []
        self.comparators = []
        width = 1 << (count-1).bit_length()
        values = list(range(1, count+1)) + [0] * (width-count)
        size = 2
        while size <= width:
            stride = size // 2
            while stride:
                for i in range(width):
                    j = i ^ stride
                    if j <= i:
                        continue
                    a, b = values[i], values[j]
                    high, low = self.compare(a, b)
                    self.comparators.append((a, b, high, low))
                    values[i], values[j] = ((high, low) if not (i & size)
                                            else (low, high))
                stride //= 2
            size *= 2
        self.outputs = values

    def compare(self, a, b):
        if a == b:
            return a, a
        if not a or not b:
            return a or b, 0
        high, low = self.variables+1, self.variables+2
        self.variables += 2
        self.clauses += [(-a, high), (-b, high), (a, b, -high),
                         (a, -low), (b, -low), (-a, -b, low)]
        return high, low

    def extend_assignment(self, selected):
        values = [False] * (self.variables+1)
        for i in selected:
            values[i] = True
        for a, b, high, low in self.comparators:
            maximum, minimum = values[a] or values[b], values[a] and values[b]
            values[high], values[low] = maximum, minimum
        assert not values[0]
        assert sum(values[i] for i in self.outputs) == len(selected)
        assert [values[i] for i in self.outputs] == sorted(
            [values[i] for i in self.outputs], reverse=True)
        return values


def check_counter():
    counter = SortingCounter(8)
    for mask in range(256):
        selected = [i+1 for i in range(8) if mask & (1 << i)]
        values = counter.extend_assignment(selected)
        assert all(any(values[abs(lit)] == (lit > 0) for lit in clause)
                   for clause in counter.clauses)
        assert values[counter.outputs[2]] == (len(selected) >= 3)
    # Independently exhaust the exact six-clause comparator relation.
    clauses = [(-1, 3), (-2, 3), (1, 2, -3), (1, -4), (2, -4), (-1, -2, 4)]
    for mask in range(16):
        truth = [False] + [bool(mask & (1 << i)) for i in range(4)]
        valid = all(any(truth[abs(lit)] == (lit > 0) for lit in clause) for clause in clauses)
        assert valid == (truth[3] == (truth[1] or truth[2])
                         and truth[4] == (truth[1] and truth[2]))


def pair_check(construction, left, right):
    selected = set(left)
    owner = {line: block for block in selected
             for line in construction.geometry.plane_lines[block]}
    candidates = sorted(set(right)-selected)
    neighborhoods = [{owner[line] for line in construction.geometry.plane_lines[block]
                      if line in owner} for block in candidates]
    added_indices, removed = profitable_subset(neighborhoods)
    added = [candidates[i] for i in added_indices]
    result = sorted((selected-set(removed)) | set(added))
    assert len(result) == 314+len(added)-len(removed)
    return len(added)-len(removed), result


def cpu_seconds():
    return sum(resource.getrusage(who).ru_utime + resource.getrusage(who).ru_stime
               for who in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN))


def run_monitored(command, log, seconds):
    """One solver process; stop before combined resident memory reaches 1 GB."""
    start = time.monotonic()
    peak = 0
    stop_reason = None
    monitor_error = None
    try:
        preflight = subprocess.run(["ps", "-o", "rss=", "-p", str(os.getpid())],
                                   text=True, capture_output=True, check=False)
        monitor_available = preflight.returncode == 0 and bool(preflight.stdout.strip())
    except OSError as error:
        monitor_available = False
        monitor_error = str(error)
    if not monitor_available:
        log.write_text("Resource-monitor preflight failed; no child process launched.\n")
        return None, {"elapsed_wall_seconds": time.monotonic()-start,
                      "sampled_combined_peak_rss_bytes": 0,
                      "monitor_stop_reason": "resident_memory_monitor_preflight_failed",
                      "monitor_error": monitor_error, "child_launched": False}
    with log.open("w") as stream:
        process = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT)
        try:
            while True:
                try:
                    returncode = process.wait(timeout=0.5)
                    break
                except subprocess.TimeoutExpired:
                    usage = subprocess.run(["ps", "-o", "rss=", "-p", str(process.pid)],
                                           text=True, capture_output=True, check=False)
                    if usage.returncode and process.poll() is None:
                        stop_reason = "resident_memory_monitor_unavailable"
                    rss = int(usage.stdout.strip() or 0) * 1024
                    own_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
                    if sys.platform != "darwin":
                        own_rss *= 1024
                    peak = max(peak, rss+own_rss)
                    if not stop_reason and peak >= 900_000_000:
                        stop_reason = "resident_memory_limit"
                    elif not stop_reason and time.monotonic()-start > seconds+1:
                        stop_reason = "wall_time_limit"
                    if stop_reason:
                        break
        except Exception as error:
            stop_reason = "resource_monitor_exception"
            monitor_error = str(error)
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
            returncode = process.returncode
    return returncode, {"elapsed_wall_seconds": time.monotonic()-start,
                        "sampled_combined_peak_rss_bytes": peak,
                        "monitor_stop_reason": stop_reason,
                        "monitor_error": monitor_error, "child_launched": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=int, default=45)
    parser.add_argument("--proof-seconds", type=int, default=8)
    parser.add_argument("--seed-indices", type=int, nargs=3, default=[0, 1, 2])
    parser.add_argument("--powers", type=int, nargs=3, default=[0, 1, 7])
    args = parser.parse_args()
    started, cpu_started = time.monotonic(), cpu_seconds()
    check_counter()
    output = Path(__file__).parent / "data"
    temporary = Path(tempfile.mkdtemp(prefix="construction-escape-next-", dir="/tmp"))
    prefix = output / "construction-escape-next-singer-three"
    construction = Construction()
    powers = [1]
    for _ in range(126):
        powers.append(multiply(powers[-1], 2))
    assert len(set(powers)) == 127 and multiply(powers[-1], 2) == 1
    scalars = [powers[e % 127] for e in args.powers]
    assert len(set(scalars)) == 3
    parts, sources = [], []
    for seed, exponent, scalar in zip(args.seed_indices, args.powers, scalars):
        source = output / f"construction-residual-orbit{seed}-k34.json"
        data = json.loads(source.read_text())
        transformed = [construction.index(tuple(multiply(scalar, x) for x in basis))
                       for basis in data["blocks"]]
        assert construction.verify(transformed)["block_count"] == 314
        parts.append(transformed)
        sources.append({"path": source.name, "sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
                        "exponent": exponent, "scalar": scalar,
                        "linear_map_columns": [multiply(scalar, 1 << i) for i in range(7)],
                        "image_of_127": multiply(scalar, 127)})
    pairs = []
    best = parts[0]
    for i, j in combinations(range(3), 2):
        gain, mixed = pair_check(construction, parts[i], parts[j])
        pairs.append({"parts": [i, j], "exact_gain_over_314": gain,
                      "union_size": len(set(parts[i]) | set(parts[j]))})
        if len(mixed) > len(best):
            best = mixed
    report = {"scope": "All packings in the union of the three specified Singer multiplier images",
              "field_polynomial_binary": "10000011", "multiplier_order": 127,
              "sources": sources, "pair_checks": pairs,
              "counter_validation": {"eight_input_exhaustive_assignments": 256,
                                       "comparator_truth_table_assignments": 16},
              "temporary_directory": str(temporary)}
    if len(best) > 314:
        report["status"] = "POSITIVE_PAIR_EXCHANGE"
    else:
        candidates = sorted(set().union(*map(set, parts)))
        variable = {block: i+1 for i, block in enumerate(candidates)}
        by_line = [[] for _ in construction.geometry.line_basis]
        memberships = {block: sum(1 << i for i, part in enumerate(parts) if block in part)
                       for block in candidates}
        for block in candidates:
            for line in construction.geometry.plane_lines[block]:
                by_line[line].append(variable[block])
        assert max(map(len, by_line)) <= 3
        conflicts = [(-a, -b) for through in by_line for a, b in combinations(through, 2)]
        assert len(set(conflicts)) == len(conflicts)
        exclusive = [tuple(variable[block] for block in candidates if memberships[block] == 1 << i)
                     for i in range(3)]
        counter = SortingCounter(len(candidates))
        for part in parts:
            values = counter.extend_assignment([variable[block] for block in part])
            assert not values[counter.outputs[314]]
        arbitrary = counter.extend_assignment(range(1, 316))
        assert arbitrary[counter.outputs[314]]
        clauses = conflicts + exclusive + counter.clauses + [(counter.outputs[314],)]
        cnf, model, log = prefix.with_suffix(".cnf"), prefix.with_suffix(".model"), prefix.with_suffix(".log")
        proof = temporary / "proof.drat"
        cnf.write_text(f"p cnf {counter.variables} {len(clauses)}\n"
                       + "".join(" ".join(map(str, clause)) + " 0\n" for clause in clauses))
        report.update({"candidate_count": len(candidates), "conflict_pair_count": len(conflicts),
                       "line_candidate_degree_histogram": dict(Counter(map(len, by_line))),
                       "membership_histogram": dict(Counter(memberships.values())),
                       "exclusive_part_clause_lengths": list(map(len, exclusive)),
                       "variable_count": counter.variables, "clause_count": len(clauses),
                       "candidate_plane_indices": candidates,
                       "cnf_sha256": hashlib.sha256(cnf.read_bytes()).hexdigest(),
                       "threshold": 315})
        print(json.dumps({k: report[k] for k in ("pair_checks", "candidate_count", "conflict_pair_count",
                                                "variable_count", "clause_count")}), flush=True)
        code, run = run_monitored(["cadical", "--sat", "-t", str(args.seconds), "-w", str(model),
                                    str(cnf), str(proof)], log, args.seconds)
        report["solver"] = {"returncode": code, **run}
        report["status"] = "SAT" if code == 10 else "UNSAT_UNCHECKED" if code == 20 else "UNKNOWN"
        if code == 10:
            positive = {int(value) for line in model.read_text().splitlines() if line.startswith("v ")
                        for value in line.split()[1:] if int(value) > 0}
            best = [block for block in candidates if variable[block] in positive]
            assert len(best) >= 315
        elif code == 20:
            check_log = prefix.with_suffix(".check.log")
            check_code, check = run_monitored(["drat-trim", str(cnf), str(proof)],
                                              check_log, args.proof_seconds)
            verified = check_code == 0 and "s VERIFIED" in check_log.read_text()
            report["proof_check"] = {"returncode": check_code, "verified": verified, **check}
            if verified:
                report["status"] = "UNSAT_VERIFIED"
                retained = prefix.with_suffix(".drat.gz")
                with proof.open("rb") as raw_stream, retained.open("wb") as target:
                    with gzip.GzipFile(filename="", mode="wb", fileobj=target, mtime=0) as compressed_stream:
                        shutil.copyfileobj(raw_stream, compressed_stream, 1024*1024)
                with proof.open("rb") as stream:
                    raw_hash = hashlib.file_digest(stream, "sha256").hexdigest()
                with retained.open("rb") as stream:
                    compressed_hash = hashlib.file_digest(stream, "sha256").hexdigest()
                with gzip.open(retained, "rb") as stream:
                    assert hashlib.file_digest(stream, "sha256").hexdigest() == raw_hash
                report["retained_proof"] = {"path": retained.name,
                    "uncompressed_bytes": proof.stat().st_size, "compressed_bytes": retained.stat().st_size,
                    "uncompressed_sha256": raw_hash, "compressed_sha256": compressed_hash}
    report["verification"] = construction.verify(best)
    report["blocks"] = [list(construction.geometry.plane_basis[i]) for i in best]
    report["is_complete_design"] = report["verification"]["is_complete_design"]
    report["elapsed_wall_seconds"] = time.monotonic()-started
    report["total_process_cpu_seconds"] = cpu_seconds()-cpu_started
    report["peak_single_process_rss_bytes"] = max(resource.getrusage(who).ru_maxrss for who in
        (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN)) * (1 if sys.platform == "darwin" else 1024)
    prefix.with_suffix(".json").write_text(json.dumps(report, indent=2)+"\n")
    print(json.dumps({k: v for k, v in report.items() if k not in ("blocks", "candidate_plane_indices")}, indent=2))


if __name__ == "__main__":
    main()
