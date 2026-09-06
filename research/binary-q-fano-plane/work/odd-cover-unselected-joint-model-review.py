"""PREPARE ONLY: independently replay the saved fixed-21 model.

No producer import, candidate-parameter enumeration, solver, or child process.
Root must review this complete source and fill every actual input digest before
the single --check invocation. Missing preparation bindings fail closed.
"""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import resource
import signal
import sys
import time


WORK = Path(__file__).resolve().parent
SOURCE = Path(__file__).resolve()
PREFIX = "odd-cover-unselected-joint-model-review"
PRODUCER = "odd-cover-unselected-joint-model"
CONFIG = WORK / (PREFIX + ".config.json")
SCOPE = "all_completions_of_fixed_21_eta_zero"
REPO_WORK = "research/binary-q-fano-plane/work/"
INPUT_PATHS = {
    "generator_source": PRODUCER + ".py",
    "generator_config": PRODUCER + ".config.json",
    "generator_claim": "data/" + PRODUCER + ".started.json",
    "geometry": "data/" + PRODUCER + ".geometry.json",
    "cnf": "data/" + PRODUCER + ".cnf",
    "generator_report": "data/" + PRODUCER + ".json",
    "generator_execution": "data/" + PRODUCER + ".execution.json",
}
OLD_INPUTS = {
    "data/odd-cover-unselected-35.json": "7d8663220d9e33afb3d8c7ddc6ba891cfd93d58c835059267d8551086cd51d5e",
    "data/odd-cover-unselected-lift.json": "3bfc4c4d30508c57fde481f7536d575fa485418e625987aa8ecb79d71768635c",
    "odd-cover-unselected-local-count.md": "fe64b351d63069824c81c6a1d9a446b43b9fac351d90fe13dc694979c1ddbb8a",
    "odd-cover-unselected-local-pair.md": "75f9c38bed18b8e5e82fbef62215ed3616b9fc9ccfe1cf632c7e8303bd2fe27c",
}
GENERATOR_OUTPUTS = {
    "claim": INPUT_PATHS["generator_claim"],
    "cnf": INPUT_PATHS["cnf"],
    "geometry": INPUT_PATHS["geometry"],
    "result": INPUT_PATHS["generator_report"],
    "root_execution": INPUT_PATHS["generator_execution"],
}
OUTPUTS = {
    "claim": "data/" + PREFIX + ".started.json",
    "result": "data/" + PREFIX + ".json",
    "root_execution": "data/" + PREFIX + ".execution.json",
}
LIMITS = {
    "cpu_seconds": 5.0,
    "early_cpu_seconds": 4.1,
    "rss_bytes": 300_000_000,
    "early_rss_bytes": 260_000_000,
    "cnf_bytes": 20_000_000,
    "geometry_json_bytes": 16_000_000,
    "other_input_bytes": 2_000_000,
    "cnf_line_bytes": 256,
    "clause_count": 1_155_266,
    "literal_count": 2_383_136,
}
GENERATOR_LIMITS = {
    key: value for key, value in LIMITS.items()
    if key not in ("geometry_json_bytes", "other_input_bytes", "cnf_line_bytes")
}
COUNTS = {
    "raw_point": 3920, "raw_zero": 7680, "point": 1246, "zero": 7680,
    "variables": 8926, "rows": 2534, "rank1_rows": 294,
    "rank2_rows": 2240, "incidences": 62482, "rejected": 2674,
}
GENERATOR_POLICY = {
    "maximum_attempts": 1, "projection_quota": False,
    "symmetry_restriction": False, "old_prototype_restriction": False,
    "solver_calls": 0, "native_calls": 0,
}
REVIEW_POLICY = {
    "maximum_attempts": 1,
    "producer_modules_imported": False,
    "candidate_parameter_catalog_regenerated": False,
    "candidate_parameter_semantics_certified": False,
    "candidate_order_annotation_semantics_certified": False,
    "solver_calls": 0,
    "native_calls": 0,
    "child_processes": 0,
}
GENERATOR_STATUS = "MODEL_GENERATED_REQUIRES_INDEPENDENT_REVIEW"
GENERATOR_COMMAND = (
    "env PYTHONOPTIMIZE=0 UV_CACHE_DIR=/private/tmp/binary-q-fano-uv-cache "
    "uv run --no-project python " + REPO_WORK + PRODUCER + ".py --generate"
)


class ReviewFailure(Exception):
    pass


class BudgetStop(Exception):
    pass


