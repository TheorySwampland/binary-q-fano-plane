#!/usr/bin/env python3
"""Prepare an unverified result for the 92-orbit Singer model.

Model: affine-singer-orbit-model.md, equations (20)--(43).
Run only after separate authorization and source review. No work is performed
on import beyond standard-library imports and constant/class/function creation.
This producer is not its independent checker. SAT and UNSAT are unverified
until that checker and the complete process resource/exit checks pass.

The search visits depths 0 through 4, with a final six-bit-mask lookup.
It uses no solver, randomization, memoization, restart, or hidden pruning.
Resource limits are absolute process CPU < 1 second and peak RSS < 100 MB
(decimal). A 0.8-second CPU soft stop reserves time for JSON output.
The resource values stored in JSON precede its serialization. A separate
stdout summary samples after the result file is written, before stdout/exit;
the caller must also check the complete process and its exit status.
"""

from __future__ import annotations

import json
from pathlib import Path
import resource
import sys
import time


SCHEMA = "affine-singer-orbit-search-v1"
FIELD_MODULUS = 67
PRIMITIVE = 2
CPU_SOFT_SECONDS = 0.8
CPU_HARD_SECONDS = 1
RSS_LIMIT_BYTES = 100_000_000
NODE_LIMIT = 121_208
ALL_RATIOS = (1 << 30) - 1
RESULT_NAME = "affine-singer-orbit-search.result.json"


class ModelInvariantError(Exception):
    """The generated model or search state disagrees with its specification."""


