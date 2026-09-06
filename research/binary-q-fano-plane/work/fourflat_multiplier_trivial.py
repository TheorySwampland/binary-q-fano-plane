"""Prepared single 1920-by-2048 full-function trace diagnostic.

Negative evaluation certificates are exact exclusions. Evaluation membership
is only a candidate, regardless of the evaluation rank. No trial prefix.
"""

from time import process_time, monotonic

CPU_STARTED, WALL_STARTED = process_time(), monotonic()

from hashlib import sha256, shake_256
from itertools import combinations
import json
from pathlib import Path
import resource
import signal

from affine_multiplier import stable_geometry
from fourflat_obstruction import fourflat_rows
from independent_probe import SEEDS, all_lines, candidate_section, dot, mul


DATA = Path(__file__).resolve().parent / "data"
OUTPUT = DATA / "fourflat-multiplier-trivial.json"
COUNT = 2048
SEED = "binary-q-fano-trivial-full-function-v1"
FROZEN_INPUT = {
    "fourflat-multiplier-residue.json": "18cb147832d5b340768df202db15a9855d3be795a5d945ff3e013d0f191f1e4f",
    "fourflat-multiplier-residue.verification.json": "56c77f0b4fd9863e7a9b06694d47948db4e6d5b243f8de331e03fa89b920fda7",
    "affine-moment-cubic.json": "40474a555a4a25b5514d2839b7b49416e07ea135d7ded2cfff7bc0a63ffdf281",
    "affine-moment-multiplier.json": "71711502bb50a0e4100d4eb175791f0b744dfdbe2a9258b5a43f01ed6ef7b851",
}


def positions(value):
    while value:
        bit = value & -value
        yield bit.bit_length() - 1
        value ^= bit


def xor(values):
    result = 0
    for value in values:
        result ^= value
    return result


def guard():
    if process_time() - CPU_STARTED >= 2.85:
        raise TimeoutError("2.85 CPU second guard")
    if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss >= 100_000_000:
        raise TimeoutError("100 MB RSS guard")


def load_inputs(report):
    records = {}
    for name, digest in FROZEN_INPUT.items():
        blob = (DATA / name).read_bytes()
        assert sha256(blob).hexdigest() == digest
        records[name] = json.loads(blob)
    residue = records["fourflat-multiplier-residue.json"]
    verified = records["fourflat-multiplier-residue.verification.json"]
    cubic = records["affine-moment-cubic.json"]
    joint = records["affine-moment-multiplier.json"]
    assert residue["status"] == "degree exactly three for this fixed invariant representative"
    assert verified["complete"] and verified["status"] == "independent single-cube verification passed"
    assert verified["producer_record_sha256"] == FROZEN_INPUT["fourflat-multiplier-residue.json"]
    assert verified["producer_source_sha256"] == residue["frozen_source_sha256"]
    assert joint["joint_exact_symbol_rank"] == 13339
    assert joint["derived_joint_degree_three_space_rank"] == 14913
    assert joint["derived_full_space_with_quartic_moments_rank"] == 14970
    assert joint["derived_degree_at_most_two_part_rank"] == 1574
    assert cubic["exact_restricted_cubic_symbol_rank"] == 280
    assert len(cubic["cubic_moment_compact_anf_hex"]) == 315
    inputs = {**FROZEN_INPUT, **residue["input_sha256"], **residue["inherited_input_sha256"],
              **joint["input_certificate_sha256"]}
    for name, digest in inputs.items():
        assert sha256((DATA / name).read_bytes()).hexdigest() == digest
    dependencies = {**residue["dependency_sha256"],
                    "fourflat_multiplier_residue.py": residue["frozen_source_sha256"],
                    "fourflat_multiplier_residue_verify.py": verified["verification_source_sha256"]}
    for name, digest in dependencies.items():
        assert sha256((DATA.parent / name).read_bytes()).hexdigest() == digest
    assert cubic["closure_sha256"] == joint["closure_sha256"] == inputs["affine-obstruction-closure.json"]
    report.update(input_sha256=inputs, dependency_sha256=dependencies,
                  inherited_J_P_C_dimension=14913,
                  inherited_full_space_with_quartic_moments_dimension=14970,
                  inherited_old_cubic_symbol_dimension=13339)
    return residue, cubic["cubic_moment_compact_anf_hex"], joint["cubic_moment_rows"]


