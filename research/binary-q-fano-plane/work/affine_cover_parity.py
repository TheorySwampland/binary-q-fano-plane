"""Exact bounded GF(2) diagnostics for affine-choice cover parity.

The 336 direction rows and 2016 external-pair rows all have right side one.
Together with direction exactly-one, pair parity is an exact extension model.
This script performs no SAT or tool installation and asserts no result from a
mere linear relaxation. It preserves explicit row-combination certificates.
"""

from __future__ import annotations

import argparse
from collections import Counter
from hashlib import shake_256
import json
from pathlib import Path
import resource
import signal
import sys
from time import monotonic, process_time

import affine_search as base
from affine_obstruction import bits
from finite_geometry import reduced_basis, verify_blocks


DATA = Path(__file__).resolve().parent / "data"
VARIABLES = 5376


def dot(left, right):
    return (left & right).bit_count() & 1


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


def eliminate(rows):
    """External-pair rows first, retaining exact original-row combinations."""
    order = list(range(336, 2352)) + list(range(336))
    pivots, dependencies, contradictions = {}, [], []
    pair_rank = None
    for position, index in enumerate(order):
        row, rhs, source = rows[index], 1, 1 << index
        while row:
            lead = row.bit_length() - 1
            if lead not in pivots:
                pivots[lead] = row, rhs, source
                break
            old, value, provenance = pivots[lead]
            row, rhs, source = row ^ old, rhs ^ value, source ^ provenance
        if not row:
            dependencies.append(source)
            if rhs:
                contradictions.append(source)
        if position == 2015:
            pair_rank = len(pivots)
    for lead, (row, rhs, source) in pivots.items():
        check = 0
        for i in bits(source):
            check ^= rows[i]
        assert check == row and check.bit_length() - 1 == lead
        assert (source.bit_count() & 1) == rhs
    for source in dependencies:
        check = 0
        for i in bits(source):
            check ^= rows[i]
        assert check == 0
    # The reconstructed echelon rows span every original coefficient row.
    for original in rows:
        row = original
        while row:
            lead = row.bit_length() - 1
            assert lead in pivots
            row ^= pivots[lead][0]
    assert len(pivots) + len(dependencies) == 2352
    return pivots, dependencies, contradictions, pair_rank


def affine_forms(pivots, free):
    """bit0 is constant; biti+1 is the coefficient of free variable i."""
    forms = [0] * VARIABLES
    for i, variable in enumerate(free):
        forms[variable] = 1 << (i + 1)
    for lead, (row, rhs, _) in sorted(pivots.items()):
        form = rhs
        for j in bits(row ^ (1 << lead)):
            form ^= forms[j]
        forms[lead] = form
    return forms


def particular(pivots, free, free_mask):
    value = sum(1 << free[i] for i in bits(free_mask))
    for lead, (row, rhs, _) in sorted(pivots.items()):
        if dot(row, value) != rhs:
            value |= 1 << lead
    return value


def profile(value, rows):
    counts = [(row & value).bit_count() for row in rows]
    assert all(count & 1 for count in counts)
    selected = value.bit_count()
    direction = Counter(counts[:336])
    pair = Counter(counts[336:])
    assert sum(counts[:336]) == selected
    assert sum(counts[336:]) == 6 * selected
    assert selected >= 336 and not ((selected - 336) & 1)
    return {"selected_candidates": selected,
            "directions_satisfying_exactly_one": direction[1],
            "direction_weight_histogram": dict(sorted(direction.items())),
            "pair_cover_weight_histogram": dict(sorted(pair.items())),
            "direction_excess_over_one": selected - 336,
            "pair_excess_over_one": 6 * (selected - 336),
            "satisfies_direction_exactly_one": selected == 336,
            "all_2352_parity_rows_verified": True,
            "selected_choice_mask_hex": hex(value)}


def verify_if_exact(value, prefix, section, residual, candidates):
    if value.bit_count() != 336:
        return None
    blocks = [list(reduced_basis(block, 7)) for block in section]
    for index in bits(value):
        j, affine = candidates[index]
        blocks.append(list(reduced_basis(residual[j] | {64 | x for x in affine}, 7)))
    verification = verify_blocks(blocks)
    assert verification["valid"] and len(blocks) == 381
    base.save_json(prefix.with_suffix(".candidate.json"), {"blocks": blocks})
    base.save_json(prefix.with_suffix(".validation.json"), verification)
    return verification


