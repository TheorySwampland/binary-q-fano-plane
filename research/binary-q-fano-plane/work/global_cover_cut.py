"""Prepare a lossless three-block normalization and explicit packing cuts."""

from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
import resource
import sys
from time import process_time


DATA = Path(__file__).resolve().parent / "data"
OLD = DATA / "global-cover-native-30"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def points(basis):
    values = [0]
    for v in basis:
        values += [v ^ u for u in values]
    assert len(set(values)) == 1 << len(basis)
    return frozenset(values[1:])


def save(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n")


def prepare(prefix):
    if any(DATA.glob(prefix.name + ".*")):
        raise FileExistsError("Choose a fresh artifact prefix")
    started = process_time()
    resource.setrlimit(resource.RLIMIT_CPU, (3, 4))
    old_encoding = json.loads(OLD.with_suffix(".encoding.json").read_text())
    for suffix, record in old_encoding["file"].items():
        assert digest(OLD.with_suffix(suffix)) == record["sha256"]
    xor = json.loads(OLD.with_suffix(".xor.json").read_text())
    counter = json.loads(OLD.with_suffix(".counter.json").read_text())
    planes = [points(basis) for basis in xor["plane_bases"]]
    lines = [points(basis) for basis in xor["line_bases"]]
    fixed_bases = [[1, 2, 4], [8, 16, 32], [9, 18, 64]]
    fixed = [planes.index(points(basis)) + 1 for basis in fixed_bases]
    assert fixed[:2] == counter["fixed_block_variables"]
    assert all(not planes[a - 1] & planes[b - 1] for a, b in combinations(fixed, 2))
    forbidden, groups = {}, []
    for selected in fixed:
        records = []
        for index, row in enumerate(xor["row_variables"]):
            if selected not in row:
                continue
            assert len(row) == 31 and lines[index] <= planes[selected - 1]
            for variable in row:
                if variable == selected:
                    continue
                assert variable not in forbidden
                forbidden[variable] = {"fixed_variable": selected, "line_index": index}
                records.append(variable)
        assert len(records) == 210
        groups.append(sorted(records))
    assert len(forbidden) == 630 and not set(fixed) & forbidden.keys()
    # An independent local check of the cut's geometry, using plane point sets.
    assert set(forbidden) == {i for i, plane in enumerate(planes, 1)
                             if i not in fixed and any(len(plane & planes[j - 1]) >= 3 for j in fixed)}
    line_index = {line: i for i, line in enumerate(lines)}
    cross, binary = [], []
    for p in sorted(planes[fixed[0] - 1]):
        for q in sorted(planes[fixed[1] - 1]):
            index = line_index[frozenset((p, q, p ^ q))]
            old_row = xor["row_variables"][index]
            allowed = sorted(set(old_row) - forbidden.keys())
            meets_third = bool(lines[index] & planes[fixed[2] - 1])
            assert len(allowed) == (22 if meets_third else 25)
            assert not set(allowed) & set(fixed)
            binary.extend((-a, -b) for a, b in combinations(allowed, 2))
            cross.append({"p": p, "q": q, "line_index": index,
                          "meets_third_fixed_block": meets_third,
                          "remaining_variables": allowed})
    assert Counter(len(g["remaining_variables"]) for g in cross) == {22: 3, 25: 46}
    assert len({v for g in cross for v in g["remaining_variables"]}) == 1216
    assert len(binary) == len(set(binary)) == 14493
    old_cnf = OLD.with_suffix(".cnf").read_text()
    header, body = old_cnf.split("\n", 1)
    assert header == "p cnf 35419 165223"
    assert len(body.splitlines()) == 165223 and body.endswith("\n")
    units = [fixed[2]] + [-v for v in sorted(forbidden)]
    clauses = [(literal,) for literal in units] + binary
    new_cnf = "p cnf 35419 180347\n" + body
    new_cnf += "".join(" ".join(map(str, clause)) + " 0\n" for clause in clauses)
    assert len(clauses) == 15124
    prefix.with_suffix(".cnf").write_text(new_cnf)
    prefix.with_suffix(".xor.json").write_bytes(OLD.with_suffix(".xor.json").read_bytes())
    cut = {"fixed_block_bases": fixed_bases, "fixed_block_variables": fixed,
           "new_selected_unit": fixed[2], "forbidden_by_fixed_block": groups,
           "forbidden_variable_reasons": {str(v): forbidden[v] for v in sorted(forbidden)},
           "cross_line_group": cross, "new_unit_literals": units,
           "binary_amo_clauses": len(binary), "new_cnf_clauses": len(clauses),
           "order": "Unchanged old CNF, third-block unit, sorted forbidden units, then p/q ordered cross-line pairwise AMO."}
    save(prefix.with_suffix(".cut.json"), cut)
    encoding = {"status": "Prepared exact full-design model up to lossless three-block normalization; no solver run",
                "scope": "All S_2(2,3,7) designs up to GL(7,2); no prescribed section or automorphism invariance",
                "variables": 35419, "cnf_clauses": 180347, "native_xor_rows": 2667,
                "original_plane_variables": 11811, "fixed_selected_variables": 3,
                "fixed_forbidden_variables": 630, "remaining_unfixed_plane_variables": 11178,
                "old_cnf_clauses": 165223, "additional_cnf_clauses": 15124,
                "cross_group_sizes": {"22": 3, "25": 46},
                "source_sha256": digest(Path(__file__)),
                "old_input_sha256": {suffix: digest(OLD.with_suffix(suffix))
                                     for suffix in (".encoding.json", ".cnf", ".xor.json", ".counter.json")},
                "file": {suffix: {"sha256": digest(prefix.with_suffix(suffix)),
                                  "bytes": prefix.with_suffix(suffix).stat().st_size}
                         for suffix in (".cnf", ".xor.json", ".cut.json")},
                "cpu_seconds": process_time() - started,
                "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024),
                "solver_run": False}
    save(prefix.with_suffix(".encoding.json"), encoding)
    print(json.dumps({k: encoding[k] for k in ("status", "cnf_clauses", "native_xor_rows", "cpu_seconds", "peak_rss_bytes")}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", default="global-cover-cut")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-z0-9-]+", args.tag):
        parser.error("Use lowercase letters, digits and hyphens")
    prepare(DATA / args.tag)


if __name__ == "__main__":
    main()