def need(condition, message):
    if not condition:
        raise ReviewFailure(message)


def same(actual, expected):
    """Equality that does not identify true with 1 or false with 0."""
    if type(actual) is not type(expected):
        return False
    if type(expected) is dict:
        return actual.keys() == expected.keys() and all(
            same(actual[key], value) for key, value in expected.items())
    if type(expected) is list:
        return len(actual) == len(expected) and all(
            same(left, right) for left, right in zip(actual, expected))
    return actual == expected


def equal(actual, expected, message):
    need(same(actual, expected), message)


def integer(value, lower, upper, message):
    need(type(value) is int and lower <= value <= upper, message)
    return value


def integer_list(value, length, upper, message):
    need(type(value) is list and len(value) == length, message)
    for item in value:
        integer(item, 1, upper, message)
    return value


def finite_nonnegative(value, message):
    need(type(value) in (int, float) and 0 <= value < float("inf"), message)
    return value


def peak_rss():
    measured = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(measured if sys.platform == "darwin" else measured * 1024)


def guard():
    if time.process_time() >= LIMITS["early_cpu_seconds"]:
        raise BudgetStop("absolute process CPU guard")
    if peak_rss() >= LIMITS["early_rss_bytes"]:
        raise BudgetStop("observed peak RSS guard")


def size_limit(relative):
    if relative == INPUT_PATHS["cnf"]:
        return LIMITS["cnf_bytes"]
    if relative == INPUT_PATHS["geometry"]:
        return LIMITS["geometry_json_bytes"]
    return LIMITS["other_input_bytes"]


def file_digest(path, maximum, use_early_guard=True):
    need(path.is_file() and path.stat().st_size <= maximum,
         "missing or oversized input: " + str(path))
    checksum = hashlib.sha256()
    with path.open("rb") as stream:
        while True:
            chunk = stream.read(1 << 20)
            if not chunk:
                break
            checksum.update(chunk)
            if use_early_guard:
                guard()
    return checksum.hexdigest()


def unique_object(pairs):
    answer = {}
    for key, value in pairs:
        need(key not in answer, "duplicate JSON object key")
        answer[key] = value
    return answer


def invalid_constant(value):
    raise ReviewFailure("nonfinite JSON constant: " + value)


def parse_json(payload):
    return json.loads(payload, object_pairs_hook=unique_object,
                      parse_constant=invalid_constant)


def read_document(relative):
    path = WORK / relative
    need(path.is_file() and path.stat().st_size <= size_limit(relative),
         "missing or oversized JSON: " + relative)
    with path.open("rb") as stream:
        result = parse_json(stream.read(size_limit(relative) + 1))
    need(type(result) is dict, "JSON top level must be an object: " + relative)
    guard()
    return result


def save_exclusive(path, document, use_early_guard=True):
    payload = (json.dumps(document, sort_keys=True, separators=(",", ":"),
                          allow_nan=False) + "\n").encode("utf-8")
    with path.open("xb") as stream:
        stream.write(payload)
    return file_digest(path, LIMITS["other_input_bytes"], use_early_guard)


def pin_is_filled(value):
    return (type(value) is str and len(value) == 64
            and all(character in "0123456789abcdef" for character in value))


def preparation(config, source_hash):
    equal(config.get("schema_version"), 1, "review schema version")
    equal(config.get("scope"), SCOPE, "review scope")
    equal(config.get("review_source"), SOURCE.name, "review source path")
    equal(config.get("limits"), LIMITS, "fixed review budgets")
    equal(config.get("outputs"), OUTPUTS, "fixed exclusive review outputs")
    equal(config.get("input_paths"), INPUT_PATHS, "fixed producer input paths")
    equal(config.get("policy"), REVIEW_POLICY, "fixed review policy")
    need(config.get("actual_input_hashes_ready") is True,
         "PREPARE ONLY: actual generator products and execution hashes are not filled")
    need(pin_is_filled(config.get("review_source_sha256")),
         "reviewed source hash is not filled")
    equal(config["review_source_sha256"], source_hash, "reviewed source hash")
    pins = config.get("input_sha256")
    expected_paths = set(INPUT_PATHS.values()) | set(OLD_INPUTS)
    need(type(pins) is dict and set(pins) == expected_paths,
         "exact eleven pinned input paths")
    need(all(pin_is_filled(value) for value in pins.values()),
         "PREPARE ONLY: every actual input digest must be filled")
    for relative, expected in OLD_INPUTS.items():
        equal(pins[relative], expected, "frozen old input pin: " + relative)
    return pins


