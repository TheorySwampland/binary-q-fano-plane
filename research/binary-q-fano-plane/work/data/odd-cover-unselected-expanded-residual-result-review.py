"""One independent replay of two frozen original-geometry residual models.

PREPARE ONLY until explicitly invoked with --check.  This checker reads the
saved candidate records; it never rebuilds a 15-by-512 candidate catalogue or
an ambient line catalogue.  It recovers each stored block's lines from its
21 point pairs, without the producer's seven-index Fano-line table.
"""

from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from math import isfinite
from pathlib import Path
import resource
import signal
import sys
from time import monotonic, process_time


DATA = Path(__file__).resolve().parent
WORK = DATA.parent
CHECKER = Path(__file__).resolve()
PREFIX = "odd-cover-unselected-expanded-residual"
PRODUCER = WORK / (PREFIX + ".py")
PRODUCER_CLAIM = DATA / (PREFIX + ".started.json")
BATCH = DATA / (PREFIX + ".json")
EXECUTION = DATA / (PREFIX + ".execution.json")
MODELS = {index: DATA / (PREFIX + ".class" + str(index) + ".geometry.json") for index in (1, 2)}
CLAIM = DATA / (PREFIX + "-result-review.started.json")
OUTPUT = DATA / (PREFIX + "-result-review.json")
ALGEBRA = DATA / "odd-cover-unselected-expanded-algebra.json"
ALGEBRA_EXECUTION = DATA / "odd-cover-unselected-expanded-algebra.execution.json"
ALGEBRA_SOURCE = WORK / "odd-cover-unselected-expanded-algebra.py"
ALGEBRA_CLAIM = DATA / "odd-cover-unselected-expanded-algebra.started.json"
ALGEBRA_REVIEW = DATA / "odd-cover-unselected-expanded-algebra-result-review.json"
ALGEBRA_REVIEW_EXECUTION = DATA / "odd-cover-unselected-expanded-algebra-result-review.execution.json"
ALGEBRA_REVIEW_SOURCE = DATA / "odd-cover-unselected-expanded-algebra-result-review.py"
ALGEBRA_REVIEW_CLAIM = DATA / "odd-cover-unselected-expanded-algebra-result-review.started.json"
FAMILY = DATA / "odd-cover-unselected-expanded-family.json"
FAMILY_SOURCE = WORK / "odd-cover-unselected-expanded-family.py"
PREREQUISITES = {
    ALGEBRA: "13ce7d147edbcc125d97937fd61d9379152aef454b228f65b55802eb00c70db1",
    ALGEBRA_EXECUTION: "43a2aba742da7dbf32cc4cd5b23357847d22569624f4a6f0097f8c3327718f0d",
    ALGEBRA_SOURCE: "90a9f6f91e04e5c1f7fd061e60b5ce2e2d11d218f0a48f5974314342bc80d472",
    ALGEBRA_CLAIM: "d6377c4040fa81ad5a053ab7bef5fef35258e61d39a3681e0ab3ae3aa9bf17fd",
    ALGEBRA_REVIEW: "40ff6ac026a68734bef70eda7b8e4d4fac58001774ada4460bee2a43a5664194",
    ALGEBRA_REVIEW_EXECUTION: "112dd54941b6d7c492ef2dca6756f56b171021a6739aaecb708538f4a64c926a",
    ALGEBRA_REVIEW_SOURCE: "fba9be5b31192437c16c5231f2c8df828a70c9c009f53dfb65f5df31f316d4d1",
    ALGEBRA_REVIEW_CLAIM: "a5894847bcb7344e8c0aebdd256ca7cfd53fe3ac7317c7d2eb5d81b3c32b50ce",
    FAMILY: "22f69d0a3f7887768dc59eca4ae657545a5a957b4ed40f7d03d1fe91ac7646d6",
    FAMILY_SOURCE: "ca1539fbac5a1228ecf7a87bf538fe85c01b3257d4ae0b73a74b9241f4fe056b",
}
FROZEN = {
    **PREREQUISITES,
    PRODUCER: "1d269e3a53cc0371c4532eca632bfac6ada5bf535bed25cd8e6c7942cdc66b95",
    PRODUCER_CLAIM: "0ccc688f7a3096a0ca2b40c2b42dbb18ef30cb6db63a1c5bfd56cc32ba2b15da",
    BATCH: "1c9dcfed2c9f93746bbc3c25067460eec745fca888cf7e5c60950e62ed6f11b3",
    EXECUTION: "bd73668c8fe26ce0e169e8f357b5e49dbb1703308dd814f0278b74cd9330c6e8",
    MODELS[1]: "4ae9016b40805e9d5d5d1cb28d233c47ef4eb9bc654662bca6ec50a3da34dcf7",
    MODELS[2]: "5fb85eb79b66d472a14203229505214b048b0068f67d7006fa800b3a8acd30de",
}
REPRESENTATIVES = {1: [32, 39, 34, 38, 36, 37, 35],
                   2: [32, 59, 44, 57, 37, 55, 46]}
