"""Prepared certificate replay; Root alone may make the unique invocation.

Read saved rows and witnesses without discovering new pivots, recomputing an
affine hull, generating geometry or invoking a solver. All input is hash-bound.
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


DATA = Path(__file__).resolve().parent
WORK = DATA.parent
SOURCE = Path(__file__).resolve()
OUTPUT = DATA / "odd-cover-unselected-expanded-algebra-result-review.json"
CLAIM = DATA / "odd-cover-unselected-expanded-algebra-result-review.started.json"
MAIN_SOURCE = WORK / "odd-cover-unselected-expanded-algebra.py"
MAIN_RESULT = DATA / "odd-cover-unselected-expanded-algebra.json"
MAIN_CLAIM = DATA / "odd-cover-unselected-expanded-algebra.started.json"
MAIN_EXECUTION = DATA / "odd-cover-unselected-expanded-algebra.execution.json"
TABLES = DATA / "odd-cover-unselected-expanded-family.json"
TABLE_SOURCE = WORK / "odd-cover-unselected-expanded-family.py"
TABLE_REVIEW = DATA / "odd-cover-unselected-expanded-family-result-review.json"
TABLE_EXECUTION = DATA / "odd-cover-unselected-expanded-family-result-review.execution.json"
OLD_ALGEBRA = DATA / "odd-cover-unselected-family-algebra.json"
OLD_REVIEW = DATA / "odd-cover-unselected-family-algebra-result-review.json"
GL_THEOREM = WORK / "odd-cover-unselected-family.md"
MAIN_INPUTS = {
    TABLES: "22f69d0a3f7887768dc59eca4ae657545a5a957b4ed40f7d03d1fe91ac7646d6",
    TABLE_SOURCE: "ca1539fbac5a1228ecf7a87bf538fe85c01b3257d4ae0b73a74b9241f4fe056b",
    TABLE_REVIEW: "56a3b05ffba1aec1b5cb1dd046731a913ddc6fd044c37da83adee0cc6be4d587",
    TABLE_EXECUTION: "9a8b9310e56678f71459dc111fd3ce282edc90d7bc453089e439c18e190ede06",
    OLD_ALGEBRA: "ed9a528298697d906f98b90b7eb5e3fdda71a7342108d35e5e233afd7def85d7",
    OLD_REVIEW: "4b89e44103c699f864526dc717567e8342df78f30224f2f9b7ff532f6981aeed",
    GL_THEOREM: "80b3f27c3d78c0b0327e0ac9d1172030f35cc00b5fcfedc387e19cbb18d952c1",
}
INPUTS = {
    **MAIN_INPUTS,
    MAIN_SOURCE: "90a9f6f91e04e5c1f7fd061e60b5ce2e2d11d218f0a48f5974314342bc80d472",
    MAIN_RESULT: "13ce7d147edbcc125d97937fd61d9379152aef454b228f65b55802eb00c70db1",
    MAIN_CLAIM: "d6377c4040fa81ad5a053ab7bef5fef35258e61d39a3681e0ab3ae3aa9bf17fd",
    MAIN_EXECUTION: "43a2aba742da7dbf32cc4cd5b23357847d22569624f4a6f0097f8c3327718f0d",
}
POINTS = (4, 1, 3, 7, 6, 5, 2)
PAIRS = [(i, j) for i in range(7) for j in range(i + 1, 7)]
CPU_LIMIT = 1.0
EARLY_CPU = 0.70
RSS_LIMIT = 150_000_000


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def rss():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)


def budget():
    if process_time() >= EARLY_CPU or rss() >= RSS_LIMIT:
        raise TimeoutError("certificate replay CPU or sampled RSS threshold")


def dot(a, b):
    return (a & b).bit_count() % 2


def xor_selected(values, selection):
    require(type(selection) is int and 0 <= selection < (1 << len(values)), "selection range")
    result = 0
    for index, value in enumerate(values):
        if (selection >> index) & 1:
            result ^= value
    return result


def packed(values, width):
    return sum(value * (1 << (width * index)) for index, value in enumerate(values))


def quotient(parameter, group):
    """Canonical coset index: clear the kernel's top bit, then delete it."""
    kernel = 8 * POINTS[group]
    top = kernel.bit_length() - 1
    cleared = parameter ^ (kernel if (parameter >> top) & 1 else 0)
    return (cleared & ((1 << top) - 1)) | ((cleared >> (top + 1)) << top)


