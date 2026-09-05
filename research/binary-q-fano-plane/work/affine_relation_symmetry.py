"""Exact C9 action on the 85 new affine Fourier relations, without SAT.

Uses the already independently checked degree-fall certificate. All original
affine rows retain their constant in bit zero. Quotient coordinate changes are
constructed from actual F_64 multiplication, including target complements.
"""

from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import resource
import signal
import sys
from time import monotonic, process_time

from affine_obstruction import bits, evaluate, geometry, quadratic_inputs
from independent_probe import SEEDS, all_lines, candidate_section, dot, mul


class Basis:
    def __init__(self, rows=()):
        self.pivots = {}
        for i, row in enumerate(rows):
            self.add(row, 1 << i)

    def reduce(self, row):
        source = 0
        while row:
            lead = row.bit_length() - 1
            if lead not in self.pivots:
                break
            value, provenance = self.pivots[lead]
            row ^= value
            source ^= provenance
        return row, source

    def add(self, row, source=0):
        remainder, used = self.reduce(row)
        if not remainder:
            return False
        self.pivots[remainder.bit_length() - 1] = remainder, source ^ used
        return True

    def __len__(self):
        return len(self.pivots)


def linear_combination(mask, rows):
    value = 0
    for i in bits(mask):
        value ^= rows[i]
    return value


def kernel(columns):
    basis = Basis()
    result = []
    for i, column in enumerate(columns):
        value, source = basis.reduce(column)
        source ^= 1 << i
        if value:
            basis.add(value, source)
        else:
            result.append(source)
    assert len(result) + len(basis) == len(columns)
    for row in result:
        assert linear_combination(row, columns) == 0
    return result


def quotient_geometry():
    section = candidate_section(SEEDS[0])
    residual = sorted((line for line in all_lines()
                       if not any(line <= block for block in section)),
                      key=lambda line: tuple(sorted(line)))
    complements, projections = [], []
    for line in residual:
        span, extra = set(line) | {0}, []
        for i in range(6):
            unit = 1 << i
            if unit not in span:
                extra.append(unit)
                span |= {v ^ unit for v in tuple(span)}
        coordinates = {}
        for mask in range(16):
            representative = linear_combination(mask, extra)
            for point in line | {0}:
                coordinates[representative ^ point] = mask
        assert len(coordinates) == 64
        complements.append(extra)
        projections.append(coordinates)
    return section, residual, complements, projections


def original_action(residual, complements, projections):
    scalar = 1
    for _ in range(7):
        scalar = mul(scalar, 2)
    inverse = next(x for x in range(1, 64) if mul(x, scalar) == 1)
    lookup = {line: i for i, line in enumerate(residual)}
    images = [0] * 1344
    block_action = []
    for j, line in enumerate(residual):
        target = lookup[frozenset(mul(scalar, x) for x in line)]
        columns = [projections[target][mul(scalar, unit)]
                   for unit in complements[j]]
        assert len(Basis(columns)) == 4
        for i, column in enumerate(columns):
            for k in bits(column):
                images[4 * target + k] ^= 1 << (4 * j + i)
        # Every quotient representative, not only the four chosen units.
        for x in range(64):
            assert projections[target][mul(scalar, x)] == linear_combination(
                projections[j][x], columns)
        block_action.append({"source": j, "target": target,
                             "coordinate_columns": columns})

    def pullback(row):
        return (linear_combination(row >> 1, images) << 1) | (row & 1)

    for i in range(1344):
        row = 1 << (i + 1)
        for _ in range(9):
            row = pullback(row)
        assert row == 1 << (i + 1)
    assert pullback(1) == 1
    return scalar, inverse, images, block_action, pullback


def affine_substitution(pivots, free):
    forms = [0] * 1344
    for j, i in enumerate(free):
        forms[i] = 1 << (j + 1)
    for i, (row, rhs) in sorted(pivots.items()):
        forms[i] = rhs ^ linear_combination(row ^ (1 << i), forms)

    def restrict(row):
        return (row & 1) ^ linear_combination(row >> 1, forms)

    def lift(row):
        return (row & 1) | sum(1 << (free[i] + 1) for i in bits(row >> 1))

    return forms, restrict, lift


