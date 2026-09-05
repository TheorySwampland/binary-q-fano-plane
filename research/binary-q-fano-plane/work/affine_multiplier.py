"""Bounded local-multiplier diagnostics on the certified 510-bit affine space.

Finite evaluation can certify that a listed polynomial span has no affine
consequence, but an equality found only in sampled evaluations is never treated
as a cubic polynomial identity. No SAT search or cubic monomial matrix is built.
"""

from __future__ import annotations

import argparse
from hashlib import sha256, shake_256
from itertools import combinations
import json
from pathlib import Path
import resource
import signal
from time import monotonic, process_time

from affine_obstruction import bits, geometry, parity_basis


DATA = Path(__file__).resolve().parent / "data"
CLOSURE = DATA / "affine-obstruction-closure.json"


class BudgetStop(Exception):
    pass


def insert(row, pivots):
    while row:
        lead = row.bit_length() - 1
        if lead not in pivots:
            pivots[lead] = row
            return True
        row ^= pivots[lead]
    return False


def reduce(row, pivots):
    while row:
        lead = row.bit_length() - 1
        if lead not in pivots:
            break
        row ^= pivots[lead]
    return row


def stable_geometry():
    data = geometry()
    record = json.loads(CLOSURE.read_text())
    for stage in record["degree_fall_round"]:
        rows, parity_rows, pivots, free, characters = data
        assert free == stage["free_original_indices"]
        extended = list(parity_rows)
        drop = stage["degree_drop"]
        assert len(drop["affine_consequence_basis_hex"]) == drop["affine_consequence_rank"]
        for encoded in drop["affine_consequence_basis_hex"]:
            polynomial = int(encoded, 16)
            extended.append((sum(1 << free[i] for i in bits(polynomial >> 1)), polynomial & 1))
        pivots, free = parity_basis(extended)
        data = rows, extended, pivots, free, characters
    assert len(free) == 510 and len(pivots) == 834
    return data