EXPECTED = {1: (1821, 5859, 12747), 2: (1828, 5852, 12796)}
CLASS2_FARKAS_ROWS = ((61, 1, (277, 285, 312, 689, 721, 1271, 1348)),
                      (82, -1, (285,)), (84, -1, (312,)))
POINT_LABELS = [4, 1, 3, 7, 6, 5, 2]
CPU_BUDGET = 1.0
CPU_GUARD = 0.68
RSS_BUDGET = 150_000_000
RSS_GUARD = 130_000_000


class BudgetStop(Exception):
    pass


def require(condition, message):
    if not condition:
        raise ValueError(message)


def exact_integer(value, expected, message):
    require(type(value) is int and value == expected, message)


def bounded(value, upper, message):
    require(type(value) in (int, float) and isfinite(value) and 0 <= value < upper, message)
    return value


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def peak_rss():
    return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
               * (1 if sys.platform == "darwin" else 1024))


def guard():
    if process_time() >= CPU_GUARD:
        raise BudgetStop("Shared total-process CPU guard reached")
    if peak_rss() >= RSS_GUARD:
        raise BudgetStop("Shared process RSS guard reached")


def load(path):
    require(path.stat().st_size < 10_000_000, "Input size guard: " + path.name)
    result = json.loads(path.read_text())
    require(type(result) is dict, "JSON object: " + path.name)
    return result


def save_new(path, document):
    payload = json.dumps(document, sort_keys=True, separators=(",", ":"), allow_nan=False)
    with path.open("x") as stream:
        stream.write(payload)
        stream.write("\n")
    return digest(path)


def verify_frozen():
    for path, expected in FROZEN.items():
        require(path.stat().st_size < 10_000_000 and digest(path) == expected,
                "Frozen input binding: " + path.name)
    guard()


def nonzero_span(basis, bound=128):
    require(type(basis) is list and len(basis) == 3
            and all(type(value) is int and 0 < value < bound for value in basis), "Stored basis format")
    span = {0}
    for value in basis:
        span |= {point ^ value for point in span}
    require(len(span) == 8, "Stored basis has rank three")
    return tuple(sorted(span - {0}))


def lines_from_pairs(points):
    # The seven lines are recovered from all 21 pairs of stored block points.
    result = {tuple(sorted((left, right, left ^ right)))
              for left, right in combinations(points, 2)}
    require(len(result) == 7, "Seven geometric lines recovered from 21 point pairs")
    return result


def saved_line(value):
    require(type(value) is list and len(value) == 3
            and all(type(point) is int and 8 <= point < 128 for point in value), "Saved B-disjoint line format")
    a, b, c = value
    require(a < b < c and a ^ b == c, "Saved B-disjoint line geometry")
    return (a, b, c)


def integer_list(value, count, upper, message):
    require(type(value) is list and len(value) == count
            and all(type(item) is int and 1 <= item <= upper for item in value), message)


def completed_execution(execution, source, claim, result, cpu_limit, cpu_key, rss_key, hash_key):
    require(execution["source_sha256"] == FROZEN[source]
            and execution["claim_sha256"] == FROZEN[claim]
            and execution["result_sha256"] == FROZEN[result], "Saved execution hash chain")
    exact_integer(execution["exit_code"], 0, "Actual complete execution exit code")
    exact_integer(execution["invocations"], 1, "Exactly one recorded execution")
    require(execution["source_mutated_after_run"] is False, "Executed source was not mutated")
    footer = execution["stdout_json"]
    require(type(footer) is dict and footer["complete"] is True and footer["within_budget"] is True,
            "Completed postwrite footer within budget")
    exact_integer(footer["exit_code"], 0, "Recorded footer exit code")
    require(footer[hash_key] == FROZEN[result], "Postwrite footer result hash")
    bounded(footer[cpu_key], cpu_limit, "Recorded postwrite process CPU")
    bounded(footer[rss_key], RSS_BUDGET, "Recorded postwrite process RSS")
    return footer


