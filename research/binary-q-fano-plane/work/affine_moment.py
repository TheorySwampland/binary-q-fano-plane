"""Exact shared-offset Boolean moments for a fixed 45-block section.

The reusable generator is independent of the diagnostic CLI. Polynomials are
stored in a 5041-bit local ANF: bit zero is the constant; bit 15*j+m (1<=m<=15)
is the product of the offset bits selected by mask m in residual direction j.
No monomial mixes different directions. Evaluation accepts arbitrary packed
assignments, including homogeneous variations used for polarization.
"""

from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256, shake_256
from itertools import combinations
import json
from pathlib import Path
import resource
import signal
import sys
from time import process_time

from affine_obstruction import (bits, evaluate, geometry, quadratic_degree_drop,
                                quadratic_inputs)
from affine_multiplier import CLOSURE, stable_geometry
from affine_relation_symmetry import Basis, linear_combination, quotient_geometry
from fourflat_obstruction import fourflat_rows
from independent_probe import dot


ANF_ENCODING = "bit0 constant; bit(15*j+m), 1<=m<=15, is local monomial mask m in residual direction j"


def local_anf(truth):
    """The exact four-variable Boolean Mobius transform of a 16-bit table."""
    for shift, mask in ((1, 0xAAAA), (2, 0xCCCC), (4, 0xF0F0), (8, 0xFF00)):
        truth ^= (truth << shift) & mask
    return truth


def build_moment_model():
    """Return rows, row indices by degree, quotient data, and offset bases.

    Row order is increasing d, then |S|=2,3,4,5, then lexicographic S. S uses
    zero-based quotient coordinates. Each quotient retains its projection of
    all 64 H points and all 16 pairs, including u and five original linear
    forms. The forms use bit i for original offset coordinate i (no constant).
    """
    section, residual, complements, offset_projections = quotient_geometry()
    subsets = [(size, tuple(subset), sum(1 << i for i in subset))
               for size in range(2, 6) for subset in combinations(range(5), size)]
    rows, quotients = [], []
    by_degree = {degree: [] for degree in range(1, 5)}
    for d in range(1, 64):
        span, extra = {0, d}, []
        for i in range(6):
            unit = 1 << i
            if unit not in span:
                extra.append(unit)
                span |= {x ^ unit for x in tuple(span)}
        assert len(extra) == 5 and len(span) == 64
        projection = [-1] * 64
        for mask in range(32):
            representative = linear_combination(mask, extra)
            projection[representative] = projection[representative ^ d] = mask
        assert Counter(projection) == {i: 2 for i in range(32)}
        dual = [sum(((projection[1 << i] >> k) & 1) << i for i in range(6))
                for k in range(5)]
        assert all(not dot(a, d) for a in dual) and len(Basis(dual)) == 5
        pairs = []
        for j, line in enumerate(residual):
            if d not in line:
                continue
            images = {projection[x] for x in line | {0}}
            assert len(images) == 2 and 0 in images
            u = next(iter(images - {0}))
            columns = [projection[x] for x in complements[j]]
            assert len(Basis(columns + [u])) == 5
            forms = [sum(((column >> k) & 1) << (4 * j + i)
                         for i, column in enumerate(columns)) for k in range(5)]
            endpoints = [linear_combination(mask, columns) for mask in range(16)]
            for mask, y in enumerate(endpoints):
                representative = linear_combination(mask, complements[j])
                assert {projection[representative ^ t] for t in line | {0}} == {y, y ^ u}
            pairs.append({"direction_index": j, "u": u,
                          "coordinate_columns": columns, "coordinate_forms": forms,
                          "offset_endpoint_table": endpoints})
        assert len(pairs) == 16 and len({pair["u"] for pair in pairs}) == 16
        assert linear_combination((1 << 16) - 1, [pair["u"] for pair in pairs]) == 0
        quotients.append({"d": d, "complement": extra, "dual_characters": dual,
                          "projection": projection, "pairs": pairs})
        for size, subset, test_mask in subsets:
            polynomial = int(size == 5)
            for pair in pairs:
                u = pair["u"]
                truth = sum((int((y & test_mask) == test_mask) ^
                             int(((y ^ u) & test_mask) == test_mask)) << mask
                            for mask, y in enumerate(pair["offset_endpoint_table"]))
                local = local_anf(truth)
                assert all(m.bit_count() <= size - 1 for m in bits(local))
                polynomial ^= (local & 1) ^ ((local & ~1) << (15 * pair["direction_index"]))
            source_characters = [linear_combination(mask, [dual[i] for i in subset])
                                 for mask in range(1, 1 << size)]
            index = len(rows)
            rows.append({"d": d, "subset": list(subset), "test_mask": test_mask,
                         "degree_bound": size - 1, "polynomial": polynomial,
                         "span_nonzero_characters": source_characters})
            by_degree[size - 1].append(index)
    assert list(map(len, by_degree.values())) == [630, 630, 315, 63]
    return {"section": section, "residual": residual,
            "offset_complements": complements, "quotients": quotients,
            "rows": rows, "row_indices_by_degree": by_degree,
            "translation_vectors": [sum(offset_projections[j][1 << i] << (4 * j)
                                        for j in range(336)) for i in range(6)],
            "anf_encoding": ANF_ENCODING, "original_variables": 1344}


