"""Prepare only the exact C7 fractional quotient of the frozen residual model.

It contains no LP call, elimination, or candidate-family enumeration.
It expands only the bases already stored in
the frozen geometry to validate the induced permutations and all incidences.
"""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import resource
import signal
import sys
from time import monotonic, process_time


WORK = Path(__file__).resolve().parent
DATA = WORK / "data"
INPUT = DATA / "odd-cover-unselected-completion.geometry.json"
INPUT_HASH = "7de236f6ffa4ac806134d07aab2b41bf5e16ec6bf841b57b7f5ea85b4de17382"
CLAIM = DATA / "odd-cover-unselected-fractional.prepare.started.json"
QUOTIENT = DATA / "odd-cover-unselected-fractional.quotient.json"
LP = DATA / "odd-cover-unselected-fractional.lp"
RESULT = DATA / "odd-cover-unselected-fractional.prepare.json"
H_IMAGES = (3, 4, 1, 22, 37, 27, 64)
VARIABLES = 1898
ROWS = 1848
QUOTIENT_COLUMNS = 272
QUOTIENT_ROWS = 264
CPU_GUARD = 0.75
RSS_GUARD = 100_000_000


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def rss():
    scale = 1 if sys.platform == "darwin" else 1024
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * scale


def guard():
    require(process_time() < CPU_GUARD, "CPU guard reached")
    require(rss() < RSS_GUARD, "RSS guard reached")


def save_new(path, document):
    with path.open("x") as stream:
        json.dump(document, stream, indent=2, sort_keys=True)
        stream.write("\n")


def image(vector):
    result = 0
    for bit, target in enumerate(H_IMAGES):
        if (vector >> bit) & 1:
            result ^= target
    return result


def stored_block(basis):
    require(len(basis) == 3 and all(type(v) is int and 0 < v < 128 for v in basis), "Stored basis")
    a, b, c = basis
    points = {0, a, b, c, a ^ b, a ^ c, b ^ c, a ^ b ^ c}
    require(len(points) == 8, "Stored block dimension")
    return tuple(sorted(points - {0}))


def cycles(permutation):
    require(sorted(permutation) == list(range(len(permutation))), "Action is not a permutation")
    result = []
    assigned = [-1] * len(permutation)
    for start in range(len(permutation)):
        if assigned[start] != -1:
            continue
        orbit = []
        current = start
        while assigned[current] == -1:
            assigned[current] = len(result)
            orbit.append(current)
            current = permutation[current]
        require(current == start and len(orbit) in (1, 7), "C7 orbit closure")
        result.append(orbit)
    return result, assigned