def check_all_input_hashes(pins):
    for relative, expected in pins.items():
        equal(file_digest(WORK / relative, size_limit(relative)), expected,
              "actual input hash: " + relative)
    guard()


def producer_chain(pins):
    def digest_for(role):
        return pins[INPUT_PATHS[role]]

    bindings_without_claim = {
        "source_sha256": digest_for("generator_source"),
        "config_sha256": digest_for("generator_config"),
        "inputs": OLD_INPUTS,
    }
    bindings = dict(bindings_without_claim)
    bindings["claim_sha256"] = digest_for("generator_claim")
    producer_config = read_document(INPUT_PATHS["generator_config"])
    equal(producer_config, {
        "schema_version": 1, "prepared": True, "scope": SCOPE,
        "generator": PRODUCER + ".py",
        "generator_sha256": digest_for("generator_source"),
        "inputs": OLD_INPUTS, "outputs": GENERATOR_OUTPUTS,
        "limits": GENERATOR_LIMITS, "counts": COUNTS,
        "policy": GENERATOR_POLICY,
    }, "exact frozen producer configuration")
    claim = read_document(INPUT_PATHS["generator_claim"])
    equal(claim.get("schema_version"), 1, "producer claim schema")
    equal(claim.get("scope"), SCOPE, "producer claim scope")
    equal(claim.get("status"), "STARTED_NOT_ACCEPTED", "producer claim initial status")
    equal(claim.get("bindings"), bindings_without_claim, "producer claim bindings")
    for key, expected in (("outputs", GENERATOR_OUTPUTS),
                          ("limits", GENERATOR_LIMITS), ("policy", GENERATOR_POLICY)):
        equal(claim.get(key), expected, "producer claim " + key)
    need(type(claim.get("created_utc")) is str and bool(claim["created_utc"]),
         "producer claim timestamp")

    report = read_document(INPUT_PATHS["generator_report"])
    for key, expected in (
        ("schema_version", 1), ("scope", SCOPE), ("bindings", bindings),
        ("outputs", GENERATOR_OUTPUTS), ("limits", GENERATOR_LIMITS),
        ("policy", GENERATOR_POLICY), ("counts", COUNTS),
        ("complete", True), ("phase", "complete"), ("status", GENERATOR_STATUS),
        ("input_binding_unchanged_at_end", True),
        ("independent_geometry_review_required", True),
        ("sat_status", None), ("global_nonexistence_claimed", False),
        ("geometry_sha256", digest_for("geometry")),
    ):
        equal(report.get(key), expected, "producer report " + key)
    need(type(report.get("cnf")) is dict
         and report["cnf"].get("strict_readback") is True,
         "producer complete literal readback")
    equal(report["cnf"].get("sha256"), digest_for("cnf"), "producer CNF digest")

    execution = read_document(INPUT_PATHS["generator_execution"])
    for key, expected in (("command", GENERATOR_COMMAND), ("invocations", 1),
                          ("exit_code", 0), ("source_mutated_after_run", False)):
        equal(execution.get(key), expected, "actual producer execution " + key)
    for prefix, role in (
        ("source", "generator_source"), ("config", "generator_config"),
        ("claim", "generator_claim"), ("result", "generator_report"),
        ("geometry", "geometry"), ("cnf", "cnf"),
    ):
        equal(execution.get(prefix + "_path"), REPO_WORK + INPUT_PATHS[role],
              "actual execution path: " + prefix)
        equal(execution.get(prefix + "_sha256"), digest_for(role),
              "actual execution digest: " + prefix)
    need(type(execution.get("stdout_raw")) is str, "actual raw stdout")
    footer = parse_json(execution["stdout_raw"])
    equal(footer, execution.get("stdout_json"), "raw and parsed actual stdout")
    need(type(footer) is dict, "producer footer object")
    for key, expected in (
        ("complete", True), ("report_complete", True), ("within_budget", True),
        ("exit_code", 0), ("phase", "complete"), ("status", GENERATOR_STATUS),
        ("counts", COUNTS), ("strict_cnf_readback", True),
        ("source_sha256", digest_for("generator_source")),
        ("config_sha256", digest_for("generator_config")),
        ("claim_sha256", digest_for("generator_claim")),
        ("result_sha256", digest_for("generator_report")),
        ("geometry_sha256", digest_for("geometry")), ("cnf_sha256", digest_for("cnf")),
    ):
        equal(footer.get(key), expected, "actual terminal producer footer " + key)
    cpu = finite_nonnegative(
        footer.get("total_process_cpu_seconds_after_report_write_and_hash"),
        "actual producer after-report CPU")
    rss = integer(footer.get("peak_rss_bytes_after_report_write_and_hash"), 1,
                  LIMITS["rss_bytes"] - 1, "actual producer after-report RSS")
    need(cpu < LIMITS["cpu_seconds"], "actual producer after-report CPU budget")
    before_cpu = finite_nonnegative(
        report.get("total_process_cpu_seconds_before_report_write"),
        "producer pre-report CPU")
    before_rss = integer(report.get("peak_rss_bytes_before_report_write"), 1,
                         LIMITS["rss_bytes"] - 1, "producer pre-report RSS")
    need(before_cpu <= cpu and before_rss <= rss, "producer sampled resource monotonicity")
    guard()
    return bindings, report["cnf"]


