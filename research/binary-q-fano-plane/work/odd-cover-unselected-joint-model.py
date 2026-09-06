"""PREPARE ONLY: complete fixed-21 model; Root alone may invoke --generate.

Standard library only. No solver, research import, symmetry quotient, old
fourteen-line prototype, or projection quota. A generated model still requires
an independent original-geometry and literal-by-literal CNF review.
"""

from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import resource
import signal
import sys
from time import monotonic, process_time


WORK = Path(__file__).resolve().parent
SOURCE = Path(__file__).resolve()
PREFIX = "odd-cover-unselected-joint-model"
CONFIG = WORK / (PREFIX + ".config.json")
SCOPE = "all_completions_of_fixed_21_eta_zero"
INPUTS = {
    "data/odd-cover-unselected-35.json": "7d8663220d9e33afb3d8c7ddc6ba891cfd93d58c835059267d8551086cd51d5e",
    "data/odd-cover-unselected-lift.json": "3bfc4c4d30508c57fde481f7536d575fa485418e625987aa8ecb79d71768635c",
    "odd-cover-unselected-local-count.md": "fe64b351d63069824c81c6a1d9a446b43b9fac351d90fe13dc694979c1ddbb8a",
    "odd-cover-unselected-local-pair.md": "75f9c38bed18b8e5e82fbef62215ed3616b9fc9ccfe1cf632c7e8303bd2fe27c",
}
OUTPUTS = {
    "claim": "data/" + PREFIX + ".started.json",
    "cnf": "data/" + PREFIX + ".cnf",
    "geometry": "data/" + PREFIX + ".geometry.json",
    "result": "data/" + PREFIX + ".json",
    "root_execution": "data/" + PREFIX + ".execution.json",
}
LIMITS = {
    "cpu_seconds": 5.0, "early_cpu_seconds": 4.1,
    "rss_bytes": 300_000_000, "early_rss_bytes": 260_000_000,
    "cnf_bytes": 20_000_000, "clause_count": 1_155_266,
    "literal_count": 2_383_136,
}
COUNTS = {
    "raw_point": 3920, "raw_zero": 7680, "point": 1246, "zero": 7680,
    "variables": 8926, "rows": 2534, "rank1_rows": 294, "rank2_rows": 2240,
    "incidences": 62482, "rejected": 2674,
}
POLICY = {
    "maximum_attempts": 1, "projection_quota": False,
    "symmetry_restriction": False, "old_prototype_restriction": False,
    "solver_calls": 0, "native_calls": 0,
}
SINGER = (3, 4, 1, 16, 32, 24, 64)
POINTS = (4, 1, 3, 7, 6, 5, 2)
FANO = ((1, 2, 3), (1, 4, 5), (2, 4, 6), (3, 4, 7),
        (1, 6, 7), (2, 5, 7), (3, 5, 6))
PALETTE = {u: set(range(4)) for u in (1, 3, 5, 7, 8, 12, 13, 14, 15)}
PALETTE.update({2: {1, 3}, 4: {2, 3}, 6: {1, 2}})
PROJECTION_COUNTS = {
    (1, 2, 3): 8, (1, 4, 5): 8, (1, 6, 7): 8,
    (1, 12, 13): 16, (1, 14, 15): 16, (2, 4, 6): 2,
    (2, 5, 7): 8, (2, 12, 14): 8, (2, 13, 15): 8,
    (3, 4, 7): 8, (3, 5, 6): 8, (3, 12, 15): 16,
    (3, 13, 14): 16, (4, 8, 12): 8, (5, 8, 13): 16,
    (6, 8, 14): 8, (7, 8, 15): 16,
}


class BudgetStop(Exception):
    pass


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    result = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            result.update(block)
    return result.hexdigest()


def peak_rss():
    return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
               * (1 if sys.platform == "darwin" else 1024))


