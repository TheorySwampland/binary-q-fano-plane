"""Independent direct verification of the saved positive derivative certificate.

Quadratics are recomputed by explicit pair sums. No elimination is performed;
old matrix rows are streamed through a hash, not stored as a matrix.
"""

from time import process_time, monotonic

CPU_STARTED, WALL_STARTED = process_time(), monotonic()

from hashlib import sha256, shake_256
from itertools import combinations
import json
from pathlib import Path
import resource
import signal

from affine_multiplier import stable_geometry
from fourflat_obstruction import fourflat_rows
from independent_probe import dot, mul


DATA = Path(__file__).resolve().parent / "data"
COUNT, WIDTH = 2048, 256


def bits(value):
    while value:
        bit = value & -value
        yield bit.bit_length() - 1
        value ^= bit


def xor_values(values):
    answer = 0
    for value in values:
        answer ^= value
    return answer


def encode(components):
    return b"".join(value.to_bytes(WIDTH, "little") for value in components)


def combine(indices, characters, values):
    result = [0] * 6
    for index in indices:
        for axis in bits(characters[index]):
            result[axis] ^= values[index]
    return result


def check(report):
    result_path = DATA / "fourflat-multiplier-membership.json"
    blob = result_path.read_bytes()
    saved = json.loads(blob)
    assert saved["status"] == "member with exact old-source certificate"
    assert saved["phase"] == "certificate verified" and saved["target_in_old_derivative_space"]
    assert saved["derived_relative_derivative_rank"] == 309 and saved["lambda"] == 1
    assert saved["evaluation_points"] == COUNT and saved["evaluation_tensor_columns"] == 6 * COUNT
    assert saved["frozen_source_sha256"] == sha256((DATA.parent / "fourflat_multiplier_membership.py").read_bytes()).hexdigest()
    for name, digest in saved["input_sha256"].items():
        assert digest == sha256((DATA / name).read_bytes()).hexdigest()
    for name, digest in saved["dependency_sha256"].items():
        assert digest == sha256((DATA.parent / name).read_bytes()).hexdigest()
    prior = json.loads((DATA / "fourflat-multiplier-kernel.json").read_text())
    project = json.loads((DATA / "fourflat-multiplier-kernel-project.json").read_text())
    geometric = json.loads((DATA / "fourflat-obstruction.json").read_text())
    assert prior["old_quadratic_evaluation_rank"] == 1300 and prior["joint_quadratic_evaluation_rank"] == 1574
    assert prior["evaluation_points"] == COUNT and prior["evaluation_seed"] == saved["evaluation_seed"]
    assert prior["dependency_sha256"] == saved["dependency_sha256"]
    assert prior["prior_quadratic_certificate_sha256"] == saved["input_sha256"]["fourflat-obstruction.json"]
    assert prior["linear_closure_sha256"] == saved["input_sha256"]["affine-obstruction-closure.json"]
    assert project["natural_constant_lambda_family_certified"]
    for name, digest in project["input_sha256"].items():
        assert digest == saved["input_sha256"][name]

    rows, parity_rows, pivots, free, forms = data = stable_geometry()
    extra, labels = fourflat_rows(data)
    assert labels == geometric["fourflat_rows"]
    assert [row[0] for row in extra] == prior["fourflat_characters"]
    ones = (1 << COUNT) - 1
    prefix = (1 << (len(free) + 1)) - 1
    variables = [0] * 1344
    for i, original in enumerate(free):
        raw = int.from_bytes(shake_256(saved["evaluation_seed"].encode() + i.to_bytes(4, "little")).digest(WIDTH), "little")
        variables[original] = (raw & ~prefix) | (1 << (i + 1))
    for lead, (row, rhs) in sorted(pivots.items()):
        variables[lead] = (ones if rhs else 0) ^ xor_values(
            variables[index] for index in bits(row ^ (1 << lead)))
    for row, rhs in parity_rows:
        assert xor_values(variables[index] for index in bits(row)) == (ones if rhs else 0)
    values = [xor_values(variables[index] for index in bits(form)) for form in forms]

    def quadratic(row):
        _, _, k, incident = row
        assert xor_values(values[index] for index in incident) == (ones if k & 1 else 0)
        return (ones if (k >> 1) & 1 else 0) ^ xor_values(
            values[i] & values[j] for i, j in combinations(incident, 2))

    old = [quadratic(row) for row in rows]
    old_characters = [row[0] for row in rows]
    digest = sha256()
    for a, value in zip(old_characters, old):
        digest.update(encode([value if (a >> axis) & 1 else 0 for axis in range(6)]))
    assert digest.hexdigest() == saved["old_derivative_matrix_sha256"]
    new = {}

    def target(lam):
        indices = [i for i, (a, annihilator, _, _) in enumerate(extra)
                   if lam in annihilator and a != lam]
        assert len(indices) == 62
        for index in indices:
            if index not in new:
                new[index] = quadratic(extra[index])
        return combine(indices, [row[0] for row in extra], new), indices

    value, target_indices = target(1)
    assert target_indices == saved["target_new_row_indices"]
    assert sha256(encode(value)).hexdigest() == saved["natural_target_sha256"]
    source = int(saved["old_source_coefficients_hex"], 16)
    support = list(bits(source))
    assert source == 0x7FFF and support == list(range(15))
    assert saved["old_source_support"] == [
        {"row": i, "a": rows[i][0], "d": rows[i][1]} for i in support]
    assert [rows[i][1] for i in support] == list(range(2, 32, 2))
    assert all(rows[i][0] == 1 for i in support)
    assert combine(support, old_characters, old) == value
    scalar_indices = [i for i in target_indices if dot(extra[i][0], 1)]
    assert len(scalar_indices) == 31 and scalar_indices == saved["scalar_target_new_row_indices"]
    scalar = xor_values(new[i] for i in scalar_indices)
    assert value == [scalar, 0, 0, 0, 0, 0]
    assert scalar == xor_values(old[i] for i, row in enumerate(rows) if row[0] == 1)

    inverse = 1
    for _ in range(8):
        inverse = mul(inverse, 6)
    assert mul(inverse, 6) == 1

    def dual(a):
        return sum(dot(a, mul(inverse, 1 << i)) << i for i in range(6))

    orbit = [1]
    for _ in range(8):
        orbit.append(dual(orbit[-1]))
    assert dual(orbit[-1]) == 1 and orbit == saved["c9_dual_lambda_orbit"]
    b, c = orbit[3], orbit[6]
    assert b ^ c == 1
    tb, _ = target(b)
    tc, _ = target(c)
    low_indices = [i for i, (a, d, _, _) in enumerate(rows)
                   if a not in (1, b, c) and not dot(b, d) and not dot(c, d)]
    assert len(low_indices) == 420
    assert sum(1 << i for i in low_indices) == int(saved["low_component_old_source_hex"], 16)
    assert combine(low_indices, old_characters, old) == [x ^ y ^ z for x, y, z in zip(value, tb, tc)]
    assert len(new) == saved["new_quadratic_rows_evaluated"]
    report.update(status="independent direct certificate verification passed",
                  member_record_sha256=sha256(blob).hexdigest(),
                  input_and_frozen_source_bindings_verified=True,
                  old_matrix_sha256=digest.hexdigest(),
                  old_matrix_hash_verified=True,
                  natural_target_hash_verified=True,
                  positive_old_source_hex=hex(source),
                  positive_source_terms=15,
                  positive_source_back_substitution_verified=True,
                  scalar_factorization_verified=True,
                  scalar_equals_all_point_Q_sum_verified=True,
                  low_component_420_source_verified=True,
                  no_elimination_performed=True,
                  prior_rank_1581_not_independently_recomputed=True)


