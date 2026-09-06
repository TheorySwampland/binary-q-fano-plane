"""One exact GF(2) diagnostic of the fixed 119-block residual model.

This is a necessary relaxation of the already checked integer model. It
retains full row provenance and directly verifies either a contradictory
odd set of original rows or a solution of every original parity equation.
No solver, geometry enumeration, or project module is imported.
"""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import resource
import signal
import sys
from time import monotonic, process_time


DATA = Path(__file__).resolve().parent / "data"
INPUT = DATA / "odd-cover-unselected-completion.geometry.json"
INPUT_HASH = "7de236f6ffa4ac806134d07aab2b41bf5e16ec6bf841b57b7f5ea85b4de17382"
OUTPUT = DATA / "odd-cover-unselected-parity.json"
CLAIM = DATA / "odd-cover-unselected-parity.started.json"
VARIABLES = 1898
ROW_COUNT = 1848
CPU_GUARD = 0.75
MEMORY_BYTES = 100_000_000


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def save_new(path, document):
    with path.open("x") as stream:
        json.dump(document, stream, indent=2, sort_keys=True)
        stream.write("\n")


def peak_rss():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)


def check_budget():
    require(process_time() < CPU_GUARD, "CPU guard reached")
    require(peak_rss() < MEMORY_BYTES, "RSS guard reached")


def indices(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def compute(document):
    require(digest(INPUT) == INPUT_HASH, "Frozen geometry changed")
    model = json.loads(INPUT.read_text())
    require(model["variable_count"] == VARIABLES and model["residual_row_count"] == ROW_COUNT, "Model size")
    require([item["variable"] for item in model["variables"]] == list(range(1, VARIABLES + 1)), "Variable order")
    rows = model["rows"]
    require(len(rows) == ROW_COUNT and len({row["residual_line_id"] for row in rows}) == ROW_COUNT, "Row identity")
    original = []
    occurrences = Counter()
    for row in rows:
        variables = row["variables"]
        require(variables and len(set(variables)) == len(variables), "Empty or repeated row variable")
        require(all(type(v) is int and 1 <= v <= VARIABLES for v in variables), "Variable range")
        original.append(sum(1 << (v - 1) for v in variables) | (1 << VARIABLES))
        occurrences.update(variables)
    require(set(occurrences) == set(range(1, VARIABLES + 1)) and set(occurrences.values()) == {7}, "Seven incidences per candidate")
    check_budget()

    coefficient_mask = (1 << VARIABLES) - 1
    basis = {}
    contradiction = None
    for row_index, row in enumerate(original):
        source = 1 << row_index
        while row & coefficient_mask:
            pivot = ((row & coefficient_mask) & -(row & coefficient_mask)).bit_length() - 1
            if pivot not in basis:
                basis[pivot] = (row, source)
                break
            old_row, old_source = basis[pivot]
            row ^= old_row
            source ^= old_source
        else:
            if row >> VARIABLES:
                contradiction = source
                document["processed_row_count"] = row_index + 1
                break
        if row_index % 32 == 0:
            check_budget()

    if contradiction is not None:
        selected = list(indices(contradiction))
        replay = 0
        for row_index in selected:
            replay ^= original[row_index]
        require(replay == 1 << VARIABLES and len(selected) % 2 == 1, "Contradiction source replay")
        incidence = Counter(v for i in selected for v in rows[i]["variables"])
        column_counts = [incidence[v] for v in range(1, VARIABLES + 1)]
        require(all(value % 2 == 0 for value in column_counts), "Original candidate has odd incidence in obstruction")
        document.update(status="INCONSISTENT: explicit odd row set has even incidence on every candidate",
                        parity_inconsistent=True, independent_coefficient_rows_before_stop=len(basis),
                        obstruction_row_indices=selected, obstruction_source_hex=hex(contradiction),
                        obstruction_original_lines=[{"line_id": rows[i]["residual_line_id"],
                                                     "nonzero_points": rows[i]["nonzero_points"]} for i in selected],
                        obstruction_candidate_incidence_counts=column_counts,
                        obstruction_row_count=len(selected), certificate_directly_verified=True)
    else:
        assignment = 0
        for pivot in sorted(basis, reverse=True):
            row, _ = basis[pivot]
            if ((row >> VARIABLES) ^ ((row & coefficient_mask & assignment).bit_count() & 1)) & 1:
                assignment |= 1 << pivot
        require(all((row & assignment).bit_count() % 2 == 1 for row in original), "Original parity solution replay")
        document.update(status="CONSISTENT parity relaxation; integer exact cover remains independently UNSAT",
                        parity_inconsistent=False, processed_row_count=ROW_COUNT, coefficient_rank=len(basis),
                        free_variable_count=VARIABLES - len(basis), parity_solution_hex=hex(assignment),
                        selected_variable_ids=[i + 1 for i in indices(assignment)],
                        parity_solution_weight=assignment.bit_count(), certificate_directly_verified=True)
    check_budget()
    require(digest(INPUT) == INPUT_HASH, "Frozen geometry changed during computation")
    document["complete"] = True


def main():
    require(not OUTPUT.exists() and not CLAIM.exists(), "Preserve the single existing attempt")
    started = monotonic()
    document = {"source_sha256": digest(Path(__file__)), "input_path": str(INPUT), "input_sha256": INPUT_HASH,
                "complete": False, "parity_inconsistent": None, "certificate_directly_verified": False,
                "solver_invocations": 0, "variable_count": VARIABLES, "row_count": ROW_COUNT,
                "cpu_guard_seconds": CPU_GUARD, "rss_guard_bytes": MEMORY_BYTES,
                "scope": "Only a necessary GF(2) relaxation of the frozen 119-block seed; no symmetry restriction"}
    save_new(CLAIM, document)

    def stop(*_):
        raise TimeoutError("CPU signal guard reached")

    signal.signal(signal.SIGPROF, stop)
    signal.setitimer(signal.ITIMER_PROF, max(0.01, CPU_GUARD - process_time()))
    try:
        compute(document)
    except Exception as error:
        document.update(status="INCOMPLETE; no parity conclusion", complete=False,
                        parity_inconsistent=None, certificate_directly_verified=False, exception=repr(error))
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    document.update(cpu_seconds_before_write=process_time(), wall_seconds_before_write=monotonic() - started,
                    peak_rss_bytes_before_write=peak_rss(), claim_sha256=digest(CLAIM))
    save_new(OUTPUT, document)
    print(json.dumps({"status": document["status"], "complete": document["complete"],
                      "cpu_seconds_after_write": process_time(), "peak_rss_bytes_after_write": peak_rss()}))
    return 0 if document["complete"] and process_time() < 1 and peak_rss() < MEMORY_BYTES else 1


if __name__ == "__main__":
    raise SystemExit(main())
