"""Bounded exact cubic-symbol and lower-degree analysis of affine moments.

Finite third-difference ranks are used only as coefficient-rank lower bounds.
All reported degree falls have exact compact original-coordinate witnesses.
"""

from __future__ import annotations

import argparse
from hashlib import sha256, shake_256
from itertools import combinations, permutations
import json
from pathlib import Path
import resource
import signal
from time import monotonic, process_time

from affine_multiplier import CLOSURE, stable_geometry
from affine_obstruction import (bits, evaluate, quadratic_degree_drop,
                                quadratic_inputs)
from fourflat_obstruction import fourflat_rows


DATA = Path(__file__).resolve().parent / "data"
TRIPLES = tuple(combinations(range(4), 3))
CUBIC_MASKS = tuple(sum(1 << i for i in triple) for triple in TRIPLES)


class BudgetStop(Exception):
    pass


def linear_combination(mask, rows):
    value = 0
    for i in bits(mask):
        value ^= rows[i]
    return value


def rank_and_kernel(rows):
    pivots, kernel = {}, []
    for i, row in enumerate(rows):
        source = 1 << i
        while row:
            lead = row.bit_length() - 1
            if lead not in pivots:
                pivots[lead] = row, source
                break
            value, provenance = pivots[lead]
            row ^= value
            source ^= provenance
        if not row:
            assert not linear_combination(source, rows)
            kernel.append(source)
    return len(pivots), kernel


def original_values(data, count, inputs, homogeneous=False):
    _, parity_rows, pivots, free, _ = data
    ones = (1 << count) - 1
    values = [0] * 1344
    for index, value in zip(free, inputs):
        values[index] = value
    for index, (row, rhs) in sorted(pivots.items()):
        values[index] = (ones if rhs and not homogeneous else 0) ^ linear_combination(
            row ^ (1 << index), values)
    for row, rhs in parity_rows:
        assert linear_combination(row, values) == (
            ones if rhs and not homogeneous else 0)
    return values


def cubic_projection(anf):
    value = 0
    for j in range(336):
        for k, local_mask in enumerate(CUBIC_MASKS):
            value |= ((anf >> (15 * j + local_mask)) & 1) << (4 * j + k)
        assert not ((anf >> (15 * j + 15)) & 1)
    return value


