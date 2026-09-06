"""One bounded natural-tensor membership check, prepared for scheduled execution.

The 2048-point map is already certified injective on J. This script builds only
the 1953 old first-derivative rows, never the old or new cubic-symbol matrix.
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
from independent_probe import dot, mul


DATA = Path(__file__).resolve().parent / "data"
COUNT = 2048
SEED = "binary-q-fano-fourflat-translation-tensor-v1"
LAMBDA = 1
CPU_LIMIT = 1.85
MEMORY_LIMIT = 100_000_000


class BudgetStop(Exception):
    pass


def bits(value):
    while value:
        bit = value & -value
        yield bit.bit_length() - 1
        value ^= bit


def guard():
    if process_time() - CPU_STARTED >= CPU_LIMIT:
        raise BudgetStop("1.85 CPU second guard")
    if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss >= MEMORY_LIMIT:
        raise BudgetStop("100 MB memory guard")


def tensor(character, value):
    return sum(value << (COUNT * axis) for axis in bits(character))


def verify_inputs(report):
    names = ("affine-obstruction-closure.json", "fourflat-obstruction.json",
             "fourflat-multiplier-kernel.json", "fourflat-multiplier-kernel-project.json")
    blobs = {name: (DATA / name).read_bytes() for name in names}
    report["input_sha256"] = {name: sha256(blob).hexdigest() for name, blob in blobs.items()}
    prior = json.loads(blobs["fourflat-multiplier-kernel.json"])
    projected = json.loads(blobs["fourflat-multiplier-kernel-project.json"])
    geometric = json.loads(blobs["fourflat-obstruction.json"])
    assert prior["old_quadratic_evaluation_rank"] == 1300
    assert prior["joint_quadratic_evaluation_rank"] == 1574
    assert prior["tensor_rank"] == 309 and prior["quotient_dimension"] == 274
    assert prior["evaluation_points"] == COUNT and prior["evaluation_seed"] == SEED
    assert projected["natural_constant_lambda_family_certified"]
    assert projected["compressed_kernel_rank_found"] == 6
    assert projected["input_sha256"]["fourflat-multiplier-kernel.json"] == report["input_sha256"]["fourflat-multiplier-kernel.json"]
    assert projected["input_sha256"]["fourflat-obstruction.json"] == report["input_sha256"]["fourflat-obstruction.json"]
    assert prior["prior_quadratic_certificate_sha256"] == report["input_sha256"]["fourflat-obstruction.json"]
    assert prior["linear_closure_sha256"] == report["input_sha256"]["affine-obstruction-closure.json"]
    current = {name: sha256((DATA.parent / name).read_bytes()).hexdigest()
               for name in prior["dependency_sha256"]}
    assert current == prior["dependency_sha256"]
    report["dependency_sha256"] = current
    return prior, geometric


def probe(report):
    prior, geometric = verify_inputs(report)
    guard()
    data = stable_geometry()
    old_labels = data[0]
    new_rows, new_labels = fourflat_rows(data)
    assert new_labels == geometric["fourflat_rows"]
    assert prior["fourflat_characters"] == [label["a"] for label in new_labels]
    _, character_values, old_quadratics = evaluate(data, COUNT, SEED)
    old_tensors = [tensor(a, value)
                   for (a, _, _, _), value in zip(old_labels, old_quadratics)]
    assert len(old_tensors) == 1953
    ones = (1 << COUNT) - 1
    new_values = {}

    def new_value(index):
        if index not in new_values:
            _, _, k, incident = new_rows[index]
            e1 = e2 = 0
            for source in incident:
                value = character_values[source]
                e2 ^= e1 & value
                e1 ^= value
            assert not e1 and k in (8, 10)
            new_values[index] = e2 ^ (ones if (k >> 1) & 1 else 0)
        return new_values[index]

    def natural_target(lam):
        indices = [index for index, (a, annihilator, _, _) in enumerate(new_rows)
                   if lam in annihilator and a != lam]
        assert len(indices) == 62
        value = 0
        for index in indices:
            value ^= tensor(new_rows[index][0], new_value(index))
        return value, indices

    target, target_indices = natural_target(LAMBDA)
    scalar_indices = [index for index in target_indices
                      if dot(new_rows[index][0], 1)]
    assert len(scalar_indices) == 31 and dot(LAMBDA, 1)
    scalar = 0
    for index in scalar_indices:
        scalar ^= new_value(index)
    assert target == tensor(LAMBDA, scalar)

    # The correct action on dot-encoded characters is inverse transpose.
    mu, inverse_mu = 6, 1
    for _ in range(8):
        inverse_mu = mul(inverse_mu, mu)
    assert mul(mu, inverse_mu) == 1

    def dual(a):
        result = sum(dot(a, mul(inverse_mu, 1 << i)) << i for i in range(6))
        assert all(dot(result, mul(mu, 1 << i)) == dot(a, 1 << i) for i in range(6))
        return result

    orbit = [LAMBDA]
    for _ in range(9):
        orbit.append(dual(orbit[-1]))
    assert orbit[-1] == LAMBDA and len(set(orbit[:-1])) == 9
    b, c = orbit[3], orbit[6]
    assert b ^ c == LAMBDA
    target_b, _ = natural_target(b)
    target_c, _ = natural_target(c)
    low_source = sum(1 << index for index, (a, d, _, _) in enumerate(old_labels)
                     if a not in (b, c, LAMBDA) and not dot(b, d) and not dot(c, d))
    assert low_source.bit_count() == 420
    low_value = 0
    for index in bits(low_source):
        low_value ^= old_tensors[index]
    assert low_value == target ^ target_b ^ target_c
    report.update(phase="target and explicit 420-source identity verified",
                  target_new_row_indices=target_indices,
                  scalar_target_new_row_indices=scalar_indices,
                  target_factorization_verified=True,
                  c9_dual_lambda_orbit=orbit[:-1],
                  low_component_old_source_hex=hex(low_source),
                  low_component_old_source_count=420,
                  low_component_identity_verified=True)
    guard()

    pivots = {}
    for index, row in enumerate(old_tensors):
        value, source = row, 1 << index
        while value:
            lead = value.bit_length() - 1
            if lead not in pivots:
                pivots[lead] = value, source
                break
            other, tag = pivots[lead]
            value ^= other
            source ^= tag
        if index % 128 == 0:
            guard()
    report.update(phase="old derivative elimination completed",
                  old_derivative_rank=len(pivots),
                  old_derivative_rows=1953,
                  evaluation_tensor_columns=6 * COUNT)
    remainder, source = target, 0
    while remainder:
        lead = remainder.bit_length() - 1
        if lead not in pivots:
            break
        other, tag = pivots[lead]
        remainder ^= other
        source ^= tag
    if not remainder:
        reconstructed = 0
        for index in bits(source):
            reconstructed ^= old_tensors[index]
        assert reconstructed == target
        outcome = dict(status="member with exact old-source certificate",
                       target_in_old_derivative_space=True,
                       old_source_coefficients_hex=hex(source),
                       old_source_support=[{"row": index, "a": old_labels[index][0],
                                            "d": old_labels[index][1]} for index in bits(source)],
                       derived_relative_derivative_rank=309)
    else:
        equations = {lead: (row, 0) for lead, (row, _) in pivots.items()}
        equations[remainder.bit_length() - 1] = remainder, 1
        dual_vector = 0
        for lead, (row, rhs) in sorted(equations.items()):
            if ((row & dual_vector).bit_count() & 1) != rhs:
                dual_vector ^= 1 << lead
        assert all(not ((row & dual_vector).bit_count() & 1) for row in old_tensors)
        assert (target & dual_vector).bit_count() & 1
        outcome = dict(status="nonmember with exact evaluation-separation certificate",
                       target_in_old_derivative_space=False,
                       separation_functional_hex=hex(dual_vector),
                       separation_functional_rule="bit 2048*i+j reads component i at certified evaluation point j",
                       separation_support_size=dual_vector.bit_count(),
                       separation_old_values_all_zero=True,
                       separation_target_value=1,
                       derived_relative_derivative_rank=315)
    guard()
    report.update(**outcome, old_derivative_matrix_sha256=sha256(b"".join(
        row.to_bytes(6 * COUNT // 8, "little") for row in old_tensors)).hexdigest(),
        natural_target_sha256=sha256(target.to_bytes(6 * COUNT // 8, "little")).hexdigest(),
        new_quadratic_rows_evaluated=len(new_values),
        phase="certificate verified")


def main():
    report = {
        "status": "in progress",
        "scope": "Original SEEDS[0] C9 section and X510 only. Exact first-derivative membership; no cubic-kernel, degree-fall, SAT, or q-Fano existence claim.",
        "lambda": LAMBDA,
        "evaluation_points": COUNT,
        "evaluation_seed": SEED,
        "evaluation_rule": "Same frozen affine_multiplier.evaluate map certified injective on J by fourflat-multiplier-kernel.json",
        "cpu_guard_seconds": CPU_LIMIT,
        "memory_guard_bytes": MEMORY_LIMIT,
        "timing_rule": "Process CPU and wall clock begin before major module imports and stop before final JSON serialization.",
        "frozen_source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
    }

    def stop(*_):
        raise BudgetStop("CPU or wall signal")

    signal.signal(signal.SIGPROF, stop)
    signal.signal(signal.SIGALRM, stop)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, CPU_LIMIT - (process_time() - CPU_STARTED)))
    signal.setitimer(signal.ITIMER_REAL, 5)
    try:
        probe(report)
    except BudgetStop as error:
        for key in ("target_in_old_derivative_space", "derived_relative_derivative_rank",
                    "old_source_coefficients_hex", "old_source_support",
                    "separation_functional_hex", "separation_functional_rule",
                    "separation_support_size", "separation_old_values_all_zero",
                    "separation_target_value"):
            report.pop(key, None)
        report.update(status="budget stop; completed stages only", stop_reason=str(error))
    except AssertionError:
        report.update(status="validation failed; no mathematical conclusion")
        raise
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.setitimer(signal.ITIMER_REAL, 0)
        report.update(cpu_seconds=round(process_time() - CPU_STARTED, 6),
                      elapsed_seconds=round(monotonic() - WALL_STARTED, 6),
                      peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        (DATA / "fourflat-multiplier-membership.json").write_text(
            json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps({key: report[key] for key in (
            "status", "cpu_seconds", "elapsed_seconds", "peak_rss_bytes",
            "old_derivative_rank", "derived_relative_derivative_rank") if key in report}))


if __name__ == "__main__":
    main()
