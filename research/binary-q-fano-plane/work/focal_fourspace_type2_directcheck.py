"""Independently verify one frozen type2 catalog; never import its producer.

Normals are searched among all fifteen nonzero characters of J.  All 12870
eight-edge weights are recalculated by their seventy four-edge subsets,
rather than by pairs of feasible supports.  Offsets are verified as affine
solution spaces, without enumerating their Cartesian products.
"""

from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import resource
import signal
import sys
from time import process_time


WORK = Path(__file__).resolve().parent
PRODUCER = WORK / "focal_fourspace_type2_catalog.py"
CERTIFICATE = WORK / "data/focal-fourspace-type2-catalog.json"
CANONICAL = WORK / "data/focal-fourspace-completion-catalog.json"
OUTPUT = WORK / "data/focal-fourspace-type2-directcheck.json"
RUN_OUTPUT = WORK / "data/focal-fourspace-type2-directcheck-run.json"
EXPECTED_HASHES = {
    "producer": "6d2b0e805ddb3347e1b6eaf452bccffcb9b90cf7017541864ace47694caa8a0c",
    "certificate": "96651f7fa9c8df13dfa4547a8e0442ee5e73c2e66a7d4d1c3e075bdacc15d74c",
    "canonical": "8a131cf39163ba5c0580d154193be10c3e9dd9cdbbe2839fcb48b76d0f54c457",
}
CPU_HARD_SECONDS = 2
CPU_SOFT_SECONDS = 1.5
RSS_STOP_BYTES = 90_000_000
RSS_CHECK_BYTES = 100_000_000


def peak_rss():
    value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(value if sys.platform == "darwin" else value * 1024)


def stop(signum, frame):
    raise TimeoutError("independent verification CPU deadline")


def guard():
    if process_time() >= CPU_SOFT_SECONDS:
        raise TimeoutError("independent verification CPU deadline")
    if peak_rss() >= RSS_STOP_BYTES:
        raise MemoryError("peak RSS sampling stop threshold")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def parity(value):
    return value.bit_count() % 2


def binary_rank(values):
    """Incremental highest-bit basis; no RREF or affine solver."""
    basis = {}
    for value in values:
        while value:
            leading = value.bit_length() - 1
            if leading in basis:
                value ^= basis[leading]
            else:
                basis[leading] = value
                break
    return len(basis)


def lines_in(points):
    return {tuple(sorted((a, b, a ^ b)))
            for a, b in combinations(points, 2)}


def block_geometry(basis):
    assert len(basis) == 3 and all(0 < x < 128 for x in basis)
    a, b, c = basis
    points = frozenset((a, b, c, a ^ b, a ^ c, b ^ c, a ^ b ^ c))
    assert len(points) == 7 and 0 not in points
    lines = lines_in(points)
    assert len(lines) == 7
    return points, lines


