"""Project existing translation-tensor witnesses; no new evaluation matrix."""

from time import process_time, monotonic

CPU_STARTED, WALL_STARTED = process_time(), monotonic()

from hashlib import sha256
import json
from pathlib import Path
import resource
import signal


DATA = Path(__file__).resolve().parent / "data"


def bits(value):
    while value:
        bit = value & -value
        yield bit.bit_length() - 1
        value ^= bit


def residue(a, b):
    pivot = a.bit_length() - 1
    return b ^ a if (b >> pivot) & 1 else b


def quotient_coordinate(a, b):
    pivot = a.bit_length() - 1
    b = residue(a, b)
    return sum(((b >> position) & 1) << i
               for i, position in enumerate(j for j in range(6) if j != pivot))


def main():
    report = {"status": "in progress", "scope": "Pure projection/back-substitution of existing tensor sources; no new evaluations or old cubic matrix."}

    def stop(*_):
        raise TimeoutError("0.09 CPU second postprocessing guard")

    signal.signal(signal.SIGPROF, stop)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, 0.09 - (process_time() - CPU_STARTED)))
    try:
        input_paths = [DATA / "fourflat-multiplier-kernel.json", DATA / "fourflat-obstruction.json"]
        blobs = [path.read_bytes() for path in input_paths]
        record, geometric = [json.loads(blob) for blob in blobs]
        report["input_sha256"] = {path.name: sha256(blob).hexdigest()
                                  for path, blob in zip(input_paths, blobs)}
        report["frozen_source_sha256"] = sha256(Path(__file__).read_bytes()).hexdigest()
        assert record["tensor_rank"] == 309 and record["tensor_kernel_dimension"] == 1644
        labels = geometric["fourflat_rows"]
        characters = record["fourflat_characters"]
        coordinates = [int(value, 16) for value in record["fourflat_quotient_coordinate_hex"]]
        kernel = [int(value, 16) for value in record["tensor_kernel_source_hex"]]
        assert characters == [label["a"] for label in labels]
        source_pivots = {source.bit_length() - 1: source for source in kernel}
        assert len(source_pivots) == len(kernel)
        lookup, projected_rows = {}, []
        for index, label in enumerate(labels):
            a = label["a"]
            b = next(value for value in label["annihilator"] if value != a)
            lookup[a, residue(a, b)] = index
            projected_rows.append(quotient_coordinate(a, b) << (5 * (a - 1)))

        def project(source):
            result = 0
            for index in bits(source):
                result ^= projected_rows[index]
            return result

        def back_substitute(source):
            value = [0] * 6
            for index in bits(source):
                for axis in bits(characters[index]):
                    value[axis] ^= coordinates[index]
            return not any(value)

        natural = []
        for axis in range(6):
            lam = 1 << axis
            source = sum(1 << lookup[a, residue(a, lam)]
                         for a in range(1, 64) if a != lam)
            remaining = source
            while remaining and remaining.bit_length() - 1 in source_pivots:
                remaining ^= source_pivots[remaining.bit_length() - 1]
            natural.append({"lambda": lam, "source_hex": hex(source),
                            "compressed_source_hex": hex(project(source)),
                            "tensor_back_substitution_zero": back_substitute(source),
                            "in_saved_full_kernel": not remaining})
        report["constant_lambda_candidate"] = natural

        selected, pivots = [], {}
        candidates = [int(item["source_hex"], 16) for item in natural] if all(
            item["tensor_back_substitution_zero"] and item["in_saved_full_kernel"]
            for item in natural) else kernel
        for source in candidates:
            coordinate = project(source)
            value = coordinate
            while value:
                lead = value.bit_length() - 1
                if lead not in pivots:
                    pivots[lead] = value
                    assert back_substitute(source)
                    selected.append({"source_hex": hex(source),
                                     "compressed_source_hex": hex(coordinate)})
                    break
                value ^= pivots[lead]
            if len(pivots) == 6:
                break
        report.update(compressed_kernel_rank_found=len(pivots),
                      compressed_kernel_basis=selected,
                      natural_constant_lambda_family_certified=(len(pivots) == 6 and candidates is not kernel),
                      status="complete compressed six-dimensional kernel" if len(pivots) == 6 else "partial projected kernel only",
                      compressed_source_dimension=315,
                      known_tensor_rank=309,
                      known_local_kernel_dimension=63 * (31 - 5))
    except TimeoutError as error:
        report.update(status="budget stop; no uncompleted projection claim", stop_reason=str(error))
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    report.update(cpu_seconds=round(process_time() - CPU_STARTED, 6),
                  elapsed_seconds=round(monotonic() - WALL_STARTED, 6),
                  peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    (DATA / "fourflat-multiplier-kernel-project.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "cpu_seconds", "elapsed_seconds", "peak_rss_bytes", "natural_constant_lambda_family_certified") if key in report}))


if __name__ == "__main__":
    main()