def seven_points(basis):
    a, b, c = integer_list(basis, 3, 127, "seven-dimensional three-vector basis")
    points = sorted((a, b, c, a ^ b, a ^ c, b ^ c, a ^ b ^ c))
    need(points[0] != 0 and len(set(points)) == 7, "basis must have rank three")
    return tuple(points)


def point_mask(points):
    answer = 0
    for point in points:
        answer |= 1 << point
    return answer


def actual_block_lines(points, ambient_id):
    answer = []
    for first_index in range(7):
        first = points[first_index]
        for second_index in range(first_index + 1, 7):
            second = points[second_index]
            third = first ^ second
            if second < third:
                need(third in points, "saved basis span is XOR closed")
                answer.append(ambient_id[(first, second, third)])
    need(len(answer) == 7 and len(set(answer)) == 7, "seven actual block lines")
    return sorted(answer)


def independent_ambient_lines():
    lines = []
    for first in range(1, 128):
        for second in range(first + 1, 128):
            third = first ^ second
            if second < third:
                lines.append((first, second, third))
        if first % 16 == 0:
            guard()
    need(len(lines) == 2667, "complete independent ambient line count")
    return lines, {line: index + 1 for index, line in enumerate(lines)}


def independent_fixed_blocks():
    """Build kernel cosets directly, without the producer's basis enumerator."""
    result = []
    for label in range(1, 8):
        kernel = [value for value in range(8) if (label & value).bit_count() % 2 == 0]
        beta = next(value for value in range(1, 8)
                    if (label & value).bit_count() % 2 == 1)
        transformed = ((2 if label & 1 else 0) ^ (4 if label & 2 else 0)
                       ^ (3 if label & 4 else 0))
        entries = (
            ("double_neighbor", 0, 8 * (8 + label)),
            ("double_neighbor", 1, 8 * (8 + label) + beta),
            ("single_neighbor_eta_zero", None, 8 * transformed),
        )
        for kind, epsilon, translate in entries:
            points = tuple(sorted(value for value in
                                  kernel + [value ^ translate for value in kernel]
                                  if value != 0))
            need(len(points) == 7 and len(set(points)) == 7, "independent fixed block")
            result.append((label, kind, epsilon, points))
    return result


