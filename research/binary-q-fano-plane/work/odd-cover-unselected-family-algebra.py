"""One bounded algebraic classification of the already saved compatibility tables.

No original geometry is regenerated, and no solver is imported. Fourteen
256-pair relations must first be proved affine by checking all1024 entries.
Only normalized affine dimension<=14 permits complete tuple enumeration.
Root schedules the unique actual execution after independent static review.
"""

from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import resource
import signal
import sys
from time import process_time


WORK = Path(__file__).resolve().parent
DATA = WORK / "data"
PREFIX = DATA / "odd-cover-unselected-family-algebra"
OUTPUT = PREFIX.with_suffix(".json")
CLAIM = PREFIX.with_suffix(".started.json")
COUPLING = DATA / "odd-cover-unselected-coupling.json"
INPUTS = {
    COUPLING: "22a64922616f307a795deaaacc5ee140eab8752f6d5c9c09e0a5cfc57e6afe4c",
    WORK / "odd-cover-unselected-coupling.py": "b8b4f6e976dc9b2b4ada59e5e6e506fea4de21248ab4c140a7e68b79d880ae08",
    WORK / "odd-cover-unselected-family.md": "80b3f27c3d78c0b0327e0ac9d1172030f35cc00b5fcfedc387e19cbb18d952c1",
}
EARLY_CPU_STOP = 0.70
MEMORY_STOP = 100_000_000
MAX_ENUMERATION_DIMENSION = 14
POINT_LABELS = (4, 1, 3, 7, 6, 5, 2)
M_COLUMNS = (6, 1, 2)
S_COLUMNS = (3, 4, 1)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def parity(value):
    return value.bit_count() & 1


def word(values):
    return sum(value << (5 * group) for group, value in enumerate(values))


def unpack(value):
    return tuple((value >> (5 * group)) & 31 for group in range(7))


def linear(value, columns):
    result = 0
    for bit, column in enumerate(columns):
        if value & (1 << bit):
            result ^= column
    return result


def elimination(equations, variables):
    """Highest-pivot echelon rows with exact XOR provenance in the input equations."""
    pivots = {}
    contradiction = None
    for index, (mask, rhs) in enumerate(equations):
        require(0 <= mask < (1 << variables) and rhs in (0, 1), "invalid linear equation")
        source = 1 << index
        while mask:
            pivot = mask.bit_length() - 1
            if pivot not in pivots:
                pivots[pivot] = (mask, rhs, source)
                break
            old_mask, old_rhs, old_source = pivots[pivot]
            mask ^= old_mask
            rhs ^= old_rhs
            source ^= old_source
        else:
            if rhs:
                contradiction = source
                break
    # Independently expand every saved provenance mask back to original rows.
    for mask, rhs, source in list(pivots.values()) + ([(0, 1, contradiction)] if contradiction is not None else []):
        original_mask = original_rhs = 0
        for index, (old_mask, old_rhs) in enumerate(equations):
            if source & (1 << index):
                original_mask ^= old_mask
                original_rhs ^= old_rhs
        require((original_mask, original_rhs) == (mask, rhs), "elimination provenance")
    return pivots, contradiction


def affine_solution(pivots, variables):
    free = [bit for bit in range(variables) if bit not in pivots]

    def extend(value, homogeneous):
        for pivot in sorted(pivots):
            mask, rhs, _ = pivots[pivot]
            if parity(mask & value) != (0 if homogeneous else rhs):
                value ^= 1 << pivot
        return value

    particular = extend(0, False)
    basis = [extend(1 << bit, True) for bit in free]
    require(all(parity(mask & particular) == rhs for mask, rhs, _ in pivots.values()), "affine particular")
    require(all(not parity(mask & vector) for mask, _, _ in pivots.values() for vector in basis), "nullspace basis")
    return particular, basis, free


def peak_rss():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)


class BudgetStop(Exception):
    pass


class ReductionUnavailable(Exception):
    pass


