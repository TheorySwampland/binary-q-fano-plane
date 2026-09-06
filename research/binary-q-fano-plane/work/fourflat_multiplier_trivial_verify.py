"""Back-substitute the saved trace separation certificate, with no rank test."""

from time import process_time, monotonic

CPU_STARTED, WALL_STARTED = process_time(), monotonic()

from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import resource
import signal

from affine_multiplier import stable_geometry
from independent_probe import SEEDS, all_lines, candidate_section, dot, mul


DATA = Path(__file__).resolve().parent / "data"
INPUT = DATA / "fourflat-multiplier-trivial.json"
OUTPUT = DATA / "fourflat-multiplier-trivial.verification.json"
PRODUCER_SHA256 = "ead90589ee8952ae3e62ee5ad2b291e34d42c995b6eb3cca1414faf679ab6c71"
RECORD_SHA256 = "8b3bc9a3d558158e7a03f13aebecfca06d39b232e9c632316ecd846c0b3b8d33"
COUNT = 2048


def bits(value):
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
    if process_time() - CPU_STARTED >= 0.85:
        raise TimeoutError("0.85 CPU second guard")
    if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss >= 100_000_000:
        raise TimeoutError("100 MB RSS guard")


def orbit_partition(action, labels):
    remaining, result = set(labels), []
    while remaining:
        first = current = min(remaining)
        orbit = []
        for _ in range(9):
            assert current in remaining and current not in orbit
            orbit.append(current)
            current = action[current]
        assert current == first
        remaining.difference_update(orbit)
        result.append(orbit)
    return result