def check_echelon(original, rows, variables, mask_key, provenance_key, consistent):
    """Check an already supplied staircase and its row-span certificate.

    No pivot is chosen or generated. The last loop substitutes only the fixed
    supplied staircase into each original row to verify coefficient span.
    """
    pivots = [row["pivot"] for row in rows]
    require(pivots == sorted(set(pivots)) and all(0 <= p < variables for p in pivots), "distinct ordered pivots")
    masks = [mask for mask, _ in original]
    rights = [rhs for _, rhs in original]
    for row in rows:
        mask, rhs = row[mask_key], row.get("rhs", 0)
        require(type(mask) is int and 0 < mask < (1 << variables)
                and mask.bit_length() - 1 == row["pivot"] and rhs in (0, 1), "saved pivot form")
        provenance = row[provenance_key]
        require(xor_selected(masks, provenance) == mask
                and xor_selected(rights, provenance) == rhs, "saved pivot XOR source")
    for original_mask, original_rhs in original:
        remaining, rhs = original_mask, original_rhs
        for row in reversed(rows):
            if (remaining >> row["pivot"]) & 1:
                remaining ^= row[mask_key]
                rhs ^= row.get("rhs", 0)
        require(remaining == 0 and (not consistent or rhs == 0), "original row in saved span")
    return [bit for bit in range(variables) if bit not in pivots]


def check_kernel(original, vectors, free, variables):
    require(len(vectors) == len(free)
            and all(type(v) is int and 0 <= v < (1 << variables) for v in vectors), "kernel size and range")
    require(all(((vector >> bit) & 1) == int(i == j)
                for i, vector in enumerate(vectors) for j, bit in enumerate(free)), "kernel independent free coordinates")
    require(all(dot(mask, vector) == 0 for mask, _ in original for vector in vectors), "kernel original-row back substitution")


def check_tuple(record):
    values = record["variants_6bit"]
    require(len(values) == 7 and all(type(v) is int and 0 <= v < 64 for v in values)
            and (values[0] & 31) == 0, "normalized tuple format")
    require(record["tuple_word_42bit"] == packed(values, 6)
            and record["prototype_bits"] == [v >> 5 for v in values]
            and record["shear_indices_5bit"] == [v & 31 for v in values], "tuple redundant fields")
    return tuple(values)


