"""One independent certificate check; imports no research implementation."""

from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import resource
import sys
from time import process_time


DATA = Path(__file__).resolve().parent
WORK = DATA.parent
OUTPUT = DATA / "odd-cover-unselected-coupling-result-review.json"
CLAIM = DATA / "odd-cover-unselected-coupling-result-review.started.json"
EXPECTED_SOURCE = "b8b4f6e976dc9b2b4ada59e5e6e506fea4de21248ab4c140a7e68b79d880ae08"
EXPECTED_INPUTS = {
    "data/odd-cover-unselected-35.json": "7d8663220d9e33afb3d8c7ddc6ba891cfd93d58c835059267d8551086cd51d5e",
    "odd-cover-unselected-lift.py": "20c76f9fda9d2c068e1f1cc1fd750a965feebff9dd01f78f34984eaec3ff985f",
    "data/odd-cover-unselected-lift.json": "3bfc4c4d30508c57fde481f7536d575fa485418e625987aa8ecb79d71768635c",
    "odd-cover-unselected.py": "e9d6920b853a31805fd93f9721ea66fe0187ab6fff23e4434e8f107724292893",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def span(basis):
    require(len(basis) == 3 and all(type(v) is int and 0 < v < 128 for v in basis), "bad basis")
    points = frozenset((a * basis[0]) ^ (b * basis[1]) ^ (c * basis[2])
                       for a, b, c in product((0, 1), repeat=3))
    require(len(points) == 8, "rank is not three")
    return points


def lines(points):
    nonzero = sorted(points - {0})
    # A line is recognized by its full three-point set, without integer codes.
    result = {triple for triple in combinations(nonzero, 3) if triple[0] ^ triple[1] ^ triple[2] == 0}
    require(len(result) == 7, "not seven lines")
    return result


def main():
    if OUTPUT.exists() or CLAIM.exists():
        raise FileExistsError("This certificate check has already been started")
    started = process_time()
    resource.setrlimit(resource.RLIMIT_CPU, (1, 2))
    review_claim = {"created_utc": datetime.now(timezone.utc).isoformat(),
                    "maximum_attempts": 1, "cpu_budget_seconds": 1,
                    "memory_budget_bytes": 100_000_000,
                    "reviewer_source_sha256": digest(Path(__file__)),
                    "scope": "Independent validation only; no search or native solver"}
    with CLAIM.open("x") as stream:
        stream.write(json.dumps(review_claim, indent=2, sort_keys=True) + "\n")

    source = WORK / "odd-cover-unselected-coupling.py"
    result_path = DATA / "odd-cover-unselected-coupling.json"
    claim_path = DATA / "odd-cover-unselected-coupling.started.json"
    execution_path = DATA / "odd-cover-unselected-coupling.execution.json"
    result = json.loads(result_path.read_text())
    claim = json.loads(claim_path.read_text())
    execution = json.loads(execution_path.read_text())
    hashes = {str(path.relative_to(WORK)): digest(path)
              for path in (source, result_path, claim_path, execution_path)}
    require(digest(source) == EXPECTED_SOURCE == result["source_sha256"] == claim["source_sha256"], "source hash")
    expected_inputs = {str(WORK / name): value for name, value in EXPECTED_INPUTS.items()}
    require(result["input_sha256"] == expected_inputs == claim["input_sha256"], "input manifest")
    for name, expected in EXPECTED_INPUTS.items():
        actual = digest(WORK / name)
        require(actual == expected, "input hash " + name)
        hashes[name] = actual
    require(result["claim_sha256"] == digest(claim_path), "claim hash")
    require(all(result[key] == value for key, value in claim.items()), "claim fields")
    require(claim["maximum_attempts"] == 1 and result["native_solver_invocations"] == 0, "invocation scope")
    require(result["outcome"] == "SAT: explicit 119-block partial configuration verified", "not SAT")
    require(result["decision_complete"] is True and result["variant_enumeration_complete"] is True
            and result["compatibility_graph_complete"] is True and result["exhaustive_search_complete"] is False,
            "completion flags")
    require(result["last_phase"] == "original_119_block_validation"
            and result["stop_reason"] == "verified_119_block_witness_found", "completion phase")

    original = json.loads((DATA / "odd-cover-unselected-35.json").read_text())
    expected_neighbors = {span(row["basis"]) for row in original["blocks"][:21]}
    bases = result["blocks"]
    require(len(bases) == 119, "block count")
    spans = [span(basis) for basis in bases]
    require(len(set(spans)) == 119, "repeated block")
    require(set(spans[:21]) == expected_neighbors, "frozen neighbor mismatch")
    B = frozenset(range(8))
    require(B not in spans, "B selected")
    require(Counter(len(block & B) for block in spans) == {4: 21, 2: 98}, "intersection types")
    line_counts = Counter()
    point_counts = Counter()
    for block in spans:
        line_counts.update(lines(block))
        point_counts.update(block - {0})
    B_lines = lines(B)
    require(all(line_counts[line] == 3 for line in B_lines), "B line multiplicity")
    exterior = {line: value for line, value in line_counts.items() if line not in B_lines}
    require(len(exterior) == 812 and set(exterior.values()) == {1}, "exterior multiplicity")
    require(len(line_counts) == 819 and sum(line_counts.values()) == 833, "line incidence total")
    intersection_line_counts = Counter(len(set(line) & B) for line in line_counts)
    require(intersection_line_counts == {3: 7, 1: 420, 0: 392}, "line intersection classification")
    require(all(point_counts[p] == 23 for p in range(1, 8)), "B point degrees")
    exterior_point_histogram = Counter(point_counts[p] for p in range(8, 128))
    require(exterior_point_histogram == {5: 84, 7: 36}, "exterior point degrees")

    expected_points = (4, 1, 3, 7, 6, 5, 2)
    selected = result["selected_variant_by_group"]
    require(len(selected) == 7 and selected[0] == 0, "selected variants")
    groups = result["variant_groups"]
    require(len(groups) == 7 and result["variant_count_by_group"] == [32] * 7, "variant count fields")
    chosen_lines = []
    for group, (record, selected_index, point) in enumerate(zip(groups, selected, expected_points)):
        require(record["P"] == point and record["singer_power"] == group and record["complete"] is True,
                "group metadata")
        require(len(record["variants"]) == 32 and 0 <= selected_index < 32, "variant structure")
        variant = record["variants"][selected_index]
        selected_spans = {span(basis) for basis in variant["block_bases"]}
        block_slice = spans[21 + 14 * group:35 + 14 * group]
        require(selected_spans == set(block_slice) and len(selected_spans) == 14, "variant witness mismatch")
        require(all(block & B == {0, point} for block in selected_spans), "selected point label")
        chosen_lines.append(set().union(*(lines(block) for block in selected_spans)))
        require(len(chosen_lines[-1]) == 98, "selected variant lines")
        reconstructed_codes = sorted(128 * line[0] + line[1] for line in chosen_lines[-1])
        require(reconstructed_codes == variant["outside_line_codes"], "selected line code correspondence")
    graph = result["compatibility_graph"]
    require(len(graph) == 21 and {(row["left_group"], row["right_group"]) for row in graph}
            == set(combinations(range(7), 2)), "graph metadata coverage")
    for row in graph:
        left, right = row["left_group"], row["right_group"]
        bits = row["right_variant_bitmask_by_left_variant"]
        require(row["complete"] is True and len(bits) == 32, "graph row structure")
        require(bits[selected[left]] & (1 << selected[right]), "selected graph edge absent")
        require(not chosen_lines[left].intersection(chosen_lines[right]), "selected actual conflict")

    reported_stdout, _ = json.JSONDecoder().raw_decode(execution["combined_tool_output"].lstrip())
    require(all(result[key] == value for key, value in reported_stdout.items()), "execution summary mismatch")
    require(execution["outer_exit_code"] == 1 and execution["research_program_result_written"] is True,
            "outer execution status")
    require(execution["outer_resource_report_complete"] is False and execution["repeated_execution"] is False,
            "execution measurement boundary")
    require("time: sysctl kern.clockrate: Operation not permitted" in execution["combined_tool_output"],
            "missing resource collection error")
    require("PYTHONOPTIMIZE=0" in execution["command"] and " -O" not in execution["command"],
            "assertions not documented enabled")

    elapsed = process_time() - started
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)
    require(elapsed < 1 and peak < 100_000_000, "review budget")
    report = {**review_claim, "verdict": "PASS", "reviewer_claim_sha256": digest(CLAIM),
              "verified_artifact_sha256": hashes,
              "independent_geometry": {"distinct_dimension_three_blocks": 119, "B_not_selected": True,
                  "B_intersection_dimension_histogram": {"2": 21, "1": 98},
                  "all_original_line_incidences": 833, "distinct_original_lines": 819,
                  "B_lines_each_multiplicity_three": 7,
                  "outside_B_lines_each_multiplicity_one": 812,
                  "outside_lines_meeting_B_in_one_point": 420,
                  "covered_lines_disjoint_from_B": 392,
                  "B_point_degree": 23, "outside_point_degree_histogram": {"5": 84, "7": 36}},
              "selected_variant_by_group": selected,
              "all_selected_variant_bases_and_pair_edges_checked": True,
              "unselected_variants_or_complete_compatibility_graph_recomputed": False,
              "recorded_search_nodes": result["search_nodes"],
              "recorded_search_cpu_seconds_before_report_write": result["cpu_seconds_before_report_write"],
              "recorded_search_peak_rss_bytes_before_report_write": result["peak_rss_bytes"],
              "outer_time_resource_error": "kern.clockrate access denied after certificate was saved; no search retry",
              "whole_search_process_peak_rss_verified": False,
              "verification_cpu_seconds_before_report_write": elapsed,
              "verification_peak_rss_bytes_before_report_write": peak,
              "resource_measurement_boundary": "Internal CPU and peak RSS readings precede final report serialization",
              "scope": "Explicit 119-block partial configuration only; no 383-block odd cover or 381-block design"}
    OUTPUT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: report[key] for key in ("verdict", "selected_variant_by_group",
                     "verification_cpu_seconds_before_report_write", "verification_peak_rss_bytes_before_report_write")},
                     indent=2))


if __name__ == "__main__":
    main()
