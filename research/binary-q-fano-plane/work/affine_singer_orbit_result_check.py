#!/usr/bin/env python3
"""Independently check one restricted affine Singer-orbit result.

This file has not been executed, imported, compiled, or hashed during preparation.
The checker reconstructs the geometry without importing the producer. UNSAT means
only that the specified five-orbit model has no solution. A checked SAT result
gives 336 lifted packing blocks, not a 381-block binary q-Fano plane.

The final stdout resource sample includes result-file writing and both negative
controls; it excludes only that final stdout operation and interpreter shutdown.
The resource sample in the result file precedes writing that file.
"""

import argparse
import itertools
import json
import math
from pathlib import Path
import resource
import sys
import time


MODULUS = 0x43
FULL_RATIO_MASK = (1 << 30) - 1
FULL_DIRECTION_MASK = (1 << 10) - 1
MAX_PROOF_NODES = 121208
MAX_INPUT_BYTES = 16000000
CPU_DEADLINE = 0.80
CPU_LIMIT = 1.0
RSS_LIMIT = 100000000


class InvalidResult(Exception):
    """The submitted mathematical model or certificate is invalid."""


class BudgetExceeded(Exception):
    """Stop before the authorized resource bound is reached."""


def require(condition, message):
    if not condition:
        raise InvalidResult(message)


def resource_sample():
    usage = resource.getrusage(resource.RUSAGE_SELF)
    rss = usage.ru_maxrss if sys.platform == "darwin" else usage.ru_maxrss * 1024
    cpu = usage.ru_utime + usage.ru_stime
    return {
        "user_seconds": usage.ru_utime,
        "system_seconds": usage.ru_stime,
        "cpu_seconds": cpu,
        "peak_rss_bytes": rss,
        "budget_pass": cpu < CPU_LIMIT and rss < RSS_LIMIT,
    }


def guard():
    if time.process_time() >= CPU_DEADLINE:
        raise BudgetExceeded("checker CPU preparation margin exhausted")
    if not resource_sample()["budget_pass"]:
        raise BudgetExceeded("checker resource bound exceeded")


def integer(value, lower, upper, label):
    require(type(value) is int and lower <= value <= upper, label)
    return value


def same_math(actual, expected, label):
    """Exact recursive equality, including types; bool is never an integer."""
    require(type(actual) is type(expected), label + ": wrong type")
    if type(expected) is dict:
        require(actual.keys() == expected.keys(), label + ": wrong keys")
        for key in expected:
            same_math(actual[key], expected[key], label + "." + key)
    elif type(expected) is list:
        require(len(actual) == len(expected), label + ": wrong length")
        for index, value in enumerate(expected):
            same_math(actual[index], value, label + "[" + str(index) + "]")
    else:
        require(actual == expected, label + ": wrong value")


def multiply_raw(left, right):
    product = 0
    while right:
        if right & 1:
            product ^= left
        right >>= 1
        left <<= 1
        if left & 64:
            left ^= MODULUS
    return product