def prepare(report):
    require(digest(INPUT) == INPUT_HASH, "Frozen geometry hash")
    model = json.loads(INPUT.read_text())
    require(model["variable_count"] == VARIABLES and model["residual_row_count"] == ROWS, "Original dimensions")
    require(model["required_selected_candidates"] == 264, "Original total weight")
    for bit in range(7):
        value = 1 << bit
        for _ in range(7):
            value = image(value)
        require(value == 1 << bit, "Generator seventh power")
    require(any(image(1 << bit) != 1 << bit for bit in range(7)), "Nontrivial generator")

    seed = [stored_block(basis) for basis in model["fixed_119_bases"]]
    require(len(seed) == len(set(seed)) == 119, "Frozen seed size")
    seed_set = set(seed)
    require(all(tuple(sorted(image(point) for point in block)) in seed_set for block in seed),
            "Generator preserves every seed block as a set")
    records = model["variables"]
    require(len(records) == VARIABLES and all(type(item["variable"]) is int for item in records)
            and [item["variable"] for item in records] == list(range(1, VARIABLES + 1)), "Original variable order")
    blocks = [stored_block(item["basis"]) for item in records]
    require(len(set(blocks)) == VARIABLES, "Distinct stored candidates")
    require(all(len({point >> 3 for point in block}) == 7
                and all(point >= 8 for point in block) for block in blocks), "Candidates are B-disjoint graphs")
    block_index = {block: index for index, block in enumerate(blocks)}
    column_permutation = [block_index[tuple(sorted(image(point) for point in block))] for block in blocks]

    rows = model["rows"]
    require(len(rows) == ROWS and len({row["residual_line_id"] for row in rows}) == ROWS, "Original row identities")
    line_points = []
    original_row_variables = []
    incidence = Counter()
    for index, row in enumerate(rows):
        points = row["nonzero_points"]
        require(len(points) == 3 and all(type(point) is int and 8 <= point < 128 for point in points)
                and points == sorted(set(points)) and points[0] ^ points[1] == points[2], "Original line geometry")
        line_points.append(tuple(points))
        variables = row["variables"]
        require(variables and all(type(value) is int and 1 <= value <= VARIABLES for value in variables)
                and len(set(variables)) == len(variables), "Original row variables")
        require(all(set(points).issubset(blocks[value - 1]) for value in variables), "Stored incidence geometry")
        original_row_variables.append(set(variables))
        incidence.update(variables)
        if index % 64 == 0:
            guard()
    require(len(set(line_points)) == ROWS, "Distinct original line geometry")
    require(set(incidence) == set(range(1, VARIABLES + 1))
            and set(incidence.values()) == {7}, "Seven distinct lines per stored candidate")
    line_index = {line: index for index, line in enumerate(line_points)}
    row_permutation = [line_index[tuple(sorted(image(point) for point in line))] for line in line_points]
    for index, variables in enumerate(original_row_variables):
        transported = {column_permutation[value - 1] + 1 for value in variables}
        require(transported == original_row_variables[row_permutation[index]], "Action preserves complete incidence row")

    row_orbits, row_to_orbit = cycles(row_permutation)
    column_orbits, column_to_orbit = cycles(column_permutation)
    require(len(row_orbits) == QUOTIENT_ROWS and all(len(orbit) == 7 for orbit in row_orbits), "264 free row orbits")
    require(len(column_orbits) == QUOTIENT_COLUMNS
            and Counter(map(len, column_orbits)) == {1: 1, 7: 271}, "One fixed and 271 free column orbits")
    fixed_column = next(index for index, orbit in enumerate(column_orbits) if len(orbit) == 1)
    require(column_orbits[fixed_column] == [735] and records[735]["residual_candidate_id"] == 3667,
            "Unique fixed candidate identity")
    require(blocks[735] == stored_block((10, 18, 33)), "Unique fixed candidate geometry")

    matrix = []
    for orbit in row_orbits:
        entries = Counter(column_to_orbit[value - 1] for value in original_row_variables[orbit[0]])
        row = [entries.get(index, 0) for index in range(QUOTIENT_COLUMNS)]
        for original_index in orbit:
            recovered = Counter(column_to_orbit[value - 1] for value in original_row_variables[original_index])
            require(recovered == entries, "Every original row recovers the same quotient equation")
        matrix.append(row)
    for column, orbit in enumerate(column_orbits):
        require(sum(row[column] for row in matrix) == len(orbit), "Quotient column normalization")
    require(sum(map(sum, matrix)) == VARIABLES, "Quotient incidence total")
    require(sum(row[fixed_column] != 0 for row in matrix) == 1, "Fixed candidate meets exactly one row orbit")
    guard()

    quotient = {
        "input_path": str(INPUT), "input_sha256": INPUT_HASH,
        "generator_basis_images": list(H_IMAGES),
        "original_row_count": ROWS, "original_variable_count": VARIABLES,
        "row_count": QUOTIENT_ROWS, "column_count": QUOTIENT_COLUMNS,
        "row_permutation_zero_based": row_permutation,
        "column_permutation_zero_based": column_permutation,
        "row_orbits": [{"row_indices_zero_based": orbit,
                        "original_line_ids": [rows[index]["residual_line_id"] for index in orbit]}
                       for orbit in row_orbits],
        "column_orbits": [{"original_variable_ids": [index + 1 for index in orbit],
                           "residual_candidate_ids": [records[index]["residual_candidate_id"] for index in orbit]}
                          for orbit in column_orbits],
        "original_row_to_orbit": row_to_orbit,
        "original_variable_to_orbit": column_to_orbit,
        "matrix": matrix, "right_hand_side": [1] * QUOTIENT_ROWS,
        "fixed_column_zero_based": fixed_column, "fixed_original_variable_id": 736,
        "matrix_entry_sum": VARIABLES,
        "matrix_nonzero_entry_count": sum(value != 0 for row in matrix for value in row),
        "variable_convention": "z_C is the common weight of EACH original block in C; never an orbit total",
        "original_variable_recovery": "x_j = z_[original_variable_to_orbit[j-1]]",
        "farkas_row_recovery": "lambda_i = y_[original_row_to_orbit[i]] /7",
        "scope": "Nonnegative rational exact cover of the frozen 119-block residual model; no integrality or symmetry assumption on the original fractional problem",
    }
    lp_lines = ["Minimize", " obj: 0 z0", "Subject To"]
    for index, row in enumerate(matrix):
        expression = " + ".join(str(value) + " z" + str(column) for column, value in enumerate(row) if value)
        lp_lines.append(" r" + str(index) + ": " + expression + " = 1")
    lp_lines += ["Bounds"] + [" 0 <= z" + str(index) for index in range(QUOTIENT_COLUMNS)] + ["End"]
    lp_text = "\n".join(lp_lines) + "\n"
    require(digest(INPUT) == INPUT_HASH and digest(Path(__file__)) == report["source_sha256"], "Frozen source/input changed")
    guard()
    return quotient, lp_text