def module_report(basis_rows, action):
    basis = Basis(basis_rows)
    assert len(basis) == len(basis_rows)
    columns = []
    for row in basis_rows:
        remainder, coordinates = basis.reduce(action(row))
        assert not remainder
        columns.append(coordinates)

    def act(value):
        return linear_combination(value, columns)

    cube = [act(act(column)) for column in columns]
    for i, row in enumerate(columns):
        value = 1 << i
        for _ in range(9):
            value = act(value)
        assert value == 1 << i
    fixed = kernel([column ^ (1 << i) for i, column in enumerate(columns)])
    fixed_cube = kernel([column ^ (1 << i) for i, column in enumerate(cube)])
    dimension = len(basis_rows)
    one, two, six = len(fixed), (len(fixed_cube) - len(fixed)) // 2, (
        dimension - len(fixed_cube)) // 6
    assert one + 2 * two + 6 * six == dimension
    return {"dimension": dimension,
            "fix_mu_dimension": len(fixed),
            "fix_mu_cubed_dimension": len(fixed_cube),
            "irreducible_multiplicities_degrees_1_2_6": [one, two, six],
            "action_columns_hex": [hex(v) for v in columns],
            "fixed_basis_hex": [hex(v) for v in fixed],
            "fixed_cube_basis_hex": [hex(v) for v in fixed_cube]}, columns


def direction_support(row):
    coordinates = row >> 1
    return [j for j in range(336) if (coordinates >> (4 * j)) & 15]


def geometric_relations(section, residual, complements, data, stage, restrict):
    """Codimension-two offset sums, with exact 16-Q polynomial witnesses."""
    rows = data[0]
    lookup = {(a, d): i for i, (a, d, _, _) in enumerate(rows)}
    by_flag, geometric_rows, labels, support_histogram = {}, [], [], Counter()
    for annihilator in sorted(all_lines(), key=lambda line: tuple(sorted(line))):
        space = frozenset(x for x in range(1, 64)
                          if all(not dot(a, x) for a in annihilator))
        assert len(space) == 15
        internal = sum(block <= space for block in section)
        inside = [j for j, line in enumerate(residual) if line <= space]
        assert internal in (0, 1) and len(inside) == 20 - 4 * internal
        for a in sorted(annihilator):
            polynomial = sum(dot(a, unit) << (4 * j + k + 1)
                             for j in inside for k, unit in enumerate(complements[j]))
            assert len(direction_support(polynomial)) == len(inside)
            by_flag[a, annihilator] = polynomial
            geometric_rows.append(polynomial)
            labels.append({"a": a, "annihilator": sorted(annihilator),
                           "internal_blocks": internal})
            support_histogram[len(inside)] += 1

    count, inputs = quadratic_inputs(len(data[3]))
    quadratics = evaluate(*data, count, inputs, False)
    ones = (1 << count) - 1
    witnesses, consequences = [], []
    for a in range(1, 64):
        span, other = {0, a}, []
        for i in range(6):
            unit = 1 << i
            if unit not in span:
                other.append(unit)
                span |= {x ^ unit for x in tuple(span)}
        assert len(other) == 5
        for b in other:
            source = sum(1 << lookup[a, d] for d in range(1, 64)
                         if not dot(a, d) and dot(b, d))
            assert source.bit_count() == 16
            original = by_flag[a, frozenset((a, b, a ^ b))]
            consequence = restrict(original)
            expected = (ones if consequence & 1 else 0) ^ linear_combination(
                consequence >> 1, inputs)
            assert linear_combination(source, quadratics) == expected
            consequences.append(consequence)
            witnesses.append({"a": a, "b": b,
                              "source_quadratic_mask_hex": hex(source),
                              "original_affine_row_hex": hex(original),
                              "restricted_affine_row_hex": hex(consequence),
                              "direction_support": direction_support(original)})
    assert len(witnesses) == 315
    del quadratics, inputs
    recorded = [int(row, 16) for row in stage["degree_drop"][
        "affine_consequence_basis_hex"]]
    natural_basis = Basis(consequences)
    full_restricted = [restrict(row) for row in geometric_rows]
    assert all(natural_basis.reduce(row)[0] == 0 for row in recorded)
    assert all(Basis(recorded).reduce(row)[0] == 0 for row in consequences)
    assert all(natural_basis.reduce(row)[0] == 0 for row in full_restricted)
    return {"four_spaces": 651, "scalar_flag_rows": len(geometric_rows),
            "original_geometric_row_rank": len(Basis(geometric_rows)),
            "restricted_geometric_row_rank": len(Basis(full_restricted)),
            "natural_generators": len(witnesses),
            "natural_generator_rank_modulo_parity": len(natural_basis),
            "scalar_direction_support_histogram": dict(sorted(support_histogram.items())),
            "all_raw_constants_zero": all(not (row & 1) for row in geometric_rows),
            "all_315_source_masks_have_16_rows": True,
            "full_quadratic_evaluation_points_per_identity": count,
            "all_315_exact_boolean_polynomial_identities_verified": True,
            "same_space_as_the_recorded_85_relations": True,
            "witnesses": witnesses}, geometric_rows, labels