def certified_seed_sources():
    """Bind the two saved representatives; retain only their small seed data."""
    algebra = load(ALGEBRA)
    review = load(ALGEBRA_REVIEW)
    family = load(FAMILY)
    algebra_footer = completed_execution(
        load(ALGEBRA_EXECUTION), ALGEBRA_SOURCE, ALGEBRA_CLAIM, ALGEBRA, 2,
        "total_process_cpu_seconds_after_report_write_and_hash", "peak_rss_bytes_after_report_write_and_hash",
        "result_sha256")
    review_footer = completed_execution(
        load(ALGEBRA_REVIEW_EXECUTION), ALGEBRA_REVIEW_SOURCE, ALGEBRA_REVIEW_CLAIM, ALGEBRA_REVIEW, 1,
        "postwrite_process_cpu_seconds", "postwrite_peak_rss_bytes", "output_sha256")
    require(algebra["source_sha256"] == FROZEN[ALGEBRA_SOURCE]
            and algebra["claim_sha256"] == FROZEN[ALGEBRA_CLAIM]
            and algebra["diagnostic_complete"] is True and algebra["gl_classification_complete"] is True
            and algebra["g_classification_complete"] is True and algebra["tuple_enumeration_complete"] is True,
            "Completed frozen algebra classification")
    exact_integer(algebra["g_class_count"], 3, "Three producer classes")
    require(algebra_footer["gl_classification_complete"] is True, "Algebra footer classification flag")
    require(review["source_sha256"] == FROZEN[ALGEBRA_REVIEW_SOURCE]
            and review["claim_sha256"] == FROZEN[ALGEBRA_REVIEW_CLAIM]
            and review["verdict"] == review_footer["verdict"] == "PASS"
            and review["audit_complete"] is True and review_footer["audit_complete"] is True
            and review["input_binding_complete"] is True and review["input_binding_unchanged_at_end"] is True,
            "Independent classification certificate acceptance")
    exact_integer(review["family_GL_class_count"], 3, "Three independently reviewed classes")
    exact_integer(review["new_class_count"], 2, "Two new reviewed classes")
    require(review["new_class_extension_evaluated"] is False, "No inherited new-class extension conclusion")
    for path in (ALGEBRA, ALGEBRA_EXECUTION, ALGEBRA_SOURCE, ALGEBRA_CLAIM, FAMILY, FAMILY_SOURCE):
        require(review["input_sha256"][str(path)] == FROZEN[path]
                and review["all_bound_artifacts_verified"][str(path)]["sha256"] == FROZEN[path],
                "Reviewed prerequisite binding: " + path.name)
    require(algebra["input_sha256"][str(FAMILY)] == FROZEN[FAMILY]
            and algebra["input_sha256"][str(FAMILY_SOURCE)] == FROZEN[FAMILY_SOURCE]
            and family["source_sha256"] == FROZEN[FAMILY_SOURCE]
            and family["variant_enumeration_complete"] is True
            and family["prototype_validation_complete"] is True
            and family["compatibility_graph_complete"] is True, "Certified saved variant geometry")
    groups = family["variant_groups"]
    require(type(groups) is list and len(groups) == 7
            and [entry["P"] for entry in groups] == POINT_LABELS
            and [entry["singer_power"] for entry in groups] == list(range(7)), "Saved point-group identities")
    neighbors = family["fixed_neighbor_bases"]
    require(type(neighbors) is list and len(neighbors) == 21, "Saved 21-neighbor source")
    seeds = {}
    for class_index, representative in REPRESENTATIVES.items():
        producer_class = algebra["g_classes"][class_index]
        reviewed_class = review["class_replay"][class_index]
        exact_integer(producer_class["class_index"], class_index, "Producer class identity")
        exact_integer(reviewed_class["class_index"], class_index, "Reviewed class identity")
        require(producer_class["representative"]["variants_6bit"] == representative
                and reviewed_class["representative"] == representative
                and producer_class["identifies_previously_excluded_old_class"] is False
                and reviewed_class["previously_excluded_old_class"] is False
                and producer_class["extension_status"] == reviewed_class["extension_status"] == "Not evaluated",
                "Exact authorized new-class representative")
        bases = [list(basis) for basis in neighbors]
        origins = [{"component": "fixed_neighbor_bases", "component_index_zero_based": index}
                   for index in range(21)]
        for group_index, variant_id in enumerate(representative):
            group = groups[group_index]
            records = group["variants"]
            require(group["complete"] is True and type(records) is list and len(records) == 64,
                    "Complete saved variant group")
            by_id = {record["variant_index"]: record for record in records}
            require(set(by_id) == set(range(64)), "Full saved variant identity set")
            record = by_id[variant_id]
            exact_integer(record["prototype_bit"], 1, "Selected prototype bit")
            exact_integer(record["shear_index"], variant_id - 32, "Selected saved shear index")
            require(len(record["block_bases"]) == 14, "Fourteen saved blocks in selected variant")
            for local_index, basis in enumerate(record["block_bases"]):
                bases.append(list(basis))
                origins.append({"component": "variant_groups", "group_index_zero_based": group_index,
                                "group_point": POINT_LABELS[group_index], "variant_index_6bit": variant_id,
                                "local_block_index_zero_based": local_index})
        require(len(bases) == len(origins) == 119, "Exact saved seed source size")
        seeds[class_index] = (bases, origins)
    guard()
    return seeds


