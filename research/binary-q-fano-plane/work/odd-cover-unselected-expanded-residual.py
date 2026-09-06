"""Prepare two complete residual models from the two certified new seed classes.

PREPARE ONLY until Root explicitly invokes --prepare. Each class independently
constructs all 7680 B-disjoint graphs and their original incidences. No research
module, symmetry restriction, solver, CNF, or old residual model is used.
"""

from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations
import json
from math import isfinite
from pathlib import Path
import resource
import signal
import sys
from time import monotonic, process_time


WORK = Path(__file__).resolve().parent
DATA = WORK / "data"
SOURCE = Path(__file__).resolve()
PREFIX = "odd-cover-unselected-expanded-residual"
CLAIM = DATA / (PREFIX + ".started.json")
RESULT = DATA / (PREFIX + ".json")
MODEL_PATHS = {index: DATA / (PREFIX + ".class" + str(index) + ".geometry.json")
               for index in (1, 2)}
ALGEBRA = DATA / "odd-cover-unselected-expanded-algebra.json"
ALGEBRA_EXECUTION = DATA / "odd-cover-unselected-expanded-algebra.execution.json"
ALGEBRA_SOURCE = WORK / "odd-cover-unselected-expanded-algebra.py"
ALGEBRA_CLAIM = DATA / "odd-cover-unselected-expanded-algebra.started.json"
REVIEW = DATA / "odd-cover-unselected-expanded-algebra-result-review.json"
REVIEW_EXECUTION = DATA / "odd-cover-unselected-expanded-algebra-result-review.execution.json"
REVIEW_SOURCE = DATA / "odd-cover-unselected-expanded-algebra-result-review.py"
REVIEW_CLAIM = DATA / "odd-cover-unselected-expanded-algebra-result-review.started.json"
VARIANTS = DATA / "odd-cover-unselected-expanded-family.json"
VARIANTS_SOURCE = WORK / "odd-cover-unselected-expanded-family.py"
INPUTS = {
    ALGEBRA: "13ce7d147edbcc125d97937fd61d9379152aef454b228f65b55802eb00c70db1",
    ALGEBRA_EXECUTION: "43a2aba742da7dbf32cc4cd5b23357847d22569624f4a6f0097f8c3327718f0d",
    ALGEBRA_SOURCE: "90a9f6f91e04e5c1f7fd061e60b5ce2e2d11d218f0a48f5974314342bc80d472",
    ALGEBRA_CLAIM: "d6377c4040fa81ad5a053ab7bef5fef35258e61d39a3681e0ab3ae3aa9bf17fd",
    REVIEW: "40ff6ac026a68734bef70eda7b8e4d4fac58001774ada4460bee2a43a5664194",
    REVIEW_EXECUTION: "112dd54941b6d7c492ef2dca6756f56b171021a6739aaecb708538f4a64c926a",
    REVIEW_SOURCE: "fba9be5b31192437c16c5231f2c8df828a70c9c009f53dfb65f5df31f316d4d1",
    REVIEW_CLAIM: "a5894847bcb7344e8c0aebdd256ca7cfd53fe3ac7317c7d2eb5d81b3c32b50ce",
    VARIANTS: "22f69d0a3f7887768dc59eca4ae657545a5a957b4ed40f7d03d1fe91ac7646d6",
    VARIANTS_SOURCE: "ca1539fbac5a1228ecf7a87bf538fe85c01b3257d4ae0b73a74b9241f4fe056b",
}
REPRESENTATIVES = {1: (32, 39, 34, 38, 36, 37, 35),
                   2: (32, 59, 44, 57, 37, 55, 46)}
POINT_LABELS = (4, 1, 3, 7, 6, 5, 2)
FANO_LINES = ((1, 2, 3), (1, 4, 5), (2, 4, 6), (3, 4, 7),
              (1, 6, 7), (2, 5, 7), (3, 5, 6))
CPU_BUDGET = 1.0
CPU_GUARD = 0.68
RSS_BUDGET = 150_000_000
RSS_GUARD = 130_000_000


