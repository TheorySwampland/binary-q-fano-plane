"""Certificate catalog for the unique 29-block focal four-space skeleton.

Enumerate eight local spreads on each of sixteen point/hyperplane edges,
then evaluate the weighted permanent in 24 terms. Never enumerate the
Cartesian product of complete 45-block sections and never invoke a solver.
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
CPU_ENUMERATION_GUARD = 0.80
MEMORY_LIMIT_BYTES = 100_000_000


class CatalogLimit(Exception):
    pass


def rref(generators):
    rows = {}
    for original in generators:
        vector = original
        for pivot in sorted(rows):
            if vector & (1 << pivot):
                vector ^= rows[pivot]
        if not vector:
            continue
        pivot = (vector & -vector).bit_length() - 1
        for old in tuple(rows):
            if rows[old] & (1 << pivot):
                rows[old] ^= vector
        rows[pivot] = vector
    return tuple(rows[pivot] for pivot in sorted(rows))


def span(basis):
    result = [0]
    for vector in basis:
        result += [old ^ vector for old in result]
    return tuple(sorted(result))


def subspaces(ambient_dimension, dimension):
    for pivots in combinations(range(ambient_dimension), dimension):
        free = [(row, column) for row, pivot in enumerate(pivots)
                for column in range(pivot + 1, ambient_dimension)
                if column not in pivots]
        for choice in range(1 << len(free)):
            basis = [1 << pivot for pivot in pivots]
            for bit, (row, column) in enumerate(free):
                if choice & (1 << bit):
                    basis[row] |= 1 << column
            yield tuple(basis)


def image(vector, basis):
    result = 0
    for bit, generator in enumerate(basis):
        if vector & (1 << bit):
            result ^= generator
    return result


def point_mask(basis):
    return sum(1 << point for point in span(basis) if point)


def quotient_model(ambient_basis, point):
    """Use point first, then greedy independent vectors, with exact inverse."""
    chosen = [point]
    for vector in span(ambient_basis):
        if len(rref(chosen + [vector])) > len(chosen):
            chosen.append(vector)
    assert len(chosen) == len(ambient_basis)
    inverse = {image(coordinates, chosen): coordinates
               for coordinates in range(1 << len(chosen))}
    assert len(inverse) == 1 << len(chosen)
    return tuple(chosen[1:]), inverse


def quotient_line_index(block_basis, inverse, index_by_mask):
    quotient_points = {inverse[vector] >> 1 for vector in span(block_basis)}
    mask = sum(1 << vector for vector in quotient_points if vector)
    return index_by_mask[mask]


def peak_memory():
    unit = 1 if sys.platform == "darwin" else 1024
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * unit


def check_resources():
    if process_time() >= CPU_ENUMERATION_GUARD:
        raise CatalogLimit("CPU margin reserved for serializing the certificate")
    if peak_memory() >= MEMORY_LIMIT_BYTES:
        raise CatalogLimit("Memory guard reached")


def catalog(document):
    document["stage"] = "line_catalog"
    line_bases = list(subspaces(6, 2))
    line_indices = {basis: i for i, basis in enumerate(line_bases)}
    assert len(line_bases) == len(line_indices) == 651
    local_line_bases = list(subspaces(4, 2))
    local_line_masks = [point_mask(basis) for basis in local_line_bases]
    local_index_by_mask = {mask: i for i, mask in enumerate(local_line_masks)}
    assert len(local_line_bases) == len(local_index_by_mask) == 35
    block_coordinate_lines = list(subspaces(3, 2))
    assert len(block_coordinate_lines) == 7

    def block(raw_basis, label):
        raw_basis = tuple(raw_basis)
        basis = rref(raw_basis)
        assert len(basis) == 3
        covered = sorted(line_indices[rref(image(v, basis) for v in line)]
                         for line in block_coordinate_lines)
        assert len(set(covered)) == 7
        return {"label": label, "construction_basis": list(raw_basis),
                "rref_basis": list(basis), "nonzero_points": list(span(basis)[1:]),
                "line_indices": covered}

    def line_owners(blocks):
        owners = {}
        for block_index, item in enumerate(blocks):
            for line in item["line_indices"]:
                assert line not in owners, ("Repeated original line", line,
                                             owners.get(line), block_index)
                owners[line] = block_index
        return owners

    document.update({
        "coordinate_basis": ["r1", "r2", "u", "z", "t1", "t2"],
        "coordinate_values": [1, 2, 4, 8, 16, 32],
        "R_basis": [1, 2], "B0_basis": [1, 2, 4], "J_basis": [1, 2, 4, 8],
        "canonical_delta": [1, 1, 1], "canonical_translation": [0, 0, 0],
        "index_convention": "All indices are zero-based; line bases use deterministic binary RREF order",
        "line_catalog": [{"basis": list(basis), "nonzero_points": list(span(basis)[1:])}
                         for basis in line_bases],
        "quotient_line_catalog": [list(basis) for basis in local_line_bases],
    })

    document["stage"] = "canonical_thirteen"
    core = [block((1, 2, 4), "B0")]
    for r, s, t in ((1, 2, 16), (2, 1, 32), (3, 1, 48)):
        for a, b in product(range(2), repeat=2):
            direction = 8 ^ (a * s) ^ (b * 4)
            offset = ((a ^ b) * s) ^ (a * 4)
            core.append(block((r, direction, t ^ offset), f"type2_r{r}_a{a}_b{b}"))
    fixed_owners = line_owners(core)
    assert len(core) == 13 and len(fixed_owners) == 91
    document["canonical_core_blocks"] = core

    document["stage"] = "forced_sixteen"
    forced_derivations = []
    for point in range(8, 16):
        old = [i for i in range(1, 13) if point in core[i]["nonzero_points"]]
        assert len(old) == 3
        beta = rref(core[old[0]]["rref_basis"] + core[old[1]]["rref_basis"])
        assert len(beta) == 5
        beta_points = set(span(beta))
        assert set(core[old[2]]["nonzero_points"]) <= beta_points
        quotient_basis, inverse = quotient_model(beta, point)
        old_lines = [quotient_line_index(core[i]["rref_basis"], inverse,
                                        local_index_by_mask) for i in old]
        assert all(not local_line_masks[i] & local_line_masks[j]
                   for i, j in combinations(old_lines, 2))
        completing = [i for i, mask in enumerate(local_line_masks)
                      if all(not mask & local_line_masks[j] for j in old_lines)]
        assert len(completing) == 2
        assert not local_line_masks[completing[0]] & local_line_masks[completing[1]]
        added = []
        for quotient_line in completing:
            raw = (point,) + tuple(image(v, quotient_basis)
                                   for v in local_line_bases[quotient_line])
            item = block(raw, f"forced_p{point}_q{quotient_line}")
            assert set(item["nonzero_points"]) & set(range(1, 16)) == {point}
            added.append(len(core))
            core.append(item)
        forced_derivations.append({"point": point, "old_type2_core_indices": old,
                                   "beta_basis": list(beta), "quotient_basis": list(quotient_basis),
                                   "old_quotient_line_indices": old_lines,
                                   "completing_quotient_line_indices": completing,
                                   "new_core_indices": added})
        check_resources()
    core_owners = line_owners(core)
    assert len(core) == 29 and len(core_owners) == 203
    core_point_degrees = Counter(point for item in core for point in item["nonzero_points"])
    assert all(core_point_degrees[p] == (1 if 4 <= p <= 7 else 3 if p >= 16 else 5)
               for p in range(1, 64))
    groups = []
    for low, high in ((8, 12), (12, 16)):
        group_indices = [i for i in range(13, 29)
                         if low <= next(p for p in core[i]["nonzero_points"] if p < 16) < high]
        degrees = Counter(p for i in group_indices for p in core[i]["nonzero_points"])
        assert len(group_indices) == 8 and len(degrees) == 28 and set(degrees.values()) == {2}
        assert all(len(set(core[i]["nonzero_points"]) & set(core[j]["nonzero_points"])) == 1
                   for i, j in combinations(group_indices, 2))
        groups.append({"J_points": list(range(low, high)), "core_indices": group_indices,
                       "support": sorted(degrees)})
    assert not set(groups[0]["support"]) & set(groups[1]["support"])
    assert set(groups[0]["support"]) | set(groups[1]["support"]) == set(range(8, 64))
    document.update({"forced_derivations": forced_derivations,
                     "canonical_core_line_indices": sorted(core_owners),
                     "canonical_core_point_degrees": [core_point_degrees[p] for p in range(1, 64)],
                     "forced_eight_cliques": groups})

    forced = core[13:]
    forced_owners = line_owners(forced)
    assert len(forced_owners) == 112
    forced_point_sets = [set(item["nonzero_points"]) for item in forced]
    document["forced_line_indices"] = sorted(forced_owners)
    document["stage"] = "sixteen_edges"
    point_order = [4, 5, 6, 7]
    normal_order = [8, 24, 40, 56]
    document["point_order"] = point_order
    document["hyperplane_normal_order"] = normal_order
    edges = []
    document["edges"] = edges
    weights = [[0] * 4 for _ in range(4)]
    edge_lookup = {}
    for row, point in enumerate(point_order):
        for column, normal in enumerate(normal_order):
            points = [v for v in range(64) if (v & normal).bit_count() % 2 == 0]
            beta = rref(points)
            assert len(beta) == 5
            quotient_basis, inverse = quotient_model(beta, point)
            fixed_line = quotient_line_index((1, 2, 4), inverse, local_index_by_mask)
            complements = [i for i, mask in enumerate(local_line_masks)
                           if not mask & local_line_masks[fixed_line]]
            assert len(complements) == 16
            spread_sets = set()
            disjoint_pair_count = 0
            for i, j in combinations(complements, 2):
                if local_line_masks[i] & local_line_masks[j]:
                    continue
                disjoint_pair_count += 1
                remaining = [k for k in complements if k not in (i, j)
                             and not local_line_masks[k] & local_line_masks[i]
                             and not local_line_masks[k] & local_line_masks[j]]
                assert len(remaining) == 2
                spread = tuple(sorted((i, j, *remaining)))
                assert all(not local_line_masks[a] & local_line_masks[b]
                           for a, b in combinations(spread, 2))
                spread_sets.add(spread)
            assert disjoint_pair_count == 48 and len(spread_sets) == 8
            available = []
            for quotient_line in complements:
                raw = (point,) + tuple(image(v, quotient_basis)
                                       for v in local_line_bases[quotient_line])
                item = block(raw, f"local_p{point}_n{normal}_q{quotient_line}")
                item_points = set(item["nonzero_points"])
                assert item_points & set(range(1, 16)) == {point}
                assert not set(item["line_indices"]) & set(fixed_owners)
                item["quotient_line_index"] = quotient_line
                item["forced_intersection_dimensions"] = [
                    len(item_points & old_points).bit_length() for old_points in forced_point_sets]
                item["fixed_thirteen_conflict_line_indices"] = []
                available.append(item)
            by_quotient = {item["quotient_line_index"]: i for i, item in enumerate(available)}
            options = []
            for spread in sorted(spread_sets):
                members = [by_quotient[i] for i in spread]
                new_owners = line_owners([available[i] for i in members])
                assert len(new_owners) == 28
                conflicts = []
                for line in sorted(set(new_owners) & set(forced_owners)):
                    conflicts.append({"line_index": line, "line_basis": list(line_bases[line]),
                                      "option_member_index": new_owners[line],
                                      "forced_member_index": forced_owners[line],
                                      "forced_core_index": 13 + forced_owners[line]})
                legal = not conflicts
                dimensions = [available[i]["forced_intersection_dimensions"] for i in members]
                assert legal == all(d <= 1 for row_values in dimensions for d in row_values)
                options.append({"quotient_line_indices": list(spread), "local_block_indices": members,
                                "new_line_indices": sorted(new_owners), "checked_forced_pairs": 64,
                                "conflicts": conflicts, "legal": legal})
            legal_options = [i for i, option in enumerate(options) if option["legal"]]
            edge = {"row": row, "column": column, "point": point, "hyperplane_normal": normal,
                    "hyperplane_basis": list(beta), "quotient_basis": list(quotient_basis),
                    "fixed_quotient_line_index": fixed_line,
                    "available_complement_blocks": available,
                    "disjoint_complement_pairs": disjoint_pair_count,
                    "options": options, "legal_option_indices": legal_options,
                    "weight": len(legal_options)}
            edges.append(edge)
            edge_lookup[row, column] = edge
            weights[row][column] = len(legal_options)
            check_resources()
    document["weight_matrix"] = weights
    assert len(edges) == 16 and sum(len(edge["options"]) for edge in edges) == 128
    document["edge_count"] = len(edges)
    document["local_spread_option_count"] = 128
    document["legal_local_spread_option_count"] = sum(sum(row) for row in weights)

    document["stage"] = "weighted_permanent"
    terms = []
    for assignment in permutations(range(4)):
        factors = [weights[row][column] for row, column in enumerate(assignment)]
        value = 1
        for factor in factors:
            value *= factor
        terms.append({"column_permutation": list(assignment), "factors": factors, "product": value})
    assert len(terms) == 24
    permanent = sum(term["product"] for term in terms)
    document["permanent_terms"] = terms
    document["weighted_permanent"] = permanent
    document["positive_matching_count"] = sum(term["product"] > 0 for term in terms)
    document["count_scope"] = (
        "Distinct 45-block sections on these fixed coordinates that preserve the canonical thirteen blocks "
        "and the focal four-space; not GL isomorphism classes and not seven-dimensional extensions")
    document["full_completion_cartesian_product_enumerated"] = False

    document["stage"] = "one_witness"
    if permanent:
        assignment = next(term["column_permutation"] for term in terms if term["product"])
        witness_blocks = list(core)
        choices = []
        for row, column in enumerate(assignment):
            edge = edge_lookup[row, column]
            option_index = edge["legal_option_indices"][0]
            option = edge["options"][option_index]
            witness_blocks.extend(edge["available_complement_blocks"][i]
                                  for i in option["local_block_indices"])
            choices.append({"row": row, "column": column, "option_index": option_index})
        owners = line_owners(witness_blocks)
        degrees = Counter(p for item in witness_blocks for p in item["nonzero_points"])
        assert len(witness_blocks) == 45 and len(owners) == 315
        assert all(degrees[p] == 5 for p in range(1, 64))
        assert len({tuple(item["rref_basis"]) for item in witness_blocks}) == 45
        document["witness"] = {"matching_choices": choices,
                               "blocks": witness_blocks,
                               "line_owner_by_651_original_lines": [owners.get(i) for i in range(651)],
                               "point_degrees_by_points_1_to_63": [degrees[p] for p in range(1, 64)],
                               "covered_line_count": 315, "uncovered_line_count": 336,
                               "verified": True,
                               "scope": "45-block six-dimensional section, not a complete q-Fano plane"}
        document["complete_sections_verified"] = 1
    else:
        document["witness"] = None
        document["complete_sections_verified"] = 0
    check_resources()
    document["stage"] = "finished"
    document["complete"] = True
    document["status"] = "complete_nonzero" if permanent else "complete_zero_requires_theory_review"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError("Use a fresh output path; never overwrite an earlier catalog")
    wall_started = monotonic()
    document = {"complete": False, "solver_called": False,
                "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                "cpu_limit_seconds": CPU_LIMIT, "memory_limit_bytes": MEMORY_LIMIT_BYTES,
                "cpu_enumeration_guard_seconds": CPU_ENUMERATION_GUARD,
                "python_version": sys.version}

    def stop(*_):
        raise CatalogLimit("CPU alarm reached")

    signal.signal(signal.SIGPROF, stop)
    signal.setitimer(signal.ITIMER_PROF, max(0.01, CPU_ENUMERATION_GUARD - process_time()))
    try:
        catalog(document)
    except Exception as error:
        document["complete"] = False
        document["status"] = "incomplete_or_failed"
        document["error_type"] = type(error).__name__
        document["error"] = str(error)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    document["cpu_seconds_total_before_write"] = process_time()
    document["wall_seconds_before_write"] = monotonic() - wall_started
    document["peak_rss_bytes_before_write"] = peak_memory()
    args.output.write_text(json.dumps(document, indent=2, sort_keys=True) + "\n")
    after_cpu = process_time()
    after_rss = peak_memory()
    within_budget = after_cpu < CPU_LIMIT and after_rss < MEMORY_LIMIT_BYTES
    print(json.dumps({"complete": document["complete"], "status": document["status"],
                      "weight_matrix": document.get("weight_matrix"),
                      "weighted_permanent": document.get("weighted_permanent"),
                      "cpu_seconds_total_after_write": after_cpu,
                      "peak_rss_bytes_after_write": after_rss,
                      "within_budget": within_budget}, sort_keys=True))
    return 0 if document["complete"] and within_budget and document.get("weighted_permanent", 0) > 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