def main():
    report = {"status": "in progress", "scope": "Saved positive certificate and all source/matrix bindings only; no elimination or new cubic matrix.",
              "verification_source_sha256": sha256(Path(__file__).read_bytes()).hexdigest()}

    def stop(*_):
        raise TimeoutError("verification CPU/wall guard")

    signal.signal(signal.SIGPROF, stop)
    signal.signal(signal.SIGALRM, stop)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, 0.90 - (process_time() - CPU_STARTED)))
    signal.setitimer(signal.ITIMER_REAL, 4)
    try:
        check(report)
        if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss >= 100_000_000:
            raise TimeoutError("100 MB verification memory guard")
    except TimeoutError as error:
        report.update(status="budget stop; no complete verification claim", stop_reason=str(error))
    except AssertionError:
        report["status"] = "verification failed"
        raise
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.setitimer(signal.ITIMER_REAL, 0)
        report.update(cpu_seconds=round(process_time() - CPU_STARTED, 6),
                      elapsed_seconds=round(monotonic() - WALL_STARTED, 6),
                      peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        (DATA / "fourflat-multiplier-membership.verification.json").write_text(
            json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps({key: report[key] for key in (
            "status", "cpu_seconds", "elapsed_seconds", "peak_rss_bytes")}))


if __name__ == "__main__":
    main()