def orbits(permutation, length):
    unseen, result = set(range(len(permutation))), []
    while unseen:
        start = min(unseen)
        orbit, current = [], start
        for _ in range(length):
            assert current not in orbit and current in unseen
            orbit.append(current)
            current = permutation[current]
        assert current == start
        unseen.difference_update(orbit)
        result.append(orbit)
    return result


def quotient(d):
    span, basis = {0, d}, []
    for unit in (1, 2, 4, 8, 16, 32):
        if unit not in span:
            basis.append(unit)
            span |= {x ^ unit for x in tuple(span)}
    assert len(basis) == 5
    projection = {}
    for mask in range(32):
        value = xor(basis[i] for i in positions(mask))
        projection[value] = projection[value ^ d] = mask
    dual = [sum(((projection[1 << i] >> j) & 1) << i for i in range(6)) for j in range(5)]
    assert all(not dot(a, d) for a in dual)
    assert len({xor(dual[i] for i in positions(mask)) for mask in range(32)}) == 32
    return dual


def setup(data, residue, moment_polynomials, moment_labels, report):
    old, _, _, _, forms = data
    new, _ = fourflat_rows(data)
    section = candidate_section(SEEDS[0])
    residual = sorted((line for line in all_lines() if not any(line <= block for block in section)),
                      key=lambda line: tuple(sorted(line)))
    line_lookup = {line: j for j, line in enumerate(residual)}
    complements, projections = [], []
    for line in residual:
        span, basis = set(line) | {0}, []
        for unit in (1, 2, 4, 8, 16, 32):
            if unit not in span:
                basis.append(unit)
                span |= {x ^ unit for x in tuple(span)}
        assert len(basis) == 4
        coordinates = {}
        for mask in range(16):
            value = xor(basis[i] for i in positions(mask))
            for point in line | {0}:
                coordinates[value ^ point] = mask
        assert len(coordinates) == 64
        complements.append(basis)
        projections.append(coordinates)
    inverse = next(x for x in range(1, 64) if mul(6, x) == 1)
    point_action = [mul(6, x) for x in range(64)]
    dual_action = [sum(dot(a, mul(inverse, 1 << i)) << i for i in range(6)) for a in range(64)]
    assert dual_action[1] == 61
    assert all(dot(dual_action[a], point_action[x]) == dot(a, x) for a in range(64) for x in range(64))
    line_action = [line_lookup[frozenset(point_action[x] for x in line)] for line in residual]
    character_lookup, character_labels = {}, [None] * len(forms)
    form_lookup = {form: index for index, form in enumerate(forms)}
    for a in range(1, 64):
        for j, line in enumerate(residual):
            if any(dot(a, x) for x in line):
                continue
            form = sum(dot(a, unit) << (4 * j + i) for i, unit in enumerate(complements[j]))
            index = form_lookup[form]
            character_lookup[j, a] = index
            character_labels[index] = (j, a)
    assert len(character_lookup) == 5040 and all(label is not None for label in character_labels)
    character_action = [character_lookup[line_action[j], dual_action[a]] for j, a in character_labels]
    old_lookup = {(a, d): i for i, (a, d, _, _) in enumerate(old)}
    new_lookup = {(a, annihilator): i for i, (a, annihilator, _, _) in enumerate(new)}
    old_action = [old_lookup[dual_action[a], point_action[d]] for a, d, _, _ in old]
    new_action = [new_lookup[dual_action[a], tuple(sorted(dual_action[b] for b in annihilator))]
                  for a, annihilator, _, _ in new]
    old_orbits, new_orbits = orbits(old_action, 9), orbits(new_action, 9)
    point_orbits = [[x + 1 for x in orbit] for orbit in orbits([point_action[x] - 1 for x in range(1, 64)], 9)]
    assert len(old_orbits) == len(new_orbits) == 217 and len(point_orbits) == 7
    for rows, action in ((old, old_action), (new, new_action)):
        for index, (_, _, k, incident) in enumerate(rows):
            mapped = rows[action[index]]
            assert mapped[2] == k
            assert {character_action[j] for j in incident} == set(mapped[3])

    catalogue = []
    for orbit in old_orbits:
        base = orbit[0]
        a, d, k, incident = old[base]
        selected = incident[:1] if k == 2 else incident[:-1]
        for position, character in enumerate(selected):
            terms, current = [], character
            for row in orbit:
                assert current in old[row][3]
                terms.append([row, current])
                current = character_action[current]
            assert current == character
            catalogue.append({"kind": "P", "base_old_row": base, "selected_position": position,
                              "a": a, "d": d, "k": k, "base_direction": character_labels[character][0],
                              "terms": terms})
    assert len(catalogue) == 1451
    assert sum(1 if k == 2 else 2 * k - 1 for _, _, k, _ in old) == 13059
    moment_specs, seed_polynomials = [], []
    for orbit in point_orbits:
        d = orbit[0]
        dual = quotient(d)
        for subset_index, subset in enumerate(combinations(range(5), 4)):
            source_index = 5 * (d - 1) + subset_index
            assert moment_labels[source_index]["d"] == d
            assert moment_labels[source_index]["subset"] == list(subset)
            characters = [dual[i] for i in subset]
            moment_orbit = []
            for current_d in orbit:
                moment_orbit.append({"d": current_d, "characters": list(characters)})
                assert all(not dot(a, current_d) for a in characters)
                characters = [dual_action[a] for a in characters]
            assert characters == [dual[i] for i in subset]
            polynomial = int(moment_polynomials[source_index], 16)
            assert all(index == 0 or ((index - 1) % 15 + 1).bit_count() <= 3 for index in positions(polynomial))
            seed_polynomials.append(polynomial)
            moment_specs.append(moment_orbit)
            catalogue.append({"kind": "C", "moment_index": len(moment_specs) - 1,
                              "base_point": d, "base_subset": list(subset),
                              "frozen_cubic_row_index": source_index,
                              "seed_compact_anf_hex": hex(polynomial), "moment_orbit": moment_orbit})
    assert len(moment_specs) == 35
    catalogue.extend({"kind": "Q_old", "rows": orbit} for orbit in old_orbits)
    catalogue.extend({"kind": "Q_new", "rows": orbit} for orbit in new_orbits)
    assert len(catalogue) == 1920

    target_orbit = []
    original_terms = residue["geometric_source_terms"]
    assert len(original_terms) == 85
    current = [[term["kind"], term["row"], term["multiplier_character"]] for term in original_terms]
    for _ in range(9):
        target_orbit.append(current)
        current = [[kind, (old_action if kind == "old" else new_action)[row], character_action[character]]
                   for kind, row, character in current]
    assert current == target_orbit[0]

    pullback_forms = []
    for j in range(336):
        source = line_action[j]
        columns = [projections[j][mul(inverse, unit)] for unit in complements[source]]
        for output_bit in range(4):
            pullback_forms.append(sum(((column >> output_bit) & 1) << (4 * source + i)
                                      for i, column in enumerate(columns)))
    symbolic = [1 << i for i in range(1344)]
    for _ in range(9):
        symbolic = [xor(symbolic[i] for i in positions(form)) for form in pullback_forms]
    assert symbolic == [1 << i for i in range(1344)]
    report.update(projected_source_catalogue=catalogue,
                  target_nine_orbits=target_orbit,
                  source_count=1920, source_kind_counts={"P": 1451, "C": 35, "Q_old": 217, "Q_new": 217},
                  old_row_orbits=old_orbits, new_row_orbits=new_orbits, point_orbits=point_orbits,
                  dual_action=dual_action, point_action=point_action,
                  raw_coordinate_pullback_hex=[hex(form) for form in pullback_forms],
                  coverage_scope="Full projected functions: omitted local multipliers recover modulo Q, transported quartic tests recover modulo lower moments in J.")
    guard()
    return old, new, residual, complements, character_labels, catalogue, moment_specs, seed_polynomials, pullback_forms


