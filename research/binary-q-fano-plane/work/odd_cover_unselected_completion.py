"""Encode the frozen residual model, or verify a saved native SAT witness.

Default execution only writes CNF and its full variable/row provenance. No
solver is imported or launched. A positive witness is checked in the original
seven-dimensional space, then yields a separately checked 369-block packing.
"""

from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import resource
import sys
from time import process_time


WORK = Path(__file__).resolve().parent
DATA = WORK / "data"
PREFIX = DATA / "odd-cover-unselected-completion"
INPUTS = {
    DATA / "odd-cover-unselected-residual.json": "f01e3737ee09f7d8251385f155f075254556dbe323a911cdbbbd236b18f414e2",
    WORK / "odd-cover-unselected-residual.py": "e0df337725dde89ef268a6b46f4027899edf04f968d04ecea5382326172d1bcb",
    DATA / "odd-cover-unselected-coupling.json": "22a64922616f307a795deaaacc5ee140eab8752f6d5c9c09e0a5cfc57e6afe4c",
}
VARIABLES = 1898
CLAUSES = 46585
SCOPE = "Completion of only the frozen 119-block partial odd cover; no imposed symmetry"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def path_for(suffix):
    return PREFIX.with_suffix(suffix)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def artifact(path):
    return {"path": str(path), "bytes": path.stat().st_size, "sha256": digest(path)}


def read_json(path):
    return json.loads(path.read_text())


def save_new(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


def check_frozen_inputs():
    for path, expected in INPUTS.items():
        require(digest(path) == expected, "frozen input hash: " + str(path))


def span(basis):
    require(len(basis) == 3 and all(type(v) is int and 0 < v < 128 for v in basis), "bad original basis")
    result = frozenset(a * basis[0] ^ b * basis[1] ^ c * basis[2]
                       for a, b, c in product((0, 1), repeat=3))
    require(len(result) == 8, "original block rank")
    return result


def original_lines(block):
    nonzero = sorted(block - {0})
    result = {row for row in combinations(nonzero, 3) if row[0] ^ row[1] ^ row[2] == 0}
    require(len(result) == 7, "original block line count")
    return result


def prepare():
    started = process_time()
    output_paths = [path_for(suffix) for suffix in (".cnf", ".geometry.json", ".encoding.json")]
    require(not any(path.exists() for path in output_paths), "Preserve the existing prepared model")
    check_frozen_inputs()
    residual = read_json(DATA / "odd-cover-unselected-residual.json")
    seed = read_json(DATA / "odd-cover-unselected-coupling.json")
    require(residual["model_complete"] is True and residual["incidence_complete"] is True
            and residual["zero_row_count"] == 0, "residual model is not complete with no zero row")
    allowed = [row for row in residual["candidates"] if row["allowed"]]
    require(len(allowed) == VARIABLES, "allowed candidate count")
    variables = [{"variable": index, "residual_candidate_id": row["candidate_id"], "basis": row["basis"]}
                 for index, row in enumerate(allowed, 1)]
    by_candidate = {row["residual_candidate_id"]: row["variable"] for row in variables}
    require(len(by_candidate) == VARIABLES, "repeated variable candidate")
    ambient = {row["line_id"]: row for row in residual["ambient_disjoint_lines"]}
    rows = []
    clauses = []
    occurrences = Counter()
    for record in residual["residual_rows"]:
        line_id = record["line_id"]
        positive = [by_candidate[candidate_id] for candidate_id in record["compatible_candidate_ids"]]
        require(positive and len(positive) == len(set(positive)), "empty or repeated row variable")
        first_clause = len(clauses) + 1
        clauses.append(positive)
        clauses.extend([-left, -right] for left, right in combinations(positive, 2))
        rows.append({"residual_line_id": line_id, "nonzero_points": ambient[line_id]["nonzero_points"],
                     "variables": positive, "first_clause_1based": first_clause,
                     "clause_count": len(clauses) - first_clause + 1})
        occurrences.update(positive)
    require(len(rows) == len({row["residual_line_id"] for row in rows}) == 1848, "residual row count")
    require(len(clauses) == CLAUSES and sum(map(len, (row["variables"] for row in rows))) == 13286,
            "CNF clause or incidence count")
    require(set(occurrences) == set(range(1, VARIABLES + 1)) and set(occurrences.values()) == {7},
            "candidate does not occur on seven residual rows")
    geometry = {"coordinate_convention": "B in low3 bits; quotient U in high4 bits",
                "fixed_119_bases": seed["blocks"], "variables": variables, "rows": rows,
                "variable_count": VARIABLES, "residual_row_count": 1848,
                "required_selected_candidates": 264, "scope": SCOPE}
    save_new(path_for(".geometry.json"), geometry)
    with path_for(".cnf").open("x") as stream:
        stream.write(f"p cnf {VARIABLES} {CLAUSES}\n")
        for clause in clauses:
            stream.write(" ".join(map(str, clause)) + " 0\n")
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)
    encoding = {"status": "PREPARED CNF only; no solver invoked", "source_sha256": digest(Path(__file__)),
                "inputs": {str(path): artifact(path) for path in INPUTS},
                "files": {suffix: artifact(path_for(suffix)) for suffix in (".cnf", ".geometry.json")},
                "variables": VARIABLES, "clauses": CLAUSES, "positive_row_clauses": 1848,
                "pairwise_at_most_one_clauses": 44737, "auxiliary_variables": 0,
                "symmetry_constraints": 0, "solver_invocations": 0,
                "equivalence": "Each original residual line is covered exactly once; seven lines per candidate force264 selected blocks",
                "scope": SCOPE, "cpu_seconds_before_encoding_write": process_time() - started,
                "peak_rss_bytes_before_encoding_write": peak}
    save_new(path_for(".encoding.json"), encoding)
    print(json.dumps({key: encoding[key] for key in ("status", "variables", "clauses",
                     "cpu_seconds_before_encoding_write", "peak_rss_bytes_before_encoding_write")}, indent=2))
    return encoding