def analyze(prefix):
    started, cpu_started = monotonic(), process_time()
    section, residual, cells, candidates, _ = base.geometry()
    rows = [sum(1 << (variable - 1) for variable in cell) for cell in cells]
    assert len(rows) == 2352 and all(row.bit_count() == 16 for row in rows)
    matrix_path = prefix.with_suffix(".matrix.json")
    matrix_path.write_text(json.dumps({
        "variables": VARIABLES, "row_variables": cells, "all_right_sides": True,
        "direction_row_indices": [0, 335], "external_pair_row_indices": [336, 2351],
        "variable_convention": "One-based primary affine candidate IDs, same order as affine_search.geometry",
        "pair_order": "Lexicographic unordered pairs from combinations(range(64),2)",
        "full_model_addition": "Direction exactly-one constraints are required in addition to these parity rows.",
    }, separators=(",", ":")) + "\n")
    pivots, dependencies, contradictions, pair_rank = eliminate(rows)
    certificate_path = prefix.with_suffix(".elimination.json")
    certificate_path.write_text(json.dumps({
        "source_matrix_sha256": base.file_hash(matrix_path),
        "source_mask_convention": "Bit i selects original parity row i, including its RHS one.",
        "echelon_basis": [{"leading_variable": lead + 1, "rhs": rhs,
                           "source_rows_hex": hex(source)}
                          for lead, (_, rhs, source) in sorted(pivots.items())],
        "coefficient_dependencies_source_hex": [hex(source) for source in dependencies],
        "contradiction_source_hex": [hex(source) for source in contradictions],
        "all_source_combinations_and_leading_positions_checked": True,
        "all_original_rows_in_certified_basis_span_checked": True,
    }, separators=(",", ":")) + "\n")
    report = {"scope": "Exact choice-variable parity relaxation of the fixed 45-block section; no SAT run.",
              "variables": VARIABLES, "rows": len(rows), "row_weight": 16,
              "direction_rows": 336, "direction_row_rank": 336,
              "external_pair_rows": 2016, "external_pair_row_rank": pair_rank,
              "rank": len(pivots), "augmented_rank": len(pivots) + bool(contradictions),
              "direction_rank_increment_after_pair_rows": len(pivots) - pair_rank,
              "coefficient_nullity": VARIABLES - len(pivots),
              "consistent": not contradictions,
              "dependent_rows": len(dependencies),
              "matrix_sha256": base.file_hash(matrix_path),
              "elimination_certificate_sha256": base.file_hash(certificate_path),
              "runner_sha256": base.file_hash(Path(__file__)),
              "base_geometry_sha256": base.file_hash(Path(base.__file__))}
    if not contradictions:
        free = [i for i in range(VARIABLES) if i not in pivots]
        forms = affine_forms(pivots, free)
        all_one = (1 << VARIABLES) - 1
        assert all(not dot(row, all_one) for row in rows)
        assert all(form >> 1 for form in forms)
        local_ranks = Counter(rank(forms[variable - 1] >> 1 for variable in cell)
                              for cell in cells[:336])
        for cell in cells:
            combined = 0
            for variable in cell:
                combined ^= forms[variable - 1]
            assert combined == 1
        groups = Counter(form >> 1 for form in forms)
        report["structural_propagation"] = {
            "all_one_homogeneous_kernel_vector_verified": True,
            "unconditionally_fixed_choice_variables": 0,
            "direction_projection_dimension_histogram": dict(sorted(local_ranks.items())),
            "directions_with_all_odd_subsets_allowed_by_global_parity": local_ranks[15],
            "distinct_homogeneous_coordinate_forms": len(groups),
            "coordinate_form_multiplicity_histogram": dict(sorted(Counter(groups.values()).items())),
            "interpretation": "Local dimension15 means every odd subset of that direction extends to a global parity solution. This does not assert simultaneous exactly-one across directions.",
        }
        zero = particular(pivots, free, 0)
        sample_values = [("free-zero", zero), ("free-zero-complement", zero ^ all_one)]
        for index in range(3):
            seed = f"binary-q-fano-cover-parity-v1-{index}"
            free_mask = int.from_bytes(shake_256(seed.encode()).digest((len(free) + 7) // 8), "little")
            free_mask &= (1 << len(free)) - 1
            sample_values.append((seed, particular(pivots, free, free_mask)))
        report["particular_solution_profiles"] = []
        for label, value in sample_values:
            entry = {"label": label, **profile(value, rows)}
            verification = verify_if_exact(value, prefix, section, residual, candidates)
            if verification:
                entry["global_validation"] = verification
            report["particular_solution_profiles"].append(entry)
        report["status"] = "Consistent linear relaxation; sampled solutions do not imply a full extension."
        if any(item["satisfies_direction_exactly_one"] for item in report["particular_solution_profiles"]):
            report["status"] = "Explicit 381-block candidate independently globally verified."
    else:
        report["status"] = "Parity contradiction with original-row combination certificate; independent review required."
    report.update({"cpu_seconds": round(process_time() - cpu_started, 6),
                   "wall_seconds": round(monotonic() - started, 6),
                   "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)})
    assert report["cpu_seconds"] < 5 and report["peak_rss_bytes"] < 1_000_000_000
    base.save_json(prefix.with_suffix(".result.json"), report)
    display = {k: v for k, v in report.items() if k != "particular_solution_profiles"}
    display["sample_selected_counts"] = [item["selected_candidates"]
                                         for item in report.get("particular_solution_profiles", [])]
    print(json.dumps(display, sort_keys=True), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", default="linear")
    args = parser.parse_args()
    if not args.tag or any(c not in "abcdefghijklmnopqrstuvwxyz0123456789-" for c in args.tag):
        parser.error("--tag must use lowercase letters, digits and hyphens")
    prefix = DATA / ("affine-cover-parity-" + args.tag)
    if any(DATA.glob(prefix.name + ".*")):
        parser.error("existing tag; preserve evidence with a fresh tag")
    def budget_stop(*_):
        raise TimeoutError("Parity diagnostic exceeded the five-second preparation guard")
    signal.signal(signal.SIGALRM, budget_stop)
    signal.setitimer(signal.ITIMER_REAL, 5)
    try:
        analyze(prefix)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)


if __name__ == "__main__":
    main()