def lift(data, inputs, ones):
    _, parity, pivots, free, _ = data
    values = [0] * 1344
    for index, value in zip(free, inputs):
        values[index] = value
    for lead, (row, rhs) in sorted(pivots.items()):
        values[lead] = xor(values[i] for i in positions(row ^ (1 << lead))) ^ (ones if rhs else 0)
    assert all(xor(values[i] for i in positions(row)) == (ones if rhs else 0) for row, rhs in parity)
    return values


def quadratics(rows, characters, ones, direct=False):
    result = []
    for _, _, k, incident in rows:
        assert xor(characters[i] for i in incident) == (ones if k & 1 else 0)
        if direct:
            value = xor(characters[i] & characters[j] for i, j in combinations(incident, 2))
        else:
            value, partial = 0, 0
            for i in incident:
                value ^= partial & characters[i]
                partial ^= characters[i]
        result.append(value ^ (ones if (k >> 1) & 1 else 0))
    return result


def endpoint_moment(spec, variables, residual, complements, ones):
    d, characters = spec["d"], spec["characters"]
    result, pairs = 0, 0
    for j, line in enumerate(residual):
        if d not in line:
            continue
        u = min(line - {d})
        first = second = ones
        for a in characters:
            value = xor(variables[4 * j + i] for i, unit in enumerate(complements[j]) if dot(a, unit))
            first &= value
            second &= value ^ (ones if dot(a, u) else 0)
        result ^= first ^ second
        pairs += 1
    assert pairs == 16
    return result