def main():
    require(sys.argv[1:] == ["--prepare"], "Prepared source only; execution requires explicit --prepare")
    require(not any(path.exists() for path in (CLAIM, QUOTIENT, LP, RESULT)), "Preserve the unique preparation attempt")
    started = monotonic()
    report = {
        "source_sha256": digest(Path(__file__)), "input_path": str(INPUT), "input_sha256": INPUT_HASH,
        "complete": False, "quotient_prepared": False, "fractional_feasibility": None,
        "lp_solver_invocations": 0, "elimination_performed": False,
        "ambient_candidate_enumeration_performed": False,
        "cpu_guard_seconds": CPU_GUARD, "rss_guard_bytes": RSS_GUARD,
    }
    save_new(CLAIM, report)

    def stop(*_):
        raise TimeoutError("CPU signal guard reached")

    signal.signal(signal.SIGPROF, stop)
    signal.setitimer(signal.ITIMER_PROF, max(0.01, CPU_GUARD - process_time()))
    try:
        quotient, lp_text = prepare(report)
    except Exception as error:
        report.update(status="INCOMPLETE: no quotient or feasibility conclusion", exception=repr(error))
    else:
        report.update(status="PREPARED quotient only; fractional feasibility undecided",
                      original_incidence_verified=True, all_original_rows_recover_quotient=True)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    if report.get("original_incidence_verified") is True:
        save_new(QUOTIENT, quotient)
        with LP.open("x") as stream:
            stream.write(lp_text)
        report.update(complete=True, quotient_prepared=True,
                      quotient_path=str(QUOTIENT), quotient_sha256=digest(QUOTIENT),
                      lp_path=str(LP), lp_sha256=digest(LP))
    report.update(cpu_seconds_before_result_write=process_time(), peak_rss_bytes_before_result_write=rss(),
                  wall_seconds_before_result_write=monotonic() - started,
                  claim_sha256=digest(CLAIM))
    save_new(RESULT, report)
    print(json.dumps({"status": report["status"], "complete": report["complete"],
                      "cpu_seconds_after_write": process_time(), "peak_rss_bytes_after_write": rss()}))
    return 0 if report["complete"] and process_time() < 1 and rss() < RSS_GUARD else 1


if __name__ == "__main__":
    raise SystemExit(main())