class BudgetStop(Exception):
    pass


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def peak_rss():
    return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
               * (1 if sys.platform == "darwin" else 1024))


def guard():
    # Absolute process CPU includes interpreter startup and is never reset
    # between the two classes or around serialization.
    if process_time() >= CPU_GUARD:
        raise BudgetStop("Shared total-process CPU guard reached")
    if peak_rss() >= RSS_GUARD:
        raise BudgetStop("Shared process RSS guard reached")


def verify_inputs():
    for path, expected in INPUTS.items():
        require(digest(path) == expected, "Frozen input hash: " + path.name)


def load(path):
    require(path.stat().st_size < 10_000_000, "Frozen input size guard")
    document = json.loads(path.read_text())
    require(type(document) is dict, "JSON object: " + path.name)
    return document


def save_new(path, document):
    # Compact serialization avoids retaining two expanded text copies. Only
    # one class model is alive at a time in main(). Partial writes are retained
    # after a stop, but never marked accepted in the batch report.
    payload = json.dumps(document, sort_keys=True, separators=(",", ":"), allow_nan=False)
    with path.open("x") as stream:
        stream.write(payload)
        stream.write("\n")
    return digest(path)


def bounded(value, upper, message):
    require(type(value) in (int, float) and isfinite(value) and 0 <= value < upper, message)


def coordinates(basis):
    require(len(basis) == 3 and all(type(v) is int and 0 < v < 128 for v in basis), "Stored basis format")
    a, b, c = basis
    points = (0, a, b, a ^ b, c, a ^ c, b ^ c, a ^ b ^ c)
    require(len(set(points)) == 8, "Stored basis rank three")
    return points


def block_lines(points):
    result = tuple(sorted(tuple(sorted(points[k] for k in line)) for line in FANO_LINES))
    require(len(set(result)) == 7 and all(a ^ b == c for a, b, c in result), "Seven original block lines")
    return result


