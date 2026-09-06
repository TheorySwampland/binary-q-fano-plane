"""Replay a saved cubic separation dual using only full cube vertices.

No new cube, polar formula, producer import, or function-space elimination.
"""

from time import process_time, monotonic

CPU_STARTED, WALL_STARTED = process_time(), monotonic()

from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import resource
import signal

from affine_multiplier import stable_geometry
from fourflat_multiplier_trivial_verify import geometry, orbit_partition, quotient_characters
from independent_probe import dot, mul


DATA = Path(__file__).resolve().parent / "data"
INPUT = DATA / "fourflat-multiplier-symbol.json"
OUTPUT = DATA / "fourflat-multiplier-symbol.verification.json"
PRODUCER_SHA256 = "2c1bf236bae935556cc821d87d35370b99c5adc739d939787b243ef3d1193cb8"
RECORD_SHA256 = "25dc3c087ab94ef8579eda081aaffd2422da171868eaaac1c7d78b2b9022dddf"
GEOMETRY_HELPER_SHA256 = "3af0aa338e17eef5a99e9a492730c72bc6303e19912ebdb927861a22c53f45e5"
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
    if process_time() - CPU_STARTED >= 1.7:
        raise TimeoutError("1.7 CPU second guard")
    if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss >= 150_000_000:
        raise TimeoutError("150 MB RSS guard")


def rebuild_catalogue(full, symbol, residue, cubic, residual, labels, lookup, old, new):
    inverse = next(x for x in range(1, 64) if mul(6, x) == 1)
    points = {x: mul(6, x) for x in range(64)}
    dual = {a: sum(dot(a, mul(inverse, 1 << i)) << i for i in range(6)) for a in range(64)}
    assert list(points.values()) == full["point_action"] and list(dual.values()) == full["dual_action"]
    line_lookup = {line: j for j, line in enumerate(residual)}
    line_action = [line_lookup[frozenset(points[x] for x in line)] for line in residual]
    character_action = [lookup[dual[a], line_action[j]] for a, j in labels]
    old_index = {(a, d): i for i, (a, d, _, _) in enumerate(old)}
    new_index = {(a, ann): i for i, (a, ann, _, _) in enumerate(new)}
    old_action = {i: old_index[dual[a], points[d]] for i, (a, d, _, _) in enumerate(old)}
    new_action = {i: new_index[dual[a], tuple(sorted(dual[b] for b in ann))]
                  for i, (a, ann, _, _) in enumerate(new)}
    old_orbits = orbit_partition(old_action, range(1953))
    new_orbits = orbit_partition(new_action, range(1953))
    point_orbits = orbit_partition(points, range(1, 64))
    assert old_orbits == full["old_row_orbits"] and new_orbits == full["new_row_orbits"]
    assert point_orbits == full["point_orbits"]
    assert len(old_orbits) == len(new_orbits) == 217 and len(point_orbits) == 7
    for rows, action in ((old, old_action), (new, new_action)):
        for i, (_, _, k, incident) in enumerate(rows):
            assert rows[action[i]][2] == k
            assert {character_action[j] for j in incident} == set(rows[action[i]][3])

    sources = []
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
            sources.append({"kind": "P", "base_old_row": base, "selected_position": position,
                            "a": a, "d": d, "k": k, "base_direction": labels[character][1], "terms": terms})
    assert len(sources) == 1451
    moment_index = 0
    for orbit in point_orbits:
        d = orbit[0]
        tests = quotient_characters(d)
        for subset_index, subset in enumerate(combinations(range(5), 4)):
            source_index = 5 * (d - 1) + subset_index
            characters = [tests[i] for i in subset]
            specs = []
            for current_d in orbit:
                specs.append({"d": current_d, "characters": list(characters)})
                assert all(not dot(a, current_d) for a in characters)
                characters = [dual[a] for a in characters]
            assert characters == [tests[i] for i in subset]
            sources.append({"kind": "C", "moment_index": moment_index, "base_point": d,
                            "base_subset": list(subset), "frozen_cubic_row_index": source_index,
                            "seed_compact_anf_hex": cubic["cubic_moment_compact_anf_hex"][source_index],
                            "moment_orbit": specs})
            moment_index += 1
    assert len(sources) == 1486 and moment_index == 35
    assert sources == full["projected_source_catalogue"][:1486] == symbol["projected_source_catalogue"]
    assert symbol["inherited_catalogue_indices"] == list(range(1486))

    omega = mul(mul(6, 6), 6)
    f4 = {frozenset((d, mul(omega, d), mul(mul(omega, omega), d))) for d in range(1, 64)}
    selected = [j for j, line in enumerate(residual) if line in f4 and all(not dot(1, d) for d in line)]
    assert len(f4) == 21 and len(selected) == 5 and f4 <= set(residual)
    core = sorted(set().union(*(residual[j] for j in selected)))
    natural = []
    for i, (a, ann, _, incident) in enumerate(new):
        if 1 not in ann or a == 1:
            continue
        for j in selected:
            character = lookup.get((a, j))
            if character in incident:
                natural.append({"kind": "new", "row": i, "a": a, "annihilator": list(ann),
                                "line": j, "multiplier_character": character})
    assert len(natural) == 70
    for d in core:
        j = next(j for j in selected if d in residual[j])
        natural.append({"kind": "old", "row": old_index[1, d], "a": 1, "d": d,
                        "line": j, "multiplier_character": lookup[1, j]})
    assert len(natural) == 85 and natural == residue["geometric_source_terms"]
    current = [[item["kind"], item["row"], item["multiplier_character"]] for item in natural]
    target = []
    for _ in range(9):
        target.append(current)
        current = [[kind, (old_action if kind == "old" else new_action)[row], character_action[character]]
                   for kind, row, character in current]
    assert current == target[0]
    assert target == full["target_nine_orbits"] == symbol["target_nine_orbits"]
    guard()
    return sources, target