def reconstruct_model():
    """Enumerate all 651 binary directions and all 16 cosets of each."""
    multiplication = [[multiply_raw(a, b) for b in range(64)] for a in range(64)]
    powers = []
    value = 1
    for _ in range(63):
        powers.append(value)
        value = multiplication[2][value]
    require(value == 1 and len(set(powers)) == 63, "field generator check")
    inverse = [0] * 64
    for exponent, value in enumerate(powers):
        inverse[value] = powers[(-exponent) % 63]
        require(multiplication[value][inverse[value]] == 1, "field inverse check")
    subfield = tuple(a for a in range(64)
                     if multiplication[multiplication[a][a]][multiplication[a][a]] == a)
    require(len(subfield) == 4 and subfield[:2] == (0, 1), "four-element subfield")
    forbidden_ratio = min(subfield[2], subfield[3])
    ratios = sorted({min(a, inverse[a]) for a in range(2, 64)} - {forbidden_ratio})
    require(len(ratios) == 30, "thirty ratio classes")
    ratio_index = {ratio: index for index, ratio in enumerate(ratios)}

    def normalize(points):
        return min(tuple(sorted(multiplication[inverse[p]][q] for q in points))
                   for p in points)

    directions = []
    for a in range(1, 64):
        for b in range(a + 1, 64):
            c = a ^ b
            if b < c:
                directions.append((a, b, c))
    require(len(directions) == 651, "651 binary two-dimensional directions")
    f4_directions = {tuple(sorted(multiplication[scalar][q] for q in subfield[1:]))
                     for scalar in range(1, 64)}
    require(len(f4_directions) == 21, "21 subfield directions")
    direction_representatives = sorted({normalize(line) for line in directions
                                        if line not in f4_directions})
    require(len(direction_representatives) == 10, "ten ordinary direction orbits")
    direction_index = {line: index for index, line in enumerate(direction_representatives)}
    plane_orbits = set()
    nonzero_plane_count = 0
    for index, line in enumerate(directions):
        if index % 16 == 0:
            guard()
        covered = 0
        coset_count = 0
        for representative in range(64):
            if covered & (1 << representative):
                continue
            plane = tuple(sorted((representative,) + tuple(representative ^ q for q in line)))
            for point in plane:
                covered |= 1 << point
            coset_count += 1
            if plane[0] != 0:
                nonzero_plane_count += 1
                plane_orbits.add(normalize(plane))
        require(coset_count == 16 and covered == (1 << 64) - 1, "complete affine cosets")
    require(nonzero_plane_count == 9765 and len(plane_orbits) == 155,
            "155 orbits of 9765 nonzero affine planes")

    candidates = []
    ordinary_count = 0
    for plane in sorted(plane_orbits):
        line = tuple(sorted(plane[0] ^ point for point in plane[1:]))
        if line in f4_directions:
            continue
        ordinary_count += 1
        mask = 0
        eligible = True
        for left, right in itertools.combinations(plane, 2):
            ratio = multiplication[left][inverse[right]]
            ratio = min(ratio, inverse[ratio])
            if ratio not in ratio_index:
                eligible = False
                break
            bit = 1 << ratio_index[ratio]
            if mask & bit:
                eligible = False
                break
            mask |= bit
        if eligible:
            require(mask.bit_count() == 6, "six different ratio classes per candidate")
            candidates.append({
                "plane": list(plane),
                "ratio_mask": mask,
                "direction_class": direction_index[normalize(line)],
            })
    require(ordinary_count == 150 and len(candidates) == 92, "150 ordinary and 92 eligible orbits")
    counts_by_direction = [0] * 10
    by_pivot = [[] for _ in range(30)]
    by_mask = {}
    for index, candidate in enumerate(candidates):
        mask = candidate["ratio_mask"]
        direction_bit = 1 << candidate["direction_class"]
        counts_by_direction[candidate["direction_class"]] += 1
        by_mask.setdefault(mask, []).append(direction_bit)
        for pivot in range(30):
            if mask & (1 << pivot):
                by_pivot[pivot].append((index, mask, direction_bit))
    require(sorted(counts_by_direction) == [9] * 9 + [11], "eligible direction distribution")
    guard()
    expected = {
        "schema": "affine-singer-orbit-search-v1",
        "field_modulus": MODULUS,
        "primitive": 2,
        "ratio_representatives": ratios,
        "direction_representatives": [list(line) for line in direction_representatives],
        "candidates": candidates,
        "counts": {
            "all_nonzero_affine_orbits": 155,
            "non_f4_direction_orbits": 150,
            "eligible_orbits": 92,
            "eligible_per_direction": counts_by_direction,
        },
    }
    return expected, multiplication, f4_directions, by_pivot, by_mask