def anf_trace(polynomials, variables, pullback, parity, ones):
    result, current = [0] * len(polynomials), list(variables)
    for _ in range(9):
        assert all(xor(current[i] for i in positions(row)) == (ones if rhs else 0) for row, rhs in parity)
        library = [0] * 5041
        library[0] = ones
        for j in range(336):
            local = [ones] + [0] * 15
            for mask in range(1, 16):
                if mask.bit_count() > 3:
                    continue
                bit = mask & -mask
                local[mask] = local[mask ^ bit] & current[4 * j + bit.bit_length() - 1]
                library[15 * j + mask] = local[mask]
        for index, polynomial in enumerate(polynomials):
            result[index] ^= xor(library[i] for i in positions(polynomial))
        current = [xor(current[i] for i in positions(form)) for form in pullback]
        guard()
    assert current == variables
    return result


def source_values(catalogue, characters, old_q, new_q, moments):
    for source in catalogue:
        kind = source["kind"]
        if kind == "P":
            yield xor(characters[character] & old_q[row] for row, character in source["terms"])
        elif kind == "C":
            yield moments[source["moment_index"]]
        else:
            rows = old_q if kind == "Q_old" else new_q
            yield xor(rows[row] for row in source["rows"])


def target_value(orbits, characters, old_q, new_q):
    return xor(characters[character] & (old_q if kind == "old" else new_q)[row]
               for orbit in orbits for kind, row, character in orbit)


def eliminate(rows, target):
    pivots = {}
    for index, original in enumerate(rows):
        row, provenance = original, 1 << index
        while row:
            lead = row.bit_length() - 1
            if lead not in pivots:
                pivots[lead] = row, provenance
                break
            previous, source = pivots[lead]
            row ^= previous
            provenance ^= source
        if index % 128 == 0:
            guard()
    remainder, candidate = target, 0
    while remainder:
        lead = remainder.bit_length() - 1
        if lead not in pivots:
            break
        row, provenance = pivots[lead]
        remainder ^= row
        candidate ^= provenance
    assert xor(rows[i] for i in positions(candidate)) == target ^ remainder
    if not remainder:
        return len(pivots), candidate, None
    equations = {lead: (row, 0) for lead, (row, _) in pivots.items()}
    equations[remainder.bit_length() - 1] = remainder, 1
    dual = 0
    for lead, (row, rhs) in sorted(equations.items()):
        if ((dual & row).bit_count() & 1) != rhs:
            dual ^= 1 << lead
    assert all(not ((dual & row).bit_count() & 1) for row in rows)
    assert (dual & target).bit_count() & 1
    return len(pivots), None, dual