def geometry_replay(geometry, bindings):
    equal(geometry.get("schema_version"), 1, "geometry schema")
    equal(geometry.get("scope"), SCOPE, "geometry scope")
    equal(geometry.get("bindings"), bindings, "geometry bindings")
    equal(geometry.get("coordinates"), {
        "B_basis": [1, 2, 4], "P0": 4,
        "singer_basis_images": [3, 4, 1, 16, 32, 24, 64],
    }, "coordinate declaration")
    equal(geometry.get("policy"), GENERATOR_POLICY, "geometry policy")
    equal(geometry.get("counts"), COUNTS, "declared geometry counts")
    lines, ambient_id = independent_ambient_lines()
    saved_lines = geometry.get("ambient_lines")
    need(type(saved_lines) is list and len(saved_lines) == 2667, "saved ambient catalog")
    for identifier, points in enumerate(lines, 1):
        equal(saved_lines[identifier - 1], {
            "ambient_line_id": identifier, "points": list(points),
        }, "every ambient ID and actual line")

    fixed = independent_fixed_blocks()
    old35 = read_document("data/odd-cover-unselected-35.json")
    equal(old35.get("B_basis"), [1, 2, 4], "old certificate B")
    equal(old35.get("P0"), 4, "old certificate P0")
    need(type(old35.get("blocks")) is list and len(old35["blocks"]) == 35,
         "old certificate block list")
    saved_fixed = geometry.get("fixed_blocks")
    need(type(saved_fixed) is list and len(saved_fixed) == 21, "fixed block catalog")
    b_lines = [index + 1 for index, points in enumerate(lines) if points[-1] < 8]
    equal(geometry.get("B_line_ids"), b_lines, "all seven B-line IDs")
    need(len(b_lines) == 7, "seven B lines")
    multiplicity = {}
    fixed_line_sets = {}
    external_owner = {}
    fixed_masks = set()
    for identifier, (label, kind, epsilon, points) in enumerate(fixed, 1):
        item = saved_fixed[identifier - 1]
        need(type(item) is dict, "saved fixed block record")
        for key, expected in (
            ("fixed_block_id", identifier), ("label_a", label),
            ("kind", kind), ("epsilon", epsilon),
        ):
            equal(item.get(key), expected, "fixed block identity: " + key)
        equal(seven_points(item.get("basis")), points, "fixed block actual space")
        equal(seven_points(old35["blocks"][identifier - 1].get("basis")), points,
              "old certificate first twenty-one actual spaces")
        mask = point_mask(points)
        need(mask not in fixed_masks, "distinct fixed blocks")
        fixed_masks.add(mask)
        actual_lines = actual_block_lines(points, ambient_id)
        equal(item.get("ambient_line_ids"), actual_lines, "fixed block actual lines")
        fixed_line_sets[identifier] = set(actual_lines)
        for line_id in actual_lines:
            multiplicity[line_id] = multiplicity.get(line_id, 0) + 1
            if line_id not in b_lines:
                need(line_id not in external_owner, "fixed external line cannot repeat")
                external_owner[line_id] = identifier
    need(all(multiplicity.get(identifier) == 3 for identifier in b_lines),
         "each B line has multiplicity three")
    need(len(external_owner) == 126 and len(multiplicity) == 133,
         "exact fixed occupied line partition")
    equal(geometry.get("occupied_external_lines"), [
        {"ambient_line_id": identifier, "fixed_block_id": external_owner[identifier]}
        for identifier in sorted(external_owner)
    ], "all external occupied lines and owners")

    residual_ids = [identifier for identifier in range(1, 2668)
                    if identifier not in multiplicity]
    need(len(residual_ids) == 2534, "complete residual line set")
    row_for_line = {identifier: row + 1 for row, identifier in enumerate(residual_ids)}
    row_points, row_ranks, row_b_points = [], [], []
    for identifier in residual_ids:
        points = lines[identifier - 1]
        inside_b = [point for point in points if point < 8]
        projection = {point >> 3 for point in points}
        if inside_b:
            need(len(inside_b) == 1 and len(projection) == 2 and 0 in projection,
                 "actual rank-one residual line")
            rank, b_point = 1, inside_b[0]
        else:
            need(len(projection) == 3 and 0 not in projection,
                 "actual rank-two residual line")
            rank, b_point = 2, None
        row_points.append(list(points))
        row_ranks.append(rank)
        row_b_points.append(b_point)
    need(row_ranks.count(1) == 294 and row_ranks.count(2) == 2240,
         "actual residual rank partition")
    old_lift = read_document("data/odd-cover-unselected-lift.json")
    remaining_p0 = []
    for points, b_point in zip(row_points, row_b_points):
        if b_point == 4:
            outside = next(point for point in points if point >= 8)
            remaining_p0.append(4 * (outside >> 3) + (outside & 3))
    need(len(set(remaining_p0)) == 42, "forty-two independent P0 quotient points")
    equal(old_lift.get("remaining_points"), sorted(remaining_p0),
          "old remaining-point certificate, without its fourteen chosen lines")

    raw = geometry.get("raw_candidates")
    need(type(raw) is list and len(raw) == 11600, "complete saved raw candidate list")
    all_masks = set()
    raw_point_counts, accepted_point_counts = [0] * 8, [0] * 8
    raw_zero = accepted_zero = rejected = variable = 0
    variable_b_points = [None]
    row_supports = [[] for _ in residual_ids]
    for raw_id, item in enumerate(raw, 1):
        need(type(item) is dict, "raw candidate record")
        equal(item.get("raw_id"), raw_id, "continuous raw ID")
        points = seven_points(item.get("basis"))
        mask = point_mask(points)
        need(mask not in all_masks, "all saved raw spaces must be distinct")
        all_masks.add(mask)
        inside_b = [point for point in points if point < 8]
        need(len(inside_b) in (0, 1), "actual B-intersection dimension zero or one")
        b_point = inside_b[0] if inside_b else None
        kind = "point_kernel" if inside_b else "zero_kernel"
        equal(item.get("kind"), kind, "actual raw candidate kind")
        equal(item.get("B_intersection_point"), b_point, "actual raw B point")
        if b_point is None:
            raw_zero += 1
        else:
            raw_point_counts[b_point] += 1
        actual_lines = actual_block_lines(points, ambient_id)
        equal(item.get("ambient_line_ids"), actual_lines, "every raw candidate's seven lines")
        conflicts = [identifier for identifier in actual_lines if identifier in multiplicity]
        if conflicts:
            rejected += 1
            need(item.get("variable") is None and item.get("row_ids") is None,
                 "rejected raw record cannot carry an accepted variable or row")
            witness = item.get("rejection")
            need(type(witness) is dict and set(witness) == {"ambient_line_id", "fixed_block_id"},
                 "complete rejection witness")
            witness_line = integer(witness["ambient_line_id"], 1, 2667, "witness line ID")
            witness_fixed = integer(witness["fixed_block_id"], 1, 21, "witness fixed-block ID")
            need(witness_line in conflicts
                 and witness_line in fixed_line_sets[witness_fixed],
                 "rejection witness belongs to both actual blocks")
        else:
            variable += 1
            equal(item.get("variable"), variable, "continuous variable in accepted raw order")
            need(item.get("rejection") is None, "accepted record cannot carry a rejection")
            actual_rows = sorted(row_for_line[identifier] for identifier in actual_lines)
            equal(item.get("row_ids"), actual_rows, "every accepted column's seven residual rows")
            rank_one = sum(row_ranks[row - 1] == 1 for row in actual_rows)
            need(rank_one == (3 if b_point is not None else 0),
                 "each column has actual rank distribution three-plus-four or zero-plus-seven")
            if b_point is None:
                accepted_zero += 1
            else:
                accepted_point_counts[b_point] += 1
            variable_b_points.append(b_point)
            for row in actual_rows:
                row_supports[row - 1].append(variable)
        if raw_id % 64 == 0:
            guard()
    need(len(all_masks) == 11600 and raw_point_counts[1:] == [560] * 7
         and raw_zero == 7680, "distinct valid spaces attain the complete theoretical counts")
    need(accepted_point_counts[1:] == [178] * 7 and accepted_zero == 7680
         and rejected == 2674 and variable == 8926, "complete actual filter counts")

    saved_rows = geometry.get("residual_rows")
    need(type(saved_rows) is list and len(saved_rows) == 2534, "complete saved residual rows")
    for index, (identifier, support) in enumerate(zip(residual_ids, row_supports)):
        equal(saved_rows[index], {
            "row_id": index + 1, "ambient_line_id": identifier,
            "points": row_points[index], "projection_rank": row_ranks[index],
            "B_intersection_point": row_b_points[index], "variables": support,
        }, "every independently transposed residual row")
        need(bool(support) and len(support) == len(set(support)), "nonempty row with distinct variables")
        owners = [variable_b_points[value] for value in support]
        if row_ranks[index] == 1:
            need(len(support) <= 28
                 and all(owner == row_b_points[index] for owner in owners),
                 "rank-one actual owners and degree")
        else:
            point_owners = [owner for owner in owners if owner is not None]
            need(owners.count(None) == 24 and len(point_owners) <= 7
                 and len(set(point_owners)) == len(point_owners),
                 "rank-two twenty-four zero owners and at most one owner per B point")
    incidences = sum(len(support) for support in row_supports)
    actual_counts = {
        "raw_point": sum(raw_point_counts), "raw_zero": raw_zero,
        "point": sum(accepted_point_counts), "zero": accepted_zero,
        "variables": variable, "rows": len(row_supports),
        "rank1_rows": row_ranks.count(1), "rank2_rows": row_ranks.count(2),
        "incidences": incidences, "rejected": rejected,
    }
    equal(actual_counts, COUNTS, "all independently obtained counts")
    guard()
    return row_supports, {
        "counts": actual_counts, "raw_point_counts_by_P": raw_point_counts[1:],
        "accepted_point_counts_by_P": accepted_point_counts[1:],
        "ambient_lines_independently_reconstructed": True,
        "fixed_blocks_independently_reconstructed": True,
        "old_certificate_first_21_spaces_verified": True,
        "all_saved_candidate_bases_replayed": True,
        "all_raw_spaces_distinct": True,
        "raw_completeness_by_actual_intersection_and_theoretical_count": True,
        "all_acceptance_and_rejection_decisions_verified": True,
        "all_rejection_witnesses_verified": True,
        "complete_independent_row_column_transpose_verified": True,
        "candidate_parameter_semantics_certified": False,
        "candidate_order_annotation_semantics_certified": False,
    }


