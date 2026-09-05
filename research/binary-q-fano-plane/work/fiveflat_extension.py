"""One bounded exact extension search using five-flat intersection counts.

For each residual direction choose one affine coset. For every four-space E
in H, demand that each class in H/E receives exactly 5-c_E chosen offsets.
Only three class counters are needed: direction choice forces the fourth.
No external-pair exact-cover clauses are added. The equivalence with a full
extension is proved in affine-relation-symmetry.md; SAT witnesses still pass
the independent original exact-cover and global finite-geometry verifiers.
"""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import re
import resource
import signal
import sys
from time import monotonic, process_time

import affine_search as base
from finite_geometry import enumerate_subspaces, reduced_basis, span_vectors
from independent_probe import all_lines, dot
from symplectic_probe import cardinality


DATA = Path(__file__).resolve().parent / "data"


def exact_count(cnf, inputs, target, templates):
    """Keep exact >=target and forbid exact >=target+1 prefix thresholds."""
    n = len(inputs)
    assert 0 < target < n
    if (n, target) not in templates:
        count, clauses, states = cardinality(n, target + 1)
        assert clauses[-1] == (states[n, target + 1],)
        templates[n, target] = count, clauses[:-1], states
    count, clauses, states = templates[n, target]
    mapping = [None, *inputs, *(cnf.new() for _ in range(count - n))]
    assert len(mapping) == count + 1
    for clause in clauses:
        cnf.add(tuple(mapping[abs(v)] if v > 0 else -mapping[abs(v)] for v in clause))
    cnf.add((mapping[states[n, target]],))
    cnf.add((-mapping[states[n, target + 1]],))
    return {state: mapping[variable] for state, variable in states.items()}


def projection_or(cnf, choices, indicator):
    """indicator iff at least one of the four original affine choices holds."""
    assert len(choices) == 4
    for choice in choices:
        cnf.add((-choice, indicator))
    cnf.add((-indicator, *choices))


def encoder_checks():
    checked = Counter()
    templates = {}
    for n in range(2, 7):
        for target in range(1, n):
            cnf = base.CNF(initial_variables=n)
            states = exact_count(cnf, list(range(1, n + 1)), target, templates)
            for inputs in product((False, True), repeat=n):
                values = {i + 1: value for i, value in enumerate(inputs)}
                values.update({variable: sum(inputs[:i]) >= j
                               for (i, j), variable in states.items()})
                holds = all(any(values[abs(v)] == (v > 0) for v in clause)
                            for clause in cnf.memory)
                assert holds == (sum(inputs) == target)
                checked["counter_canonical_threshold_cases"] += 1
                if n <= 3:
                    extensions = 0
                    for extra in product((False, True), repeat=cnf.variables - n):
                        assignment = (False,) + inputs + extra
                        extensions += all(any(assignment[abs(v)] == (v > 0)
                                              for v in clause) for clause in cnf.memory)
                    assert extensions == int(sum(inputs) == target)
                    checked["counter_exhaustive_auxiliary_cases"] += 1
    for n, target in ((16, 4), (20, 5)):
        cnf = base.CNF(initial_variables=n)
        states = exact_count(cnf, list(range(1, n + 1)), target, templates)
        for weight in range(n + 1):
            values = {i + 1: i < weight for i in range(n)}
            values.update({variable: min(i, weight) >= j
                           for (i, j), variable in states.items()})
            holds = all(any(values[abs(v)] == (v > 0) for v in clause)
                        for clause in cnf.memory)
            assert holds == (weight == target)
            checked["full_size_counter_weight_cases"] += 1
    cnf = base.CNF(initial_variables=5)
    projection_or(cnf, list(range(1, 5)), 5)
    for assignment in product((False, True), repeat=5):
        values = (False,) + assignment
        holds = all(any(values[abs(v)] == (v > 0) for v in clause) for clause in cnf.memory)
        assert holds == (assignment[-1] == any(assignment[:4]))
        checked["projection_or_truth_table_cases"] += 1
    return dict(checked)