def checked_inputs():
    check_frozen_inputs()
    encoding = read_json(path_for(".encoding.json"))
    require(encoding["source_sha256"] == digest(Path(__file__)), "generator hash")
    require(encoding["variables"] == VARIABLES and encoding["clauses"] == CLAUSES, "encoding counts")
    require(set(encoding["inputs"]) == {str(path) for path in INPUTS}, "input manifest keys")
    for path in INPUTS:
        require(encoding["inputs"][str(path)] == artifact(path), "input artifact changed")
    require(set(encoding["files"]) == {".cnf", ".geometry.json"}, "output manifest keys")
    for suffix, record in encoding["files"].items():
        require(record == artifact(path_for(suffix)), "prepared file changed")
    return encoding


def read_assignment(path):
    assignment = {}
    status_seen = False
    for row in path.read_text().splitlines():
        words = row.split()
        if not words or words[0] == "c":
            continue
        if words[0] == "s":
            require(words == ["s", "SATISFIABLE"] and not status_seen, "bad model status")
            status_seen = True
            continue
        require(words[0] == "v", "unexpected model line")
        for word in words[1:]:
            literal = int(word)
            if literal == 0:
                continue
            variable = abs(literal)
            require(1 <= variable <= VARIABLES, "model variable outside CNF")
            value = literal > 0
            require(variable not in assignment or assignment[variable] == value, "inconsistent model assignment")
            assignment[variable] = value
    require(status_seen and set(assignment) == set(range(1, VARIABLES + 1)), "incomplete native SAT model")
    return assignment