def check_model(payload, model):
    require(type(payload) is dict, "result must be an object")
    for key, expected in model[0].items():
        require(key in payload, "missing " + key)
        same_math(payload[key], expected, key)
    status = payload.get("status")
    require(type(status) is str and status in ("SAT", "UNSAT", "UNKNOWN"), "invalid status")
    if status != "UNKNOWN":
        stats = payload.get("stats")
        require(type(stats) is dict and stats.get("candidate_generation_complete") is True,
                "SAT/UNSAT requires completed candidate generation")
        usage = stats.get("resource_usage")
        resource_keys = {"user_cpu_seconds", "system_cpu_seconds", "total_cpu_seconds",
                         "peak_rss_bytes", "elapsed_wall_seconds"}
        require(type(usage) is dict and usage.keys() == resource_keys, "invalid producer resource fields")
        for key in resource_keys - {"peak_rss_bytes"}:
            value = usage[key]
            require(type(value) is float and math.isfinite(value) and value >= 0,
                    "invalid producer resource value: " + key)
        integer(usage["peak_rss_bytes"], 0, RSS_LIMIT - 1, "producer peak RSS exceeds limit or has wrong type")
        require(usage["total_cpu_seconds"] == usage["user_cpu_seconds"] + usage["system_cpu_seconds"],
                "producer CPU components disagree")
        require(usage["total_cpu_seconds"] < CPU_LIMIT, "producer pre-write CPU already exceeds limit")
        require(stats.get("resource_sample_scope") == "before_result_serialization",
                "producer resource sample has an unrecognized scope")
    if status == "SAT":
        require("unsat_proof" not in payload, "SAT carries an incompatible UNSAT certificate")
    elif status == "UNSAT":
        require("solution" not in payload, "UNSAT carries an incompatible SAT certificate")
    return status


def check_sat(payload, model):
    solution = payload.get("solution")
    require(type(solution) is list and len(solution) == 5, "SAT needs exactly five candidate ids")
    for index in solution:
        integer(index, 0, 91, "invalid SAT candidate id")
    require(len(set(solution)) == 5, "repeated SAT candidate id")
    candidates = model[0]["candidates"]
    multiplication = model[1]
    ratio_mask = 0
    direction_mask = 0
    planes = {tuple(sorted((0,) + line)) for line in model[2]}
    for index in solution:
        candidate = candidates[index]
        mask = candidate["ratio_mask"]
        direction_bit = 1 << candidate["direction_class"]
        require(not (ratio_mask & mask), "SAT repeats a ratio class")
        require(not (direction_mask & direction_bit), "SAT repeats a direction class")
        ratio_mask |= mask
        direction_mask |= direction_bit
        orbit = {tuple(sorted(multiplication[scalar][point] for point in candidate["plane"]))
                 for scalar in range(1, 64)}
        require(len(orbit) == 63 and not (planes & orbit), "SAT affine orbit collision")
        planes.update(orbit)
    require(ratio_mask == FULL_RATIO_MASK and len(planes) == 336, "SAT affine plane total")
    directions = set()
    pairs = set()
    lifted_blocks = set()
    lifted_lines = set()
    for index, plane in enumerate(sorted(planes)):
        if index % 16 == 0:
            guard()
        require(len(plane) == 4 and plane[0] ^ plane[1] ^ plane[2] ^ plane[3] == 0,
                "SAT contains a non-affine plane")
        line = tuple(sorted(plane[0] ^ point for point in plane[1:]))
        require(line not in directions, "SAT repeats a binary direction")
        directions.add(line)
        for pair in itertools.combinations(plane, 2):
            require(pair not in pairs, "SAT repeats an affine point pair")
            pairs.add(pair)
        block = tuple(sorted(line + tuple(64 | point for point in plane)))
        require(len(block) == 7 and len(set(block)) == 7 and block not in lifted_blocks,
                "SAT lifted block is invalid or repeated")
        lifted_blocks.add(block)
        block_lines = {tuple(sorted((a, b, a ^ b))) for a, b in itertools.combinations(block, 2)}
        require(len(block_lines) == 7, "SAT lifted block is not a binary three-space")
        require(all(set(small_line) <= set(block) for small_line in block_lines),
                "SAT lifted block is not closed under addition")
        require(not (lifted_lines & block_lines), "SAT lifted blocks repeat a two-space")
        lifted_lines.update(block_lines)
    require(len(directions) == 336 and len(pairs) == 2016, "SAT direction or pair coverage")
    require(len(lifted_blocks) == 336 and len(lifted_lines) == 2352, "SAT lifted packing total")
    return {"affine_planes": 336, "distinct_directions": 336,
            "covered_point_pairs": 2016, "lifted_blocks": 336, "covered_two_spaces": 2352}


