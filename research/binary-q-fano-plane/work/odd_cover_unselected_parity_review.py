"""One independent replay of the frozen parity solution; no elimination."""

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
SOURCE = WORK / "odd_cover_unselected_parity.py"
GEOMETRY = DATA / "odd-cover-unselected-completion.geometry.json"
PRODUCER_CLAIM = DATA / "odd-cover-unselected-parity.started.json"
CERTIFICATE = DATA / "odd-cover-unselected-parity.json"
CLAIM = DATA / "odd-cover-unselected-parity.review.started.json"
OUTPUT = DATA / "odd-cover-unselected-parity.review.json"
FROZEN = {
    SOURCE: "59c8c08b9c017fce7657f6664105262c443ff757608a418496e9215149a3bd27",
    GEOMETRY: "7de236f6ffa4ac806134d07aab2b41bf5e16ec6bf841b57b7f5ea85b4de17382",
    PRODUCER_CLAIM: "58c2c8f7fd45aa7d0a554a6ae4047403907d93884b751c8be9a60b17f96d283c",
    CERTIFICATE: "e769033c97596c6e721673f6eaa74f0e6dee8de6176c9e5328e8f18c5340769f",
}
VARIABLES = 1898
ROWS = 1848
CPU_GUARD = 0.75
MEMORY_BYTES = 100_000_000


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def peak_rss():
    scale = 1 if sys.platform == "darwin" else 1024
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * scale


def guard():
    require(process_time() < CPU_GUARD, "CPU guard reached")
    require(peak_rss() < MEMORY_BYTES, "RSS guard reached")


def save_new(path, document):
    with path.open("x") as stream:
        json.dump(document, stream, indent=2, sort_keys=True)
        stream.write("\n")


def check(document):
    for path, expected in FROZEN.items():
        require(path.stat().st_size < 5_000_000, "Input size guard")
        require(digest(path) == expected, "Frozen input hash: " + path.name)
    model = json.loads(GEOMETRY.read_text())
    claim = json.loads(PRODUCER_CLAIM.read_text())
    certificate = json.loads(CERTIFICATE.read_text())
    guard()
    for item in (claim, certificate):
        require(item["source_sha256"] == FROZEN[SOURCE], "Producer source binding")
        require(item["input_sha256"] == FROZEN[GEOMETRY], "Geometry binding")
        require(item["input_path"] == str(GEOMETRY), "Geometry path binding")
        require(item["variable_count"] == VARIABLES and item["row_count"] == ROWS, "Producer dimensions")
        require(item["solver_invocations"] == 0, "Producer solver count")
    require(claim["complete"] is False and claim["parity_inconsistent"] is None
            and claim["certificate_directly_verified"] is False, "Initial producer claim")
    require(certificate["claim_sha256"] == FROZEN[PRODUCER_CLAIM], "Producer claim binding")
    require(certificate["complete"] is True and certificate["parity_inconsistent"] is False
            and certificate["certificate_directly_verified"] is True, "Completed consistent certificate")
    require(certificate["processed_row_count"] == ROWS, "All producer rows processed")
    require(certificate["coefficient_rank"] == 1275
            and certificate["free_variable_count"] == 623, "Frozen producer-reported rank fields")
    require(model["variable_count"] == VARIABLES and model["residual_row_count"] == ROWS, "Geometry dimensions")
    variable_ids = [item["variable"] for item in model["variables"]]
    require(all(type(value) is int for value in variable_ids)
            and variable_ids == list(range(1, VARIABLES + 1)), "Original variable identities")
    rows = model["rows"]
    require(len(rows) == ROWS
            and len({row["residual_line_id"] for row in rows}) == ROWS, "Original row identities")

    encoded = certificate["parity_solution_hex"]
    require(type(encoded) is str, "Hexadecimal solution type")
    assignment = int(encoded, 16)
    require(0 <= assignment < 1 << VARIABLES and hex(assignment) == encoded, "Canonical bounded solution mask")
    selected = certificate["selected_variable_ids"]
    require(type(selected) is list and all(type(value) is int for value in selected), "Selected variable types")
    decoded = [value for value in range(1, VARIABLES + 1) if (assignment >> (value - 1)) & 1]
    require(selected == decoded, "Selected IDs equal every set bit, in order")
    require(len(selected) == certificate["parity_solution_weight"] == 664, "Solution weight")
    selected_set = set(selected)

    incidences = Counter()
    row_checks = []
    multiplicities = Counter()
    for index, row in enumerate(rows):
        variables = row["variables"]
        require(type(variables) is list and variables, "Original row variables")
        require(all(type(value) is int and 1 <= value <= VARIABLES for value in variables)
                and len(set(variables)) == len(variables), "Distinct valid original row variables")
        incidences.update(variables)
        covered = sum(value in selected_set for value in variables)
        require(covered % 2 == 1, "Original row is not odd: " + str(index))
        row_checks.append({"row_index": index, "residual_line_id": row["residual_line_id"],
                           "selected_candidate_count": covered})
        multiplicities[covered] += 1
        if index % 64 == 0:
            guard()
    require(set(incidences) == set(range(1, VARIABLES + 1))
            and set(incidences.values()) == {7}, "Seven original rows per candidate")
    require(sum(count * frequency for count, frequency in multiplicities.items()) == 7 * len(selected),
            "Selected incidence total")
    for path, expected in FROZEN.items():
        require(digest(path) == expected, "Frozen input changed: " + path.name)
    require(digest(Path(__file__)) == document["checker_sha256"], "Checker changed during replay")
    guard()
    document.update(
        status="PASS: saved assignment satisfies every original parity row",
        complete=True,
        directly_verified_parity_solution=True,
        frozen_inputs_unchanged=True,
        selected_ids_equal_mask=True,
        selected_variable_count=len(selected),
        verified_row_count=len(row_checks),
        all_original_rows_odd=True,
        selected_incidence_count=7 * len(selected),
        row_multiplicity_histogram=dict(sorted(multiplicities.items())),
        selected_assignment_is_exact_cover=all(count == 1 for count in multiplicities),
        producer_reported_coefficient_rank=certificate["coefficient_rank"],
        producer_reported_free_variable_count=certificate["free_variable_count"],
        rank_independently_recomputed=False,
        original_row_checks=row_checks,
    )


