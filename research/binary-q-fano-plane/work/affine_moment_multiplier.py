"""Joint cubic-symbol analysis of local Fourier multipliers and true moments.

All rows use the same 16384 homogeneous triples. Evaluation ranks are only
coefficient-rank lower bounds; every reported exact degree fall is linked to
an existing original-coordinate polynomial certificate.
"""

from __future__ import annotations

import argparse
from hashlib import sha256, shake_256
from itertools import permutations
import json
from pathlib import Path
import resource
import signal
from time import monotonic, process_time

from affine_multiplier import CLOSURE, stable_geometry
from affine_moment import build_moment_model, evaluate_polynomials
from affine_moment_cubic import (TRIPLES, cubic_projection, linear_combination,
                                 original_values, rank_and_kernel)
from affine_obstruction import bits


DATA = Path(__file__).resolve().parent / "data"
COUNT = 16384
SEED = "binary-q-fano-affine-multiplier-polar-v1"


class BudgetStop(Exception):
    pass


class JointBasis:
    def __init__(self):
        self.pivots = {}
        self.rows = []
        self.kernel = []

    def append(self, row):
        source = 1 << len(self.rows)
        self.rows.append(row)
        while row:
            lead = row.bit_length() - 1
            if lead not in self.pivots:
                self.pivots[lead] = row, source
                return
            old, used = self.pivots[lead]
            row ^= old
            source ^= used
        assert not linear_combination(source, self.rows)
        self.kernel.append(source)


def source_coordinates(value, sources):
    pivots = {}
    for i, row in enumerate(sources):
        source = 1 << i
        while row:
            lead = row.bit_length() - 1
            if lead not in pivots:
                pivots[lead] = row, source
                break
            old, used = pivots[lead]
            row ^= old
            source ^= used
        assert row
    result = 0
    while value:
        lead = value.bit_length() - 1
        if lead not in pivots:
            return None
        row, source = pivots[lead]
        value ^= row
        result ^= source
    return result