def check_unsat(payload, model):
    """Check the supplied DAG locally; never search for a certificate."""
    proof = payload.get("unsat_proof")
    require(type(proof) is dict and proof.keys() == {"root", "nodes"}, "invalid UNSAT proof object")
    nodes = proof["nodes"]
    require(type(nodes) is list and 1 <= len(nodes) <= MAX_PROOF_NODES, "invalid proof node count")
    root = integer(proof["root"], 0, len(nodes) - 1, "invalid proof root")

    def read_node(index):
        node = nodes[index]
        require(type(node) is list and len(node) == 4, "invalid proof node shape")
        remaining = integer(node[0], 1, FULL_RATIO_MASK, "invalid or solved proof state")
        used = integer(node[1], 0, FULL_DIRECTION_MASK, "invalid used-direction mask")
        pivot = integer(node[2], -1, 29, "invalid proof pivot")
        require(type(node[3]) is list, "invalid proof children")
        count = remaining.bit_count()
        require(count % 6 == 0 and used.bit_count() == (30 - count) // 6, "invalid proof depth")
        return remaining, used, pivot, node[3]

    root_state = read_node(root)
    require(root_state[:2] == (FULL_RATIO_MASK, 0), "proof does not begin at the complete model")
    seen = bytearray(len(nodes))
    pending = [root]
    reached = 0
    edges = 0
    while pending:
        index = pending.pop()
        if seen[index]:
            continue
        if reached % 64 == 0:
            guard()
        seen[index] = 1
        reached += 1
        remaining, used, pivot, children = read_node(index)
        if pivot == -1:
            require(remaining.bit_count() == 6, "terminal shortcut requires six remaining ratios")
            require(not children, "terminal shortcut has children")
            require(not any(not (used & bit) for bit in model[4].get(remaining, ())),
                    "terminal shortcut hides a completing candidate")
            continue
        require(remaining & (1 << pivot), "pivot is not a remaining ratio")
        feasible = [(mask, bit) for _, mask, bit in model[3][pivot]
                    if mask & remaining == mask and not (used & bit)]
        require(len(children) == len(feasible), "proof omits or adds a required branch")
        for child_id, (mask, bit) in zip(children, feasible):
            child_id = integer(child_id, 0, len(nodes) - 1, "invalid child reference")
            child = read_node(child_id)
            require(child[:2] == (remaining ^ mask, used | bit), "wrong branch order or child state")
            pending.append(child_id)
            edges += 1
    require(reached == len(nodes), "proof contains unreachable nodes")
    return {"verified_nodes": reached, "verified_edges": edges}


def verify(payload, model):
    status = check_model(payload, model)
    if status == "SAT":
        return status, check_sat(payload, model)
    if status == "UNSAT":
        return status, check_unsat(payload, model)
    return status, {}


def rejection_control(payload, model):
    try:
        verify(payload, model)
    except InvalidResult as error:
        return {"rejected": True, "reason": str(error)}
    raise InvalidResult("negative control was incorrectly accepted")


def negative_controls(payload, model, status):
    changed_model = dict(payload)
    changed_model["candidates"] = list(payload["candidates"])
    changed_candidate = dict(changed_model["candidates"][0])
    changed_candidate["ratio_mask"] ^= 1
    changed_model["candidates"][0] = changed_candidate
    model_control = rejection_control(changed_model, model)
    changed_certificate = dict(payload)
    if status == "SAT":
        changed_certificate["solution"] = payload["solution"][:-1]
        certificate_name = "remove_one_sat_orbit"
    else:
        proof = dict(payload["unsat_proof"])
        proof["nodes"] = list(proof["nodes"])
        root = proof["root"]
        node = list(proof["nodes"][root])
        if node[3]:
            node[3] = node[3][:-1]
            certificate_name = "remove_one_required_root_branch"
        else:
            node[0] = 0
            certificate_name = "replace_dead_root_by_solved_state"
        proof["nodes"][root] = node
        changed_certificate["unsat_proof"] = proof
    certificate_control = rejection_control(changed_certificate, model)
    guard()
    return {"tamper_candidate_ratio_mask": model_control, certificate_name: certificate_control}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON object key")
        result[key] = value
    return result


def invalid_constant(value):
    raise InvalidResult("non-finite JSON number: " + value)


def main():
    default_directory = Path(__file__).resolve().parent / "data"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=default_directory / "affine-singer-orbit-search.result.json")
    parser.add_argument("--output", type=Path, default=default_directory / "affine-singer-orbit-search.check.json")
    args = parser.parse_args()
    report = {"schema": "affine-singer-orbit-check-v1", "status": "FAIL", "mathematical_pass": False}
    exit_code = 1
    try:
        resource.setrlimit(resource.RLIMIT_CPU, (1, 1))
        guard()
        with args.input.open("rb") as handle:
            raw = handle.read(MAX_INPUT_BYTES + 1)
        require(len(raw) <= MAX_INPUT_BYTES, "result file exceeds checker input bound")
        payload = json.loads(raw, object_pairs_hook=unique_object, parse_constant=invalid_constant)
        del raw
        guard()
        require(type(payload) is dict, "result must be an object")
        status = payload.get("status")
        require(type(status) is str and status in ("SAT", "UNSAT", "UNKNOWN"), "invalid status")
        report["checked_status"] = status
        if status == "UNKNOWN":
            report["status"] = "UNKNOWN"
            report["negative_controls"] = {"not_run": "UNKNOWN supplies no mathematical certificate"}
            report["scope"] = "UNKNOWN is not accepted; its model arrays and counts are not certified."
            exit_code = 2
        else:
            model = reconstruct_model()
            status, details = verify(payload, model)
            report["model_counts"] = model[0]["counts"]
            report["details"] = details
            report["producer_resource_before_serialization"] = payload["stats"]["resource_usage"]
            report["producer_resource_note"] = ("This producer sample is only a necessary budget check; "
                                                "its final stdout sample and exit status remain required.")
            report["negative_controls"] = negative_controls(payload, model, status)
            report["status"] = "PASS"
            report["mathematical_pass"] = True
            report["scope"] = ("Restricted five-orbit Singer model only; SAT verifies 336 packing blocks, "
                               "not a complete 381-block design; UNSAT excludes only this model.")
            exit_code = 0
        guard()
    except (InvalidResult, BudgetExceeded, OSError, ValueError, TypeError, KeyError) as error:
        report["status"] = "FAIL"
        report["mathematical_pass"] = False
        report["error"] = type(error).__name__ + ": " + str(error)
        exit_code = 1
    report["resource_before_output_write"] = resource_sample()
    report["resource_note"] = ("This file's sample precedes its writing. The final stdout sample includes "
                               "both negative controls and this write, excluding final stdout and shutdown.")
    report["acceptance_note"] = "Acceptance requires final stdout accepted=true and a zero process exit."
    try:
        with args.output.open("w", encoding="utf-8") as handle:
            json.dump(report, handle, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False)
            handle.write("\n")
    except OSError as error:
        print("checker result write failed: " + str(error), file=sys.stderr)
        return 1
    final_sample = resource_sample()
    final_exit_code = exit_code if final_sample["budget_pass"] else 1
    accepted = report["mathematical_pass"] and final_sample["budget_pass"] and final_exit_code == 0
    summary = {"status": report["status"] if final_sample["budget_pass"] else "FAIL",
               "mathematical_pass": report["mathematical_pass"], "accepted": accepted,
               "exit_code": final_exit_code,
               "output": str(args.output), "resource_after_output_write": final_sample,
               "resource_exclusion": "final stdout operation and interpreter shutdown only"}
    print(json.dumps(summary, sort_keys=True, allow_nan=False), flush=True)
    return final_exit_code


if __name__ == "__main__":
    sys.exit(main())