def geometry(data):
    section = candidate_section(SEEDS[0])
    all_directions = sorted(all_lines(), key=lambda line: tuple(sorted(line)))
    residual = [line for line in all_directions if not any(line <= block for block in section)]
    assert len(residual) == 336
    complements = []
    for line in residual:
        span, basis = set(line) | {0}, []
        for unit in (1, 2, 4, 8, 16, 32):
            if unit not in span:
                basis.append(unit)
                span |= {x ^ unit for x in tuple(span)}
        assert len(basis) == 4 and len(span) == 64
        complements.append(basis)

    labels, lookup, forms = [], {}, []
    for a in range(1, 64):
        for j, line in enumerate(residual):
            if any(dot(a, d) for d in line):
                continue
            lookup[a, j] = len(labels)
            labels.append((a, j))
            forms.append(sum(dot(a, u) << (4 * j + i) for i, u in enumerate(complements[j])))
    assert len(labels) == 5040 and forms == data[4]
    old = []
    for a in range(1, 64):
        internal = [block for block in section if all(not dot(a, x) for x in block)]
        assert len(internal) == 5
        for d in range(1, 64):
            if dot(a, d):
                continue
            incident = [lookup[a, j] for j, line in enumerate(residual) if d in line and (a, j) in lookup]
            k = 5 - sum(d in block for block in internal)
            assert len(incident) == 2 * k
            old.append((a, d, k, incident))
    assert old == data[0] and len(old) == 1953
    new = []
    for annihilator in all_directions:
        space = {d for d in range(1, 64) if all(not dot(a, d) for a in annihilator)}
        inside = [j for j, line in enumerate(residual) if line <= space]
        internal = sum(block <= space for block in section)
        assert internal in (0, 1) and len(inside) == 20 - 4 * internal
        for a in sorted(annihilator):
            new.append((a, tuple(sorted(annihilator)), len(inside) // 2, [lookup[a, j] for j in inside]))
    assert len(new) == 1953
    return residual, complements, labels, lookup, old, new


def quotient_characters(d):
    span, basis = {0, d}, []
    for unit in (1, 2, 4, 8, 16, 32):
        if unit not in span:
            basis.append(unit)
            span |= {x ^ unit for x in tuple(span)}
    coordinates = {}
    for mask in range(32):
        x = xor(basis[i] for i in bits(mask))
        coordinates[x] = coordinates[x ^ d] = mask
    dual = [sum(((coordinates[1 << i] >> j) & 1) << i for i in range(6)) for j in range(5)]
    assert len(basis) == 5 and all(not dot(a, d) for a in dual)
    return dual


def catalogue(record, residue, cubic, residual, labels, lookup, old, new):
    inverse = next(x for x in range(1, 64) if mul(6, x) == 1)
    point_action = {x: mul(6, x) for x in range(64)}
    dual_action = {a: sum(dot(a, mul(inverse, 1 << i)) << i for i in range(6)) for a in range(64)}
    assert list(point_action.values()) == record["point_action"]
    assert list(dual_action.values()) == record["dual_action"]
    line_lookup = {line: j for j, line in enumerate(residual)}
    line_action = [line_lookup[frozenset(point_action[x] for x in line)] for line in residual]
    character_action = [lookup[dual_action[a], line_action[j]] for a, j in labels]
    old_index = {(a, d): i for i, (a, d, _, _) in enumerate(old)}
    new_index = {(a, annihilator): i for i, (a, annihilator, _, _) in enumerate(new)}
    old_action = {i: old_index[dual_action[a], point_action[d]] for i, (a, d, _, _) in enumerate(old)}
    new_action = {i: new_index[dual_action[a], tuple(sorted(dual_action[b] for b in ann))]
                  for i, (a, ann, _, _) in enumerate(new)}
    old_orbits = orbit_partition(old_action, range(1953))
    new_orbits = orbit_partition(new_action, range(1953))
    point_orbits = orbit_partition(point_action, range(1, 64))
    assert old_orbits == record["old_row_orbits"] and new_orbits == record["new_row_orbits"]
    assert point_orbits == record["point_orbits"]
    assert len(old_orbits) == len(new_orbits) == 217 and len(point_orbits) == 7
    for rows, action in ((old, old_action), (new, new_action)):
        for i, (_, _, k, incident) in enumerate(rows):
            assert rows[action[i]][2] == k
            assert {character_action[j] for j in incident} == set(rows[action[i]][3])

    expected = []
    for orbit in old_orbits:
        base = orbit[0]
        a, d, k, incident = old[base]
        for position, character in enumerate(incident[:1] if k == 2 else incident[:-1]):
            terms, current = [], character
            for row in orbit:
                assert current in old[row][3]
                terms.append([row, current])
                current = character_action[current]
            assert current == character
            expected.append({"kind": "P", "base_old_row": base, "selected_position": position,
                             "a": a, "d": d, "k": k, "base_direction": labels[character][1], "terms": terms})
    assert len(expected) == 1451
    moment_index = 0
    for orbit in point_orbits:
        d = orbit[0]
        dual = quotient_characters(d)
        for subset_index, subset in enumerate(combinations(range(5), 4)):
            source_index = 5 * (d - 1) + subset_index
            characters = [dual[i] for i in subset]
            specs = []
            for current_d in orbit:
                specs.append({"d": current_d, "characters": list(characters)})
                assert all(not dot(a, current_d) for a in characters)
                characters = [dual_action[a] for a in characters]
            assert characters == [dual[i] for i in subset]
            expected.append({"kind": "C", "moment_index": moment_index, "base_point": d,
                             "base_subset": list(subset), "frozen_cubic_row_index": source_index,
                             "seed_compact_anf_hex": cubic["cubic_moment_compact_anf_hex"][source_index],
                             "moment_orbit": specs})
            moment_index += 1
    expected.extend({"kind": "Q_old", "rows": orbit} for orbit in old_orbits)
    expected.extend({"kind": "Q_new", "rows": orbit} for orbit in new_orbits)
    assert len(expected) == 1920 and expected == record["projected_source_catalogue"]

    omega = mul(mul(6, 6), 6)
    f4 = {frozenset((d, mul(omega, d), mul(mul(omega, omega), d))) for d in range(1, 64)}
    selected = [j for j, line in enumerate(residual) if line in f4 and all(not dot(1, d) for d in line)]
    assert len(f4) == 21 and len(selected) == 5 and f4 <= set(residual)
    core = sorted(set().union(*(residual[j] for j in selected)))
    source = []
    for i, (a, ann, _, incident) in enumerate(new):
        if 1 not in ann or a == 1:
            continue
        for j in selected:
            character = lookup.get((a, j))
            if character in incident:
                source.append({"kind": "new", "row": i, "a": a, "annihilator": list(ann),
                               "line": j, "multiplier_character": character})
    assert len(source) == 70
    for d in core:
        j = next(j for j in selected if d in residual[j])
        source.append({"kind": "old", "row": old_index[1, d], "a": 1, "d": d,
                       "line": j, "multiplier_character": lookup[1, j]})
    assert len(source) == 85 and source == residue["geometric_source_terms"]
    current = [[item["kind"], item["row"], item["multiplier_character"]] for item in source]
    target = []
    for _ in range(9):
        target.append(current)
        current = [[kind, (old_action if kind == "old" else new_action)[row], character_action[character]]
                   for kind, row, character in current]
    assert current == target[0] and target == record["target_nine_orbits"]
    guard()
    return expected, target


def weight_quadratics(rows, characters, ones):
    values = []
    for _, _, k, incident in rows:
        # Bit-sliced integer weight: the second binary digit is C(weight, 2) mod 2.
        weight = [0] * 5
        for index in incident:
            carry = characters[index]
            for digit in range(5):
                carry, weight[digit] = carry & weight[digit], carry ^ weight[digit]
        assert weight[0] == (ones if k & 1 else 0)
        values.append(weight[1] ^ (ones if (k // 2) & 1 else 0))
    return values


def moment_value(orbit, variables, residual, complements, ones):
    result = 0
    for spec in orbit:
        count = 0
        for j, line in enumerate(residual):
            if spec["d"] not in line:
                continue
            u = min(line - {spec["d"]})
            first = second = ones
            for a in spec["characters"]:
                value = xor(variables[4 * j + i] for i, unit in enumerate(complements[j]) if dot(a, unit))
                first &= value
                second &= value ^ (ones if dot(a, u) else 0)
            result ^= first ^ second
            count += 1
        assert count == 16
    return result


def verify(report):
    blob = INPUT.read_bytes()
    assert sha256(blob).hexdigest() == RECORD_SHA256
    record = json.loads(blob)
    assert record["complete"] and record["status"] == "certified nonmember of the projected old full function space"
    assert record["source_sha256"] == PRODUCER_SHA256
    assert record["evaluation_points"] == COUNT
    dependencies = {**record["dependency_sha256"], "fourflat_multiplier_trivial.py": PRODUCER_SHA256}
    for name, digest in record["input_sha256"].items():
        assert sha256((DATA / name).read_bytes()).hexdigest() == digest
    for name, digest in dependencies.items():
        assert sha256((DATA.parent / name).read_bytes()).hexdigest() == digest
    residue = json.loads((DATA / "fourflat-multiplier-residue.json").read_bytes())
    cubic = json.loads((DATA / "affine-moment-cubic.json").read_bytes())
    data = stable_geometry()  # Reconstruct only the frozen affine parameterization.
    residual, complements, labels, lookup, old, new = geometry(data)
    sources, target_terms = catalogue(record, residue, cubic, residual, labels, lookup, old, new)
    free = record["free_original_indices"]
    assert free == data[3] and len(free) == 510
    inputs = [int(value, 16) for value in record["evaluation_free_coordinate_masks_hex"]]
    ones = (1 << COUNT) - 1
    assert len(inputs) == 510 and all(0 <= value <= ones for value in inputs)
    dual = int(record["dual_evaluation_coefficients_hex"], 16)
    assert 0 < dual <= ones and list(bits(dual)) == record["dual_evaluation_indices"]
    variables = [0] * 1344
    for index, value in zip(free, inputs):
        variables[index] = value
    for lead, (row, rhs) in sorted(data[2].items()):
        variables[lead] = xor(variables[i] for i in bits(row ^ (1 << lead))) ^ (ones if rhs else 0)
    assert all(xor(variables[i] for i in bits(row)) == (ones if rhs else 0) for row, rhs in data[1])
    characters = [xor(variables[4 * j + i] for i, unit in enumerate(complements[j]) if dot(a, unit))
                  for a, j in labels]
    old_q, new_q = weight_quadratics(old, characters, ones), weight_quadratics(new, characters, ones)
    digest, zero_count = sha256(), 0
    for source in sources:
        kind = source["kind"]
        if kind == "P":
            value = xor(characters[character] & old_q[row] for row, character in source["terms"])
        elif kind == "C":
            value = moment_value(source["moment_orbit"], variables, residual, complements, ones)
        else:
            values = old_q if kind == "Q_old" else new_q
            value = xor(values[row] for row in source["rows"])
        assert not ((value & dual).bit_count() & 1)
        zero_count += 1
        digest.update(value.to_bytes(COUNT // 8, "little"))
        if zero_count % 128 == 0:
            guard()
    target = xor(characters[character] & (old_q if kind == "old" else new_q)[row]
                 for orbit in target_terms for kind, row, character in orbit)
    assert (target & dual).bit_count() & 1
    assert hex(target) == record["target_evaluation_hex"]
    target_digest = sha256(target.to_bytes(COUNT // 8, "little")).hexdigest()
    assert target_digest == record["target_evaluation_sha256"]
    assert digest.hexdigest() == record["projected_matrix_sha256"] == record["direct_projected_matrix_sha256"]
    assert sha256(INPUT.read_bytes()).hexdigest() == RECORD_SHA256
    for name, expected in record["input_sha256"].items():
        assert sha256((DATA / name).read_bytes()).hexdigest() == expected
    for name, expected in dependencies.items():
        assert sha256((DATA.parent / name).read_bytes()).hexdigest() == expected
    guard()
    report.update(status="independent full-source separation certificate verified", complete=True,
                  producer_record_sha256=RECORD_SHA256, producer_source_sha256=PRODUCER_SHA256,
                  input_sha256=record["input_sha256"], dependency_sha256=dependencies,
                  evaluation_points=COUNT, saved_free_coordinate_fields=510,
                  verified_projected_sources=zero_count, verified_target_terms=765,
                  verified_original_quadratic_rows=3906, dual_support_size=dual.bit_count(),
                  dual_evaluation_coefficients_hex=hex(dual), all_source_dual_values_zero=True,
                  target_dual_value=1, projected_matrix_sha256=digest.hexdigest(),
                  target_evaluation_sha256=target_digest,
                  no_new_points_generated=True, no_polynomial_matrix_elimination=True,
                  no_producer_import=True, no_F4_component_evaluated=True,
                  affine_parameterization_scope="Only the frozen 834-pivot linear closure is reconstructed; no function-space rank computation.",
                  conclusion_scope="e1 R1 is outside e1 O, hence R1 is outside O. Evaluation rank is not independently recomputed; no cubic-symbol or degree-fall claim.")


def main():
    if OUTPUT.exists():
        raise FileExistsError("The independent separation record already exists.")
    report = {"status": "in progress", "complete": False,
              "verification_source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
              "cpu_guard_seconds": 0.85, "cpu_total_limit_seconds": 1, "memory_guard_bytes": 100_000_000,
              "resource_clock_start": "CPU_STARTED after importing time; interpreter startup and time import excluded."}

    def stop(*_):
        raise TimeoutError("CPU or wall signal")

    signal.signal(signal.SIGPROF, stop)
    signal.signal(signal.SIGALRM, stop)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, 0.85 - (process_time() - CPU_STARTED)))
    signal.setitimer(signal.ITIMER_REAL, 4)
    try:
        verify(report)
    except TimeoutError as error:
        report.update(status="budget stop; no completed verification", complete=False, stop_reason=str(error))
    except Exception:
        report.update(status="validation failed; no completed verification", complete=False)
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
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        within_budget = cpu_total <= 1 and rss <= 100_000_000
        summary = {key: report[key] for key in ("status", "complete", "cpu_seconds", "elapsed_seconds", "peak_rss_bytes")}
        summary.update(cpu_seconds_total=round(cpu_total, 6), elapsed_seconds_total=round(elapsed_total, 6),
                       peak_rss_bytes_postwrite=rss, within_budget=within_budget,
                       resource_total_scope="From CPU_STARTED after importing time through JSON close; excludes interpreter startup, time import, and final stdout serialization and printing.")
        print(json.dumps(summary))
    if not report["complete"] or not within_budget:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