def row_weight_values(rows, characters, ones):
    result = []
    for _, _, k, incident in rows:
        weight = [0] * 5
        for index in incident:
            carry = characters[index]
            for digit in range(5):
                carry, weight[digit] = carry & weight[digit], carry ^ weight[digit]
            assert carry == 0
        assert weight[0] == (ones if k & 1 else 0)
        result.append(weight[1] ^ (ones if (k // 2) & 1 else 0))
    return result


def endpoint_trace(specs, variables, residual, complements, ones):
    value = 0
    for spec in specs:
        line_count = 0
        for j, line in enumerate(residual):
            if spec["d"] not in line:
                continue
            u = min(line - {spec["d"]})
            first = second = ones
            for a in spec["characters"]:
                test = xor(variables[4 * j + i] for i, unit in enumerate(complements[j]) if dot(a, unit))
                first &= test
                second &= test ^ (ones if dot(a, u) else 0)
            value ^= first ^ second
            line_count += 1
        assert line_count == 16
    return value


def verify(report):
    blob = INPUT.read_bytes()
    assert sha256(blob).hexdigest() == RECORD_SHA256
    symbol = json.loads(blob)
    assert symbol["complete"] and symbol["status"] == "certified new cubic symbol in the trivial component"
    assert symbol["source_sha256"] == PRODUCER_SHA256 and symbol["cube_count"] == COUNT
    assert symbol["source_count"] == 1486 and symbol["omitted_quadratic_trace_count"] == 434
    dependencies = {**symbol["dependency_sha256"], "fourflat_multiplier_symbol.py": PRODUCER_SHA256}
    assert dependencies["fourflat_multiplier_trivial_verify.py"] == GEOMETRY_HELPER_SHA256
    for name, digest in symbol["input_sha256"].items():
        assert sha256((DATA / name).read_bytes()).hexdigest() == digest
    for name, digest in {**dependencies, **symbol["proof_sha256"]}.items():
        assert sha256((DATA.parent / name).read_bytes()).hexdigest() == digest
    full = json.loads((DATA / "fourflat-multiplier-trivial.json").read_bytes())
    residue = json.loads((DATA / "fourflat-multiplier-residue.json").read_bytes())
    cubic = json.loads((DATA / "affine-moment-cubic.json").read_bytes())
    data = stable_geometry()
    residual, complements, labels, lookup, old, new = geometry(data)
    sources, target_terms = rebuild_catalogue(full, symbol, residue, cubic, residual, labels, lookup, old, new)
    assert len(old) == len(new) == 1953 and len(labels) == 5040
    free = symbol["free_original_indices"]
    assert free == data[3] and len(free) == 510
    assert symbol["direction_axis_order"] == ["A", "B", "C"]
    inputs = [[int(value, 16) for value in axis] for axis in symbol["homogeneous_free_coordinate_masks_hex"]]
    ones = (1 << COUNT) - 1
    assert len(inputs) == 3 and all(len(axis) == 510 for axis in inputs)
    assert all(0 <= value <= ones for axis in inputs for value in axis)
    dual = int(symbol["negative_cube_dual_hex"], 16)
    assert 0 < dual <= ones and list(bits(dual)) == symbol["negative_cube_dual_indices"]
    assert dual.bit_count() == 778
    for subset in range(1, 8):
        nonzero = 0
        for i in range(510):
            nonzero |= xor(inputs[axis][i] for axis in bits(subset))
        assert nonzero == ones
    axes = []
    for inputs_axis in inputs:
        axis = [0] * 1344
        for index, value in zip(free, inputs_axis):
            axis[index] = value
        for lead, (row, _) in sorted(data[2].items()):
            axis[lead] = xor(axis[i] for i in bits(row ^ (1 << lead)))
        assert all(xor(axis[i] for i in bits(row)) == 0 for row, _ in data[1])
        axes.append(axis)
    base_mask = int(symbol["particular_original_hex"], 16)
    assert 0 <= base_mask < (1 << 1344)
    assert symbol["particular_free_hex"] == "0x0"
    assert hex(base_mask) == residue["particular_original_hex"]
    assert all(not ((base_mask >> i) & 1) for i in free)
    assert all(((base_mask & row).bit_count() & 1) == rhs for row, rhs in data[1])
    base = [ones if (base_mask >> i) & 1 else 0 for i in range(1344)]
    sums, target_sum, vertex_targets = [0] * 1486, 0, []
    for vertex in range(8):
        variables = [base[i] ^ xor(axes[axis][i] for axis in bits(vertex)) for i in range(1344)]
        assert all(xor(variables[i] for i in bits(row)) == (ones if rhs else 0) for row, rhs in data[1])
        characters = [xor(variables[4 * j + i] for i, unit in enumerate(complements[j]) if dot(a, unit))
                      for a, j in labels]
        old_q, new_q = row_weight_values(old, characters, ones), row_weight_values(new, characters, ones)
        for index, source in enumerate(sources):
            if source["kind"] == "P":
                value = xor(characters[character] & old_q[row] for row, character in source["terms"])
            else:
                value = endpoint_trace(source["moment_orbit"], variables, residual, complements, ones)
            sums[index] ^= value
            if index % 128 == 0:
                guard()
        target_value = xor(characters[character] & (old_q if kind == "old" else new_q)[row]
                           for orbit in target_terms for kind, row, character in orbit)
        vertex_targets.append(target_value)
        target_sum ^= target_value
        guard()
    assert [hex(value) for value in vertex_targets] == symbol["eight_vertex_target_masks_hex"]
    assert all(not ((value & dual).bit_count() & 1) for value in sums)
    assert (target_sum & dual).bit_count() & 1
    assert hex(target_sum) == symbol["target_symbol_evaluation_hex"]
    matrix_digest = sha256(b"".join(value.to_bytes(COUNT // 8, "little") for value in sums)).hexdigest()
    target_digest = sha256(target_sum.to_bytes(COUNT // 8, "little")).hexdigest()
    assert matrix_digest == symbol["symbol_matrix_sha256"] == symbol["direct_symbol_matrix_sha256"]
    assert target_digest == symbol["target_symbol_evaluation_sha256"]
    assert sha256(INPUT.read_bytes()).hexdigest() == RECORD_SHA256
    for name, digest in symbol["input_sha256"].items():
        assert sha256((DATA / name).read_bytes()).hexdigest() == digest
    for name, digest in {**dependencies, **symbol["proof_sha256"]}.items():
        assert sha256((DATA.parent / name).read_bytes()).hexdigest() == digest
    guard()
    report.update(status="independent full-vertex cubic separation certificate verified", complete=True,
                  producer_record_sha256=RECORD_SHA256, producer_source_sha256=PRODUCER_SHA256,
                  input_sha256=symbol["input_sha256"], dependency_sha256=dependencies,
                  proof_sha256=symbol["proof_sha256"], replayed_saved_cubes=COUNT,
                  dual_support_size=dual.bit_count(), negative_cube_dual_hex=hex(dual),
                  evaluated_vertex_families=8, total_cube_vertex_evaluations=8 * COUNT,
                  verified_old_projected_sources=1486, verified_target_terms=765,
                  verified_original_quadratic_rows=3906, all_old_source_dual_values_zero=True,
                  target_dual_value=1, symbol_matrix_sha256=matrix_digest,
                  target_symbol_evaluation_sha256=target_digest,
                  eight_vertex_target_masks_hex=[hex(value) for value in vertex_targets],
                  no_new_cube_generated=True, no_polar_formula_used=True,
                  no_producer_import=True, no_function_space_elimination=True,
                  no_candidate_tensor_check=True, old_evaluation_rank_not_recomputed=True,
                  affine_parameterization_scope="Only the existing 834-pivot linear closure is reconstructed.",
                  conclusion_scope="sigma3(e1 R1) is outside e1 sigma3(O), hence sigma3(R1) is outside sigma3(O). The selected 310-symbol augmentation has filtration (15280,15223,1574,0); no claim that the entire 33327-source family has no lower-degree consequence.")


def main():
    if not __debug__:
        raise RuntimeError("Verification requires enabled Python assertions.")
    if OUTPUT.exists():
        raise FileExistsError("The independent cubic separation verification already exists.")
    report = {"status": "in progress", "complete": False,
              "verification_source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
              "cpu_guard_seconds": 1.7, "cpu_total_limit_seconds": 2, "memory_guard_bytes": 150_000_000,
              "resource_clock_start": "CPU_STARTED and WALL_STARTED after importing time; interpreter startup and the time import are excluded."}

    def stop(*_):
        raise TimeoutError("CPU or wall signal")

    signal.signal(signal.SIGPROF, stop)
    signal.signal(signal.SIGALRM, stop)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, 1.7 - (process_time() - CPU_STARTED)))
    signal.setitimer(signal.ITIMER_REAL, 6)
    try:
        verify(report)
    except TimeoutError as error:
        for key in ("negative_cube_dual_hex", "all_old_source_dual_values_zero", "target_dual_value", "conclusion_scope"):
            report.pop(key, None)
        report.update(status="budget stop; no completed cubic verification", complete=False, stop_reason=str(error))
    except Exception:
        report.update(status="validation failed; no completed cubic verification", complete=False)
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
        within_budget = cpu_total <= 2 and rss <= 150_000_000
        summary = {key: report[key] for key in ("status", "complete", "cpu_seconds", "elapsed_seconds", "peak_rss_bytes")}
        summary.update(cpu_seconds_total=round(cpu_total, 6), elapsed_seconds_total=round(elapsed_total, 6),
                       peak_rss_bytes_postwrite=rss, within_budget=within_budget,
                       resource_total_scope="From CPU_STARTED after importing time through JSON close; excludes interpreter startup, time import, and final stdout serialization and printing.")
        print(json.dumps(summary))
    if not report["complete"] or not within_budget:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