def evaluate(data, count, seed):
    rows, parity_rows, pivots, free, characters = data
    ones = (1 << count) - 1
    prefix_mask = (1 << (len(free) + 1)) - 1
    inputs = []
    for i in range(len(free)):
        value = int.from_bytes(shake_256(seed.encode() + i.to_bytes(4, "little"))
                               .digest((count + 7) // 8), "little") & ones
        inputs.append((value & ~prefix_mask) | (1 << (i + 1)))
    variables = [0] * 1344
    for original, value in zip(free, inputs):
        variables[original] = value
    for lead, (row, rhs) in sorted(pivots.items()):
        value = ones if rhs else 0
        for index in bits(row ^ (1 << lead)):
            value ^= variables[index]
        variables[lead] = value
    for row, rhs in parity_rows:
        value = 0
        for index in bits(row):
            value ^= variables[index]
        assert value == (ones if rhs else 0)
    character_values = []
    for character in characters:
        value = 0
        for index in bits(character):
            value ^= variables[index]
        character_values.append(value)
    quadratics = []
    for _, _, k, incident in rows:
        e1 = e2 = 0
        for index in incident:
            value = character_values[index]
            e2 ^= e1 & value
            e1 ^= value
        assert e1 == (ones if k & 1 else 0)
        quadratics.append(e2 ^ (ones if (k >> 1) & 1 else 0))
    return inputs, character_values, quadratics


def affine_test(pivots, equations, inputs, count):
    """An injective affine quotient on evaluations gives a rigorous exclusion."""
    ones = (1 << count) - 1
    enlarged = dict(pivots)
    for affine in [ones, *inputs]:
        insert(affine, enlarged)
    increment = len(enlarged) - len(pivots)
    result = {"evaluation_rank": len(pivots),
              "rank_with_all_affine_functions": len(enlarged),
              "affine_quotient_increment": increment,
              "affine_dimension": len(inputs) + 1,
              "no_affine_consequence_certified": increment == len(inputs) + 1}
    remainder = reduce(ones, pivots)
    result["constant_in_evaluation_span"] = not remainder
    if remainder:
        dual_rows = {lead: (row, 0) for lead, row in pivots.items()}
        dual_rows[remainder.bit_length() - 1] = remainder, 1
        dual = 0
        for lead, (row, rhs) in sorted(dual_rows.items()):
            if ((row & dual).bit_count() & 1) != rhs:
                dual |= 1 << lead
        assert dual.bit_count() & 1
        assert all(not ((row & dual).bit_count() & 1) for row in equations)
        result.update(odd_dual_evaluation_indices=list(bits(dual)),
                      odd_dual_support_size=dual.bit_count())
    return result


def local_check():
    reports = []
    for k in range(2, 6):
        n, p, c = 2 * k - 1, k & 1, (k >> 1) & 1
        columns = 1 << n
        evaluations = [0] * (2 * k + 1)
        for mask in range(columns):
            x = [(mask >> i) & 1 for i in range(n)]
            z = x + [p ^ (sum(x) & 1)]
            q = ((sum(z) >> 1) & 1) ^ c
            e1 = sum(x) & 1
            e2 = sum(x[i] * x[j] for i, j in combinations(range(n), 2)) & 1
            assert q == (e2 ^ ((1 ^ p) & e1) ^ c)
            evaluations[0] |= q << mask
            for i in range(2 * k):
                evaluations[i + 1] |= (z[i] & q) << mask
            for i in range(n):
                cubic = sum(x[a] * x[b] * x[d]
                            for a, b, d in combinations(range(n), 3)
                            if i in (a, b, d)) & 1
                pair = x[i] & ((sum(x) ^ x[i]) & 1)
                assert (x[i] & q) == (cubic ^ (p & pair) ^ ((1 ^ p ^ c) & x[i]))
        pivots = {}
        for value in evaluations:
            insert(value, pivots)
        expected = 2 if k == 2 else 2 * k
        assert len(pivots) == expected
        if k == 2:
            assert len(set(evaluations[1:])) == 1
        reports.append({"k": k, "local_free_bits": n, "exhaustive_assignments": columns,
                        "span_dimension": len(pivots),
                        "independent_cubic_multipliers": expected - 1})
    return reports


def polarization(data, count, seed, report, persist):
    """Certify independent cubic symbols via exact third-difference evaluations."""
    rows, parity_rows, pivots, free, character_forms = data
    ones = (1 << count) - 1
    fields = []
    for label in ("a", "b", "c"):
        variables = [0] * 1344
        for i, original in enumerate(free):
            variables[original] = int.from_bytes(shake_256(
                (seed + label).encode() + i.to_bytes(4, "little")).digest(count // 8), "little")
        for lead, (row, _) in sorted(pivots.items()):
            value = 0
            for index in bits(row ^ (1 << lead)):
                value ^= variables[index]
            variables[lead] = value
        for row, _ in parity_rows:
            value = 0
            for index in bits(row):
                value ^= variables[index]
            assert not value
        values = []
        for form in character_forms:
            value = 0
            for index in bits(form):
                value ^= variables[index]
            values.append(value)
        fields.append(values)
    particular = 0
    for lead, (row, rhs) in sorted(pivots.items()):
        if ((row & particular).bit_count() & 1) != rhs:
            particular ^= 1 << lead
    constants = [ones if (form & particular).bit_count() & 1 else 0 for form in character_forms]
    ranks, symbols = {}, []
    report.update(evaluation_points=count, evaluation_seed=seed,
                  evaluation_convention="Each column is one triple of homogeneous variations A,B,C; SHAKE256(seed+label+uint32 free index), low bits first.",
                  free_bits=len(free), third_difference_cube_vertices=8)
    persist("homogeneous character fields ready")
    for target_k in range(2, 6):
        added = 0
        for _, _, k, incident in rows:
            if k != target_k:
                continue
            bilinear = []
            for left, right in ((1, 2), (0, 2), (0, 1)):
                value = 0
                for index in incident:
                    value ^= fields[left][index] & fields[right][index]
                bilinear.append(value)
            cubes = []
            for vertex in range(8):
                e1 = e2 = 0
                for index in incident:
                    value = constants[index]
                    for axis in bits(vertex):
                        value ^= fields[axis][index]
                    e2 ^= e1 & value
                    e1 ^= value
                assert e1 == (ones if k & 1 else 0)
                cubes.append(e2 ^ (ones if (k >> 1) & 1 else 0))
            selected = incident[:1] if k == 2 else incident[:-1]
            for index in selected:
                value = 0
                for axis in range(3):
                    value ^= fields[axis][index] & bilinear[axis]
                direct = 0
                for vertex in range(8):
                    multiplier = constants[index]
                    for axis in bits(vertex):
                        multiplier ^= fields[axis][index]
                    direct ^= multiplier & cubes[vertex]
                assert value == direct
                symbols.append(value)
                insert(value, ranks)
                added += 1
        report["stage"].append({"largest_k_with_multiplier": target_k,
                                "multipliers_added": added, "cubic_symbols": len(symbols),
                                "cubic_symbol_rank_upper_bound": len(symbols),
                                "third_difference_evaluation_rank": len(ranks),
                                "exact_cubic_symbol_rank": len(ranks) if len(ranks) == len(symbols) else None,
                                "independent_cubic_symbols_certified": len(ranks) == len(symbols)})
        persist("cubic symbol through k=" + str(target_k))
    assert len(symbols) == 13059
    report["matrix_sha256"] = sha256(b"".join(value.to_bytes(count // 8, "little")
                                               for value in symbols)).hexdigest()
    report["no_new_quadratic_consequence_certified"] = len(ranks) == len(symbols)
    report["rank_bound_reason"] = "Finite third-difference evaluation rank <= cubic-symbol coefficient rank <= number of selected multiplier rows."


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DATA / "affine-multiplier.json")
    parser.add_argument("--seconds", type=int, default=27)
    parser.add_argument("--polarize", action="store_true")
    args = parser.parse_args()
    if not 1 <= args.seconds <= 27:
        parser.error("--seconds must be in [1,27]")
    started, cpu_started = monotonic(), process_time()
    report = {"status": "in progress", "wall_limit_seconds": args.seconds,
              "scope": "Local character multipliers of Q on the certified 510-bit affine space; no SAT.",
              "closure_sha256": sha256(CLOSURE.read_bytes()).hexdigest(),
              "stage": []}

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
        raise BudgetStop("wall guard")

    signal.signal(signal.SIGALRM, stop)
    signal.setitimer(signal.ITIMER_REAL, args.seconds)
    try:
        report["local_exhaustive_check"] = local_check()
        data = stable_geometry()
        if args.polarize:
            polarization(data, 16384, "binary-q-fano-affine-multiplier-polar-v1", report, persist)
            report["status"] = "completed cubic-symbol diagnostic; full rank certifies no lower-degree consequence from these local multipliers"
            persist("completed")
            return
        count, seed = 16384, "binary-q-fano-affine-multiplier-v1"
        inputs, characters, quadratics = evaluate(data, count, seed)
        report.update(free_bits=510, evaluation_points=count, evaluation_seed=seed,
                      evaluation_convention="First 511 points are 0 and units; remaining bits use SHAKE256(seed+uint32 index), low bits first.")
        pivots, equations = {}, list(quadratics)
        for value in quadratics:
            insert(value, pivots)
        assert len(pivots) == 1300
        report["stage"].append({"largest_k_with_multiplier": 0, "polynomial_rows": len(equations),
                                "polynomial_rank_upper_bound": 1300,
                                "exact_polynomial_rank": 1300,
                                **affine_test(pivots, equations, inputs, count)})
        persist("base quadratic space")
        for target_k in range(2, 6):
            added = 0
            for index, (_, _, k, incident) in enumerate(data[0]):
                if k != target_k:
                    continue
                selected = incident[:1] if k == 2 else incident[:-1]
                for character in selected:
                    value = characters[character] & quadratics[index]
                    equations.append(value)
                    insert(value, pivots)
                    added += 1
            stage = {"largest_k_with_multiplier": target_k, "multipliers_added": added,
                     "polynomial_rows": len(equations),
                     "polynomial_rank_upper_bound": 1300 + len(equations) - 1953,
                     "exact_polynomial_rank": len(pivots) if len(pivots) == 1300 + len(equations) - 1953 else None,
                     **affine_test(pivots, equations, inputs, count)}
            report["stage"].append(stage)
            persist("local multipliers through k=" + str(target_k))
        assert len(equations) == 15012
        report["matrix_sha256"] = sha256(b"".join(value.to_bytes(count // 8, "little")
                                                   for value in equations)).hexdigest()
        report["rank_bound_reason"] = "Finite evaluation rank <= polynomial rank <= certified base Q rank 1300 plus the number of selected multiplier rows."
        report["status"] = "completed finite evaluation diagnostic; only proved one-sided exclusions may be used"
        persist("completed")
    except BudgetStop as error:
        signal.setitimer(signal.ITIMER_REAL, 0)
        report["status"] = "budget stop; use completed stages only"
        report["stop_reason"] = str(error)
        persist("budget stop")
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)


if __name__ == "__main__":
    main()
