"""One independent readback of saved expanded-family geometry and all tables.

No producer import, shear generation, variant generation, affine elimination,
tuple search, or solver is performed. Root authorized this checker once.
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
from time import process_time


DATA = Path(__file__).resolve().parent
WORK = DATA.parent
PRODUCER = WORK / "odd-cover-unselected-expanded-family.py"
RESULT = DATA / "odd-cover-unselected-expanded-family.json"
PRODUCER_CLAIM = DATA / "odd-cover-unselected-expanded-family.started.json"
EXECUTION = DATA / "odd-cover-unselected-expanded-family.execution.json"
OUTPUT = DATA / "odd-cover-unselected-expanded-family-result-review.json"
CLAIM = DATA / "odd-cover-unselected-expanded-family-result-review.started.json"
PRODUCER_INPUTS = {
    DATA / "odd-cover-unselected-coupling.json": "22a64922616f307a795deaaacc5ee140eab8752f6d5c9c09e0a5cfc57e6afe4c",
    DATA / "odd-cover-unselected-family-algebra.json": "ed9a528298697d906f98b90b7eb5e3fdda71a7342108d35e5e233afd7def85d7",
    DATA / "odd-cover-unselected-35.json": "7d8663220d9e33afb3d8c7ddc6ba891cfd93d58c835059267d8551086cd51d5e",
    DATA / "odd-cover-unselected-lift.json": "3bfc4c4d30508c57fde481f7536d575fa485418e625987aa8ecb79d71768635c",
    DATA / "odd-cover-unselected-family-algebra-result-review.json": "4b89e44103c699f864526dc717567e8342df78f30224f2f9b7ff532f6981aeed",
    WORK / "odd-cover-unselected-coupling.py": "b8b4f6e976dc9b2b4ada59e5e6e506fea4de21248ab4c140a7e68b79d880ae08",
    WORK / "odd-cover-unselected-family-algebra.py": "ded5ac8febe1a5fb47971adf3cea4c3b1ff3ae5c652e0ca95b2c64b1ed84454c",
    WORK / "odd-cover-unselected-family.md": "80b3f27c3d78c0b0327e0ac9d1172030f35cc00b5fcfedc387e19cbb18d952c1",
    WORK / "odd-cover-unselected-lift.py": "20c76f9fda9d2c068e1f1cc1fd750a965feebff9dd01f78f34984eaec3ff985f",
    WORK / "odd-cover-unselected.py": "e9d6920b853a31805fd93f9721ea66fe0187ab6fff23e4434e8f107724292893",
}
INPUTS = {
    **PRODUCER_INPUTS,
    PRODUCER: "ca1539fbac5a1228ecf7a87bf538fe85c01b3257d4ae0b73a74b9241f4fe056b",
    RESULT: "22f69d0a3f7887768dc59eca4ae657545a5a957b4ed40f7d03d1fe91ac7646d6",
    PRODUCER_CLAIM: "5145cf500dd11e56f74320fa036f7ae79db39c778cdeaf1e7315ad5053c9fab7",
    EXECUTION: "fcebbf08e7441d3924043777aed65a4555178ed4aaa340d126b861e143cb36b2",
}
POINTS = (4, 1, 3, 7, 6, 5, 2)
LOW32 = (1 << 32) - 1
CPU_LIMIT = 1.0
EARLY_CPU = 0.75
MEMORY_LIMIT = 100_000_000


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def rss():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)


def check_budget():
    if process_time() >= EARLY_CPU or rss() >= MEMORY_LIMIT:
        raise TimeoutError("independent readback CPU or memory threshold")


def histogram(values):
    return {str(key): count for key, count in sorted(Counter(values).items())}


def reconstruct(basis):
    """Expand a saved basis and generate lines from all pairs of its points."""
    require(len(basis) == 3 and all(type(v) is int and 0 < v < 128 for v in basis), "saved basis range")
    span = {0}
    for vector in basis:
        span.update(point ^ vector for point in tuple(span))
    require(len(span) == 8, "saved block rank three")
    nonzero = sorted(span - {0})
    lines = frozenset(tuple(sorted((a, b, a ^ b))) for a, b in combinations(nonzero, 2))
    require(len(lines) == 7 and all(len(set(line)) == 3 and line[0] != 0 for line in lines), "seven original lines")
    return frozenset(span), lines


def verify(report):
    raw, artifacts = {}, {}
    for path, expected in INPUTS.items():
        content = path.read_bytes()
        require(sha256(content).hexdigest() == expected, "input hash: " + path.name)
        artifacts[str(path)] = {"path": str(path), "bytes": len(content), "sha256": expected}
        if path.suffix == ".json":
            raw[path] = content
        check_budget()
    actual = json.loads(raw[RESULT])
    claim = json.loads(raw[PRODUCER_CLAIM])
    execution = json.loads(raw[EXECUTION])
    old = json.loads(raw[DATA / "odd-cover-unselected-coupling.json"])
    old35 = json.loads(raw[DATA / "odd-cover-unselected-35.json"])
    local = json.loads(raw[DATA / "odd-cover-unselected-lift.json"])
    del raw
    expected_inputs = {str(path): value for path, value in PRODUCER_INPUTS.items()}
    require(actual["input_sha256"] == claim["input_sha256"] == expected_inputs, "all ten producer input bindings")
    require(actual["source_sha256"] == claim["source_sha256"] == INPUTS[PRODUCER], "producer source binding")
    require(actual["claim_sha256"] == INPUTS[PRODUCER_CLAIM], "producer claim binding")
    require(actual["maximum_attempts"] == claim["maximum_attempts"] == 1, "unique producer attempt")
    require(actual["cpu_budget_seconds"] == claim["cpu_budget_seconds"] == 2
            and actual["memory_budget_bytes"] == claim["memory_budget_bytes"] == 150_000_000, "producer budget metadata")
    require(execution["exit_code"] == 0 and execution["time_wrapper_used"] is False
            and execution["tool_chunk_id"] == "577a64", "Root actual execution status")
    require(execution["source_sha256"] == INPUTS[PRODUCER]
            and execution["result_sha256"] == INPUTS[RESULT]
            and execution["claim_sha256"] == INPUTS[PRODUCER_CLAIM], "Root execution artifact binding")
    footer = execution["stdout_json"]
    require(footer["exit_code"] == 0 and footer["complete"] is True and footer["within_budget"] is True,
            "Root postwrite acceptance")
    require(footer["result_sha256"] == INPUTS[RESULT], "Root postwrite result hash")
    for key, value in footer.items():
        if key in actual:
            require(value == actual[key], "Root footer versus result: " + key)
    post_cpu = footer["total_process_cpu_seconds_after_report_write_and_hash"]
    post_rss = footer["peak_rss_bytes_after_report_write_and_hash"]
    require(actual["total_process_cpu_seconds_before_report_write"] <= post_cpu <= 2
            and actual["peak_rss_bytes_before_report_write"] <= post_rss <= 150_000_000, "producer postwrite resource values")

    for key in ("diagnostic_complete", "input_binding_complete", "input_binding_unchanged_at_end",
                "prototype_validation_complete", "shear_validation_complete", "variant_enumeration_complete",
                "old_variant_data_match_complete", "compatibility_graph_complete",
                "old_compatibility_graph_match_complete", "planned_structure_refuted"):
        require(actual[key] is True, "producer completed stage: " + key)
    for key in ("algebra_reduction_complete", "normalized_linear_system_complete", "enumeration_gate_passed",
                "enumeration_declined_by_declared_cap", "tuple_enumeration_complete",
                "g_classification_complete", "gl_classification_complete"):
        require(actual[key] is False, "producer unfinished stage: " + key)
    for key in ("prototype_branches", "affine_candidates", "compatible_normalized_tuples", "g_classes"):
        require(actual[key] == [], "later stage not started: " + key)
    require(actual["native_solver_invocations"] == 0 and actual["last_phase"] == "planned_subtype_reduction",
            "producer stop phase")
    require(actual["outcome"] == "COMPLETE graph diagnostic; planned algebraic structure refuted",
            "producer bounded diagnostic outcome")

    neighbors = actual["fixed_neighbor_bases"]
    require(neighbors == [row["basis"] for row in old35["blocks"][:21]] and len(neighbors) == 21,
            "fixed 21 neighbor bases")
    _, b_lines = reconstruct((1, 2, 4))
    neighbor_spans, neighbor_lines = set(), Counter()
    for basis in neighbors:
        span, lines = reconstruct(basis)
        neighbor_spans.add(span)
        neighbor_lines.update(lines)
    outside_neighbors = frozenset(set(neighbor_lines) - b_lines)
    require(len(neighbor_spans) == 21 and all(neighbor_lines[line] == 3 for line in b_lines)
            and len(outside_neighbors) == 126 and all(neighbor_lines[line] == 1 for line in outside_neighbors),
            "independent neighbor line multiplicities")

    prototype = actual["prototype"]
    old_quotient = [tuple(row) for row in local["selected_lines"]]
    trade = {(4, 26, 30): (4, 25, 29), (14, 23, 25): (14, 20, 26), (9, 20, 29): (9, 23, 30)}
    new_quotient = [trade.get(row, row) for row in old_quotient]
    require(prototype["old_quotient_lines"] == local["selected_lines"]
            and prototype["traded_quotient_lines"] == [list(row) for row in new_quotient], "declared exact trade")
    require(prototype["block_bases"][0] == [row["basis"] for row in old35["blocks"][21:]], "old prototype basis binding")
    prototype_keys = []
    for label, quotient_lines in enumerate((old_quotient, new_quotient)):
        require(len(quotient_lines) == len(set(quotient_lines)) == 14
                and all(a ^ b == c for a, b, c in quotient_lines), "prototype quotient lines")
        require(Counter(point for line in quotient_lines for point in line) == Counter(local["remaining_points"])
                and len(set(local["remaining_points"])) == 42, "same 42 quotient points once")
        require(Counter(tuple(sorted(point >> 2 for point in line)) for line in quotient_lines)
                == Counter(tuple(sorted(point >> 2 for point in line)) for line in old_quotient), "fixed projection multiplicity")
        bases = prototype["block_bases"][label]
        require(len(bases) == 14, "stored prototype block count")
        spans = []
        for basis, quotient_line in zip(bases, quotient_lines, strict=True):
            span, _ = reconstruct(basis)
            image = {(v & 3) | ((v >> 3) << 2) for v in span}
            require(tuple(sorted(image - {0})) == quotient_line, "original-space prototype quotient")
            spans.append(span)
        prototype_keys.append(frozenset(spans))

    groups = actual["variant_groups"]
    require(len(groups) == 7 and actual["variant_count_by_group"] == [64] * 7, "seven saved groups of 64")
    require(len(old["variant_groups"]) == 7, "old group count")
    geometry, variant_total, block_total = [], 0, 0
    for group_index, group in enumerate(groups):
        require(group["P"] == POINTS[group_index] and group["singer_power"] == group_index
                and group["complete"] is True and len(group["variants"]) == 64, "saved group identity")
        group_lines, group_keys, parameter_partitions = [], set(), [set(), set()]
        expected_projection = None
        for index, variant in enumerate(group["variants"]):
            prototype_bit, shear_index = divmod(index, 32)
            require((variant["variant_index"], variant["prototype_bit"], variant["shear_index"])
                    == (index, prototype_bit, shear_index), "saved variant label")
            aliases = variant["shear_parameters"]
            require(len(aliases) == 2 and all(type(q) is int and 0 <= q < 64 for q in aliases)
                    and aliases[0] ^ aliases[1] == 8 * POINTS[group_index]
                    and not parameter_partitions[prototype_bit].intersection(aliases), "saved alias partition")
            parameter_partitions[prototype_bit].update(aliases)
            if shear_index == 0:
                require(0 in aliases, "zero shear identifies stored prototype")
            bases = variant["block_bases"]
            require(len(bases) == 14, "fourteen saved blocks per variant")
            spans, line_list, projection = [], [], []
            for basis in bases:
                span, lines = reconstruct(basis)
                require(span.intersection(range(8)) == {0, POINTS[group_index]}, "saved block B intersection")
                spans.append(span)
                line_list.extend(lines)
                projection.append(tuple(sorted({point >> 3 for point in span} - {0})))
            variant_key, lines = frozenset(spans), frozenset(line_list)
            require(len(variant_key) == 14 and variant_key not in group_keys, "distinct stored variants and blocks")
            require(len(line_list) == len(lines) == 98 and lines.isdisjoint(b_lines)
                    and lines.isdisjoint(outside_neighbors), "independent local line packing")
            fresh_codes = sorted(128 * line[0] + line[1] for line in lines)
            require(fresh_codes == variant["outside_line_codes"], "all saved line codes from fresh point pairs")
            if expected_projection is None:
                expected_projection = Counter(projection)
            require(Counter(projection) == expected_projection, "fixed group projection multiplicity")
            if group_index == 0 and shear_index == 0:
                require(variant_key == prototype_keys[prototype_bit], "two identity variants equal declared prototypes")
            if prototype_bit == 0:
                require({key: variant[key] for key in ("variant_index", "shear_parameters", "block_bases", "outside_line_codes")}
                        == old["variant_groups"][group_index]["variants"][shear_index], "frozen old variant record")
            group_keys.add(variant_key)
            group_lines.append(lines)
            variant_total += 1
            block_total += 14
            check_budget()
        require(parameter_partitions == [set(range(64)), set(range(64))] and len(group_keys) == 64,
                "complete saved parameter partitions and disjoint prototype families")
        geometry.append(group_lines)

    graphs = actual["compatibility_graph"]
    expected_pairs = list(combinations(range(7), 2))
    require(len(graphs) == len(old["compatibility_graph"]) == 21, "all 21 saved graphs")
    quadrants, mismatches, full_counts = [], [], []
    entries = 0
    for graph_index, ((left, right), graph, old_graph) in enumerate(zip(expected_pairs, graphs, old["compatibility_graph"], strict=True)):
        require((graph["left_group"], graph["right_group"]) == (left, right)
                and graph["complete"] is True, "saved graph identity")
        require((old_graph["left_group"], old_graph["right_group"]) == (left, right), "frozen graph identity")
        rows = graph["right_variant_bitmask_by_left_variant"]
        require(len(rows) == 64 and all(type(row) is int and 0 <= row < 2**64 for row in rows), "64 by 64 graph dimensions")
        for a, left_lines in enumerate(geometry[left]):
            rebuilt = sum(1 << b for b, right_lines in enumerate(geometry[right]) if left_lines.isdisjoint(right_lines))
            require(rebuilt == rows[a], "independent original geometry graph row")
            entries += 64
            check_budget()
        require(sum(row.bit_count() for row in rows) == graph["compatible_pair_count"], "full graph count")
        require([row & LOW32 for row in rows[:32]] == old_graph["right_variant_bitmask_by_left_variant"], "all frozen old quadrant entries")
        full_counts.append(graph["compatible_pair_count"])
        for left_prototype in range(2):
            for right_prototype in range(2):
                subrows = [(row >> (32 * right_prototype)) & LOW32
                           for row in rows[32 * left_prototype:32 * (left_prototype + 1)]]
                row_degrees = [row.bit_count() for row in subrows]
                column_degrees = [sum((row >> b) & 1 for row in subrows) for b in range(32)]
                count = sum(row_degrees)
                require(count == sum(column_degrees), "quadrant row and column total")
                record = {"source_graph_index": graph_index, "left_group": left, "right_group": right,
                          "left_prototype_bit": left_prototype, "right_prototype_bit": right_prototype,
                          "original_matrix_rows": subrows, "actual_pair_count": count,
                          "planned_pair_count": old_graph["compatible_pair_count"],
                          "row_degrees": row_degrees, "column_degrees": column_degrees,
                          "row_degree_histogram": histogram(row_degrees),
                          "column_degree_histogram": histogram(column_degrees), "complete": True}
                quadrants.append(record)
                if count != record["planned_pair_count"]:
                    mismatches.append({key: record[key] for key in ("source_graph_index", "left_group", "right_group",
                        "left_prototype_bit", "right_prototype_bit", "actual_pair_count", "planned_pair_count")})
                check_budget()
    require(variant_total == 448 and block_total == 6272 and entries == 86016
            and len(quadrants) == 84 and actual["all_original_compatibility_entries_checked"] == entries,
            "complete independent readback counts")

    offender = actual["offending_subtype"]
    saved_subtypes = actual["subtype_diagnostic"]
    require(len(saved_subtypes) == 2 and saved_subtypes[1] == offender
            and saved_subtypes[0]["complete"] is True and offender["complete"] is False,
            "producer stopped after its second subtype")
    compared_fields = ("source_graph_index", "left_group", "right_group", "left_prototype_bit",
                       "right_prototype_bit", "original_matrix_rows", "actual_pair_count", "planned_pair_count",
                       "row_degree_histogram", "column_degree_histogram")
    for index, saved in enumerate(saved_subtypes):
        require(all(saved[key] == quadrants[index][key] for key in compared_fields), "saved subtype versus full geometric table")
    require(saved_subtypes[0]["affine_hull_dimension"] == 8
            and saved_subtypes[0]["all_1024_original_entries_checked"] is True, "producer first saved affine stage")
    expected_offender = {"source_graph_index": 0, "left_group": 0, "right_group": 1,
                        "left_prototype_bit": 0, "right_prototype_bit": 1,
                        "actual_pair_count": 128, "planned_pair_count": 256}
    require(mismatches and mismatches[0] == expected_offender
            and offender["refutes_planned_structure"] is True
            and quadrants[1]["row_degrees"] == quadrants[1]["column_degrees"] == [4] * 32,
            "first planned-count counterexample")
    for path, expected in INPUTS.items():
        require(digest(path) == expected, "input changed during readback: " + path.name)
    check_budget()
    report.update(verdict="PASS", audit_complete=True, all_bound_artifacts_verified=artifacts,
                  stored_variant_geometry_checked=448, stored_variant_block_spans_reconstructed=6272,
                  stored_variant_line_incidences_reconstructed=43904, fixed_neighbor_blocks_checked=21,
                  original_geometry_compatibility_entries_checked=entries, all_21_full_graphs_verified=True,
                  all_84_quadrant_statistics_complete=True, quadrant_statistics=quadrants,
                  quadrant_pair_count_histogram=histogram(row["actual_pair_count"] for row in quadrants),
                  quadrant_pair_count_histogram_by_prototype={str(a) + str(b): histogram(row["actual_pair_count"] for row in quadrants
                      if row["left_prototype_bit"] == a and row["right_prototype_bit"] == b) for a in range(2) for b in range(2)},
                  full_graph_pair_counts=full_counts, planned_count_mismatch_count=len(mismatches),
                  planned_count_mismatches=mismatches, first_planned_count_counterexample=expected_offender,
                  producer_planned_structure_refuted=True, producer_linear_branches_started=False,
                  producer_tuple_enumeration_started=False, producer_classification_started=False,
                  producer_saved_subtype_count=2, producer_first_affine_subtype_record_present=True,
                  producer_execution_status_read_from_Root_record=True,
                  producer_postwrite_cpu_seconds=post_cpu, producer_postwrite_peak_rss_bytes=post_rss,
                  shear_generation_performed=False, variant_generation_performed=False,
                  new_affine_elimination_performed=False, tuple_search_performed=False,
                  native_processes_launched=0, new_extendibility_claimed=False, global_nonexistence_claimed=False,
                  family_generation_completeness_basis="Frozen producer code and successful execution, saved parameter partitions, and existing orbit theorem; no shear orbit was regenerated")


def main():
    require(not OUTPUT.exists() and not CLAIM.exists(), "preserve unique independent readback")
    metadata = {"created_utc": datetime.now(timezone.utc).isoformat(), "source_sha256": digest(Path(__file__)),
                "maximum_attempts": 1, "cpu_budget_seconds": CPU_LIMIT, "memory_budget_bytes": MEMORY_LIMIT,
                "input_sha256": {str(path): expected for path, expected in INPUTS.items()}}
    with CLAIM.open("x") as stream:
        stream.write(json.dumps(metadata, indent=2, sort_keys=True) + "\n")
    report = {**metadata, "verdict": "INCOMPLETE", "audit_complete": False,
              "scope": "Independent original geometry readback of 448 stored variants and 21 full graphs, plus all 84 saved-table quadrant statistics"}
    resource.setrlimit(resource.RLIMIT_CPU, (1, 2))

    def stop(*_):
        raise TimeoutError("independent readback CPU signal")

    prior_prof = signal.signal(signal.SIGPROF, stop)
    prior_xcpu = signal.signal(signal.SIGXCPU, stop)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, EARLY_CPU - process_time()))
    exit_code = 0
    try:
        verify(report)
        check_budget()
    except BaseException as error:
        exit_code = 2
        report.update(verdict="INCOMPLETE", audit_complete=False, error=repr(error))
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, prior_prof)
        signal.signal(signal.SIGXCPU, prior_xcpu)
        try:
            require(digest(Path(__file__)) == metadata["source_sha256"], "checker source changed")
            for path, expected in INPUTS.items():
                require(digest(path) == expected, "final input hash: " + path.name)
        except BaseException as error:
            exit_code = 2
            report.update(verdict="INCOMPLETE", audit_complete=False, final_binding_error=repr(error))
        report.update(claim_sha256=digest(CLAIM), process_cpu_seconds_before_report_write=process_time(),
                      peak_rss_bytes_before_report_write=rss(),
                      acceptance_rule="Require actual exit zero and stdout complete=true and within_budget=true; JSON alone is insufficient")
        with OUTPUT.open("x") as stream:
            stream.write(json.dumps(report, indent=2, sort_keys=True) + "\n")
        output_hash = digest(OUTPUT)
        post_cpu, post_rss = process_time(), rss()
        within = post_cpu <= CPU_LIMIT and post_rss <= MEMORY_LIMIT
        if not within:
            exit_code = 2
        summary = {"output": str(OUTPUT), "output_sha256": output_hash,
                   "verdict": report["verdict"], "audit_complete": report["audit_complete"],
                   "postwrite_process_cpu_seconds": post_cpu, "postwrite_peak_rss_bytes": post_rss,
                   "within_budget": within, "complete": report["audit_complete"] and within and exit_code == 0,
                   "exit_code": exit_code,
                   "resource_boundary": "Total process CPU includes imports, input/source hashes, report serialization and final report hash; excludes this summary serialization and printing"}
        for key in ("stored_variant_geometry_checked", "original_geometry_compatibility_entries_checked",
                    "quadrant_pair_count_histogram", "quadrant_pair_count_histogram_by_prototype", "planned_count_mismatch_count"):
            if key in report:
                summary[key] = report[key]
        print(json.dumps(summary, indent=2, sort_keys=True), flush=True)
    if exit_code:
        raise SystemExit(exit_code)


if __name__ == "__main__":
    main()
