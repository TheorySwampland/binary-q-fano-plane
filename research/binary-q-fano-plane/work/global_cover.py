"""Prepare the unrestricted binary q-Fano odd-cover and weight-381 model.

Every binary plane has one Boolean choice. Native XOR rows require odd line
coverage, and an exact binary adder fixes the number of planes to 381.
No hyperplane section or automorphism group is imposed.
"""

from __future__ import annotations

import argparse
from collections import Counter, deque
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import resource
from time import process_time

from finite_geometry import build_geometry


class CounterEncoder:
    def __init__(self, inputs):
        self.inputs = list(inputs)
        self.variables = max(inputs, default=0)
        self.clauses = []
        self.gates = []

    def new(self):
        self.variables += 1
        return self.variables

    def add(self, inputs):
        """Full CNF for sum(inputs) = parity + 2 * carry, with 2 or 3 inputs."""
        assert len(inputs) in (2, 3)
        parity, carry = self.new(), self.new()
        for values in product((False, True), repeat=len(inputs) + 1):
            if sum(values[:-1]) % 2 != values[-1]:
                self.clauses.append(tuple(-v if b else v
                                          for v, b in zip((*inputs, parity), values)))
        if len(inputs) == 2:
            a, b = inputs
            self.clauses.extend(((-a, -b, carry), (-carry, a), (-carry, b)))
        else:
            for a, b in combinations(inputs, 2):
                self.clauses.append((-a, -b, carry))
                self.clauses.append((-carry, a, b))
        self.gates.append((*inputs, parity, carry))
        return parity, carry

    def build(self):
        columns = [deque(self.inputs)]
        outputs = []
        level = 0
        while level < len(columns):
            column = columns[level]
            while len(column) > 1:
                take = 3 if len(column) >= 3 else 2
                inputs = tuple(column.popleft() for _ in range(take))
                parity, carry = self.add(inputs)
                column.append(parity)
                if level + 1 == len(columns):
                    columns.append(deque())
                columns[level + 1].append(carry)
            assert len(column) == 1
            outputs.append(column[0])
            level += 1
        return outputs

    def assignment(self, values):
        result = {v: bool(b) for v, b in zip(self.inputs, values)}
        for gate in self.gates:
            total = sum(result[v] for v in gate[:-2])
            result[gate[-2]], result[gate[-1]] = bool(total & 1), total >= 2
        return result


def clauses_hold(clauses, assignment):
    return all(any(assignment[abs(lit)] == (lit > 0) for lit in clause)
               for clause in clauses)


def check_adder():
    local_count = 0
    for n in (2, 3):
        encoder = CounterEncoder(range(1, n + 1))
        parity, carry = encoder.add(tuple(range(1, n + 1)))
        for bits in product((False, True), repeat=n + 2):
            assignment = dict(enumerate(bits, 1))
            valid = clauses_hold(encoder.clauses, assignment)
            assert valid == (sum(bits[:n]) == bits[n] + 2 * bits[n + 1])
            local_count += 1
    count = 0
    for n in range(1, 10):
        encoder = CounterEncoder(range(1, n + 1))
        outputs = encoder.build()
        for bits in product((False, True), repeat=n):
            assignment = encoder.assignment(bits)
            assert clauses_hold(encoder.clauses, assignment)
            decoded = sum(int(assignment[v]) << i for i, v in enumerate(outputs))
            assert decoded == sum(bits)
            count += 1
    return {"complete_local_gate_truth_assignments": local_count,
            "small_counter_input_assignments": count}


def binary_rank(rows):
    pivots = {}
    for value in rows:
        while value:
            lead = value.bit_length() - 1
            if lead not in pivots:
                pivots[lead] = value
                break
            value ^= pivots[lead]
    return len(pivots)