def run(report):
    residue, polynomials, labels = load_inputs(report)
    data = stable_geometry()
    configured = setup(data, residue, polynomials, labels, report)
    old, new, residual, complements, char_labels, catalogue, moment_specs, seed_anf, pullback = configured
    ones = (1 << COUNT) - 1
    assert len(data[3]) == 510 and data[3] == residue["free_original_indices"]
    inputs = [int.from_bytes(shake_256(SEED.encode() + i.to_bytes(4, "little")).digest(COUNT // 8), "little")
              for i in range(510)]
    report.update(free_original_indices=data[3], evaluation_free_coordinate_masks_hex=[hex(value) for value in inputs],
                  point_encoding="There are 510 packed free-coordinate masks; bit j of each mask is coordinate i of evaluation point j.")
    variables = lift(data, inputs, ones)
    characters = [xor(variables[i] for i in positions(form)) for form in data[4]]
    old_q, new_q = quadratics(old, characters, ones), quadratics(new, characters, ones)
    moment_values = [xor(endpoint_moment(spec, variables, residual, complements, ones) for spec in orbit)
                     for orbit in moment_specs]
    rows = list(source_values(catalogue, characters, old_q, new_q, moment_values))
    target = target_value(report["target_nine_orbits"], characters, old_q, new_q)
    assert len(rows) == 1920
    byte_count = COUNT // 8
    report.update(projected_matrix_sha256=sha256(b"".join(row.to_bytes(byte_count, "little") for row in rows)).hexdigest(),
                  target_evaluation_hex=hex(target),
                  target_evaluation_sha256=sha256(target.to_bytes(byte_count, "little")).hexdigest())
    guard()
    rank, candidate, dual = eliminate(rows, target)
    assert rank <= 1915
    report.update(old_projected_evaluation_rank=rank, proved_function_dimension_upper_bound=1915)

    # Complete direct second pass: no second elimination and no prefix trial.
    fresh = lift(data, inputs, ones)
    fresh_characters = [xor(fresh[4 * j + i] for i, unit in enumerate(complements[j]) if dot(a, unit))
                        for j, a in char_labels]
    direct_old = quadratics(old, fresh_characters, ones, direct=True)
    direct_new = quadratics(new, fresh_characters, ones, direct=True)
    direct_moments = anf_trace(seed_anf, fresh, pullback, data[1], ones)
    assert direct_moments == moment_values
    digest, candidate_value = sha256(), 0
    for index, row in enumerate(source_values(catalogue, fresh_characters, direct_old, direct_new, direct_moments)):
        assert row == rows[index]
        digest.update(row.to_bytes(byte_count, "little"))
        if dual is not None:
            assert not ((row & dual).bit_count() & 1)
        elif (candidate >> index) & 1:
            candidate_value ^= row
        if index % 128 == 0:
            guard()
    direct_target = target_value(report["target_nine_orbits"], fresh_characters, direct_old, direct_new)
    assert direct_target == target
    assert digest.hexdigest() == report["projected_matrix_sha256"]
    if dual is not None:
        assert (direct_target & dual).bit_count() & 1
    else:
        assert candidate_value == direct_target
    for name, digest in report["input_sha256"].items():
        assert sha256((DATA / name).read_bytes()).hexdigest() == digest
    for name, digest in report["dependency_sha256"].items():
        assert sha256((DATA.parent / name).read_bytes()).hexdigest() == digest
    guard()
    report.update(complete=True, all_1920_projected_sources_directly_recomputed=True,
                  direct_moments_match_frozen_full_anf=True, target_all_765_terms_directly_recomputed=True,
                  direct_projected_matrix_sha256=report["projected_matrix_sha256"],
                  elimination_runs=1, evaluation_point_sets=1, no_prefix_trial=True,
                  no_F4_component_evaluated=True, no_old_14970_matrix_recomputed=True)
    if dual is not None:
        report.update(status="certified nonmember of the projected old full function space",
                      dual_evaluation_coefficients_hex=hex(dual), dual_evaluation_indices=list(positions(dual)),
                      all_projected_old_source_dual_values_zero=True, target_dual_value=1,
                      R1_not_in_old_full_function_space_certified=True,
                      conclusion_scope="Full-function exclusion for e1 R1 and hence R1. No cubic-symbol rank increment or degree-fall claim.")
    else:
        report.update(status="evaluation member candidate only; true membership UNKNOWN",
                      candidate_projected_source_hex=hex(candidate), candidate_source_count=candidate.bit_count(),
                      candidate_direct_evaluation_backsubstitution_passed=True,
                      conclusion_scope="Only membership in this finite evaluation image. Exact ANF or affine-ideal identity is still required.")


def main():
    if OUTPUT.exists():
        raise FileExistsError("The single fixed-size diagnostic output already exists.")
    report = {"status": "in progress", "complete": False, "evaluation_points": COUNT,
              "evaluation_seed": SEED, "evaluation_rule": "SHAKE256(seed UTF8 + uint32 little-endian free-coordinate index), 256 bytes low bits first; all 2048 points fixed.",
              "source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
              "scope": "Original C9 section and X510; only the F2 trivial full-function component.",
              "resource_clock_start": "CPU_STARTED and WALL_STARTED immediately after importing time; interpreter startup and the time import are excluded.",
              "cpu_guard_seconds": 2.85, "cpu_total_limit_seconds": 3, "memory_guard_bytes": 100_000_000}

    def stop(*_):
        raise TimeoutError("CPU or wall signal")

    signal.signal(signal.SIGPROF, stop)
    signal.signal(signal.SIGALRM, stop)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, 2.85 - (process_time() - CPU_STARTED)))
    signal.setitimer(signal.ITIMER_REAL, 6)
    try:
        run(report)
    except TimeoutError as error:
        for key in ("dual_evaluation_coefficients_hex", "dual_evaluation_indices", "target_dual_value",
                    "R1_not_in_old_full_function_space_certified", "candidate_projected_source_hex",
                    "candidate_source_count", "conclusion_scope"):
            report.pop(key, None)
        report.update(status="budget stop; no completed diagnostic claim", complete=False, stop_reason=str(error))
    except Exception:
        report.update(status="validation failed; no completed diagnostic claim", complete=False)
        raise
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.setitimer(signal.ITIMER_REAL, 0)
        report.update(cpu_seconds=round(process_time() - CPU_STARTED, 6),
                      elapsed_seconds=round(monotonic() - WALL_STARTED, 6),
                      peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        with OUTPUT.open("x") as output:
            output.write(json.dumps(report, indent=2, sort_keys=True) + "\n")
        cpu_total, elapsed_total = process_time() - CPU_STARTED, monotonic() - WALL_STARTED
        rss_postwrite = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        within_budget = cpu_total <= 3 and rss_postwrite <= 100_000_000
        summary = {key: report[key] for key in ("status", "complete", "cpu_seconds", "elapsed_seconds", "peak_rss_bytes")}
        summary.update(cpu_seconds_total=round(cpu_total, 6), elapsed_seconds_total=round(elapsed_total, 6),
                       peak_rss_bytes_postwrite=rss_postwrite, within_budget=within_budget,
                       resource_total_scope="From CPU_STARTED after importing time through JSON close; excludes interpreter startup, time import, and final stdout serialization and printing.")
        print(json.dumps(summary))
    if not report["complete"] or not within_budget:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
