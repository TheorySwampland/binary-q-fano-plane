"""Exact quadratic closure of point and four-dimensional-section Fourier rows.

The fixed 510-bit affine space is reconstructed from its reviewed certificate.
All quadratic identities use the complete weight-at-most-two evaluation set.
No SAT search; a single process with a hard CPU alarm and a memory guard.
"""

from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import resource
import signal
from time import monotonic, process_time

from affine_multiplier import CLOSURE, stable_geometry
from affine_obstruction import (bits, evaluate, parity_basis, quadratic_degree_drop,
                                quadratic_inputs)
from independent_probe import SEEDS, all_lines, candidate_section, dot


DATA = Path(__file__).resolve().parent / "data"


class BudgetStop(Exception):
    pass


def insert(value, pivots):
    while value:
        lead = value.bit_length() - 1
        if lead not in pivots:
            pivots[lead] = value
            return True
        value ^= pivots[lead]
    return False


def compare_span(old, new):
    old_basis, new_basis = {}, {}
    for value in old:
        insert(value, old_basis)
    for value in new:
        insert(value, new_basis)
    combined = dict(old_basis)
    for value in new_basis.values():
        insert(value, combined)
    return {"point_quadratic_rank": len(old_basis),
            "fourflat_quadratic_rank": len(new_basis),
            "combined_quadratic_rank": len(combined),
            "fourflat_rank_modulo_point": len(combined) - len(old_basis),
            "point_rank_modulo_fourflat": len(combined) - len(new_basis)}


def fourflat_rows(data):
    section = candidate_section(SEEDS[0])
    residual = sorted((line for line in all_lines()
                       if not any(line <= block for block in section)),
                      key=lambda line: tuple(sorted(line)))
    complements = []
    for line in residual:
        span, extra = set(line) | {0}, []
        for i in range(6):
            unit = 1 << i
            if unit not in span:
                extra.append(unit)
                span |= {point ^ unit for point in tuple(span)}
        assert len(extra) == 4
        complements.append(extra)
    lookup = {character: i for i, character in enumerate(data[4])}
    assert len(lookup) == 5040
    rows, labels, histogram = [], [], Counter()
    for annihilator in sorted(all_lines(), key=lambda line: tuple(sorted(line))):
        space = frozenset(x for x in range(1, 64)
                          if all(not dot(a, x) for a in annihilator))
        assert len(space) == 15
        internal = sum(block <= space for block in section)
        inside = [j for j, line in enumerate(residual) if line <= space]
        assert internal in (0, 1) and len(inside) == 20 - 4 * internal
        for a in sorted(annihilator):
            incident = [lookup[sum(dot(a, unit) << (4 * j + i)
                                   for i, unit in enumerate(complements[j]))]
                        for j in inside]
            k = len(incident) // 2
            assert k in (8, 10)
            assert ((k >> 1) & 1) == 1 - internal
            rows.append((a, tuple(sorted(annihilator)), k, incident))
            labels.append({"a": a, "annihilator": sorted(annihilator),
                           "internal_blocks": internal,
                           "residual_direction_indices": inside})
            histogram[k] += 1
    assert len(rows) == 1953 and histogram == {8: 945, 10: 1008}
    return rows, labels


def closure(data, report, persist, cpu_started):
    extra, labels = fourflat_rows(data)
    report["fourflat_rows"] = labels
    report["row_source_convention"] = "0..1952 point rows from geometry(); 1953..3905 fourflat_rows in listed order."
    report["degree_fall_round"] = []
    all_rows = list(data[0]) + extra
    for iteration in range(8):
        if process_time() - cpu_started >= 11:
            report["status"] = "completed rounds only; next exact round skipped within CPU budget"
            return
        _, parity_rows, pivots, free, characters = data
        count, inputs = quadratic_inputs(len(free))
        equations = evaluate(all_rows, parity_rows, pivots, free, characters,
                             count, inputs, False)
        comparison = compare_span(equations[:1953], equations[1953:])
        drop = quadratic_degree_drop(equations, inputs, count)
        assert comparison["combined_quadratic_rank"] == (
            drop["homogeneous_quadratic_rank"] + drop["affine_consequence_rank"])
        stage = {"round": iteration, "free_bits": len(free),
                 "free_original_indices": free, "evaluation_points": count,
                 "comparison": comparison, "degree_drop": drop,
                 "equation_matrix_sha256": sha256(b"".join(value.to_bytes(
                     (count + 7) // 8, "little") for value in equations)).hexdigest()}
        report["degree_fall_round"].append(stage)
        persist("exact degree-fall round " + str(iteration))
        if not drop["affine_consequence_rank"]:
            report["status"] = "stable for the joint constant quadratic span; no affine consequence"
            return
        encoded = [int(value, 16) for value in drop["affine_consequence_basis_hex"]]
        if any(value == 1 for value in encoded):
            report["status"] = "constant contradiction with exact quadratic source witness"
            return
        extended = list(parity_rows)
        for value in encoded:
            extended.append((sum(1 << free[i] for i in bits(value >> 1)), value & 1))
        pivots, free = parity_basis(extended)
        stage["next_free_bits"] = len(free)
        assert len(free) == stage["free_bits"] - drop["affine_consequence_rank"]
        data = all_rows, extended, pivots, free, characters
        del equations, inputs
    report["status"] = "completed iteration cap; no closure claim"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DATA / "fourflat-obstruction.json")
    parser.add_argument("--cpu-seconds", type=int, default=14)
    args = parser.parse_args()
    if not 1 <= args.cpu_seconds <= 14:
        parser.error("--cpu-seconds must be in [1,14]")
    started, cpu_started = monotonic(), process_time()
    report = {"status": "in progress", "cpu_limit_seconds": args.cpu_seconds,
              "scope": "Exact degree-two consequences of joint point/fourflat Fourier rows on the reviewed 510-bit space; no SAT.",
              "initial_closure_sha256": sha256(CLOSURE.read_bytes()).hexdigest()}

    def persist(phase):
        report.update(phase=phase, elapsed_seconds=round(monotonic() - started, 6),
                      cpu_seconds=round(process_time() - cpu_started, 6),
                      peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps({key: report[key] for key in
                          ("phase", "elapsed_seconds", "cpu_seconds", "peak_rss_bytes")}), flush=True)
        if report["peak_rss_bytes"] >= 900_000_000 and phase != "budget stop":
            raise BudgetStop("memory guard")

    def stop(*_):
        raise BudgetStop("CPU or wall alarm")

    signal.signal(signal.SIGPROF, stop)
    signal.signal(signal.SIGALRM, stop)
    signal.setitimer(signal.ITIMER_PROF, args.cpu_seconds)
    signal.setitimer(signal.ITIMER_REAL, 20)
    try:
        data = stable_geometry()
        closure(data, report, persist, cpu_started)
        persist("completed")
    except BudgetStop as error:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.setitimer(signal.ITIMER_REAL, 0)
        report["status"] = "budget stop; only completed exact rounds may be used"
        report["stop_reason"] = str(error)
        persist("budget stop")
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.setitimer(signal.ITIMER_REAL, 0)


if __name__ == "__main__":
    main()
