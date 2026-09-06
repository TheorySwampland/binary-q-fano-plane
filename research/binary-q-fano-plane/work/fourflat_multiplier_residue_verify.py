"""Verify only the saved first nonzero cube, using scalar row-weight counts."""

from time import process_time, monotonic

CPU_STARTED, WALL_STARTED = process_time(), monotonic()

from hashlib import sha256, shake_256
import json
from pathlib import Path
import resource
import signal

from affine_multiplier import stable_geometry
from independent_probe import SEEDS, all_lines, candidate_section, dot, mul


DATA = Path(__file__).resolve().parent / "data"
INPUT = DATA / "fourflat-multiplier-residue.json"
OUTPUT = DATA / "fourflat-multiplier-residue.verification.json"
PRODUCER_SHA256 = "d190a4b940ba8dce70b08e15c2daafad74709a8d9509bac1e233b596f64ba35c"
RECORD_SHA256 = "18cb147832d5b340768df202db15a9855d3be795a5d945ff3e013d0f191f1e4f"
SEED = "binary-q-fano-fourflat-natural-residue-v1"


def positions(value):
    while value:
        lowest = value & -value
        yield lowest.bit_length() - 1
        value ^= lowest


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


def rebuild(data):
    old, _, _, _, forms = data
    lines = sorted(all_lines(), key=lambda line: tuple(sorted(line)))
    section = candidate_section(SEEDS[0])
    residual = [line for line in lines if not any(line <= block for block in section)]
    complements = []
    for line in residual:
        span, complement = set(line) | {0}, []
        for unit in (1, 2, 4, 8, 16, 32):
            if unit not in span:
                complement.append(unit)
                span |= {x ^ unit for x in tuple(span)}
        assert len(complement) == 4
        complements.append(complement)
    form_index = {form: index for index, form in enumerate(forms)}
    assert len(form_index) == 5040

    def character(line_index, a):
        form = sum(dot(a, unit) << (4 * line_index + i)
                   for i, unit in enumerate(complements[line_index]))
        return form_index[form]

    omega = mul(mul(6, 6), 6)
    f4 = {frozenset((d, mul(omega, d), mul(mul(omega, omega), d)))
          for d in range(1, 64)}
    assert len(f4) == 21 and f4 <= set(residual)
    selected = [j for j, line in enumerate(residual)
                if line in f4 and all(not dot(1, d) for d in line)]
    assert len(selected) == 5
    core = sorted(set().union(*(residual[j] for j in selected)))
    assert core == [d for d in range(1, 64) if not dot(1, d) and not dot(46, d)]
    source, rows = [], {}
    for annihilator_index, annihilator in enumerate(lines):
        if 1 not in annihilator:
            continue
        space = {d for d in range(1, 64) if all(not dot(a, d) for a in annihilator)}
        inside = [j for j, line in enumerate(residual) if line <= space]
        internal = sum(block <= space for block in section)
        assert internal in (0, 1) and len(inside) == 20 - 4 * internal
        local = [j for j in selected if j in inside]
        assert len(local) in (1, 5)
        for a_position, a in enumerate(sorted(annihilator)):
            if a == 1:
                continue
            row_index = 3 * annihilator_index + a_position
            rows["new", row_index] = {"kind": "new", "row": row_index, "a": a,
                                      "k": len(inside) // 2, "directions": inside}
            for j in local:
                source.append({"kind": "new", "row": row_index, "a": a,
                               "annihilator": sorted(annihilator), "line": j,
                               "multiplier_character": character(j, a)})
    assert len(source) == 70 and len(rows) == 62
    old_index = {(a, d): index for index, (a, d, _, _) in enumerate(old)}
    for d in core:
        row_index = old_index[1, d]
        inside = [j for j, line in enumerate(residual)
                  if d in line and all(not dot(1, x) for x in line)]
        internal = sum(d in block and all(not dot(1, x) for x in block) for block in section)
        k = 5 - internal
        assert len(inside) == 2 * k
        assert old[row_index] == (1, d, k, [character(j, 1) for j in inside])
        rows["old", row_index] = {"kind": "old", "row": row_index, "a": 1,
                                  "k": k, "directions": inside}
        j = next(j for j in selected if d in residual[j])
        source.append({"kind": "old", "row": row_index, "a": 1, "d": d,
                       "line": j, "multiplier_character": character(j, 1)})
    assert len(source) == 85 and len(rows) == 77
    return source, list(rows.values()), complements, [sorted(residual[j]) for j in selected], core


def verify(report):
    blob = INPUT.read_bytes()
    assert sha256(blob).hexdigest() == RECORD_SHA256
    record = json.loads(blob)
    assert record["status"] == "degree exactly three for this fixed invariant representative"
    assert record["frozen_source_sha256"] == PRODUCER_SHA256
    assert sha256((DATA.parent / "fourflat_multiplier_residue.py").read_bytes()).hexdigest() == PRODUCER_SHA256
    for name, digest in {**record["input_sha256"], **record["inherited_input_sha256"]}.items():
        assert sha256((DATA / name).read_bytes()).hexdigest() == digest
    for name, digest in record["dependency_sha256"].items():
        assert sha256((DATA.parent / name).read_bytes()).hexdigest() == digest
    report.update(producer_record_sha256=sha256(blob).hexdigest(),
                  producer_source_sha256=PRODUCER_SHA256,
                  input_sha256={**record["input_sha256"], **record["inherited_input_sha256"]},
                  dependency_sha256=record["dependency_sha256"])
    data = stable_geometry()
    _, parity, pivots, free, _ = data
    assert free == record["free_original_indices"] and len(free) == 510
    source, rows, complements, f4, core = rebuild(data)
    assert source == record["geometric_source_terms"]
    assert f4 == record["f4_lines"] and core == record["f4_core_nonzero"]
    guard()

    column = record["witness_cube_index"]
    third = int(record["third_difference_hex"], 16)
    assert third and column == (third & -third).bit_length() - 1
    assert 0 <= column < 64 and record["evaluation_seed"] == SEED
    free_directions = [int(value, 16) for value in record["witness_directions_free_hex"]]
    assert len(free_directions) == 3
    assert record["witness_directions_free_hex"] == record["general_X_direction_triples_free_hex"][column]
    for axis, vector in zip(("a", "b", "c"), free_directions):
        expected = sum(((int.from_bytes(shake_256((SEED + axis).encode() + i.to_bytes(4, "little")).digest(8),
                                       "little") >> column) & 1) << i for i in range(510))
        assert vector == expected

    def lift(vector, affine):
        original = sum(1 << free[i] for i in positions(vector))
        for lead, (row, rhs) in sorted(pivots.items()):
            if ((original & row).bit_count() & 1) != (rhs if affine else 0):
                original ^= 1 << lead
        assert all(((original & row).bit_count() & 1) == (rhs if affine else 0) for row, rhs in parity)
        return original

    base = lift(0, True)
    assert hex(base) == record["particular_original_hex"] and record["particular_free_hex"] == "0x0"
    directions = [lift(vector, False) for vector in free_directions]
    vertices = [base ^ xor(directions[i] for i in positions(vertex)) for vertex in range(8)]
    assert len(set(vertices)) == 8
    values, weights_all, products_all = [], [], []
    for original in vertices:
        assert all(((original & row).bit_count() & 1) == rhs for row, rhs in parity)
        offsets = [xor(unit for i, unit in enumerate(complement) if (original >> (4 * j + i)) & 1)
                   for j, complement in enumerate(complements)]
        quadratics, weights = {}, []
        for row in rows:
            weight = sum(dot(row["a"], offsets[j]) for j in row["directions"])
            assert weight % 2 == row["k"] % 2
            quadratics[row["kind"], row["row"]] = ((weight * (weight - 1) // 2) ^ (row["k"] // 2)) & 1
            weights.append(weight)
        products = [dot(term["a"], offsets[term["line"]]) * quadratics[term["kind"], term["row"]]
                    for term in source]
        values.append(sum(products) % 2)
        weights_all.append(weights)
        products_all.append(hex(sum(value << index for index, value in enumerate(products))))
        guard()
    assert values == record["witness_eight_values"]
    assert values == [(int(value, 16) >> column) & 1 for value in record["eight_vertex_value_masks_hex"]]
    assert sum(values) % 2 == record["witness_third_difference"] == 1
    assert sha256(INPUT.read_bytes()).hexdigest() == report["producer_record_sha256"]
    report.update(status="independent single-cube verification passed", complete=True,
                  witness_cube_index=column, witness_directions_free_hex=[hex(value) for value in free_directions],
                  free_original_indices=free, particular_original_hex=hex(base),
                  eight_vertices_original_hex=[hex(value) for value in vertices],
                  geometric_source_terms=source, rebuilt_row_definitions=rows,
                  eight_vertex_row_weights=weights_all, eight_vertex_source_product_masks_hex=products_all,
                  witness_eight_values=values, witness_third_difference=1,
                  verified_source_terms=85, verified_row_definitions=77,
                  verified_cube_count=1, evaluated_vertices=8,
                  scalar_method="E2 equals binomial(row weight, 2) modulo two; offsets reconstructed in H/L.",
                  no_other_cube_evaluated=True, no_polynomial_matrix_elimination_performed=True,
                  conclusion_scope="Fixed R1 has degree exactly three on X510; membership modulo old invariant cubics remains untested.")


def main():
    if OUTPUT.exists():
        raise FileExistsError("The single-cube verification output already exists.")
    report = {"status": "in progress", "complete": False,
              "verification_source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
              "cpu_guard_seconds": 0.85, "memory_guard_bytes": 100_000_000}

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
        cpu_total = process_time() - CPU_STARTED
        elapsed_total = monotonic() - WALL_STARTED
        rss_postwrite = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        within_budget = cpu_total <= 1 and rss_postwrite <= 100_000_000
        summary = {key: report[key] for key in ("status", "complete", "cpu_seconds", "elapsed_seconds", "peak_rss_bytes")}
        summary.update(cpu_seconds_total=round(cpu_total, 6), elapsed_seconds_total=round(elapsed_total, 6),
                       peak_rss_bytes_postwrite=rss_postwrite, within_budget=within_budget,
                       resource_total_scope="Through JSON write; excludes final stdout serialization and printing.")
        print(json.dumps(summary))
    if not report["complete"] or not within_budget:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