def certified_seeds():
    """Extract only saved bases after checking the completed certificate chain."""
    algebra = load(ALGEBRA)
    algebra_execution = load(ALGEBRA_EXECUTION)
    review = load(REVIEW)
    review_execution = load(REVIEW_EXECUTION)
    variants = load(VARIANTS)
    require(algebra["source_sha256"] == INPUTS[ALGEBRA_SOURCE]
            and algebra["claim_sha256"] == INPUTS[ALGEBRA_CLAIM], "Algebra source and claim")
    require(algebra["gl_classification_complete"] is True and algebra["g_classification_complete"] is True
            and algebra["g_class_count"] == 3 and algebra["all_compatible_tuple_count"] == 192,
            "Completed three-class producer")
    require(algebra["input_sha256"][str(VARIANTS)] == INPUTS[VARIANTS]
            and algebra["input_sha256"][str(VARIANTS_SOURCE)] == INPUTS[VARIANTS_SOURCE],
            "Algebra binds the saved variant geometry")
    require(algebra_execution["source_sha256"] == INPUTS[ALGEBRA_SOURCE]
            and algebra_execution["claim_sha256"] == INPUTS[ALGEBRA_CLAIM]
            and algebra_execution["result_sha256"] == INPUTS[ALGEBRA], "Producer execution hashes")
    require(algebra_execution["invocations"] == 1 and algebra_execution["exit_code"] == 0
            and algebra_execution["source_mutated_after_run"] is False, "One normal producer execution")
    footer = algebra_execution["stdout_json"]
    require(footer["complete"] is True and footer["within_budget"] is True and footer["exit_code"] == 0
            and footer["result_sha256"] == INPUTS[ALGEBRA]
            and footer["gl_classification_complete"] is True and footer["g_class_count"] == 3,
            "Producer postwrite acceptance")
    bounded(footer["total_process_cpu_seconds_after_report_write_and_hash"], 2, "Producer postwrite CPU")
    bounded(footer["peak_rss_bytes_after_report_write_and_hash"], RSS_BUDGET, "Producer postwrite RSS")
    require(review["verdict"] == "PASS" and review["audit_complete"] is True
            and type(review["all_bound_artifacts_verified"]) is dict
            and review["input_binding_complete"] is True and review["input_binding_unchanged_at_end"] is True,
            "Independent algebra certificate PASS")
    require(review["family_GL_class_count"] == 3 and review["previously_excluded_class_count"] == 1
            and review["new_class_count"] == 2 and review["new_class_extension_evaluated"] is False,
            "Exactly two certified classes still unevaluated")
    require(review["source_sha256"] == INPUTS[REVIEW_SOURCE]
            and review["claim_sha256"] == INPUTS[REVIEW_CLAIM], "Independent review source and claim")
    for path in (ALGEBRA, ALGEBRA_EXECUTION, ALGEBRA_SOURCE, ALGEBRA_CLAIM, VARIANTS, VARIANTS_SOURCE):
        require(review["input_sha256"][str(path)] == INPUTS[path]
                and review["all_bound_artifacts_verified"][str(path)]["sha256"] == INPUTS[path],
                "Independent review input: " + path.name)
    require(review_execution["source_sha256"] == INPUTS[REVIEW_SOURCE]
            and review_execution["claim_sha256"] == INPUTS[REVIEW_CLAIM]
            and review_execution["result_sha256"] == INPUTS[REVIEW], "Review execution hashes")
    require(review_execution["invocations"] == 1 and review_execution["exit_code"] == 0
            and review_execution["source_mutated_after_run"] is False, "One normal independent review execution")
    footer = review_execution["stdout_json"]
    require(footer["complete"] is True and footer["audit_complete"] is True
            and footer["verdict"] == "PASS" and footer["within_budget"] is True
            and footer["exit_code"] == 0 and footer["output_sha256"] == INPUTS[REVIEW]
            and footer["family_GL_class_count"] == 3, "Independent review postwrite acceptance")
    bounded(footer["postwrite_process_cpu_seconds"], 1, "Review postwrite CPU")
    bounded(footer["postwrite_peak_rss_bytes"], RSS_BUDGET, "Review postwrite RSS")
    require(variants["source_sha256"] == INPUTS[VARIANTS_SOURCE]
            and variants["variant_enumeration_complete"] is True
            and variants["prototype_validation_complete"] is True
            and variants["compatibility_graph_complete"] is True,
            "Saved variant geometry is complete")
    groups = variants["variant_groups"]
    neighbors = variants["fixed_neighbor_bases"]
    require(len(groups) == 7 and len(neighbors) == 21, "Saved seed component counts")
    require([group["P"] for group in groups] == list(POINT_LABELS)
            and [group["singer_power"] for group in groups] == list(range(7)), "Saved group order")
    producer_classes = {entry["class_index"]: entry for entry in algebra["g_classes"]}
    reviewed_classes = {entry["class_index"]: entry for entry in review["class_replay"]}
    require(set(producer_classes) == set(reviewed_classes) == {0, 1, 2}, "Certified class identities")
    seeds = []
    for class_index, representative in REPRESENTATIVES.items():
        producer = producer_classes[class_index]
        audited = reviewed_classes[class_index]
        require(producer["representative"]["variants_6bit"] == list(representative)
                and audited["representative"] == list(representative), "Exact certified six-bit representative")
        require(producer["identifies_previously_excluded_old_class"] is False
                and audited["previously_excluded_old_class"] is False
                and producer["extension_status"] == audited["extension_status"] == "Not evaluated",
                "New class has no inherited exclusion")
        require(producer["family_G_orbit_size"] == audited["family_orbit_size"] == 64
                and producer["stabilizer_order"] == audited["stabilizer_order"] == 7,
                "Certified family class size")
        bases = [list(basis) for basis in neighbors]
        origins = [{"component": "fixed_neighbor_bases", "component_index_zero_based": index}
                   for index in range(21)]
        for group_index, variant_id in enumerate(representative):
            group = groups[group_index]
            require(group["complete"] is True and len(group["variants"]) == 64, "Complete saved variant group")
            by_id = {record["variant_index"]: record for record in group["variants"]}
            require(set(by_id) == set(range(64)), "Distinct full six-bit variant identities")
            record = by_id[variant_id]
            require(record["prototype_bit"] == 1 and record["shear_index"] == variant_id - 32
                    and len(record["block_bases"]) == 14, "Selected traded variant metadata")
            for local_index, basis in enumerate(record["block_bases"]):
                bases.append(list(basis))
                origins.append({"component": "variant_groups", "group_index_zero_based": group_index,
                                "group_point": group["P"], "variant_index_6bit": variant_id,
                                "local_block_index_zero_based": local_index})
        require(len(bases) == len(origins) == 119, "Extracted seed size")
        seeds.append({"class_index": class_index, "representative_variants_6bit": list(representative),
                      "fixed_119_bases": bases, "fixed_119_source_records": origins})
    guard()
    return seeds