def geometric_orbit_generators(geometric_rows, labels, restrict, pullback,
                               relations, columns):
    """Choose short geometric rows whose C9 orbits generate the quotient."""
    basis = Basis(relations)
    row_lookup = {row: i for i, row in enumerate(geometric_rows)}
    assert len(row_lookup) == len(geometric_rows)
    visited, candidates = set(), []
    for j, original in enumerate(geometric_rows):
        if j in visited:
            continue
        row, orbit, indices = original, [], []
        for _ in range(9):
            index = row_lookup[row]
            indices.append(index)
            visited.add(index)
            remainder, coordinates = basis.reduce(restrict(row))
            assert not remainder
            orbit.append(coordinates)
            row = pullback(row)
        assert row == original and len(set(indices)) == 9
        candidates.append({"row_index": j, "orbit": orbit,
                           "geometric_indices": indices})
    assert len(candidates) == 217
    generated, selected = Basis(), []
    while len(generated) < 85:
        best, best_basis, key = None, None, None
        for candidate in candidates:
            test = Basis()
            test.pivots = dict(generated.pivots)
            for value in candidate["orbit"]:
                test.add(value)
            index = candidate["row_index"]
            score = (len(test), -len(direction_support(geometric_rows[index])), -index)
            if key is None or score > key:
                best, best_basis, key = candidate, test, score
        assert len(best_basis) > len(generated)
        index = best["row_index"]
        selected.append({**labels[index],
                         "original_affine_row_hex": hex(geometric_rows[index]),
                         "direction_support": direction_support(geometric_rows[index]),
                         "new_dimensions": len(best_basis) - len(generated),
                         "orbit_module_rank": len(Basis(best["orbit"])),
                         "orbit_coordinates_hex": [hex(v) for v in best["orbit"]],
                         "orbit_flags": [labels[j] for j in best["geometric_indices"]]})
        generated = best_basis
        candidates.remove(best)
    assert len(generated) == 85
    return {"all_flag_orbits": 217, "all_flag_orbit_length": 9,
            "selected_orbit_count": len(selected),
            "generators": selected}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path(__file__).with_name(
        "data") / "affine-obstruction-closure.json")
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name(
        "data") / "affine-relation-symmetry.json")
    parser.add_argument("--seconds", type=int, default=25)
    args = parser.parse_args()
    if not 1 <= args.seconds <= 29:
        parser.error("CPU budget must be between one and 29 seconds")
    started, cpu = monotonic(), process_time()

    def stop(*_):
        raise TimeoutError("Exact computation exceeded its CPU budget")

    signal.signal(signal.SIGXCPU, stop)
    resource.setrlimit(resource.RLIMIT_CPU, (args.seconds, args.seconds + 1))
    source_bytes = args.input.read_bytes()
    closure = json.loads(source_bytes)
    stage = closure["degree_fall_round"][0]
    drop = stage["degree_drop"]
    data = geometry()
    rows, parity_rows, pivots, free, _ = data
    assert free == stage["free_original_indices"]
    relations = [int(v, 16) for v in drop["affine_consequence_basis_hex"]]
    assert len(relations) == 85 and len(Basis(relations)) == 85
    assert Basis(relations).reduce(1)[0]
    section, residual, complements, projections = quotient_geometry()
    scalar, inverse, images, block_action, pullback = original_action(
        residual, complements, projections)
    forms, restrict, lift = affine_substitution(pivots, free)
    parity_basis = [(row << 1) | rhs for row, rhs in pivots.values()]
    for row, rhs in parity_rows:
        affine = (row << 1) | rhs
        assert restrict(affine) == restrict(pullback(affine)) == 0
    lifted = [lift(row) for row in relations]
    module, columns = module_report(relations, lambda row: restrict(pullback(lift(row))))
    parity_module, _ = module_report(parity_basis, pullback)
    enlarged_module, _ = module_report(parity_basis + lifted, pullback)
    assert [enlarged_module[key] - parity_module[key] for key in
            ("fix_mu_dimension", "fix_mu_cubed_dimension")] == [
                module["fix_mu_dimension"], module["fix_mu_cubed_dimension"]]
    assert [b - a for a, b in zip(
        parity_module["irreducible_multiplicities_degrees_1_2_6"],
        enlarged_module["irreducible_multiplicities_degrees_1_2_6"])] == module[
            "irreducible_multiplicities_degrees_1_2_6"]
    geometric, geometric_rows, geometric_labels = geometric_relations(
        section, residual, complements, data, stage, restrict)
    assert len(Basis(parity_basis + geometric_rows)) == 834
    geometric_orbits = geometric_orbit_generators(
        geometric_rows, geometric_labels, restrict, pullback, relations, columns)

    # Geometric (a,d) pullback of each Q is an exact permutation of all rows.
    lookup = {(a, d): i for i, (a, d, _, _) in enumerate(rows)}
    q_permutation = []
    for a, d, k, _ in rows:
        character = sum(dot(a, mul(scalar, 1 << i)) << i for i in range(6))
        j = lookup[character, mul(inverse, d)]
        assert rows[j][2] == k
        q_permutation.append(j)
    assert len(set(q_permutation)) == 1953

    def act(value):
        return linear_combination(value, columns)

    # Explicit orbit generators, ordered by support in the original quotient
    # variables. This is a deterministic generating set, not a minimum claim.
    order = sorted(range(85), key=lambda j: (
        len(direction_support(lifted[j])), (lifted[j] >> 1).bit_count(), j))
    generated, generators = Basis(), []
    for j in order:
        orbit, value = [], 1 << j
        for _ in range(9):
            orbit.append(value)
            value = act(value)
        before = len(generated)
        for value in orbit:
            generated.add(value)
        if len(generated) != before:
            generators.append({"basis_index": j,
                               "raw_affine_row_hex": hex(lifted[j]),
                               "direction_support": direction_support(lifted[j]),
                               "variable_weight": (lifted[j] >> 1).bit_count(),
                               "orbit_module_rank": len(Basis(orbit)),
                               "new_dimensions": len(generated) - before,
                               "orbit_coordinates_hex": [hex(v) for v in orbit]})
    assert len(generated) == 85
    report = {"scope": "C9 module of the 85 proven affine consequences modulo E1; no SAT and no extension claim",
              "input_path": str(args.input),
              "input_sha256": sha256(source_bytes).hexdigest(),
              "encoding": "affine bit0 constant; original bit i+1 is quotient coordinate i",
              "scalar_mu": scalar, "scalar_mu_inverse": inverse,
              "original_variables": 1344, "parity_free_variables": 595,
              "relation_module": module,
              "parity_module": {k: v for k, v in parity_module.items()
                                if not k.endswith("hex")},
              "enlarged_module": {k: v for k, v in enlarged_module.items()
                                  if not k.endswith("hex")},
              "geometric_relations": geometric,
              "geometric_orbit_generators": geometric_orbits,
              "coordinate_block_action": block_action,
              "quadratic_row_pullback_permutation": q_permutation,
              "basis_direction_support_histogram": dict(sorted(Counter(
                  len(direction_support(row)) for row in lifted).items())),
              "orbit_generator_count": len(generators),
              "orbit_generators": generators,
              "checks": {"all_64_representatives_each_direction": True,
                         "action_order_nine_on_all_original_coordinates": True,
                         "constant_coordinate_retained": True,
                         "all_parity_rows_preserved": True,
                         "new_relation_space_preserved": True,
                         "quotient_fixed_dimensions_match_difference": True,
                         "all_1953_quadratic_row_labels_permuted": True},
              "wall_seconds": monotonic() - started,
              "cpu_seconds": process_time() - cpu,
              "maximum_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (
                  1 if sys.platform == "darwin" else 1024)}
    assert report["maximum_rss_bytes"] < 1_000_000_000
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: report[k] for k in (
        "scope", "basis_direction_support_histogram", "orbit_generator_count",
        "cpu_seconds", "maximum_rss_bytes")}, indent=2))
    print(json.dumps({"module": {k: v for k, v in module.items()
                                 if not k.endswith("hex")}}, indent=2))
    print(json.dumps({"geometric_relations": {k: v for k, v in geometric.items()
                                              if k != "witnesses"}}, indent=2))
    print(json.dumps({"geometric_orbit_generators": {k: v for k, v in geometric_orbits.items()
                                                    if k != "generators"}}, indent=2))


if __name__ == "__main__":
    main()
