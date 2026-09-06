"""One fixed 1486-by-2048 cubic-symbol diagnostic; positive is a candidate.

The complete eight-vertex path checks every source and the entire target.
No exact single-candidate tensor computation is invoked by this program.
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
OUTPUT = DATA / "fourflat-multiplier-symbol.json"
COUNT = 2048
SEED = "binary-q-fano-trivial-cubic-symbol-v1"
FROZEN = {
    "fourflat-multiplier-trivial.json": "8b3bc9a3d558158e7a03f13aebecfca06d39b232e9c632316ecd846c0b3b8d33",
    "fourflat-multiplier-trivial.verification.json": "a0523ec02a114f8d34f1464fa511e5985b488221c9bf813c448850548e8651bd",
}
PROOF = {
    "fourflat-multiplier-trace.md": "0c94e8e427edf13c6589069d334c84307e451f265c6443c2c532db5cdb4b0911",
    "fourflat-multiplier-trace-review.md": "aebce4e71a9924c02cc480094c561637b6c18f915dbddf9301f062adc2012332",
    "affine-moment-multiplier.md": "6ace57a26040d81b093f342fa36254de3de7d15e16d449baeb8fa0b9bd44ceed",
    "fourflat-multiplier-trivial.md": "dc67a8cfdffa630c63b11eb678a5a80057ebdf3a4aeb61bfac396cfe6f355c43",
}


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
    if process_time() - CPU_STARTED >= 4.5:
        raise TimeoutError("4.5 CPU second guard")
    if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss >= 150_000_000:
        raise TimeoutError("150 MB RSS guard")


def input_record(report):
    records = {}
    for name, digest in FROZEN.items():
        blob = (DATA / name).read_bytes()
        assert sha256(blob).hexdigest() == digest
        records[name] = json.loads(blob)
    record = records["fourflat-multiplier-trivial.json"]
    verified = records["fourflat-multiplier-trivial.verification.json"]
    assert record["complete"] and record["R1_not_in_old_full_function_space_certified"]
    assert verified["complete"] and verified["status"] == "independent full-source separation certificate verified"
    assert verified["producer_record_sha256"] == FROZEN["fourflat-multiplier-trivial.json"]
    assert verified["producer_source_sha256"] == record["source_sha256"]
    assert verified["verified_projected_sources"] == 1920 and verified["verified_target_terms"] == 765
    inputs = {**FROZEN, **record["input_sha256"]}
    dependencies = {**record["dependency_sha256"],
                    "fourflat_multiplier_trivial.py": record["source_sha256"],
                    "fourflat_multiplier_trivial_verify.py": verified["verification_source_sha256"]}
    for name, digest in inputs.items():
        assert sha256((DATA / name).read_bytes()).hexdigest() == digest
    for name, digest in {**dependencies, **PROOF}.items():
        assert sha256((DATA.parent / name).read_bytes()).hexdigest() == digest
    assert record["inherited_old_cubic_symbol_dimension"] == 13339
    assert record["inherited_J_P_C_dimension"] == 14913
    report.update(input_sha256=inputs, dependency_sha256=dependencies, proof_sha256=PROOF,
                  inherited_old_trivial_cubic_symbol_dimension=1481,
                  inherited_new_relative_derivative_rank=309,
                  inherited_full_function_target_nonmembership=True)
    return record


def setup(data, record, report):
    old = data[0]
    new, _ = fourflat_rows(data)
    section = candidate_section(SEEDS[0])
    residual = sorted((line for line in all_lines() if not any(line <= block for block in section)),
                      key=lambda line: tuple(sorted(line)))
    complements = []
    for line in residual:
        span, basis = set(line) | {0}, []
        for unit in (1, 2, 4, 8, 16, 32):
            if unit not in span:
                basis.append(unit)
                span |= {x ^ unit for x in tuple(span)}
        assert len(basis) == 4
        complements.append(basis)
    labels, lookup = [None] * 5040, {}
    form_index = {form: i for i, form in enumerate(data[4])}
    for a in range(1, 64):
        for j, line in enumerate(residual):
            if any(dot(a, x) for x in line):
                continue
            form = sum(dot(a, unit) << (4 * j + i) for i, unit in enumerate(complements[j]))
            index = form_index[form]
            labels[index] = (a, j)
            lookup[a, j] = index
    assert len(residual) == 336 and len(lookup) == 5040 and all(label is not None for label in labels)
    inverse = next(x for x in range(1, 64) if mul(6, x) == 1)
    points = [mul(6, x) for x in range(64)]
    dual = [sum(dot(a, mul(inverse, 1 << i)) << i for i in range(6)) for a in range(64)]
    assert points == record["point_action"] and dual == record["dual_action"]
    line_index = {line: j for j, line in enumerate(residual)}
    line_action = [line_index[frozenset(points[x] for x in line)] for line in residual]
    character_action = [lookup[dual[a], line_action[j]] for a, j in labels]
    old_index = {(a, d): i for i, (a, d, _, _) in enumerate(old)}
    new_index = {(a, ann): i for i, (a, ann, _, _) in enumerate(new)}
    old_action = [old_index[dual[a], points[d]] for a, d, _, _ in old]
    new_action = [new_index[dual[a], tuple(sorted(dual[b] for b in ann))] for a, ann, _, _ in new]
    for rows, action in ((old, old_action), (new, new_action)):
        for i, (_, _, k, incident) in enumerate(rows):
            assert rows[action[i]][2] == k
            assert {character_action[j] for j in incident} == set(rows[action[i]][3])

    all_sources = record["projected_source_catalogue"]
    sources = all_sources[:1486]
    assert len(all_sources) == 1920 and len(sources) == 1486
    assert all(source["kind"] == "P" for source in sources[:1451])
    assert all(source["kind"] == "C" for source in sources[1451:])
    assert all(source["kind"] == "Q_old" for source in all_sources[1486:1703])
    assert all(source["kind"] == "Q_new" for source in all_sources[1703:])
    for source in sources[:1451]:
        terms = source["terms"]
        assert len(terms) == 9
        for index, (row, character) in enumerate(terms):
            assert character in old[row][3]
            assert terms[(index + 1) % 9] == [old_action[row], character_action[character]]
    for source in sources[1451:]:
        specs = source["moment_orbit"]
        assert len(specs) == 9
        for index, spec in enumerate(specs):
            d, characters = spec["d"], spec["characters"]
            assert len(characters) == 4 and all(not dot(a, d) for a in characters)
            assert len({xor(characters[i] for i in bits(mask)) for mask in range(16)}) == 16
            assert specs[(index + 1) % 9] == {"d": points[d], "characters": [dual[a] for a in characters]}
    target = record["target_nine_orbits"]
    assert len(target) == 9 and all(len(orbit) == 85 for orbit in target)
    for index, orbit in enumerate(target):
        for kind, row, character in orbit:
            assert kind in ("old", "new")
            assert character in (old if kind == "old" else new)[row][3]
        transported = [[kind, (old_action if kind == "old" else new_action)[row], character_action[character]]
                       for kind, row, character in orbit]
        assert transported == target[(index + 1) % 9]
    residue = json.loads((DATA / "fourflat-multiplier-residue.json").read_bytes())
    assert target[0] == [[term["kind"], term["row"], term["multiplier_character"]]
                         for term in residue["geometric_source_terms"]]
    report.update(source_count=1486, source_kind_counts={"P": 1451, "C": 35},
                  projected_source_catalogue=sources, inherited_catalogue_indices=list(range(1486)),
                  omitted_quadratic_trace_count=434, target_nine_orbits=target,
                  source_coverage="The first 1486 complete P/C traces of the frozen independently verified 1920-source catalogue; the other 434 traces have degree at most two.")
    guard()
    return old, new, residual, complements, labels, sources, target, residue


def lift(data, inputs, ones, affine):
    values = [0] * 1344
    for index, value in zip(data[3], inputs):
        values[index] = value
    for lead, (row, rhs) in sorted(data[2].items()):
        values[lead] = xor(values[i] for i in bits(row ^ (1 << lead))) ^ (ones if affine and rhs else 0)
    assert all(xor(values[i] for i in bits(row)) == (ones if affine and rhs else 0) for row, rhs in data[1])
    return values


def polar_rows(rows, axes):
    result = []
    for _, _, _, incident in rows:
        assert all(xor(axis[i] for i in incident) == 0 for axis in axes)
        result.append([xor(axes[a][i] & axes[b][i] for i in incident)
                       for a, b in ((0, 1), (0, 2), (1, 2))])
    return result


def product_third(character, polar, axes):
    return ((axes[0][character] & polar[2]) ^ (axes[1][character] & polar[1])
            ^ (axes[2][character] & polar[0]))


def determinant_three(a, b, c):
    return ((a[0] & b[1] & c[2]) ^ (a[0] & b[2] & c[1])
            ^ (a[1] & b[0] & c[2]) ^ (a[1] & b[2] & c[0])
            ^ (a[2] & b[0] & c[1]) ^ (a[2] & b[1] & c[0]))


def moment_third(orbit, axes, residual, complements):
    result = 0
    for spec in orbit:
        d, tests = spec["d"], spec["characters"]
        count = 0
        for j, line in enumerate(residual):
            if d not in line:
                continue
            u = min(line - {d})
            values = [[xor(axis[4 * j + i] for i, unit in enumerate(complements[j]) if dot(a, unit))
                       for axis in axes] for a in tests]
            for omit in range(4):
                if dot(tests[omit], u):
                    result ^= determinant_three(*(values[i] for i in range(4) if i != omit))
            count += 1
        assert count == 16
    return result


def full_quadratics(rows, characters, ones):
    values = []
    for _, _, k, incident in rows:
        assert xor(characters[i] for i in incident) == (ones if k & 1 else 0)
        value = xor(characters[i] & characters[j] for i, j in combinations(incident, 2))
        values.append(value ^ (ones if (k // 2) & 1 else 0))
    return values


def full_moment(orbit, variables, residual, complements, ones):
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


def eliminate(rows, target):
    pivots = {}
    for index, value in enumerate(rows):
        row, origin = value, 1 << index
        while row:
            lead = row.bit_length() - 1
            if lead not in pivots:
                pivots[lead] = row, origin
                break
            previous, source = pivots[lead]
            row ^= previous
            origin ^= source
        if index % 128 == 0:
            guard()
    remainder, candidate = target, 0
    while remainder:
        lead = remainder.bit_length() - 1
        if lead not in pivots:
            break
        row, origin = pivots[lead]
        remainder ^= row
        candidate ^= origin
    assert xor(rows[i] for i in bits(candidate)) == target ^ remainder
    if not remainder:
        return len(pivots), candidate, None
    equations = {lead: (row, 0) for lead, (row, _) in pivots.items()}
    equations[remainder.bit_length() - 1] = remainder, 1
    dual = 0
    for lead, (row, rhs) in sorted(equations.items()):
        if ((row & dual).bit_count() & 1) != rhs:
            dual ^= 1 << lead
    assert all(not ((row & dual).bit_count() & 1) for row in rows)
    assert (target & dual).bit_count() & 1
    return len(pivots), None, dual


def run(report):
    record = input_record(report)
    data = stable_geometry()
    old, new, residual, complements, labels, sources, target_orbits, residue = setup(data, record, report)
    ones = (1 << COUNT) - 1
    assert data[3] == record["free_original_indices"] and len(data[3]) == 510
    inputs = [[int.from_bytes(shake_256(SEED.encode() + axis.encode() + i.to_bytes(4, "little"))
                              .digest(COUNT // 8), "little") for i in range(510)]
              for axis in ("A", "B", "C")]
    # Every cube uses three independent homogeneous directions.
    for subset in range(1, 8):
        nonzero = 0
        for i in range(510):
            nonzero |= xor(inputs[axis][i] for axis in bits(subset))
        assert nonzero == ones
    axes = [lift(data, axis, ones, False) for axis in inputs]
    axis_characters = [[xor(axis[i] for i in bits(form)) for form in data[4]] for axis in axes]
    base = lift(data, [0] * 510, ones, True)
    base_mask = sum(1 << i for i, value in enumerate(base) if value == ones)
    assert all(value in (0, ones) for value in base)
    assert hex(base_mask) == residue["particular_original_hex"]
    report.update(free_original_indices=data[3],
                  homogeneous_free_coordinate_masks_hex=[[hex(value) for value in axis] for axis in inputs],
                  direction_axis_order=["A", "B", "C"], particular_original_hex=hex(base_mask),
                  particular_free_hex="0x0", all_homogeneous_closure_equations_verified=True,
                  all_cube_vertices_distinct=True,
                  point_encoding="Three axes, each with 510 packed fields; bit j of field i is free coordinate i of direction j on that axis.")
    old_polar, new_polar = polar_rows(old, axis_characters), polar_rows(new, axis_characters)
    rows = []
    for source in sources:
        if source["kind"] == "P":
            rows.append(xor(product_third(character, old_polar[row], axis_characters)
                            for row, character in source["terms"]))
        else:
            rows.append(moment_third(source["moment_orbit"], axes, residual, complements))
    target = xor(product_third(character, (old_polar if kind == "old" else new_polar)[row], axis_characters)
                 for orbit in target_orbits for kind, row, character in orbit)
    assert len(rows) == 1486
    matrix_digest = sha256(b"".join(row.to_bytes(COUNT // 8, "little") for row in rows)).hexdigest()
    target_digest = sha256(target.to_bytes(COUNT // 8, "little")).hexdigest()
    rank, candidate, dual = eliminate(rows, target)
    assert rank <= 1481
    report.update(old_symbol_evaluation_rank=rank, symbol_matrix_sha256=matrix_digest,
                  target_symbol_evaluation_hex=hex(target), target_symbol_evaluation_sha256=target_digest)
    guard()

    # Complete full-function cube check, with affine constants retained.
    direct_rows, direct_target, vertex_targets = [0] * 1486, 0, []
    for vertex in range(8):
        variables = [base[i] ^ xor(axes[axis][i] for axis in bits(vertex)) for i in range(1344)]
        assert all(xor(variables[i] for i in bits(row)) == (ones if rhs else 0) for row, rhs in data[1])
        characters = [xor(variables[4 * j + i] for i, unit in enumerate(complements[j]) if dot(a, unit))
                      for a, j in labels]
        old_q, new_q = full_quadratics(old, characters, ones), full_quadratics(new, characters, ones)
        for index, source in enumerate(sources):
            if source["kind"] == "P":
                value = xor(characters[character] & old_q[row] for row, character in source["terms"])
            else:
                value = full_moment(source["moment_orbit"], variables, residual, complements, ones)
            direct_rows[index] ^= value
            if index % 128 == 0:
                guard()
        vertex_target = xor(characters[character] & (old_q if kind == "old" else new_q)[row]
                            for orbit in target_orbits for kind, row, character in orbit)
        vertex_targets.append(vertex_target)
        direct_target ^= vertex_target
        guard()
    assert direct_rows == rows and direct_target == target
    assert sha256(b"".join(row.to_bytes(COUNT // 8, "little") for row in direct_rows)).hexdigest() == matrix_digest
    if dual is not None:
        assert all(not ((row & dual).bit_count() & 1) for row in direct_rows)
        assert (direct_target & dual).bit_count() & 1
    else:
        assert xor(direct_rows[i] for i in bits(candidate)) == direct_target
    for name, digest in report["input_sha256"].items():
        assert sha256((DATA / name).read_bytes()).hexdigest() == digest
    for name, digest in {**report["dependency_sha256"], **PROOF}.items():
        assert sha256((DATA.parent / name).read_bytes()).hexdigest() == digest
    guard()
    report.update(complete=True, all_1486_sources_eight_vertex_verified=True,
                  all_765_target_terms_eight_vertex_verified=True,
                  direct_symbol_matrix_sha256=matrix_digest,
                  eight_vertex_target_masks_hex=[hex(value) for value in vertex_targets],
                  cube_sets=1, gaussian_eliminations=1, no_prefix_trial=True,
                  no_F4_component_evaluated=True, no_exact_single_candidate_tensor_check=True,
                  no_old_large_cubic_matrix_recomputed=True)
    if dual is not None:
        report.update(status="certified new cubic symbol in the trivial component",
                      negative_cube_dual_hex=hex(dual), negative_cube_dual_indices=list(bits(dual)),
                      all_old_symbol_dual_values_zero=True, target_symbol_dual_value=1,
                      R1_cubic_symbol_outside_old_space=True,
                      new_cubic_symbol_increment_lower_bound=310,
                      conclusion_scope="The cubic symbol of e1 R1 lies outside e1 sigma3(O), hence sigma3(R1) lies outside sigma3(O). No new degree-fall claim.")
    else:
        report.update(status="symbol evaluation member candidate only; exact symbol membership UNKNOWN",
                      candidate_source_hex=hex(candidate), candidate_source_indices=list(bits(candidate)),
                      candidate_source_count=candidate.bit_count(),
                      candidate_eight_vertex_backsubstitution_verified=True,
                      candidate_old_symbol_unique_if_membership_holds=(rank == 1481),
                      conclusion_scope="Only finite third-difference membership. Exact equality still requires a separately planned full single-candidate tensor check. No claim about a new degree-at-most-two function or the other C9 components.")


def main():
    if OUTPUT.exists():
        raise FileExistsError("The single fixed cubic-symbol diagnostic record already exists.")
    report = {"status": "in progress", "complete": False, "cube_count": COUNT,
              "evaluation_seed": SEED,
              "evaluation_rule": "SHAKE256(seed UTF8 + one uppercase ASCII axis A/B/C + uint32 little-endian free-coordinate index), 256 bytes low bits first.",
              "source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
              "scope": "Original C9 section, X510, and only the F2 trivial cubic-symbol component.",
              "resource_clock_start": "CPU_STARTED and WALL_STARTED after importing time; interpreter startup and the time import are excluded.",
              "cpu_guard_seconds": 4.5, "cpu_total_limit_seconds": 5, "memory_guard_bytes": 150_000_000}

    def stop(*_):
        raise TimeoutError("CPU or wall signal")

    signal.signal(signal.SIGPROF, stop)
    signal.signal(signal.SIGALRM, stop)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, 4.5 - (process_time() - CPU_STARTED)))
    signal.setitimer(signal.ITIMER_REAL, 10)
    try:
        run(report)
    except TimeoutError as error:
        for key in ("negative_cube_dual_hex", "negative_cube_dual_indices", "all_old_symbol_dual_values_zero",
                    "target_symbol_dual_value", "R1_cubic_symbol_outside_old_space",
                    "new_cubic_symbol_increment_lower_bound", "candidate_source_hex", "candidate_source_indices",
                    "candidate_source_count", "candidate_eight_vertex_backsubstitution_verified",
                    "candidate_old_symbol_unique_if_membership_holds", "conclusion_scope"):
            report.pop(key, None)
        report.update(status="budget stop; no completed symbol diagnostic", complete=False, stop_reason=str(error))
    except Exception:
        report.update(status="validation failed; no completed symbol diagnostic", complete=False)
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
        within_budget = cpu_total <= 5 and rss <= 150_000_000
        summary = {key: report[key] for key in ("status", "complete", "cpu_seconds", "elapsed_seconds", "peak_rss_bytes")}
        summary.update(cpu_seconds_total=round(cpu_total, 6), elapsed_seconds_total=round(elapsed_total, 6),
                       peak_rss_bytes_postwrite=rss, within_budget=within_budget,
                       resource_total_scope="From CPU_STARTED after importing time through JSON close; excludes interpreter startup, time import, and final stdout serialization and printing.")
        print(json.dumps(summary))
    if not report["complete"] or not within_budget:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