def verify_original_383_and_369(bases):
    """Use original spans/line triples; packing validation does not reuse coverage counts."""
    blocks = [span(basis) for basis in bases]
    require(len(blocks) == len(set(blocks)) == 383, "not 383 distinct original blocks")
    B = frozenset(range(8))
    require(B not in blocks, "defect block selected")
    counts = Counter()
    point_counts = Counter()
    owners = {}
    for block_id, block in enumerate(blocks, 1):
        counts.update(original_lines(block))
        point_counts.update(block - {0})
        for line in original_lines(block):
            owners.setdefault(line, []).append(block_id)
    B_lines = original_lines(B)
    require(len(counts) == 2667 and sum(counts.values()) == 2681, "original full line count")
    require(all(counts[line] == 3 for line in B_lines), "defect line multiplicity")
    require(all(value == 1 for line, value in counts.items() if line not in B_lines), "nondefect line multiplicity")
    require(all(point_counts[p] == 23 for p in range(1, 8))
            and all(point_counts[p] == 21 for p in range(8, 128)), "full odd-cover point degrees")
    require(Counter(len(block & B) for block in blocks) == {4: 21, 2: 98, 1: 264}, "full intersection types")
    removed = set()
    retained_owners = []
    for line in sorted(B_lines):
        line_owners = owners[line]
        require(len(line_owners) == 3 and all(len(blocks[index - 1] & B) == 4 for index in line_owners),
                "defect owners")
        keep = min(line_owners, key=lambda index: tuple(sorted(blocks[index - 1])))
        discard = set(line_owners) - {keep}
        require(not removed.intersection(discard), "defect-line deletion groups overlap")
        removed.update(discard)
        retained_owners.append({"defect_line": line, "kept_original_block_id": keep,
                                "removed_original_block_ids": sorted(discard)})
    require(len(removed) == 14, "packing deletion count")
    kept_ids = [index for index in range(1, 384) if index not in removed]
    packing_bases = [bases[index - 1] for index in kept_ids]
    # Fresh expansion and fresh line sets verify the extracted packing separately.
    packing_blocks = [span(basis) for basis in packing_bases]
    packing_lines = Counter(line for block in packing_blocks for line in original_lines(block))
    require(len(packing_blocks) == len(set(packing_blocks)) == 369, "packing block count")
    require(len(packing_lines) == 2583 and set(packing_lines.values()) == {1}, "packing has a repeated line")
    return ({"valid": True, "original_blocks": 383, "original_distinct_lines": 2667,
             "original_line_incidences": 2681, "defect_lines": 7, "defect_line_multiplicity": 3,
             "other_lines": 2660, "other_line_multiplicity": 1, "B_not_selected": True,
             "packing_valid": True, "packing_blocks": 369, "packing_distinct_lines": 2583,
             "complete_381_block_design_claimed": False},
            {"bases": packing_bases, "retained_original_block_ids": kept_ids,
             "removed_original_block_ids": sorted(removed), "defect_line_choices": retained_owners})


def verify_witness(model_path):
    checked_inputs()
    model_before = artifact(model_path)
    assignment = read_assignment(model_path)
    clauses = 0
    with path_for(".cnf").open() as stream:
        require(stream.readline().strip() == f"p cnf {VARIABLES} {CLAUSES}", "CNF header")
        for row in stream:
            numbers = [int(word) for word in row.split()]
            require(numbers and numbers[-1] == 0 and 0 not in numbers[:-1], "CNF clause format")
            require(all(1 <= abs(value) <= VARIABLES for value in numbers[:-1]), "CNF variable")
            require(any(assignment[abs(value)] == (value > 0) for value in numbers[:-1]), "native model fails original CNF")
            clauses += 1
    require(clauses == CLAUSES, "CNF clause count")
    geometry = read_json(path_for(".geometry.json"))
    selected = [row for row in geometry["variables"] if assignment[row["variable"]]]
    require(len(selected) == 264, "SAT must select264 graph blocks")
    for row in geometry["rows"]:
        require(sum(assignment[variable] for variable in row["variables"]) == 1, "original residual row")
    bases = geometry["fixed_119_bases"] + [row["basis"] for row in selected]
    validation, packing = verify_original_383_and_369(bases)
    checked_inputs()
    require(artifact(model_path) == model_before, "raw native witness changed")
    candidate = {"bases": bases, "selected_variables": [row["variable"] for row in selected],
                 "selected_residual_candidate_ids": [row["residual_candidate_id"] for row in selected],
                 "scope": SCOPE, "native_model": model_before}
    validation.update(original_cnf_clauses_checked=clauses, original_residual_rows_checked=1848,
                      native_model=model_before, cnf=artifact(path_for(".cnf")),
                      generator_source_sha256=digest(Path(__file__)), scope=SCOPE)
    for suffix in (".candidate.json", ".packing.json", ".validation.json"):
        require(not path_for(suffix).exists(), "Preserve existing positive certificate")
    save_new(path_for(".candidate.json"), candidate)
    save_new(path_for(".packing.json"), packing)
    save_new(path_for(".validation.json"), validation)
    return validation


if __name__ == "__main__":
    prepare()