class ResourceStop(Exception):
    """The producer cannot continue within its declared resource allowance."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ModelInvariantError(message)


class ResourceGuard:
    """Measure the whole process CPU/RSS, including interpreter/import cost."""

    def __init__(self) -> None:
        self.wall_start = time.monotonic()
        self.ticks = 0

    def install(self) -> None:
        require(sys.platform == "darwin" or sys.platform.startswith("linux"),
                "peak RSS units are specified only for macOS and Linux")
        resource.setrlimit(resource.RLIMIT_CPU,
                           (CPU_HARD_SECONDS, CPU_HARD_SECONDS))

    def sample(self) -> dict:
        usage = resource.getrusage(resource.RUSAGE_SELF)
        rss_scale = 1 if sys.platform == "darwin" else 1024
        user = float(usage.ru_utime)
        system = float(usage.ru_stime)
        return {
            "user_cpu_seconds": user,
            "system_cpu_seconds": system,
            "total_cpu_seconds": user + system,
            "peak_rss_bytes": int(usage.ru_maxrss) * rss_scale,
            "elapsed_wall_seconds": float(time.monotonic() - self.wall_start),
        }

    def check(self, *, force: bool = False) -> None:
        self.ticks += 1
        if not force and self.ticks % 128:
            return
        usage = self.sample()
        if usage["total_cpu_seconds"] >= CPU_SOFT_SECONDS:
            raise ResourceStop("cpu_soft_limit")
        if usage["peak_rss_bytes"] >= RSS_LIMIT_BYTES:
            raise ResourceStop("peak_rss_limit")


def field_tables(guard: ResourceGuard) -> tuple[list[list[int]], list[int], list[int]]:
    """Use polynomial bits modulo X^6 + X + 1, with generator X."""
    powers = []
    value = 1
    for _ in range(63):
        guard.check()
        powers.append(value)
        value <<= 1
        if value & 64:
            value ^= FIELD_MODULUS
    require(value == 1 and set(powers) == set(range(1, 64)),
            "generator does not traverse exactly the 63 nonzero field elements")
    require(powers[1] == PRIMITIVE, "primitive element mismatch")
    logarithms = [0] * 64
    for exponent, element in enumerate(powers):
        logarithms[element] = exponent
    inverses = [0] * 64
    products = [[0] * 64 for _ in range(64)]
    for left in range(1, 64):
        guard.check()
        inverses[left] = powers[(-logarithms[left]) % 63]
        for right in range(1, 64):
            products[left][right] = powers[
                (logarithms[left] + logarithms[right]) % 63
            ]
    guard.check(force=True)
    return products, inverses, powers


def canonical(points: tuple[int, ...], products: list[list[int]],
              inverses: list[int]) -> tuple[int, ...]:
    """Least sorted scalar multiple containing 1; points must be nonzero."""
    return min(
        tuple(sorted(products[value][inverses[pivot]] for value in points))
        for pivot in points
    )


def generate_model(guard: ResourceGuard) -> dict:
    products, inverses, powers = field_tables(guard)
    omega, omega_squared = powers[21], powers[42]
    require(products[omega][omega] == omega_squared
            and products[omega][omega_squared] == 1
            and (1 ^ omega ^ omega_squared) == 0,
            "F4 subfield check failed")
    f4_direction = tuple(sorted((1, omega, omega_squared)))
    f4_ratio = min(omega, omega_squared)
    all_ratio_representatives = sorted(
        {min(value, inverses[value]) for value in range(2, 64)}
    )
    require(len(all_ratio_representatives) == 31
            and f4_ratio in all_ratio_representatives,
            "unordered ratio class count mismatch")
    ratio_representatives = [
        value for value in all_ratio_representatives if value != f4_ratio
    ]
    ratio_index = {value: index for index, value in enumerate(ratio_representatives)}
    require(len(ratio_representatives) == 30, "non-F4 ratio count mismatch")

    normalized_directions = set()
    directions_through_one = 0
    for value in range(2, 64):
        guard.check()
        partner = value ^ 1
        if value < partner:
            directions_through_one += 1
            normalized_directions.add(canonical((1, value, partner), products, inverses))
    require(directions_through_one == 31
            and len(normalized_directions) == 11
            and f4_direction in normalized_directions,
            "direction orbit count mismatch")
    direction_representatives = sorted(normalized_directions - {f4_direction})
    direction_index = {value: index for index, value in enumerate(direction_representatives)}
    require(len(direction_representatives) == 10, "non-F4 direction count mismatch")

    # For 1 < a < b < c, the fourth point c = 1 XOR a XOR b.
    # Thus each nonzero affine plane containing 1 appears exactly once here.
    plane_multiplicity = {}
    planes_through_one = 0
    for second in range(2, 64):
        for third in range(second + 1, 64):
            guard.check()
            fourth = 1 ^ second ^ third
            if fourth <= third:
                continue
            points = (1, second, third, fourth)
            planes_through_one += 1
            representative = canonical(points, products, inverses)
            plane_multiplicity[representative] = (
                plane_multiplicity.get(representative, 0) + 1
            )
    require(planes_through_one == 620 and len(plane_multiplicity) == 155
            and all(count == 4 for count in plane_multiplicity.values()),
            "nonzero affine orbit normalization mismatch")

    candidates = []
    non_f4_direction_orbits = 0
    eligible_per_direction = [0] * 10
    for points in sorted(plane_multiplicity):
        guard.check()
        require(len(set(points)) == 4 and points[0] == 1
                and (points[0] ^ points[1] ^ points[2] ^ points[3]) == 0,
                "affine representative is malformed")
        origin = points[0]
        direction = canonical(
            tuple(origin ^ point for point in points[1:]), products, inverses
        )
        if direction == f4_direction:
            continue
        require(direction in direction_index, "unknown non-F4 direction orbit")
        non_f4_direction_orbits += 1
        ratio_mask = 0
        eligible = True
        for first_index in range(4):
            for second_index in range(first_index + 1, 4):
                left, right = points[first_index], points[second_index]
                ratio = min(products[left][inverses[right]],
                            products[right][inverses[left]])
                if ratio == f4_ratio:
                    eligible = False
                    continue
                require(ratio in ratio_index, "unknown pair ratio class")
                bit = 1 << ratio_index[ratio]
                if ratio_mask & bit:
                    eligible = False
                ratio_mask |= bit
        if not eligible:
            continue
        require(ratio_mask.bit_count() == 6, "candidate does not cover six classes")
        direction_class = direction_index[direction]
        eligible_per_direction[direction_class] += 1
        candidates.append({
            "plane": list(points),
            "ratio_mask": ratio_mask,
            "direction_class": direction_class,
        })

    require(non_f4_direction_orbits == 150 and len(candidates) == 92
            and sorted(eligible_per_direction) == [9] * 9 + [11],
            "eligible orbit count or direction distribution mismatch")
    require([row["plane"] for row in candidates]
            == sorted(row["plane"] for row in candidates),
            "candidate order mismatch")
    guard.check(force=True)
    return {
        "ratio_representatives": ratio_representatives,
        "direction_representatives": [list(row) for row in direction_representatives],
        "candidates": candidates,
        "counts": {
            "all_nonzero_affine_orbits": 155,
            "non_f4_direction_orbits": 150,
            "eligible_orbits": 92,
            "eligible_per_direction": eligible_per_direction,
        },
    }


class ExactCoverSearch:
    """Exhaustive minimum-degree branching, with a postorder UNSAT tree."""

    def __init__(self, model: dict, guard: ResourceGuard) -> None:
        self.guard = guard
        self.visited_nodes = 0
        self.nodes = []
        self.masks = [row["ratio_mask"] for row in model["candidates"]]
        self.directions = [row["direction_class"] for row in model["candidates"]]
        self.ratio_rows = [0] * 30
        self.mask_rows = {}
        self.compatible = [0] * 92
        for row, mask in enumerate(self.masks):
            guard.check()
            row_bit = 1 << row
            self.mask_rows[mask] = self.mask_rows.get(mask, 0) | row_bit
            remaining = mask
            while remaining:
                bit = remaining & -remaining
                self.ratio_rows[bit.bit_length() - 1] |= row_bit
                remaining ^= bit
        for row in range(92):
            guard.check()
            compatible = 0
            for other in range(92):
                if (self.masks[row] & self.masks[other]) == 0 \
                        and self.directions[row] != self.directions[other]:
                    compatible |= 1 << other
            self.compatible[row] = compatible
        guard.check(force=True)

    def visit(self, remaining: int, used_directions: int, active: int,
              selected: tuple[int, ...]) -> tuple[tuple[int, ...] | None, int | None]:
        self.visited_nodes += 1
        require(self.visited_nodes <= NODE_LIMIT, "proved search node bound exceeded")
        self.guard.check()
        remaining_count = remaining.bit_count()
        require(remaining_count in (30, 24, 18, 12, 6)
                and remaining_count + 6 * used_directions.bit_count() == 30
                and len(selected) == used_directions.bit_count(),
                "search depth or direction invariant failed")

        # The active set is exactly the rows whose masks are subsets of remaining
        # and whose directions are unused. Compatibility intersection preserves
        # this equivalence from the all-rows root.
        if remaining_count == 6:
            final_rows = self.mask_rows.get(remaining, 0) & active
            if final_rows:
                final_bit = final_rows & -final_rows
                return selected + (final_bit.bit_length() - 1,), None
            node_id = len(self.nodes)
            self.nodes.append([remaining, used_directions, -1, []])
            return None, node_id

        best_pivot = -1
        best_rows = 0
        best_degree = 93
        uncovered = remaining
        while uncovered:
            bit = uncovered & -uncovered
            pivot = bit.bit_length() - 1
            available = active & self.ratio_rows[pivot]
            degree = available.bit_count()
            if degree < best_degree:
                best_pivot, best_rows, best_degree = pivot, available, degree
                if degree == 0:
                    break
            uncovered ^= bit
        require(best_pivot >= 0, "nonterminal state has no pivot")

        children = []
        while best_rows:
            row_bit = best_rows & -best_rows
            row = row_bit.bit_length() - 1
            best_rows ^= row_bit
            solution, child_id = self.visit(
                remaining ^ self.masks[row],
                used_directions | (1 << self.directions[row]),
                active & self.compatible[row],
                selected + (row,),
            )
            if solution is not None:
                return solution, None
            require(child_id is not None, "closed branch has no proof node")
            children.append(child_id)
        node_id = len(self.nodes)
        self.nodes.append([remaining, used_directions, best_pivot, children])
        return None, node_id

    def run(self) -> tuple[str, dict]:
        solution, root = self.visit(ALL_RATIOS, 0, (1 << 92) - 1, ())
        self.guard.check(force=True)
        if solution is not None:
            require(len(solution) == 5 and len(set(solution)) == 5,
                    "solution row count mismatch")
            covered, used = 0, 0
            for row in solution:
                require((covered & self.masks[row]) == 0
                        and (used & (1 << self.directions[row])) == 0,
                        "solution has overlapping ratios or repeated direction")
                covered |= self.masks[row]
                used |= 1 << self.directions[row]
            require(covered == ALL_RATIOS, "solution does not cover all ratios")
            self.nodes.clear()
            return "SAT", {"solution": list(solution)}
        require(root == len(self.nodes) - 1
                and len(self.nodes) == self.visited_nodes <= NODE_LIMIT,
                "UNSAT tree size or root mismatch")
        return "UNSAT", {"unsat_proof": {"root": root, "nodes": self.nodes}}


def empty_model() -> dict:
    """UNKNOWN before successful full generation has no fabricated model rows."""
    return {
        "ratio_representatives": [],
        "direction_representatives": [],
        "candidates": [],
        "counts": {
            "all_nonzero_affine_orbits": 0,
            "non_f4_direction_orbits": 0,
            "eligible_orbits": 0,
            "eligible_per_direction": [],
        },
    }


def record_usage(payload: dict, guard: ResourceGuard) -> None:
    payload["stats"]["resource_usage"] = guard.sample()
    payload["stats"]["resource_sample_scope"] = "before_result_serialization"


def write_json(destination: Path, payload: dict, *, exclusive: bool) -> None:
    # An interrupted write may leave invalid JSON. It is never acceptable evidence.
    # Exclusive first creation protects any result from a different execution.
    with destination.open("x" if exclusive else "w", encoding="utf-8") as handle:
        json.dump(payload, handle, separators=(",", ":"), allow_nan=False)
        handle.write("\n")


def downgrade(payload: dict, reason: str) -> None:
    payload["status"] = "UNKNOWN"
    payload.pop("solution", None)
    payload.pop("unsat_proof", None)
    payload["stats"]["proof_nodes"] = 0
    payload["stats"]["reason"] = reason


def main() -> int:
    guard = ResourceGuard()
    model = None
    search = None
    status = "UNKNOWN"
    evidence = {}
    reason = "not_started"
    try:
        guard.install()
        guard.check(force=True)
        model = generate_model(guard)
        search = ExactCoverSearch(model, guard)
        status, evidence = search.run()
        reason = "first_solution_found" if status == "SAT" else "exhaustive_tree_closed"
    except ResourceStop as error:
        reason = str(error)
    except ModelInvariantError as error:
        reason = "model_invariant_failed: " + str(error)
    except Exception as error:
        reason = "producer_exception: " + type(error).__name__ + ": " + str(error)

    payload = {
        "schema": SCHEMA,
        "field_modulus": FIELD_MODULUS,
        "primitive": PRIMITIVE,
        "status": status,
        **(model if model is not None else empty_model()),
        **evidence,
        "stats": {
            "candidate_generation_complete": model is not None,
            "visited_nodes": search.visited_nodes if search is not None else 0,
            "proof_nodes": len(search.nodes) if status == "UNSAT" else 0,
            "reason": reason,
        },
    }
    # Never publish a partial tree or partially generated candidate table.
    if status == "UNKNOWN":
        downgrade(payload, reason)
    destination = Path(__file__).resolve().parent / "data" / RESULT_NAME
    write_succeeded = False
    exit_code = 0
    try:
        destination.parent.mkdir(parents=True, exist_ok=True)
        record_usage(payload, guard)
        write_json(destination, payload, exclusive=True)
        write_succeeded = True
        after_write = guard.sample()
        if after_write["total_cpu_seconds"] >= CPU_HARD_SECONDS \
                or after_write["peak_rss_bytes"] >= RSS_LIMIT_BYTES:
            downgrade(payload, "resource_limit_at_result_write")
            record_usage(payload, guard)
            write_json(destination, payload, exclusive=False)
    except Exception as error:
        downgrade(payload, "result_write_failed: " + type(error).__name__
                  + ": " + str(error))
        write_succeeded = False
        exit_code = 2

    summary = {
        "schema": SCHEMA,
        "status": payload["status"],
        "verification": "unverified",
        "result_file": str(destination),
        "result_write_succeeded": write_succeeded,
        "candidate_generation_complete": payload["stats"]["candidate_generation_complete"],
        "visited_nodes": payload["stats"]["visited_nodes"],
        "proof_nodes": payload["stats"]["proof_nodes"],
        "reason": payload["stats"]["reason"],
        "resource_usage": guard.sample(),
        "resource_sample_scope": "after_result_write_before_stdout",
        "elapsed_wall_scope": "main_entry_to_sample_excluding_imports",
    }
    if summary["resource_usage"]["total_cpu_seconds"] >= CPU_HARD_SECONDS \
            or summary["resource_usage"]["peak_rss_bytes"] >= RSS_LIMIT_BYTES:
        exit_code = 2
    print(json.dumps(summary, separators=(",", ":"), allow_nan=False), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())