def symbol_library(data, count=2048):
    seed = "binary-q-fano-moment-cubic-polar-v1"
    fields = []
    for axis in ("a", "b", "c"):
        inputs = [int.from_bytes(shake_256(
            (seed + axis).encode() + i.to_bytes(4, "little")).digest(count // 8), "little")
                  for i in range(len(data[3]))]
        fields.append(original_values(data, count, inputs, True))
    ones = (1 << count) - 1
    constants = original_values(data, count, [0] * len(data[3]))
    library = []
    for j in range(336):
        for triple in TRIPLES:
            indices = [4 * j + i for i in triple]
            symbol = 0
            for order in permutations(range(3)):
                symbol ^= fields[0][indices[order[0]]] & fields[1][
                    indices[order[1]]] & fields[2][indices[order[2]]]
            direct = 0
            for vertex in range(8):
                value = ones
                for index in indices:
                    factor = constants[index]
                    for axis in bits(vertex):
                        factor ^= fields[axis][index]
                    value &= factor
                direct ^= value
            assert direct == symbol
            library.append(symbol)
    rank, _ = rank_and_kernel(library)
    return library, {"variation_triples": count, "seed": seed,
                     "seed_convention": "SHAKE256((seed+axis).encode()+uint32 free index little endian), 2048 low-first bits; axis a,b,c.",
                     "original_cubic_monomials": len(library),
                     "library_symbol_evaluation_rank": rank,
                     "library_symbol_coefficient_rank_upper_bound": len(library),
                     "library_symbols_independent_certified": rank == len(library),
                     "all_1344_direct_eight_vertex_differences_verified": True,
                     "library_matrix_sha256": sha256(b"".join(
                         value.to_bytes(count // 8, "little") for value in library)).hexdigest()}


def evaluate_lower_anf(polynomials, data, count, inputs):
    originals = original_values(data, count, inputs)
    ones = (1 << count) - 1
    monomials = {0: ones}
    needed = set(i for anf in polynomials for i in bits(anf))
    for index in needed:
        if index == 0:
            continue
        j, mask_minus_one = divmod(index - 1, 15)
        mask = mask_minus_one + 1
        assert mask.bit_count() <= 2
        value = ones
        for i in bits(mask):
            value &= originals[4 * j + i]
        monomials[index] = value
    return [linear_combination(anf, monomials) for anf in polynomials]


def natural_kernel(model, labels, polynomials, report):
    """Realize the exact 35-dimensional kernel as End(H)/scalars."""
    recorded_path = DATA / "affine-moment-cubic.json"
    recorded = json.loads(recorded_path.read_text())
    assert recorded["cubic_moment_compact_anf_hex"] == [hex(value) for value in polynomials]
    top_rows = [cubic_projection(value) for value in polynomials]
    sources, generators = [], []
    for target in range(6):
        for domain in range(6):
            source = 0
            for i, label in enumerate(labels):
                d, subset = label["d"], label["subset"]
                if not ((d >> domain) & 1):
                    continue
                complement = model["quotients"][d - 1]["complement"]
                columns = [d, 1 << target] + [complement[j] for j in subset]
                if rank_and_kernel(columns)[0] == 6:
                    source ^= 1 << i
            assert not linear_combination(source, top_rows)
            lowered = linear_combination(source, polynomials)
            assert not cubic_projection(lowered)
            sources.append(source)
            generators.append({"endomorphism_target_bit": target,
                               "endomorphism_domain_bit": domain,
                               "moment_source_hex": hex(source),
                               "lowered_compact_anf_hex": hex(lowered)})
    rank, relations = rank_and_kernel(sources)
    assert rank == 35 and len(relations) == 1
    scalar = sum(1 << (6 * i + i) for i in range(6))
    assert relations == [scalar]
    recorded_sources = [int(value, 16) for value in recorded["exact_lowered_source_hex"]]
    assert rank_and_kernel(sources + recorded_sources)[0] == 35
    report.update(status="exact natural kernel certificate completed",
                  original_record_sha256=sha256(recorded_path.read_bytes()).hexdigest(),
                  cubic_moment_rows=315, endomorphism_generators=generators,
                  endomorphism_source_rank=rank,
                  scalar_identity_relation_hex=hex(scalar),
                  exact_same_source_space_as_recorded_35_kernel=True,
                  coefficient_rule="For E_target,domain and row(d,S), coefficient is bit_domain(d) times det[d,e_target,quotient_complement[S]].",
                  raw_lowered_polynomial_rank=rank_and_kernel([
                      linear_combination(source, polynomials) for source in sources])[0])


def raw_quartic(model, report):
    """Audit the full raw-coordinate moment filtration, without restriction to X."""
    rows = model["rows"]
    quartic_indices = model["row_indices_by_degree"][4]
    polynomials = [rows[i]["polynomial"] for i in quartic_indices]
    top_rows = [sum(((value >> (15 * j + 15)) & 1) << j
                    for j in range(336)) for value in polynomials]
    assert len(quartic_indices) == 63
    for index, top in zip(quartic_indices, top_rows):
        d = rows[index]["d"]
        incidence = sum(1 << j for j, line in enumerate(model["residual"]) if d in line)
        assert top == incidence
    rank, kernel = rank_and_kernel(top_rows)
    natural = [sum(((rows[index]["d"] >> bit) & 1) << i
                   for i, index in enumerate(quartic_indices)) for bit in range(6)]
    assert all(not linear_combination(source, top_rows) for source in natural)
    assert rank == 57 and rank_and_kernel(natural)[0] == len(kernel) == 6
    assert rank_and_kernel(natural + kernel)[0] == 6
    lowered = [linear_combination(source, polynomials) for source in natural]
    assert all(not any((value >> (15 * j + 15)) & 1 for j in range(336))
               for value in lowered)
    lower_indices = [i for i, row in enumerate(rows) if row["degree_bound"] <= 3]
    pivots = {}
    for i in lower_indices:
        value, source = rows[i]["polynomial"], 1 << i
        while value:
            lead = value.bit_length() - 1
            if lead not in pivots:
                pivots[lead] = value, source
                break
            old, used = pivots[lead]
            value ^= old
            source ^= used
    witnesses = []
    for bit, polynomial in enumerate(lowered):
        value, source = polynomial, 0
        while value:
            lead = value.bit_length() - 1
            if lead not in pivots:
                break
            old, used = pivots[lead]
            value ^= old
            source ^= used
        if not value:
            assert linear_combination(source, [row["polynomial"] for row in rows]) == polynomial
        witnesses.append({"linear_character_bit": bit, "quartic_source_hex": hex(natural[bit]),
                          "lowered_compact_anf_hex": hex(polynomial),
                          "in_lower_moment_span": not value,
                          "lower_moment_source_hex": hex(source) if not value else None,
                          "unreduced_remainder_hex": hex(value)})
    cumulative = []
    for degree in range(1, 5):
        selected = [row["polynomial"] for row in rows if row["degree_bound"] <= degree]
        mask = sum(1 << (15 * j + local) for j in range(336)
                   for local in range(1, 16) if local.bit_count() == degree)
        top_rank = rank_and_kernel([
            row["polynomial"] & mask for row in rows if row["degree_bound"] == degree])[0]
        cumulative.append({"largest_degree": degree, "rows": len(selected),
                           "exact_raw_polynomial_rank": rank_and_kernel(selected)[0],
                           "degree_symbol_rank": top_rank})
    report.update(status="exact raw-coordinate quartic and full moment filtration completed",
                  coordinate_scope="Original 1344 offset bits; no parity or 510-bit affine substitution.",
                  quartic_row_indices=quartic_indices, quartic_symbol_rank=rank,
                  quartic_kernel_dimension=6, all_quartic_symbols_equal_residual_incidence=True,
                  natural_kernel_is_full_dual_H=True, natural_kernel_witnesses=witnesses,
                  lower_moment_raw_rank=len(pivots), cumulative_raw_rank=cumulative,
                  all_degree_falls_stay_in_previous_layer=all(
                      stage["exact_raw_polynomial_rank"] -
                      (cumulative[i - 1]["exact_raw_polynomial_rank"] if i else 0)
                      == stage["degree_symbol_rank"] for i, stage in enumerate(cumulative)),
                  all_quartic_kernel_falls_in_lower_moment_span=all(
                      witness["in_lower_moment_span"] for witness in witnesses),
                  direction_choice_quotient_rank_reference=1737 - 336,
                  full_moment_raw_rank_matches_reference=cumulative[-1]["exact_raw_polynomial_rank"] == 1401)


def analyze(data, labels, polynomials, report, persist):
    assert len(polynomials) == 315 and len(labels) == 315
    report["cubic_moment_labels"] = labels
    report["compact_anf_convention"] = "bit0 constant; bit(15*j+m) is the monomial in local mask m, 1<=m<=15, of original residual direction j."
    report["cubic_moment_compact_anf_hex"] = [hex(value) for value in polynomials]
    top_rows = [cubic_projection(value) for value in polynomials]
    original_rank, kernel = rank_and_kernel(top_rows)
    lowered = [linear_combination(source, polynomials) for source in kernel]
    assert all(not cubic_projection(value) for value in lowered)
    report["original_cubic_rank"] = original_rank
    report["original_cubic_kernel_dimension"] = len(kernel)
    report["exact_lowered_source_hex"] = [hex(value) for value in kernel]
    report["exact_lowered_compact_anf_hex"] = [hex(value) for value in lowered]
    report["nonzero_original_lowered_rows"] = sum(bool(value) for value in lowered)
    library, library_report = symbol_library(data)
    report["polarization"] = library_report
    moment_symbols = [linear_combination(row, library) for row in top_rows]
    symbol_rank, evaluation_kernel = rank_and_kernel(moment_symbols)
    exact = symbol_rank == original_rank
    report["restricted_cubic_symbol_rank_lower_bound"] = symbol_rank
    report["restricted_cubic_symbol_rank_upper_bound"] = original_rank
    report["exact_restricted_cubic_symbol_rank"] = symbol_rank if exact else None
    report["all_cubic_degree_falls_generated_certified"] = exact
    report["sample_kernel_has_nonzero_original_symbol"] = any(
        linear_combination(source, top_rows) for source in evaluation_kernel)
    report["moment_symbol_matrix_sha256"] = sha256(b"".join(
        value.to_bytes(256, "little") for value in moment_symbols)).hexdigest()
    persist("exact compact kernel and finite cubic rank")
    if not lowered:
        report["status"] = ("no new quadratic consequence from the cubic moments"
                            if exact else "only a one-sided cubic rank bound; no degree-fall completeness claim")
        return
    count, inputs = quadratic_inputs(len(data[3]))
    new_rows, _ = fourflat_rows(data)
    combined_data = (data[0] + new_rows, *data[1:])
    old_quadratics = evaluate(*combined_data, count, inputs, False)
    lower_evaluations = evaluate_lower_anf(lowered, data, count, inputs)
    combined = old_quadratics + lower_evaluations
    joint_rank, _ = rank_and_kernel(combined)
    drop = quadratic_degree_drop(combined, inputs, count)
    assert joint_rank == drop["homogeneous_quadratic_rank"] + drop["affine_consequence_rank"]
    report["lower_degree_comparison"] = {
        "free_bits": len(data[3]), "free_original_indices": data[3],
        "evaluation_points": count, "old_joint_quadratic_rank": 1574,
        "lowered_row_rank": rank_and_kernel(lower_evaluations)[0],
        "rank_with_verified_lowered_rows": joint_rank,
        "new_quadratic_rank_modulo_old_joint": joint_rank - 1574,
        "degree_drop": drop,
        "source_convention": "first 3906 are point+fourflat rows; subsequent rows correspond to exact_lowered_source_hex.",
        "matrix_sha256": sha256(b"".join(value.to_bytes((count + 7) // 8, "little")
                                       for value in combined)).hexdigest()}
    report["status"] = ("completed exact cubic degree-fall analysis" if exact else
                        "completed exact original-coordinate falls only; additional restricted cubic cancellations unproved")
    persist("verified lower-degree comparison")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DATA / "affine-moment-cubic.json")
    parser.add_argument("--cpu-seconds", type=int, default=14)
    parser.add_argument("--natural-kernel", action="store_true")
    parser.add_argument("--quartic-raw", action="store_true")
    args = parser.parse_args()
    if not 1 <= args.cpu_seconds <= 14:
        parser.error("--cpu-seconds must be in [1,14]")
    started, cpu_started = monotonic(), process_time()
    report = {"status": "in progress", "cpu_limit_seconds": args.cpu_seconds,
              "closure_sha256": sha256(CLOSURE.read_bytes()).hexdigest(),
              "joint_quadratic_rank_source": "fourflat-obstruction.json",
              "joint_quadratic_certificate_sha256": sha256(
                  (DATA / "fourflat-obstruction.json").read_bytes()).hexdigest()}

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
    signal.setitimer(signal.ITIMER_REAL, 20)
    try:
        from affine_moment import build_moment_model

        model = build_moment_model()
        indices = model["row_indices_by_degree"][3]
        rows = [model["rows"][i] for i in indices]
        labels = [{key: row[key] for key in
                   ("d", "subset", "test_mask", "span_nonzero_characters")}
                  for row in rows]
        polynomials = [row["polynomial"] for row in rows]
        report["moment_generator_sha256"] = sha256(
            (Path(__file__).resolve().parent / "affine_moment.py").read_bytes()).hexdigest()
        if args.quartic_raw:
            if args.output == DATA / "affine-moment-cubic.json":
                args.output = DATA / "affine-moment-quartic-raw.json"
            raw_quartic(model, report)
        elif args.natural_kernel:
            if args.output == DATA / "affine-moment-cubic.json":
                args.output = DATA / "affine-moment-cubic-natural.json"
            natural_kernel(model, labels, polynomials, report)
        else:
            analyze(stable_geometry(), labels, polynomials, report, persist)
        persist("completed")
    except BudgetStop as error:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.setitimer(signal.ITIMER_REAL, 0)
        report["status"] = "budget stop; only completed exact stages may be used"
        report["stop_reason"] = str(error)
        persist("budget stop")
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.setitimer(signal.ITIMER_REAL, 0)


if __name__ == "__main__":
    main()