def literal_readback(row_supports, expected_digest, metadata):
    clauses = sum(1 + len(row) * (len(row) - 1) // 2 for row in row_supports)
    literals = sum(len(row) * len(row) for row in row_supports)
    need(clauses <= LIMITS["clause_count"] and literals <= LIMITS["literal_count"],
         "theoretical CNF size bounds")
    path = WORK / INPUT_PATHS["cnf"]
    need(path.stat().st_size <= LIMITS["cnf_bytes"], "actual CNF file-size budget")
    checksum = hashlib.sha256()
    clause_count = literal_count = byte_count = 0

    with path.open("rb") as stream:
        def read_line():
            nonlocal byte_count
            line = stream.readline(LIMITS["cnf_line_bytes"] + 1)
            need(0 < len(line) <= LIMITS["cnf_line_bytes"] and line.endswith(b"\n"),
                 "bounded complete canonical CNF line")
            byte_count += len(line)
            need(byte_count <= LIMITS["cnf_bytes"], "streamed CNF byte budget")
            checksum.update(line)
            return line

        header = read_line()
        need(header == ("p cnf 8926 " + str(clauses) + "\n").encode("ascii"),
             "exact independent DIMACS header")

        def read_literals(expected):
            nonlocal clause_count, literal_count
            fields = read_line().split(b" ")
            need(len(fields) == len(expected) + 1 and fields[-1] == b"0\n",
                 "one canonical clause with exactly one terminal zero")
            for token, wanted in zip(fields[:-1], expected):
                decoded = int(token)
                need(decoded == wanted and token == str(decoded).encode("ascii"),
                     "each signed integer literal and its canonical decimal bytes")
            clause_count += 1
            literal_count += len(expected)
            if clause_count % 4096 == 0:
                guard()

        for support in row_supports:
            read_literals(support)
            remaining = list(support)
            while len(remaining) > 1:
                left = remaining.pop(0)
                for right in remaining:
                    read_literals((-left, -right))
        need(stream.read(1) == b"", "exact CNF EOF with no extra assumptions or clauses")
    need(clause_count == clauses and literal_count == literals, "all actual CNF totals")
    equal(checksum.hexdigest(), expected_digest, "independent streamed CNF digest")
    actual = {
        "sha256": checksum.hexdigest(), "bytes": byte_count, "variables": 8926,
        "clauses": clause_count, "literals": literal_count, "auxiliary_variables": 0,
        "encoding": "row_order_alo_then_lex_pairwise_amo", "strict_readback": True,
    }
    equal(metadata, actual, "all producer CNF metadata against independent literal replay")
    guard()
    return actual


def main():
    need(sys.argv[1:] == ["--check"], "only Root's one prepared --check invocation is defined")
    reserved = {name: WORK / relative for name, relative in OUTPUTS.items()}
    need(not any(path.exists() or path.is_symlink() for path in reserved.values()),
         "preserve every reserved review output; no retry or overwrite")
    resource.setrlimit(resource.RLIMIT_CPU, (5, 5))

    def stop(*_):
        raise BudgetStop("absolute CPU signal guard")

    signal.signal(signal.SIGPROF, stop)
    signal.setitimer(signal.ITIMER_PROF,
                     max(0.001, LIMITS["early_cpu_seconds"] - time.process_time()))
    wall_start = time.monotonic()
    source_hash = file_digest(SOURCE, LIMITS["other_input_bytes"])
    config_hash = file_digest(CONFIG, LIMITS["other_input_bytes"])
    config = read_document(CONFIG.name)
    pins = preparation(config, source_hash)
    claim = {
        "schema_version": 1, "scope": SCOPE, "status": "STARTED_NOT_ACCEPTED",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "source_sha256": source_hash, "config_sha256": config_hash,
        "input_sha256": pins, "outputs": OUTPUTS, "limits": LIMITS,
        "policy": REVIEW_POLICY,
    }
    claim_hash = save_exclusive(reserved["claim"], claim)
    report = {
        "schema_version": 1, "scope": SCOPE, "complete": False, "verdict": "INCOMPLETE",
        "phase": "initial_input_hashes", "source_sha256": source_hash,
        "config_sha256": config_hash, "claim_sha256": claim_hash,
        "input_sha256": pins, "limits": LIMITS, "policy": REVIEW_POLICY,
        "model_equivalence_certified": False, "sat_status": None,
        "global_nonexistence_claimed": False,
    }
    try:
        check_all_input_hashes(pins)
        report["phase"] = "actual_producer_execution_chain"
        bindings, producer_cnf = producer_chain(pins)
        report["producer_actual_execution_chain_verified"] = True
        report["phase"] = "independent_original_geometry"
        geometry = read_document(INPUT_PATHS["geometry"])
        equal(geometry.get("cnf"), producer_cnf, "geometry and producer-report CNF binding")
        rows, geometry_result = geometry_replay(geometry, bindings)
        del geometry
        report["geometry_review"] = geometry_result
        report["phase"] = "independent_complete_cnf_literal_readback"
        report["cnf_review"] = literal_readback(rows, pins[INPUT_PATHS["cnf"]], producer_cnf)
        del rows
        report["phase"] = "terminal_binding_check"
        check_all_input_hashes(pins)
        equal(file_digest(SOURCE, LIMITS["other_input_bytes"]), source_hash,
              "review source unchanged")
        equal(file_digest(CONFIG, LIMITS["other_input_bytes"]), config_hash,
              "review configuration unchanged")
        equal(file_digest(reserved["claim"], LIMITS["other_input_bytes"]), claim_hash,
              "exclusive review claim unchanged")
        children = resource.getrusage(resource.RUSAGE_CHILDREN)
        need(children.ru_utime == 0 and children.ru_stime == 0, "no child CPU usage")
        guard()
        report.update(complete=True, verdict="PASS", phase="complete",
                      input_binding_unchanged_at_end=True,
                      model_equivalence_certified=True,
                      no_child_resource_usage=True)
    except BudgetStop as error:
        report.update(complete=False, verdict="INCOMPLETE", stop_reason=str(error))
    except Exception as error:
        report.update(complete=False, verdict="NOT_ACCEPTED", exception=repr(error))
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)

    report.update(total_process_cpu_seconds_before_report_write=time.process_time(),
                  peak_rss_bytes_before_report_write=peak_rss(),
                  internal_wall_seconds_before_report_write=time.monotonic() - wall_start)
    # Spend only the reserved finish allowance here; retain RLIMIT_CPU through exit.
    result_hash = save_exclusive(reserved["result"], report, use_early_guard=False)
    cpu, rss = time.process_time(), peak_rss()
    within = cpu < LIMITS["cpu_seconds"] and rss < LIMITS["rss_bytes"]
    accepted = report["complete"] and within
    footer = {
        "complete": accepted, "report_complete": report["complete"],
        "within_budget": within, "exit_code": 0 if accepted else 1,
        "verdict": "PASS" if accepted else "NOT_ACCEPTED",
        "model_equivalence_certified": accepted, "scope": SCOPE,
        "source_sha256": source_hash, "config_sha256": config_hash,
        "claim_sha256": claim_hash, "result_sha256": result_hash,
        "total_process_cpu_seconds_after_report_write_and_hash": cpu,
        "peak_rss_bytes_after_report_write_and_hash": rss,
        "measurement_scope": (
            "Absolute process CPU includes interpreter startup, imports, all input hashes, "
            "independent ambient/fixed geometry, every saved-basis replay, full CNF literal "
            "readback, final bindings, report write and hash; excludes this footer "
            "serialization and printing. No child is launched. Root records these "
            "after-report CPU/RSS samples and the actual exit; no external terminal "
            "CPU/RSS measurement is claimed. The hard CPU limit remains active through exit."
        ),
    }
    print(json.dumps(footer, sort_keys=True, allow_nan=False), flush=True)
    return footer["exit_code"]


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ReviewFailure, BudgetStop, OSError, ValueError) as error:
        signal.setitimer(signal.ITIMER_PROF, 0)
        print(json.dumps({
            "complete": False, "report_complete": False, "within_budget": False,
            "verdict": "NOT_ACCEPTED", "phase": "preflight_or_output_failure",
            "error": str(error), "exit_code": 2,
        }, sort_keys=True), flush=True)
        raise SystemExit(2)
