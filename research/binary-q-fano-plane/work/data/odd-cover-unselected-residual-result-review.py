"""One independent certificate audit; no candidate-family enumeration or solve."""

from collections import Counter, defaultdict
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import resource
import signal
import sys
from time import process_time


DATA = Path(__file__).resolve().parent
WORK = DATA.parent
PREFIX = DATA / "odd-cover-unselected-residual-result-review"
OUTPUT = PREFIX.with_suffix(".json")
CLAIM = PREFIX.with_suffix(".started.json")
PINS = {
    WORK / "odd-cover-unselected-residual.py": "e0df337725dde89ef268a6b46f4027899edf04f968d04ecea5382326172d1bcb",
    DATA / "odd-cover-unselected-residual.json": "f01e3737ee09f7d8251385f155f075254556dbe323a911cdbbbd236b18f414e2",
    WORK / "odd-cover-unselected-coupling.py": "b8b4f6e976dc9b2b4ada59e5e6e506fea4de21248ab4c140a7e68b79d880ae08",
    DATA / "odd-cover-unselected-coupling.json": "22a64922616f307a795deaaacc5ee140eab8752f6d5c9c09e0a5cfc57e6afe4c",
}


def require(condition, description):
    if not condition:
        raise ValueError(description)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def rss():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)


def points(basis):
    require(len(basis) == 3 and all(type(v) is int and 0 < v < 128 for v in basis), "basis format")
    a, b, c = basis
    result = (a, b, c, a ^ b, a ^ c, b ^ c, a ^ b ^ c)
    require(len(set(result)) == 7 and 0 not in result, "basis rank")
    return frozenset(result)


def original_lines(block):
    result = {tuple(sorted((a, b, a ^ b))) for a in block for b in block if a < b}
    require(len(result) == 7 and all(set(line) <= block for line in result), "seven original lines")
    return result


class BudgetStop(Exception):
    pass


