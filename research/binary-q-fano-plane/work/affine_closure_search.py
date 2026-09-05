"""One bounded full affine-extension SAT check with certified linear closure.

Reuse the compact exact-cover encoding and monitored, single-process solver.
Only the fixed explicit 45-block hyperplane section is considered. Additional
XOR equations are necessary consequences, not symmetry assumptions. A timeout
does not settle satisfiability; a SAT model requires global geometric checking.
"""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import re
import resource
import signal
from time import monotonic, process_time

import affine_search as base
from affine_obstruction import bits


DATA = Path(__file__).resolve().parent / "data"
CLOSURE = DATA / "affine-obstruction-closure.json"


def rank(rows):
    pivots = {}
    for row in rows:
        while row:
            lead = row.bit_length() - 1
            if lead not in pivots:
                pivots[lead] = row
                break
            row ^= pivots[lead]
    return len(pivots)


def sparse_basis(polynomials, sources):
    """Strict weight-decreasing elementary row operations with two provenances."""
    rows = [[value, 1 << i, sources[i]] for i, value in enumerate(polynomials)]
    operations = 0
    for _ in range(8):
        previous = operations
        for i in sorted(range(len(rows)), key=lambda j: (rows[j][0] >> 1).bit_count()):
            while True:
                current = (rows[i][0] >> 1).bit_count()
                best = min(((((rows[i][0] ^ row[0]) >> 1).bit_count(), j)
                            for j, row in enumerate(rows) if i != j), default=(current, i))
                if best[0] >= current:
                    break
                j = best[1]
                rows[i] = [left ^ right for left, right in zip(rows[i], rows[j])]
                operations += 1
        if operations == previous:
            break
    assert rank(value >> 1 for value in polynomials) == len(rows) == 85
    assert rank(combination for _, combination, _ in rows) == len(rows)
    assert rank(value >> 1 for value, _, _ in rows) == len(rows)
    for value, combination, source in rows:
        expected_value = expected_source = 0
        for i in bits(combination):
            expected_value ^= polynomials[i]
            expected_source ^= sources[i]
        assert (value, source) == (expected_value, expected_source)
    return rows, operations


def xor_pair(cnf, left, right, output):
    """Encode output = left XOR right exactly."""
    cnf.add((left, right, -output))
    cnf.add((left, -right, output))
    cnf.add((-left, right, output))
    cnf.add((-left, -right, -output))


def xor_equation(cnf, variables, rhs):
    assert variables and rhs in (0, 1)
    if len(variables) == 1:
        cnf.add((variables[0] if rhs else -variables[0],))
        return
    partial = variables[0]
    for variable in variables[1:-1]:
        output = cnf.new()
        xor_pair(cnf, partial, variable, output)
        partial = output
    final = variables[-1]
    if rhs:
        cnf.add((partial, final))
        cnf.add((-partial, -final))
    else:
        cnf.add((partial, -final))
        cnf.add((-partial, final))


def check_xor_encoder():
    checked = 0
    for size in range(1, 6):
        for rhs in (0, 1):
            cnf = base.CNF(initial_variables=size)
            xor_equation(cnf, list(range(1, size + 1)), rhs)
            for inputs in product((False, True), repeat=size):
                holds = False
                for extra in product((False, True), repeat=cnf.variables - size):
                    values = (False,) + inputs + extra
                    if all(any(values[abs(v)] == (v > 0) for v in clause)
                           for clause in cnf.memory):
                        holds = True
                        break
                assert holds == (sum(inputs) % 2 == rhs)
                checked += 1
    return checked


def offset_link(cnf, residual, cells, by_line):
    """Use the same greedy quotient basis as affine_obstruction.geometry."""
    start_variables, start_clauses = cnf.variables, cnf.clauses
    offset_variables = [cnf.new() for _ in range(1344)]
    maps = []
    for j, line in enumerate(residual):
        span, complement = set(line) | {0}, []
        for i in range(6):
            unit = 1 << i
            if unit not in span:
                complement.append(unit)
                span |= {value ^ unit for value in tuple(span)}
        assert len(complement) == 4 and len(span) == 64
        coset_to_mask = {}
        for mask in range(16):
            representative = 0
            for i in bits(mask):
                representative ^= complement[i]
            coset = frozenset(representative ^ value for value in line | {0})
            assert coset not in coset_to_mask
            coset_to_mask[coset] = mask
        assert set(coset_to_mask) == set(by_line[j])
        variables = offset_variables[4 * j:4 * j + 4]
        masks = []
        for choice, coset in zip(cells[j], by_line[j]):
            mask = coset_to_mask[coset]
            masks.append(mask)
            literals = [variable if (mask >> i) & 1 else -variable
                        for i, variable in enumerate(variables)]
            for literal in literals:
                cnf.add((-choice, literal))
            cnf.add((choice, *(-literal for literal in literals)))
        maps.append({"direction": sorted(line), "complement": complement,
                     "coset_index_to_coordinate_mask": masks})
    return offset_variables, maps, {
        "variables_added": cnf.variables - start_variables,
        "clauses_added": cnf.clauses - start_clauses,
        "checked_bijective_direction_maps": len(maps),
        "coordinate_convention": "original offset bit 4*j+i multiplies complement[i]",
    }