def polynomial_degree(polynomial):
    return max((0 if i == 0 else ((i - 1) % 15 + 1).bit_count()
                for i in bits(polynomial)), default=-1)


def polynomial_terms(polynomial):
    """Yield tuples of original variable indices; () denotes the constant."""
    for index in bits(polynomial):
        if index == 0:
            yield ()
        else:
            direction, local = divmod(index - 1, 15)
            yield tuple(4 * direction + i for i in bits(local + 1))


def original_assignments(data, inputs, ones, homogeneous=False):
    """Lift packed free assignments through an existing affine parameterization."""
    _, parity_rows, pivots, free, _ = data
    assert len(inputs) == len(free)
    variables = [0] * 1344
    for index, value in zip(free, inputs):
        variables[index] = value
    for lead, (row, rhs) in sorted(pivots.items()):
        variables[lead] = linear_combination(row ^ (1 << lead), variables)
        if rhs and not homogeneous:
            variables[lead] ^= ones
    for row, rhs in parity_rows:
        assert linear_combination(row, variables) == (ones if rhs and not homogeneous else 0)
    return variables


def monomial_values(variables, ones, max_degree=4):
    """Evaluate all local monomials, reusable across row combinations."""
    assert len(variables) == 1344
    values = [0] * 5041
    values[0] = ones
    for j in range(336):
        local = [ones] + [0] * 15
        for mask in range(1, 16):
            if mask.bit_count() > max_degree:
                continue
            bit = mask & -mask
            local[mask] = local[mask ^ bit] & variables[4 * j + bit.bit_length() - 1]
            values[15 * j + mask] = local[mask]
    return values


def evaluate_polynomials(polynomials, variables, ones, max_degree=4):
    values = monomial_values(variables, ones, max_degree)
    return [linear_combination(polynomial, values) for polynomial in polynomials]


def evaluate_moments(model, variables, ones, degrees=(1, 2, 3, 4)):
    """Return (row_indices, evaluations), preserving the canonical row order."""
    indices = [i for i, row in enumerate(model["rows"]) if row["degree_bound"] in degrees]
    values = evaluate_polynomials([model["rows"][i]["polynomial"] for i in indices],
                                  variables, ones, max(degrees))
    return indices, values


def linear_affine_row(polynomial):
    """Convert a degree-at-most-one local ANF into an original augmented row."""
    result = 0
    for term in polynomial_terms(polynomial):
        assert len(term) <= 1
        result ^= 1 if not term else 1 << (term[0] + 1)
    return result


def direct_assignment_check(model, assignment):
    """Compare ANF moments to original affine-plane pair multiplicities."""
    variables = [(assignment >> i) & 1 for i in range(1344)]
    indices, evaluations = evaluate_moments(model, variables, 1)
    evaluated = {i: value for i, value in zip(indices, evaluations)}
    offsets = [linear_combination((assignment >> (4 * j)) & 15, basis)
               for j, basis in enumerate(model["offset_complements"])]
    affine_planes = [frozenset(offsets[j] ^ t for t in line | {0})
                     for j, line in enumerate(model["residual"])]
    pair_counts = Counter(pair for plane in affine_planes
                          for pair in combinations(sorted(plane), 2))
    assert sum(pair_counts.values()) == 2016
    bad_directions = 0
    row_lookup = {(row["d"], row["test_mask"]): i
                  for i, row in enumerate(model["rows"])}
    for quotient in model["quotients"]:
        d, projection = quotient["d"], quotient["projection"]
        counts = Counter()
        for pair in quotient["pairs"]:
            projected = {projection[x] for x in affine_planes[pair["direction_index"]]}
            assert len(projected) == 2
            counts.update(projected)
        assert sum(counts.values()) == 32
        for point in range(32):
            representative = linear_combination(point, quotient["complement"])
            outside_pair = tuple(sorted((representative, representative ^ d)))
            assert counts[point] == pair_counts[outside_pair]
        moment_failure = False
        for test_mask in range(32):
            value = (sum(multiplicity for point, multiplicity in counts.items()
                         if (point & test_mask) == test_mask) & 1) ^ int(test_mask == 31)
            if test_mask.bit_count() < 2:
                assert not value
            else:
                assert value == evaluated[row_lookup[d, test_mask]]
            moment_failure |= bool(value)
        odd_cover = all(counts[point] & 1 for point in range(32))
        exact_cover = all(counts[point] == 1 for point in range(32))
        assert (not moment_failure) == odd_cover == exact_cover
        bad_directions += not exact_cover
    exact_outside_cover = len(pair_counts) == 2016
    assert (not any(evaluations)) == exact_outside_cover == (bad_directions == 0)
    return {"assignment_hex": hex(assignment),
            "original_pair_incidence_count": sum(pair_counts.values()),
            "distinct_original_pairs": len(pair_counts),
            "bad_quotient_directions": bad_directions,
            "all_moments_satisfied": not any(evaluations),
            "all_2016_original_pairs_covered_once": exact_outside_cover,
            "all_original_pair_multiplicities_match_quotient_counts": True,
            "all_32_moments_each_quotient_checked": True}


