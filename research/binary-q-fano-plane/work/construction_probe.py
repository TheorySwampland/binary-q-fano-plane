"""Explicit binary plane packing by graph codes and verified affine trades.

No claim of constructing a q-Fano plane is made for a partial packing.
Run from the research unit with: uv run work/construction_probe.py
"""

from __future__ import annotations

from collections import Counter, deque
from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations
import argparse
import json
from pathlib import Path
import subprocess
import time

from finite_geometry import (
    build_geometry, enumerate_subspaces, reduced_basis, span_vectors, vector_mask,
)


def multiply(x, y):
    """F_16 multiplication modulo X^4 + X + 1."""
    result = 0
    while y:
        if y & 1:
            result ^= x
        y >>= 1
        x <<= 1
        if x & 16:
            x ^= 0b10011
    return result


def evaluate(parameter, x):
    a, b = parameter & 15, parameter >> 4
    return multiply(a, x) ^ multiply(b, multiply(x, x))


def h_parameter(c, t):
    return multiply(c, multiply(t, t)) | (multiply(c, t) << 4)


def xor_coset_representatives(subspace, n):
    remaining = set(range(1 << n))
    representatives = []
    while remaining:
        representative = min(remaining)
        representatives.append(representative)
        remaining.difference_update(representative ^ x for x in subspace)
    return tuple(representatives)


def parallelism():
    lines = tuple(enumerate_subspaces(4, 2))
    masks = [vector_mask(basis) for basis in lines]
    spreads = tuple(
        chosen for chosen in combinations(range(35), 5)
        if sum(masks[i].bit_count() for i in chosen)
        == (masks[chosen[0]] | masks[chosen[1]] | masks[chosen[2]]
            | masks[chosen[3]] | masks[chosen[4]]).bit_count() == 15
    )
    spread_masks = [sum(1 << i for i in spread) for spread in spreads]
    assert len(spreads) == 56
    full = (1 << 35) - 1

    def extend(chosen, covered):
        if covered == full:
            return chosen
        options = [
            [i for i, mask in enumerate(spread_masks)
             if mask & (1 << line) and not (mask & covered)]
            for line in range(35) if not covered & (1 << line)
        ]
        choices = min(options, key=len)
        for i in choices:
            answer = extend(chosen + (i,), covered | spread_masks[i])
            if answer is not None:
                return answer
        return None

    chosen = extend((), 0)
    assert chosen is not None and len(chosen) == 7
    return lines, tuple(spreads[i] for i in chosen)


@dataclass(frozen=True)
class Trade:
    scalar: int
    representative: int
    removed: tuple[int, ...]
    added: tuple[int, ...]
    removed_mask: int
    line_mask: int