def replay(report):
    artifacts, objects = {}, {}
    for path, expected in INPUTS.items():
        content = path.read_bytes()
        require(sha256(content).hexdigest() == expected, "bound input hash: " + path.name)
        artifacts[str(path)] = {"sha256": expected, "bytes": len(content)}
        if path.suffix == ".json":
            objects[path] = json.loads(content)
        budget()
    actual, claim, execution = objects[MAIN_RESULT], objects[MAIN_CLAIM], objects[MAIN_EXECUTION]
    tables, old, old_review = objects[TABLES], objects[OLD_ALGEBRA], objects[OLD_REVIEW]
    table_review, table_execution = objects[TABLE_REVIEW], objects[TABLE_EXECUTION]
    binding = {str(path): expected for path, expected in MAIN_INPUTS.items()}
    require(actual["input_sha256"] == claim["input_sha256"] == binding, "main seven input bindings")
    require(actual["source_sha256"] == claim["source_sha256"] == INPUTS[MAIN_SOURCE]
            and actual["claim_sha256"] == INPUTS[MAIN_CLAIM], "main source and claim binding")
    require(actual["maximum_attempts"] == claim["maximum_attempts"] == execution["invocations"] == 1,
            "unique actual main attempt")
    require(actual["cpu_budget_seconds"] == claim["cpu_budget_seconds"] == 2
            and actual["memory_budget_bytes"] == claim["memory_budget_bytes"] == RSS_LIMIT,
            "main resource metadata")
    require(execution["source_sha256"] == INPUTS[MAIN_SOURCE]
            and execution["claim_sha256"] == INPUTS[MAIN_CLAIM]
            and execution["result_sha256"] == INPUTS[MAIN_RESULT]
            and execution["source_mutated_after_run"] is False, "actual execution artifact bindings")
    footer = execution["stdout_json"]
    require(execution["exit_code"] == footer["exit_code"] == 0
            and footer["complete"] is True and footer["within_budget"] is True
            and footer["result_sha256"] == INPUTS[MAIN_RESULT], "actual main final acceptance")
    for key, value in footer.items():
        if key in actual:
            require(actual[key] == value, "main footer versus saved report: " + key)
    post_cpu = footer["total_process_cpu_seconds_after_report_write_and_hash"]
    post_rss = footer["peak_rss_bytes_after_report_write_and_hash"]
    require(actual["total_process_cpu_seconds_before_report_write"] <= post_cpu <= 2
            and actual["peak_rss_bytes_before_report_write"] <= post_rss <= RSS_LIMIT,
            "main postwrite resource acceptance")
    for key in ("diagnostic_complete", "input_binding_complete", "input_binding_unchanged_at_end",
                "saved_parameter_action_complete", "affine_hulls_complete", "normalized_linear_system_complete",
                "enumeration_gate_passed", "tuple_enumeration_complete", "g_classification_complete",
                "gl_classification_complete", "old_two_tuple_legal_set_reproduced", "old_exclusion_review_bound"):
        require(actual[key] is True, "main completed phase: " + key)
    for key in ("planned_structure_refuted", "enumeration_declined_by_declared_cap",
                "geometry_generation_performed", "variant_generation_performed",
                "global_nonexistence_claimed", "new_extendibility_claimed"):
        require(actual[key] is False, "main scope flag: " + key)
    require(actual["native_processes_launched"] == actual["native_solver_invocations"] == 0, "no native solver stage")
    require(table_review["verdict"] == "PASS" and table_review["audit_complete"] is True
            and table_review["all_21_full_graphs_verified"] is True
            and table_review["all_84_quadrant_statistics_complete"] is True, "frozen original geometry review")
    require(table_execution["exit_code"] == 0 and table_execution["stdout_json"]["complete"] is True
            and table_execution["stdout_json"]["within_budget"] is True
            and table_execution["result_sha256"] == table_execution["stdout_json"]["output_sha256"] == INPUTS[TABLE_REVIEW]
            and table_execution["source_sha256"] == table_review["source_sha256"]
            and table_execution["claim_sha256"] == table_review["claim_sha256"],
            "frozen geometry review actual acceptance")
    require(old_review["verdict"] == "PASS" and old_review["audit_complete"] is True
            and old_review["fixed_family_nonextendible"] is True, "bound previous exclusion review")
    for path in (TABLES, TABLE_SOURCE, OLD_ALGEBRA, OLD_REVIEW, GL_THEOREM):
        require(table_review["input_sha256"][str(path)] == INPUTS[path], "geometry review binding chain")
    for path in (OLD_ALGEBRA, GL_THEOREM):
        require(old_review["input_sha256"][str(path)] == INPUTS[path], "previous exclusion binding chain")
    old_legal = {tuple(values) for values in old_review["compatible_normalized_tuples"]}
    require(len(old_legal) == 2 and old_legal == {tuple(row["variants"]) for row in old["compatible_normalized_tuples"]},
            "old legal tuple agreement")
    report.update(input_binding_complete=True, all_bound_artifacts_verified=artifacts,
                  producer_postwrite_cpu_seconds=post_cpu, producer_postwrite_peak_rss_bytes=post_rss)

    graphs = tables["compatibility_graph"]
    require(len(graphs) == 21 and [(row["left_group"], row["right_group"]) for row in graphs] == PAIRS,
            "frozen graph ordering")
    matrices = [row["right_variant_bitmask_by_left_variant"] for row in graphs]
    require(all(len(matrix) == 64 and all(type(row) is int and 0 <= row < (1 << 64) for row in matrix)
                for matrix in matrices), "frozen matrix shape")
    groups = tables["variant_groups"]
    action = actual["group_action"]
    require(len(groups) == 7 and action["group_order"] == 448 and action["H_order"] == 64
            and action["Singer_order"] == 7, "bound group order")
    aliases, representatives = [], []
    for group in range(7):
        require(groups[group]["P"] == POINTS[group] and len(groups[group]["variants"]) == 64, "group point and variant count")
        maps, reps = [], []
        for prototype in range(2):
            mapping = [quotient(q, group) for q in range(64)]
            reps.append([])
            for index in range(32):
                variant = groups[group]["variants"][32 * prototype + index]
                parameters = [q for q in range(64) if mapping[q] == index]
                require(variant["shear_parameters"] == parameters and variant["shear_index"] == index
                        and variant["prototype_bit"] == prototype, "canonical coset formula versus saved aliases")
                reps[-1].append(parameters[0])
            maps.append(mapping)
        aliases.append(maps)
        representatives.append(reps)
    require(action["shear_index_by_group_prototype_parameter"] == aliases
            and action["parameter_representative_by_group_prototype_shear_index"] == representatives,
            "reported parameter action versus frozen canonical aliases")
    shifts = [[quotient(q, group) for group in range(7)] for q in range(64)]
    require(action["common_shear_translation_by_parameter"] == shifts
            and action["K0_shear_translation_by_group"] == shifts[32]
            and action["normalization_stabilizer_parameters"] == [0, 32], "common shear and normalization action")
    k0 = packed(shifts[32], 5)
    require(k0 != 0 and (k0 & 31) == 0
            and action["nonzero_normalized_kernel_vector_35bit"] == k0
            and [q for q in range(64) if quotient(q, 0) == 0] == [0, 32]
            and [q for q in range(64) if not any(shifts[q])] == [0], "effective H freeness and nonzero K0")
    old_action = old["group_action"]
    m_columns, s_columns = old_action["M_columns"], old_action["S_columns"]
    require(m_columns == action["M_columns"] == [6, 1, 2]
            and s_columns == action["S_columns"] == [3, 4, 1], "old parameter column binding")
    gamma = [xor_selected(m_columns, q % 8) + 8 * xor_selected(s_columns, q // 8) for q in range(64)]
    require(action["Singer_shear_conjugation"] == gamma and sorted(gamma) == list(range(64)), "parameter conjugation formula")
    for q in range(64):
        current = q
        for _ in range(7):
            current = gamma[current]
        require(current == q, "conjugation seventh power")
    for group in range(7):
        expected = [32 * prototype + quotient(gamma[representatives[group][prototype][index]], (group + 1) % 7)
                    for prototype in range(2) for index in range(32)]
        require(action["singer_variant_maps_to_next_group"][group] == expected
                and expected[:32] == old_action["singer_variant_maps_to_next_group"][group], "Singer parameter transport and old regression")
    report["saved_parameter_formula_replay_complete"] = True
    budget()

    hulls = actual["subtype_hulls"]
    require(len(hulls) == 84, "all 84 saved hulls")
    hull_summaries, hull_only_sets = [], []
    support_hist = Counter()
    for index, hull in enumerate(hulls):
        graph_index, prototype_pair = divmod(index, 4)
        left_prototype, right_prototype = divmod(prototype_pair, 2)
        left, right = PAIRS[graph_index]
        rows = [(matrices[graph_index][32 * left_prototype + a] >> (32 * right_prototype)) & ((1 << 32) - 1)
                for a in range(32)]
        allowed = [value for value in range(1024) if (rows[value % 32] >> (value // 32)) & 1]
        require(hull["subtype_index"] == index and hull["source_graph_index"] == graph_index
                and (hull["left_group"], hull["right_group"]) == (left, right)
                and (hull["left_prototype_bit"], hull["right_prototype_bit"]) == (left_prototype, right_prototype)
                and hull["source_left_variant_offset"] == 32 * left_prototype
                and hull["source_right_variant_offset"] == 32 * right_prototype
                and hull["original_matrix_rows"] == rows and hull["allowed_points_10bit"] == allowed,
                "hull origin in complete frozen matrix")
        require(hull["complete"] is True and hull["all_1024_original_entries_checked"] is True
                and hull["allowed_pair_count"] == len(allowed) and len(allowed) in (128, 256, 384), "hull completed support")
        origin = hull["origin_10bit"]
        require(origin == allowed[0], "hull origin is first allowed point")
        directions = [(value ^ origin, 0) for value in allowed]
        free = check_echelon(directions, hull["direction_echelon_rows"], 10,
                             "mask_10bit", "source_allowed_point_bitmask", True)
        equations = [(row["mask_10bit"], row["rhs"]) for row in hull["equations"]]
        normals = [mask for mask, _ in equations]
        require(hull["normal_free_variable_bits"] == free, "normal free-coordinate labels")
        check_kernel(directions, normals, free, 10)
        require(all(rhs == dot(mask, origin) for mask, rhs in equations), "affine normal right sides")
        dimension = 10 - len(normals)
        require(dimension == hull["affine_hull_dimension"] == len(hull["direction_echelon_rows"])
                == {128: 7, 256: 8, 384: 9}[len(allowed)], "certified exact hull dimension")
        extra, hull_count = [], 0
        for value in range(1024):
            predicted = all(dot(mask, value) == rhs for mask, rhs in equations)
            recorded = bool((rows[value % 32] >> (value // 32)) & 1)
            require(not recorded or predicted, "original support implies all hull equations")
            hull_count += int(predicted)
            if predicted and not recorded:
                extra.append(value)
        necessary_only = len(allowed) == 384
        require(hull_count == hull["affine_hull_point_count"] == (1 << dimension)
                and extra == hull["affine_hull_only_points_10bit"]
                and len(extra) == (128 if necessary_only else 0)
                and hull["normal_equations_are_only_necessary"] is necessary_only
                and hull["normal_equations_equivalent_to_original_support"] is (not necessary_only)
                and hull["original_support_implies_all_normal_equations"] is True, "all original entries and exact extra-point list")
        support_hist[len(allowed)] += 1
        hull_only_sets.append(set(extra))
        hull_summaries.append({"subtype_index": index, "support_size": len(allowed), "certified_dimension": dimension,
                               "extra_point_count": len(extra), "all_1024_entries_verified": True})
        budget()
    require(support_hist == {128: 7, 256: 42, 384: 35}
            and actual["exact_affine_support_count"] == 49 and actual["necessary_only_affine_hull_count"] == 35
            and actual["original_subtype_entries_checked"] == 86016, "complete hull count agreement")
    report.update(affine_hull_certificate_replay_complete=True, original_subtype_entries_verified=86016,
                  necessary_hulls_verified=35, exact_affine_supports_verified=49,
                  total_hull_only_points_verified=35 * 128, subtype_replay=hull_summaries)

    branches = actual["prototype_branches"]
    require(len(branches) == actual["prototype_branch_count"] == 128, "all 128 branches")
    dimensions, row_counts = Counter(), Counter()
    total_candidates = 0
    branch_summaries = []
    for prototype_word, branch in enumerate(branches):
        bits = [(prototype_word >> group) & 1 for group in range(7)]
        require(branch["prototype_word_7bit"] == prototype_word and branch["prototype_bits"] == bits
                and branch["variables"] == 35 and branch["linear_complete"] is True, "branch identity and completeness")
        original_records = []
        for graph_index, (left, right) in enumerate(PAIRS):
            subtype_index = 4 * graph_index + 2 * bits[left] + bits[right]
            for local_index, equation in enumerate(hulls[subtype_index]["equations"]):
                local_mask = equation["mask_10bit"]
                lifted = sum(((local_mask >> bit) & 1) << (5 * left + bit) for bit in range(5))
                lifted += sum(((local_mask >> (5 + bit)) & 1) << (5 * right + bit) for bit in range(5))
                original_records.append({"mask_35bit": lifted, "rhs": equation["rhs"],
                    "source_graph_index": graph_index, "source_subtype_index": subtype_index,
                    "left_prototype_bit": bits[left], "right_prototype_bit": bits[right],
                    "local_equation_index": local_index})
        original_records.extend({"mask_35bit": 1 << bit, "rhs": 0,
                                 "source": "first_group_shear_index_zero", "fixed_bit": bit} for bit in range(5))
        require(branch["original_rows"] == original_records and branch["original_row_count"] == len(original_records),
                "complete original row source reconstruction")
        original = [(row["mask_35bit"], row["rhs"]) for row in original_records]
        n01 = sum(bits[i] == 0 and bits[(i + 1) % 7] == 1 for i in range(7))
        n11 = sum(bits[i] == 1 and bits[(i + 1) % 7] == 1 for i in range(7))
        require(branch["cyclic_row_count_crosscheck"] == {"n01": n01, "n11": n11,
                    "predicted_original_row_count": 40 + n01 - n11}
                and len(original) == 40 + n01 - n11, "directed cyclic row count")
        require(all(dot(mask, k0) == 0 for mask, _ in original)
                and branch["common_K0_kernel_original_rows_checked"] is True, "common K0 original rows")
        consistent = branch["consistent"]
        require(type(consistent) is bool, "branch consistency flag type")
        free = check_echelon(original, branch["echelon_rows"], 35, "mask_35bit", "source_row_bitmask", consistent)
        require(branch["rank"] == len(branch["echelon_rows"]) <= 34, "branch exact coefficient rank")
        contradiction = branch["contradiction_source_row_bitmask"]
        if consistent:
            require(contradiction is None and branch["free_variable_bits"] == free, "consistent free-coordinate metadata")
            kernel, particular = branch["nullspace_basis_35bit"], branch["particular_35bit"]
            require(type(particular) is int and 0 <= particular < (1 << 35)
                    and all(dot(mask, particular) == rhs for mask, rhs in original), "particular original-row replay")
            check_kernel(original, kernel, free, 35)
            dimension = len(kernel)
            require(1 <= dimension <= 14 and branch["affine_dimension"] == dimension
                    and branch["affine_candidate_count"] == (1 << dimension)
                    and xor_selected(kernel, branch["K0_kernel_coefficient_word"]) == k0, "complete branch kernel and candidate count")
            dimensions[dimension] += 1
            total_candidates += 1 << dimension
        else:
            require(type(contradiction) is int and contradiction > 0
                    and xor_selected([mask for mask, _ in original], contradiction) == 0
                    and xor_selected([rhs for _, rhs in original], contradiction) == 1,
                    "inconsistent branch explicit zero-equals-one source")
            require(branch["affine_dimension"] is None and branch["affine_candidate_count"] == 0
                    and branch["first_reject_graph_index"] == [], "inconsistent branch has no candidate")
        row_counts[len(original)] += 1
        branch_summaries.append({"prototype_word": prototype_word, "source_rows_verified": len(original),
                                 "rank": branch["rank"], "consistent": consistent,
                                 "dimension": branch["affine_dimension"]})
        budget()
    require(dimensions == {1: 22, 2: 7, 5: 1} and sum(dimensions.values()) == actual["consistent_branch_count"] == 30
            and actual["branch_affine_dimension_histogram"] == {str(k): v for k, v in dimensions.items()}, "all consistent-branch dimensions")
    require(actual["branch_original_row_count_histogram"] == {str(k): v for k, v in row_counts.items()}
            and total_candidates == actual["planned_total_affine_candidate_count"] == actual["affine_candidate_count"] == 104
            and total_candidates <= actual["maximum_total_affine_candidates"] == 65536
            and actual["maximum_consistent_branch_dimension"] == 14 and actual["oversized_branch_indices"] == [],
            "complete linear evidence and original global enumeration gate")
    report.update(all_128_branch_certificates_verified=True, branch_replay=branch_summaries,
                  consistent_branch_count=30, inconsistent_branch_count=98,
                  consistent_dimension_histogram={str(k): v for k, v in dimensions.items()},
                  planned_candidate_count_verified=total_candidates)

    accepted, candidate_replay = {}, []
    for branch in branches:
        require(branch["enumeration_complete"] is True, "saved branch enumeration complete")
        if not branch["consistent"]:
            continue
        entries = branch["first_reject_graph_index"]
        require(len(entries) == branch["affine_candidate_count"], "complete direct Gray counter list")
        accepted_count = 0
        for counter, recorded_reject in enumerate(entries):
            gray = counter ^ (counter >> 1)
            shear_word = branch["particular_35bit"] ^ xor_selected(branch["nullspace_basis_35bit"], gray)
            shear_indices = [(shear_word >> (5 * group)) & 31 for group in range(7)]
            values = tuple(32 * bit + shear for bit, shear in zip(branch["prototype_bits"], shear_indices))
            require(shear_indices[0] == 0
                    and all(dot(row["mask_35bit"], shear_word) == row["rhs"] for row in branch["original_rows"]),
                    "direct Gray reconstruction satisfies all branch rows")
            passes = [bool((matrices[i][values[left]] >> values[right]) & 1) for i, (left, right) in enumerate(PAIRS)]
            first_reject = next((i for i, passed in enumerate(passes) if not passed), 21)
            require(type(recorded_reject) is int and recorded_reject == first_reject, "all raw tables and exact first rejection index")
            summary = {"prototype_word": branch["prototype_word_7bit"], "counter": counter,
                       "gray_parameter": gray, "tuple_word_42bit": packed(values, 6), "first_reject_graph_index": first_reject}
            if first_reject < 21:
                left, right = PAIRS[first_reject]
                subtype_index = 4 * first_reject + 2 * branch["prototype_bits"][left] + branch["prototype_bits"][right]
                point = shear_indices[left] + 32 * shear_indices[right]
                require(hulls[subtype_index]["allowed_pair_count"] == 384 and point in hull_only_sets[subtype_index],
                        "first rejection is an explicitly saved necessary-hull extra point")
                summary.update(rejected_subtype_index=subtype_index, rejected_extra_point_10bit=point)
            else:
                require(values not in accepted, "no duplicate accepted direct Gray tuple")
                accepted[values] = (branch["prototype_word_7bit"], counter, gray)
                accepted_count += 1
            candidate_replay.append(summary)
        require(branch["accepted_candidate_count"] == accepted_count, "branch accepted count")
        budget()
    reported_legal = actual["compatible_normalized_tuples"]
    require(len(candidate_replay) == 104 and len(accepted) == len(reported_legal) == actual["compatible_normalized_tuple_count"] == 6,
            "complete direct candidate and legal tuple counts")
    reported_set = set()
    for row in reported_legal:
        values = check_tuple(row)
        require(values in accepted and values not in reported_set
                and (row["prototype_word_7bit"], row["branch_counter"], row["kernel_parameter_gray"]) == accepted[values]
                and row["all_21_original_tables_checked"] is True, "reported accepted tuple matches its unique direct counter")
        reported_set.add(values)
    require(reported_set == set(accepted) and {v for v in accepted if all(x < 32 for x in v)} == old_legal
            and {entry[0] for entry in accepted.values()} == {0, 127}
            and actual["rejected_affine_tuple_count"] == 98, "legal set, old regression and prototype support")
    report.update(direct_gray_candidates_verified=104, raw_table_checks_for_candidates=104 * 21,
                  rejected_candidates_verified=98, all_rejections_match_necessary_hull_extra_points=True,
                  candidate_replay=candidate_replay, compatible_normalized_tuples=[list(v) for v in sorted(accepted)],
                  compatible_normalized_tuple_count=6, legal_prototype_words=[0, 127], mixed_prototype_legal_count=0)

    def transport(values, power, shear_parameter):
        result = [None] * 7
        for group, value in enumerate(values):
            prototype, index = divmod(value, 32)
            parameter = representatives[group][prototype][index]
            for _ in range(power):
                parameter = gamma[parameter]
            target = (group + power) % 7
            result[target] = 32 * prototype + quotient(parameter ^ shear_parameter, target)
        return tuple(result)

    classes, covered, witness_replay = actual["g_classes"], set(), []
    require(len(classes) == actual["g_class_count"] == 3, "three recorded classes")
    class_summaries = []
    for class_index, cls in enumerate(classes):
        representative = check_tuple(cls["representative"])
        require(cls["class_index"] == class_index and representative in accepted, "class representative")
        expected_witnesses, generated = [], set()
        for power in range(7):
            rotated = transport(representative, power, 0)
            prototype, index = divmod(rotated[0], 32)
            normalizing = representatives[0][prototype][index]
            for parameter in (normalizing, normalizing ^ 32):
                image = transport(representative, power, parameter)
                require((image[0] & 31) == 0 and image in accepted
                        and all((matrices[i][image[left]] >> image[right]) & 1 for i, (left, right) in enumerate(PAIRS)),
                        "independent normalized group image and raw-table membership")
                witness = {"singer_power": power, "shear_parameter": parameter,
                           "image_tuple_word_42bit": packed(image, 6)}
                expected_witnesses.append(witness)
                witness_replay.append({"class_index": class_index, **witness})
                generated.add(image)
        require(cls["all_14_normalizing_witnesses"] == expected_witnesses
                and len(generated) == cls["normalized_orbit_size"] == 2, "all fourteen original group witnesses")
        members = set()
        for member in cls["members"]:
            values = check_tuple(member)
            require(values not in members and member["transform_from_representative"] in expected_witnesses
                    and member["transform_from_representative"]["image_tuple_word_42bit"] == packed(values, 6),
                    "class member and its exact transformation witness")
            members.add(values)
        require(members == generated and members.isdisjoint(covered)
                and packed(representative, 6) == min(packed(v, 6) for v in members), "complete disjoint class member set")
        covered.update(members)
        old_class = bool(members & old_legal)
        require(cls["identifies_previously_excluded_old_class"] is old_class
                and (not old_class or members == old_legal), "exact old class identification")
        require(cls["extension_status"] == ("Previously excluded old class identified; no exclusion proof rerun"
                    if old_class else "Not evaluated"), "new classes do not inherit old exclusion")
        require(cls["family_G_orbit_size"] == 32 * len(members) == 64
                and cls["stabilizer_order"] == 448 // cls["family_G_orbit_size"] == 7, "family orbit and stabilizer count")
        class_summaries.append({"class_index": class_index, "representative": list(representative),
                                "normalized_members": [list(v) for v in sorted(members)],
                                "family_orbit_size": 64, "stabilizer_order": 7,
                                "previously_excluded_old_class": old_class, "extension_status": cls["extension_status"]})
        budget()
    require(covered == set(accepted) and len(witness_replay) == 42
            and sum(row["previously_excluded_old_class"] for row in class_summaries) == 1
            and actual["all_compatible_tuple_count"] == 32 * len(accepted) == 192
            and actual["class_stabilizer_histogram"] == {"7": 3}, "complete family classification and bound scope")
    report.update(verdict="PASS", audit_complete=True, all_42_normalizing_witnesses_verified=True,
                  normalizing_witness_replay=witness_replay, class_replay=class_summaries,
                  family_GL_class_count=3, all_compatible_tuple_count=192, previously_excluded_class_count=1,
                  new_class_count=2, new_class_extension_evaluated=False, global_nonexistence_claimed=False,
                  new_elimination_performed=False, affine_hull_recomputed=False, geometry_generated=False,
                  full_602112_parameter_table_replay_performed=False,
                  full_unnormalized_tuple_enumeration_performed=False, native_processes_launched=0,
                  certificate_method="Verify supplied staircase sources and span, complete kernels, direct Gray sums, and frozen parameter formulas; discover no new pivots")


def main():
    require(not OUTPUT.exists() and not CLAIM.exists(), "preserve the unique independent replay")
    metadata = {"created_utc": datetime.now(timezone.utc).isoformat(), "source_sha256": digest(SOURCE),
                "maximum_attempts": 1, "cpu_budget_seconds": CPU_LIMIT, "early_total_process_cpu_stop_seconds": EARLY_CPU,
                "memory_budget_bytes": RSS_LIMIT, "input_sha256": {str(path): expected for path, expected in INPUTS.items()}}
    with CLAIM.open("x") as stream:
        stream.write(json.dumps(metadata, indent=2, sort_keys=True) + "\n")
    report = {**metadata, "verdict": "INCOMPLETE", "audit_complete": False,
              "scope": "Independent replay of the hash-bound completed expanded-algebra result only"}
    exit_code = 0
    previous_prof = previous_xcpu = None

    def stop(*_):
        raise TimeoutError("certificate replay CPU signal")

    try:
        resource.setrlimit(resource.RLIMIT_CPU, (1, 2))
        previous_prof = signal.signal(signal.SIGPROF, stop)
        previous_xcpu = signal.signal(signal.SIGXCPU, stop)
        signal.setitimer(signal.ITIMER_PROF, max(0.001, EARLY_CPU - process_time()))
        replay(report)
        budget()
    except BaseException as error:
        exit_code = 2
        report.update(verdict="INCOMPLETE", audit_complete=False, error=repr(error))
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        if previous_prof is not None:
            signal.signal(signal.SIGPROF, previous_prof)
        if previous_xcpu is not None:
            signal.signal(signal.SIGXCPU, previous_xcpu)
        try:
            require(digest(SOURCE) == metadata["source_sha256"], "checker source changed")
            for path, expected in INPUTS.items():
                require(digest(path) == expected, "input changed during replay: " + path.name)
            report["input_binding_unchanged_at_end"] = True
        except BaseException as error:
            exit_code = 2
            report.update(verdict="INCOMPLETE", audit_complete=False, final_binding_error=repr(error))
        report.update(claim_sha256=digest(CLAIM), total_process_cpu_seconds_before_report_write=process_time(),
                      peak_rss_bytes_before_report_write=rss(),
                      acceptance_rule="Require actual exit zero AND stdout complete=true AND within_budget=true; report alone is insufficient")
        with OUTPUT.open("x") as stream:
            stream.write(json.dumps(report, indent=2, sort_keys=True) + "\n")
        output_hash = digest(OUTPUT)
        post_cpu, post_rss = process_time(), rss()
        within = post_cpu <= CPU_LIMIT and post_rss <= RSS_LIMIT
        if not within:
            exit_code = 2
        footer = {"output": str(OUTPUT), "output_sha256": output_hash, "verdict": report["verdict"],
                  "audit_complete": report["audit_complete"], "postwrite_process_cpu_seconds": post_cpu,
                  "postwrite_peak_rss_bytes": post_rss, "within_budget": within,
                  "complete": report["audit_complete"] and within and exit_code == 0, "exit_code": exit_code,
                  "resource_boundary": "Total process CPU includes imports, input/source final hashes, report serialization/write and final report hash; excludes this footer serialization and printing"}
        for key in ("original_subtype_entries_verified", "all_128_branch_certificates_verified",
                    "direct_gray_candidates_verified", "compatible_normalized_tuple_count",
                    "family_GL_class_count", "all_compatible_tuple_count"):
            if key in report:
                footer[key] = report[key]
        print(json.dumps(footer, indent=2, sort_keys=True), flush=True)
    if exit_code:
        raise SystemExit(exit_code)


if __name__ == "__main__":
    main()