def verify(report):
    paths = {"producer": PRODUCER, "certificate": CERTIFICATE, "canonical": CANONICAL}
    before = {name: digest(path) for name, path in paths.items()}
    assert before == EXPECTED_HASHES
    report["bound_sha256_before"] = before
    report["verifier_sha256"] = digest(Path(__file__))
    data = json.loads(CERTIFICATE.read_bytes())
    canonical = json.loads(CANONICAL.read_bytes())
    guard()
    assert data["complete"] and data["support_catalog_complete"] and data["weighted_count_complete"]
    assert data["source_sha256"] == before["producer"]
    assert data["section_input_sha256"] == before["canonical"]
    assert data["counts_are_for_labeled_quotient_directions"]
    assert data["full_design_completion_is_not_asserted"]
    assert canonical["complete"] and canonical["witness"]["verified"]

    old_bases = [item["construction_basis"] for item in canonical["witness"]["blocks"]]
    assert len(old_bases) == 45
    old_geometry = [block_geometry(basis) for basis in old_bases]
    assert len({ps for ps, unused in old_geometry}) == 45
    assert Counter(p for ps, unused in old_geometry for p in ps) == Counter({p: 5 for p in range(1, 64)})
    old_lines = set()
    for unused, lines in old_geometry:
        assert old_lines.isdisjoint(lines)
        old_lines.update(lines)
    assert len(old_lines) == 315
    j_lines = lines_in(range(1, 16))
    residual = j_lines - old_lines
    assert len(j_lines) == 35 and len(residual) == 16
    edges = []
    for r in range(4):
        for s in range(4):
            x, y = 8 + r, 12 + s
            edges.append(frozenset((x, y, x ^ y)))
    assert {tuple(sorted(ps)) for ps in edges} == residual
    assert len(data["edge_catalog"]) == 16
    for edge, record in enumerate(data["edge_catalog"]):
        assert record == {"edge_id": edge, "X_index": edge // 4, "Y_index": edge % 4,
                          "P_index": (edge // 4) ^ (edge % 4), "line_points": sorted(edges[edge])}

    # Search complete point sets, without the producer's gamma formula.
    containing = [{n for n in range(1, 16) if all(parity(n & p) == 0 for p in ps)}
                  for ps in edges]
    pair_normal = {}
    for a, b in combinations(range(16), 2):
        normals = [n for n in range(1, 16)
                   if all(parity(n & p) == 0 for p in edges[a] | edges[b])]
        assert len(normals) == (1 if edges[a] & edges[b] else 0)
        pair_normal[a, b] = normals[0] if normals else None
    rectangles = [{"J_hyperplane_normal": n,
                   "edge_ids": [e for e in range(16) if n in containing[e]]}
                  for n in range(1, 16) if any(n in containing[e] for e in range(16))]
    assert len(rectangles) == 12
    for rectangle in rectangles:
        assert len(rectangle["edge_ids"]) == 4
        rectangle["support_mask"] = sum(1 << e for e in rectangle["edge_ids"])
    assert data["forbidden_rectangle_catalog"] == rectangles

    supports = data["support_catalog"]
    assert len(supports) == 1820
    weights = {}
    distribution = Counter()
    stars = []
    bad_triple_set = set()
    bad_triple_incidence_count = valid_count = invalid_count = 0
    for index, selected in enumerate(combinations(range(16), 4)):
        if index % 64 == 0:
            guard()
        item = supports[index]
        mask = sum(1 << e for e in selected)
        assert item["support_index"] == index and item["edge_ids"] == list(selected)
        assert item["support_mask"] == mask and mask not in weights
        expected_rows = []
        for i, j in combinations(range(4), 2):
            normal = pair_normal[selected[i], selected[j]]
            if normal is None:
                continue
            variable_mask = sum(parity(normal & coordinate) << (2 * position + bit)
                                for position in (i, j)
                                for bit, coordinate in enumerate((1, 2)))
            expected_rows.append({"support_positions": [i, j],
                                  "edge_ids": [selected[i], selected[j]],
                                  "J_hyperplane_normal": normal,
                                  "variable_mask": variable_mask, "rhs": 1})
        assert item["linear_rows"] == expected_rows
        rows = [row["variable_mask"] for row in expected_rows]
        augmented = [row | 256 for row in rows]
        rank, augmented_rank = binary_rank(rows), binary_rank(augmented)
        assert item["meeting_pair_count"] == len(rows)
        assert item["rank"] == rank and item["augmented_rank"] == augmented_rank
        bad = {}
        for triple in combinations(selected, 3):
            normals = set.intersection(*(containing[e] for e in triple))
            if normals:
                assert len(normals) == 1
                bad[triple] = next(iter(normals))
                bad_triple_set.add(triple)
                bad_triple_incidence_count += 1
        consistent = rank == augmented_rank
        assert item["consistent"] == consistent == (not bad)
        if consistent:
            valid_count += 1
            particular = item["particular_offset_mask"]
            nullspace = item["nullspace_offset_masks"]
            assert 0 <= particular < 256 and all(0 < v < 256 for v in nullspace)
            assert all(parity(row & particular) == 1 for row in rows)
            assert all(parity(row & v) == 0 for row in rows for v in nullspace)
            assert len(nullspace) == binary_rank(nullspace) == 8 - rank
            pivots, free = item["pivot_columns"], item["free_columns"]
            assert pivots == sorted(set(pivots)) and free == sorted(set(free))
            assert set(pivots).isdisjoint(free) and sorted(pivots + free) == list(range(8))
            assert len(pivots) == rank
            reduced = item["rref_augmented_masks"]
            assert len(reduced) == rank and all(0 < row < 512 for row in reduced)
            assert binary_rank(reduced) == binary_rank(augmented + reduced) == rank
            for i, row in enumerate(reduced):
                assert (row & 255) & ((1 << pivots[i]) - 1) == 0
                assert all(((row >> pivot) & 1) == (i == j) for j, pivot in enumerate(pivots))
            assert rank == (5 if len(rows) == 6 else len(rows))
            if len(rows) == 6:
                common = set.intersection(*(set(edges[e]) for e in selected))
                assert common == {item["four_line_star_point"]}
                stars.append(item["four_line_star_point"])
            weight = 1 << (8 - rank)
        else:
            invalid_count += 1
            certificate = item["inconsistency_certificate"]
            triple = tuple(certificate["three_edge_ids"])
            assert triple in bad and bad[triple] == certificate["J_hyperplane_normal"]
            weight = 0
        assert item["weight"] == weight
        weights[mask] = weight
        distribution[len(rows), rank, weight] += 1
    assert (valid_count, invalid_count) == (1232, 588)
    assert len(bad_triple_set) == 48 and bad_triple_incidence_count == 624
    assert sorted(stars) == list(range(4, 16))
    assert data["support_distribution"] == [
        {"meeting_pair_count": m, "rank": rank, "weight": weight, "count": count}
        for (m, rank, weight), count in sorted(distribution.items())]
    assert data["support_count"] == 1820 and data["valid_support_count"] == valid_count
    assert data["invalid_support_count"] == invalid_count

    # Exactly 12870 * 70 direct terms, including every zero-weight support.
    saved_eight = {item["edge_mask"]: item["ordered_two_direction_count"]
                   for item in data["eight_edge_weight_catalog"]}
    assert len(saved_eight) == len(data["eight_edge_weight_catalog"]) == 12870
    eight = {}
    direct_term_count = direct_valid_terms = 0
    for index, chosen_edges in enumerate(combinations(range(16), 8)):
        if index % 128 == 0:
            guard()
        bits = tuple(1 << e for e in chosen_edges)
        mask = sum(bits)
        value = 0
        for a, b, c, d in combinations(bits, 4):
            subset = a | b | c | d
            left_weight, right_weight = weights[subset], weights[mask ^ subset]
            value += left_weight * right_weight
            if left_weight and right_weight:
                direct_valid_terms += 1
            direct_term_count += 1
        assert value == saved_eight[mask]
        assert 0 <= value <= 70 * 256 ** 2
        eight[mask] = value
    assert eight.keys() == saved_eight.keys() and direct_term_count == 900900
    assert direct_valid_terms == 2 * data["disjoint_unordered_valid_support_pair_count"]
    assert data["support_pair_check_count"] == valid_count * (valid_count - 1) // 2
    total = sum(value * eight[65535 ^ mask] for mask, value in eight.items())
    zero_count = sum(value == 0 for value in eight.values())
    assert data["eight_edge_mask_count"] == len(eight) == 12870
    assert data["zero_eight_edge_mask_count"] == zero_count
    assert data["four_labeled_direction_extension_count"] == total
    assert data["four_labeled_direction_extension_count_decimal"] == str(total)
    assert 0 < total <= 63063000 * (1 << 32)

    witness = data["witness"]
    bases = witness["all_original_construction_bases"]
    assert witness["verified"] and witness["block_count"] == len(bases) == 61
    assert bases[:45] == old_bases
    geometry = [block_geometry(basis) for basis in bases]
    assert len({ps for ps, unused in geometry}) == 61
    occupied = set()
    for unused, lines in geometry:
        assert occupied.isdisjoint(lines)
        occupied.update(lines)
    assert len(occupied) == witness["distinct_line_count"] == 427
    assert witness["covered_line_points"] == [list(line) for line in sorted(occupied)]
    assert j_lines <= occupied
    new = witness["new_type2_blocks"]
    assert len(new) == 16 and [item["construction_basis"] for item in new] == bases[45:]
    directions = Counter()
    used_edges = set()
    by_direction = {q: [] for q in range(4, 8)}
    for item, (ps, unused) in zip(new, geometry[45:]):
        edge, direction = item["edge_id"], item["quotient_direction"]
        assert 0 <= edge < 16 and direction in by_direction and edge not in used_edges
        assert {p for p in ps if p < 16} == {p for p in ps if p < 64} == set(edges[edge])
        assert {p >> 4 for p in ps if p >= 16} == {direction}
        offset = item["offset_R_coordinate"]
        assert 0 <= offset < 4 and ((direction << 4) | offset) in ps
        assert {p & 15 for p in ps if p >= 16} == {offset} | {offset ^ p for p in edges[edge]}
        directions[direction] += 1
        used_edges.add(edge)
        by_direction[direction].append(item)
    assert directions == Counter({q: 4 for q in range(4, 8)}) and used_edges == set(range(16))
    selected = witness["selected_support"]
    assert len(selected) == 4 and {item["quotient_direction"] for item in selected} == set(range(4, 8))
    for item in selected:
        direction = item["quotient_direction"]
        support = supports[item["support_index"]]
        actual = sorted(by_direction[direction], key=lambda entry: entry["edge_id"])
        assert item["original_direction_vector"] == direction << 4
        assert [entry["edge_id"] for entry in actual] == support["edge_ids"]
        assert item["support_mask"] == support["support_mask"]
        offset_mask = sum(entry["offset_R_coordinate"] << (2 * i) for i, entry in enumerate(actual))
        assert item["particular_offset_mask"] == support["particular_offset_mask"] == offset_mask

    guard()
    after = {name: digest(path) for name, path in paths.items()}
    assert after == before and digest(Path(__file__)) == report["verifier_sha256"]
    report.update({"complete": True, "status": "PASS_INDEPENDENT_TYPE2_CERTIFICATE_AUDIT",
                   "bound_sha256_after": after, "verified_supports": len(supports),
                   "valid_supports": valid_count, "invalid_supports": invalid_count,
                   "verified_bad_triples": len(bad_triple_set),
                   "bad_triple_support_incidences": bad_triple_incidence_count,
                   "verified_affine_solution_spaces": valid_count,
                   "verified_eight_edge_weights": len(eight),
                   "direct_four_subset_terms": direct_term_count,
                   "direct_positive_weight_terms": direct_valid_terms,
                   "disjoint_unordered_valid_support_pairs": direct_valid_terms // 2,
                   "producer_reported_support_pair_checks_verified": data["support_pair_check_count"],
                   "zero_eight_edge_weights": zero_count,
                   "four_labeled_direction_extension_count": total,
                   "four_labeled_direction_extension_count_decimal": str(total),
                   "witness_blocks": len(bases), "witness_distinct_lines": len(occupied),
                   "head_45_bases_equal_canonical_input": True,
                   "new_direction_counts": dict(directions), "residual_J_lines_used_once": 16})


def write_new(path, value):
    with path.open("x") as handle:
        json.dump(value, handle, indent=2, sort_keys=True)
        handle.write("\n")


def main():
    if OUTPUT.exists() or RUN_OUTPUT.exists():
        raise SystemExit("Refusing to overwrite an independent audit output")
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_HARD_SECONDS, CPU_HARD_SECONDS))
    signal.signal(signal.SIGPROF, stop)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, CPU_SOFT_SECONDS - process_time()))
    report = {"complete": False, "status": "NOT_VERIFIED",
              "scope": "Fixed canonical 45-section and sixteen added type2 blocks only",
              "original_producer_imported_or_executed": False,
              "offset_cartesian_product_enumerated": False,
              "full_design_completion_is_not_asserted": True,
              "budget": {"hard_cpu_seconds": CPU_HARD_SECONDS,
                         "analysis_cpu_deadline_seconds": CPU_SOFT_SECONDS,
                         "rss_sample_stop_bytes": RSS_STOP_BYTES,
                         "peak_rss_check_bytes": RSS_CHECK_BYTES,
                         "memory_limit_method": "peak RSS monitoring, not a hard address-space limit"}}
    code = 0
    try:
        verify(report)
    except Exception as error:
        report.update({"complete": False, "status": "INDEPENDENT_AUDIT_NOT_VERIFIED",
                       "error": f"{type(error).__name__}: {error}"})
        code = 2
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    report["process_cpu_seconds_before_write"] = process_time()
    report["peak_rss_before_write_bytes"] = peak_rss()
    write_new(OUTPUT, report)
    after_cpu, after_rss = process_time(), peak_rss()
    within = after_cpu < CPU_HARD_SECONDS and after_rss < RSS_CHECK_BYTES
    if not within:
        code = 2
    run = {"status_after_audit_write": "PASS" if code == 0 else "NOT_VERIFIED",
           "audit_output": OUTPUT.name, "audit_sha256": digest(OUTPUT),
           "verifier_sha256": digest(Path(__file__)),
           "process_cpu_seconds_after_audit_write": after_cpu,
           "peak_rss_after_audit_write_bytes": after_rss,
           "within_budget": within, "exit_code_after_audit_write": code,
           "acceptance_requires": "Actual exit 0 and final stdout final_within_budget true and final_exit_code 0"}
    write_new(RUN_OUTPUT, run)
    final_cpu, final_rss = process_time(), peak_rss()
    final_within = final_cpu < CPU_HARD_SECONDS and final_rss < RSS_CHECK_BYTES
    if not final_within:
        code = 2
    run.update({"status": "PASS" if code == 0 else "NOT_VERIFIED", "exit_code": code,
                "run_output": RUN_OUTPUT.name, "run_sha256": digest(RUN_OUTPUT),
                "process_cpu_seconds_after_all_writes": final_cpu,
                "peak_rss_after_all_writes_bytes": final_rss,
                "final_within_budget": final_within, "final_exit_code": code})
    print(json.dumps(run, sort_keys=True))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