def four_spaces(section, residual, by_line):
    """Enumerate annihilator lines; classify full affine cosets in H/E."""
    seen = set()
    incidence = Counter()
    profiles = Counter()
    records = []
    for annihilator in sorted(all_lines(), key=lambda line: tuple(sorted(line))):
        space = frozenset(x for x in range(64)
                          if all(not dot(a, x) for a in annihilator))
        assert len(space) == 16 and space not in seen
        seen.add(space)
        internal = sum(block <= space for block in section)
        inside = [j for j, line in enumerate(residual) if line <= space]
        assert internal in (0, 1) and len(inside) == 20 - 4 * internal
        quotient_cosets = sorted({frozenset(x ^ point for point in space) for x in range(64)},
                                 key=lambda coset: tuple(sorted(coset)))
        assert len(quotient_cosets) == 4 and all(len(coset) == 16 for coset in quotient_cosets)
        representatives = [min(coset) for coset in quotient_cosets]
        class_of_point = {point: index for index, coset in enumerate(quotient_cosets)
                          for point in coset}
        assert len(class_of_point) == 64
        projection_groups = []
        for j in inside:
            incidence[j] += 1
            groups = [[] for _ in range(4)]
            for candidate_index, affine_coset in enumerate(by_line[j]):
                labels = {class_of_point[point] for point in affine_coset}
                assert len(labels) == 1
                groups[next(iter(labels))].append(candidate_index)
            assert all(len(group) == 4 for group in groups)
            assert sorted(index for group in groups for index in group) == list(range(16))
            projection_groups.append(groups)
        profiles[internal] += 1
        records.append({"annihilator": sorted(annihilator),
                        "basis": list(reduced_basis(space, 6)),
                        "coset_representatives": representatives,
                        "internal_blocks": internal, "target": 5 - internal,
                        "direction_indices": inside, "projection_groups": projection_groups})
    independent = {frozenset(span_vectors(basis)) for basis in enumerate_subspaces(6, 4)}
    assert seen == independent and len(records) == 651
    assert profiles == {0: 336, 1: 315}
    assert len(incidence) == 336 and set(incidence.values()) == {35}
    # Internal five-flats already contain exactly five section blocks.
    for a in range(1, 64):
        assert sum(all(not dot(a, point) for point in block) for block in section) == 5
    return records, profiles