class Construction:
    def __init__(self):
        self.geometry = build_geometry(7)
        self.plane_index = {
            basis: i for i, basis in enumerate(self.geometry.plane_basis)
        }
        self.line_masks = tuple(
            sum(1 << line for line in lines) for lines in self.geometry.plane_lines
        )
        self.horizontal_mask = sum(
            1 << i for i, basis in enumerate(self.geometry.line_basis)
            if len(reduced_basis((x & 7 for x in basis), n=3)) == 2
        )
        assert self.horizontal_mask.bit_count() == 1792
        self.graphs = tuple(
            self.index(tuple(x | (evaluate(parameter, x) << 3) for x in (1, 2, 4)))
            for parameter in range(256)
        )
        self.domain_lines = tuple(enumerate_subspaces(3, 2))
        self.vertical_lines, self.parallelism = parallelism()
        self.trade_cache = {}
        assert len(set(self.graphs)) == 256
        self.verify(self.graphs)

    def index(self, basis):
        return self.plane_index[reduced_basis(basis, 7)]

    def used_lines(self, blocks):
        used = 0
        for block in blocks:
            mask = self.line_masks[block]
            assert not (used & mask)
            used |= mask
        return used

    def verify(self, blocks):
        assert len(set(blocks)) == len(blocks)
        used = self.used_lines(blocks)
        assert used.bit_count() == 7 * len(blocks)
        # Independent point-set pair check from finite_geometry masks.
        assert all(
            (self.geometry.plane_mask[a] & self.geometry.plane_mask[b]).bit_count() <= 1
            for a, b in combinations(blocks, 2)
        )
        profile = Counter(
            len(reduced_basis((x & 7 for x in self.geometry.plane_basis[i]), n=3))
            for i in blocks
        )
        return {
            "partial_packing_valid": True,
            "block_count": len(blocks),
            "covered_line_count": used.bit_count(),
            "uncovered_line_count": 2667 - used.bit_count(),
            "projection_rank_histogram": dict(sorted(profile.items())),
            "is_complete_design": len(blocks) == 381 and used.bit_count() == 2667,
        }

    def trade(self, scalar, representative):
        key = scalar, representative
        if key in self.trade_cache:
            return self.trade_cache[key]
        parameters = tuple(sorted(representative ^ h_parameter(scalar, t) for t in range(8)))
        added = []
        for u, v in self.domain_lines:
            domain = set(span_vectors((u, v)))
            delta = multiply(multiply(u, v), u ^ v)
            vertical = multiply(scalar, delta)
            for t in xor_coset_representatives(domain, 3):
                parameter = representative ^ h_parameter(scalar, t)
                added.append(self.index((
                    vertical << 3,
                    u | (evaluate(parameter, u) << 3),
                    v | (evaluate(parameter, v) << 3),
                )))
        used = self.used_lines(added)
        owners = self.used_lines(self.graphs[p] for p in parameters)
        assert used & self.horizontal_mask == owners
        assert (used & self.horizontal_mask).bit_count() == 56
        assert len(added) == 14 and used.bit_count() == 98
        result = Trade(
            scalar, representative, parameters, tuple(added),
            sum(1 << p for p in parameters), used,
        )
        self.trade_cache[key] = result
        return result

    def fixed_scalar_trades(self, scalar):
        subspace = {h_parameter(scalar, t) for t in range(8)}
        return tuple(self.trade(scalar, representative)
                     for representative in xor_coset_representatives(subspace, 8))

    @staticmethod
    def compatible(a, b):
        return not (a.removed_mask & b.removed_mask or a.line_mask & b.line_mask)

    def make_packing(self, trades=(), *, align_scalar=1):
        removed = set()
        blocks = []
        for trade in trades:
            assert removed.isdisjoint(trade.removed)
            removed.update(trade.removed)
            blocks.extend(trade.added)
        blocks += [block for parameter, block in enumerate(self.graphs)
                   if parameter not in removed]
        used = self.used_lines(blocks)

        # Align each spread's unique line in delta(Lambda^2 U) with its domain point.
        r_lines = {
            p: {evaluate(h_parameter(align_scalar, t), p) for t in range(8)}
            for p in range(1, 8)
        }
        span_delta = set().union(*r_lines.values())
        assert len(span_delta) == 8
        assignments = {}
        for spread in self.parallelism:
            internal = [
                i for i in spread
                if set(span_vectors(self.vertical_lines[i])) <= span_delta
            ]
            assert len(internal) == 1
            vertical = set(span_vectors(self.vertical_lines[internal[0]]))
            p = next(p for p, values in r_lines.items() if values == vertical)
            assignments[p] = spread
        assert len(assignments) == 7
        skipped = []
        for p, spread in assignments.items():
            for line in spread:
                basis = self.vertical_lines[line]
                values = set(span_vectors(basis))
                for shift in xor_coset_representatives(values, 4):
                    candidate = self.index((
                        basis[0] << 3, basis[1] << 3, p | (shift << 3),
                    ))
                    if not (used & self.line_masks[candidate]):
                        blocks.append(candidate)
                        used |= self.line_masks[candidate]
                        break
                else:
                    skipped.append((p, line))
        for basis in enumerate_subspaces(4, 3):
            candidate = self.index(tuple(x << 3 for x in basis))
            if not (used & self.line_masks[candidate]):
                blocks.append(candidate)
                used |= self.line_masks[candidate]
                break
        result = self.verify(blocks)
        result["blocks"] = [list(self.geometry.plane_basis[i]) for i in blocks]
        result["trades"] = [
            {"scalar": t.scalar, "coset_representative": t.representative}
            for t in trades
        ]
        result["skipped_rank_one_slots"] = skipped
        result["parallelism"] = [
            [list(self.vertical_lines[i]) for i in spread]
            for spread in self.parallelism
        ]
        result["pure_addition_candidate_count"] = sum(
            not (used & mask) for mask in self.line_masks
        )
        return result