def guard():
    if process_time() >= LIMITS["early_cpu_seconds"]:
        raise BudgetStop("Absolute total-process CPU guard reached")
    if peak_rss() >= LIMITS["early_rss_bytes"]:
        raise BudgetStop("Peak RSS guard reached")


def save_new(path, document):
    # Compact JSON is serialized once, never pretty-printed or deep-copied.
    payload = (json.dumps(document, sort_keys=True, separators=(",", ":"),
                          allow_nan=False) + "\n").encode("utf-8")
    with path.open("xb") as stream:
        stream.write(payload)
    return digest(path)


def verify_inputs():
    for relative, expected in INPUTS.items():
        require(digest(WORK / relative) == expected, "Frozen input hash: " + relative)


def linear(images, value):
    answer = 0
    for index, image in enumerate(images):
        if value & (1 << index):
            answer ^= image
    return answer


def span(basis):
    result = [0]
    for vector in basis:
        result += [point ^ vector for point in result]
    return result


def canonical_points(basis):
    points = span(basis)
    require(len(points) == 8 and len(set(points)) == 8, "Independent 3D basis")
    require(all(0 <= point < 128 for point in points), "Ambient point range")
    return tuple(sorted(points[1:]))


def block_geometry(basis, line_lookup):
    coordinates = span(basis)
    require(len(coordinates) == 8 and len(set(coordinates)) == 8, "3D candidate basis")
    points = tuple(sorted(coordinates[1:]))
    require(all(0 < point < 128 for point in points), "Nonzero ambient points")
    lines = sorted(line_lookup[tuple(sorted(coordinates[i] for i in indices))]
                   for indices in FANO)
    require(len(set(lines)) == 7, "Seven distinct actual lines")
    return points, lines


def normal_basis(normal):
    basis, current = [], {0}
    for point in range(1, 16):
        if (normal & point).bit_count() % 2 == 0 and point not in current:
            basis.append(point)
            current |= {value ^ point for value in current}
    require(len(basis) == 3 and len(current) == 8, "Hyperplane kernel basis")
    return basis