def matrix_hash(evaluations, count):
    digest = sha256()
    for value in evaluations:
        digest.update(value.to_bytes((count + 7) // 8, "little"))
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    data_directory = Path(__file__).resolve().parent / "data"
    parser.add_argument("--output", type=Path, default=data_directory / "affine-moment-calculation.json")
    parser.add_argument("--model-output", type=Path, default=data_directory / "affine-moment-model.json")
    args = parser.parse_args()
    started = process_time()

    def stop(*_):
        raise TimeoutError("Nine-second initial exact moment diagnostic budget exceeded")

    signal.signal(signal.SIGXCPU, stop)
    resource.setrlimit(resource.RLIMIT_CPU, (9, 10))
    model = build_moment_model()
    original = geometry()
    stable = stable_geometry()
    point_lookup = {(a, d): i for i, (a, d, _, _) in enumerate(original[0])}
    original_rows = [(row << 1) | rhs for row, rhs in original[1]]
    stable_rows = [(row << 1) | rhs for row, rhs in stable[1]]
    linear_indices = model["row_indices_by_degree"][1]
    quadratic_indices = model["row_indices_by_degree"][2]
    linear_rows = [linear_affine_row(model["rows"][i]["polynomial"]) for i in linear_indices]
    source_certificates = []
    for i, row in zip(linear_indices, linear_rows):
        label = model["rows"][i]
        sources = [point_lookup[a, label["d"]] for a in label["span_nonzero_characters"]]
        assert len(sources) == 3
        assert linear_combination(sum(1 << j for j in sources), original_rows) == row
        source_certificates.append({"moment_row_index": i, "source_layer": "E1",
                                    "point_row_indices": sources})
    linear_basis = Basis(linear_rows)
    linear = {"rows": len(linear_rows), "rank": len(linear_basis),
              "consistent": bool(linear_basis.reduce(1)[0]),
              "original_E1_rank": len(Basis(original_rows)),
              "rank_with_original_E1": len(Basis(original_rows + linear_rows)),
              "stable_linear_rank": len(Basis(stable_rows)),
              "rank_with_stable_linear": len(Basis(stable_rows + linear_rows)),
              "all_630_exact_three_E1_row_identities_checked": True}

    count, inputs = quadratic_inputs(len(stable[3]))
    ones = (1 << count) - 1
    variables = original_assignments(stable, inputs, ones)
    _, moment_quadratics = evaluate_moments(model, variables, ones, degrees=(2,))
    extra, _ = fourflat_rows(stable)
    joint_rows = list(stable[0]) + extra
    joint_evaluations = evaluate(joint_rows, *stable[1:], count, inputs, False)
    point_quadratics = joint_evaluations[:1953]
    for i, actual in zip(quadratic_indices, moment_quadratics):
        label = model["rows"][i]
        sources = [point_lookup[a, label["d"]] for a in label["span_nonzero_characters"]]
        assert len(sources) == 7
        assert linear_combination(sum(1 << j for j in sources), point_quadratics) == actual
        source_certificates.append({"moment_row_index": i, "source_layer": "Q_on_E1",
                                    "point_row_indices": sources})
    moment_drop = quadratic_degree_drop(moment_quadratics, inputs, count)
    joint_drop = quadratic_degree_drop(joint_evaluations + moment_quadratics, inputs, count)
    fourflat_record = json.loads((data_directory / "fourflat-obstruction.json").read_text())
    old_hash = fourflat_record["degree_fall_round"][0]["equation_matrix_sha256"]
    assert matrix_hash(joint_evaluations, count) == old_hash
    quadratic = {"rows": len(moment_quadratics), "free_bits": len(stable[3]),
                 "evaluation_points": count,
                 "moment_rank": len(Basis(moment_quadratics)),
                 "point_rank": len(Basis(point_quadratics)),
                 "point_plus_moment_rank": len(Basis(point_quadratics + moment_quadratics)),
                 "previous_joint_rank": len(Basis(joint_evaluations)),
                 "joint_plus_moment_rank": len(Basis(joint_evaluations + moment_quadratics)),
                 "moment_degree_drop": moment_drop, "joint_degree_drop": joint_drop,
                 "moment_evaluation_matrix_sha256": matrix_hash(moment_quadratics, count),
                 "previous_joint_matrix_sha256_reproduced": old_hash,
                 "all_630_exact_seven_Q_identities_checked": True,
                 "identity_scope": "After restricting to the reviewed stable affine space; general identity uses E1."}
    del variables, joint_evaluations, point_quadratics, moment_quadratics, inputs

    stable_particular = original_assignments(stable, [0] * 510, 1)
    assignment = sum(value << i for i, value in enumerate(stable_particular))
    random_assignment = int.from_bytes(shake_256(b"affine-moment-direct-check-v1").digest(168), "little")
    checks = [direct_assignment_check(model, value) for value in (
        0, model["translation_vectors"][0], assignment, random_assignment)]
    model_record = {"original_variables": 1344, "anf_encoding": ANF_ENCODING,
                    "row_order": "d increasing; then subset size 2..5; then lexicographic zero-based subset",
                    "residual_directions": [sorted(line) for line in model["residual"]],
                    "offset_complements": model["offset_complements"],
                    "translation_basis_original_masks_hex": [hex(value) for value in model["translation_vectors"]],
                    "quotient_coordinates": [{"d": q["d"], "complement": q["complement"],
                                              "dual_characters": q["dual_characters"],
                                              "projection": q["projection"],
                                              "pairs": [{"direction_index": p["direction_index"],
                                                         "u": p["u"], "coordinate_columns": p["coordinate_columns"]}
                                                        for p in q["pairs"]]}
                                             for q in model["quotients"]],
                    "rows": [{**{k: v for k, v in row.items() if k != "polynomial"},
                              "polynomial_hex": hex(row["polynomial"])} for row in model["rows"]],
                    "row_indices_by_degree": model["row_indices_by_degree"]}
    args.model_output.write_text(json.dumps(model_record, indent=2, sort_keys=True) + "\n")
    source_paths = [Path(__file__).resolve(), Path(__file__).with_name("affine-moment.md"),
                    CLOSURE, data_directory / "fourflat-obstruction.json"]
    report = {"scope": "Exact linear and quadratic Boolean moment layers on the fixed reviewed section; no SAT",
              "source_sha256": {str(path): sha256(path.read_bytes()).hexdigest() for path in source_paths},
              "model_path": str(args.model_output), "model_sha256": sha256(args.model_output.read_bytes()).hexdigest(),
              "row_counts_by_degree_bound": {degree: len(indices) for degree, indices in model["row_indices_by_degree"].items()},
              "actual_raw_degree_histogram": dict(sorted(Counter(polynomial_degree(row["polynomial"])
                                                                 for row in model["rows"]).items())),
              "linear": linear, "quadratic_on_stable_space": quadratic,
              "short_source_certificates": source_certificates,
              "direct_assignment_checks": checks,
              "representative_projection_checks": {"all_63_quotient_coordinate_maps": True,
                                                   "all_1008_direction_quotient_incidents": True,
                                                   "all_16_offset_cosets_per_incident": True,
                                                   "constant_moments_auto_zero": True},
              "stable_free_original_indices": stable[3],
              "cpu_seconds": process_time() - started,
              "maximum_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (
                  1 if sys.platform == "darwin" else 1024),
              "complete_design_found": False}
    assert report["maximum_rss_bytes"] < 1_000_000_000
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"linear": linear,
                      "quadratic": {k: v for k, v in quadratic.items() if k not in
                                    ("moment_degree_drop", "joint_degree_drop")},
                      "moment_affine_consequences": moment_drop["affine_consequence_rank"],
                      "joint_affine_consequences": joint_drop["affine_consequence_rank"],
                      "cpu_seconds": report["cpu_seconds"],
                      "maximum_rss_bytes": report["maximum_rss_bytes"]}, indent=2))


if __name__ == "__main__":
    main()
