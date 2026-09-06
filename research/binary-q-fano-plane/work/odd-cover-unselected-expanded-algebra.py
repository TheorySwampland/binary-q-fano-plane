"""Prepare only: Root alone may execute this once after independent static review.

Read frozen two-prototype tables; independently certify all 84 affine hulls,
then all 128 normalized linear branches, then apply a single enumeration gate.
No geometry, variant generation, research imports, subprocesses or solver.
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
SOURCE = Path(__file__).resolve()
PREFIX = DATA / "odd-cover-unselected-expanded-algebra"
OUTPUT = PREFIX.with_suffix(".json")
CLAIM = PREFIX.with_suffix(".started.json")
EXPANDED = DATA / "odd-cover-unselected-expanded-family.json"
PRODUCER = WORK / "odd-cover-unselected-expanded-family.py"
REVIEW = DATA / "odd-cover-unselected-expanded-family-result-review.json"
REVIEW_EXECUTION = DATA / "odd-cover-unselected-expanded-family-result-review.execution.json"
OLD_ALGEBRA = DATA / "odd-cover-unselected-family-algebra.json"
OLD_REVIEW = DATA / "odd-cover-unselected-family-algebra-result-review.json"
GL_THEOREM = WORK / "odd-cover-unselected-family.md"
INPUTS = {
    EXPANDED: "22f69d0a3f7887768dc59eca4ae657545a5a957b4ed40f7d03d1fe91ac7646d6",
    PRODUCER: "ca1539fbac5a1228ecf7a87bf538fe85c01b3257d4ae0b73a74b9241f4fe056b",
    REVIEW: "56a3b05ffba1aec1b5cb1dd046731a913ddc6fd044c37da83adee0cc6be4d587",
    REVIEW_EXECUTION: "9a8b9310e56678f71459dc111fd3ce282edc90d7bc453089e439c18e190ede06",
    OLD_ALGEBRA: "ed9a528298697d906f98b90b7eb5e3fdda71a7342108d35e5e233afd7def85d7",
    OLD_REVIEW: "4b89e44103c699f864526dc717567e8342df78f30224f2f9b7ff532f6981aeed",
    GL_THEOREM: "80b3f27c3d78c0b0327e0ac9d1172030f35cc00b5fcfedc387e19cbb18d952c1",
}
POINT_LABELS = (4, 1, 3, 7, 6, 5, 2)
CPU_BUDGET = 2.0
EARLY_CPU_STOP = 1.30
MEMORY_STOP = 150_000_000
MAX_BRANCH_DIMENSION = 14
MAX_TOTAL_CANDIDATES = 65_536
LOW32 = (1 << 32) - 1


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def parity(value):
    return value.bit_count() & 1


def linear(value, columns):
    result = 0
    while value:
        bit = value & -value
        result ^= columns[bit.bit_length() - 1]
        value ^= bit
    return result


def word(values, width):
    return sum(value << (width * group) for group, value in enumerate(values))


def unpack(value, width):
    mask = (1 << width) - 1
    return tuple((value >> (width * group)) & mask for group in range(7))


def tuple_record(values):
    return {"tuple_word_42bit": word(values, 6), "variants_6bit": values,
            "prototype_bits": [value >> 5 for value in values],
            "shear_indices_5bit": [value & 31 for value in values]}


def peak_rss():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)


def elimination(equations, variables):
    """Highest pivots with exact XOR provenance in the original ordered rows."""
    pivots = {}
    contradiction = None
    for index, (mask, rhs) in enumerate(equations):
        require(type(mask) is int and 0 <= mask < (1 << variables)
                and rhs in (0, 1), "linear row format")
        provenance = 1 << index
        while mask:
            pivot = mask.bit_length() - 1
            if pivot not in pivots:
                pivots[pivot] = (mask, rhs, provenance)
                break
            old_mask, old_rhs, old_provenance = pivots[pivot]
            mask ^= old_mask
            rhs ^= old_rhs
            provenance ^= old_provenance
        else:
            if rhs and contradiction is None:
                contradiction = provenance
    certificates = list(pivots.values())
    if contradiction is not None:
        certificates.append((0, 1, contradiction))
    for mask, rhs, provenance in certificates:
        recovered_mask = recovered_rhs = 0
        remaining = provenance
        while remaining:
            bit = remaining & -remaining
            source_mask, source_rhs = equations[bit.bit_length() - 1]
            recovered_mask ^= source_mask
            recovered_rhs ^= source_rhs
            remaining ^= bit
        require((recovered_mask, recovered_rhs) == (mask, rhs), "exact XOR provenance")
    for mask, rhs in equations:
        while mask:
            pivot = mask.bit_length() - 1
            require(pivot in pivots, "original row outside saved echelon span")
            mask ^= pivots[pivot][0]
            rhs ^= pivots[pivot][1]
        require(contradiction is not None or rhs == 0, "unrecorded contradiction")
    return pivots, contradiction


def affine_solution(pivots, variables):
    free = [bit for bit in range(variables) if bit not in pivots]

    def extend(value, homogeneous):
        for pivot, (mask, rhs, _) in sorted(pivots.items()):
            if parity(mask & value) != (0 if homogeneous else rhs):
                value ^= 1 << pivot
        return value

    particular = extend(0, False)
    kernel = [extend(1 << bit, True) for bit in free]
    require(all(parity(mask & particular) == rhs for mask, rhs, _ in pivots.values()), "echelon particular")
    require(all(not parity(mask & vector) for mask, _, _ in pivots.values() for vector in kernel), "echelon kernel")
    require(all(((vector >> bit) & 1) == int(i == j)
                for i, vector in enumerate(kernel) for j, bit in enumerate(free)), "independent free coordinates")
    return particular, kernel, free


class BudgetStop(Exception):
    pass


class ReductionUnavailable(Exception):
    pass


class EnumerationUnavailable(Exception):
    pass


def main():
    if OUTPUT.exists() or CLAIM.exists():
        raise FileExistsError("Preserve the unique expanded-algebra attempt; no retry")
    claim = {"created_utc": datetime.now(timezone.utc).isoformat(),
             "source_sha256": digest(SOURCE),
             "input_sha256": {str(path): expected for path, expected in INPUTS.items()},
             "maximum_attempts": 1, "cpu_budget_seconds": CPU_BUDGET,
             "early_total_process_cpu_stop_seconds": EARLY_CPU_STOP,
             "memory_budget_bytes": MEMORY_STOP,
             "maximum_consistent_branch_dimension": MAX_BRANCH_DIMENSION,
             "maximum_total_affine_candidates": MAX_TOTAL_CANDIDATES,
             "scope": "Frozen full two-prototype compatibility tables only; no geometry or extension search"}
    with CLAIM.open("x") as stream:
        stream.write(json.dumps(claim, indent=2, sort_keys=True) + "\n")
    report = {**claim, "outcome": "INCOMPLETE", "diagnostic_complete": False,
              "native_solver_invocations": 0, "native_processes_launched": 0,
              "variant_generation_performed": False, "geometry_generation_performed": False,
              "input_binding_complete": False, "input_binding_unchanged_at_end": False,
              "saved_parameter_action_complete": False, "affine_hulls_complete": False,
              "planned_structure_refuted": False, "normalized_linear_system_complete": False,
              "enumeration_gate_passed": False, "enumeration_declined_by_declared_cap": False,
              "tuple_enumeration_complete": False, "g_classification_complete": False,
              "gl_classification_complete": False, "subtype_hulls": [], "prototype_branches": [],
              "compatible_normalized_tuples": [], "g_classes": [],
              "normalization": "First-group five-bit shear index zero; its prototype bit remains free",
              "candidate_certificate": "For branch counter c use Gray mask c XOR (c>>1), XOR the indicated saved kernel vectors with the particular vector; first_reject_graph_index[c] is 0..20 or 21 for accepted",
              "extension_scope": "Identify the bound previously excluded old class only; every new class has extension status Not evaluated",
              "global_nonexistence_claimed": False, "new_extendibility_claimed": False}
    phase = "resource_initialization"
    exit_code = 0
    old_prof = old_xcpu = None

    def check_budget():
        if process_time() >= EARLY_CPU_STOP:
            raise BudgetStop("total_process_cpu_soft_stop")
        if peak_rss() >= MEMORY_STOP:
            raise BudgetStop("memory_budget")

    def interrupted(*_):
        raise BudgetStop("cpu_signal")

    try:
        resource.setrlimit(resource.RLIMIT_CPU, (2, 3))
        old_prof = signal.signal(signal.SIGPROF, interrupted)
        old_xcpu = signal.signal(signal.SIGXCPU, interrupted)
        signal.setitimer(signal.ITIMER_PROF, max(0.001, EARLY_CPU_STOP - process_time()))
        phase = "input_binding"
        for path, expected in INPUTS.items():
            require(digest(path) == expected, "input hash: " + str(path))
            check_budget()
        expanded = json.loads(EXPANDED.read_text())
        review = json.loads(REVIEW.read_text())
        review_execution = json.loads(REVIEW_EXECUTION.read_text())
        algebra = json.loads(OLD_ALGEBRA.read_text())
        old_review = json.loads(OLD_REVIEW.read_text())
        require(expanded["source_sha256"] == INPUTS[PRODUCER]
                and expanded["diagnostic_complete"] is True
                and expanded["compatibility_graph_complete"] is True
                and expanded["variant_enumeration_complete"] is True
                and expanded["shear_validation_complete"] is True
                and expanded["prototype_validation_complete"] is True
                and expanded["old_variant_data_match_complete"] is True
                and expanded["old_compatibility_graph_match_complete"] is True
                and expanded["prototype_orbits_disjoint"] is True, "frozen producer prerequisite")
        require(review["verdict"] == "PASS" and review["audit_complete"] is True
                and review["all_21_full_graphs_verified"] is True
                and review["all_84_quadrant_statistics_complete"] is True
                and review["original_geometry_compatibility_entries_checked"] == 86016,
                "frozen geometry review prerequisite")
        review_footer = review_execution["stdout_json"]
        require(review_execution["exit_code"] == 0 and review_footer["exit_code"] == 0
                and review_footer["complete"] is True and review_footer["within_budget"] is True
                and review_execution["result_sha256"] == review_footer["output_sha256"] == INPUTS[REVIEW]
                and review_execution["source_sha256"] == review["source_sha256"]
                and review_execution["claim_sha256"] == review["claim_sha256"]
                and review_footer["audit_complete"] is True and review_footer["verdict"] == "PASS",
                "frozen geometry review actual execution acceptance")
        for path in (EXPANDED, PRODUCER, OLD_ALGEBRA, OLD_REVIEW, GL_THEOREM):
            require(review["input_sha256"][str(path)] == INPUTS[path], "geometry review input binding")
        require(old_review["verdict"] == "PASS" and old_review["audit_complete"] is True
                and old_review["fixed_family_nonextendible"] is True
                and algebra["diagnostic_complete"] is True
                and algebra["gl_classification_complete"] is True, "old classification review")
        for path in (OLD_ALGEBRA, GL_THEOREM):
            require(old_review["input_sha256"][str(path)] == INPUTS[path], "old review input binding")
        frozen_legal = {word(row["variants"], 6) for row in algebra["compatible_normalized_tuples"]}
        require(len(frozen_legal) == 2 and frozen_legal ==
                {word(values, 6) for values in old_review["compatible_normalized_tuples"]}, "old two-tuple binding")
        require(all(len(unpack(w, 6)) == 7 and all(v < 32 for v in unpack(w, 6))
                    and unpack(w, 6)[0] == 0 for w in frozen_legal), "old normalized tuple format")
        graphs = expanded["compatibility_graph"]
        pairs = [(left, right) for left in range(7) for right in range(left + 1, 7)]
        require(len(graphs) == 21 and [(row["left_group"], row["right_group"]) for row in graphs] == pairs,
                "frozen graph order")
        matrices = [row["right_variant_bitmask_by_left_variant"] for row in graphs]
        require(all(row["complete"] is True and len(matrix) == 64
                    and all(type(v) is int and 0 <= v < (1 << 64) for v in matrix)
                    and sum(v.bit_count() for v in matrix) == row["compatible_pair_count"]
                    for row, matrix in zip(graphs, matrices)), "frozen matrix format")
        require(review["quadrant_pair_count_histogram"] == {"128": 7, "256": 42, "384": 35}, "review subtype counts")
        reviewed_subtypes = review["quadrant_statistics"]
        require(len(reviewed_subtypes) == 84, "review subtype list")
        report["input_binding_complete"] = True
        report["old_exclusion_review_bound"] = True
        report["original_graph_source"] = {"path": str(EXPANDED), "sha256": INPUTS[EXPANDED],
                                            "json_field": "compatibility_graph"}

        phase = "saved_parameter_action"
        groups = expanded["variant_groups"]
        require(len(groups) == 7, "seven saved groups")
        aliases, representatives = [], []
        for group, record in enumerate(groups):
            require(record["P"] == POINT_LABELS[group] and record["singer_power"] == group
                    and record["complete"] is True and len(record["variants"]) == 64, "saved group format")
            group_aliases, group_representatives = [], []
            for prototype in range(2):
                mapping = [None] * 64
                reps = []
                for index in range(32):
                    variant = record["variants"][32 * prototype + index]
                    parameters = variant["shear_parameters"]
                    require(variant["variant_index"] == 32 * prototype + index
                            and variant["prototype_bit"] == prototype and variant["shear_index"] == index
                            and len(parameters) == 2
                            and all(type(q) is int and 0 <= q < 64 for q in parameters)
                            and parameters[0] ^ parameters[1] == 8 * POINT_LABELS[group], "saved alias pair")
                    for parameter in parameters:
                        require(mapping[parameter] is None, "alias parameters overlap")
                        mapping[parameter] = index
                    reps.append(parameters[0])
                require(all(v is not None for v in mapping) and mapping[0] == 0, "complete parameter partition")
                require(all(mapping[q ^ (1 << bit)] == mapping[q] ^ mapping[1 << bit]
                            for q in range(64) for bit in range(6)), "five-bit index quotient linearity")
                group_aliases.append(mapping)
                group_representatives.append(reps)
            require(group_aliases[0] == group_aliases[1], "common index quotient across prototypes")
            aliases.append(group_aliases)
            representatives.append(group_representatives)
            check_budget()
        old_action = algebra["group_action"]
        require(old_action["order"] == 448 and old_action["shear_order"] == 64
                and old_action["singer_order"] == 7
                and old_action["normalization_stabilizer_parameters"] == [0, 32], "old group order")
        require(old_action["M_columns"] == [6, 1, 2] and old_action["S_columns"] == [3, 4, 1], "frozen parameter columns")
        conjugation = [linear(q & 7, old_action["M_columns"])
                       | (linear(q >> 3, old_action["S_columns"]) << 3) for q in range(64)]
        require(sorted(conjugation) == list(range(64)) and conjugation[0] == 0, "parameter conjugation permutation")
        require(all(conjugation[q ^ (1 << bit)] == conjugation[q] ^ conjugation[1 << bit]
                    for q in range(64) for bit in range(6)), "parameter conjugation linearity")
        for q in range(64):
            current = q
            for _ in range(7):
                current = conjugation[current]
            require(current == q, "parameter conjugation seventh power")
        require(conjugation != list(range(64)), "parameter conjugation exact order seven")
        require(all(conjugation[8 * point] == 8 * POINT_LABELS[(i + 1) % 7]
                    for i, point in enumerate(POINT_LABELS)), "stabilizer transport")
        singer_maps = []
        for group, record in enumerate(groups):
            target = (group + 1) % 7
            action = []
            require(aliases[group][0] == old_action["variant_by_group_shear_parameter"][group]
                    and representatives[group][0] == old_action["parameter_representative_by_group_variant"][group], "old alias action regression")
            for variant in record["variants"]:
                prototype = variant["prototype_bit"]
                images = {32 * prototype + aliases[target][prototype][conjugation[q]]
                          for q in variant["shear_parameters"]}
                require(len(images) == 1, "Singer action depends on alias")
                action.append(images.pop())
            require(sorted(action) == list(range(64)), "Singer variant permutation")
            require(action[:32] == old_action["singer_variant_maps_to_next_group"][group], "old Singer action regression")
            singer_maps.append(action)
        for group in range(7):
            for value in range(64):
                current = value
                for offset in range(7):
                    current = singer_maps[(group + offset) % 7][current]
                require(current == value, "variant Singer seventh power")
        # Linearity of the quotient indices makes common H action XOR translation.
        translations = [[aliases[group][0][q] for group in range(7)] for q in range(64)]
        k0_values = translations[32]
        k0_word = word(k0_values, 5)
        require(k0_values[0] == 0 and k0_word != 0, "nonzero normalized K0 action")
        require([q for q in range(64) if translations[q][0] == 0] == [0, 32]
                and [q for q in range(64) if not any(translations[q])] == [0], "K0 and global H freeness")
        pair_index = {pair: index for index, pair in enumerate(pairs)}

        def allows(index, left_value, right_value):
            return bool(matrices[index][left_value] & (1 << right_value))

        # Check generators against every original entry, including forbidden pairs.
        for index, (left, right) in enumerate(pairs):
            target_left, target_right = (left + 1) % 7, (right + 1) % 7
            target_index = pair_index[tuple(sorted((target_left, target_right)))]
            for a in range(64):
                for b in range(64):
                    recorded = allows(index, a, b)
                    x, y = singer_maps[left][a], singer_maps[right][b]
                    if target_left > target_right:
                        x, y = y, x
                    require(recorded == allows(target_index, x, y), "Singer changes a frozen compatibility entry")
                    for bit in range(6):
                        shift = translations[1 << bit]
                        require(recorded == allows(index, a ^ shift[left], b ^ shift[right]), "H generator changes a frozen compatibility entry")
                check_budget()
        report["group_action"] = {"group_order": 448, "H_order": 64, "Singer_order": 7,
            "M_columns": old_action["M_columns"], "S_columns": old_action["S_columns"],
            "Singer_shear_conjugation": conjugation,
            "conjugation_source": "Derived only from frozen old group_action.M_columns and S_columns; old JSON has no full conjugation table",
            "singer_formula": "g sigma_q g^i C_epsilon = sigma_conjugation(q) g^(i+1) C_epsilon, with g^7=1",
            "parameter_representative_by_group_prototype_shear_index": representatives,
            "shear_index_by_group_prototype_parameter": aliases,
            "singer_variant_maps_to_next_group": singer_maps,
            "common_shear_translation_by_parameter": translations,
            "normalization_stabilizer_parameters": [0, 32],
            "nonzero_normalized_kernel_vector_35bit": k0_word,
            "K0_shear_translation_by_group": k0_values,
            "all_21_tables_invariant_under_six_H_generators_and_Singer": True,
            "original_entries_checked_per_generator": 86016,
            "witness_order": "Apply Singer power first, then H shear",
            "GL_scope": "Legal configurations only: recovery of B and N plus the bound stabilizer theorem; family intersections of GL orbits, not ambient orbit sizes"}
        report["saved_parameter_action_complete"] = True

        phase = "all_84_independent_affine_hulls"
        equations_by_subtype = {}
        for index, (left, right) in enumerate(pairs):
            for left_prototype in range(2):
                for right_prototype in range(2):
                    rows = [(row >> (32 * right_prototype)) & LOW32
                            for row in matrices[index][32 * left_prototype:32 * (left_prototype + 1)]]
                    allowed = [value for value in range(1024) if rows[value & 31] & (1 << (value >> 5))]
                    subtype_index = 4 * index + 2 * left_prototype + right_prototype
                    reviewed = reviewed_subtypes[subtype_index]
                    require(reviewed["source_graph_index"] == index and reviewed["left_group"] == left
                            and reviewed["right_group"] == right
                            and reviewed["left_prototype_bit"] == left_prototype
                            and reviewed["right_prototype_bit"] == right_prototype
                            and reviewed["complete"] is True
                            and reviewed["original_matrix_rows"] == rows
                            and reviewed["actual_pair_count"] == len(allowed), "reviewed quadrant regression")
                    count = len(allowed)
                    subtype = {"subtype_index": subtype_index, "source_graph_index": index,
                        "left_group": left, "right_group": right,
                        "left_prototype_bit": left_prototype, "right_prototype_bit": right_prototype,
                        "source_matrix_json_path": "compatibility_graph[%d].right_variant_bitmask_by_left_variant" % index,
                        "source_left_variant_offset": 32 * left_prototype,
                        "source_right_variant_offset": 32 * right_prototype,
                        "original_matrix_rows": rows, "allowed_pair_count": count,
                        "allowed_points_10bit": allowed,
                        "direction_source_rule": "Direction row j is allowed_points_10bit[j] XOR origin_10bit, RHS zero",
                        "complete": False}
                    report["subtype_hulls"].append(subtype)
                    if count not in (128, 256, 384):
                        report["offending_subtype_index"] = subtype_index
                        raise ReductionUnavailable("Unexpected support size; complete original quadrant saved")
                    origin = allowed[0]
                    directions = [(value ^ origin, 0) for value in allowed]
                    pivots, contradiction = elimination(directions, 10)
                    require(contradiction is None, "homogeneous direction contradiction")
                    _, normals, normal_free = affine_solution(pivots, 10)
                    equations = [(normal, parity(normal & origin)) for normal in normals]
                    subtype.update(origin_10bit=origin, affine_hull_dimension=len(pivots),
                        direction_echelon_rows=[{"pivot": pivot, "mask_10bit": mask,
                                                 "source_allowed_point_bitmask": provenance}
                                                for pivot, (mask, _, provenance) in sorted(pivots.items())],
                        normal_free_variable_bits=normal_free,
                        equations=[{"mask_10bit": mask, "rhs": rhs} for mask, rhs in equations])
                    require(len(normals) + len(pivots) == 10
                            and all(not parity(mask & normal) for mask, _ in directions for normal in normals),
                            "complete annihilator original-direction back substitution")
                    hull_only = []
                    hull_count = 0
                    entry_witness = None
                    for value in range(1024):
                        predicted = all(parity(mask & value) == rhs for mask, rhs in equations)
                        recorded = bool(rows[value & 31] & (1 << (value >> 5)))
                        hull_count += int(predicted)
                        if predicted and not recorded:
                            hull_only.append(value)
                        if recorded and not predicted and entry_witness is None:
                            entry_witness = {"point_10bit": value, "recorded_allowed": recorded,
                                             "affine_hull_predicted": predicted}
                    subtype.update(all_1024_original_entries_checked=True,
                                   affine_hull_point_count=hull_count, affine_hull_only_points_10bit=hull_only,
                                   original_support_implies_all_normal_equations=entry_witness is None)
                    require(entry_witness is None and hull_count == (1 << len(pivots)), "affine hull membership certificate")
                    expected_dimension = {128: 7, 256: 8, 384: 9}[count]
                    valid = len(pivots) == expected_dimension and (not hull_only if count != 384 else len(hull_only) == 128)
                    if not valid:
                        subtype["planned_hull_dimension"] = expected_dimension
                        subtype["first_hull_only_point_10bit"] = hull_only[0] if hull_only else None
                        report["offending_subtype_index"] = subtype_index
                        raise ReductionUnavailable("Declared affine-hull structure failed; original support and full rank certificate saved")
                    subtype["normal_equations_equivalent_to_original_support"] = count != 384
                    subtype["normal_equations_are_only_necessary"] = count == 384
                    subtype["complete"] = True
                    equations_by_subtype[(index, left_prototype, right_prototype)] = equations
                    check_budget()
        require(len(report["subtype_hulls"]) == 84
                and Counter(row["allowed_pair_count"] for row in report["subtype_hulls"]) == {128: 7, 256: 42, 384: 35}, "all 84 hulls")
        report.update(affine_hulls_complete=True, exact_affine_support_count=49,
                      necessary_only_affine_hull_count=35, original_subtype_entries_checked=84 * 1024)

        phase = "all_128_independent_linear_branches"
        total_candidates = 0
        oversized = []
        for prototype_word in range(128):
            bits = tuple((prototype_word >> group) & 1 for group in range(7))
            original_rows = []
            for index, (left, right) in enumerate(pairs):
                subtype_index = 4 * index + 2 * bits[left] + bits[right]
                for local_index, (mask, rhs) in enumerate(equations_by_subtype[(index, bits[left], bits[right])]):
                    lifted = ((mask & 31) << (5 * left)) | ((mask >> 5) << (5 * right))
                    original_rows.append({"mask_35bit": lifted, "rhs": rhs,
                        "source_graph_index": index, "source_subtype_index": subtype_index,
                        "left_prototype_bit": bits[left], "right_prototype_bit": bits[right],
                        "local_equation_index": local_index})
            original_rows.extend({"mask_35bit": 1 << bit, "rhs": 0,
                                  "source": "first_group_shear_index_zero", "fixed_bit": bit} for bit in range(5))
            equations = [(row["mask_35bit"], row["rhs"]) for row in original_rows]
            require(all(not parity(mask & k0_word) for mask, _ in equations), "K0 original branch homogeneous back substitution")
            pivots, contradiction = elimination(equations, 35)
            branch = {"prototype_word_7bit": prototype_word, "prototype_bits": bits,
                "variables": 35, "original_rows": original_rows, "original_row_count": len(original_rows),
                "rank": len(pivots),
                "echelon_rows": [{"pivot": pivot, "mask_35bit": mask, "rhs": rhs,
                                   "source_row_bitmask": provenance}
                                  for pivot, (mask, rhs, provenance) in sorted(pivots.items())],
                "contradiction_source_row_bitmask": contradiction,
                "consistent": contradiction is None, "linear_complete": False,
                "common_K0_kernel_original_rows_checked": True,
                "first_reject_graph_index": [], "enumeration_complete": False}
            report["prototype_branches"].append(branch)
            n01 = sum(bits[i] == 0 and bits[(i + 1) % 7] == 1 for i in range(7))
            n11 = sum(bits[i] == 1 and bits[(i + 1) % 7] == 1 for i in range(7))
            branch["cyclic_row_count_crosscheck"] = {"n01": n01, "n11": n11,
                                                     "predicted_original_row_count": 40 + n01 - n11}
            require(len(original_rows) == 40 + n01 - n11, "cyclic support-count row formula")
            if contradiction is None:
                particular, kernel, free = affine_solution(pivots, 35)
                require(all(parity(mask & particular) == rhs for mask, rhs in equations), "branch particular original rows")
                require(all(not parity(mask & vector) for mask, _ in equations for vector in kernel), "branch kernel original rows")
                require(len(kernel) == 35 - len(pivots) >= 1, "consistent branch retains nonzero K0 kernel")
                k0_coefficients = sum(((k0_word >> bit) & 1) << i for i, bit in enumerate(free))
                require(linear(k0_coefficients, kernel) == k0_word, "K0 expansion in full branch kernel")
                candidate_count = 1 << len(kernel)
                branch.update(particular_35bit=particular, nullspace_basis_35bit=kernel,
                    free_variable_bits=free, affine_dimension=len(kernel), affine_candidate_count=candidate_count,
                    K0_kernel_coefficient_word=k0_coefficients)
                total_candidates += candidate_count
                if len(kernel) > MAX_BRANCH_DIMENSION:
                    oversized.append(prototype_word)
            else:
                branch.update(affine_dimension=None, affine_candidate_count=0)
            if prototype_word == 0:
                require(contradiction is None and len(pivots) in (33, 34), "old branch rank after all 21 hulls")
                require(all(parity(mask & word(unpack(w, 6), 5)) == rhs
                            for w in frozen_legal for mask, rhs in equations), "both old legal tuples obey old branch")
            branch["linear_complete"] = True
            check_budget()
        require(len(report["prototype_branches"]) == 128
                and all(row["linear_complete"] for row in report["prototype_branches"]), "all 128 complete linear branches")
        report.update(normalized_linear_system_complete=True, prototype_branch_count=128,
            planned_total_affine_candidate_count=total_candidates, oversized_branch_indices=oversized,
            consistent_branch_count=sum(row["consistent"] for row in report["prototype_branches"]),
            branch_original_row_count_histogram=dict(Counter(row["original_row_count"] for row in report["prototype_branches"])),
            branch_affine_dimension_histogram=dict(Counter(row["affine_dimension"] for row in report["prototype_branches"] if row["consistent"])))
        if oversized or total_candidates > MAX_TOTAL_CANDIDATES:
            raise EnumerationUnavailable("All 128 branches saved; declared dimension or aggregate cap forbids enumeration")
        report["enumeration_gate_passed"] = True

        phase = "complete_gray_candidate_filter"
        legal = set()
        evaluated = 0
        for branch in report["prototype_branches"]:
            if not branch["consistent"]:
                branch["enumeration_complete"] = True
                continue
            kernel = branch["nullspace_basis_35bit"]
            shear_word = branch["particular_35bit"]
            for counter in range(branch["affine_candidate_count"]):
                if counter:
                    shear_word ^= kernel[(counter & -counter).bit_length() - 1]
                shear_values = unpack(shear_word, 5)
                require(shear_values[0] == 0, "normalized candidate")
                values = tuple((branch["prototype_bits"][group] << 5) | shear_values[group] for group in range(7))
                first_reject = 21
                for index, (left, right) in enumerate(pairs):
                    if not allows(index, values[left], values[right]):
                        first_reject = index
                        break
                branch["first_reject_graph_index"].append(first_reject)
                evaluated += 1
                if first_reject == 21:
                    tuple_word = word(values, 6)
                    require(tuple_word not in legal, "duplicate complete branch candidate")
                    legal.add(tuple_word)
                    report["compatible_normalized_tuples"].append({**tuple_record(values),
                        "prototype_word_7bit": branch["prototype_word_7bit"], "branch_counter": counter,
                        "kernel_parameter_gray": counter ^ (counter >> 1), "all_21_original_tables_checked": True})
                check_budget()
            require(len(branch["first_reject_graph_index"]) == branch["affine_candidate_count"], "complete candidate list")
            branch["accepted_candidate_count"] = branch["first_reject_graph_index"].count(21)
            branch["enumeration_complete"] = True
        require(evaluated == total_candidates and all(row["enumeration_complete"] for row in report["prototype_branches"]), "all declared candidates evaluated")
        require({w for w in legal if all(v < 32 for v in unpack(w, 6))} == frozen_legal, "old legal set is exactly original two tuples")
        report.update(tuple_enumeration_complete=True, affine_candidate_count=evaluated,
            compatible_normalized_tuple_count=len(legal), rejected_affine_tuple_count=evaluated - len(legal),
            old_two_tuple_legal_set_reproduced=True)

        phase = "complete_G_and_GL_classification"

        def rotate(values):
            result = [0] * 7
            for group, value in enumerate(values):
                result[(group + 1) % 7] = singer_maps[group][value]
            return tuple(result)

        def shear(values, parameter):
            return tuple(value ^ translations[parameter][group] for group, value in enumerate(values))

        unseen = set(legal)
        while unseen:
            representative_word = min(unseen)
            representative = unpack(representative_word, 6)
            current = representative
            members, witnesses = {}, []
            for power in range(7):
                prototype, index = current[0] >> 5, current[0] & 31
                normalizing = representatives[0][prototype][index]
                for parameter in (normalizing, normalizing ^ 32):
                    normalized = shear(current, parameter)
                    member_word = word(normalized, 6)
                    require((normalized[0] & 31) == 0 and member_word in legal
                            and all(allows(i, normalized[left], normalized[right]) for i, (left, right) in enumerate(pairs)),
                            "complete normalized group orbit left legal set")
                    witness = {"singer_power": power, "shear_parameter": parameter,
                               "image_tuple_word_42bit": member_word}
                    witnesses.append(witness)
                    members.setdefault(member_word, {**tuple_record(normalized), "transform_from_representative": witness})
                current = rotate(current)
            require(current == representative and len(members) in (2, 14), "normalized G orbit size")
            require(set(members) <= unseen, "G classes overlap")
            if len({value >> 5 for value in representative}) == 2:
                require(len(members) == 14, "mixed prototype pattern must have trivial Singer stabilizer")
            unseen.difference_update(members)
            family_size = 32 * len(members)
            intersects_old = bool(set(members) & frozen_legal)
            require(not intersects_old or set(members) == frozen_legal, "old class changed or mixed with new prototype")
            report["g_classes"].append({"class_index": len(report["g_classes"]),
                "representative": tuple_record(representative), "normalized_orbit_size": len(members),
                "family_G_orbit_size": family_size, "stabilizer_order": 448 // family_size,
                "members": [members[w] for w in sorted(members)], "all_14_normalizing_witnesses": witnesses,
                "identifies_previously_excluded_old_class": intersects_old,
                "extension_status": "Previously excluded old class identified; no exclusion proof rerun" if intersects_old else "Not evaluated"})
            check_budget()
        require(sum(row["normalized_orbit_size"] for row in report["g_classes"]) == len(legal), "complete G partition")
        require(sum(row["identifies_previously_excluded_old_class"] for row in report["g_classes"]) == 1, "unique old excluded class")
        report.update(g_classification_complete=True, gl_classification_complete=True,
            g_class_count=len(report["g_classes"]), all_compatible_tuple_count=32 * len(legal),
            class_stabilizer_histogram=dict(Counter(row["stabilizer_order"] for row in report["g_classes"])),
            outcome="COMPLETE frozen expanded-family algebraic classification; new class extension remains unevaluated")
        check_budget()
    except ReductionUnavailable as error:
        report.update(planned_structure_refuted=True,
            outcome="COMPLETE bounded relation diagnostic; declared hull structure refuted", stop_reason=str(error))
    except EnumerationUnavailable as error:
        report.update(enumeration_declined_by_declared_cap=True,
            outcome="COMPLETE linear branch diagnostic; enumeration declined by declared cap", stop_reason=str(error))
    except BudgetStop as error:
        exit_code = 2
        report.update(outcome="INCOMPLETE bounded expanded-algebra diagnostic", stop_reason=str(error),
                      g_classification_complete=False, gl_classification_complete=False)
    except BaseException as error:
        exit_code = 3
        report.update(outcome="INCOMPLETE after exception", exception=repr(error),
                      g_classification_complete=False, gl_classification_complete=False)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        if old_prof is not None:
            signal.signal(signal.SIGPROF, old_prof)
        if old_xcpu is not None:
            signal.signal(signal.SIGXCPU, old_xcpu)
        try:
            for path, expected in INPUTS.items():
                require(digest(path) == expected, "input changed during diagnostic: " + str(path))
            require(digest(SOURCE) == claim["source_sha256"], "source changed during diagnostic")
            report["input_binding_unchanged_at_end"] = True
        except BaseException as error:
            exit_code = max(exit_code, 3)
            report.update(outcome="INCOMPLETE final binding failure", final_binding_exception=repr(error),
                          g_classification_complete=False, gl_classification_complete=False)
        diagnostic_complete = exit_code == 0 and report["input_binding_complete"] and report["saved_parameter_action_complete"] and (
            report["g_classification_complete"] or report["planned_structure_refuted"]
            or (report["normalized_linear_system_complete"] and report["enumeration_declined_by_declared_cap"]))
        report.update(last_phase=phase, diagnostic_complete=diagnostic_complete, claim_sha256=digest(CLAIM),
            total_process_cpu_seconds_before_report_write=process_time(), peak_rss_bytes_before_report_write=peak_rss(),
            acceptance_rule="Require actual exit 0 AND footer complete=true AND within_budget=true; JSON phase flags alone are insufficient",
            serialization="Compact JSON to bound report overhead; each candidate has one rejection-index integer")
        with OUTPUT.open("x") as stream:
            stream.write(json.dumps(report, sort_keys=True, separators=(",", ":")) + "\n")
        result_hash = digest(OUTPUT)
        cpu_after_write_and_hash = process_time()
        rss_after_write_and_hash = peak_rss()
        within_budget = cpu_after_write_and_hash <= CPU_BUDGET and rss_after_write_and_hash <= MEMORY_STOP
        if not within_budget:
            exit_code = max(exit_code, 2)
        footer = {key: report[key] for key in ("outcome", "diagnostic_complete", "input_binding_complete",
            "input_binding_unchanged_at_end", "saved_parameter_action_complete", "affine_hulls_complete",
            "planned_structure_refuted", "normalized_linear_system_complete", "enumeration_gate_passed",
            "enumeration_declined_by_declared_cap", "tuple_enumeration_complete", "g_classification_complete",
            "gl_classification_complete")}
        footer.update({key: report[key] for key in ("affine_candidate_count", "compatible_normalized_tuple_count", "g_class_count") if key in report})
        footer.update(complete=diagnostic_complete and within_budget and exit_code == 0,
            within_budget=within_budget, exit_code=exit_code, result_sha256=result_hash,
            total_process_cpu_seconds_after_report_write_and_hash=cpu_after_write_and_hash,
            peak_rss_bytes_after_report_write_and_hash=rss_after_write_and_hash,
            measurement_scope="Total process CPU includes imports, source/input final hashes, compact report serialization/write and report hash; excludes this footer serialization and printing")
        print(json.dumps(footer, indent=2, sort_keys=True), flush=True)
    if exit_code:
        raise SystemExit(exit_code)


if __name__ == "__main__":
    main()