def verify_preparation_execution():
    claim = load(PRODUCER_CLAIM)
    batch = load(BATCH)
    footer = completed_execution(
        load(EXECUTION), PRODUCER, PRODUCER_CLAIM, BATCH, CPU_BUDGET,
        "total_process_cpu_seconds_after_report_write_and_hash", "peak_rss_bytes_after_report_write_and_hash",
        "result_sha256")
    prerequisite_hashes = {str(path): value for path, value in PREREQUISITES.items()}
    for record in (claim, batch):
        require(record["source_sha256"] == FROZEN[PRODUCER]
                and record["input_sha256"] == prerequisite_hashes, "Residual producer's ten prerequisite bindings")
        require(record["budget_shared_by_both_classes"] is True and record["sequential_independent_catalogs"] is True,
                "Shared two-class preparation protocol")
        for field, expected in (("maximum_attempts", 1), ("cpu_budget_seconds", CPU_BUDGET),
                                ("early_total_process_cpu_stop_seconds", CPU_GUARD),
                                ("memory_budget_bytes", RSS_BUDGET), ("early_rss_stop_bytes", RSS_GUARD)):
            require(type(record[field]) in (int, float) and isfinite(record[field]) and record[field] == expected,
                    "Frozen producer budget or attempt field: " + field)
        exact_integer(record["native_solver_invocations"], 0, "No residual producer solver call")
        exact_integer(record["native_processes_launched"], 0, "No residual producer child process")
        require(record["symmetry_restriction_applied"] is False and record["cnf_generated"] is False
                and record["new_class_infeasibility_certified"] is False
                and record["global_nonexistence_claimed"] is False, "Producer conclusion scope")
    require(claim["complete"] is False and claim["input_binding_complete"] is False,
            "Initially incomplete producer claim")
    require(batch["complete"] is True and batch["input_binding_complete"] is True
            and batch["input_binding_unchanged_at_end"] is True and batch["phase"] == "complete"
            and batch["claim_sha256"] == FROZEN[PRODUCER_CLAIM], "Completed bound two-model preparation")
    exact_integer(batch["independently_generated_raw_candidate_count"], 15360, "Two independent saved catalogues")
    require(footer["class_complete"] == {"1": True, "2": True} and footer["outcome"] == batch["outcome"],
            "Producer footer matches both completed models")
    cpu_before = bounded(batch["total_process_cpu_seconds_before_report_write"], CPU_BUDGET, "Producer prewrite CPU")
    rss_before = bounded(batch["peak_rss_bytes_before_report_write"], RSS_BUDGET, "Producer prewrite RSS")
    require(footer["total_process_cpu_seconds_after_report_write_and_hash"] >= cpu_before
            and footer["peak_rss_bytes_after_report_write_and_hash"] >= rss_before,
            "Producer postwrite resource counters do not decrease")
    require(len(claim["classes"]) == len(batch["classes"]) == 2, "Exactly two producer class records")
    previous_cpu, previous_rss = 0, 0
    for class_index, initial, final in zip((1, 2), claim["classes"], batch["classes"]):
        for record in (initial, final):
            exact_integer(record["class_index"], class_index, "Producer class ordering")
            require(record["representative_variants_6bit"] == REPRESENTATIVES[class_index]
                    and record["geometry_path"] == str(MODELS[class_index]), "Producer class identity and path")
        require(initial["complete"] is False and initial["phase"] == "not_started", "Initial class claim")
        require(final["complete"] is True and final["geometry_sha256"] == FROZEN[MODELS[class_index]]
                and final["seed_geometry_verified"] is True and final["raw_candidate_enumeration_complete"] is True
                and final["original_incidence_complete"] is True, "Completed class geometry binding")
        exact_integer(final["raw_candidate_count"], 7680, "Producer class raw count")
        exact_integer(final["residual_row_count"], 1848, "Producer class row count")
        exact_integer(final["variable_count"], EXPECTED[class_index][0], "Producer class variable count")
        exact_integer(final["zero_row_count"], 0, "Frozen producer class has no zero row")
        require(final["zero_row_obstruction_candidate_available"] is False, "No saved zero-row obstruction")
        cpu = bounded(final["process_cpu_seconds_after_class_write_and_hash"], CPU_BUDGET, "Class postwrite CPU")
        rss = bounded(final["peak_rss_bytes_after_class_write_and_hash"], RSS_BUDGET, "Class postwrite RSS")
        require(previous_cpu <= cpu <= cpu_before and previous_rss <= rss <= rss_before,
                "Sequential class resource observations")
        previous_cpu, previous_rss = cpu, rss
    guard()


