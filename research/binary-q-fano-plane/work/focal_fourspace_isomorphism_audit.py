"""Independent, bounded audit of the saved focal four-space group action.

Read the frozen catalog and action report only. Rebind every block to catalog
coordinates, generate the matrix group and state orbits by breadth-first search,
and reconstruct every saved representative star. No producer imports, solver,
local-spread enumeration, or enumeration of complete sections is used.
"""

from __future__ import annotations

import argparse
from collections import Counter, deque
import hashlib
from itertools import combinations
import json
from pathlib import Path
import resource
import signal
import sys
from time import monotonic, process_time


CPU_LIMIT = 1.0
CPU_GUARD = 0.80
MEMORY_LIMIT = 100_000_000
MAX_INPUT_BYTES = 2_000_000
CATALOG_SHA256 = "8a131cf39163ba5c0580d154193be10c3e9dd9cdbbe2839fcb48b76d0f54c457"
ACTION_SHA256 = "fb64306d9a16848c3c67b1e01ecdd8d9941a13c4c1d8e7564da16228a2a58334"
ACTION_SOURCE_SHA256 = "2f9f667d4c90727d44ac34cf79af51111664066375ff7c95b3224b2ae95ae3c3"
IDENTITY = (1, 2, 4, 8, 16, 32)
POINTS = (4, 5, 6, 7)
NORMALS = (8, 24, 40, 56)
GENERATORS = (
    ("kernel_s_r1", (1, 2, 4, 9, 16, 37)),
    ("kernel_s_r2", (1, 2, 4, 10, 22, 32)),
    ("kernel_s_u", (1, 2, 4, 12, 18, 35)),
    ("kernel_kappa", (1, 2, 4, 8, 17, 34)),
    ("swap_R_basis", (2, 1, 4, 8, 32, 16)),
    ("cycle_R_nonzero_points", (2, 3, 4, 8, 32, 48)),
    ("translate_P_r1", (1, 2, 5, 8, 16, 40)),
    ("translate_P_r2", (1, 2, 6, 8, 24, 32)),
)


class AuditFailure(Exception):
    pass


class AuditLimit(Exception):
    pass


def require(condition, message):
    if not condition:
        raise AuditFailure(message)


def peak_memory():
    scale = 1 if sys.platform == "darwin" else 1024
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * scale


def guard():
    if process_time() >= CPU_GUARD:
        raise AuditLimit("CPU guard reached; remaining time reserved for output")
    if peak_memory() >= MEMORY_LIMIT:
        raise AuditLimit("RSS guard reached")


def space(vectors):
    """Build a subspace as an XOR-closed set, without row reduction."""
    result = {0}
    for vector in vectors:
        require(type(vector) is int and 0 <= vector < 64, "Invalid ambient vector")
        if vector not in result:
            result.update(old ^ vector for old in tuple(result))
    return frozenset(result)


def small_rank(vectors):
    """Rank of bit vectors, independently via the size of their XOR span."""
    return len(space(vectors)).bit_length() - 1


def independent_basis(points):
    chosen = []
    generated = {0}
    for point in sorted(points):
        if point not in generated:
            chosen.append(point)
            generated.update(old ^ point for old in tuple(generated))
    return chosen


def point_table(columns):
    require(len(columns) == 6, "A linear map must have six columns")
    require(all(type(v) is int and 0 < v < 64 for v in columns), "Invalid matrix column")
    values = [0] * 64
    for vector in range(1, 64):
        bit = vector & -vector
        values[vector] = values[vector ^ bit] ^ columns[bit.bit_length() - 1]
    require(len(set(values)) == 64, "Singular matrix in group evidence")
    return tuple(values)


def permutation(values, size, label):
    require(len(values) == size and sorted(values) == list(range(size)),
            f"Invalid permutation: {label}")


def lines_of(points):
    """Use vector addition to recover the seven original lines of a block."""
    members = set(points)
    return frozenset((a, b, a ^ b) for a, b in combinations(sorted(members), 2)
                     if b < (a ^ b) and (a ^ b) in members)


