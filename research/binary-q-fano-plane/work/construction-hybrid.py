"""Read-only triangle-cover diagnostic for explicit three-donor packing pools.

A complete cover by 314 pairwise-conflicting triples is an upper-bound
certificate, not a packing construction. An unfinished cover search proves
nothing about the pool's maximum packing size.
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
import resource
import time


def multiply(a, b):
    answer = 0
    while b:
        if b & 1:
            answer ^= a
        b >>= 1
        a <<= 1
        if a & 128:
            a ^= 131
    return answer


def point_set(basis):
    points = [0]
    for vector in basis:
        points += [point ^ vector for point in points]
    assert len(set(points)) == 8
    return tuple(sorted(points[1:]))


def block_lines(points):
    return frozenset(tuple(sorted((a, b, a ^ b)))
                     for a, b in combinations(points, 2))


def load_parts(directory, scalars):
    parts, sources = [], []
    for seed, scalar in enumerate(scalars):
        path = directory / f"construction-residual-orbit{seed}-k34.json"
        data = json.loads(path.read_text())
        part = [point_set([multiply(scalar, v) for v in basis])
                for basis in data["blocks"]]
        assert len(part) == len(set(part)) == 314
        lines = [block_lines(points) for points in part]
        assert all(len(row) == 7 for row in lines)
        assert len(set().union(*lines)) == 7 * 314
        parts.append(part)
        sources.append({"path": path.name,
                        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                        "scalar": scalar,
                        "matrix_columns": [multiply(scalar, 1 << i) for i in range(7)]})
    return parts, sources


def triangles(parts):
    lines = [[block_lines(points) for points in part] for part in parts]
    owners = [{line: i for i, row in enumerate(part) for line in row}
              for part in lines]
    adjacency = {}
    for left, right in combinations(range(3), 2):
        adjacency[left, right] = [set(owners[right][line] for line in row
                                      if line in owners[right]) for row in lines[left]]
    edges = []
    for a, through in enumerate(adjacency[0, 1]):
        for b in sorted(through):
            for c in sorted(adjacency[0, 2][a] & adjacency[1, 2][b]):
                edges.append((a, 314+b, 628+c))
    masks = [sum(1 << v for v in edge) for edge in edges]
    by_vertex = [[] for _ in range(942)]
    for i, edge in enumerate(edges):
        for v in edge:
            by_vertex[v].append(i)
    return edges, masks, by_vertex, lines


def exact_cover(edges, masks, by_vertex, seconds):
    deadline = time.process_time() + seconds
    nodes = 0
    timeout = False
    best_depth = 0

    def visit(remaining, chosen):
        nonlocal nodes, timeout, best_depth
        nodes += 1
        best_depth = max(best_depth, len(chosen))
        if nodes & 31 == 1 and time.process_time() >= deadline:
            timeout = True
            return None
        if not remaining:
            return chosen
        options = None
        todo = remaining
        while todo:
            bit = todo & -todo
            v = bit.bit_length()-1
            todo ^= bit
            eligible = [i for i in by_vertex[v] if masks[i] & remaining == masks[i]]
            if not eligible:
                return None
            if options is None or len(eligible) < len(options):
                options = eligible
                if len(options) == 1:
                    break
        for i in options:
            answer = visit(remaining ^ masks[i], chosen + [i])
            if answer is not None or timeout:
                return answer
        return None

    result = visit((1 << len(by_vertex))-1, [])
    return result, {"status": "FOUND" if result is not None else
                              "TIME_LIMIT" if timeout else "NO_TRIANGLE_FACTOR",
                    "nodes": nodes, "maximum_partial_depth": best_depth}


def matching(neighbors, old_count):
    mate = [-1] * old_count

    def augment(u, seen):
        for v in neighbors[u]:
            if v not in seen:
                seen.add(v)
                if mate[v] < 0 or augment(mate[v], seen):
                    mate[v] = u
                    return True
        return False

    cardinality = sum(augment(u, set()) for u in range(len(neighbors)))
    return cardinality, mate


def pair_data(old, donor):
    old = tuple(old)
    common = set(old) & set(donor)
    candidates = tuple(sorted(set(donor)-common))
    owner = {line: i for i, block in enumerate(old) for line in block_lines(block)}
    neighborhoods = [tuple(sorted({owner[line] for line in block_lines(block)
                                   if line in owner})) for block in candidates]
    cardinality, mate = matching(neighborhoods, len(old))
    return old, common, candidates, neighborhoods, cardinality, mate


def gain_certificate(old, donor):
    old, common, candidates, neighborhoods, cardinality, mate = pair_data(old, donor)
    gain = len(candidates)-cardinality
    if not gain:
        return 0, None
    reached = set(range(len(candidates))) - set(mate)
    queue, removed = list(sorted(reached)), set()
    for u in queue:
        for v in neighborhoods[u]:
            removed.add(v)
            assert mate[v] >= 0
            if mate[v] not in reached:
                reached.add(mate[v])
                queue.append(mate[v])
    result = sorted((set(old)-{old[v] for v in removed})
                    | {candidates[u] for u in reached})
    assert len(result) == len(old)+gain
    assert len(set().union(*(block_lines(block) for block in result))) == 7*len(result)
    return gain, result


def neutral_closures(old, donor):
    old, common, candidates, neighborhoods, cardinality, mate = pair_data(old, donor)
    assert cardinality == len(candidates)
    assert len(old) == len(donor)
    assert all(v >= 0 or old[i] in common for i, v in enumerate(mate))
    directed = [set(mate[v] for v in row) for row in neighborhoods]
    assert all(-1 not in row for row in directed)
    closures = []
    for root in range(len(candidates)):
        reached, queue = {root}, [root]
        for u in queue:
            for v in directed[u]:
                if v not in reached:
                    reached.add(v)
                    queue.append(v)
        closures.append(frozenset(reached))
    sccs = {}
    for u, closure in enumerate(closures):
        sccs.setdefault(closure, []).append(u)
    # Equal descendant closures are exactly the strongly connected components.
    distinct = set(closures) | {frozenset()}
    complete = len(sccs) <= 15
    if complete:
        components = list(sccs.values())
        distinct = set()
        for mask in range(1 << len(components)):
            reached = frozenset(u for i, component in enumerate(components)
                                if mask & (1 << i) for u in component)
            if all(closures[u] <= reached for u in reached):
                distinct.add(reached)
    distinct = sorted(distinct, key=lambda row: (len(row), tuple(sorted(row))))
    summary = {"noncommon_count": len(candidates),
               "scc_size_histogram": dict(sorted(Counter(map(len, sccs.values())).items())),
               "all_closed_sets_enumerated": complete,
               "closed_set_sizes": [len(row) for row in distinct]}
    for reached in distinct:
        removed = {v for u in reached for v in neighborhoods[u]}
        assert len(removed) == len(reached)
        result = sorted((set(old)-{old[v] for v in removed})
                        | {candidates[u] for u in reached})
        assert len(result) == len(old)
        assert len(set().union(*(block_lines(block) for block in result))) == 7*len(result)
        yield summary, result


def analyze_neutral(parts, seconds):
    deadline = time.process_time() + seconds
    seen = set()
    pair_summaries, checked, best = [], 0, None
    completed = True
    for i, j in combinations(range(3), 2):
        k = 3-i-j
        first = True
        for summary, hybrid in neutral_closures(parts[i], parts[j]):
            if first:
                pair_summaries.append({"pair": [i, j], **summary})
                first = False
            key = tuple(hybrid), k
            if key in seen:
                continue
            seen.add(key)
            gain, result = gain_certificate(hybrid, parts[k])
            checked += 1
            if gain:
                best = {"gain": gain, "points": result,
                        "first_pair": [i, j], "third_donor": k}
                break
            if time.process_time() >= deadline:
                completed = False
                break
        if best is not None or not completed:
            break
    return {"pair_summaries": pair_summaries,
            "unique_hybrids_checked": checked,
            "all_requested_closures_completed": completed,
            "positive_exchange": best}


def extend_fourth_cover(parts, factor, directory, triangle_pool, seconds):
    path = directory / "construction-residual-orbit3-k34.json"
    data = json.loads(path.read_text())
    fourth = [point_set(basis) for basis in data["blocks"]]
    fourth_lines = [block_lines(block) for block in fourth]
    owner = {line: i for i, row in enumerate(fourth_lines) for line in row}
    assert len(fourth) == len(set(fourth)) == 314
    assert len(owner) == 2198
    rows = []
    for triple in factor:
        candidates = set(range(314))
        for v in triple:
            candidates &= {owner[line] for line in block_lines(parts[v // 314][v % 314])
                           if line in owner}
        rows.append(tuple(sorted(candidates)))
    cardinality, mate = matching(rows, 314)
    report = {"candidate_count": len(set().union(*map(set, parts), set(fourth))),
              "fourth_source_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
              "matching_cardinality": cardinality,
              "common_neighbor_degree_histogram": dict(sorted(Counter(map(len, rows)).items()))}
    if cardinality == 314:
        quads = [tuple(factor[u]) + (942+v,) for v, u in enumerate(mate)]
        all_parts = parts + [fourth]
        assert sorted(v for row in quads for v in row) == list(range(1256))
        for row in quads:
            actual = [block_lines(all_parts[v // 314][v % 314]) for v in row]
            assert all(a & b for a, b in combinations(actual, 2))
        report["four_clique_factor"] = quads
        report["exact_pool_maximum"] = 314
    else:
        quads = []
        for triple in triangle_pool:
            candidates = set(range(314))
            for v in triple:
                candidates &= {owner[line] for line in block_lines(parts[v // 314][v % 314])
                               if line in owner}
            quads.extend(tuple(triple) + (942+v,) for v in sorted(candidates))
        masks = [sum(1 << v for v in quad) for quad in quads]
        by_vertex = [[] for _ in range(1256)]
        for i, quad in enumerate(quads):
            for v in quad:
                by_vertex[v].append(i)
        answer, search = exact_cover(quads, masks, by_vertex, seconds)
        report["full_four_clique_search"] = search
        report["full_four_clique_count"] = len(quads)
        report["four_clique_free_vertices"] = [v for v, row in enumerate(by_vertex) if not row]
        if answer is not None:
            chosen = [quads[i] for i in answer]
            all_parts = parts + [fourth]
            assert len(chosen) == 314
            assert sorted(v for row in chosen for v in row) == list(range(1256))
            for row in chosen:
                actual = [block_lines(all_parts[v // 314][v % 314]) for v in row]
                assert all(a & b for a, b in combinations(actual, 2))
            report["four_clique_factor"] = chosen
            report["exact_pool_maximum"] = 314
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scalars", type=int, nargs=3, default=[1, 2, 3])
    parser.add_argument("--search-cpu-seconds", type=float, default=0.6)
    parser.add_argument("--neutral-cpu-seconds", type=float, default=0)
    parser.add_argument("--fourth-identity", action="store_true")
    parser.add_argument("--output", type=Path,
                        default=Path("/private/tmp/construction-hybrid-diagnostic.json"))
    args = parser.parse_args()
    started = time.process_time()
    assert all(1 <= scalar <= 127 for scalar in args.scalars)
    parts, sources = load_parts(Path(__file__).parent / "data", args.scalars)
    edges, masks, by_vertex, lines = triangles(parts)
    report = {"sources": sources,
              "candidate_count": len(set().union(*map(set, parts))),
              "labelled_vertex_count": 942,
              "triangle_count": len(edges),
              "triangle_degree_histogram": dict(sorted(Counter(map(len, by_vertex)).items())),
              "triangle_free_vertices": [v for v, row in enumerate(by_vertex) if not row],
              "triangles": edges,
              "is_complete_design": False}
    answer, search = exact_cover(edges, masks, by_vertex, args.search_cpu_seconds)
    report["search"] = search
    if args.neutral_cpu_seconds:
        report["neutral_hybrid"] = analyze_neutral(parts, args.neutral_cpu_seconds)
    if answer is not None:
        chosen = [edges[i] for i in answer]
        assert len(chosen) == 314
        assert sorted(v for edge in chosen for v in edge) == list(range(942))
        for edge in chosen:
            rows = [lines[v // 314][v % 314] for v in edge]
            assert all(left & right for left, right in combinations(rows, 2))
        report["triangle_factor"] = chosen
        report["exact_pool_maximum"] = 314
        if args.fourth_identity:
            report["fourth_donor"] = extend_fourth_cover(
                parts, chosen, Path(__file__).parent / "data", edges,
                args.search_cpu_seconds)
    report["cpu_seconds"] = time.process_time()-started
    report["peak_rss_bytes"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    concise = {key: value for key, value in report.items()
               if key not in ("triangles", "triangle_factor", "sources")}
    if "fourth_donor" in concise:
        concise["fourth_donor"] = {key: value for key, value in concise["fourth_donor"].items()
                                    if key != "four_clique_factor"}
    print(json.dumps(concise, indent=2))


if __name__ == "__main__":
    main()
