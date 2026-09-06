"""Prepared cubic diagnostic; no polynomial-span matrix elimination.

Checks 64 general X510 direction triples. A nonzero cube is a certificate of
degree three; 64 zero values give UNKNOWN, never a lower-degree assertion.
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
OUTPUT = DATA / "fourflat-multiplier-residue.json"
COUNT = 64
SEED = "binary-q-fano-fourflat-natural-residue-v1"


def bits(value):
    while value:
        bit = value & -value
        yield bit.bit_length() - 1
        value ^= bit


def xor(values):
    answer = 0
    for value in values:
        answer ^= value
    return answer


def guard():
    if process_time() - CPU_STARTED >= 0.85:
        raise TimeoutError("0.85 CPU second guard")
    if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss >= 100_000_000:
        raise TimeoutError("100 MB RSS guard")


def build_source(data):
    old, _, _, _, characters = data
    new, new_labels = fourflat_rows(data)
    section = candidate_section(SEEDS[0])
    residual = sorted((line for line in all_lines()
                       if not any(line <= block for block in section)),
                      key=lambda line: tuple(sorted(line)))
    omega = mul(mul(6, 6), 6)
    assert omega != 1 and mul(omega, omega) ^ omega == 1
    spread = {frozenset((x, mul(omega, x), x ^ mul(omega, x))) for x in range(1, 64)}
    assert len(spread) == 21 and spread <= set(residual)
    selected = sorted((line for line in spread if all(not dot(1, d) for d in line)),
                      key=lambda line: tuple(sorted(line)))
    assert len(selected) == 5
    core = set().union(*selected)
    assert len(core) == 15 and len(core | {0}) == 16
    assert all(x ^ y in core | {0} for x in core | {0} for y in core | {0})
    assert not any(block <= core for block in section)
    selected_indices = {residual.index(line) for line in selected}
    character_lookup = {}
    for a, _, _, incident in old:
        for index in incident:
            form = characters[index]
            line_index = ((form & -form).bit_length() - 1) // 4
            assert 0 < form >> (4 * line_index) < 16
            previous = character_lookup.setdefault((line_index, a), index)
            assert previous == index
    assert len(character_lookup) == 5040
    source = []
    for row_index, ((a, annihilator, _, incident), label) in enumerate(zip(new, new_labels)):
        if 1 not in annihilator or a == 1:
            continue
        inside = selected_indices & set(label["residual_direction_indices"])
        assert len(inside) in (1, 5)
        for line_index in sorted(inside):
            multiplier = character_lookup[line_index, a]
            assert multiplier in incident
            source.append({"kind": "new", "row": row_index, "a": a,
                           "annihilator": list(annihilator), "line": line_index,
                           "multiplier_character": multiplier})
    assert len(source) == 70
    point_row = {(a, d): index for index, (a, d, _, _) in enumerate(old)}
    for d in sorted(core):
        line_index = next(j for j in selected_indices if d in residual[j])
        row_index = point_row[1, d]
        multiplier = character_lookup[line_index, 1]
        assert multiplier in old[row_index][3]
        source.append({"kind": "old", "row": row_index, "a": 1, "d": d,
                       "line": line_index, "multiplier_character": multiplier})
    assert len(source) == 85
    assert len({(item["kind"], item["row"], item["line"]) for item in source}) == 85
    return old, new, source, selected, sorted(core)


def run(report):
    names = ("fourflat-multiplier-membership.json", "fourflat-multiplier-membership.verification.json")
    blobs = {name: (DATA / name).read_bytes() for name in names}
    member = json.loads(blobs[names[0]])
    verification = json.loads(blobs[names[1]])
    assert member["target_in_old_derivative_space"] and member["old_source_coefficients_hex"] == "0x7fff"
    assert member["derived_relative_derivative_rank"] == 309
    assert verification["status"] == "independent direct certificate verification passed"
    assert verification["scalar_equals_all_point_Q_sum_verified"]
    assert verification["member_record_sha256"] == sha256(blobs[names[0]]).hexdigest()
    assert verification["verification_source_sha256"] == sha256((DATA.parent / "fourflat_multiplier_membership_verify.py").read_bytes()).hexdigest()
    for name, digest in member["input_sha256"].items():
        assert digest == sha256((DATA / name).read_bytes()).hexdigest()
    for name, digest in member["dependency_sha256"].items():
        assert digest == sha256((DATA.parent / name).read_bytes()).hexdigest()
    assert member["frozen_source_sha256"] == sha256((DATA.parent / "fourflat_multiplier_membership.py").read_bytes()).hexdigest()
    data = stable_geometry()
    old, new, source, selected, core = build_source(data)
    _, parity_rows, pivots, free, characters = data
    assert len(free) == 510
    report.update(input_sha256={name: sha256(blob).hexdigest() for name, blob in blobs.items()},
                  inherited_input_sha256=member["input_sha256"],
                  dependency_sha256=member["dependency_sha256"],
                  geometric_source_terms=source,
                  geometric_source_encoding="row is in old geometry() or new fourflat_rows(); line uses sorted residual directions; multiplier_character uses geometry()[4]",
                  f4_lines=[sorted(line) for line in selected], f4_core_nonzero=core,
                  free_original_indices=free, source_terms=85,
                  new_terms=70, old_terms=15)
    guard()

    ones = (1 << COUNT) - 1
    directions, free_fields = [], []
    for axis in ("a", "b", "c"):
        inputs = [int.from_bytes(shake_256((SEED + axis).encode() + i.to_bytes(4, "little")).digest(8), "little")
                  for i in range(510)]
        variables = [0] * 1344
        for original, value in zip(free, inputs):
            variables[original] = value
        for lead, (row, _) in sorted(pivots.items()):
            variables[lead] = xor(variables[index] for index in bits(row ^ (1 << lead)))
        assert all(not xor(variables[index] for index in bits(row)) for row, _ in parity_rows)
        fields = [xor(variables[index] for index in bits(form)) for form in characters]
        non_global = 0
        for _, _, _, incident in old:
            for index in incident[1:]:
                non_global |= fields[index] ^ fields[incident[0]]
        assert non_global == ones
        directions.append(fields)
        free_fields.append(inputs)
    free_triples = [[sum(((free_fields[axis][i] >> column) & 1) << i for i in range(510))
                     for axis in range(3)] for column in range(COUNT)]
    assert all(len({xor(vector[i] for i in bits(mask)) for mask in range(8)}) == 8
               for vector in free_triples)
    particular = 0
    for lead, (row, rhs) in sorted(pivots.items()):
        if ((row & particular).bit_count() & 1) != rhs:
            particular ^= 1 << lead
    constants = [ones if (form & particular).bit_count() & 1 else 0 for form in characters]
    report.update(general_X_direction_triples_free_hex=[[hex(value) for value in vector] for vector in free_triples],
                  particular_original_hex=hex(particular), particular_free_hex="0x0",
                  all_directions_outside_global_translation_subspace=True,
                  all_cube_vertices_distinct=True)
    guard()

    row_lookup = {(item["kind"], item["row"]): (new if item["kind"] == "new" else old)[item["row"]]
                  for item in source}
    polar_cache = {}
    for key, (_, _, _, incident) in row_lookup.items():
        assert all(not xor(fields[index] for index in incident) for fields in directions)
        polar_cache[key] = [xor(directions[left][index] & directions[right][index] for index in incident)
                            for left, right in ((1, 2), (0, 2), (0, 1))]
    third = 0
    for item in source:
        bilinear = polar_cache[item["kind"], item["row"]]
        third ^= xor(directions[axis][item["multiplier_character"]] & bilinear[axis] for axis in range(3))
    cubes = []
    for vertex in range(8):
        fields = [constant ^ xor(directions[axis][i] for axis in bits(vertex))
                  for i, constant in enumerate(constants)]
        quadratics = {}
        for key, (_, _, k, incident) in row_lookup.items():
            assert xor(fields[index] for index in incident) == (ones if k & 1 else 0)
            quadratics[key] = (ones if (k >> 1) & 1 else 0) ^ xor(
                fields[i] & fields[j] for i, j in combinations(incident, 2))
        cubes.append(xor(fields[item["multiplier_character"]] & quadratics[item["kind"], item["row"]]
                         for item in source))
    assert third == xor(cubes)
    report.update(third_difference_hex=hex(third),
                  eight_vertex_value_masks_hex=[hex(value) for value in cubes],
                  third_formula_equals_direct_cubes=True,
                  degree_upper_bound=3,
                  no_polynomial_matrix_elimination_performed=True,
                  no_old_cubic_matrix_recomputed=True)
    if third:
        column = (third & -third).bit_length() - 1
        report.update(status="degree exactly three for this fixed invariant representative",
                      witness_cube_index=column,
                      witness_directions_free_hex=[hex(value) for value in free_triples[column]],
                      witness_eight_values=[(value >> column) & 1 for value in cubes],
                      witness_third_difference=1,
                      conclusion_scope="This representative is not quadratic. No claim of independence modulo old cubics or other invariant new-source residues.")
    else:
        report.update(status="UNKNOWN: all 64 tested third differences vanish",
                      conclusion_scope="No identity, lower-degree, or kernel claim follows from these zero samples.")
    guard()


def main():
    if OUTPUT.exists():
        raise FileExistsError("The prepared single-run output already exists.")
    report = {"status": "in progress", "scope": "Original C9 SEEDS[0] section and X510; one explicit 85-term representative only.",
              "evaluation_seed": SEED, "direction_triples": COUNT,
              "direction_rule": "SHAKE256(seed+axis+uint32 little-endian free index), eight output bytes low bits first; homogeneous full X510 coordinates, not the six global translation directions",
              "cpu_guard_seconds": 0.85, "memory_guard_bytes": 100_000_000,
              "frozen_source_sha256": sha256(Path(__file__).read_bytes()).hexdigest()}

    def stop(*_):
        raise TimeoutError("CPU or wall signal")

    signal.signal(signal.SIGPROF, stop)
    signal.signal(signal.SIGALRM, stop)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, 0.85 - (process_time() - CPU_STARTED)))
    signal.setitimer(signal.ITIMER_REAL, 4)
    try:
        run(report)
    except TimeoutError as error:
        for key in ("witness_cube_index", "witness_directions_free_hex", "witness_eight_values",
                    "witness_third_difference", "conclusion_scope"):
            report.pop(key, None)
        report.update(status="budget stop; no completed degree claim", stop_reason=str(error))
    except AssertionError:
        report["status"] = "validation failed; no degree claim"
        raise
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.setitimer(signal.ITIMER_REAL, 0)
        report.update(cpu_seconds=round(process_time() - CPU_STARTED, 6),
                      elapsed_seconds=round(monotonic() - WALL_STARTED, 6),
                      peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        with OUTPUT.open("x") as output:
            output.write(json.dumps(report, indent=2, sort_keys=True) + "\n")
        cpu_total = process_time() - CPU_STARTED
        elapsed_total = monotonic() - WALL_STARTED
        rss_postwrite = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        within_budget = cpu_total <= 1 and rss_postwrite <= 100_000_000
        complete = report["status"] in (
            "degree exactly three for this fixed invariant representative",
            "UNKNOWN: all 64 tested third differences vanish")
        summary = {key: report[key] for key in ("status", "cpu_seconds", "elapsed_seconds", "peak_rss_bytes")}
        summary.update(cpu_seconds_total=round(cpu_total, 6),
                       elapsed_seconds_total=round(elapsed_total, 6),
                       peak_rss_bytes_postwrite=rss_postwrite,
                       resource_total_scope="Through JSON write; excludes final stdout serialization and printing.",
                       complete=complete, within_budget=within_budget)
        print(json.dumps(summary))
    if not complete or not within_budget:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