def prepare(prefix):
    started, cpu_started = monotonic(), process_time()
    record = json.loads(CLOSURE.read_text())
    stage = record["degree_fall_round"][0]
    free = stage["free_original_indices"]
    drop = stage["degree_drop"]
    polynomials = [int(value, 16) for value in drop["affine_consequence_basis_hex"]]
    sources = [int(value, 16) for value in drop["affine_consequence_source_hex"]]
    assert len(free) == 595 and len(set(free)) == 595
    assert len(polynomials) == len(sources) == drop["affine_consequence_rank"] == 85
    assert all(0 <= i < 1344 for i in free)
    assert all(value.bit_length() <= 596 for value in polynomials)
    sparse, operations = sparse_basis(polynomials, sources)
    xor_checks = check_xor_encoder()
    section, residual, cells, candidates, by_line = base.geometry()
    cnf = base.CNF(prefix.with_suffix(".cnf"), 5376)
    for cell in cells:
        base.exactly_one(cnf, cell, "product")
    compact = {"variables": cnf.variables, "clauses": cnf.clauses}
    gauge = base.translation_gauge(cnf, residual, cells, by_line, "full")
    offset_variables, maps, linking = offset_link(cnf, residual, cells, by_line)
    old_variables, old_clauses = cnf.variables, cnf.clauses
    certificate = []
    for polynomial, combination, source in sparse:
        original_indices = [free[i] for i in bits(polynomial >> 1)]
        xor_equation(cnf, [offset_variables[i] for i in original_indices], polynomial & 1)
        certificate.append({
            "free_coordinate_polynomial_hex": hex(polynomial),
            "original_basis_combination_hex": hex(combination),
            "quadratic_source_combination_hex": hex(source),
            "original_offset_indices": original_indices,
            "rhs": polynomial & 1,
        })
    xor_component = {"variables_added": cnf.variables - old_variables,
                     "clauses_added": cnf.clauses - old_clauses}
    summary = cnf.finish()
    summary.update({
        "mode": "product-plus-certified-linear-closure", "primary_variables": 5376,
        "exactly_one_objects": 2352, "exactly_one_component": compact,
        "translation_normalization": gauge, "offset_link_component": linking,
        "xor_component": xor_component, "linear_equations": 85,
        "original_offset_bits": 1344, "post_parity_free_bits": 595,
        "post_closure_free_bits": 510, "new_xor_encoder_cases_checked": xor_checks,
        "sparsification_row_operations": operations,
        "original_coefficient_weight_sum": sum((p >> 1).bit_count() for p in polynomials),
        "sparse_coefficient_weight_sum": sum((p >> 1).bit_count() for p, _, _ in sparse),
        "original_weight_histogram": dict(sorted(Counter((p >> 1).bit_count() for p in polynomials).items())),
        "sparse_weight_histogram": dict(sorted(Counter((p >> 1).bit_count() for p, _, _ in sparse).items())),
        "closure_source_path": str(CLOSURE), "closure_source_sha256": base.file_hash(CLOSURE),
        "cnf_sha256": base.file_hash(prefix.with_suffix(".cnf")),
        "cnf_bytes": prefix.with_suffix(".cnf").stat().st_size,
        "runner_sha256": base.file_hash(Path(__file__)),
        "base_encoder_sha256": base.file_hash(Path(base.__file__)),
        "scope": "Exact full extension of the fixed 45-block section, with translation gauge and 85 necessary affine consequences; no C9 lex encoding or invariance assumption.",
    })
    base.save_json(prefix.with_suffix(".basis.json"), {
        "free_original_indices": free, "offset_sat_variables": offset_variables,
        "direction_coordinate_maps": maps, "equations": certificate,
        "transformation_rank": rank(c for _, c, _ in sparse),
        "source_closure_sha256": summary["closure_source_sha256"],
    })
    summary.update({"preparation_wall_seconds": round(monotonic() - started, 6),
                    "preparation_cpu_seconds": round(process_time() - cpu_started, 6),
                    "preparation_peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})
    assert summary["preparation_cpu_seconds"] < 5
    base.save_json(prefix.with_suffix(".encoding.json"), summary)
    print(json.dumps({"event": "prepared", "tag": prefix.name, **summary}), flush=True)


def run(prefix):
    encoding = json.loads(prefix.with_suffix(".encoding.json").read_text())
    assert encoding["cnf_sha256"] == base.file_hash(prefix.with_suffix(".cnf"))
    assert encoding["runner_sha256"] == base.file_hash(Path(__file__))
    assert encoding["base_encoder_sha256"] == base.file_hash(Path(base.__file__))
    section, residual, cells, candidates, _ = base.geometry()
    result = base.solve(prefix, 30, (section, residual, cells, candidates), False)
    result.update({"experiment_scope": encoding["scope"], "proof_enabled": False,
                   "encoding_sha256": base.file_hash(prefix.with_suffix(".encoding.json")),
                   "basis_certificate_sha256": base.file_hash(prefix.with_suffix(".basis.json"))})
    base.save_json(prefix.with_suffix(".result.json"), result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--run-prepared", action="store_true")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-z0-9-]+", args.tag):
        parser.error("--tag must use lowercase ASCII letters, digits and hyphens")
    prefix = DATA / ("affine-closure-search-" + args.tag)
    if args.run_prepared:
        if any(prefix.with_suffix(suffix).exists() for suffix in (".result.json", ".heartbeat.json", ".log")):
            parser.error("this prefix was already run; one solver call per prefix")
        run(prefix)
    else:
        if any(DATA.glob(prefix.name + ".*")):
            parser.error("tag already exists; use a fresh tag")
        def budget_stop(*_):
            raise TimeoutError("Preparation exceeded the five-second wall guard")
        signal.signal(signal.SIGALRM, budget_stop)
        signal.setitimer(signal.ITIMER_REAL, 5)
        try:
            prepare(prefix)
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)


if __name__ == "__main__":
    main()