def main():
    require(not OUTPUT.exists() and not CLAIM.exists(), "preserve previous audit")
    started = process_time()
    claim = {"created_utc": datetime.now(timezone.utc).isoformat(),
             "source_sha256": digest(Path(__file__)), "input_sha256": {str(p): h for p, h in PINS.items()},
             "maximum_attempts": 1, "cpu_budget_seconds": 1, "memory_budget_bytes": 100_000_000,
             "early_cpu_stop_seconds": 0.70, "sampled_memory_stop_bytes": 85_000_000,
             "scope": "Audit saved certificates; reconstruct only 119 fixed and 1898 allowed blocks; no solve"}
    with CLAIM.open("x") as stream:
        stream.write(json.dumps(claim, indent=2, sort_keys=True) + "\n")
    resource.setrlimit(resource.RLIMIT_CPU, (1, 2))
    report = {**claim, "outcome": "INCOMPLETE", "certificate_verified": False,
              "candidate_family_regenerated": False, "solver_invocations": 0}

    def budget(*_):
        if _ or process_time() - started >= 0.70 or rss() >= 85_000_000:
            raise BudgetStop("audit budget")

    old_handler = signal.signal(signal.SIGPROF, budget)
    signal.setitimer(signal.ITIMER_PROF, 0.70)
    try:
        for path, expected in PINS.items():
            require(digest(path) == expected, "pinned hash: " + str(path))
        saved = json.loads((DATA / "odd-cover-unselected-residual.json").read_text())
        source_claim_path = DATA / "odd-cover-unselected-residual.started.json"
        source_claim = json.loads(source_claim_path.read_text())
        require(saved["claim_sha256"] == digest(source_claim_path), "producer claim hash")
        require(source_claim["source_sha256"] == saved["source_sha256"] == PINS[WORK / "odd-cover-unselected-residual.py"], "producer source binding")
        expected_inputs = {str(p): h for p, h in PINS.items() if "coupling" in p.name}
        require(source_claim["input_sha256"] == saved["input_sha256"] == expected_inputs, "producer input binding")
        fixed = json.loads((DATA / "odd-cover-unselected-coupling.json").read_text())
        blocks = [points(basis) for basis in fixed["blocks"]]
        require(len(blocks) == len(set(blocks)) == 119, "119 distinct fixed blocks")
        old_lines, old_points, occupied_owner = Counter(), Counter(), {}
        for block_id, block in enumerate(blocks, 1):
            block_lines = original_lines(block)
            old_lines.update(block_lines)
            old_points.update(block)
            for line in block_lines:
                if min(line) >= 8:
                    require(line not in occupied_owner, "repeated occupied disjoint line")
                    occupied_owner[line] = block_id
        b_lines = original_lines(frozenset(range(1, 8)))
        require(Counter(sum(p < 8 for p in block) for block in blocks) == {3: 21, 1: 98}, "fixed intersection type")
        require(all(old_lines[line] == 3 for line in b_lines), "fixed B multiplicity")
        require(len(old_lines) == 819 and all(n == 1 for line, n in old_lines.items() if line not in b_lines), "fixed exterior lines")
        require(len(occupied_owner) == 392 and all(old_points[p] == 23 for p in range(1, 8)), "fixed saturation")
        require(Counter(old_points[p] for p in range(8, 128)) == {5: 84, 7: 36}, "fixed external point degree")
        budget()

        universe, by_line, occupied = {}, {}, set()
        for index, row in enumerate(saved["ambient_disjoint_lines"], 1):
            line = tuple(row["nonzero_points"])
            require(row["line_id"] == index and len(line) == len(set(line)) == 3, "ambient line identifier")
            require(line == tuple(sorted(line)) and all(type(p) is int and 8 <= p < 128 for p in line), "ambient line format")
            require(line[0] ^ line[1] == line[2] and line not in by_line, "ambient line geometry")
            require(row["occupied_by_old_block_id"] == occupied_owner.get(line), "ambient occupied owner")
            universe[index], by_line[line] = line, index
            if line in occupied_owner:
                occupied.add(index)
        # Exactly 35 quotient lines times 64 graph maps: uniqueness and validity
        # of these 2240 saved lines prove completeness without regenerating them.
        require(len(universe) == 2240 and len(occupied) == 392, "ambient universe completeness")
        residual = set(universe) - occupied
        require(len(residual) == 1848, "residual universe")
        projections, coordinates = {}, {}
        for projection in saved["projection_spaces"]:
            normal, basis = projection["normal"], projection["basis"]
            require(type(normal) is int and 1 <= normal <= 15 and normal not in projections, "projection normal")
            projected = points(basis)
            require(all(u < 16 and (normal & u).bit_count() % 2 == 0 for u in projected), "projection kernel")
            require(sorted(projected) == projection["nonzero_points"], "projection saved points")
            coordinate = {}
            for code in range(8):
                u = 0
                for i in range(3):
                    if code & (1 << i):
                        u ^= basis[i]
                coordinate[u] = code
            require(len(coordinate) == 8, "projection coordinate rank")
            old_count = sum(all(p >> 3 in coordinate for p in block) for block in blocks)
            require(projection["old_contained_blocks"] == old_count and projection["required_new_blocks"] == 47 - old_count, "projection quota")
            projections[normal], coordinates[normal] = projection, coordinate
        require(set(projections) == set(range(1, 16)), "all 15 projection kernels")
        require(Counter(p["required_new_blocks"] for p in projections.values()) == {12: 1, 16: 7, 20: 7}, "quota distribution")

        expected_rows = defaultdict(list)
        allowed_count, rejected_count = 0, 0
        allowed_by_projection = Counter()
        require(len(saved["candidates"]) == 7680, "saved parameter record count")
        for candidate_id, record in enumerate(saved["candidates"], 1):
            normal = 1 + (candidate_id - 1) // 512
            map_code = (candidate_id - 1) % 512
            require((record["candidate_id"], record["projection_normal"], record["map_code"]) == (candidate_id, normal, map_code), "complete unique parameter identifiers")
            images = [(map_code >> (3 * i)) & 7 for i in range(3)]
            expected_basis = [(u << 3) | images[i] for i, u in enumerate(projections[normal]["basis"])]
            require(record["basis"] == expected_basis, "saved graph basis parameters")
            ids = record["line_ids"]
            require(len(ids) == len(set(ids)) == 7 and ids == sorted(ids) and set(ids) <= universe.keys(), "saved candidate line identifiers")
            require(type(record["allowed"]) is bool, "allowed flag type")
            witness = record["rejection_occupied_line_id"]
            if record["allowed"]:
                require(witness is None, "allowed rejection witness")
                block = points(record["basis"])
                require(all(p >= 8 for p in block), "allowed block disjointness")
                actual_ids = sorted(by_line[line] for line in original_lines(block))
                require(ids == actual_ids and not occupied.intersection(ids), "allowed original seven-line incidence")
                for line_id in ids:
                    expected_rows[line_id].append(candidate_id)
                allowed_count += 1
                allowed_by_projection[normal] += 1
            else:
                require(witness in occupied and witness in ids, "occupied rejection witness")
                # Verify the saved witness by direct graph evaluation, without
                # generating this rejected block's seven points or seven lines.
                for point in universe[witness]:
                    coefficient = coordinates[normal].get(point >> 3)
                    require(coefficient is not None, "rejection witness projection")
                    image = 0
                    for i in range(3):
                        if coefficient & (1 << i):
                            image ^= images[i]
                    require(image == (point & 7), "rejection witness original geometry")
                rejected_count += 1
            if candidate_id % 64 == 0:
                budget()
        require(allowed_count == saved["allowed_candidate_count"] == 1898 and rejected_count == saved["rejected_candidate_count"] == 5782, "candidate totals")
        rows = saved["residual_rows"]
        require([row["line_id"] for row in rows] == sorted(residual), "all residual row identifiers")
        for row in rows:
            require(row["compatible_candidate_ids"] == expected_rows[row["line_id"]], "complete residual row incidence")
        histogram = Counter(len(expected_rows[index]) for index in residual)
        require({str(k): v for k, v in histogram.items()} == saved["residual_row_degree_histogram"], "row histogram")
        require(0 not in histogram and saved["zero_row_count"] == 0 and saved["zero_row_line_ids"] == [], "zero rows")
        require(sum(len(v) for v in expected_rows.values()) == saved["allowed_incidence_count"] == 13286, "allowed incidence total")
        for normal, projection in projections.items():
            require(projection["raw_candidate_count"] == 512 and projection["allowed_candidate_count"] == allowed_by_projection[normal], "projection candidate totals")
        require(saved["external_point_required_new_degree"] == {str(p): 21 - old_points[p] for p in range(8, 128)}, "external point deficits")
        require(all(saved[key] is True for key in ("model_complete", "raw_candidate_enumeration_complete", "residual_row_enumeration_complete", "incidence_complete")), "producer complete flags")
        require(saved["fixed_seed_infeasibility_certified"] is False and saved["target_additional_block_count"] == 264, "producer scope")
        budget()
        report.update(outcome="PASS: complete frozen residual model certificate independently verified",
                      certificate_verified=True, fixed_blocks_reconstructed=119,
                      saved_raw_parameter_records_verified=7680,
                      allowed_blocks_reconstructed=allowed_count,
                      rejected_occupied_line_witnesses_verified=rejected_count,
                      ambient_disjoint_lines_verified=2240, occupied_disjoint_lines_verified=392,
                      residual_rows_verified=1848, allowed_incidences_verified=13286,
                      row_degree_histogram=dict(sorted(histogram.items())), zero_rows=0,
                      producer_claim_sha256=digest(source_claim_path),
                      conclusion="Feasibility remains undecided; no global 383-block configuration was constructed.")
    except BaseException as error:
        report.update(outcome="INCOMPLETE independent certificate audit", error=repr(error), certificate_verified=False)
        raise
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, old_handler)
        report.update(claim_sha256=digest(CLAIM),
                      audit_cpu_seconds_before_report_write=process_time() - started,
                      process_cpu_seconds_before_report_write=process_time(),
                      peak_rss_bytes_before_report_write=rss(),
                      measurement_boundary="Internal readings include certificate reading and checking, precede final JSON serialization and printing; process CPU includes interpreter startup/imports.")
        OUTPUT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps({key: report[key] for key in ("outcome", "certificate_verified", "audit_cpu_seconds_before_report_write", "process_cpu_seconds_before_report_write", "peak_rss_bytes_before_report_write")}, indent=2))


if __name__ == "__main__":
    main()
