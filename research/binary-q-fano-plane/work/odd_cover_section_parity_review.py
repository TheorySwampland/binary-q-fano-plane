"""One bounded independent audit of the explicit section's saved parity data.

Only Python's standard library is imported.  The geometry, row construction,
and low-variable-pivot elimination are independent of the generating modules.
Run once with ``uv run --no-project <this-file>`` from the repository root.
"""

import hashlib
import json
from pathlib import Path
import resource
import signal
import sys
import time


ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "data/odd-cover-section-parity.json"
SECTION = ROOT / "data/odd-cover-section-construction.json"
OUTPUT = ROOT / "data/odd-cover-section-parity-review.json"
CPU_LIMIT = 0.5
MEMORY_LIMIT = 100_000_000
WIDTH = 1344
COEFFICIENT_MASK = (1 << WIDTH) - 1


def stop(*_):
    raise TimeoutError("The one-shot audit CPU guard fired; do not rerun")


def checkpoint():
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if sys.platform != "darwin":
        peak *= 1024
    assert peak < MEMORY_LIMIT, ("memory limit", peak)
    assert time.process_time() < CPU_LIMIT, "CPU limit"
    return peak


def span(basis):
    points = {0}
    for vector in basis:
        assert isinstance(vector, int) and 0 < vector < 64
        points |= {point ^ vector for point in tuple(points)}
    return frozenset(points)


def dot(left, right):
    return (left & right).bit_count() & 1


def digest_rows(rows):
    digest = hashlib.sha256()
    for row in rows:
        digest.update(row.to_bytes(326, "little"))
    return digest.hexdigest()


def check_system(rows, claim):
    # Put the constant last and pivot on the least variable bit, opposite to
    # the source generator's greatest-bit augmented elimination.
    pivots = {}
    for original in reversed(rows):
        row = (original >> 1) | ((original & 1) << WIDTH)
        while row:
            low = row & -row
            if low not in pivots:
                pivots[low] = row
                break
            row ^= pivots[low]
    contradiction = (1 << WIDTH) in pivots
    coefficient_rank = len(pivots) - int(contradiction)
    assert claim["coefficient_rank"] == coefficient_rank
    assert claim["augmented_rank"] == len(pivots)
    assert claim["consistent"] is (not contradiction)
    assert not contradiction
    assignment = 0
    for low in sorted(pivots, reverse=True):
        row = pivots[low]
        if ((row & assignment).bit_count() & 1) != (row >> WIDTH):
            assignment |= low
    saved = int(claim["particular_original_assignment_hex"], 16)
    assert 0 <= saved <= COEFFICIENT_MASK
    assert 0 <= assignment <= COEFFICIENT_MASK
    for row in rows:
        assert ((row >> 1) & saved).bit_count() & 1 == row & 1
        assert ((row >> 1) & assignment).bit_count() & 1 == row & 1
    digest = digest_rows(rows)
    assert digest == claim["ordered_augmented_rows_sha256"]
    checkpoint()
    return {
        "rows": len(rows),
        "coefficient_rank": coefficient_rank,
        "augmented_rank": len(pivots),
        "consistent": True,
        "saved_assignment_checked_on_every_row": True,
        "independent_assignment_checked_on_every_row": True,
        "independent_particular_assignment_hex": hex(assignment),
        "ordered_augmented_rows_sha256": digest,
    }