def build_geometry(bindings):
    triples = sorted({tuple(sorted((a, b, a ^ b)))
                      for a, b in combinations(range(1, 128), 2)})
    require(len(triples) == 2667, "Complete ambient line catalog")
    lookup = {triple: index for index, triple in enumerate(triples, 1)}
    ambient = [{"ambient_line_id": index, "points": list(triple)}
               for index, triple in enumerate(triples, 1)]
    b_lines = [index for index, triple in enumerate(triples, 1) if triple[-1] < 8]
    require(len(b_lines) == 7, "Seven B lines")
    fixed, fixed_points, owner, multiplicity = [], set(), {}, Counter()
    frozen = json.loads((WORK / "data/odd-cover-unselected-35.json").read_text())
    require(frozen["B_basis"] == [1, 2, 4] and frozen["P0"] == 4, "Frozen coordinates")
    require(len(frozen["blocks"]) == 35, "Frozen certificate block count")
    for a in range(1, 8):
        kernel = [b for b in range(1, 8) if (a & b).bit_count() % 2 == 0]
        beta = next(b for b in range(1, 8) if (a & b).bit_count() % 2)
        vectors = (8 * (8 ^ a), 8 * (8 ^ a) ^ beta, 8 * linear((2, 4, 3), a))
        for slot, vector in enumerate(vectors):
            basis = kernel[:2] + [vector]
            points, lines = block_geometry(basis, lookup)
            index = len(fixed) + 1
            old = frozen["blocks"][index - 1]
            kind = "double_neighbor" if slot < 2 else "single_neighbor_eta_zero"
            require(canonical_points(old["basis"]) == points, "Frozen fixed block geometry")
            require(old["kind"] == kind and old["label_a"] == a, "Frozen block metadata")
            require(old.get("epsilon") == (slot if slot < 2 else None), "Frozen epsilon")
            fixed.append({"fixed_block_id": index, "label_a": a, "kind": kind,
                          "epsilon": slot if slot < 2 else None, "basis": basis,
                          "ambient_line_ids": lines})
            fixed_points.add(points)
            for line_id in lines:
                if line_id in b_lines:
                    multiplicity[line_id] += 1
                else:
                    require(line_id not in owner, "Fixed external lines disjoint")
                    owner[line_id] = index
    require(len(fixed_points) == 21 and len(owner) == 126, "Fixed skeleton size")
    require(dict(multiplicity) == {line_id: 3 for line_id in b_lines}, "B multiplicities")
    require({tuple(sorted(linear(SINGER, x) for x in points)) for points in fixed_points}
            == fixed_points, "Singer preserves fixed skeleton")
    rows, line_to_row = [], {}
    for ambient_id, triple in enumerate(triples, 1):
        if ambient_id in b_lines or ambient_id in owner:
            continue
        intersection = [point for point in triple if point < 8]
        rank = 1 if intersection else 2
        require(len(intersection) <= 1, "Residual line B intersection")
        require(len({point >> 3 for point in triple} - {0}) == (1 if rank == 1 else 3),
                "Residual projection rank")
        row_id = len(rows) + 1
        line_to_row[ambient_id] = row_id
        rows.append({"row_id": row_id, "ambient_line_id": ambient_id,
                     "points": list(triple), "projection_rank": rank,
                     "B_intersection_point": intersection[0] if intersection else None,
                     "variables": []})
    expected_remaining = sorted(4 * u + q for u, colors in PALETTE.items() for q in colors)
    actual_remaining = []
    for row in rows:
        if row["B_intersection_point"] == 4:
            point = next(point for point in row["points"] if point >= 8)
            actual_remaining.append(4 * (point >> 3) + (point & 3))
    frozen_lift = json.loads((WORK / "data/odd-cover-unselected-lift.json").read_text())
    require(sorted(actual_remaining) == expected_remaining == frozen_lift["remaining_points"],
            "All 42 P0 quotient points; no prototype restriction")
    projections = sorted({tuple(sorted((a, b, a ^ b)))
                          for a, b in combinations(range(1, 16), 2)})
    require(len(projections) == 35, "All point-kernel projections")
    powers = [list(range(128))]
    for _ in range(7):
        powers.append([linear(SINGER, point) for point in powers[-1]])
    require(powers[7] == powers[0], "Singer order seven")
    require(tuple(power[4] for power in powers[:7]) == POINTS, "All seven B points")
    raw, seen, variables, variable_points = [], set(), 0, []

    def add_candidate(kind, basis, point, parameter):
        nonlocal variables
        points, line_ids = block_geometry(basis, lookup)
        require(points not in seen, "Distinct raw graph candidate")
        seen.add(points)
        require([x for x in points if x < 8] == ([] if point is None else [point]),
                "Exact candidate B intersection")
        conflicts = [line_id for line_id in line_ids if line_id in owner]
        rejection, row_ids, variable = None, None, None
        if conflicts:
            first = conflicts[0]
            rejection = {"ambient_line_id": first, "fixed_block_id": owner[first]}
        else:
            variables += 1
            variable = variables
            row_ids = sorted(line_to_row[line_id] for line_id in line_ids)
            require(len(set(row_ids)) == 7, "Seven original residual incidences")
            ranks = Counter(rows[row_id - 1]["projection_rank"] for row_id in row_ids)
            require(ranks == ({2: 7} if point is None else {1: 3, 2: 4}),
                    "Candidate projection-rank incidence split")
            for row_id in row_ids:
                rows[row_id - 1]["variables"].append(variable)
            variable_points.append(point)
        raw.append({"raw_id": len(raw) + 1, "kind": kind, "B_intersection_point": point,
                    "basis": basis, "ambient_line_ids": line_ids, "variable": variable,
                    "row_ids": row_ids, "rejection": rejection, "parameter": parameter})
        if len(raw) % 32 == 0:
            guard()
        return variable is not None

    for group, transform in enumerate(powers[:7]):
        accepted = Counter()
        for projection_index, triple in enumerate(projections, 1):
            u, v = triple[:2]
            for code in range(16):
                q0, q1 = code & 3, code >> 2
                basis = [transform[x] for x in (4, 8 * u + q0, 8 * v + q1)]
                legal = add_candidate("point_kernel", basis, POINTS[group],
                                      {"group_index": group, "projection_index": projection_index,
                                       "map_code": code})
                palette_legal = (q0 in PALETTE.get(u, ()) and q1 in PALETTE.get(v, ())
                                 and (q0 ^ q1) in PALETTE.get(u ^ v, ()))
                require(legal == palette_legal, "Actual-line filter equals complete palette criterion")
                if legal:
                    accepted[triple] += 1
        require(dict(accepted) == PROJECTION_COUNTS and sum(accepted.values()) == 178,
                "Complete 17-projection table in each point group")
    require(len(raw) == 3920 and variables == 1246, "Complete point-kernel catalog")
    zero_bases = []
    for normal in range(1, 16):
        basis_u = normal_basis(normal)
        zero_bases.append({"normal": normal, "basis": basis_u})
        for code in range(512):
            basis = [8 * u + ((code >> (3 * i)) & 7) for i, u in enumerate(basis_u)]
            require(add_candidate("zero_kernel", basis, None, {"normal": normal, "map_code": code}),
                    "Every zero-kernel graph is fixed-neighbor compatible")
    require(len(raw) == len(seen) == 11600 and variables == 8926, "Complete raw and accepted catalog")
    require(len(rows) == 2534, "All residual original rows")
    require(Counter(row["projection_rank"] for row in rows) == {1: 294, 2: 2240},
            "Original row rank count")
    for row in rows:
        support = row["variables"]
        require(support == sorted(set(support)) and support, "Nonempty sorted exact-cover row")
        if row["projection_rank"] == 1:
            require(len(support) <= 28 and all(variable_points[v - 1] == row["B_intersection_point"]
                                             for v in support), "Rank-one row degree and point group")
        else:
            local_points = [variable_points[v - 1] for v in support if v <= 1246]
            require(sum(v > 1246 for v in support) == 24 and len(local_points) <= 7
                    and len(set(local_points)) == len(local_points), "24 zero owners and at most seven point owners")
    require(sum(len(row["variables"]) for row in rows) == 62482, "Complete incidence total")
    require(sum(record["variable"] is None for record in raw) == 2674, "Rejected raw count")
    guard()
    return {
        "schema_version": 1, "scope": SCOPE, "bindings": bindings,
        "coordinates": {"B_basis": [1, 2, 4], "P0": 4, "singer_basis_images": list(SINGER)},
        "ambient_lines": ambient, "fixed_blocks": fixed, "B_line_ids": b_lines,
        "occupied_external_lines": [{"ambient_line_id": line_id, "fixed_block_id": owner[line_id]}
                                    for line_id in sorted(owner)],
        "residual_rows": rows, "raw_candidates": raw,
        "candidate_order": {"point_projection_triples": [list(t) for t in projections],
                            "point_group_points": list(POINTS), "zero_projection_basis_by_normal": zero_bases},
        "counts": COUNTS, "policy": POLICY,
    }