def cycle_type(mapping):
    unseen = set(range(len(mapping)))
    lengths = []
    while unseen:
        current = min(unseen)
        length = 0
        while current in unseen:
            unseen.remove(current)
            length += 1
            current = mapping[current]
        lengths.append(length)
    return tuple(sorted(lengths))


def read_bound_json(path, expected_hash):
    require(path.stat().st_size <= MAX_INPUT_BYTES, "Input exceeds audit size bound")
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    require(digest == expected_hash, f"Input hash mismatch: {path.name}")
    return json.loads(raw), {"path": str(path), "bytes": len(raw), "sha256": digest}


def audit(catalog, report, result):
    result["stage"] = "input_contract"
    require(catalog.get("complete") is True and catalog.get("status") == "complete_nonzero",
            "Frozen catalog is not a completed nonzero catalog")
    require(report.get("complete") is True and report.get("status") == "verified",
            "Action report is not complete")
    require(report["input_sha256"] == CATALOG_SHA256
            and report["expected_frozen_input_sha256"] == CATALOG_SHA256,
            "Action report is not bound to the frozen catalog")
    require(report["input_bytes"] == result["inputs"]["catalog"]["bytes"],
            "Catalog byte count differs")
    require(report["catalog_source_sha256_recorded"] == catalog["source_sha256"],
            "Recorded catalog producer hashes differ")
    require(report["source_sha256"] == ACTION_SOURCE_SHA256 and report["source_bytes"] == 30629,
            "Unexpected recorded action producer")
    for field in ("solver_called", "previous_checker_imported", "catalog_generation_performed",
                  "whole_GL_search_performed", "all_144_sections_materialized"):
        require(report.get(field) is False, f"Unexpected action scope flag: {field}")
    require(tuple(catalog["point_order"]) == POINTS == tuple(report["point_order"]),
            "Point orders differ")
    require(tuple(catalog["hyperplane_normal_order"]) == NORMALS
            == tuple(report["hyperplane_normal_order"]), "Hyperplane orders differ")
    require(catalog["J_basis"] == [1, 2, 4, 8]
            and catalog["B0_basis"] == [1, 2, 4] and catalog["R_basis"] == [1, 2],
            "Unexpected coordinate flag")
    guard()

    result["stage"] = "catalog_coordinate_binding"
    line_index = {}
    for index, item in enumerate(catalog["line_catalog"]):
        points = tuple(sorted(space(item["basis"]) - {0}))
        require(len(item["basis"]) == 2 and len(points) == 3,
                "Malformed catalog original line")
        require(list(points) == item["nonzero_points"], "Catalog line point list differs")
        require(points not in line_index, "Duplicate catalog original line")
        line_index[points] = index
    require(len(line_index) == 651, "Original line catalog is not complete")

    def catalog_block(item):
        basis = tuple(item["construction_basis"])
        points = tuple(sorted(space(basis) - {0}))
        require(len(basis) == 3 and len(points) == 7, "Catalog block is not three-dimensional")
        require(list(points) == item["nonzero_points"], "Catalog block point list differs")
        require(space(item["rref_basis"]) == frozenset((0, *points)),
                "Catalog alternate block basis differs")
        block_lines = lines_of(points)
        require(len(block_lines) == 7, "Block does not contain seven lines")
        require(sorted(line_index[line] for line in block_lines) == item["line_indices"],
                "Catalog block original-line indices differ")
        return basis, points, block_lines

    pool = []
    pool_by_points = {}
    origins = []

    def bind(item, origin):
        basis, points, block_lines = catalog_block(item)
        if points not in pool_by_points:
            pool_by_points[points] = len(pool)
            pool.append((basis, points, block_lines))
            origins.append(origin)
        return pool_by_points[points]

    core_ids = [bind(item, {"kind": "core", "index": index})
                for index, item in enumerate(catalog["canonical_core_blocks"])]
    require(len(core_ids) == len(set(core_ids)) == 29, "Core does not have 29 distinct blocks")
    require(core_ids == report["core_block_ids"], "Core binding differs")
    core_lines = [line for block_id in core_ids for line in pool[block_id][2]]
    require(len(core_lines) == len(set(core_lines)) == 203, "Core repeats an original line")

    edges = {}
    for edge in catalog["edges"]:
        key = (edge["row"], edge["column"])
        require(key not in edges and all(0 <= index < 4 for index in key), "Bad catalog edge")
        row, column = key
        require(edge["point"] == POINTS[row] and edge["hyperplane_normal"] == NORMALS[column],
                "Catalog edge coordinate binding differs")
        require(space(edge["hyperplane_basis"])
                == frozenset(v for v in range(64) if not ((v & NORMALS[column]).bit_count() & 1)),
                "Catalog hyperplane basis differs")
        legal = [i for i, option in enumerate(edge["options"]) if option["legal"]]
        require(legal == edge["legal_option_indices"] and len(edge["options"]) == 8,
                "Catalog legal option list differs")
        require(len(legal) == edge["weight"], "Catalog edge weight differs")
        edges[key] = edge
    require(len(edges) == 16, "Catalog lacks an edge")
    weights = [[edges[row, column]["weight"] for column in range(4)] for row in range(4)]
    require(weights == catalog["weight_matrix"] == report["weight_matrix"], "Weight matrices differ")
    require(all(sorted(row) == [0, 2, 2, 2] for row in weights), "Unexpected edge weights")
    forbidden = [row.index(0) for row in weights]
    permutation(forbidden, 4, "forbidden pairing")
    inverse_forbidden = [forbidden.index(column) for column in range(4)]
    require(forbidden == report["forbidden_column_by_row"]
            and inverse_forbidden == report["zero_pair_inverse_by_column"],
            "Forbidden pairing differs")
    legal_edges = sorted(key for key, edge in edges.items() if edge["weight"])
    require([list(key) for key in legal_edges] == report["legal_edge_order"], "Legal edge order differs")
    edge_index = {key: index for index, key in enumerate(legal_edges)}

    options = []
    option_by_coordinates = {}
    for row, column in legal_edges:
        edge = edges[row, column]
        for bit, option_index in enumerate(edge["legal_option_indices"]):
            option = edge["options"][option_index]
            block_ids = []
            for local_index in option["local_block_indices"]:
                item = edge["available_complement_blocks"][local_index]
                block_id = bind(item, {"kind": "legal_option", "row": row, "column": column,
                                       "catalog_option_index": option_index,
                                       "local_block_index": local_index})
                require(set(pool[block_id][1]) & set(range(1, 16)) == {POINTS[row]},
                        "Legal option block has wrong intersection with J")
                require(all(not ((point & NORMALS[column]).bit_count() & 1)
                            for point in pool[block_id][1]),
                        "Legal option block is outside its catalog hyperplane")
                block_ids.append(block_id)
            require(len(block_ids) == len(set(block_ids)) == 4, "Legal option has wrong block count")
            local_lines = [line for block_id in block_ids for line in pool[block_id][2]]
            require(len(set(local_lines)) == 28 and not set(local_lines) & set(core_lines),
                    "Legal option is incompatible with core or itself")
            require(option["conflicts"] == [], "Legal catalog option has conflicts")
            record = {"row": row, "column": column, "binary_choice": bit,
                      "catalog_option_index": option_index, "block_ids": block_ids}
            option_by_coordinates[row, column, bit] = len(options)
            options.append(record)
    require(options == report["legal_options"] and len(options) == 24, "Legal options differ")
    require(len(pool) == 125 == len(report["raw_block_pool"]), "Raw block pool size differs")
    for index, saved in enumerate(report["raw_block_pool"]):
        basis, points, unused_lines = pool[index]
        require(saved["construction_basis"] == list(basis) and saved["first_origin"] == origins[index],
                "Raw pool is not rebound to its catalog origin")
        require(tuple(sorted(space(saved["construction_basis"]) - {0})) == points
                and saved["nonzero_points"] == list(points), "Raw pool coordinate evidence differs")
    option_members = [frozenset(option["block_ids"]) for option in options]
    require(len(set().union(*option_members)) == 96,
            "Option encodings are not disjoint on their new blocks")
    option_by_members = {members: index for index, members in enumerate(option_members)}
    require(len(option_by_members) == 24, "Duplicate option block sets")
    result["catalog_binding"] = {"original_lines": 651, "core_blocks": 29,
                                 "raw_pool_blocks": 125, "legal_options": 24,
                                 "encoding_injectivity_from_disjoint_option_blocks": True}
    guard()

    result["stage"] = "raw_generator_actions"
    saved_generators = report["generators"]
    require(len(saved_generators) == 8, "Wrong generator count")
    generator_tables = []
    option_actions = []
    hyperplanes = [frozenset(v for v in range(64) if not ((v & normal).bit_count() & 1))
                   for normal in NORMALS]
    hyperplane_index = {points: index for index, points in enumerate(hyperplanes)}
    for generator_index, (label, columns) in enumerate(GENERATORS):
        saved = saved_generators[generator_index]
        require(saved["label"] == label and tuple(saved["basis_images"]) == columns,
                "Saved generator differs from the proved generator")
        values = point_table(columns)
        generator_tables.append(values)
        require(list(values) == saved["point_images_by_vectors_0_to_63"], "Generator point action differs")
        rows = [POINTS.index(values[point]) for point in POINTS]
        columns_action = [hyperplane_index[frozenset(values[v] for v in plane)]
                          for plane in hyperplanes]
        require(rows == saved["row_permutation"] and columns_action == saved["column_permutation"],
                "Generator point/hyperplane action differs")
        block_action = [pool_by_points[tuple(sorted(values[v] for v in points))]
                        for unused_basis, points, unused_lines in pool]
        permutation(block_action, len(pool), "raw block action")
        require(block_action == saved["raw_pool_block_permutation"], "Raw block permutation differs")
        core_action = [core_ids.index(block_action[block_id]) for block_id in core_ids]
        require(core_action == saved["core_block_permutation"], "Core permutation differs")
        option_action = [option_by_members[frozenset(block_action[block_id] for block_id in members)]
                         for members in option_members]
        permutation(option_action, 24, "option action")
        require(option_action == saved["legal_option_permutation"], "Raw option action differs")
        option_actions.append(option_action)
        edge_action = []
        for row, column in legal_edges:
            images = [options[option_action[option_by_coordinates[row, column, bit]]]
                      for bit in (0, 1)]
            require(all((item["row"], item["column"]) == (rows[row], columns_action[column])
                        for item in images), "Option action disagrees with geometric edge action")
            edge_action.append(edge_index[rows[row], columns_action[column]])
        require(edge_action == saved["legal_edge_permutation"], "Edge action differs")
    result["raw_action_comparisons"] = {"generators": 8, "point_images": 8 * 64,
                                       "block_images": 8 * len(pool), "option_images": 8 * 24}
    guard()

    result["stage"] = "matrix_group_bfs"
    group_queue = deque([IDENTITY])
    generated = {IDENTITY: (None, None)}
    while group_queue:
        old = group_queue.popleft()
        for generator_index, values in enumerate(generator_tables):
            new = tuple(values[v] for v in old)
            if new not in generated:
                require(len(generated) < 384, "Generated group exceeds the certified order")
                generated[new] = (old, generator_index)
                group_queue.append(new)
        if len(generated) % 32 == 0:
            guard()
    saved_group = [tuple(columns) for columns in report["group_basis_images"]]
    require(len(saved_group) == len(set(saved_group)) == 384 == len(generated),
            "Group does not have 384 distinct matrices")
    require(set(saved_group) == set(generated), "Saved matrices differ from independently generated group")
    group_index = {columns: index for index, columns in enumerate(saved_group)}
    require(IDENTITY in group_index and all(columns in group_index for label, columns in GENERATORS),
            "Saved group lacks identity or a generator")
    closure = report["closure_left_generator_actions"]
    require(len(closure) == 8 and all(len(row) == 384 for row in closure), "Malformed closure evidence")
    point_actions = []
    for index, columns in enumerate(saved_group):
        values = point_table(columns)
        point_actions.append([POINTS.index(values[p]) for p in POINTS])
        for generator_index, table in enumerate(generator_tables):
            target = group_index[tuple(table[v] for v in columns)]
            require(target == closure[generator_index][index], "Saved left-closure witness differs")
    require(point_actions == report["group_point_permutations"], "Saved group point action differs")
    kernel_indices = [index for index, action in enumerate(point_actions) if action == list(range(4))]
    require(len(set(map(tuple, point_actions))) == 24 == report["point_action_order"],
            "Wrong point action image")
    require(len(kernel_indices) == 16 == report["point_action_kernel_order"]
            and kernel_indices == report["point_action_kernel_indices"], "Wrong point action kernel")
    require(report["generated_subgroup_order"] == 384, "Wrong recorded generated group order")
    result["matrix_group"] = {
        "order": 384, "left_closure_comparisons": 8 * 384,
        "point_action_order": 24, "point_action_kernel_order": 16,
        "bfs_membership_witnesses": [
            {"saved_group_index": group_index[columns],
             "parent_saved_group_index": None if parent is None else group_index[parent],
             "left_generator_index": generator_index}
            for columns, (parent, generator_index) in generated.items()],
    }
    guard()

    result["stage"] = "kernel_formula_and_matching"
    flip_matrix = [[] for unused in range(4)]
    for row, column in legal_edges:
        r = POINTS[row] ^ 4
        other_r = POINTS[inverse_forbidden[column]] ^ 4
        difference = r ^ other_r
        ca, cb = difference & 1, (difference >> 1) & 1
        a, b = r & 1, (r >> 1) & 1
        theoretical = (cb, ca, (ca & b) ^ (cb & a), 0)
        for generator_index in range(4):
            image_zero = options[option_actions[generator_index][option_by_coordinates[row, column, 0]]]
            image_one = options[option_actions[generator_index][option_by_coordinates[row, column, 1]]]
            require((image_zero["row"], image_zero["column"]) == (row, column)
                    == (image_one["row"], image_one["column"]), "Kernel moves a legal edge")
            flip = image_zero["binary_choice"]
            require(flip == theoretical[generator_index]
                    and image_one["binary_choice"] == (flip ^ 1), "Kernel flip contradicts proved formula")
            flip_matrix[generator_index].append(flip)
    require(flip_matrix == report["kernel_generator_by_legal_edge_flip_matrix"], "Saved flip matrix differs")

    matchings = []

    def extend_matching(prefix):
        if len(prefix) == 4:
            matchings.append(tuple(prefix))
            return
        row = len(prefix)
        for column in range(4):
            if column not in prefix and weights[row][column]:
                extend_matching(prefix + [column])

    extend_matching([])
    require(len(matchings) == 9 == len(report["matchings"]), "Wrong matching count")
    matching_types = []
    matching_audits = []
    for index, assignment in enumerate(matchings):
        saved = report["matchings"][index]
        require(list(assignment) == saved["column_assignment"], "Matching ordering differs")
        relative = tuple(inverse_forbidden[column] for column in assignment)
        permutation(relative, 4, "relative matching")
        require(all(relative[row] != row for row in range(4)), "Matching has forbidden fixed point")
        kind = cycle_type(relative)
        require(kind in ((2, 2), (4,)), "Unexpected derangement type")
        matching_types.append(kind)
        matrix = [[flip_matrix[g][edge_index[row, column]] for row, column in enumerate(assignment)]
                  for g in range(4)]
        rank = small_rank(sum(bit << i for i, bit in enumerate(row)) for row in matrix)
        expected_rank = 2 if kind == (2, 2) else 3
        require(saved["relative_derangement"] == list(relative)
                and saved["cycle_lengths"] == list(kind)
                and saved["kernel_flip_matrix"] == matrix, "Matching evidence differs")
        require(rank == expected_rank == saved["kernel_flip_rank"]
                == saved["theoretical_kernel_flip_rank"], "Matching kernel rank differs")
        require(saved["kernel_option_orbit_size_from_flips"] == 1 << rank,
                "Saved kernel orbit size differs")
        matching_audits.append({"column_assignment": list(assignment), "cycle_type": list(kind),
                                "independent_kernel_rank": rank})
    result["kernel_flip_matrix"] = flip_matrix
    result["matching_audit"] = matching_audits
    guard()

    result["stage"] = "state_action_and_orbit_bfs"
    states = []
    encodings = []
    for matching_index, assignment in enumerate(matchings):
        for word in range(16):
            bits = tuple((word >> (3 - row)) & 1 for row in range(4))
            states.append(tuple(option_by_coordinates[row, column, bits[row]]
                                for row, column in enumerate(assignment)))
            encodings.append({"matching_index": matching_index, "option_bits_by_row": list(bits)})
    require(encodings == report["state_encodings"], "Saved state encodings differ")
    state_index = {state: index for index, state in enumerate(states)}
    require(len(state_index) == 144 == report["state_count"], "Wrong state count")
    transitions = []
    for action in option_actions:
        images = []
        for state in states:
            new = [None] * 4
            for option_index in state:
                target = action[option_index]
                row = options[target]["row"]
                require(new[row] is None, "State action repeats a row")
                new[row] = target
            images.append(state_index[tuple(new)])
        permutation(images, 144, "state action")
        transitions.append(images)
    require(transitions == report["generator_state_permutations"], "Saved state action differs from raw option action")

    remaining = set(range(144))
    components = []
    orbit_by_state = {}
    state_bfs_witnesses = []
    while remaining:
        start = min(remaining)
        queue = deque([start])
        reached = {start}
        state_bfs_witnesses.append({"state": start, "parent": None, "generator": None})
        while queue:
            old = queue.popleft()
            for generator_index, action in enumerate(transitions):
                new = action[old]
                if new not in reached:
                    reached.add(new)
                    queue.append(new)
                    state_bfs_witnesses.append({"state": new, "parent": old,
                                                "generator": generator_index})
        require(reached <= remaining, "BFS components overlap")
        remaining.difference_update(reached)
        component = frozenset(reached)
        for state in component:
            orbit_by_state[state] = len(components)
        components.append(component)
    saved_orbits = report["orbits"]
    require(len(saved_orbits) == len(components) == report["orbit_count"], "Orbit counts differ")
    require(1 <= len(components) <= 6, "Representative bound exceeds the proved limit")
    by_members = {}
    for saved in saved_orbits:
        members = frozenset(saved["state_indices"])
        require(len(members) == len(saved["state_indices"]) == saved["size"], "Malformed orbit record")
        require(members not in by_members, "Duplicate orbit record")
        require(saved["representative_state_index"] in members, "Representative is outside saved orbit")
        kinds = sorted({matching_types[encodings[state]["matching_index"]] for state in members})
        require(saved["matching_cycle_types"] == [list(kind) for kind in kinds]
                and len(kinds) == 1, "Saved orbit mixes matching types")
        by_members[members] = saved
    require(set(by_members) == set(components), "BFS orbit partition differs from saved partition")
    sizes = sorted(len(component) for component in components)
    require(sizes == report["orbit_sizes"], "Saved orbit sizes differ")
    result["state_action"] = {"state_count": 144, "transition_comparisons": 8 * 144,
                              "algorithm": "breadth-first search on the independently reconstructed option action",
                              "bfs_membership_witnesses": state_bfs_witnesses}
    result["orbits"] = [{"state_indices": sorted(component), "size": len(component),
                         "cycle_type": list(matching_types[encodings[min(component)]["matching_index"]])}
                        for component in components]
    result["orbit_count"] = len(components)
    result["orbit_sizes"] = sizes
    guard()

    result["stage"] = "representative_raw_geometry"
    representatives = report["representatives"]
    require(len(representatives) == len(components) == report["representatives_materialized"],
            "Not one representative per actual orbit")
    expected_representatives = {saved["representative_state_index"] for saved in saved_orbits}
    require({item["state_index"] for item in representatives} == expected_representatives,
            "Representative state list differs from orbit evidence")
    seen_orbits = set()
    representative_audits = []
    total_star_records = 0
    star_rank_counts = Counter()
    for saved in representatives:
        index = saved["state_index"]
        orbit_index = orbit_by_state[index]
        require(orbit_index not in seen_orbits, "Two representatives come from the same orbit")
        seen_orbits.add(orbit_index)
        require(saved["orbit_size"] == len(components[orbit_index]), "Representative orbit size differs")
        require(saved["matching_cycle_type"] == list(matching_types[encodings[index]["matching_index"]]),
                "Representative matching type differs")
        expected_ids = set(core_ids)
        for option_index in states[index]:
            expected_ids.update(option_members[option_index])
        block_ids = saved["block_ids"]
        require(len(block_ids) == len(set(block_ids)) == len(expected_ids) == 45
                and set(block_ids) == expected_ids, "Representative is not the encoded 45-block section")
        blocks = [pool[block_id] for block_id in block_ids]
        owners = {}
        for position, (basis, points, unused_lines) in enumerate(blocks):
            require(tuple(sorted(space(basis) - {0})) == points, "Representative basis reconstruction failed")
            for line in lines_of(points):
                require(line not in owners, "Representative blocks repeat an original line")
                owners[line] = position
        degrees = Counter(point for unused_basis, points, unused_lines in blocks for point in points)
        require(len(owners) == 315 == saved["covered_line_count"]
                and 651 - len(owners) == saved["uncovered_line_count"], "Representative line counts differ")
        require(all(degrees[point] == 5 for point in range(1, 64)), "Representative is not point-five-regular")
        star_records = {item["point"]: item for item in saved["point_star_records"]}
        require(len(star_records) == len(saved["point_star_records"]) == 63
                and set(star_records) == set(range(1, 64)), "Missing or duplicated point-star record")
        focal_points = []
        audited_stars = []
        for point in range(1, 64):
            old = star_records[point]
            positions = [position for position, block in enumerate(blocks) if point in block[1]]
            require(len(positions) == 5 and old["star_block_positions"] == positions,
                    "Saved point star omits or changes a containing block")
            actual_span = space(vector for position in positions for vector in blocks[position][0])
            rank = len(actual_span).bit_length() - 1
            require(rank in (5, 6), "Unexpected star span dimension")
            require(old["span_rank"] == rank and len(old["span_basis"]) == rank
                    and space(old["span_basis"]) == actual_span, "Saved star span basis/rank differs")
            focal = rank == 5
            require(old["focal"] is focal, "Saved focal flag differs from raw star span")
            if focal:
                focal_points.append(point)
            star_rank_counts[rank] += 1
            total_star_records += 1
            audited_stars.append({"point": point, "star_block_positions": positions,
                                   "independent_span_basis": independent_basis(actual_span),
                                   "span_rank": rank, "focal": focal,
                                   "saved_span_basis_verified": True})
        require(focal_points == list(range(1, 16)) == saved["focal_points"]
                and saved["focal_point_count"] == 15, "Representative has a different full focal set")
        require(len(saved["focal_span_basis"]) == 4
                and space(saved["focal_span_basis"]) == space(focal_points) == space(catalog["J_basis"]),
                "Saved focal span differs")
        require(saved["specified_J_all_focal"] is True
                and saved["focal_points_equal_specified_J"] is True, "Saved J focal flags differ")
        representative_audits.append({"state_index": index, "orbit_size": len(components[orbit_index]),
                                      "block_ids": block_ids,
                                      "covered_original_line_indices": sorted(line_index[line] for line in owners),
                                      "point_degrees_1_to_63": [degrees[p] for p in range(1, 64)],
                                      "focal_points": focal_points, "point_star_checks": audited_stars})
        guard()
    require(total_star_records == 63 * len(representatives) == report["representative_star_count"],
            "Total representative star count differs")
    result["representatives"] = representative_audits
    result["representative_count"] = len(representatives)
    result["point_star_records_verified"] = total_star_records
    result["star_span_rank_counts"] = dict(sorted(star_rank_counts.items()))
    result["scope"] = (
        "Independent coordinate audit of the saved 384-matrix group, all raw generator actions, "
        "the 144-state orbit partition, and every saved representative star. Full GL identification "
        "continues to use the separate stabilizer upper-bound and unique-focal-four-space proofs.")
    guard()
    result["stage"] = "finished"
    result["complete"] = True
    result["status"] = "verified"