def fields(data):
    original, characters = [], []
    for axis in ("a", "b", "c"):
        inputs = [int.from_bytes(shake_256(
            (SEED + axis).encode() + i.to_bytes(4, "little")).digest(COUNT // 8), "little")
                  for i in range(len(data[3]))]
        values = original_values(data, COUNT, inputs, True)
        original.append(values)
        characters.append([linear_combination(form, values) for form in data[4]])
    constants = original_values(data, COUNT, [0] * len(data[3]))
    character_constants = [linear_combination(form, constants) for form in data[4]]
    return original, characters, constants, character_constants


def old_multiplier_rows(data, character_fields, constants, basis, report, persist):
    ones = (1 << COUNT) - 1
    labels, digest = [], sha256()
    for target_k in range(2, 6):
        added = 0
        for row_index, (a, d, k, incident) in enumerate(data[0]):
            if k != target_k:
                continue
            bilinear = [linear_combination((1 << len(incident)) - 1, [
                character_fields[left][index] & character_fields[right][index]
                for index in incident]) for left, right in ((1, 2), (0, 2), (0, 1))]
            cubes = []
            for vertex in range(8):
                e1 = e2 = 0
                for index in incident:
                    value = constants[index]
                    for axis in bits(vertex):
                        value ^= character_fields[axis][index]
                    e2 ^= e1 & value
                    e1 ^= value
                assert e1 == (ones if k & 1 else 0)
                cubes.append(e2 ^ (ones if (k >> 1) & 1 else 0))
            selected = incident[:1] if k == 2 else incident[:-1]
            for position, index in enumerate(selected):
                symbol = 0
                for axis in range(3):
                    symbol ^= character_fields[axis][index] & bilinear[axis]
                direct = 0
                for vertex in range(8):
                    value = constants[index]
                    for axis in bits(vertex):
                        value ^= character_fields[axis][index]
                    direct ^= value & cubes[vertex]
                assert direct == symbol
                basis.append(symbol)
                digest.update(symbol.to_bytes(COUNT // 8, "little"))
                labels.append({"point_row_index": row_index, "a": a, "d": d,
                               "k": k, "selected_position": position,
                               "character_index": index})
                added += 1
        report["stage"].append({"phase": "old multiplier prefix", "largest_k": target_k,
                                "rows_added": added, "rows": len(basis.rows),
                                "evaluation_rank": len(basis.pivots)})
        persist("joint matrix prefix through k=" + str(target_k))
    assert len(basis.rows) == len(basis.pivots) == 13059 and not basis.kernel
    report["old_multiplier_rows"] = labels
    report["old_symbol_matrix_sha256"] = digest.hexdigest()
    old = json.loads((DATA / "affine-multiplier-polar.json").read_text())
    assert digest.hexdigest() == old["matrix_sha256"]
    report["old_matrix_exactly_matches_previous_certificate"] = True
    report["all_old_rows_direct_eight_vertex_checked"] = True


def new_moment_rows(model, original, constants, report):
    library = []
    for j in range(336):
        for triple in TRIPLES:
            indices = [4 * j + i for i in triple]
            value = 0
            for order in permutations(range(3)):
                value ^= (original[0][indices[order[0]]] &
                          original[1][indices[order[1]]] &
                          original[2][indices[order[2]]])
            library.append(value)
    indices = model["row_indices_by_degree"][3]
    rows = [model["rows"][i] for i in indices]
    polynomials = [row["polynomial"] for row in rows]
    recorded = json.loads((DATA / "affine-moment-cubic.json").read_text())
    assert [hex(value) for value in polynomials] == recorded["cubic_moment_compact_anf_hex"]
    top = [cubic_projection(value) for value in polynomials]
    raw_rank, _ = rank_and_kernel(top)
    assert raw_rank == 280
    symbols = [linear_combination(value, library) for value in top]
    direct = [0] * 315
    ones = (1 << COUNT) - 1
    for vertex in range(8):
        variables = list(constants)
        for axis in bits(vertex):
            variables = [left ^ right for left, right in zip(variables, original[axis])]
        values = evaluate_polynomials(polynomials, variables, ones, max_degree=3)
        direct = [left ^ right for left, right in zip(direct, values)]
    assert direct == symbols
    report["cubic_moment_rows"] = [{key: row[key] for key in
                                  ("d", "subset", "span_nonzero_characters")}
                                 for row in rows]
    report["new_moment_symbol_rank_upper_bound"] = raw_rank
    report["all_315_new_rows_direct_eight_vertex_checked"] = True
    report["new_moment_symbol_matrix_sha256"] = sha256(b"".join(
        value.to_bytes(COUNT // 8, "little") for value in symbols)).hexdigest()
    return symbols, polynomials, top, recorded


def analyze(report, persist):
    data = stable_geometry()
    model = build_moment_model()
    original, characters, constants, character_constants = fields(data)
    report.update(free_bits=len(data[3]), free_original_indices=data[3],
                  variation_triples=COUNT, seed=SEED,
                  seed_convention="SHAKE256((seed+axis).encode()+uint32 free index little endian), low bits first; axis a,b,c.",
                  source_row_convention="First 13059 are old_multiplier_rows; last 315 are cubic_moment_rows.",
                  stage=[])
    basis = JointBasis()
    old_multiplier_rows(data, characters, character_constants, basis, report, persist)
    new, polynomials, top, recorded = new_moment_rows(model, original, constants, report)
    for symbol in new:
        basis.append(symbol)
    assert len(basis.rows) == 13374
    lower_bound, upper_bound = len(basis.pivots), 13059 + 280
    report.update(joint_symbol_evaluation_rank=lower_bound,
                  joint_symbol_rank_upper_bound=upper_bound,
                  joint_exact_symbol_rank=lower_bound if lower_bound == upper_bound else None,
                  evaluation_kernel_dimension=len(basis.kernel),
                  reached_coefficient_rank_upper_bound=lower_bound == upper_bound,
                  joint_symbol_matrix_sha256=sha256(b"".join(
                      value.to_bytes(COUNT // 8, "little") for value in basis.rows)).hexdigest())
    old_mask = (1 << 13059) - 1
    known_sources = [int(value, 16) for value in recorded["exact_lowered_source_hex"]]
    known_lowered = [int(value, 16) for value in recorded["exact_lowered_compact_anf_hex"]]
    witnesses = []
    for source in basis.kernel:
        old_source, moment_source = source & old_mask, source >> 13059
        witness = {"old_multiplier_source_hex": hex(old_source),
                   "cubic_moment_source_hex": hex(moment_source)}
        if not old_source and not linear_combination(moment_source, top):
            coordinates = source_coordinates(moment_source, known_sources)
            assert coordinates is not None
            lowered = linear_combination(moment_source, polynomials)
            assert lowered == linear_combination(coordinates, known_lowered)
            witness.update(status="exact original-ANF moment kernel with prior lower-degree certificate",
                           prior_kernel_coordinates_hex=hex(coordinates),
                           lowered_compact_anf_hex=hex(lowered))
        else:
            witness["status"] = "finite-evaluation kernel only; exact cubic-symbol identity unproved"
        witnesses.append(witness)
    report["kernel_witness"] = witnesses
    if lower_bound == upper_bound:
        assert len(witnesses) == 35
        assert all(witness["status"].startswith("exact original-ANF") for witness in witnesses)
        report.update(status="exact joint cubic rank attained; no new quadratic consequence",
                      all_kernel_relations_exactly_linked_to_prior_moment_kernel=True,
                      derived_joint_degree_three_space_rank=1574 + upper_bound,
                      derived_full_space_with_quartic_moments_rank=1574 + upper_bound + 57,
                      derived_degree_at_most_two_part_rank=1574,
                      derived_affine_part_rank=0)
    else:
        report["status"] = "joint rank lower bound only; mixed evaluation kernels require exact validation"
    persist("joint moment/multiplier matrix completed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DATA / "affine-moment-multiplier.json")
    parser.add_argument("--cpu-seconds", type=int, default=29)
    args = parser.parse_args()
    if not 1 <= args.cpu_seconds <= 29:
        parser.error("--cpu-seconds must be in [1,29]")
    started, cpu_started = monotonic(), process_time()
    names = ["affine-multiplier-polar.json", "affine-moment-cubic.json",
             "affine-moment-quartic-theory.json", "fourflat-obstruction.json"]
    report = {"status": "in progress", "cpu_limit_seconds": args.cpu_seconds,
              "closure_sha256": sha256(CLOSURE.read_bytes()).hexdigest(),
              "input_certificate_sha256": {name: sha256((DATA / name).read_bytes()).hexdigest()
                                          for name in names}}

    def persist(phase):
        report.update(phase=phase, cpu_seconds=round(process_time() - cpu_started, 6),
                      elapsed_seconds=round(monotonic() - started, 6),
                      peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps({key: report[key] for key in
                          ("phase", "cpu_seconds", "elapsed_seconds", "peak_rss_bytes")}), flush=True)
        if report["peak_rss_bytes"] >= 900_000_000 and phase != "budget stop":
            raise BudgetStop("memory guard")

    def stop(*_):
        raise BudgetStop("CPU or wall alarm")

    signal.signal(signal.SIGPROF, stop)
    signal.signal(signal.SIGALRM, stop)
    signal.setitimer(signal.ITIMER_PROF, args.cpu_seconds)
    signal.setitimer(signal.ITIMER_REAL, 45)
    try:
        analyze(report, persist)
        persist("completed")
    except BudgetStop as error:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.setitimer(signal.ITIMER_REAL, 0)
        report["status"] = "budget stop; only completed certified stages may be used"
        report["stop_reason"] = str(error)
        persist("budget stop")
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.setitimer(signal.ITIMER_REAL, 0)


if __name__ == "__main__":
    main()
