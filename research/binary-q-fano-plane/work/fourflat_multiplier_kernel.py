"""Subsecond exact translation-tensor probe; no cubic matrix or SAT.

Evaluation coordinates become exact quotient coordinates only after attaining
the independently certified dimensions 1300 and 1574 of the quadratic spaces.
"""

from time import monotonic, process_time

CPU_STARTED, WALL_STARTED = process_time(), monotonic()

from hashlib import sha256
import json
from pathlib import Path
import resource
import signal

from affine_multiplier import evaluate, stable_geometry
from fourflat_obstruction import fourflat_rows


DATA = Path(__file__).resolve().parent / "data"
SEED = "binary-q-fano-fourflat-translation-tensor-v1"
COUNT = 2048


class BudgetStop(Exception):
    pass


def insert(row, pivots):
    while row:
        lead = row.bit_length() - 1
        if lead not in pivots:
            pivots[lead] = row
            return True
        row ^= pivots[lead]
    return False


def probe(report):
    data = stable_geometry()
    rows, labels = fourflat_rows(data)
    _, characters, old = evaluate(data, COUNT, SEED)
    if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss > 150_000_000:
        raise BudgetStop("150 MB memory guard")
    ones = (1 << COUNT) - 1
    new = []
    for _, _, k, incident in rows:
        e1 = e2 = 0
        for index in incident:
            value = characters[index]
            e2 ^= e1 & value
            e1 ^= value
        assert not e1 and k in (8, 10)
        new.append(e2 ^ (ones if (k >> 1) & 1 else 0))
    pivots = {}
    for row in old:
        insert(row, pivots)
    report.update(phase="old quadratic evaluation rank completed",
                  old_quadratic_evaluation_rank=len(pivots))
    if len(pivots) != 1300:
        report["status"] = "evaluation lower bound only; no quotient claim"
        return
    combined = {lead: (row, 0) for lead, row in pivots.items()}
    coordinates, quotient_dimension = [], 0
    for row in new:
        value, coordinate = row, 0
        while value:
            lead = value.bit_length() - 1
            if lead not in combined:
                unit = 1 << quotient_dimension
                quotient_dimension += 1
                combined[lead] = value, unit
                coordinate ^= unit
                break
            other, tag = combined[lead]
            value ^= other
            coordinate ^= tag
        coordinates.append(coordinate)
    report.update(phase="joint quadratic quotient completed",
                  joint_quadratic_evaluation_rank=len(combined),
                  quotient_dimension=quotient_dimension)
    if len(combined) != 1574 or quotient_dimension != 274:
        report["status"] = "evaluation lower bound only; no quotient claim"
        return
    tensor_rows = [sum(coordinate << (274 * i) for i in range(6)
                       if (label["a"] >> i) & 1)
                   for coordinate, label in zip(coordinates, labels)]
    tensor_pivots, kernel = {}, []
    for index, row in enumerate(tensor_rows):
        value, source = row, 1 << index
        while value:
            lead = value.bit_length() - 1
            if lead not in tensor_pivots:
                tensor_pivots[lead] = value, source
                break
            other, tag = tensor_pivots[lead]
            value ^= other
            source ^= tag
        if not value:
            kernel.append(source)
    for source in kernel:
        value, remaining = 0, source
        while remaining:
            bit = remaining & -remaining
            value ^= tensor_rows[bit.bit_length() - 1]
            remaining ^= bit
        assert not value
    assert len(tensor_pivots) + len(kernel) == 1953
    if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss > 150_000_000:
        raise BudgetStop("150 MB memory guard")
    report.update(
        status="exact translation-tensor quotient rank and complete kernel",
        phase="completed",
        tensor_source_rows=1953,
        tensor_ambient_dimension=6 * 274,
        tensor_rank=len(tensor_pivots),
        tensor_kernel_dimension=len(kernel),
        new_cubic_directions_mod_old_lower_bound=len(tensor_pivots),
        tensor_kernel_source_hex=[hex(value) for value in kernel],
        fourflat_quotient_coordinate_hex=[hex(value) for value in coordinates],
        fourflat_characters=[label["a"] for label in labels],
        quadratic_evaluation_matrix_sha256=sha256(b"".join(
            value.to_bytes(COUNT // 8, "little") for value in old + new)).hexdigest(),
        tensor_matrix_sha256=sha256(b"".join(value.to_bytes(206, "little")
                                            for value in tensor_rows)).hexdigest(),
    )


def main():
    prior = DATA / "fourflat-obstruction.json"
    report = {
        "status": "in progress",
        "scope": "Exact first translation derivative modulo U only; no cubic-kernel or degree-fall claim.",
        "prior_quadratic_certificate_sha256": sha256(prior.read_bytes()).hexdigest(),
        "evaluation_points": COUNT,
        "evaluation_seed": SEED,
        "evaluation_rule": "affine_multiplier.evaluate: zero, 510 units, then SHAKE256(seed + uint32 little-endian free index), low bit first",
        "tensor_coordinate_rule": "six consecutive 274-bit quotient blocks, corresponding to standard H coordinates; row a tensor [Qprime]",
        "source_row_rule": "same 1953 fourflat_rows labels/order as prior fourflat-obstruction certificate",
        "cpu_guard_seconds": 0.94,
        "memory_guard_bytes": 150_000_000,
        "frozen_source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "dependency_sha256": {name: sha256((DATA.parent / name).read_bytes()).hexdigest()
                              for name in ("affine_multiplier.py", "fourflat_obstruction.py",
                                           "affine_obstruction.py", "independent_probe.py")},
        "linear_closure_sha256": sha256((DATA / "affine-obstruction-closure.json").read_bytes()).hexdigest(),
    }

    def stop(*_):
        raise BudgetStop("subsecond CPU or wall limit reached")

    signal.signal(signal.SIGPROF, stop)
    signal.signal(signal.SIGALRM, stop)
    signal.setitimer(signal.ITIMER_PROF, max(0.01, 0.94 - (process_time() - CPU_STARTED)))
    signal.setitimer(signal.ITIMER_REAL, 3)
    try:
        probe(report)
    except BudgetStop as error:
        report.update(status="budget stop; only completed stages retained", stop_reason=str(error))
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.setitimer(signal.ITIMER_REAL, 0)
    report.update(cpu_seconds=round(process_time() - CPU_STARTED, 6),
                  elapsed_seconds=round(monotonic() - WALL_STARTED, 6),
                  peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    (DATA / "fourflat-multiplier-kernel.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: report[key] for key in (
        "status", "cpu_seconds", "elapsed_seconds", "peak_rss_bytes")
        if key in report} | {key: report[key] for key in (
            "old_quadratic_evaluation_rank", "joint_quadratic_evaluation_rank",
            "tensor_rank", "tensor_kernel_dimension") if key in report}))


if __name__ == "__main__":
    main()