def prepare(directory, tag):
    started = process_time()
    base = directory / tag
    paths = {suffix: Path(str(base) + suffix)
             for suffix in (".cnf", ".xor.json", ".counter.json", ".encoding.json")}
    if any(path.exists() for path in paths.values()):
        raise FileExistsError("Use a fresh tag; prepared formulas are not overwritten")
    checks = check_adder()
    geometry = build_geometry()
    n = len(geometry.plane_basis)
    rows = [[] for _ in geometry.line_basis]
    for j, lines in enumerate(geometry.plane_lines, 1):
        for i in lines:
            rows[i].append(j)
    assert len(rows) == 2667 and n == 11811
    assert Counter(map(len, rows)) == {31: 2667}
    masks = [sum(1 << (j - 1) for j in row) for row in rows]
    rank = binary_rank(masks)
    assert rank == 2052
    # The all-one plane assignment has odd coverage 31 at each line.
    assert all(mask.bit_count() % 2 for mask in masks)

    encoder = CounterEncoder(range(1, n + 1))
    outputs = encoder.build()
    assert len(outputs) == n.bit_length()
    target_units = [v if 381 & (1 << i) else -v for i, v in enumerate(outputs)]
    fixed_bases = [(1, 2, 4), (8, 16, 32)]
    plane_index = {basis: i + 1 for i, basis in enumerate(geometry.plane_basis)}
    fixed_variables = [plane_index[basis] for basis in fixed_bases]
    assert geometry.plane_mask[fixed_variables[0] - 1] & geometry.plane_mask[fixed_variables[1] - 1] == 0
    counter_clause_count = len(encoder.clauses)
    encoder.clauses.extend((lit,) for lit in target_units + fixed_variables)

    # Check complete real-size counter evaluations on both sides of the target.
    boundary = []
    for weight in (0, 1, 380, 381, 382, n):
        assignment = encoder.assignment([i < weight for i in range(n)])
        assert clauses_hold(encoder.clauses[:counter_clause_count], assignment)
        decoded = sum(int(assignment[v]) << i for i, v in enumerate(outputs))
        assert decoded == weight
        assert clauses_hold([(lit,) for lit in target_units], assignment) == (weight == 381)
        boundary.append(weight)
    directory.mkdir(parents=True, exist_ok=True)
    with paths[".cnf"].open("w") as stream:
        stream.write(f"p cnf {encoder.variables} {len(encoder.clauses)}\n")
        for clause in encoder.clauses:
            stream.write(" ".join(map(str, clause)) + " 0\n")
    xor_record = {"variables": n, "row_variables": rows,
                  "all_right_sides": True,
                  "line_bases": geometry.line_basis,
                  "plane_bases": geometry.plane_basis}
    paths[".xor.json"].write_text(json.dumps(xor_record, separators=(",", ":")) + "\n")
    counter_record = {"input_variables": list(range(1, n + 1)), "gates": encoder.gates,
                      "gate_convention": "2 or 3 input ids followed by parity id and carry id",
                      "output_bits_low_first": outputs, "target": 381,
                      "target_unit_literals": target_units,
                      "fixed_disjoint_block_bases": fixed_bases,
                      "fixed_block_variables": fixed_variables}
    paths[".counter.json"].write_text(json.dumps(counter_record, separators=(",", ":")) + "\n")
    report = {"scope": "All S_2(2,3,7) designs up to a lossless normalization of two disjoint blocks; no fixed hyperplane or group invariance",
              "status": "prepared, not solved", "original_variables": n,
              "variables": encoder.variables, "xor_rows": len(rows),
              "xor_rank": rank, "xor_nullity": n - rank,
              "xor_consistent_all_one_witness": True,
              "cnf_clauses": len(encoder.clauses),
              "adder_cnf_clauses": counter_clause_count,
              "gate_size_histogram": dict(Counter(len(gate) - 2 for gate in encoder.gates)),
              "output_bit_count": len(outputs), "target_unit_count": len(target_units),
              "fixed_unit_count": len(fixed_variables), "checks": checks,
              "real_counter_checked_weights": boundary,
              "source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
              "file": {suffix: {"name": path.name, "bytes": path.stat().st_size,
                                 "sha256": sha256(path.read_bytes()).hexdigest()}
                       for suffix, path in paths.items() if suffix != ".encoding.json"},
              "cpu_seconds": process_time() - started,
              "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
              "complete_design_found": False}
    paths[".encoding.json"].write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", default="global-cover-native-30")
    parser.add_argument("--directory", type=Path, default=Path(__file__).parent / "data")
    args = parser.parse_args()
    if not args.tag or any(c not in "abcdefghijklmnopqrstuvwxyz0123456789-_" for c in args.tag):
        parser.error("--tag must use lowercase letters, digits, hyphens or underscores")
    prepare(args.directory, args.tag)


if __name__ == "__main__":
    main()