def prepare(prefix):
    started, cpu_started = monotonic(), process_time()
    checks = encoder_checks()
    section, residual, cells, candidates, by_line = base.geometry()
    records, profiles = four_spaces(section, residual, by_line)
    cnf = base.CNF(prefix.with_suffix(".cnf"), 5376)
    for cell in cells[:336]:
        base.exactly_one(cnf, cell, "product")
    direction_component = {"variables": cnf.variables, "clauses": cnf.clauses}
    gauge = base.translation_gauge(cnf, residual, cells, by_line, "full")
    templates, projection_rows, counters = {}, [], []
    projection_variables = projection_clauses = counter_variables = counter_clauses = 0
    for e, record in enumerate(records):
        grouped_indicators = [[] for _ in range(4)]
        for j, groups in zip(record["direction_indices"], record.pop("projection_groups")):
            for quotient_index, group in enumerate(groups):
                choices = [cells[j][i] for i in group]
                indicator = cnf.new()
                projection_or(cnf, choices, indicator)
                projection_variables += 1
                projection_clauses += 5
                grouped_indicators[quotient_index].append(indicator)
                projection_rows.append([indicator, e, j, quotient_index, *choices])
        for quotient_index in range(3):
            inputs = grouped_indicators[quotient_index]
            before_variables, before_clauses = cnf.variables, cnf.clauses
            exact_count(cnf, inputs, record["target"], templates)
            counter_variables += cnf.variables - before_variables
            counter_clauses += cnf.clauses - before_clauses
            counters.append({"four_space_index": e, "quotient_coset_index": quotient_index,
                             "inputs": inputs, "target": record["target"]})
    assert projection_variables == 47040 and len(counters) == 1953
    assert counter_variables == 171990 and counter_clauses == 645813
    assert cnf.variables == 227094 and cnf.clauses == 896146
    summary = cnf.finish()
    mapping_path = prefix.with_suffix(".mapping.json")
    mapping_path.write_text(json.dumps({
        "projection_row_fields": ["indicator", "four_space_index", "direction_index",
                                  "quotient_coset_index", "choice_0", "choice_1", "choice_2", "choice_3"],
        "four_spaces": records, "projection_rows": projection_rows, "counters": counters,
        "omitted_counter_quotient_coset_index": 3,
    }, separators=(",", ":")) + "\n")
    summary.update({
        "mode": "five-flat-quotient-balance-only", "primary_variables": 5376,
        "section_bases": [list(reduced_basis(block, 6)) for block in section],
        "residual_directions": 336, "direction_exactly_one_objects": 336,
        "external_pair_exactly_one_clauses": 0, "direction_component": direction_component,
        "translation_normalization": gauge, "four_spaces": 651,
        "four_space_internal_block_histogram": dict(sorted(profiles.items())),
        "projection_component": {"variables_added": projection_variables, "clauses_added": projection_clauses},
        "counter_component": {"variables_added": counter_variables, "clauses_added": counter_clauses,
                              "exact_counters": len(counters), "omitted_redundant_counters": 651,
                              "counter_size_target_histogram": {"16,4": 945, "20,5": 1008}},
        "encoder_checks": checks,
        "mapping_checks": {"all_E4_independently_enumerated": True,
                           "each_residual_direction_in_35_E4": True,
                           "all_11760_direction_projections_partition_16_choices_into_four_groups_of_four": True,
                           "all_63_internal_five_flats_contain_five_blocks": True},
        "cnf_sha256": base.file_hash(prefix.with_suffix(".cnf")),
        "cnf_bytes": prefix.with_suffix(".cnf").stat().st_size,
        "mapping_sha256": base.file_hash(mapping_path), "mapping_bytes": mapping_path.stat().st_size,
        "runner_sha256": base.file_hash(Path(__file__)),
        "base_encoder_sha256": base.file_hash(Path(base.__file__)),
        "counter_source_sha256": base.file_hash(Path(__file__).with_name("symplectic_probe.py")),
        "scope": "Exact full extension of the fixed 45-block section using direction choices and all E4 quotient balances, with full translation gauge; no external-pair EO clauses, C9 lex encoding or invariant-solution assumption.",
        "preparation_wall_seconds": round(monotonic() - started, 6),
        "preparation_cpu_seconds": round(process_time() - cpu_started, 6),
        "preparation_peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024),
    })
    assert summary["preparation_cpu_seconds"] < 5
    assert summary["preparation_peak_rss_bytes"] < 1_000_000_000
    base.save_json(prefix.with_suffix(".encoding.json"), summary)
    print(json.dumps({"event": "prepared", "tag": prefix.name, **summary}), flush=True)


def run(prefix):
    encoding = json.loads(prefix.with_suffix(".encoding.json").read_text())
    assert encoding["cnf_sha256"] == base.file_hash(prefix.with_suffix(".cnf"))
    assert encoding["mapping_sha256"] == base.file_hash(prefix.with_suffix(".mapping.json"))
    assert encoding["runner_sha256"] == base.file_hash(Path(__file__))
    assert encoding["base_encoder_sha256"] == base.file_hash(Path(base.__file__))
    assert encoding["counter_source_sha256"] == base.file_hash(Path(__file__).with_name("symplectic_probe.py"))
    section, residual, cells, candidates, _ = base.geometry()
    result = base.solve(prefix, 30, (section, residual, cells, candidates), False)
    result.update({"experiment_scope": encoding["scope"], "proof_enabled": False,
                   "encoding_sha256": base.file_hash(prefix.with_suffix(".encoding.json")),
                   "mapping_sha256": encoding["mapping_sha256"]})
    base.save_json(prefix.with_suffix(".result.json"), result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--run-prepared", action="store_true")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-z0-9-]+", args.tag):
        parser.error("--tag must use lowercase ASCII letters, digits and hyphens")
    prefix = DATA / ("fiveflat-extension-" + args.tag)
    if args.run_prepared:
        if any(prefix.with_suffix(suffix).exists() for suffix in (".result.json", ".heartbeat.json", ".log")):
            parser.error("this prefix was already run; one solver call per prefix")
        run(prefix)
    else:
        if any(DATA.glob(prefix.name + ".*")):
            parser.error("tag already exists; use a fresh tag")
        def budget_stop(*_):
            raise TimeoutError("Preparation exceeded the five-second wall guard")
        signal.signal(signal.SIGALRM, budget_stop)
        signal.setitimer(signal.ITIMER_REAL, 5)
        try:
            prepare(prefix)
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)


if __name__ == "__main__":
    main()