def complete_trade_graph(construction):
    trades = tuple(t for scalar in range(1, 16)
                   for t in construction.fixed_scalar_trades(scalar))
    adjacency = [0] * len(trades)
    for i, j in combinations(range(len(trades)), 2):
        if construction.compatible(trades[i], trades[j]):
            adjacency[i] |= 1 << j
            adjacency[j] |= 1 << i
    histogram = Counter()
    example = {}
    maximum_cliques = []
    largest = 0

    def extend(prefix, candidates):
        nonlocal largest, maximum_cliques
        while candidates:
            bit = candidates & -candidates
            candidates ^= bit
            i = bit.bit_length() - 1
            chosen = prefix + (i,)
            size = len(chosen)
            histogram[size] += 1
            example.setdefault(size, chosen)
            if size > largest:
                largest = size
                maximum_cliques = [chosen]
            elif size == largest:
                maximum_cliques.append(chosen)
            extend(chosen, candidates & adjacency[i])

    extend((), (1 << len(trades)) - 1)
    report = {
        "node_count": len(trades),
        "edge_count": sum(mask.bit_count() for mask in adjacency) // 2,
        "degree_histogram": dict(Counter(mask.bit_count() for mask in adjacency)),
        "clique_count": dict(sorted(histogram.items())),
        "maximum_clique_size": largest,
        "maximum_clique_count": len(maximum_cliques),
        "maximum_clique_example": [
            [trades[i].scalar, trades[i].representative]
            for i in example[largest]
        ],
        "restricted_family_block_upper_bound": 256 + 6 * largest + 35,
        "enumeration_method": (
            "Every clique is visited exactly once with strictly increasing node "
            "indices; child candidates are intersected with the new node's neighbors."
        ),
    }
    return trades, adjacency, maximum_cliques, report


def four_clique_orbits(trades, cliques):
    """Normalize all four-cliques by valid block-preserving linear maps."""
    index = {(trade.scalar, trade.representative): i for i, trade in enumerate(trades)}
    canonical = {
        c: [min(p ^ h_parameter(c, t) for t in range(8)) for p in range(256)]
        for c in range(1, 16)
    }

    def normalized(c, p):
        return index[c, canonical[c][p]]

    pair = {index[1, 0], index[1, h_parameter(1, 8)]}
    normal = {clique for clique in cliques if pair <= set(clique)}
    assert len(normal) == 128
    normalization_fibres = Counter()
    assert {multiply(x, x) for x in range(8)} == set(range(8))
    for clique in cliques:
        multiplicities = Counter(trades[i].scalar for i in clique)
        assert sorted(multiplicities.values()) == [1, 1, 2]
        repeated = next(c for c, count in multiplicities.items() if count == 2)
        inverse = next(x for x in range(1, 16) if multiply(repeated, x) == 1)
        scaled = []
        for i in clique:
            trade = trades[i]
            parameter = (multiply(inverse, trade.representative & 15)
                         | (multiply(inverse, trade.representative >> 4) << 4))
            scaled.append((multiply(inverse, trade.scalar), parameter))
        translation = next(p for c, p in scaled if c == 1)
        image = tuple(sorted(normalized(c, p ^ translation) for c, p in scaled))
        assert image in normal
        normalization_fibres[image] += 1
    assert set(normalization_fibres) == normal
    assert set(normalization_fibres.values()) == {240}

    def transform(clique, generator):
        image = []
        for i in clique:
            trade = trades[i]
            c, p = trade.scalar, trade.representative
            if generator == "square":
                c = multiply(c, c)
                p = multiply(p & 15, p & 15) | (multiply(p >> 4, p >> 4) << 4)
            else:
                p ^= h_parameter(1, generator)
            image.append(normalized(c, p))
        result = tuple(sorted(image))
        assert result in normal
        return result

    remaining = set(normal)
    orbits = []
    while remaining:
        representative = min(remaining)
        orbit, stack = {representative}, [representative]
        while stack:
            current = stack.pop()
            for generator in (1, 2, 4, 8, "square"):
                image = transform(current, generator)
                if image not in orbit:
                    orbit.add(image)
                    stack.append(image)
        remaining.difference_update(orbit)
        orbits.append((representative, orbit))
    assert sorted(len(orbit) for _, orbit in orbits) == [16, 16, 32, 64]
    report = {
        "all_four_clique_count": len(cliques),
        "all_four_clique_scalar_multiplicity": [2, 1, 1],
        "every_four_clique_normalization_checked": True,
        "normalized_pair": [[1, 0], [1, 140]],
        "normalized_four_clique_count": len(normal),
        "normalization_fibre_size_histogram": dict(Counter(normalization_fibres.values())),
        "normalizing_generators": ["add h_1", "add h_2", "add h_4", "add h_8", "Frobenius"],
        "orbit_count": len(orbits),
        "orbits": [
            {
                "size": len(orbit),
                "representative_indices": representative,
                "representative_trades": [
                    [trades[i].scalar, trades[i].representative] for i in representative
                ],
            } for representative, orbit in orbits
        ],
    }
    return orbits, report