def audit_model(model, class_index, expected_seed):
    expected_variables, expected_rejections, expected_incidence = EXPECTED[class_index]
    exact_integer(model["class_index"], class_index, "Model class identity")
    require(model["source_sha256"] == FROZEN[PRODUCER]
            and model["preparation_claim_sha256"] == FROZEN[PRODUCER_CLAIM]
            and model["input_sha256"] == {str(path): value for path, value in PREREQUISITES.items()}
            and model["representative_variants_6bit"] == REPRESENTATIVES[class_index], "Model provenance")
    require(all(model[field] is True for field in ("complete", "seed_geometry_verified", "model_complete",
                "raw_candidate_enumeration_complete", "original_incidence_complete",
                "independent_original_geometry_review_required")), "Complete saved geometry fields")
    require(all(model[field] is False for field in ("symmetry_restriction_applied", "old_residual_model_reused",
                "cnf_generated", "fixed_seed_infeasibility_certified", "zero_row_obstruction_candidate_available"))
            and model["extendibility"] is None and model["first_zero_row_certificate"] is None,
            "Frozen geometry has no extension or zero-row conclusion")
    for field, expected in (("raw_candidate_count", 7680), ("ambient_disjoint_line_count", 2240),
                            ("ambient_raw_owner_count_each", 24), ("residual_row_count", 1848),
                            ("variable_count", expected_variables), ("rejected_candidate_count", expected_rejections),
                            ("allowed_incidence_count", expected_incidence), ("zero_row_count", 0),
                            ("required_selected_candidates", 264), ("target_total_blocks", 383),
                            ("native_solver_invocations", 0), ("seed_B_line_multiplicity", 3),
                            ("seed_other_occupied_line_count", 812), ("occupied_disjoint_line_count", 392)):
        exact_integer(model[field], expected, "Model count: " + field)
    require(model["zero_row_line_ids"] == [], "Frozen zero-row list is empty")
    expected_bases, expected_origins = expected_seed
    require(model["fixed_119_bases"] == expected_bases and model["fixed_119_source_records"] == expected_origins,
            "Every seed block is the exact saved variant or fixed neighbor")
    seed_blocks = [nonzero_span(basis) for basis in model["fixed_119_bases"]]
    require(len(seed_blocks) == len(set(seed_blocks)) == 119 and tuple(range(1, 8)) not in seed_blocks,
            "119 distinct original seed blocks with B absent")
    require(Counter(sum(point < 8 for point in block) for block in seed_blocks) == {3: 21, 1: 98},
            "Seed intersection dimensions with B")
    occupied, point_degree, disjoint_owner = Counter(), Counter(), {}
    for owner, block in enumerate(seed_blocks, 1):
        point_degree.update(block)
        for line in lines_from_pairs(block):
            occupied[line] += 1
            if line[0] >= 8:
                require(line not in disjoint_owner, "Seed B-disjoint line has a unique old owner")
                disjoint_owner[line] = owner
    B_lines = lines_from_pairs(tuple(range(1, 8)))
    require(all(occupied[line] == 3 for line in B_lines), "All seven B lines are triple")
    outside = {line: count for line, count in occupied.items() if line not in B_lines}
    require(len(outside) == 812 and set(outside.values()) == {1} and len(disjoint_owner) == 392,
            "Exactly 812 single old outside lines, including 392 B-disjoint lines")
    require(sum(line[0] < 8 for line in outside) == 420
            and all(point_degree[point] == 23 for point in range(1, 8)), "All outside lines through B are occupied")
    require(all(point_degree[point] <= 21 for point in range(8, 128)), "Old exterior point degree bound")
    require(model["seed_point_degrees"] == {str(point): point_degree[point] for point in range(1, 128)}
            and model["external_point_required_new_degree"] == {
                str(point): 21 - point_degree[point] for point in range(8, 128)}, "Every saved point degree recomputed")
    guard()

    ambient = model["ambient_disjoint_lines"]
    require(type(ambient) is list and len(ambient) == 2240, "Saved complete ambient line count")
    line_index, occupied_ids = {}, set()
    previous = (0, 0, 0)
    for index, record in enumerate(ambient, 1):
        exact_integer(record["line_id"], index, "Ambient line ordering")
        line = saved_line(record["nonzero_points"])
        require(line > previous, "Ambient lines are distinct and canonically ordered")
        previous = line
        line_index[line] = index
        owner = disjoint_owner.get(line)
        if owner is None:
            require(record["occupied_by_old_block_id"] is None, "Unoccupied original line label")
        else:
            exact_integer(record["occupied_by_old_block_id"], owner, "Original occupied-line owner")
            occupied_ids.add(index)
        integer_list(record["raw_candidate_ids"], 24, 7680, "Saved 24 raw owner IDs")
    # All entries are distinct valid B-disjoint lines; their known complete
    # universe has size 2240.  No new ambient catalogue is generated here.
    require(len(line_index) == 2240 and len(occupied_ids) == 392
            and set(disjoint_owner) <= set(line_index), "Complete saved line universe and occupied subset")
    projections = model["projection_spaces"]
    require(type(projections) is list and len(projections) == 15, "Saved projection record count")
    projection_bases = {}
    for normal, record in enumerate(projections, 1):
        exact_integer(record["normal"], normal, "Every nonzero dual normal occurs once")
        points = nonzero_span(record["basis"], 16)
        require(record["nonzero_points"] == list(points)
                and all((normal & point).bit_count() % 2 == 0 for point in points), "Full kernel of the saved normal")
        old_inside = sum(all((normal & (point >> 3)).bit_count() % 2 == 0 for point in block)
                         for block in seed_blocks)
        exact_integer(record["old_contained_blocks"], old_inside, "Old projection block count")
        exact_integer(record["required_new_blocks"], 47 - old_inside, "Projection quota from original seed")
        exact_integer(record["raw_candidate_count"], 512, "Saved raw count per projection")
        projection_bases[normal] = record["basis"]
    guard()

    candidates, variables = model["candidates"], model["variables"]
    require(type(candidates) is list and len(candidates) == 7680, "Saved raw catalogue size")
    require(type(variables) is list and len(variables) == expected_variables, "Saved allowed-variable size")
    raw_owners = [[] for _ in range(2241)]
    allowed_owners = [[] for _ in range(2241)]
    seen_blocks, allowed_per_projection = set(), Counter()
    allowed_count, rejected_count = 0, 0
    for raw_id, record in enumerate(candidates, 1):
        exact_integer(record["candidate_id"], raw_id, "Raw candidate order and identity")
        normal, map_code = (raw_id - 1) // 512 + 1, (raw_id - 1) % 512
        exact_integer(record["projection_normal"], normal, "Stored raw projection parameter")
        exact_integer(record["map_code"], map_code, "Stored raw nine-bit map parameter")
        basis = record["basis"]
        points = nonzero_span(basis)
        require(all((value >> 3) == projection_bases[normal][index]
                    and (value & 7) == ((map_code >> (3 * index)) & 7)
                    for index, value in enumerate(basis)), "Stored basis encodes precisely its saved linear-map parameters")
        require(points[0] >= 8 and points not in seen_blocks, "Distinct B-disjoint stored candidate")
        seen_blocks.add(points)
        actual_lines = lines_from_pairs(points)
        recovered_ids = sorted(line_index[line] for line in actual_lines)
        integer_list(record["line_ids"], 7, 2240, "Stored candidate's seven line IDs")
        require(record["line_ids"] == recovered_ids, "Every candidate incidence agrees with independent point-pair geometry")
        forbidden = [index for index in recovered_ids if index in occupied_ids]
        is_allowed = not forbidden
        require(type(record["allowed"]) is bool and record["allowed"] is is_allowed,
                "Candidate is allowed exactly when it avoids all old lines")
        for index in recovered_ids:
            raw_owners[index].append(raw_id)
        if is_allowed:
            allowed_count += 1
            exact_integer(record["variable"], allowed_count, "Allowed raw candidate's variable identity")
            require(record["rejection_occupied_line_id"] is None and record["rejection_old_block_id"] is None,
                    "Allowed candidate has no rejection witness")
            require(variables[allowed_count - 1] == {
                "variable": allowed_count, "raw_candidate_id": raw_id, "basis": basis, "line_ids": recovered_ids},
                "Complete original variable table equals the retained catalogue in order")
            for index in recovered_ids:
                allowed_owners[index].append(allowed_count)
            allowed_per_projection[normal] += 1
        else:
            rejected_count += 1
            require(record["variable"] is None, "Rejected raw candidate has no allowed variable")
            witness = forbidden[0]
            exact_integer(record["rejection_occupied_line_id"], witness, "Rejected candidate's actual occupied line")
            line = tuple(ambient[witness - 1]["nonzero_points"])
            exact_integer(record["rejection_old_block_id"], disjoint_owner[line], "Rejected candidate's original old-block owner")
            require(line in actual_lines, "Rejection line is geometrically inside the rejected candidate")
        if raw_id % 64 == 0:
            guard()
    require(len(seen_blocks) == 7680 and allowed_count == expected_variables and rejected_count == expected_rejections,
            "All stored raw candidates and acceptance decisions verified")
    for index, record in enumerate(ambient, 1):
        require(len(raw_owners[index]) == 24 and record["raw_candidate_ids"] == raw_owners[index],
                "Every original line's complete 24 raw owners are correct")
        if index in occupied_ids:
            require(not allowed_owners[index], "No allowed owner remains on an occupied line")
    for normal, record in enumerate(projections, 1):
        exact_integer(record["allowed_candidate_count"], allowed_per_projection[normal], "Allowed projection count")
    residual_ids = [index for index in range(1, 2241) if index not in occupied_ids]
    rows = model["rows"]
    require(type(rows) is list and len(rows) == len(residual_ids) == 1848, "Every residual row is present")
    degree_histogram, incidence_count = Counter(), 0
    for row, index in zip(rows, residual_ids):
        exact_integer(row["residual_line_id"], index, "Original residual row ordering")
        require(row["nonzero_points"] == ambient[index - 1]["nonzero_points"], "Original residual line points")
        actual = allowed_owners[index]
        require(actual and row["variables"] == actual, "Exact saved residual owner list, with no zero row")
        integer_list(row["variables"], len(actual), expected_variables, "Original residual variable identities")
        degree_histogram[len(actual)] += 1
        incidence_count += len(actual)
    require(incidence_count == expected_incidence == 7 * allowed_count
            and model["residual_row_degree_histogram"] == {
                str(degree): count for degree, count in sorted(degree_histogram.items())},
            "Original residual incidence total and degree histogram")
    guard()
    summary = {
        "class_index": class_index, "representative_variants_6bit": REPRESENTATIVES[class_index],
        "geometry_sha256": FROZEN[MODELS[class_index]], "geometry_audit_complete": True, "verdict": "PASS",
        "verified_seed_block_count": 119, "verified_ambient_line_count": 2240,
        "verified_raw_candidate_count": 7680, "verified_raw_owner_count_each": 24,
        "verified_allowed_variable_count": allowed_count, "verified_rejected_candidate_count": rejected_count,
        "verified_residual_row_count": 1848, "verified_allowed_incidence_count": incidence_count,
        "verified_zero_row_count": 0, "verified_residual_row_degree_histogram": dict(sorted(degree_histogram.items())),
        "extendibility": None, "fixed_seed_infeasibility_certified": False,
    }
    if class_index == 2:
        # Fixed saved certificate only: no row search, propagation, or solve.
        coefficients = Counter()
        certificate_rows = []
        for row_id, weight, expected_variables_in_row in CLASS2_FARKAS_ROWS:
            actual = allowed_owners[row_id]
            require(tuple(actual) == expected_variables_in_row, "Fixed Farkas row agrees with recovered original geometry")
            for variable in actual:
                coefficients[variable] += weight
            certificate_rows.append({"residual_line_id": row_id, "coefficient": weight,
                                     "nonzero_points": ambient[row_id - 1]["nonzero_points"],
                                     "variables": list(actual)})
        rhs = sum(weight for _, weight, _ in CLASS2_FARKAS_ROWS)
        # Direct integer accumulation retains negative entries; all original
        # columns, including those absent from the three rows, are checked.
        require(rhs == -1 and all(coefficients[variable] >= 0 for variable in range(1, expected_variables + 1)),
                "Fixed original-row Farkas certificate has nonnegative columns and negative right-hand side")
        summary.update(
            fixed_original_row_farkas_verified=True, fixed_seed_infeasibility_certified=True,
            fractional_infeasibility_certified=True, extendibility=False,
            farkas_certificate={"original_rows": certificate_rows, "rhs_dot_product": rhs,
                                "verified_original_column_count": expected_variables,
                                "nonzero_column_coefficients": {
                                    str(variable): coefficients[variable] for variable in range(1, expected_variables + 1)
                                    if coefficients[variable] != 0}},
        )
    guard()
    return summary