def build_model(seed, progress, common):
    """All mutable geometry and candidate caches are local to ONE class."""
    progress["phase"] = "seed_geometry_validation"
    bases = seed["fixed_119_bases"]
    old_points = Counter()
    occupied = Counter()
    old_line_owner = {}
    old_blocks = []
    B = set(range(8))
    B_lines = set(block_lines(coordinates((1, 2, 4))))
    for old_id, basis in enumerate(bases, 1):
        points = coordinates(basis)
        key = tuple(sorted(points[1:]))
        old_blocks.append(key)
        current_lines = block_lines(points)
        occupied.update(current_lines)
        old_points.update(key)
        for line in current_lines:
            if all(point >= 8 for point in line):
                require(line not in old_line_owner, "Seed repeats a B-disjoint line")
                old_line_owner[line] = old_id
    require(len(set(old_blocks)) == 119 and tuple(range(1, 8)) not in old_blocks, "Distinct seed blocks, B absent")
    require(Counter(sum(point < 8 for point in block) for block in old_blocks) == {3: 21, 1: 98},
            "Seed intersection dimensions with B")
    require(all(occupied[line] == 3 for line in B_lines), "Seven B lines have multiplicity three")
    outside = {line: count for line, count in occupied.items() if line not in B_lines}
    require(len(outside) == 812 and set(outside.values()) == {1}, "812 other occupied lines have multiplicity one")
    require(len(old_line_owner) == 392 and all(old_points[point] == 23 for point in range(1, 8)),
            "392 occupied B-disjoint lines and B point saturation")
    require(sum(any(point < 8 for point in line) for line in outside) == 420,
            "All 420 exterior lines meeting B are occupied")
    require(all(old_points[point] <= 21 for point in range(8, 128)), "Exterior point degree bound")
    progress["seed_geometry_verified"] = True
    guard()

    progress["phase"] = "independent_ambient_line_enumeration"
    # Rebuilt inside each class call: neither the old model nor the other
    # class's line universe or incidence lists are reused.
    universe = sorted({tuple(sorted((a, b, a ^ b)))
                       for a, b in combinations(range(8, 128), 2) if a ^ b >= 8})
    require(len(universe) == 2240, "Complete ambient B-disjoint line count")
    line_id = {line: index for index, line in enumerate(universe, 1)}
    require(set(old_line_owner) <= set(line_id), "Occupied lines belong to the ambient universe")
    occupied_ids = {line_id[line] for line in old_line_owner}
    residual_ids = [index for index in range(1, 2241) if index not in occupied_ids]
    require(len(residual_ids) == 1848, "Complete residual row count")
    raw_incidence = [[] for _ in range(2241)]
    allowed_incidence = [[] for _ in range(2241)]
    owner_by_id = {line_id[line]: old_id for line, old_id in old_line_owner.items()}
    progress["ambient_line_count"] = 2240
    progress["residual_row_count"] = 1848
    guard()

    progress["phase"] = "independent_projection_space_enumeration"
    projections = []
    seen_projections = set()
    for normal in range(1, 16):
        points = tuple(u for u in range(16) if (normal & u).bit_count() % 2 == 0)
        generated = {0}
        basis = []
        for u in points[1:]:
            if u not in generated:
                basis.append(u)
                generated |= {v ^ u for v in tuple(generated)}
        require(len(basis) == 3 and generated == set(points) and points not in seen_projections,
                "Three-dimensional projection and its independent basis")
        seen_projections.add(points)
        old_inside = sum(all(v >> 3 in generated for v in block) for block in old_blocks)
        projections.append({"normal": normal, "basis": basis, "nonzero_points": list(points[1:]),
                            "old_contained_blocks": old_inside, "required_new_blocks": 47 - old_inside,
                            "raw_candidate_count": 512, "allowed_candidate_count": 0})
    require(len(seen_projections) == 15, "All projection hyperplanes")
    guard()

    progress["phase"] = "independent_complete_graph_catalog"
    raw_candidates = []
    variables = []
    seen_blocks = set()
    for projection in projections:
        normal = projection["normal"]
        for map_code in range(512):
            basis = [(u << 3) | ((map_code >> (3 * index)) & 7)
                     for index, u in enumerate(projection["basis"])]
            points = coordinates(basis)
            key = tuple(sorted(points[1:]))
            require(all(point >= 8 for point in key) and key not in seen_blocks,
                    "Distinct B-disjoint graph candidate")
            seen_blocks.add(key)
            ids = sorted(line_id[line] for line in block_lines(points))
            candidate_id = 512 * (normal - 1) + map_code + 1
            require(candidate_id == len(raw_candidates) + 1 and len(set(ids)) == 7, "Canonical raw candidate identity")
            witnesses = [index for index in ids if index in occupied_ids]
            witness = witnesses[0] if witnesses else None
            variable = len(variables) + 1 if witness is None else None
            record = {"candidate_id": candidate_id, "projection_normal": normal, "map_code": map_code,
                      "basis": basis, "line_ids": ids, "allowed": witness is None, "variable": variable,
                      "rejection_occupied_line_id": witness,
                      "rejection_old_block_id": owner_by_id[witness] if witness is not None else None}
            raw_candidates.append(record)
            for index in ids:
                raw_incidence[index].append(candidate_id)
                if witness is None:
                    allowed_incidence[index].append(variable)
            if witness is None:
                variables.append({"variable": variable, "raw_candidate_id": candidate_id,
                                  "basis": basis, "line_ids": ids})
                projection["allowed_candidate_count"] += 1
            if candidate_id % 32 == 0:
                progress["raw_candidates_generated"] = candidate_id
                progress["allowed_candidates_generated"] = len(variables)
                guard()
    require(len(raw_candidates) == len(seen_blocks) == 7680, "Each class has its own complete 7680 graph catalog")
    require(all(len(row) == 24 for row in raw_incidence[1:]), "Every ambient B-disjoint line has 24 raw owners")
    require(sum(map(len, raw_incidence)) == 7680 * 7, "Complete raw incidence total")
    progress["raw_candidate_enumeration_complete"] = True
    guard()

    progress["phase"] = "complete_original_incidence_validation"
    require(all(not allowed_incidence[index] for index in occupied_ids), "No allowed candidate uses an occupied line")
    require(sum(len(allowed_incidence[index]) for index in residual_ids) == 7 * len(variables),
            "Every allowed candidate has exactly seven residual incidences")
    require(all(len(allowed_incidence[index]) <= 24 for index in residual_ids), "Residual row degree bound")
    rows = [{"residual_line_id": index, "nonzero_points": universe[index - 1],
             "variables": allowed_incidence[index]} for index in residual_ids]
    ambient = [{"line_id": index, "nonzero_points": line,
                "occupied_by_old_block_id": owner_by_id.get(index), "raw_candidate_ids": raw_incidence[index]}
               for index, line in enumerate(universe, 1)]
    zero_ids = [index for index in residual_ids if not allowed_incidence[index]]
    zero_certificate = None
    if zero_ids:
        first = zero_ids[0]
        zero_certificate = {
            "line_id": first, "nonzero_points": universe[first - 1],
            "all_24_containing_raw_candidates": [
                {"candidate_id": candidate_id,
                 "rejection_occupied_line_id": raw_candidates[candidate_id - 1]["rejection_occupied_line_id"],
                 "rejection_old_block_id": raw_candidates[candidate_id - 1]["rejection_old_block_id"]}
                for candidate_id in raw_incidence[first]],
        }
        require(len(zero_certificate["all_24_containing_raw_candidates"]) == 24
                and all(entry["rejection_occupied_line_id"] in occupied_ids
                        and entry["rejection_old_block_id"] == owner_by_id[entry["rejection_occupied_line_id"]]
                        for entry in zero_certificate["all_24_containing_raw_candidates"]),
                "Complete zero-row rejection witness")
    guard()
    outcome = ("PREPARED complete residual model; zero-row obstruction candidate saved"
               if zero_ids else "PREPARED complete residual model; extendibility undecided")
    model = {
        **common, **seed, "complete": True, "model_complete": True,
        "outcome": outcome, "phase": "complete_original_incidence_validation",
        "acceptance_rule": "Require batch exit 0, final footer within_budget=true, batch complete=true, this class complete=true and its bound geometry hash; independently review before accepting any mathematical conclusion",
        "coordinate_convention": "B in low three bits; U=V/B in high four bits",
        "variable_convention": "Each variable is one original allowed graph block; no orbit or symmetry restriction",
        "required_selected_candidates": 264, "target_total_blocks": 383,
        "seed_geometry_verified": True, "seed_B_line_multiplicity": 3,
        "seed_other_occupied_line_count": 812, "occupied_disjoint_line_count": 392,
        "seed_point_degrees": {str(point): old_points[point] for point in range(1, 128)},
        "external_point_required_new_degree": {str(point): 21 - old_points[point] for point in range(8, 128)},
        "projection_spaces": projections, "ambient_disjoint_line_count": 2240,
        "ambient_raw_owner_count_each": 24, "ambient_disjoint_lines": ambient,
        "raw_candidate_count": 7680, "candidates": raw_candidates,
        "variable_count": len(variables), "variables": variables,
        "rejected_candidate_count": 7680 - len(variables),
        "residual_row_count": 1848, "rows": rows, "allowed_incidence_count": 7 * len(variables),
        "residual_row_degree_histogram": dict(sorted(Counter(len(row["variables"]) for row in rows).items())),
        "raw_candidate_enumeration_complete": True, "original_incidence_complete": True,
        "zero_row_line_ids": zero_ids, "zero_row_count": len(zero_ids),
        "first_zero_row_certificate": zero_certificate,
        "zero_row_obstruction_candidate_available": bool(zero_ids),
        "fixed_seed_infeasibility_certified": False, "extendibility": None,
        "independent_original_geometry_review_required": True,
        "symmetry_restriction_applied": False, "old_residual_model_reused": False,
        "native_solver_invocations": 0, "cnf_generated": False,
    }
    progress.update(phase="geometry_ready_for_write", variable_count=len(variables),
                    zero_row_count=len(zero_ids), zero_row_obstruction_candidate_available=bool(zero_ids),
                    outcome=outcome, original_incidence_complete=True)
    return model


