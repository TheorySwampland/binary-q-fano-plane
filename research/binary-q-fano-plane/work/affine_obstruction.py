"""Bounded exact diagnostics for low-degree affine Fourier obstructions.

No SAT search. Quadratic coefficient rank is computed by its injective
evaluation on inputs of weight at most two. A separate finite evaluation test
can rule out constant-coefficient combinations of the quadratic and quartic
equations without asserting their simultaneous Boolean satisfiability.
"""

from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256, shake_256
import json
from pathlib import Path
import resource
import signal
from time import monotonic, process_time

from independent_probe import SEEDS, all_lines, candidate_section, dot, mul


class BudgetStop(Exception):
    pass


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def parity_basis(parity_rows):
    pivots = {}
    for row, rhs in parity_rows:
        while row:
            lead = row.bit_length() - 1
            if lead not in pivots:
                pivots[lead] = row, rhs
                break
            old, value = pivots[lead]
            row, rhs = row ^ old, rhs ^ value
        assert row or not rhs
    return pivots, [i for i in range(1344) if i not in pivots]


def geometry():
    section = candidate_section(SEEDS[0])
    residual = sorted((line for line in all_lines()
                       if not any(line <= block for block in section)),
                      key=lambda line: tuple(sorted(line)))
    complement = []
    for line in residual:
        span, extra = set(line) | {0}, []
        for i in range(6):
            unit = 1 << i
            if unit not in span:
                extra.append(unit)
                span |= {v ^ unit for v in tuple(span)}
        assert len(extra) == 4 and len(span) == 64
        complement.append(extra)
    character_index, characters = {}, []
    for a in range(1, 64):
        for j, line in enumerate(residual):
            if any(dot(a, x) for x in line):
                continue
            character_index[a, j] = len(characters)
            characters.append(sum(dot(a, unit) << (4 * j + i)
                                  for i, unit in enumerate(complement[j])))
    rows, parity_rows = [], []
    for a in range(1, 64):
        internal = [block for block in section if all(not dot(a, x) for x in block)]
        assert len(internal) == 5
        for d in range(1, 64):
            if dot(a, d):
                continue
            incident = [character_index[a, j] for j, line in enumerate(residual)
                        if d in line and (a, j) in character_index]
            k = 5 - sum(d in block for block in internal)
            assert len(incident) == 2 * k
            row = 0
            for index in incident:
                row ^= characters[index]
            parity_rows.append((row, k & 1))
            rows.append((a, d, k, incident))
    pivots, free = parity_basis(parity_rows)
    assert len(section) == 45 and len(residual) == 336
    assert len(characters) == 5040 and len(rows) == 1953
    assert len(pivots) == 749 and len(free) == 595
    return rows, parity_rows, pivots, free, characters