def main():
    base = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path,
                        help="Fresh audit JSON path; never overwrite an existing file")
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError("Audit output must be a fresh path")
    started = monotonic()
    own_source = Path(__file__).read_bytes()
    result = {"complete": False, "status": "incomplete", "stage": "load_inputs",
              "source_sha256": hashlib.sha256(own_source).hexdigest(), "source_bytes": len(own_source),
              "cpu_limit_seconds": CPU_LIMIT, "cpu_guard_seconds": CPU_GUARD,
              "memory_limit_bytes": MEMORY_LIMIT, "solver_called": False,
              "producer_or_checker_imported": False, "catalog_generation_performed": False,
              "whole_GL_search_performed": False, "all_144_raw_sections_materialized": False,
              "recorded_action_producer_source_sha256": ACTION_SOURCE_SHA256,
              "python_version": sys.version}

    def timed_out(*unused):
        raise AuditLimit("CPU alarm reached")

    signal.signal(signal.SIGPROF, timed_out)
    try:
        signal.setitimer(signal.ITIMER_PROF, max(0.001, CPU_GUARD - process_time()))
        catalog, catalog_info = read_bound_json(base / "data" / "focal-fourspace-completion-catalog.json",
                                                CATALOG_SHA256)
        report, report_info = read_bound_json(base / "data" / "focal-fourspace-isomorphism-review.json",
                                              ACTION_SHA256)
        result["inputs"] = {"catalog": catalog_info, "action_report": report_info}
        result["recorded_catalog_producer_source_sha256"] = catalog["source_sha256"]
        audit(catalog, report, result)
        guard()
        result["cpu_seconds_before_serialization"] = process_time()
        result["wall_seconds_before_serialization"] = monotonic() - started
        result["peak_rss_bytes_before_serialization"] = peak_memory()
        encoded = json.dumps(result, indent=2, sort_keys=True) + "\n"
        guard()
    except Exception as error:
        result["complete"] = False
        result["status"] = "incomplete_or_failed"
        result["error_type"] = type(error).__name__
        result["error"] = str(error)
        signal.setitimer(signal.ITIMER_PROF, 0)
        result["cpu_seconds_before_failure_write"] = process_time()
        result["peak_rss_bytes_before_failure_write"] = peak_memory()
        encoded = json.dumps(result, indent=2, sort_keys=True) + "\n"
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    with args.output.open("x", encoding="utf-8") as handle:
        handle.write(encoded)
    after_cpu = process_time()
    after_memory = peak_memory()
    within_budget = after_cpu < CPU_LIMIT and after_memory < MEMORY_LIMIT
    print(json.dumps({"complete": result["complete"], "status": result["status"],
                      "orbit_count": result.get("orbit_count"), "orbit_sizes": result.get("orbit_sizes"),
                      "point_star_records_verified": result.get("point_star_records_verified"),
                      "cpu_seconds_total_after_write": after_cpu,
                      "peak_rss_bytes_after_write": after_memory, "within_budget": within_budget},
                     sort_keys=True))
    return 0 if result["complete"] and within_budget else 1


if __name__ == "__main__":
    raise SystemExit(main())