def cnf_size(rows):
    clauses = sum(1 + len(row["variables"]) * (len(row["variables"]) - 1) // 2 for row in rows)
    literals = sum(len(row["variables"]) ** 2 for row in rows)
    require(clauses <= LIMITS["clause_count"] and literals <= LIMITS["literal_count"], "CNF size proof bound")
    return clauses, literals


def write_cnf(path, rows, clauses):
    total_bytes, emitted, literals, chunk = 0, 0, 0, []
    checksum = sha256()
    with path.open("xb") as stream:
        def flush():
            nonlocal total_bytes
            payload = "".join(chunk).encode("ascii")
            total_bytes += len(payload)
            require(total_bytes <= LIMITS["cnf_bytes"], "CNF byte cap")
            stream.write(payload)
            checksum.update(payload)
            chunk.clear()
            guard()

        chunk.append("p cnf 8926 " + str(clauses) + "\n")
        for row in rows:
            support = row["variables"]
            chunk.append(" ".join(map(str, support)) + " 0\n")
            emitted += 1
            literals += len(support)
            for left, right in combinations(support, 2):
                chunk.append("-" + str(left) + " -" + str(right) + " 0\n")
                emitted += 1
                literals += 2
                if len(chunk) >= 4096:
                    flush()
        if chunk:
            flush()
    require(emitted == clauses, "Written clause count")
    return {"sha256": checksum.hexdigest(), "bytes": total_bytes, "variables": 8926,
            "clauses": clauses, "literals": literals, "auxiliary_variables": 0,
            "encoding": "row_order_alo_then_lex_pairwise_amo", "strict_readback": False}


def readback_cnf(path, rows, info):
    checksum, count, literals, total_bytes = sha256(), 0, 0, 0
    with path.open("rb") as stream:
        header = stream.readline()
        require(header == ("p cnf 8926 " + str(info["clauses"]) + "\n").encode("ascii"), "Exact DIMACS header")
        checksum.update(header)
        total_bytes += len(header)

        def check_clause(expected):
            nonlocal count, literals, total_bytes
            line = stream.readline()
            require(bool(line), "CNF premature EOF")
            tokens = line.split()
            decoded = tuple(map(int, tokens))
            require(decoded == expected + (0,), "Every original-row literal and terminal zero")
            require(line == (" ".join(map(str, decoded)) + "\n").encode("ascii"), "Canonical single-clause bytes")
            checksum.update(line)
            total_bytes += len(line)
            count += 1
            literals += len(expected)
            if count % 4096 == 0:
                guard()

        # A separate nested-index traversal reconstructs the expected clauses
        # from actual original rows; it does not reuse emitted clause strings.
        for row in rows:
            support = row["variables"]
            check_clause(tuple(support))
            for i in range(len(support)):
                for j in range(i + 1, len(support)):
                    check_clause((-support[i], -support[j]))
        require(stream.read(1) == b"", "CNF exact EOF")
    require((count, literals, total_bytes, checksum.hexdigest())
            == (info["clauses"], info["literals"], info["bytes"], info["sha256"]),
            "Strict CNF readback totals and digest")
    info["strict_readback"] = True
    guard()


def main():
    require(sys.argv[1:] == ["--generate"], "Root's unique generation requires exactly --generate")
    paths = {name: WORK / relative for name, relative in OUTPUTS.items()}
    require(not any(path.exists() or path.is_symlink() for path in paths.values()),
            "Preserve every reserved output and the unique generation attempt")
    wall_start = monotonic()
    source_hash, config_hash = digest(SOURCE), digest(CONFIG)
    config = json.loads(CONFIG.read_text())
    expected_config = {"schema_version": 1, "prepared": True, "scope": SCOPE,
                       "generator": SOURCE.name, "generator_sha256": source_hash,
                       "inputs": INPUTS, "outputs": OUTPUTS, "limits": LIMITS,
                       "counts": COUNTS, "policy": POLICY}
    require(config == expected_config, "Exact reviewed configuration and source binding")
    verify_inputs()
    bindings = {"source_sha256": source_hash, "config_sha256": config_hash, "inputs": INPUTS}
    claim = {"schema_version": 1, "scope": SCOPE, "status": "STARTED_NOT_ACCEPTED",
             "created_utc": datetime.now(timezone.utc).isoformat(), "bindings": dict(bindings),
             "outputs": OUTPUTS, "limits": LIMITS, "policy": POLICY}
    claim_hash = save_new(paths["claim"], claim)
    bindings["claim_sha256"] = claim_hash
    report = {"schema_version": 1, "scope": SCOPE, "bindings": bindings, "outputs": OUTPUTS,
              "limits": LIMITS, "policy": POLICY, "complete": False, "phase": "startup",
              "status": "INCOMPLETE", "independent_geometry_review_required": True,
              "sat_status": None, "global_nonexistence_claimed": False}

    def stop(*_):
        raise BudgetStop("Absolute CPU signal guard reached")

    resource.setrlimit(resource.RLIMIT_CPU, (5, 5))
    signal.signal(signal.SIGPROF, stop)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, LIMITS["early_cpu_seconds"] - process_time()))
    try:
        guard()
        report["phase"] = "original_geometry"
        geometry = build_geometry(bindings)
        report["phase"] = "stream_cnf_write"
        clauses, literals = cnf_size(geometry["residual_rows"])
        cnf = write_cnf(paths["cnf"], geometry["residual_rows"], clauses)
        require(cnf["literals"] == literals, "Written literal count")
        report["phase"] = "strict_original_row_cnf_readback"
        readback_cnf(paths["cnf"], geometry["residual_rows"], cnf)
        geometry["cnf"] = cnf
        report["phase"] = "geometry_write_and_hash"
        geometry_hash = save_new(paths["geometry"], geometry)
        report.update(geometry_sha256=geometry_hash, cnf=cnf, counts=COUNTS)
        del geometry
        guard()
        report["phase"] = "final_binding_check"
        verify_inputs()
        require(digest(SOURCE) == source_hash and digest(CONFIG) == config_hash,
                "Source and configuration unchanged")
        require(digest(paths["claim"]) == claim_hash, "Unique claim unchanged")
        require(digest(paths["cnf"]) == cnf["sha256"] and digest(paths["geometry"]) == geometry_hash,
                "Actual generated files unchanged after readback")
        guard()
        report.update(complete=True, phase="complete", status="MODEL_GENERATED_REQUIRES_INDEPENDENT_REVIEW",
                      input_binding_unchanged_at_end=True)
    except BudgetStop as error:
        report.update(complete=False, status="INCOMPLETE_BUDGET_STOP", stop_reason=str(error))
    except Exception as error:
        report.update(complete=False, status="INCOMPLETE_EXCEPTION", exception=repr(error))
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    # The early guard leaves 0.9 CPU seconds for this small report and footer.
    # Partial files are retained and never accepted merely because they exist.
    report.update(total_process_cpu_seconds_before_report_write=process_time(),
                  peak_rss_bytes_before_report_write=peak_rss(),
                  wall_seconds_before_report_write=monotonic() - wall_start)
    result_hash = save_new(paths["result"], report)
    cpu_after, rss_after = process_time(), peak_rss()
    within_budget = cpu_after < LIMITS["cpu_seconds"] and rss_after < LIMITS["rss_bytes"]
    exit_code = 0 if report["complete"] and within_budget else 1
    footer = {
        "complete": report["complete"], "report_complete": report["complete"],
        "status": report["status"], "phase": report["phase"], "within_budget": within_budget,
        "exit_code": exit_code, "source_sha256": source_hash, "config_sha256": config_hash,
        "claim_sha256": claim_hash, "result_sha256": result_hash,
        "geometry_sha256": report.get("geometry_sha256"), "cnf_sha256": report.get("cnf", {}).get("sha256"),
        "counts": report.get("counts"), "strict_cnf_readback": report.get("cnf", {}).get("strict_readback", False),
        "total_process_cpu_seconds_after_report_write_and_hash": cpu_after,
        "peak_rss_bytes_after_report_write_and_hash": rss_after,
        "measurement_scope": "Absolute process CPU includes imports, all geometry, CNF write and strict readback, final input/source/output hashes, report write and hash; excludes this footer serialization and printing. Root records the actual exit, tool-observed wall time, and these after-report CPU/RSS samples. No external terminal CPU/RSS measurement is claimed; the 5-second hard CPU limit remains active through termination.",
    }
    print(json.dumps(footer, sort_keys=True, allow_nan=False), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