def quadratic_inputs(dimension):
    """Columns correspond to 0, then units, then pairs in lexicographic order."""
    count = 1 + dimension + dimension * (dimension - 1) // 2
    storage = [bytearray((count + 7) // 8) for _ in range(dimension)]
    for i, value in enumerate(storage):
        value[(i + 1) // 8] |= 1 << ((i + 1) % 8)
    position = dimension + 1
    for i in range(dimension):
        for j in range(i + 1, dimension):
            byte, bit = position // 8, 1 << (position % 8)
            storage[i][byte] |= bit
            storage[j][byte] |= bit
            position += 1
    assert position == count
    return count, [int.from_bytes(value, "little") for value in storage]


def sample_inputs(dimension, count, seed):
    values = [int.from_bytes(shake_256(seed.encode() + i.to_bytes(4, "little"))
                             .digest((count + 7) // 8), "little")
              & ((1 << count) - 1) for i in range(dimension)]
    return count, values


def evaluate(rows, parity_rows, pivots, free, characters, count, inputs, quartic):
    ones = (1 << count) - 1
    variables = [0] * 1344
    for index, value in zip(free, inputs):
        variables[index] = value
    for index, (row, rhs) in sorted(pivots.items()):
        value = ones if rhs else 0
        for j in bits(row ^ (1 << index)):
            value ^= variables[j]
        variables[index] = value
    for row, rhs in parity_rows:
        value = 0
        for j in bits(row):
            value ^= variables[j]
        assert value == (ones if rhs else 0)
    values = []
    for character in characters:
        value = 0
        for j in bits(character):
            value ^= variables[j]
        values.append(value)
    equations, quartics = [], []
    for _, _, k, incident in rows:
        weight_bits = [0, 0, 0, 0]
        for index in incident:
            carry = values[index]
            for j in range(4):
                old = weight_bits[j]
                weight_bits[j] ^= carry
                carry &= old
        assert weight_bits[0] == (ones if k & 1 else 0)
        equations.append(weight_bits[1] ^ (ones if (k >> 1) & 1 else 0))
        if quartic:
            quartics.append(weight_bits[2] ^ (ones if (k >> 2) & 1 else 0))
        # Independent elementary-symmetric recurrence verifies the bit lift.
        e1 = e2 = e3 = e4 = 0
        for index in incident:
            value = values[index]
            e4 ^= e3 & value
            e3 ^= e2 & value
            e2 ^= e1 & value
            e1 ^= value
        assert e1 == weight_bits[0] and e2 == weight_bits[1]
        assert e4 == weight_bits[2]
    return equations + quartics


def span_test(equations, count):
    """Return ranks and either a row combination or a separating dual vector."""
    pivots = {}
    for index, value in enumerate(equations):
        provenance = 1 << index
        while value:
            lead = value.bit_length() - 1
            if lead not in pivots:
                pivots[lead] = value, provenance
                break
            old, source = pivots[lead]
            value, provenance = value ^ old, provenance ^ source
    rank = len(pivots)
    ones = (1 << count) - 1
    remainder, provenance = ones, 0
    while remainder:
        lead = remainder.bit_length() - 1
        if lead not in pivots:
            break
        old, source = pivots[lead]
        remainder, provenance = remainder ^ old, provenance ^ source
    if not remainder:
        check = 0
        for index in bits(provenance):
            check ^= equations[index]
        assert check == ones
        return {"rank": rank, "rank_with_constant": rank,
                "constant_in_evaluation_span": True,
                "equation_combination": list(bits(provenance))}

    dual_rows = {lead: (value, 0) for lead, (value, _) in pivots.items()}
    dual_rows[remainder.bit_length() - 1] = remainder, 1
    dual = 0
    for lead, (row, rhs) in sorted(dual_rows.items()):
        if ((row & dual).bit_count() & 1) != rhs:
            dual |= 1 << lead
    assert dual.bit_count() & 1
    assert all(not ((row & dual).bit_count() & 1) for row in equations)
    return {"rank": rank, "rank_with_constant": rank + 1,
            "constant_in_evaluation_span": False,
            "dual_evaluation_indices": list(bits(dual)),
            "dual_support_size": dual.bit_count()}


def quadratic_degree_drop(equations, inputs, count):
    """Compute all affine-linear consequences in the constant span of Q."""
    dimension = len(inputs)
    units = (1 << dimension) - 1
    ones = (1 << count) - 1
    leading_pivots, affine_consequences = {}, []
    degree_histogram = Counter()
    for source_index, original in enumerate(equations):
        provenance = 1 << source_index
        constant = original & 1
        coefficients = ((original >> 1) & units) ^ (units if constant else 0)
        affine = ones if constant else 0
        for i in bits(coefficients):
            affine ^= inputs[i]
        leading = original ^ affine
        degree_histogram["quadratic" if leading else "linear" if coefficients
                         else "constant_one" if constant else "zero"] += 1
        assert not (leading & ((1 << (dimension + 1)) - 1))
        while leading:
            index = leading.bit_length() - 1
            if index not in leading_pivots:
                leading_pivots[index] = leading, original, provenance
                break
            old, full, source = leading_pivots[index]
            leading, original = leading ^ old, original ^ full
            provenance ^= source
        if not leading and original:
            constant = original & 1
            coefficients = ((original >> 1) & units) ^ (units if constant else 0)
            check = ones if constant else 0
            for i in bits(coefficients):
                check ^= inputs[i]
            assert check == original
            affine_consequences.append(((coefficients << 1) | constant, provenance))
    pivots = {}
    for value, provenance in affine_consequences:
        while value:
            lead = value.bit_length() - 1
            if lead not in pivots:
                pivots[lead] = value, provenance
                break
            old, source = pivots[lead]
            value, provenance = value ^ old, provenance ^ source
    basis = [value for _, value in sorted(pivots.items())]
    for polynomial, provenance in basis:
        original = 0
        for index in bits(provenance):
            original ^= equations[index]
        expected = ones if polynomial & 1 else 0
        for index in bits(polynomial >> 1):
            expected ^= inputs[index]
        assert original == expected
    return {"homogeneous_quadratic_rank": len(leading_pivots),
            "affine_consequence_rank": len(pivots),
            "equation_degree_histogram": dict(degree_histogram),
            "affine_consequence_basis_hex": [hex(value) for value, _ in basis],
            "affine_consequence_source_hex": [hex(source) for _, source in basis],
            "affine_basis_variable_weight_histogram": dict(sorted(Counter(
                (value >> 1).bit_count() for value, _ in basis).items())),
            "affine_basis_rhs_histogram": dict(sorted(Counter(value & 1 for value, _ in basis).items())),
            "affine_basis_encoding": "bit0 constant; biti+1 coefficient of free variable i"}


def iterate(data, report, persist):
    report["degree_fall_round"] = []
    for iteration in range(12):
        rows, parity_rows, pivots, free, characters = data
        count, inputs = quadratic_inputs(len(free))
        equations = evaluate(*data, count, inputs, False)
        result = span_test(equations, count)
        degree_drop = quadratic_degree_drop(equations, inputs, count)
        assert (degree_drop["homogeneous_quadratic_rank"]
                + degree_drop["affine_consequence_rank"] == result["rank"])
        stage = {"round": iteration, "free_bits": len(free),
                 "free_original_indices": free,
                 "evaluation_points": count, "equations": len(equations),
                 **result, "degree_drop": degree_drop}
        report["degree_fall_round"].append(stage)
        persist("degree fall round " + str(iteration))
        if result["constant_in_evaluation_span"]:
            report["degree_fall_status"] = "quadratic contradiction with recursively checkable linear-consequence certificate"
            return
        if not degree_drop["affine_consequence_rank"]:
            report["degree_fall_status"] = "stable: no further affine consequence in the constant span of current quadratics"
            break
        extended = list(parity_rows)
        for encoded in degree_drop["affine_consequence_basis_hex"]:
            polynomial = int(encoded, 16)
            row = sum(1 << free[i] for i in bits(polynomial >> 1))
            extended.append((row, polynomial & 1))
        new_pivots, new_free = parity_basis(extended)
        assert len(new_free) == len(free) - degree_drop["affine_consequence_rank"]
        data = rows, extended, new_pivots, new_free, characters
        del inputs, equations
    else:
        report["degree_fall_status"] = "round limit; closure not asserted"
        return
    seed = "binary-q-fano-affine-obstruction-stable-v1"
    count, inputs = sample_inputs(len(data[3]), 4096, seed)
    equations = evaluate(*data, count, inputs, True)
    result = span_test(equations, count)
    upper_bound = report["degree_fall_round"][-1]["rank"] + 1953
    report["stable_quadratic_and_quartic"] = {
        "free_bits": len(data[3]), "equations": len(equations),
        "evaluation_points": count, "evaluation_seed": seed,
        "coefficient_rank_upper_bound": upper_bound,
        "coefficient_rank_exact": result["rank"] == upper_bound,
        **result,
    }


def symmetry_and_energy():
    section = candidate_section(SEEDS[0])
    residual = sorted((line for line in all_lines()
                       if not any(line <= block for block in section)),
                      key=lambda line: tuple(sorted(line)))
    powers = [1]
    for _ in range(62):
        powers.append(mul(powers[-1], 2))
    logarithm = {value: i for i, value in enumerate(powers)}
    exponent_section = {frozenset(logarithm[x] for x in block) for block in section}
    stabilizer = []
    for frobenius in range(6):
        for shift in range(63):
            image = {frozenset(((1 << frobenius) * x + shift) % 63 for x in block)
                     for block in exponent_section}
            if image == exponent_section:
                stabilizer.append([frobenius, shift])
    assert stabilizer == [[0, shift] for shift in range(0, 63, 7)]
    remaining, orbit_sizes = set(residual), Counter()
    while remaining:
        line = min(remaining, key=lambda item: tuple(sorted(item)))
        orbit = {frozenset(powers[(logarithm[x] + shift) % 63] for x in line)
                 for shift in range(0, 63, 7)}
        assert orbit <= remaining
        remaining -= orbit
        orbit_sizes[len(orbit)] += 1
    assert orbit_sizes == {3: 7, 9: 35}

    rows, _, pivots, free, characters = geometry()
    solution = 0
    for index, (row, rhs) in sorted(pivots.items()):
        if dot(row, solution) != rhs:
            solution ^= 1 << index
    offsets = []
    for j, line in enumerate(residual):
        span, offset, coordinate = set(line) | {0}, 0, 0
        for i in range(6):
            unit = 1 << i
            if unit not in span:
                if (solution >> (4 * j + coordinate)) & 1:
                    offset ^= unit
                coordinate += 1
                span |= {v ^ unit for v in tuple(span)}
        offsets.append(offset)
    character_values = [dot(character, solution) for character in characters]
    energy = sum((2 * k - 2 * sum(character_values[j] for j in incident)) ** 2
                 for _, _, k, incident in rows)
    pairs = conflicts = 0
    for i, left in enumerate(residual):
        for j in range(i + 1, len(residual)):
            right = residual[j]
            if not left & right:
                continue
            pairs += 1
            span = {a ^ b for a in left | {0} for b in right | {0}}
            assert len(span) == 8
            conflicts += (offsets[i] ^ offsets[j]) in span
    assert pairs == 7560 and energy == 16 * conflicts
    return {"semilinear_stabilizer_frobenius_shift": stabilizer,
            "semilinear_stabilizer_order": len(stabilizer),
            "residual_scalar_orbit_histogram": dict(orbit_sizes),
            "full_linear_stabilizer_computed": False,
            "intersecting_direction_pairs": pairs,
            "particular_parity_solution_conflicts": conflicts,
            "particular_parity_solution_fourier_square_sum": energy,
            "symmetry_scope": "Lexicographic representative after translation normalization; no invariant-solution assumption."}


def verify_closure(path):
    """Check recorded polynomial combinations without repeating the rank search."""
    started = monotonic()
    record = json.loads(path.read_text())
    data = geometry()
    checked = 0
    for stage in record["degree_fall_round"]:
        rows, parity_rows, pivots, free, characters = data
        assert free == stage["free_original_indices"]
        count, inputs = quadratic_inputs(len(free))
        equations = evaluate(*data, count, inputs, False)
        ones = (1 << count) - 1
        if not stage["constant_in_evaluation_span"]:
            dual = sum(1 << i for i in stage["dual_evaluation_indices"])
            assert dual.bit_count() & 1
            assert all(not dot(row, dual) for row in equations)
        else:
            total = 0
            for i in stage["equation_combination"]:
                total ^= equations[i]
            assert total == ones
        extended = list(parity_rows)
        drops = stage["degree_drop"]
        assert (len(drops["affine_consequence_basis_hex"])
                == len(drops["affine_consequence_source_hex"])
                == drops["affine_consequence_rank"])
        for encoded, source in zip(drops["affine_consequence_basis_hex"],
                                   drops["affine_consequence_source_hex"]):
            polynomial, provenance = int(encoded, 16), int(source, 16)
            actual = 0
            for index in bits(provenance):
                actual ^= equations[index]
            expected = ones if polynomial & 1 else 0
            for index in bits(polynomial >> 1):
                expected ^= inputs[index]
            assert actual == expected
            extended.append((sum(1 << free[i] for i in bits(polynomial >> 1)), polynomial & 1))
            checked += 1
        new_pivots, new_free = parity_basis(extended)
        assert len(new_free) == len(free) - drops["affine_consequence_rank"]
        data = rows, extended, new_pivots, new_free, characters
    stable = record.get("stable_quadratic_and_quartic")
    if stable and not stable["constant_in_evaluation_span"]:
        count, inputs = sample_inputs(len(data[3]), stable["evaluation_points"], stable["evaluation_seed"])
        equations = evaluate(*data, count, inputs, True)
        dual = sum(1 << i for i in stable["dual_evaluation_indices"])
        assert dual.bit_count() & 1
        assert all(not dot(row, dual) for row in equations)
    return {"verified_affine_polynomial_identities": checked,
            "verified_final_free_bits": len(data[3]),
            "verified_odd_duals": True,
            "rank_search_repeated": False,
            "symmetry_and_energy": symmetry_and_energy(),
            "elapsed_seconds": round(monotonic() - started, 6),
            "scope": "Checks stored identities and separating duals; no full affine solution or UNSAT certificate."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).parent / "data/affine-obstruction.json")
    parser.add_argument("--seconds", type=int, default=27)
    parser.add_argument("--iterate", action="store_true")
    parser.add_argument("--verify", type=Path)
    args = parser.parse_args()
    if not 1 <= args.seconds <= 27:
        parser.error("--seconds must be in [1,27] under this diagnostic budget")
    if args.verify:
        result = verify_closure(args.verify)
        output = args.verify.with_name(args.verify.stem + ".verification.json")
        output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
        print(json.dumps(result, indent=2))
        return
    started, cpu_started = monotonic(), process_time()
    report = {"status": "in progress", "wall_limit_seconds": args.seconds,
              "scope": "Fixed explicit 45-block section only; no SAT or invariance assumption."}

    def persist(phase):
        report.update(phase=phase, elapsed_seconds=round(monotonic() - started, 6),
                      cpu_seconds=round(process_time() - cpu_started, 6),
                      peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        if report["peak_rss_bytes"] >= 900_000_000 and phase != "budget stop":
            raise BudgetStop("memory guard")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps({key: report[key] for key in
                          ("phase", "elapsed_seconds", "cpu_seconds", "peak_rss_bytes")}), flush=True)

    signal.signal(signal.SIGALRM, lambda *_: (_ for _ in ()).throw(BudgetStop("wall guard")))
    signal.setitimer(signal.ITIMER_REAL, args.seconds)
    try:
        data = geometry()
        rows, parity_rows, pivots, free, characters = data
        report["geometry"] = {"section_blocks": 45, "residual_directions": 336,
                              "original_offset_bits": 1344, "parity_rank": 749,
                              "free_bits": 595, "character_bits": 5040,
                              "fourier_rows": 1953,
                              "k_histogram": dict(Counter(row[2] for row in rows))}
        persist("geometry and parity complete")
        if args.iterate:
            iterate(data, report, persist)
            report["status"] = "completed degree-fall diagnostic; inspect degree_fall_status for mathematical outcome"
            persist("completed")
            return
        count, inputs = quadratic_inputs(len(free))
        equations = evaluate(*data, count, inputs, False)
        report["quadratic"] = {"evaluation_points": count,
                               "evaluation_set": "all free-bit vectors of weight at most two",
                               "equations": len(equations),
                               "monomials_including_constant": count}
        persist("quadratic evaluation complete")
        result = span_test(equations, count)
        report["quadratic"].update(result)
        report["quadratic"]["degree_drop"] = quadratic_degree_drop(equations, inputs, count)
        degree_drop = report["quadratic"]["degree_drop"]
        assert (degree_drop["homogeneous_quadratic_rank"]
                + degree_drop["affine_consequence_rank"] == result["rank"])
        report["quadratic"]["matrix_sha256"] = sha256(b"".join(
            value.to_bytes((count + 7) // 8, "little") for value in equations)).hexdigest()
        del equations, inputs
        persist("exact quadratic span complete")

        seed = "binary-q-fano-affine-obstruction-v1"
        count, inputs = sample_inputs(len(free), 4096, seed)
        equations = evaluate(*data, count, inputs, True)
        result = span_test(equations, count)
        coefficient_rank_upper_bound = report["quadratic"]["rank"] + 1953
        rank_is_exact = result["rank"] == coefficient_rank_upper_bound
        report["quadratic_and_quartic"] = {
            "evaluation_points": count, "evaluation_seed": seed,
            "evaluation_generator": "SHAKE256(seed UTF-8 + variable index uint32 little-endian), low bits first",
            "equations": len(equations), "quadratic_rows": 1953, "quartic_rows": 1953,
            "coefficient_rank_upper_bound": coefficient_rank_upper_bound,
            "coefficient_rank_exact": rank_is_exact,
            "rank_scope": ("Exact polynomial rank: evaluation rank attains quadratic rank plus the number of quartic rows."
                           if rank_is_exact else "Evaluation rank only; full polynomial rank not determined."),
            **result,
        }
        report["quadratic_and_quartic"]["matrix_sha256"] = sha256(b"".join(
            value.to_bytes((count + 7) // 8, "little") for value in equations)).hexdigest()
        report["status"] = "completed finite diagnostic; no full affine satisfiability conclusion"
        persist("completed")
    except BudgetStop as error:
        report["status"] = "budget stop; only completed phases may be used"
        report["stop_reason"] = str(error)
        signal.setitimer(signal.ITIMER_REAL, 0)
        persist("budget stop")
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)


if __name__ == "__main__":
    main()