def main():
    require(not CLAIM.exists() and not OUTPUT.exists(), "Preserve the unique review attempt")
    started = monotonic()
    document = {
        "checker_sha256": digest(Path(__file__)),
        "frozen_inputs": {str(path): value for path, value in FROZEN.items()},
        "complete": False,
        "directly_verified_parity_solution": False,
        "elimination_performed": False,
        "geometry_enumeration_performed": False,
        "research_module_imports": 0,
        "solver_invocations": 0,
        "cpu_guard_seconds": CPU_GUARD,
        "rss_guard_bytes": MEMORY_BYTES,
        "scope": "Direct substitution into the frozen 119-block seed's necessary parity relaxation only",
    }
    save_new(CLAIM, document)

    def stop(*_):
        raise TimeoutError("CPU signal guard reached")

    signal.signal(signal.SIGPROF, stop)
    signal.setitimer(signal.ITIMER_PROF, max(0.01, CPU_GUARD - process_time()))
    try:
        check(document)
    except Exception as error:
        document.update(status="INCOMPLETE: no independent verification",
                        complete=False, directly_verified_parity_solution=False, exception=repr(error))
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    document.update(cpu_seconds_before_write=process_time(), wall_seconds_before_write=monotonic() - started,
                    peak_rss_bytes_before_write=peak_rss(), review_claim_sha256=digest(CLAIM))
    save_new(OUTPUT, document)
    print(json.dumps({"status": document["status"], "complete": document["complete"],
                      "cpu_seconds_after_write": process_time(),
                      "peak_rss_bytes_after_write": peak_rss()}))
    return 0 if document["complete"] and process_time() < 1 and peak_rss() < MEMORY_BYTES else 1


if __name__ == "__main__":
    raise SystemExit(main())
