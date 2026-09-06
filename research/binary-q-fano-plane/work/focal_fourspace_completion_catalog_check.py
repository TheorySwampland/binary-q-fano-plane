"""Independently check a focal four-space completion catalog, without solving.

Identify subspaces by their actual nonzero point sets. Generate original lines
from all pairs of the 63 nonzero vectors, and recover every local spread by
examining all 16-choose-4 subsets. Do not import the catalog or its helpers.
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
from itertools import combinations, permutations
import json
from pathlib import Path
import resource
import signal
import sys
from time import monotonic, process_time


CPU_LIMIT = 1.0
CPU_REVIEW_GUARD = 0.80
MEMORY_LIMIT_BYTES = 100_000_000


class CheckFailure(Exception):
    pass


def require(condition, message):
    if not condition:
        raise CheckFailure(message)


def generated_space(generators):
    vectors = {0}
    for generator in generators:
        require(isinstance(generator, int) and 0 <= generator < 64,
                "A generator is not a vector of F_2^6")
        vectors |= {vector ^ generator for vector in vectors}
    return frozenset(vectors)


def pair_lines(points):
    return {frozenset((x, y, x ^ y)) for x, y in combinations(points, 2)}


def coordinate_image(vector, basis):
    value = 0
    for position, generator in enumerate(basis):
        if (vector >> position) & 1:
            value ^= generator
    return value


def peak_memory():
    multiplier = 1 if sys.platform == "darwin" else 1024
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * multiplier


def check_resources():
    if process_time() >= CPU_REVIEW_GUARD:
        raise CheckFailure("CPU review guard reached; reserve time for the report")
    if peak_memory() >= MEMORY_LIMIT_BYTES:
        raise CheckFailure("Memory review guard reached")


def verify(data, review):
    require(data.get("complete") is True, "Input catalog is incomplete")
    require(data.get("solver_called") is False, "Unexpected solver flag")
    require(data.get("stage") == "finished", "Catalog did not reach its final stage")
    require(data.get("coordinate_values") == [1, 2, 4, 8, 16, 32],
            "Unexpected coordinate convention")
    require(data.get("coordinate_basis") == ["r1", "r2", "u", "z", "t1", "t2"]
            and data.get("R_basis") == [1, 2] and data.get("B0_basis") == [1, 2, 4]
            and data.get("J_basis") == [1, 2, 4, 8]
            and data.get("canonical_delta") == [1, 1, 1]
            and data.get("canonical_translation") == [0, 0, 0],
            "Canonical flag or parameter metadata disagrees")
    review["stage"] = "original_line_catalog"
    all_lines = pair_lines(range(1, 64))
    require(len(all_lines) == 651, "Independent original line count is not 651")
    supplied_lines = []
    for record in data["line_catalog"]:
        points = generated_space(record["basis"]) - {0}
        require(len(record["basis"]) == 2 and len(points) == 3,
                "An original line basis is not independent")
        require(record["nonzero_points"] == sorted(points),
                "An original line point list disagrees with its basis")
        supplied_lines.append(points)
    require(len(supplied_lines) == 651 and set(supplied_lines) == all_lines,
            "Supplied original lines do not equal the independent line set")
    line_id = {points: index for index, points in enumerate(supplied_lines)}

    quotient_lines = []
    for basis in data["quotient_line_catalog"]:
        points = generated_space(basis) - {0}
        require(len(basis) == 2 and len(points) == 3 and max(points) < 16,
                "Invalid four-dimensional quotient line")
        quotient_lines.append(points)
    require(len(quotient_lines) == 35
            and set(quotient_lines) == pair_lines(range(1, 16)),
            "Quotient line catalog is incomplete or repeated")

    line_cache = {}

    def lines_of(points):
        if points not in line_cache:
            actual_lines = pair_lines(points)
            require(len(actual_lines) == 7 and actual_lines <= all_lines,
                    "A block does not have seven original lines")
            line_cache[points] = frozenset(line_id[line] for line in actual_lines)
        return line_cache[points]

    def read_block(record):
        raw = record["construction_basis"]
        points = generated_space(raw) - {0}
        require(len(raw) == 3 and len(points) == 7, "A construction basis has wrong rank")
        require(len(record["rref_basis"]) == 3
                and generated_space(record["rref_basis"]) - {0} == points,
                "Stored reduced basis changes the block")
        require(record["nonzero_points"] == sorted(points), "Stored block points disagree")
        require(record["line_indices"] == sorted(lines_of(points)),
                "Stored block lines disagree with point-pair reconstruction")
        return points

    def packing_owners(blocks):
        require(len(set(blocks)) == len(blocks), "Repeated block in a claimed packing")
        owners = {}
        for index, points in enumerate(blocks):
            for line in lines_of(points):
                require(line not in owners, "A claimed packing repeats an original line")
                owners[line] = index
        return owners

    def lifted_line(quotient_index, quotient_basis, point):
        require(0 <= quotient_index < 35, "Invalid quotient line index")
        images = [coordinate_image(v, quotient_basis) for v in quotient_lines[quotient_index]]
        return frozenset([point] + images + [v ^ point for v in images])

    def check_quotient_basis(basis, point, hyperplane):
        require(len(basis) == 4 and len(generated_space(basis)) == 16,
                "Invalid quotient complement basis")
        require(generated_space([point] + basis) - {0} == hyperplane,
                "Quotient complement does not reconstruct its hyperplane")

    review["stage"] = "canonical_twenty_nine"
    core = [read_block(record) for record in data["canonical_core_blocks"]]
    require(len(core) == 29, "Canonical core does not have 29 blocks")
    expected_thirteen = (
        (1, 2, 4),
        (1, 8, 16), (1, 12, 18), (1, 10, 22), (1, 14, 20),
        (2, 8, 32), (2, 12, 33), (2, 9, 37), (2, 13, 36),
        (3, 8, 48), (3, 12, 49), (3, 9, 53), (3, 13, 52),
    )
    require(core[:13] == [generated_space(basis) - {0} for basis in expected_thirteen],
            "The original thirteen blocks differ from the explicit canonical bases")
    core_owners = packing_owners(core)
    fixed_owners = packing_owners(core[:13])
    forced_owners = packing_owners(core[13:])
    require(len(core_owners) == 203 and len(fixed_owners) == 91
            and len(forced_owners) == 112, "Wrong skeleton line counts")
    require(data["canonical_core_line_indices"] == sorted(core_owners)
            and data["forced_line_indices"] == sorted(forced_owners),
            "Skeleton line index summaries disagree")
    core_degrees = Counter(point for points in core for point in points)
    require(data["canonical_core_point_degrees"] == [core_degrees[p] for p in range(1, 64)],
            "Stored skeleton point degrees disagree")
    require(all(core_degrees[p] == (1 if 4 <= p <= 7 else 3 if p >= 16 else 5)
                for p in range(1, 64)), "Wrong skeleton point degree distribution")
    J = frozenset(range(1, 16))
    B0 = frozenset(range(1, 8))

    derivations = data["forced_derivations"]
    require(len(derivations) == 8 and {entry["point"] for entry in derivations} == set(range(8, 16)),
            "Forced point derivations are incomplete")
    recovered_forced_indices = []
    for entry in derivations:
        point = entry["point"]
        old = [index for index in range(1, 13) if point in core[index]]
        require(len(old) == 3 and entry["old_type2_core_indices"] == old,
                "Wrong three initial star blocks")
        beta = generated_space(entry["beta_basis"]) - {0}
        require(len(entry["beta_basis"]) == 5 and len(beta) == 31
                and all(core[index] <= beta for index in old), "Invalid forced hyperplane")
        quotient_basis = entry["quotient_basis"]
        check_quotient_basis(quotient_basis, point, beta)
        require([lifted_line(index, quotient_basis, point)
                 for index in entry["old_quotient_line_indices"]] == [core[index] for index in old],
                "Initial quotient lines do not lift to the initial blocks")
        independent_completions = {
            index for index in range(35)
            if all(lifted_line(index, quotient_basis, point) & core[old_index] == {point}
                   for old_index in old)
        }
        require(len(independent_completions) == 2
                and set(entry["completing_quotient_line_indices"]) == independent_completions,
                "Forced spread completion is incomplete")
        new_indices = entry["new_core_indices"]
        require(len(new_indices) == 2 and all(13 <= index < 29 for index in new_indices),
                "Invalid forced block indices")
        require([lifted_line(index, quotient_basis, point)
                 for index in entry["completing_quotient_line_indices"]]
                == [core[index] for index in new_indices], "Forced block lifts disagree")
        require(all(core[index] & J == {point} for index in new_indices),
                "A forced block is not type1 at its stated point")
        recovered_forced_indices.extend(new_indices)
    require(sorted(recovered_forced_indices) == list(range(13, 29)),
            "Forced derivations repeat or omit blocks")

    require(len(data["forced_eight_cliques"]) == 2, "Wrong number of forced clique records")
    supports = []
    for entry, lower in zip(data["forced_eight_cliques"], (8, 12)):
        expected_indices = [index for index in range(13, 29)
                            if core[index] & frozenset(range(lower, lower + 4))]
        require(entry["J_points"] == list(range(lower, lower + 4))
                and entry["core_indices"] == expected_indices, "Wrong forced clique members")
        members = [core[index] for index in expected_indices]
        degree = Counter(point for points in members for point in points)
        require(len(members) == 8 and len(degree) == 28 and set(degree.values()) == {2}
                and all(len(left & right) == 1 for left, right in combinations(members, 2)),
                "A forced eight-clique certificate fails")
        require(entry["support"] == sorted(degree), "Wrong forced clique support")
        supports.append(set(degree))
    require(not supports[0] & supports[1] and supports[0] | supports[1] == set(range(8, 64)),
            "Forced clique supports do not partition H minus B0")
    check_resources()

    review["stage"] = "all_local_spreads_and_conflicts"
    point_order = data["point_order"]
    normal_order = data["hyperplane_normal_order"]
    require(point_order == [4, 5, 6, 7] and normal_order == [8, 24, 40, 56],
            "Rows or hyperplanes omit a remaining choice")
    edges = data["edges"]
    require(len(edges) == 16 and {(edge["row"], edge["column"]) for edge in edges}
            == {(row, column) for row in range(4) for column in range(4)},
            "The sixteen edges are not complete and unique")
    weights = [[0] * 4 for _ in range(4)]
    edge_blocks = {}
    edge_by_position = {}
    option_count = legal_count = conflict_count = four_subsets_checked = 0
    intersection_dimension = {0: 0, 1: 1, 3: 2, 7: 3}
    for edge in edges:
        row, column = edge["row"], edge["column"]
        point, normal = point_order[row], normal_order[column]
        require(edge["point"] == point and edge["hyperplane_normal"] == normal,
                "Edge row or column label disagrees")
        beta = frozenset(v for v in range(1, 64) if bin(v & normal).count("1") % 2 == 0)
        require(len(beta) == 31 and len(edge["hyperplane_basis"]) == 5
                and generated_space(edge["hyperplane_basis"]) - {0} == beta,
                "Wrong original hyperplane basis")
        quotient_basis = edge["quotient_basis"]
        check_quotient_basis(quotient_basis, point, beta)
        require(lifted_line(edge["fixed_quotient_line_index"], quotient_basis, point) == B0,
                "Fixed quotient line does not lift to B0")
        available = [read_block(record) for record in edge["available_complement_blocks"]]
        require(len(available) == 16 and len(set(available)) == 16,
                "Local complement blocks are missing or repeated")

        # Construct every plane through p directly from pairs of quotient points.
        representatives = sorted({min(v, v ^ point) for v in beta if v != point})
        require(len(representatives) == 15, "Wrong number of quotient points")
        independent_complements = set()
        for x, y in combinations(representatives, 2):
            candidate = frozenset((point, x, x ^ point, y, y ^ point,
                                   x ^ y, x ^ y ^ point))
            if candidate & B0 == {point}:
                independent_complements.add(candidate)
        require(len(independent_complements) == 16 and set(available) == independent_complements,
                "The sixteen original complement blocks are not complete")
        dimensions = []
        for record, points in zip(edge["available_complement_blocks"], available):
            require(points <= beta and points & J == {point}, "Invalid local type1 block")
            require(lifted_line(record["quotient_line_index"], quotient_basis, point) == points,
                    "Local quotient index lifts to the wrong original block")
            require(not lines_of(points) & set(fixed_owners)
                    and record["fixed_thirteen_conflict_line_indices"] == [],
                    "A local block conflicts with the fixed thirteen")
            actual = [intersection_dimension[len(points & old)] for old in core[13:]]
            require(record["forced_intersection_dimensions"] == actual,
                    "A stored forced intersection dimension is wrong")
            dimensions.append(actual)

        compatible_pairs = {pair for pair in combinations(range(16), 2)
                            if available[pair[0]] & available[pair[1]] == {point}}
        independent_spreads = set()
        examined = 0
        for members in combinations(range(16), 4):
            examined += 1
            if all(pair in compatible_pairs for pair in combinations(members, 2)):
                independent_spreads.add(members)
        require(examined == 1820 and len(independent_spreads) == 8,
                "Independent 16-choose-4 spread enumeration failed")
        require(len(compatible_pairs) == 48 and edge["disjoint_complement_pairs"] == 48,
                "Wrong number of disjoint complement pairs")
        options = edge["options"]
        require(len(options) == 8
                and {tuple(sorted(option["local_block_indices"])) for option in options}
                == independent_spreads, "Stored spreads omit or repeat a local choice")
        actual_legal = []
        for option_index, option in enumerate(options):
            members = option["local_block_indices"]
            selected = [available[index] for index in members]
            require(option["quotient_line_indices"]
                    == [edge["available_complement_blocks"][index]["quotient_line_index"]
                        for index in members], "Option quotient and original member lists differ")
            new_owners = packing_owners(selected)
            require(len(new_owners) == 28 and option["new_line_indices"] == sorted(new_owners),
                    "Option original line list is wrong")
            expected_conflicts = {line: (new_owners[line], forced_owners[line])
                                  for line in set(new_owners) & set(forced_owners)}
            observed_conflicts = {}
            for conflict in option["conflicts"]:
                line = conflict["line_index"]
                require(line in expected_conflicts and line not in observed_conflicts,
                        "Extra, duplicated or invalid conflict line")
                new_index, old_index = expected_conflicts[line]
                require(conflict["option_member_index"] == new_index
                        and conflict["forced_member_index"] == old_index
                        and conflict["forced_core_index"] == 13 + old_index,
                        "Conflict owner indices are wrong")
                actual_line = generated_space(conflict["line_basis"]) - {0}
                require(len(conflict["line_basis"]) == 2 and actual_line == supplied_lines[line]
                        and actual_line <= selected[new_index] & core[13 + old_index],
                        "Original-coordinate conflict basis is not shared by both blocks")
                observed_conflicts[line] = (new_index, old_index)
            require(observed_conflicts == expected_conflicts, "Conflict list is incomplete")
            all_dimensions = [dimension for index in members for dimension in dimensions[index]]
            require(len(all_dimensions) == 64 and option["checked_forced_pairs"] == 64,
                    "Wrong number of checked forced pairs")
            legal = not expected_conflicts
            require(option["legal"] is legal and legal == all(dimension <= 1 for dimension in all_dimensions),
                    "Legal flag disagrees with independent intersection checks")
            if legal:
                require(len(packing_owners(core + selected)) == 231,
                        "A legal local choice is not a full 33-block packing")
                actual_legal.append(option_index)
            conflict_count += len(expected_conflicts)
        require(edge["legal_option_indices"] == actual_legal and edge["weight"] == len(actual_legal),
                "Edge weight or legal option list is wrong")
        weights[row][column] = len(actual_legal)
        edge_blocks[row, column] = available
        edge_by_position[row, column] = edge
        option_count += len(options)
        legal_count += len(actual_legal)
        four_subsets_checked += examined
        check_resources()
    require(data["edge_count"] == 16 and data["local_spread_option_count"] == option_count == 128,
            "Wrong edge or option totals")
    require(data["legal_local_spread_option_count"] == legal_count
            and data["weight_matrix"] == weights, "Weight matrix or legal total disagrees")

    review["stage"] = "permanent"
    expected_assignments = set(permutations(range(4)))
    observed_assignments = set()
    term_sum = positive = 0
    require(len(data["permanent_terms"]) == 24, "Wrong permanent term count")
    for term in data["permanent_terms"]:
        assignment = tuple(term["column_permutation"])
        require(assignment in expected_assignments and assignment not in observed_assignments,
                "Permanent term is repeated or not a permutation")
        factors = [weights[row][column] for row, column in enumerate(assignment)]
        value = 1
        for factor in factors:
            value *= factor
        require(term["factors"] == factors and term["product"] == value,
                "A permanent product is wrong")
        observed_assignments.add(assignment)
        term_sum += value
        positive += value > 0
    require(observed_assignments == expected_assignments, "Permanent terms omit a permutation")
    # Ryser's subset formula is independent of the producer's permutation sum.
    ryser = 0
    for subset in range(16):
        columns = [column for column in range(4) if subset & (1 << column)]
        product_value = 1
        for row in range(4):
            product_value *= sum(weights[row][column] for column in columns)
        ryser += (-1 if (4 - len(columns)) % 2 else 1) * product_value
    require(term_sum == ryser == data["weighted_permanent"]
            and positive == data["positive_matching_count"], "Permanent or matching count disagrees")
    require(data["full_completion_cartesian_product_enumerated"] is False,
            "Unexpected full-completion enumeration claim")

    review["stage"] = "forty_five_block_witness"
    witness = data["witness"]
    if ryser:
        require(data["status"] == "complete_nonzero" and data["complete_sections_verified"] == 1,
                "Nonzero catalog lacks the promised verified witness")
        choices = witness["matching_choices"]
        require(len(choices) == 4 and [choice["row"] for choice in choices] == list(range(4))
                and {choice["column"] for choice in choices} == set(range(4)),
                "Witness choices do not form a matching")
        expected_blocks = list(core)
        for choice in choices:
            position = choice["row"], choice["column"]
            edge = edge_by_position[position]
            option_index = choice["option_index"]
            require(option_index in edge["legal_option_indices"], "Witness uses an illegal option")
            expected_blocks.extend(edge_blocks[position][index]
                                   for index in edge["options"][option_index]["local_block_indices"])
        actual_blocks = [read_block(record) for record in witness["blocks"]]
        require(len(actual_blocks) == 45 and actual_blocks == expected_blocks,
                "Witness blocks do not equal its stated matching choices")
        owners = packing_owners(actual_blocks)
        degrees = Counter(point for points in actual_blocks for point in points)
        require(len(owners) == 315 and all(degrees[point] == 5 for point in range(1, 64)),
                "Witness fails original-line packing or point-five regularity")
        require(witness["line_owner_by_651_original_lines"]
                == [owners.get(index) for index in range(651)], "Witness line-owner certificate disagrees")
        require(witness["point_degrees_by_points_1_to_63"] == [degrees[p] for p in range(1, 64)]
                and witness["covered_line_count"] == 315 and witness["uncovered_line_count"] == 336
                and witness["verified"] is True, "Witness summary is wrong")
        witness_verified = True
    else:
        require(data["status"] == "complete_zero_requires_theory_review"
                and witness is None and data["complete_sections_verified"] == 0,
                "Zero permanent is not clearly distinguished from an exhibited section")
        witness_verified = False
    check_resources()
    review.update({
        "stage": "finished", "complete": True, "status": "verified",
        "original_line_count": 651, "core_block_count": 29, "core_covered_lines": 203,
        "edge_count": 16, "local_spread_options_checked": option_count,
        "four_subsets_checked": four_subsets_checked,
        "forced_pair_checks_by_options": option_count * 64,
        "original_conflict_line_records_checked": conflict_count,
        "legal_local_spread_options": legal_count, "weight_matrix": weights,
        "permanent_terms_checked": 24, "ryser_subsets_checked": 16,
        "weighted_permanent": ryser, "positive_matching_count": positive,
        "witness_verified": witness_verified,
        "witness_covered_lines": 315 if witness_verified else None,
        "witness_uncovered_lines": 336 if witness_verified else None,
        "scope": "Independent finite catalog check; fixed-skeleton section counts, not GL classes or a seven-dimensional extension",
        "catalog_source_sha256_recorded": data["source_sha256"],
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError("Use a fresh output path; never overwrite an earlier review")
    started = monotonic()
    review = {"complete": False, "status": "not_started", "solver_called": False,
              "catalog_or_helpers_imported": False, "cpu_limit_seconds": CPU_LIMIT,
              "cpu_review_guard_seconds": CPU_REVIEW_GUARD,
              "memory_limit_bytes": MEMORY_LIMIT_BYTES, "python_version": sys.version}

    def stop(*_):
        raise CheckFailure("CPU alarm reached")

    signal.signal(signal.SIGPROF, stop)
    signal.setitimer(signal.ITIMER_PROF, max(0.01, CPU_REVIEW_GUARD - process_time()))
    try:
        review["checker_source_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        raw_input = args.input.read_bytes()
        review["input_sha256"] = hashlib.sha256(raw_input).hexdigest()
        review["input_bytes"] = len(raw_input)
        data = json.loads(raw_input)
        check_resources()
        verify(data, review)
    except Exception as error:
        review["complete"] = False
        review["status"] = "incomplete_or_failed"
        review["error_type"] = type(error).__name__
        review["error"] = str(error)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    review["cpu_seconds_total_before_write"] = process_time()
    review["wall_seconds_before_write"] = monotonic() - started
    review["peak_rss_bytes_before_write"] = peak_memory()
    args.output.write_text(json.dumps(review, indent=2, sort_keys=True) + "\n")
    after_cpu = process_time()
    after_rss = peak_memory()
    within_budget = after_cpu < CPU_LIMIT and after_rss < MEMORY_LIMIT_BYTES
    print(json.dumps({"complete": review["complete"], "status": review["status"],
                      "weight_matrix": review.get("weight_matrix"),
                      "weighted_permanent": review.get("weighted_permanent"),
                      "witness_verified": review.get("witness_verified"),
                      "cpu_seconds_total_after_write": after_cpu,
                      "peak_rss_bytes_after_write": after_rss,
                      "within_budget": within_budget}, sort_keys=True))
    return 0 if review["complete"] and within_budget else 1


if __name__ == "__main__":
    raise SystemExit(main())