def main():
    require(sys.argv[1:] == ["--check"], "Prepared checker requires exactly --check")
    require(not CLAIM.exists() and not OUTPUT.exists(), "Preserve the unique two-model geometry audit")
    wall_start = monotonic()
    source_hash = digest(CHECKER)
    report = {
        "source_sha256": source_hash, "producer_source_sha256": FROZEN[PRODUCER],
        "input_sha256": {str(path): value for path, value in FROZEN.items()},
        "complete": False, "audit_complete": False, "verdict": "INCOMPLETE", "classes": [],
        "cpu_budget_seconds": CPU_BUDGET, "early_total_process_cpu_stop_seconds": CPU_GUARD,
        "memory_budget_bytes": RSS_BUDGET, "early_rss_stop_bytes": RSS_GUARD,
        "maximum_attempts": 1, "budget_shared_by_both_classes": True, "models_checked_sequentially": True,
        "raw_catalog_regenerated": False, "ambient_catalog_regenerated": False,
        "research_modules_imported": 0, "native_solver_invocations": 0, "native_processes_launched": 0,
        "cnf_generated": False, "elimination_performed": False, "unit_propagation_performed": False,
        "new_class_infeasibility_certified": False, "global_nonexistence_claimed": False,
        "scope": "Independent original-geometry audit of both saved models and one fixed class-2 original-row Farkas certificate; class-1 extendibility remains unknown",
        "acceptance_rule": "Require actual exit 0, final stdout complete=true and within_budget=true, and the bound completed report; intermediate class flags alone are insufficient",
        "phase": "input_validation", "input_binding_complete": False, "input_binding_unchanged_at_end": False,
    }
    claim_hash = save_new(CLAIM, report)
    report["claim_sha256"] = claim_hash

    def stop(*_):
        raise BudgetStop("Shared CPU signal guard reached")

    resource.setrlimit(resource.RLIMIT_CPU, (1, 1))
    signal.signal(signal.SIGPROF, stop)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, CPU_GUARD - process_time()))
    try:
        guard()
        verify_frozen()
        verify_preparation_execution()
        seeds = certified_seed_sources()
        report["input_binding_complete"] = True
        for class_index in (1, 2):
            report["phase"] = "class" + str(class_index) + "_original_geometry_audit"
            model = load(MODELS[class_index])
            summary = audit_model(model, class_index, seeds[class_index])
            del model
            guard()
            report["classes"].append(summary)
        report["phase"] = "final_binding_validation"
        verify_frozen()
        require(digest(CHECKER) == source_hash and digest(CLAIM) == claim_hash, "Checker and unique audit claim unchanged")
        guard()
        require(len(report["classes"]) == 2, "Both complete geometry audits")
        report.update(complete=True, audit_complete=True, verdict="PASS", phase="complete",
                      input_binding_unchanged_at_end=True, execution_chain_verified=True,
                      stored_candidates_verified=15360, stored_residual_rows_verified=3696,
                      new_class_infeasibility_certified=True, certified_infeasible_class_indices=[2],
                      class1_extendibility=None, class2_fractional_infeasibility_certified=True)
    except BudgetStop as error:
        report.update(complete=False, audit_complete=False, verdict="INCOMPLETE", stop_reason=str(error))
    except Exception as error:
        report.update(complete=False, audit_complete=False, verdict="INCOMPLETE", exception=repr(error))
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    report.update(total_process_cpu_seconds_before_report_write=process_time(),
                  peak_rss_bytes_before_report_write=peak_rss(), wall_seconds_before_report_write=monotonic() - wall_start)
    result_hash = save_new(OUTPUT, report)
    cpu_after, rss_after = process_time(), peak_rss()
    within_budget = cpu_after < CPU_BUDGET and rss_after < RSS_BUDGET
    exit_code = 0 if report["complete"] and within_budget else 1
    print(json.dumps({"complete": report["complete"], "audit_complete": report["audit_complete"],
                      "verdict": report["verdict"], "within_budget": within_budget, "exit_code": exit_code,
                      "result_sha256": result_hash, "output": str(OUTPUT),
                      "total_process_cpu_seconds_after_report_write_and_hash": cpu_after,
                      "peak_rss_bytes_after_report_write_and_hash": rss_after,
                      "measurement_scope": "Total process CPU includes imports, all input hashes, both sequential saved-geometry audits, report write and final report hash; excludes this footer serialization and printing"},
                     sort_keys=True), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