def main():
    if OUTPUT.exists():
        raise FileExistsError("The audit is one-shot; existing output is preserved")
    # ITIMER_PROF counts process CPU; the margin also covers report writing.
    signal.signal(signal.SIGPROF, stop)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, 0.48 - time.process_time()))
    signal.signal(signal.SIGALRM, stop)
    signal.alarm(3)
    resource.setrlimit(resource.RLIMIT_CPU, (1, 1))
    started, cpu_started = time.monotonic(), time.process_time()
    raw = INPUT.read_bytes()
    saved = json.loads(raw)
    section_raw = SECTION.read_bytes()
    source = json.loads(section_raw)
    assert hashlib.sha256(section_raw).hexdigest() == saved["input_sha256"]
    assert hashlib.sha256((ROOT / "odd_cover_section_parity.py").read_bytes()).hexdigest() == saved["source_sha256"]
    for filename, digest in saved["dependencies"].items():
        assert Path(filename).name == filename
        assert hashlib.sha256((ROOT / filename).read_bytes()).hexdigest() == digest

    blocks = [span(basis) - {0} for basis in source["blocks"]]
    assert len(blocks) == len(set(blocks)) == 45
    assert all(len(block) == 7 for block in blocks)
    assert all(sum(point in block for block in blocks) == 5 for point in range(1, 64))
    all_lines = sorted({tuple(sorted((left, right, left ^ right)))
                        for left in range(1, 64) for right in range(left + 1, 64)})
    assert len(all_lines) == 651
    covered = set()
    for block in blocks:
        internal = {tuple(sorted((left, right, left ^ right)))
                    for left in block for right in block if left < right}
        assert len(internal) == 7 and not (covered & internal)
        covered.update(internal)
    assert len(covered) == 315
    residual = [line for line in all_lines if line not in covered]
    assert len(residual) == 336
    directions = saved["residual_directions"]
    assert [tuple(item["nonzero_points"]) for item in directions] == residual
    for line, item in zip(residual, directions):
        assert span(line[:2]) == frozenset((0,) + line)
        extra = item["complement_basis"]
        assert len(extra) == 4
        assert len(span(extra)) == 16
        assert len(span(list(line[:2]) + extra)) == 64
    assert saved["variables"] == WIDTH
    assert saved["rows_each_family"] == 1953
    checkpoint()

    # For each nonzero functional a, construct its kernel and the residual
    # directions inside it.  Contributions are assembled by point incidence,
    # without the generator's stored global incidence pattern.
    kernels = [frozenset()] + [frozenset(point for point in range(1, 64)
                                         if not dot(a, point)) for a in range(1, 64)]
    direction_masks = [0] * 64
    contributions = [[0] * 336 for _ in range(64)]
    parity_rows, histogram = [], {}
    for a in range(1, 64):
        flat = kernels[a]
        assert len(flat) == 31
        internal_blocks = [block for block in blocks if block <= flat]
        assert len(internal_blocks) == 5
        coefficients, lengths = [0] * 64, [0] * 64
        for j, line in enumerate(residual):
            if not dot(a, line[0]) and not dot(a, line[1]):
                direction_masks[a] |= 1 << j
                character = sum(dot(a, vector) << i
                                for i, vector in enumerate(directions[j]["complement_basis"]))
                assert character
                value = character << (4 * j + 1)
                contributions[a][j] = value
                for point in line:
                    coefficients[point] ^= value
                    lengths[point] += 1
        for point in sorted(flat):
            target = 5 - sum(point in block for block in internal_blocks)
            assert lengths[point] == 2 * target
            histogram[str(lengths[point])] = histogram.get(str(lengths[point]), 0) + 1
            parity_rows.append(coefficients[point] | (target & 1))
    assert len(parity_rows) == 1953
    assert histogram == saved["point_row_direction_count_histogram"]
    assert parity_rows == [int(row, 16) for row in saved["ordered_parity_augmented_rows_hex"]]
    checkpoint()

    geometric_rows = []
    for annihilator in all_lines:
        a, b, c = annihilator
        flat = kernels[a] & kernels[b]
        assert len(flat) == 15 and flat <= kernels[c]
        inside = direction_masks[a] & direction_masks[b]
        internal_count = sum(block <= flat for block in blocks)
        assert internal_count in (0, 1)
        assert inside.bit_count() == 20 - 4 * internal_count
        values = [0, 0, 0]
        while inside:
            low = inside & -inside
            j = low.bit_length() - 1
            inside ^= low
            values[0] ^= contributions[a][j]
            values[1] ^= contributions[b][j]
            values[2] ^= contributions[c][j]
        assert values[0] ^ values[1] == values[2]
        geometric_rows.extend(values)
    assert len(geometric_rows) == 1953
    assert geometric_rows == [int(row, 16) for row in saved["ordered_geometric_augmented_rows_hex"]]
    checkpoint()
    systems = {
        "parity": check_system(parity_rows, saved["parity"]),
        "geometric": check_system(geometric_rows, saved["geometric"]),
        "combined": check_system(parity_rows + geometric_rows, saved["combined"]),
    }
    assert [systems[name]["coefficient_rank"] for name in systems] == [733, 440, 811]
    assert WIDTH - systems["combined"]["coefficient_rank"] == saved["combined_free_bits"] == 533
    peak = checkpoint()
    report = {
        "status": "PASS: independent full-row reconstruction and reverse-pivot audit",
        "scope": "Only the saved explicit regular 45-block section's linear necessary conditions",
        "input_sha256": hashlib.sha256(raw).hexdigest(),
        "section_sha256": hashlib.sha256(section_raw).hexdigest(),
        "review_source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "generator_imported": False,
        "independent_span_and_complete_line_enumeration": True,
        "source_and_dependency_hashes_checked": True,
        "regular_section_blocks": 45,
        "point_degree": 5,
        "ambient_lines": 651,
        "covered_lines": 315,
        "residual_directions_and_complements_checked": 336,
        "ordered_original_rows_reconstructed": 3906,
        "elimination": "reverse row order; least variable bit pivot; constant last",
        "systems": systems,
        "variables": WIDTH,
        "combined_free_bits": 533,
        "point_row_direction_count_histogram": histogram,
        "cpu_seconds_including_imports_at_report": time.process_time(),
        "audit_cpu_seconds_at_report": time.process_time() - cpu_started,
        "wall_seconds_at_report": time.monotonic() - started,
        "peak_rss_bytes": peak,
        "cpu_limit_seconds": CPU_LIMIT,
        "peak_rss_limit_bytes": MEMORY_LIMIT,
        "cpu_guard": "ITIMER_PROF at total process CPU 0.48 seconds; RLIMIT_CPU backup",
        "memory_guard": "Process RSS high-water assertions at every stage; inputs and matrices are only a few MB",
        "initialization_failure_record": "odd-cover-section-parity-review.initialization-failure.json",
        "actual_audit_runs": 1,
        "solver_called": False,
        "global_cover_checked": False,
        "complete_design_found": False,
    }
    OUTPUT.write_text(json.dumps(report, indent=2) + "\n")
    checkpoint()
    print(json.dumps({"status": report["status"], "ranks": [733, 440, 811],
                      "combined_free_bits": 533, "total_cpu_seconds": time.process_time(),
                      "peak_rss_bytes": checkpoint()}))
    signal.setitimer(signal.ITIMER_PROF, 0)
    signal.alarm(0)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.alarm(0)
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        if sys.platform != "darwin":
            peak *= 1024
        failure = {
            "status": "FAIL: one actual audit stopped; no automatic rerun",
            "error_type": type(error).__name__,
            "error": str(error),
            "total_cpu_seconds": time.process_time(),
            "peak_rss_bytes": peak,
            "actual_audit_runs": 1,
            "solver_called": False,
        }
        if not OUTPUT.exists():
            OUTPUT.write_text(json.dumps(failure, indent=2) + "\n")
        print(json.dumps(failure))
        raise