def probe_rank_one_completion(construction, trades, output, label, thresholds, seconds=15):
    """Solve a fixed trade core using vertical-line group indicators.

    An extra vertical three-space uses seven vertical lines, so any completion
    with at least thirty extras contains rank-one projected planes only.
    """
    from symplectic_probe import cardinality

    removed = set().union(*(set(trade.removed) for trade in trades))
    core = [block for trade in trades for block in trade.added]
    core += [block for parameter, block in enumerate(construction.graphs)
             if parameter not in removed]
    used = construction.used_lines(core)
    geometry = construction.geometry
    candidates = [
        i for i, basis in enumerate(geometry.plane_basis)
        if len(reduced_basis((x & 7 for x in basis), n=3)) == 1
        and not (construction.line_masks[i] & used)
    ]
    vertical_points = sum(1 << x for x in range(8, 128, 8))
    grouped = defaultdict(list)
    for variable, block in enumerate(candidates, 1):
        grouped[geometry.plane_mask[block] & vertical_points].append(variable)
    groups = tuple(grouped.values())
    conflicts = [
        (-i - 1, -j - 1) for i, j in combinations(range(len(candidates)), 2)
        if construction.line_masks[candidates[i]] & construction.line_masks[candidates[j]]
    ]
    runs = []
    for threshold in thresholds:
        assert 30 <= threshold <= 35
        prefix = output / f"construction-residual-{label}-k{threshold}"
        n = len(candidates)
        if threshold > len(groups):
            result = {
                "threshold": threshold,
                "core_block_count": len(core),
                "candidate_count": n,
                "vertical_line_group_count": len(groups),
                "status": "IMPOSSIBLE_BY_VERTICAL_LINE_COUNT",
                "trades": [[trade.scalar, trade.representative] for trade in trades],
            }
            prefix.with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
            runs.append(result)
            print(json.dumps(result), flush=True)
            continue
        clauses = list(conflicts)
        if threshold == len(groups):
            clauses += [tuple(group) for group in groups]
            variables = n
        else:
            for j, group in enumerate(groups, 1):
                indicator = n + j
                clauses.append((-indicator, *group))
                clauses.extend((-x, indicator) for x in group)
            count_variables, counter, _ = cardinality(len(groups), threshold)
            clauses += [
                tuple((1 if lit > 0 else -1) * (abs(lit) + n) for lit in clause)
                for clause in counter
            ]
            variables = n + count_variables
        cnf, proof = prefix.with_suffix(".cnf"), prefix.with_suffix(".drat")
        model, log = prefix.with_suffix(".model"), prefix.with_suffix(".log")
        cnf.write_text(
            f"p cnf {variables} {len(clauses)}\n"
            + "".join(" ".join(map(str, clause)) + " 0\n" for clause in clauses)
        )
        start = time.monotonic()
        with log.open("w") as stream:
            try:
                solved = subprocess.run(
                    ["cadical", "--sat", "-t", str(seconds), "-w", str(model),
                     str(cnf), str(proof)],
                    stdout=stream, stderr=subprocess.STDOUT,
                    timeout=seconds + 1, check=False,
                )
                code = solved.returncode
            except subprocess.TimeoutExpired:
                code = None
        result = {
            "threshold": threshold,
            "core_block_count": len(core),
            "candidate_count": len(candidates),
            "vertical_line_group_count": len(groups),
            "variable_count": variables,
            "clause_count": len(clauses),
            "solver_returncode": code,
            "elapsed_wall_seconds": time.monotonic() - start,
            "status": "SAT" if code == 10 else
                      "UNSAT_UNCHECKED" if code == 20 else "UNKNOWN",
            "trades": [[trade.scalar, trade.representative] for trade in trades],
        }
        if code == 10:
            positive = {
                int(value) for line in model.read_text().splitlines()
                if line.startswith("v ") for value in line.split()[1:]
                if int(value) > 0
            }
            blocks = core + [
                block for variable, block in enumerate(candidates, 1)
                if variable in positive
            ]
            result["verification"] = construction.verify(blocks)
            result["blocks"] = [list(geometry.plane_basis[i]) for i in blocks]
            assert len(blocks) >= len(core) + threshold
        elif code == 20:
            check_log = prefix.with_suffix(".check.log")
            check_start = time.monotonic()
            with check_log.open("w") as stream:
                try:
                    checked = subprocess.run(
                        ["drat-trim", str(cnf), str(proof)],
                        stdout=stream, stderr=subprocess.STDOUT,
                        timeout=seconds, check=False,
                    )
                    check_code = checked.returncode
                except subprocess.TimeoutExpired:
                    check_code = None
            verified = "s VERIFIED" in check_log.read_text()
            result["proof_check"] = {
                "returncode": check_code, "verified": verified,
                "elapsed_wall_seconds": time.monotonic() - check_start,
            }
            if verified:
                result["status"] = "UNSAT_VERIFIED"
        prefix.with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
        runs.append({k: v for k, v in result.items() if k != "blocks"})
        print(json.dumps(runs[-1]), flush=True)
        if code == 10:
            break
    return runs