def main():
    require(sys.argv[1:] == ["--prepare"], "Prepare-only source; execution requires exactly --prepare")
    require(not any(path.exists() for path in (CLAIM, RESULT, *MODEL_PATHS.values())),
            "Preserve the unique two-class preparation attempt")
    wall_start = monotonic()
    source_hash = digest(SOURCE)
    report = {
        "created_utc": datetime.now(timezone.utc).isoformat(), "source_sha256": source_hash,
        "input_sha256": {str(path): value for path, value in INPUTS.items()},
        "maximum_attempts": 1, "cpu_budget_seconds": CPU_BUDGET,
        "early_total_process_cpu_stop_seconds": CPU_GUARD,
        "memory_budget_bytes": RSS_BUDGET, "early_rss_stop_bytes": RSS_GUARD,
        "budget_shared_by_both_classes": True, "sequential_independent_catalogs": True,
        "complete": False, "outcome": "INCOMPLETE: preparation has not completed",
        "phase": "input_validation", "input_binding_complete": False,
        "input_binding_unchanged_at_end": False,
        "classes": [{"class_index": index, "representative_variants_6bit": list(representative),
                     "geometry_path": str(MODEL_PATHS[index]), "phase": "not_started", "complete": False}
                    for index, representative in REPRESENTATIVES.items()],
        "native_solver_invocations": 0, "native_processes_launched": 0,
        "symmetry_restriction_applied": False, "cnf_generated": False,
        "new_class_infeasibility_certified": False, "global_nonexistence_claimed": False,
        "scope": "All B-disjoint blocks extending each of the two certified new 119-block representatives; no restriction on a completion's automorphisms",
        "acceptance_rule": "Require actual exit 0 AND final footer complete=true AND within_budget=true; phase flags or a model JSON alone are insufficient",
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
        verify_inputs()
        seeds = certified_seeds()
        report["input_binding_complete"] = True
        common = {"source_sha256": source_hash, "input_sha256": report["input_sha256"],
                  "preparation_claim_sha256": claim_hash}
        for seed, progress in zip(seeds, report["classes"]):
            report["phase"] = "class" + str(seed["class_index"]) + "_model_preparation"
            model = build_model(seed, progress, common)
            guard()
            progress["phase"] = "geometry_serialization"
            model_hash = save_new(MODEL_PATHS[seed["class_index"]], model)
            progress.update(phase="geometry_written_and_hashed", geometry_sha256=model_hash,
                            raw_candidate_count=7680, residual_row_count=1848,
                            complete=True, process_cpu_seconds_after_class_write_and_hash=process_time(),
                            peak_rss_bytes_after_class_write_and_hash=peak_rss())
            del model
            # No class model, candidate cache, or incidence list is retained
            # for the next call. Only the small progress record survives.
            guard()
        report["phase"] = "final_binding_validation"
        verify_inputs()
        require(digest(SOURCE) == source_hash and digest(CLAIM) == claim_hash, "Source and claim unchanged")
        for progress in report["classes"]:
            require(digest(Path(progress["geometry_path"])) == progress["geometry_sha256"], "Completed class geometry unchanged")
        guard()
        require(all(entry["complete"] for entry in report["classes"]), "Both independent models complete")
        report.update(complete=True, phase="complete", input_binding_unchanged_at_end=True,
                      independently_generated_raw_candidate_count=15360,
                      outcome="PREPARED both complete residual models; zero-row candidates or undecided status are recorded separately")
    except BudgetStop as error:
        report.update(complete=False, outcome="INCOMPLETE bounded two-class preparation", stop_reason=str(error))
    except Exception as error:
        report.update(complete=False, outcome="INCOMPLETE after preparation exception", exception=repr(error))
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    # The 0.32 CPU-second reserve covers the small batch report and footer.
    # A completed class file retained after any stop is not independently
    # accepted: the stated acceptance rule still requires this batch to pass.
    report.update(total_process_cpu_seconds_before_report_write=process_time(),
                  peak_rss_bytes_before_report_write=peak_rss(), wall_seconds_before_report_write=monotonic() - wall_start)
    result_hash = save_new(RESULT, report)
    cpu_after, rss_after = process_time(), peak_rss()
    within_budget = cpu_after < CPU_BUDGET and rss_after < RSS_BUDGET
    exit_code = 0 if report["complete"] and within_budget else 1
    print(json.dumps({"complete": report["complete"], "outcome": report["outcome"],
                      "class_complete": {str(entry["class_index"]): entry["complete"] for entry in report["classes"]},
                      "within_budget": within_budget, "exit_code": exit_code, "result_sha256": result_hash,
                      "total_process_cpu_seconds_after_report_write_and_hash": cpu_after,
                      "peak_rss_bytes_after_report_write_and_hash": rss_after,
                      "measurement_scope": "Total process CPU includes imports, inputs, both independent catalogs, both geometry writes, final input/source/output hashes, report write and report hash; excludes this footer serialization and printing"},
                     sort_keys=True), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