def main():
    if OUTPUT.exists() or CLAIM.exists():
        raise FileExistsError("Preserve the unique algebraic classification attempt")
    started = process_time()
    claim = {"created_utc": datetime.now(timezone.utc).isoformat(), "source_sha256": digest(Path(__file__)),
             "input_sha256": {str(path): expected for path, expected in INPUTS.items()},
             "maximum_attempts": 1, "cpu_budget_seconds": 1, "memory_budget_bytes": MEMORY_STOP,
             "early_cpu_stop_seconds": EARLY_CPU_STOP,
             "maximum_affine_dimension_for_enumeration": MAX_ENUMERATION_DIMENSION,
             "scope": "Only the frozen seven complete32-variant shear families; no new geometry or native solver"}
    with CLAIM.open("x") as stream:
        stream.write(json.dumps(claim, indent=2, sort_keys=True) + "\n")
    resource.setrlimit(resource.RLIMIT_CPU, (1, 2))
    report = {**claim, "outcome": "INCOMPLETE", "affine_relations_complete": False,
              "proposed_affine_reduction_refuted": False,
              "normalized_linear_system_complete": False, "tuple_enumeration_complete": False,
              "gl_classification_complete": False, "native_solver_invocations": 0,
              "geometry_enumerations": 0, "affine_relations": [], "global_equations": [],
              "affine_candidates": [], "compatible_normalized_tuples": [], "gl_classes": []}
    phase = "input_binding"
    exit_code = 0

    def check_budget():
        if process_time() - started >= EARLY_CPU_STOP:
            raise BudgetStop("cpu_budget")
        if peak_rss() >= MEMORY_STOP:
            raise BudgetStop("memory_budget")

    def timer_stop(*_):
        raise BudgetStop("cpu_timer")

    old_handler = signal.signal(signal.SIGPROF, timer_stop)
    signal.setitimer(signal.ITIMER_PROF, EARLY_CPU_STOP)
    try:
        for path, expected in INPUTS.items():
            require(digest(path) == expected, "input hash: " + str(path))
        saved = json.loads(COUPLING.read_text())
        groups = saved["variant_groups"]
        graphs = saved["compatibility_graph"]
        require(len(groups) == 7 and len(graphs) == 21, "saved model dimensions")
        require(saved["variant_enumeration_complete"] is True and saved["compatibility_graph_complete"] is True,
                "saved model not complete")
        require({(row["left_group"], row["right_group"]) for row in graphs}
                == {(left, right) for left in range(7) for right in range(left + 1, 7)}, "all saved group pairs")
        pair_counts = Counter()
        for row in graphs:
            masks = row["right_variant_bitmask_by_left_variant"]
            require(row["complete"] is True and len(masks) == 32
                    and all(type(mask) is int and 0 <= mask < (1 << 32) for mask in masks), "saved graph row")
            require(sum(mask.bit_count() for mask in masks) == row["compatible_pair_count"], "saved graph count")
            pair_counts[row["compatible_pair_count"]] += 1
        require(pair_counts == {256: 14, 384: 7}, "graph type count")
        known_tuple = tuple(saved["selected_variant_by_group"])
        require(len(known_tuple) == 7 and known_tuple[0] == 0
                and all(type(value) is int and 0 <= value < 32 for value in known_tuple), "known tuple format")
        require(all(row["right_variant_bitmask_by_left_variant"][known_tuple[row["left_group"]]]
                    & (1 << known_tuple[row["right_group"]]) for row in graphs), "known tuple fails saved graph")
        report["saved_graph_pair_count_histogram"] = dict(pair_counts)
        check_budget()

        phase = "affine_relation_reconstruction"
        for graph_index, graph in enumerate(graphs):
            if graph["compatible_pair_count"] != 256:
                continue
            left, right = graph["left_group"], graph["right_group"]
            masks = graph["right_variant_bitmask_by_left_variant"]
            allowed = [a | (b << 5) for a in range(32) for b in range(32) if masks[a] & (1 << b)]
            origin = min(allowed)
            directions = [(value ^ origin, 0) for value in allowed]
            direction_pivots, contradiction = elimination(directions, 10)
            require(contradiction is None and len(allowed) == 256, "direction-space consistency")
            if len(direction_pivots) != 8:
                require(len(direction_pivots) > 8, "256 different points span fewer than8 dimensions")
                differences = {value ^ origin for value in allowed}
                witness = None
                for index, first in enumerate(sorted(differences)):
                    witness = next(((first, second) for second in differences if first ^ second not in differences), None)
                    if witness is not None:
                        break
                    if index % 8 == 0:
                        check_budget()
                require(witness is not None, "nonaffine relation lacks a closure witness")
                report["non_affine_relation_witness"] = {
                    "source_graph_index": graph_index, "left_group": left, "right_group": right,
                    "origin": origin, "allowed_first": origin ^ witness[0], "allowed_second": origin ^ witness[1],
                    "missing_affine_sum": origin ^ witness[0] ^ witness[1],
                    "affine_hull_dimension": len(direction_pivots), "original_matrix_rows": masks}
                raise ReductionUnavailable("A256-pair relation is not affine; tuple enumeration was not started")
            _, normals, free = affine_solution(direction_pivots, 10)
            require(len(normals) == 2 and len(free) == 2, "affine relation codimension")
            local_equations = [(normal, parity(normal & origin)) for normal in normals]
            for value in range(1024):
                predicted = all(parity(mask & value) == rhs for mask, rhs in local_equations)
                recorded = bool(masks[value & 31] & (1 << (value >> 5)))
                require(predicted == recorded, "affine equations fail an original matrix entry")
            evidence = {"source_graph_index": graph_index, "left_group": left, "right_group": right,
                        "allowed_pair_count": 256, "affine_dimension": 8, "origin_10bit": origin,
                        "direction_basis_10bit": [row[0] for _, row in sorted(direction_pivots.items())],
                        "equations": [{"mask_10bit": mask, "rhs": rhs} for mask, rhs in local_equations],
                        "original_matrix_rows": masks, "all_1024_original_entries_checked": True}
            report["affine_relations"].append(evidence)
            for local_index, (mask, rhs) in enumerate(local_equations):
                lifted = ((mask & 31) << (5 * left)) | ((mask >> 5) << (5 * right))
                report["global_equations"].append({"mask_35bit": lifted, "rhs": rhs,
                    "source_graph_index": graph_index, "local_equation_index": local_index})
            check_budget()
        require(len(report["affine_relations"]) == 14 and len(report["global_equations"]) == 28,
                "all affine relations")
        report["affine_relations_complete"] = True

        phase = "normalized_linear_elimination"
        for bit in range(5):
            report["global_equations"].append({"mask_35bit": 1 << bit, "rhs": 0,
                                                "source": "first_group_variant_zero", "fixed_bit": bit})
        equations = [(row["mask_35bit"], row["rhs"]) for row in report["global_equations"]]
        pivots, contradiction = elimination(equations, 35)
        report["normalized_elimination"] = {
            "variables": 35, "original_rows": 33, "rank": len(pivots),
            "echelon_rows": [{"pivot": pivot, "mask_35bit": mask, "rhs": rhs,
                              "source_row_bitmask": source} for pivot, (mask, rhs, source) in sorted(pivots.items())],
            "contradiction_source_row_bitmask": contradiction}
        require(contradiction is None, "affine contradiction would reject the already saved compatible seed")
        particular, basis, free = affine_solution(pivots, 35)
        require(all(parity(mask & particular) == rhs for mask, rhs in equations), "particular original row")
        require(all(not parity(mask & vector) for mask, _ in equations for vector in basis), "nullspace original row")
        report["normalized_elimination"].update(particular_35bit=particular, nullspace_basis_35bit=basis,
                                               free_variable_bits=free, affine_dimension=len(basis))
        report["normalized_linear_system_complete"] = True
        check_budget()

        if len(basis) > MAX_ENUMERATION_DIMENSION:
            report.update(outcome="AFFINE COMPLETE; tuple enumeration not started because dimension exceeds14",
                          stop_reason="declared_dimension_limit")
        else:
            phase = "complete_affine_tuple_filter"
            nonlinear = [(index, row) for index, row in enumerate(graphs) if row["compatible_pair_count"] == 384]

            def compatible(values):
                return all(row["right_variant_bitmask_by_left_variant"][values[row["left_group"]]]
                           & (1 << values[row["right_group"]]) for row in graphs)

            legal = set()
            value = particular
            for index in range(1 << len(basis)):
                if index:
                    value ^= basis[(index & -index).bit_length() - 1]
                values = unpack(value)
                require(values[0] == 0, "normalization lost")
                failed = next((graph_index for graph_index, row in nonlinear
                               if not row["right_variant_bitmask_by_left_variant"][values[row["left_group"]]]
                               & (1 << values[row["right_group"]])), None)
                report["affine_candidates"].append({"gray_parameter": index ^ (index >> 1),
                                                     "tuple_word_35bit": value, "first_rejected_graph_index": failed})
                if failed is None:
                    require(compatible(values), "accepted tuple fails an original pair table")
                    require(value not in legal, "duplicate affine tuple")
                    legal.add(value)
                    report["compatible_normalized_tuples"].append({"tuple_word_35bit": value, "variants": values})
                if index % 128 == 0:
                    check_budget()
            report.update(affine_candidate_count=1 << len(basis), compatible_normalized_tuple_count=len(legal),
                          rejected_affine_tuple_count=(1 << len(basis)) - len(legal), tuple_enumeration_complete=True)
            known_word = word(known_tuple)
            require(known_word in legal, "saved compatible119 tuple missing")

            phase = "group_action_and_GL_classification"
            parameter_maps = []
            representatives = []
            for group, record in enumerate(groups):
                require(record["P"] == POINT_LABELS[group] and len(record["variants"]) == 32, "variant group label")
                mapping = {}
                reps = []
                for index, variant in enumerate(record["variants"]):
                    aliases = variant["shear_parameters"]
                    require(variant["variant_index"] == index and len(aliases) == 2
                            and aliases[0] ^ aliases[1] == 8 * POINT_LABELS[group], "variant stabilizer aliases")
                    for parameter in aliases:
                        require(0 <= parameter < 64 and parameter not in mapping, "parameter alias partition")
                        mapping[parameter] = index
                    reps.append(min(aliases))
                require(set(mapping) == set(range(64)) and mapping[0] == 0, "complete shear quotient")
                parameter_maps.append(mapping)
                representatives.append(reps)
            conjugation = [linear(parameter & 7, M_COLUMNS) | (linear(parameter >> 3, S_COLUMNS) << 3)
                           for parameter in range(64)]
            require(len(set(conjugation)) == 64, "Singer shear action is not invertible")
            for parameter in range(64):
                current_parameter = parameter
                for _ in range(7):
                    current_parameter = conjugation[current_parameter]
                require(current_parameter == parameter, "Singer shear action does not have order dividing7")
            require(all(conjugation[8 * point] == 8 * POINT_LABELS[(group + 1) % 7]
                        for group, point in enumerate(POINT_LABELS)), "Singer does not transport the stabilizer subgroups")
            singer_maps = []
            for group, record in enumerate(groups):
                target = (group + 1) % 7
                action = []
                for variant in record["variants"]:
                    images = {parameter_maps[target][conjugation[parameter]] for parameter in variant["shear_parameters"]}
                    require(len(images) == 1, "Singer action depends on variant alias")
                    action.append(images.pop())
                require(len(set(action)) == 32, "Singer variant action not bijective")
                singer_maps.append(action)

            def rotate(values):
                rotated = [0] * 7
                for group, index in enumerate(values):
                    rotated[(group + 1) % 7] = singer_maps[group][index]
                return tuple(rotated)

            def shear(values, parameter):
                return tuple(parameter_maps[group][representatives[group][index] ^ parameter]
                             for group, index in enumerate(values))

            report["group_action"] = {"order": 448, "shear_order": 64, "singer_order": 7,
                "M_columns": M_COLUMNS, "S_columns": S_COLUMNS,
                "parameter_representative_by_group_variant": representatives,
                "variant_by_group_shear_parameter": [[mapping[parameter] for parameter in range(64)] for mapping in parameter_maps],
                "singer_variant_maps_to_next_group": singer_maps,
                "normalization_stabilizer_parameters": [0, 32],
                "orbit_witness_order": "Apply the stated Singer power first, then add the stated shear parameter",
                "all_tuple_generation_rule": "Apply each of the32 first-group parameter representatives to every compatible normalized tuple; this is a bijection onto all unnormalized tuples",
                "classification_scope": "GL equivalence among legal119 configurations in this fixed family; not full ambient GL orbit size"}
            unseen = set(legal)
            while unseen:
                representative_word = min(unseen)
                representative = unpack(representative_word)
                current = representative
                members = {}
                for power in range(7):
                    normalizing = representatives[0][current[0]]
                    for parameter in (normalizing, normalizing ^ 32):
                        normalized = shear(current, parameter)
                        member_word = word(normalized)
                        require(normalized[0] == 0 and member_word in legal and compatible(normalized), "orbit left legal normalized tuples")
                        members.setdefault(member_word, {"tuple_word_35bit": member_word, "variants": normalized,
                            "transform_from_representative": {"singer_power": power, "shear_parameter": parameter}})
                    current = rotate(current)
                require(current == representative and len(members) in (2, 14), "normalized GL orbit size")
                require(set(members) <= unseen, "GL orbit partition overlaps an earlier class")
                unseen.difference_update(members)
                original_size = 32 * len(members)
                record = {"class_index": len(report["gl_classes"]), "representative_variants": representative,
                          "representative_word_35bit": representative_word, "normalized_orbit_size": len(members),
                          "family_GL_orbit_size": original_size, "stabilizer_order": 448 // original_size,
                          "members": [members[key] for key in sorted(members)],
                          "contains_previously_selected119": known_word in members}
                report["gl_classes"].append(record)
                check_budget()
            require(sum(row["normalized_orbit_size"] for row in report["gl_classes"]) == len(legal), "complete class partition")
            require(sum(row["contains_previously_selected119"] for row in report["gl_classes"]) == 1, "known seed class")
            report.update(gl_classification_complete=True, gl_class_count=len(report["gl_classes"]),
                          class_stabilizer_histogram=dict(Counter(row["stabilizer_order"] for row in report["gl_classes"])),
                          all_compatible_tuple_count=len(legal) * 32,
                          outcome="COMPLETE algebraic classification of the frozen compatibility family")
        for path, expected in INPUTS.items():
            require(digest(path) == expected, "input changed during algebraic classification")
        check_budget()
    except ReductionUnavailable as error:
        report.update(outcome="AFFINE REDUCTION REFUTED by an explicit saved-matrix witness",
                      proposed_affine_reduction_refuted=True, stop_reason=str(error),
                      gl_classification_complete=False)
    except BudgetStop as error:
        exit_code = 2
        report.update(outcome="INCOMPLETE bounded algebraic diagnostic", stop_reason=str(error),
                      gl_classification_complete=False)
    except BaseException as error:
        exit_code = 3
        report.update(outcome="INCOMPLETE after exception", exception=repr(error), gl_classification_complete=False)
        raise
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, old_handler)
        diagnostic_complete = exit_code == 0 and (
            report["gl_classification_complete"] or report["proposed_affine_reduction_refuted"]
            or (report["normalized_linear_system_complete"] and report.get("stop_reason") == "declared_dimension_limit"))
        report.update(last_phase=phase, claim_sha256=digest(CLAIM),
                      diagnostic_complete=diagnostic_complete,
                      cpu_seconds_before_report_write=process_time() - started,
                      peak_rss_bytes_before_report_write=peak_rss(),
                      resource_boundary="JSON measurements precede final serialization; stdout separately reports post-write total process CPU and RSS")
        OUTPUT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        cpu_after_write = process_time()
        rss_after_write = peak_rss()
        within_budget = cpu_after_write <= 1 and rss_after_write <= MEMORY_STOP
        if not within_budget:
            exit_code = max(exit_code, 2)
        summary = {key: report[key] for key in ("outcome", "affine_relations_complete",
              "normalized_linear_system_complete", "tuple_enumeration_complete", "gl_classification_complete",
              "cpu_seconds_before_report_write", "peak_rss_bytes_before_report_write")}
        summary.update({key: report[key] for key in ("compatible_normalized_tuple_count", "gl_class_count", "class_stabilizer_histogram")
                        if key in report})
        summary.update(diagnostic_complete=diagnostic_complete, complete=diagnostic_complete and within_budget,
                       within_budget=within_budget, total_process_cpu_seconds_after_report_write=cpu_after_write,
                       peak_rss_bytes_after_report_write=rss_after_write,
                       post_write_measurement_scope="Includes Python imports and report serialization; excludes this final stdout serialization and printing")
        print(json.dumps(summary, indent=2), flush=True)
    if exit_code:
        raise SystemExit(exit_code)


if __name__ == "__main__":
    main()