def profitable_subset(neighborhoods, bonus_owners=frozenset()):
    """Exact maximum closure: unit profit for additions, unit cost for old neighbors."""
    old = sorted(set().union(*neighborhoods)) if neighborhoods else []
    count = len(neighborhoods)
    scale = 256 if bonus_owners else 1
    old_index = {value: count + i for i, value in enumerate(old)}
    source, sink = count + len(old), count + len(old) + 1
    graph = [[] for _ in range(sink + 1)]

    def edge(u, v, capacity):
        graph[u].append([v, capacity, len(graph[v])])
        graph[v].append([u, 0, len(graph[u]) - 1])

    for i, neighbors in enumerate(neighborhoods):
        edge(source, i, scale)
        for old_plane in neighbors:
            edge(i, old_index[old_plane], count * scale + 1)
    for old_plane, i in old_index.items():
        edge(i, sink, scale - int(old_plane in bonus_owners))
    flow = 0
    while True:
        level = [-1] * len(graph)
        level[source] = 0
        queue = deque([source])
        while queue:
            u = queue.popleft()
            for v, capacity, _ in graph[u]:
                if capacity and level[v] < 0:
                    level[v] = level[u] + 1
                    queue.append(v)
        if level[sink] < 0:
            break
        cursor = [0] * len(graph)

        def augment(u, amount):
            if u == sink:
                return amount
            while cursor[u] < len(graph[u]):
                e = graph[u][cursor[u]]
                v, capacity, reverse = e
                if capacity and level[v] == level[u] + 1:
                    sent = augment(v, min(amount, capacity))
                    if sent:
                        e[1] -= sent
                        graph[v][reverse][1] += sent
                        return sent
                cursor[u] += 1
            return 0

        while amount := augment(source, count * scale + 1):
            flow += amount
    reached = {source}
    queue = deque([source])
    while queue:
        u = queue.popleft()
        for v, capacity, _ in graph[u]:
            if capacity and v not in reached:
                reached.add(v)
                queue.append(v)
    added = tuple(i for i in range(count) if i in reached)
    removed = tuple(old_plane for old_plane, i in old_index.items() if i in reached)
    assert (scale * (len(added) - len(removed))
            + sum(old_plane in bonus_owners for old_plane in removed)
            == count * scale - flow)
    return added, removed


