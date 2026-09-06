"""Check the explicit skeleton stabilizer action, without a full GL search.

Read the frozen completion catalog. Act on 144 matching/option encodings using
raw block images, retain every actual orbit, and materialize one representative
per orbit when the orbit count is at most six and each orbit has one matching
cycle type. Full GL classification uses the separate uniqueness proof for J.
No catalog generation, solver, previous checker import, or execution is hidden
in this script.
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
from itertools import combinations, permutations, product
import json
from pathlib import Path
import resource
import signal
import sys
from time import monotonic, process_time


CPU_LIMIT = 1.0
CPU_GUARD = 0.80
MEMORY_LIMIT_BYTES = 100_000_000
REPRESENTATIVE_LIMIT = 6
FROZEN_INPUT_SHA256 = "8a131cf39163ba5c0580d154193be10c3e9dd9cdbbe2839fcb48b76d0f54c457"
IDENTITY = (1, 2, 4, 8, 16, 32)


class ActionFailure(Exception):
    pass


def require(condition, message):
    if not condition:
        raise ActionFailure(message)


def span(generators):
    vectors = {0}
    for generator in generators:
        require(isinstance(generator, int) and 0 <= generator < 64,
                "A generator is outside F_2^6")
        vectors |= {value ^ generator for value in vectors}
    return frozenset(vectors)


def independent_basis(vectors):
    rows = {}
    for original in vectors:
        value = original
        while value:
            pivot = value.bit_length() - 1
            if pivot in rows:
                value ^= rows[pivot]
            else:
                rows[pivot] = value
                break
    return tuple(rows[pivot] for pivot in sorted(rows, reverse=True))


def linear_table(columns):
    require(len(columns) == 6, "A linear map needs six image columns")
    values = [0] * 64
    for vector in range(1, 64):
        bit = vector & -vector
        values[vector] = values[vector ^ bit] ^ columns[bit.bit_length() - 1]
    return tuple(values)


def image_set(point_set, table):
    return frozenset(table[point] for point in point_set)


def explicit_generators():
    result = []
    for alpha, beta, gamma, label in (
        (1, 0, 0, "kernel_s_r1"),
        (0, 1, 0, "kernel_s_r2"),
        (0, 0, 1, "kernel_s_u"),
    ):
        columns = list(IDENTITY)
        columns[3] ^= alpha ^ (2 * beta) ^ (4 * gamma)
        columns[4] ^= (2 * (beta ^ gamma)) ^ (4 * beta)
        columns[5] ^= (alpha ^ gamma) ^ (2 * gamma) ^ (4 * alpha)
        result.append((label, tuple(columns)))
    result.append(("kernel_kappa", (1, 2, 4, 8, 17, 34)))
    result.extend((
        ("swap_R_basis", (2, 1, 4, 8, 32, 16)),
        ("cycle_R_nonzero_points", (2, 3, 4, 8, 32, 48)),
    ))
    for a, b, label in ((1, 0, "translate_P_r1"), (0, 1, "translate_P_r2")):
        columns = list(IDENTITY)
        columns[2] ^= a ^ (2 * b)
        columns[4] ^= 8 * b
        columns[5] ^= 8 * a
        result.append((label, tuple(columns)))
    expected = (
        (1, 2, 4, 9, 16, 37), (1, 2, 4, 10, 22, 32),
        (1, 2, 4, 12, 18, 35), (1, 2, 4, 8, 17, 34),
        (2, 1, 4, 8, 32, 16), (2, 3, 4, 8, 32, 48),
        (1, 2, 5, 8, 16, 40), (1, 2, 6, 8, 24, 32),
    )
    require(tuple(columns for _, columns in result) == expected,
            "Generator formulas disagree with the recorded eight matrices")
    return result


def peak_memory():
    multiplier = 1 if sys.platform == "darwin" else 1024
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * multiplier


def check_resources():
    if process_time() >= CPU_GUARD:
        raise ActionFailure("CPU guard reached; reserve time for writing the record")
    if peak_memory() >= MEMORY_LIMIT_BYTES:
        raise ActionFailure("Memory guard reached")


def closure(tables, maximum):
    elements = [IDENTITY]
    index = {IDENTITY: 0}
    actions = [[] for _ in tables]
    position = 0
    while position < len(elements):
        current = elements[position]
        for generator_index, table in enumerate(tables):
            following = tuple(table[value] for value in current)
            if following not in index:
                require(len(elements) < maximum, "Generated closure exceeds its certified bound")
                index[following] = len(elements)
                elements.append(following)
            actions[generator_index].append(index[following])
        position += 1
        if position % 32 == 0:
            check_resources()
    return elements, actions


def cycle_lengths(permutation):
    unseen = set(range(len(permutation)))
    lengths = []
    while unseen:
        current = min(unseen)
        length = 0
        while current in unseen:
            unseen.remove(current)
            length += 1
            current = permutation[current]
        lengths.append(length)
    return tuple(sorted(lengths))


def verify_action(data, report):
    require(data.get("complete") is True and data.get("status") == "complete_nonzero",
            "Frozen catalog is not a completed nonzero result")
    require(data.get("solver_called") is False and data.get("weighted_permanent") == 144,
            "Unexpected frozen catalog status or completion count")
    report["stage"] = "raw_blocks_and_options"
    P = tuple(data["point_order"])
    normals = tuple(data["hyperplane_normal_order"])
    require(P == (4, 5, 6, 7) and normals == (8, 24, 40, 56),
            "Unexpected row or hyperplane convention")
    R = span((1, 2)) - {0}
    B0 = span((1, 2, 4)) - {0}
    J = span((1, 2, 4, 8)) - {0}
    hyperplanes = [frozenset(point for point in range(1, 64)
                            if (point & normal).bit_count() % 2 == 0)
                   for normal in normals]
    hyperplane_index = {points: index for index, points in enumerate(hyperplanes)}
    pool = []
    pool_records = []
    pool_index = {}

    def read_block(record, origin):
        raw = tuple(record["construction_basis"])
        points = span(raw) - {0}
        require(len(raw) == 3 and len(points) == 7, "An original block basis has wrong rank")
        require(span(record["rref_basis"]) - {0} == points
                and record["nonzero_points"] == sorted(points),
                "Stored block coordinates disagree")
        if points not in pool_index:
            pool_index[points] = len(pool)
            pool.append(points)
            pool_records.append({"construction_basis": list(raw),
                                 "nonzero_points": sorted(points), "first_origin": origin})
        return pool_index[points]

    core_ids = [read_block(record, {"kind": "core", "index": index})
                for index, record in enumerate(data["canonical_core_blocks"])]
    require(len(core_ids) == 29 and len(set(core_ids)) == 29, "Core is not 29 distinct blocks")
    core = [pool[index] for index in core_ids]
    require(all(len(left & right) <= 1 for left, right in combinations(core, 2)),
            "The frozen core is not a packing")
    core_degrees = Counter(point for points in core for point in points)
    require(all(core_degrees[point] == (1 if point in P else 3 if point >= 16 else 5)
                for point in range(1, 64)), "Wrong intrinsic skeleton point degrees")

    weights = data["weight_matrix"]
    require(len(weights) == 4 and all(len(row) == 4 for row in weights), "Weight matrix has wrong shape")
    zero_column = []
    for row in weights:
        require(row.count(0) == 1 and row.count(2) == 3, "Unexpected legal edge multiplicities")
        zero_column.append(row.index(0))
    require(set(zero_column) == set(range(4)), "Forbidden pairing is not a bijection")
    zero_pair_inverse = {column: row for row, column in enumerate(zero_column)}
    edge_by_position = {(edge["row"], edge["column"]): edge for edge in data["edges"]}
    require(len(data["edges"]) == len(edge_by_position) == 16
            and set(edge_by_position) == set(product(range(4), repeat=2)),
            "Catalog edges are incomplete or repeated")
    legal_edges = sorted(position for position in edge_by_position if weights[position[0]][position[1]])
    require(len(legal_edges) == 12, "Expected twelve legal edges")
    edge_number = {position: index for index, position in enumerate(legal_edges)}
    options = []
    option_by_labels = {}
    option_by_blocks = {}
    for row, column in legal_edges:
        edge = edge_by_position[row, column]
        require(edge["point"] == P[row] and edge["hyperplane_normal"] == normals[column],
                "Legal edge labels disagree")
        legal_indices = edge["legal_option_indices"]
        require(edge["weight"] == weights[row][column] == len(legal_indices) == 2
                and len(set(legal_indices)) == 2, "Legal option multiplicity is wrong")
        for binary, catalog_option_index in enumerate(legal_indices):
            option = edge["options"][catalog_option_index]
            require(option["legal"] is True, "A listed legal option is marked illegal")
            block_ids = [read_block(edge["available_complement_blocks"][local_index],
                                    {"kind": "legal_option", "row": row, "column": column,
                                     "catalog_option_index": catalog_option_index,
                                     "local_block_index": local_index})
                         for local_index in option["local_block_indices"]]
            require(len(block_ids) == len(set(block_ids)) == 4, "A local option needs four distinct blocks")
            actual = [pool[index] for index in block_ids]
            require(all(points & J == {P[row]} and points <= hyperplanes[column] for points in actual),
                    "Option blocks do not have their stated point and hyperplane")
            require(all(span(tuple(points) + tuple(B0)) - {0} == hyperplanes[column] for points in actual),
                    "A local block does not uniquely recover its hyperplane")
            require(all(left & right == {P[row]} for left, right in combinations(actual, 2))
                    and all(len(points & old) <= 1 for points in actual for old in core),
                    "A frozen legal local option fails its raw packing check")
            key = frozenset(block_ids)
            require(key not in option_by_blocks, "Different option labels represent the same four blocks")
            index = len(options)
            option_by_blocks[key] = index
            option_by_labels[row, column, binary] = index
            options.append({"row": row, "column": column, "binary_choice": binary,
                            "catalog_option_index": catalog_option_index, "block_ids": block_ids})
    require(len(options) == 24, "Wrong total of legal local options")
    report.update({"point_order": list(P), "hyperplane_normal_order": list(normals),
                   "forbidden_column_by_row": zero_column,
                   "zero_pair_inverse_by_column": [zero_pair_inverse[column] for column in range(4)],
                   "legal_edge_order": [list(position) for position in legal_edges],
                   "raw_block_pool": pool_records, "core_block_ids": core_ids,
                   "legal_options": options, "weight_matrix": weights})
    check_resources()

    report["stage"] = "generators_and_closure"
    generators = explicit_generators()
    tables = [linear_table(columns) for _, columns in generators]
    generator_records = []
    core_lookup = {points: index for index, points in enumerate(core)}
    for (label, columns), table in zip(generators, tables):
        require(set(table) == set(range(64)), "A generator is not invertible")
        require(image_set(R, table) == R and image_set(B0, table) == B0 and image_set(J, table) == J,
                "A generator does not preserve the intrinsic flag")
        transformed_core = [image_set(points, table) for points in core]
        require(set(transformed_core) == set(core), "A generator does not preserve the raw 29-block set")
        row_action = [P.index(table[point]) for point in P]
        # Push the entire hyperplane point set; never apply g directly to a normal.
        column_action = [hyperplane_index[image_set(points, table)] for points in hyperplanes]
        require(all(column_action[zero_column[row]] == zero_column[row_action[row]] for row in range(4)),
                "Point and hyperplane actions disagree under the forbidden pairing")
        generator_records.append({"label": label, "basis_images": list(columns),
                                  "point_images_by_vectors_0_to_63": list(table),
                                  "core_block_permutation": [core_lookup[points] for points in transformed_core],
                                  "row_permutation": row_action, "column_permutation": column_action})
    report["generators"] = generator_records
    group, closure_actions = closure(tables, 384)
    require(len(group) == 384 and len(set(group)) == 384, "Generated subgroup order is not 384")
    point_actions = []
    kernel_indices = []
    for index, columns in enumerate(group):
        require(len(independent_basis(columns)) == 6, "A closure element is singular")
        table = linear_table(columns)
        action = tuple(P.index(table[point]) for point in P)
        point_actions.append(action)
        if action == tuple(range(4)):
            kernel_indices.append(index)
    multiplicities = Counter(point_actions)
    require(set(multiplicities) == set(permutations(range(4)))
            and set(multiplicities.values()) == {16} and len(kernel_indices) == 16,
            "The point action is not S4 with a sixteen-element kernel")
    kernel_group, _ = closure(tables[:4], 16)
    require(set(kernel_group) == {group[index] for index in kernel_indices},
            "The four stated kernel generators do not generate the full kernel")
    for left in range(4):
        require(tuple(tables[left][value] for value in generators[left][1]) == IDENTITY,
                "A kernel generator is not an involution")
        for right in range(left):
            require(tuple(tables[left][value] for value in generators[right][1])
                    == tuple(tables[right][value] for value in generators[left][1]),
                    "Kernel generators do not commute")
    report.update({"group_basis_images": [list(columns) for columns in group],
                   "closure_left_generator_actions": closure_actions,
                   "generated_subgroup_order": 384,
                   "group_point_permutations": [list(action) for action in point_actions],
                   "point_action_order": 24, "point_action_kernel_indices": kernel_indices,
                   "point_action_kernel_order": 16,
                   "full_stabilizer_identification_uses_theoretical_upper_bound": True})
    check_resources()

    report["stage"] = "raw_option_actions_and_kernel_flips"
    option_actions = []
    for generator_index, table in enumerate(tables):
        block_action = []
        for points in pool:
            transformed = image_set(points, table)
            require(transformed in pool_index, "A generator sends a used block outside the raw pool")
            block_action.append(pool_index[transformed])
        require(len(set(block_action)) == len(pool), "Raw block action is not a permutation")
        action = []
        row_action = generator_records[generator_index]["row_permutation"]
        column_action = generator_records[generator_index]["column_permutation"]
        edge_action = []
        for row, column in legal_edges:
            target_position = row_action[row], column_action[column]
            require(target_position in edge_number, "A legal edge maps to an illegal edge")
            edge_action.append(edge_number[target_position])
        for option in options:
            transformed = frozenset(block_action[index] for index in option["block_ids"])
            require(transformed in option_by_blocks, "A raw four-block image is not a legal option")
            target = option_by_blocks[transformed]
            require(options[target]["row"] == row_action[option["row"]]
                    and options[target]["column"] == column_action[option["column"]],
                    "Raw option image disagrees with its point or hyperplane action")
            action.append(target)
        require(set(action) == set(range(24)), "Generator option action is not a permutation")
        option_actions.append(action)
        generator_records[generator_index].update({"raw_pool_block_permutation": block_action,
                                                   "legal_edge_permutation": edge_action,
                                                   "legal_option_permutation": action})
    flips = []
    for generator_index in range(4):
        require(generator_records[generator_index]["row_permutation"] == list(range(4))
                and generator_records[generator_index]["column_permutation"] == list(range(4)),
                "A stated kernel generator moves a matching edge")
        row_flips = []
        for row, column in legal_edges:
            target_zero = options[option_actions[generator_index][option_by_labels[row, column, 0]]]
            flip = target_zero["binary_choice"]
            for bit in range(2):
                target = options[option_actions[generator_index][option_by_labels[row, column, bit]]]
                require((target["row"], target["column"]) == (row, column)
                        and target["binary_choice"] == (bit ^ flip),
                        "The two options do not transform by a single edge flip bit")
            row_flips.append(flip)
        flips.append(row_flips)
    report["kernel_generator_by_legal_edge_flip_matrix"] = flips

    report["stage"] = "one_hundred_forty_four_state_action"
    matchings = []
    matching_index = {}
    for assignment in permutations(range(4)):
        if not all(weights[row][column] == 2 for row, column in enumerate(assignment)):
            continue
        relative = tuple(zero_pair_inverse[column] for column in assignment)
        require(all(relative[row] != row for row in range(4)), "Relative matching has a fixed point")
        matrix = [[flips[generator_index][edge_number[row, column]]
                   for row, column in enumerate(assignment)] for generator_index in range(4)]
        row_masks = [sum(bit << column for column, bit in enumerate(values)) for values in matrix]
        rank = len(independent_basis(row_masks))
        matching_cycle_type = cycle_lengths(relative)
        expected_rank = {(2, 2): 2, (4,): 3}[matching_cycle_type]
        matching_index[assignment] = len(matchings)
        matchings.append({"column_assignment": list(assignment), "relative_derangement": list(relative),
                          "cycle_lengths": list(matching_cycle_type),
                          "kernel_flip_matrix": matrix, "kernel_flip_rank": rank,
                          "theoretical_kernel_flip_rank": expected_rank,
                          "kernel_flip_rank_matches_theory": rank == expected_rank,
                          "kernel_option_orbit_size_from_flips": 1 << rank})
    require(len(matchings) == 9, "Wrong number of allowed matching encodings")
    states = []
    state_index = {}
    for index in range(len(matchings)):
        for bits in product(range(2), repeat=4):
            state_index[index, bits] = len(states)
            states.append({"matching_index": index, "option_bits_by_row": list(bits)})
    require(len(states) == len(state_index) == data["weighted_permanent"] == 144,
            "Encoding count disagrees with the frozen completion count")
    parents = list(range(144))

    def find(value):
        while parents[value] != value:
            parents[value] = parents[parents[value]]
            value = parents[value]
        return value

    def union(left, right):
        first, second = find(left), find(right)
        if first != second:
            parents[second] = first

    state_actions = []
    for generator_index, option_action in enumerate(option_actions):
        action = []
        for source_index, state in enumerate(states):
            source_matching = matchings[state["matching_index"]]
            following_columns = [-1] * 4
            following_bits = [-1] * 4
            for row, column in enumerate(source_matching["column_assignment"]):
                source_option = option_by_labels[row, column, state["option_bits_by_row"][row]]
                target = options[option_action[source_option]]
                target_row = target["row"]
                require(following_columns[target_row] == -1, "Two source rows map to the same row")
                following_columns[target_row] = target["column"]
                following_bits[target_row] = target["binary_choice"]
            following_matching_index = matching_index[tuple(following_columns)]
            target_matching = matchings[following_matching_index]
            row_action = generator_records[generator_index]["row_permutation"]
            require(all(target_matching["relative_derangement"][row_action[row]]
                        == row_action[source_matching["relative_derangement"][row]] for row in range(4)),
                    "Matching action is not conjugation under the forbidden-pair labels")
            target_index = state_index[following_matching_index, tuple(following_bits)]
            action.append(target_index)
            union(source_index, target_index)
        require(set(action) == set(range(144)), "A generator does not permute the 144 encodings")
        state_actions.append(action)
        check_resources()
    orbit_members = {}
    for index in range(144):
        orbit_members.setdefault(find(index), []).append(index)
    orbits = []
    for members in sorted(orbit_members.values(), key=lambda group: group[0]):
        types = sorted({tuple(matchings[states[index]["matching_index"]]["cycle_lengths"])
                        for index in members})
        orbits.append({"size": len(members), "state_indices": members,
                       "matching_cycle_types": [list(value) for value in types],
                       "representative_state_index": members[0]})
    report.update({"matchings": matchings, "state_encodings": states,
                   "generator_state_permutations": state_actions,
                   "state_count": 144, "state_action_check_complete": True,
                   "orbits": orbits, "orbit_count": len(orbits),
                   "orbit_sizes": sorted(orbit["size"] for orbit in orbits),
                   "all_144_sections_materialized": False,
                   "encoding_injectivity_checked_by_distinct_raw_options_and_J_intersections": True})
    ranks_match_theory = all(matching["kernel_flip_rank_matches_theory"] for matching in matchings)
    representative_gate = (1 <= len(orbits) <= REPRESENTATIVE_LIMIT
                           and all(len(orbit["matching_cycle_types"]) == 1 for orbit in orbits))
    report.update({"kernel_flip_rank_theory_verified": ranks_match_theory,
                   "representative_limit": REPRESENTATIVE_LIMIT,
                   "representative_gate_passed": representative_gate,
                   "representatives_materialized": 0, "representative_star_count": 0})
    if not representative_gate:
        report.update({"stage": "orbit_gate", "status": "action_checked_representative_gate_failed",
                       "complete": False, "representatives_skipped": True})
        return
    require(ranks_match_theory, "An observed kernel flip rank disagrees with the independent theory")

    report["stage"] = "one_representative_per_actual_orbit"
    representatives = []
    report["representatives"] = representatives
    for orbit in orbits:
        state_id = orbit["representative_state_index"]
        state = states[state_id]
        matching = matchings[state["matching_index"]]
        block_ids = list(core_ids)
        for row, column in enumerate(matching["column_assignment"]):
            option = options[option_by_labels[row, column, state["option_bits_by_row"][row]]]
            block_ids.extend(option["block_ids"])
        require(len(block_ids) == len(set(block_ids)) == 45, "Representative does not have 45 distinct blocks")
        actual_blocks = [pool[index] for index in block_ids]
        lines = set()
        for points in actual_blocks:
            block_lines = {tuple(sorted((left, right, left ^ right)))
                           for left, right in combinations(points, 2)}
            require(len(block_lines) == 7 and not lines & block_lines,
                    "Representative repeats an original line")
            lines.update(block_lines)
        require(len(lines) == 315, "Representative line coverage is not 315")
        point_records = []
        focal_points = []
        for point in range(1, 64):
            star = [index for index, points in enumerate(actual_blocks) if point in points]
            require(len(star) == 5, "Representative is not point-five regular")
            basis = independent_basis(vector for index in star for vector in actual_blocks[index])
            rank = len(basis)
            require(rank in (5, 6), "A five-block star has unexpected span dimension")
            if rank == 5:
                focal_points.append(point)
            point_records.append({"point": point, "star_block_positions": star,
                                  "span_basis": list(basis), "span_rank": rank,
                                  "focal": rank == 5})
        require(J <= set(focal_points), "Specified J is not a full focal four-space")
        representatives.append({"state_index": state_id, "orbit_size": orbit["size"],
                                "matching_cycle_type": matching["cycle_lengths"],
                                "block_ids": block_ids, "covered_line_count": 315,
                                "uncovered_line_count": 336, "point_star_records": point_records,
                                "focal_points": focal_points, "focal_point_count": len(focal_points),
                                "focal_span_basis": list(independent_basis(focal_points)),
                                "specified_J_all_focal": True,
                                "focal_points_equal_specified_J": set(focal_points) == J})
        report["representatives_materialized"] = len(representatives)
        report["representative_star_count"] = 63 * len(representatives)
        check_resources()
    require(len(representatives) == len(orbits) <= REPRESENTATIVE_LIMIT,
            "Each actual orbit must have exactly one materialized representative within the limit")
    report.update({"stage": "finished", "status": "verified", "complete": True,
                   "whole_GL_search_performed": False,
                   "full_GL_class_count_claimed_by_this_program": False,
                   "full_GL_identification_uses_separate_uniqueness_proof_for_J": True,
                   "scope": "Explicit 384-element subgroup action on fixed-skeleton encodings, every actual orbit, and one representative per orbit (at most six); full GL classification uses separate stabilizer and unique-focal-four-space proofs"})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path,
                        default=Path(__file__).resolve().parent / "data/focal-fourspace-completion-catalog.json")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError("Use a fresh output path; never overwrite a frozen artifact")
    started = monotonic()
    report = {"complete": False, "status": "not_started", "solver_called": False,
              "catalog_generation_performed": False, "previous_checker_imported": False,
              "cpu_limit_seconds": CPU_LIMIT, "cpu_guard_seconds": CPU_GUARD,
              "memory_limit_bytes": MEMORY_LIMIT_BYTES, "python_version": sys.version,
              "expected_frozen_input_sha256": FROZEN_INPUT_SHA256}

    def stop(*_):
        raise ActionFailure("CPU alarm reached")

    signal.signal(signal.SIGPROF, stop)
    signal.setitimer(signal.ITIMER_PROF, max(0.01, CPU_GUARD - process_time()))
    try:
        source_bytes = Path(__file__).read_bytes()
        raw_input = args.input.read_bytes()
        report["source_sha256"] = hashlib.sha256(source_bytes).hexdigest()
        report["source_bytes"] = len(source_bytes)
        report["input_sha256"] = hashlib.sha256(raw_input).hexdigest()
        report["input_bytes"] = len(raw_input)
        require(report["input_sha256"] == FROZEN_INPUT_SHA256, "Frozen catalog input hash differs")
        data = json.loads(raw_input)
        report["catalog_source_sha256_recorded"] = data["source_sha256"]
        check_resources()
        verify_action(data, report)
    except Exception as error:
        report["complete"] = False
        report["status"] = "incomplete_or_failed"
        report["error_type"] = type(error).__name__
        report["error"] = str(error)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    report["cpu_seconds_total_before_write"] = process_time()
    report["wall_seconds_before_write"] = monotonic() - started
    report["peak_rss_bytes_before_write"] = peak_memory()
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    after_cpu = process_time()
    after_rss = peak_memory()
    within_budget = after_cpu < CPU_LIMIT and after_rss < MEMORY_LIMIT_BYTES
    print(json.dumps({"complete": report["complete"], "status": report["status"],
                      "generated_subgroup_order": report.get("generated_subgroup_order"),
                      "orbit_count": report.get("orbit_count"),
                      "orbit_sizes": report.get("orbit_sizes"),
                      "representatives_materialized": report.get("representatives_materialized", 0),
                      "representative_star_count": report.get("representative_star_count", 0),
                      "representative_focal_counts": [record["focal_point_count"]
                                                      for record in report.get("representatives", [])],
                      "cpu_seconds_total_after_write": after_cpu,
                      "peak_rss_bytes_after_write": after_rss,
                      "within_budget": within_budget}, sort_keys=True))
    return 0 if report["complete"] and within_budget else 1


if __name__ == "__main__":
    raise SystemExit(main())