def improve_partial_trades(construction, blocks, trades, seconds, neutral_graph_expurgation=False):
    started = time.monotonic()
    selected = set(blocks)
    steps = []
    graph_planes = {
        i for i, basis in enumerate(construction.geometry.plane_basis)
        if len(reduced_basis((x & 7 for x in basis), n=3)) == 3
    } if neutral_graph_expurgation else frozenset()
    stop_reason = "time_limit"
    while time.monotonic() - started < seconds:
        owner = {
            line: block for block in selected
            for line in construction.geometry.plane_lines[block]
        }
        best = (0, 0, 0, (), (), None)
        completed = True
        for trade in trades:
            if time.monotonic() - started >= seconds:
                completed = False
                break
            candidates = [block for block in trade.added if block not in selected]
            neighborhoods = [
                {owner[line] for line in construction.geometry.plane_lines[block]
                 if line in owner}
                for block in candidates
            ]
            indices, removed = profitable_subset(neighborhoods, graph_planes)
            added = tuple(candidates[i] for i in indices)
            graph_removed = sum(block in graph_planes for block in removed)
            score = (len(added) - len(removed), graph_removed, -len(removed))
            if score > best[:3]:
                best = (*score, added, removed, trade)
        if not completed:
            break
        gain, graph_removed, _, added, removed, trade = best
        if gain <= 0 and graph_removed <= 0:
            stop_reason = "no_positive_partial_trade"
            break
        before = len(selected)
        selected.difference_update(removed)
        selected.update(added)
        pure_added = []
        if neutral_graph_expurgation:
            covered = construction.used_lines(selected)
            for i, mask in enumerate(construction.line_masks):
                if not (covered & mask):
                    selected.add(i)
                    covered |= mask
                    pure_added.append(i)
        verified = construction.verify(tuple(sorted(selected)))
        step = {
            "gain": len(selected) - before,
            "closure_gain": gain,
            "removed_graph_count": graph_removed,
            "removed_count": len(removed), "added_count": len(added),
            "pure_added_count": len(pure_added),
            "new_block_count": len(selected),
            "bundle": [trade.scalar, trade.representative],
            "removed_blocks": [list(construction.geometry.plane_basis[i]) for i in removed],
            "added_blocks": [list(construction.geometry.plane_basis[i]) for i in added],
            "pure_added_blocks": [list(construction.geometry.plane_basis[i]) for i in pure_added],
        }
        steps.append(step)
        print(json.dumps({k: v for k, v in step.items()
                          if k not in ("removed_blocks", "added_blocks", "pure_added_blocks")}), flush=True)
    result = construction.verify(tuple(sorted(selected)))
    result.update({
        "blocks": [list(construction.geometry.plane_basis[i]) for i in sorted(selected)],
        "steps": steps,
        "stop_reason": stop_reason,
        "elapsed_wall_seconds": time.monotonic() - started,
        "no_positive_partial_trade_in_family": stop_reason == "no_positive_partial_trade",
        "neutral_graph_expurgation": neutral_graph_expurgation,
    })
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all-scalars", action="store_true")
    parser.add_argument("--complete-example", type=int)
    parser.add_argument("--thresholds", type=int, nargs="+", default=[35, 34, 33, 32, 31, 30])
    parser.add_argument("--seconds", type=int, default=15)
    parser.add_argument("--partial-trades-from", type=Path)
    parser.add_argument("--neutral-graph-expurgation", action="store_true")
    parser.add_argument("--complete-orbits", action="store_true")
    args = parser.parse_args()
    start = time.monotonic()
    output = Path(__file__).parent / "data"
    output.mkdir(parents=True, exist_ok=True)
    construction = Construction()
    trades = construction.fixed_scalar_trades(1)
    compatible_pairs = {
        (i, j) for i, j in combinations(range(32), 2)
        if construction.compatible(trades[i], trades[j])
    }
    clique_histogram = {}
    clique_examples = {}
    previous = [()]
    for size in range(1, 5):
        current = [
            chosen + (j,)
            for chosen in previous
            for j in range(chosen[-1] + 1 if chosen else 0, 32)
            if all((i, j) in compatible_pairs for i in chosen)
        ]
        clique_histogram[size] = len(current)
        if current:
            clique_examples[size] = current[0]
        previous = current
    for size, indices in [(0, ())] + sorted(clique_examples.items()):
        result = construction.make_packing([trades[i] for i in indices])
        name = f"construction-scalar-one-trades-{size}.json"
        (output / name).write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps({
            k: v for k, v in result.items() if k not in ("blocks", "parallelism")
        }), flush=True)
    summary = {
        "field_polynomial_binary": "10011",
        "domain_field_elements": list(range(8)),
        "graph_code_size": 256,
        "fixed_scalar_trade_count": len(trades),
        "fixed_scalar_compatible_pair_count": len(compatible_pairs),
        "fixed_scalar_clique_count": clique_histogram,
        "fixed_scalar_clique_example": clique_examples,
        "elapsed_wall_seconds": time.monotonic() - start,
    }
    (output / "construction-summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary), flush=True)
    if (args.all_scalars or args.complete_example is not None
            or args.partial_trades_from or args.complete_orbits):
        all_trades, _, cliques, report = complete_trade_graph(construction)
        report["elapsed_wall_seconds"] = time.monotonic() - start
        (output / "construction-trade-graph.json").write_text(
            json.dumps(report, indent=2) + "\n"
        )
        print(json.dumps(report), flush=True)
        if args.complete_example is not None:
            indices = cliques[args.complete_example]
            probe_rank_one_completion(
                construction, [all_trades[i] for i in indices], output,
                str(args.complete_example), args.thresholds, args.seconds,
            )
        if args.complete_orbits:
            orbits, orbit_report = four_clique_orbits(all_trades, cliques)
            for j, (representative, _) in enumerate(orbits):
                orbit_report["orbits"][j]["completion_runs"] = probe_rank_one_completion(
                    construction, [all_trades[i] for i in representative], output,
                    f"orbit{j}", [35, 34], args.seconds,
                )
            orbit_report["restricted_family"] = (
                "The 256 graph planes with pairwise compatible complete affine "
                "8-to-14 trades, followed by arbitrary projection-rank-at-most-one blocks."
            )
            orbit_report["restricted_family_exact_maximum"] = (
                314 if all(
                    item["completion_runs"][0]["status"] in
                    ("UNSAT_VERIFIED", "IMPOSSIBLE_BY_VERTICAL_LINE_COUNT")
                    and item["completion_runs"][-1]["status"] == "SAT"
                    and item["completion_runs"][-1]["verification"]["block_count"] == 314
                    for item in orbit_report["orbits"]
                ) else None
            )
            (output / "construction-four-clique-orbit.json").write_text(
                json.dumps(orbit_report, indent=2) + "\n"
            )
        if args.partial_trades_from:
            candidate = json.loads(args.partial_trades_from.read_text())
            blocks = [construction.index(basis) for basis in candidate["blocks"]]
            result = improve_partial_trades(
                construction, blocks, all_trades, args.seconds,
                args.neutral_graph_expurgation,
            )
            result_name = ("construction-neutral-trade-result.json"
                           if args.neutral_graph_expurgation else
                           "construction-partial-trade-result.json")
            (output / result_name).write_text(
                json.dumps(result, indent=2) + "\n"
            )
            print(json.dumps({k: v for k, v in result.items()
                              if k not in ("blocks", "steps")}), flush=True)


if __name__ == "__main__":
    main()
