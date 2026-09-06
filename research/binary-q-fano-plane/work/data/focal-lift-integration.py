"""One scheduled static integration check of an explicitly frozen path list.

Read syntax, saved metadata, local Markdown targets, and file hashes only.
No research import, geometry, matrix, solver, proof checker, or Git command.
"""

from __future__ import annotations

import argparse
import ast
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import resource
import signal
import sys
from time import process_time
from urllib.parse import unquote, urlsplit


SELF = Path(__file__).resolve()
DATA = SELF.parent
WORK = DATA.parent
ROOT = SELF.parents[4]
OUTPUT = DATA / "focal-lift-integration.json"
HASH_CACHE = {}
JSON_CACHE = {}
CHECKS = []
ISSUES = []
LISTED = set()
EXPECTED_ABSENCES = []


class BudgetStop(BaseException):
    pass


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rss():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)


def guard():
    if rss() >= 140_000_000:
        raise BudgetStop("140 MB sampled RSS guard reached")


def digest(path):
    path = Path(path).resolve()
    if path not in HASH_CACHE:
        value = sha256()
        with path.open("rb") as stream:
            while chunk := stream.read(1024 * 1024):
                value.update(chunk)
                guard()
        HASH_CACHE[path] = value.hexdigest()
    return HASH_CACHE[path]


def load(name):
    path = Path(name)
    path = (path if path.is_absolute() else DATA / path).resolve()
    require(path in LISTED, "JSON content may be read only from the frozen manifest: " + str(path))
    if path not in JSON_CACHE:
        with path.open() as stream:
            JSON_CACHE[path] = json.load(stream)
        guard()
    return JSON_CACHE[path]


def check(path, expected, label, size=None):
    path = Path(path).resolve()
    actual = digest(path)
    require(actual == expected, f"{label}: SHA mismatch at {path}: {actual} != {expected}")
    if size is not None:
        require(path.stat().st_size == size, f"{label}: byte-size mismatch at {path}")
    CHECKS.append({"label": label, "path": str(path), "sha256": actual,
                   "bytes": path.stat().st_size})


def record_tree(value, label):
    """Only explicit file descriptors; never infer a file from a bare SHA key."""
    if isinstance(value, dict):
        if isinstance(value.get("path"), str) and isinstance(value.get("sha256"), str):
            path = Path(value["path"])
            require(path.is_absolute(), f"{label}: descriptor requires an absolute path")
            check(path, value["sha256"], label, value.get("bytes"))
        for key, item in value.items():
            if isinstance(item, (dict, list)):
                record_tree(item, label + ":" + str(key))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            if isinstance(item, (dict, list)):
                record_tree(item, label + ":" + str(index))


def absolute_inputs(document, label):
    for name, expected in document["input_sha256"].items():
        require(Path(name).is_absolute(), label + ": input path must be absolute")
        check(Path(name), expected, label + ":input:" + name)


def type2_catalog():
    result = load("focal-fourspace-type2-catalog.json")
    producer = WORK / "focal_fourspace_type2_catalog.py"
    certificate = DATA / "focal-fourspace-type2-catalog.json"
    canonical = DATA / "focal-fourspace-completion-catalog.json"
    verifier = WORK / "focal_fourspace_type2_directcheck.py"
    check(producer, result["source_sha256"], "type2:source")
    check(canonical, result["section_input_sha256"], "type2:canonical-input")
    require(result["complete"] and result["support_catalog_complete"] and result["weighted_count_complete"], "type2: saved catalog completed")
    require(result["status"] == "TYPE2_SUPPORT_AND_WEIGHT_CATALOG_COMPLETE_WITH_61_BLOCK_WITNESS", "type2: saved catalog status")
    require(result["counts_are_for_labeled_quotient_directions"] and result["full_design_completion_is_not_asserted"], "type2: labeled-direction count and non-global boundary")
    review = load("focal-fourspace-type2-directcheck.json")
    for phase in ("bound_sha256_before", "bound_sha256_after"):
        for name, path in (("producer", producer), ("certificate", certificate), ("canonical", canonical)):
            check(path, review[phase][name], "type2-review:" + phase + ":" + name)
    require(review["bound_sha256_before"] == review["bound_sha256_after"], "type2: saved input bindings unchanged")
    check(verifier, review["verifier_sha256"], "type2-review:source")
    require(review["complete"] and review["status"] == "PASS_INDEPENDENT_TYPE2_CERTIFICATE_AUDIT", "type2: saved independent audit completed")
    require(review["full_design_completion_is_not_asserted"] and review["scope"] == "Fixed canonical 45-section and sixteen added type2 blocks only", "type2: fixed-section audit scope")
    require(review["four_labeled_direction_extension_count"] == 33_772_224_675_840 and review["four_labeled_direction_extension_count_decimal"] == "33772224675840", "type2: saved labeled count metadata")
    require(review["witness_blocks"] == 61 and review["witness_distinct_lines"] == 427 and review["residual_J_lines_used_once"] == 16, "type2: saved local witness metadata")
    run_path = DATA / "focal-fourspace-type2-directcheck-run.json"
    run = load(run_path)
    check(verifier, run["verifier_sha256"], "type2-run:verifier")
    require(run["audit_output"] == "focal-fourspace-type2-directcheck.json", "type2: audit output basename")
    check(DATA / run["audit_output"], run["audit_sha256"], "type2-run:audit")
    check(run_path, "aced414f4115a6b1aae7620c2821fcbbac743501b5ad94c19b6d5cbfdc03069c", "type2-run:frozen-hash-recorded-in-type2-md")
    require(run["status_after_audit_write"] == "PASS" and run["exit_code_after_audit_write"] == 0 and run["within_budget"], "type2: saved audit-write stage accepted")
    require(run["acceptance_requires"] == "Actual exit 0 and final stdout final_within_budget true and final_exit_code 0", "type2: preserve final-stdout acceptance boundary")


def frozen_pure_notes():
    for name, expected in (
        ("focal-fourspace-linear-third-column.md", "4d9f0ffb8cf190e3b0e5c87bb708adb406ee0db015a240b4b4a727f276da8199"),
        ("focal-fourspace-nonlinear-extension.md", "8d0b517ca9a1a6a846a37963e2796407c4d1d8002289e999662261ef98571f61"),
        ("odd-cover-unselected-local-colour.md", "7c61f94d9125349d0525386e9c369d232e292ab72284bf665f013f4e185ab037"),
        ("focal-fourspace-linear-rigidity.md", "b70b8a63171542f62a8bc04d69b402c2274be30978e5dbd3668fa033e78b0b57"),
        ("nonspanning-boundary-structure.md", "f79619b868bfc8f8d290feaf2d9854e5b5566303aa5aee380b62042ea779f231"),
    ):
        path = WORK / name
        require(path.resolve() in LISTED, "Frozen pure note must be in manifest: " + name)
        check(path, expected, "frozen-pure-note:" + name)


def trivial_component():
    stem = "fourflat-multiplier-trivial"
    producer = WORK / "fourflat_multiplier_trivial.py"
    verifier = WORK / "fourflat_multiplier_trivial_verify.py"
    result = load(stem + ".json")
    review = load(stem + ".verification.json")
    check(producer, result["source_sha256"], "trivial:source")
    check(producer, review["producer_source_sha256"], "trivial-review:producer-source")
    check(DATA / (stem + ".json"), review["producer_record_sha256"], "trivial-review:producer-record")
    check(verifier, review["verification_source_sha256"], "trivial-review:source")
    for label, document in (("trivial", result), ("trivial-review", review)):
        for field, directory in (("input_sha256", DATA), ("dependency_sha256", WORK)):
            for name, expected in document[field].items():
                check(directory / name, expected, label + ":" + field + ":" + name)
    require(result["complete"] and result["R1_not_in_old_full_function_space_certified"] and result["status"] == "certified nonmember of the projected old full function space", "trivial: saved full-function separation")
    require(result["old_projected_evaluation_rank"] == 1655 and result["source_count"] == 1920, "trivial: producer-reported evaluation rank and source count")
    require(review["complete"] and review["status"] == "independent full-source separation certificate verified", "trivial: saved independent complete separation review")
    require(review["dual_support_size"] == 793 and review["verified_projected_sources"] == 1920 and review["verified_target_terms"] == 765, "trivial: saved dual support and source replay counts")
    require(review["all_source_dual_values_zero"] and review["target_dual_value"] == 1, "trivial: saved separation values")
    require(review["conclusion_scope"] == "e1 R1 is outside e1 O, hence R1 is outside O. Evaluation rank is not independently recomputed; no cubic-symbol or degree-fall claim.", "trivial: precise function-space boundary")
    require(result["projected_matrix_sha256"] == result["direct_projected_matrix_sha256"] == review["projected_matrix_sha256"], "trivial: saved in-memory matrix digest agreement")
    require(result["target_evaluation_sha256"] == review["target_evaluation_sha256"], "trivial: saved in-memory target digest agreement")
    for suffix, source_path, result_path, expected_status in (
        (".execution.json", producer, DATA / (stem + ".json"), result["status"]),
        (".verification.execution.json", verifier, DATA / (stem + ".verification.json"), review["status"]),
    ):
        execution = load(stem + suffix)
        check(source_path, execution["source_sha256"], "trivial-execution:" + suffix + ":source")
        check(result_path, execution["result_sha256"], "trivial-execution:" + suffix + ":result")
        require(execution["exit_code"] == 0 and execution["stdout"]["complete"] and execution["stdout"]["within_budget"] and execution["stdout"]["status"] == expected_status, "trivial: saved completed execution " + suffix)
    for path, expected in (
        (WORK / (stem + ".md"), "dc67a8cfdffa630c63b11eb678a5a80057ebdf3a4aeb61bfac396cfe6f355c43"),
        (WORK / (stem + "-review.md"), "8c0ff339891c0a8e627de5be741737104cab2bbfd044b15bc332cba3b5740169"),
        (producer, "ead90589ee8952ae3e62ee5ad2b291e34d42c995b6eb3cca1414faf679ab6c71"),
        (verifier, "3af0aa338e17eef5a99e9a492730c72bc6303e19912ebdb927861a22c53f45e5"),
        (DATA / (stem + ".json"), "8b3bc9a3d558158e7a03f13aebecfca06d39b232e9c632316ecd846c0b3b8d33"),
        (DATA / (stem + ".execution.json"), "334ee297a4bf21223764d3f1a936e04895c159b9cef775ca386ab5749b38e948"),
        (DATA / (stem + ".verification.json"), "a0523ec02a114f8d34f1464fa511e5985b488221c9bf813c448850548e8651bd"),
        (DATA / (stem + ".verification.execution.json"), "fc73bb3d6aaed3f12ad0afd89819278e232d824e15e9647cf7d4ac0649085b38"),
    ):
        require(path.resolve() in LISTED, "Frozen trivial artifact must be in manifest: " + str(path))
        check(path, expected, "trivial:frozen-parent-binding:" + path.name)


def expanded_family():
    stem = "odd-cover-unselected-expanded-family"
    result = load(stem + ".json")
    claim = load(stem + ".started.json")
    for label, document in (("expanded", result), ("expanded-claim", claim)):
        check(WORK / (stem + ".py"), document["source_sha256"], label + ":source")
        absolute_inputs(document, label)
    check(DATA / (stem + ".started.json"), result["claim_sha256"], "expanded:claim")
    require(result["diagnostic_complete"] and result["compatibility_graph_complete"] and result["variant_enumeration_complete"] and result["planned_structure_refuted"], "expanded: saved completed graph diagnostic")
    require(result["all_original_compatibility_entries_checked"] == 86016, "expanded: saved original graph count")
    require(not any(result[field] for field in ("algebra_reduction_complete", "normalized_linear_system_complete", "tuple_enumeration_complete", "g_classification_complete", "gl_classification_complete")), "expanded: later stages did not complete")
    review_stem = stem + "-result-review"
    review = load(review_stem + ".json")
    review_claim = load(review_stem + ".started.json")
    for label, document in (("expanded-review", review), ("expanded-review-claim", review_claim)):
        check(DATA / (review_stem + ".py"), document["source_sha256"], label + ":source")
        absolute_inputs(document, label)
    record_tree(review, "expanded-review")
    check(DATA / (review_stem + ".started.json"), review["claim_sha256"], "expanded-review:claim")
    require(review["verdict"] == "PASS" and review["audit_complete"] and review["all_21_full_graphs_verified"] and review["all_84_quadrant_statistics_complete"], "expanded: saved independent graph review")
    require(review["original_geometry_compatibility_entries_checked"] == 86016 and review["quadrant_pair_count_histogram"] == {"128": 7, "256": 42, "384": 35}, "expanded: saved complete quadrant count metadata")
    require(not review["global_nonexistence_claimed"] and not review["new_extendibility_claimed"] and not review["producer_classification_started"], "expanded: no new classification or extension claim")
    for current_stem, source_path in ((stem, WORK / (stem + ".py")), (review_stem, DATA / (review_stem + ".py"))):
        execution = load(current_stem + ".execution.json")
        for field, path in (("source_sha256", source_path), ("result_sha256", DATA / (current_stem + ".json")), ("claim_sha256", DATA / (current_stem + ".started.json"))):
            check(path, execution[field], "expanded-execution:" + current_stem + ":" + field)
        stdout = execution["stdout_json"]
        require(execution["exit_code"] == 0 and stdout["exit_code"] == 0 and stdout["complete"] and stdout["within_budget"], "expanded: saved bounded execution " + current_stem)
        output_hash_field = "result_sha256" if current_stem == stem else "output_sha256"
        check(DATA / (current_stem + ".json"), stdout[output_hash_field], "expanded-execution:stdout-result:" + current_stem)
    check(WORK / (stem + ".md"), "60db4c5fa723f24b78d5846e7c4957a08fd3eba9fd0393d2caf0e5ea13978394", "expanded:frozen-main-note")


def fractional_failure():
    stem = "odd-cover-unselected-fractional"
    preparer = WORK / "odd_cover_unselected_fractional_prepare.py"
    runner = WORK / "odd_cover_unselected_fractional_run.py"
    geometry = DATA / "odd-cover-unselected-completion.geometry.json"
    prepared = load(stem + ".prepare.json")
    prepare_claim = load(stem + ".prepare.started.json")
    for label, document in (("fractional-prepare", prepared), ("fractional-prepare-claim", prepare_claim)):
        check(preparer, document["source_sha256"], label + ":source")
        require(Path(document["input_path"]).resolve() == geometry.resolve(), label + ": frozen geometry path")
        check(geometry, document["input_sha256"], label + ":geometry")
        require(document["fractional_feasibility"] is None and document["lp_solver_invocations"] == 0 and not document["elimination_performed"] and not document["ambient_candidate_enumeration_performed"], label + ": preparation only")
    check(DATA / (stem + ".prepare.started.json"), prepared["claim_sha256"], "fractional-prepare:claim")
    for field, suffix in (("quotient", ".quotient.json"), ("lp", ".lp")):
        path = DATA / (stem + suffix)
        require(Path(prepared[field + "_path"]).resolve() == path.resolve(), "fractional-prepare: " + field + " path")
        check(path, prepared[field + "_sha256"], "fractional-prepare:" + field)
    require(prepared["complete"] and prepared["quotient_prepared"] and prepared["original_incidence_verified"] and prepared["all_original_rows_recover_quotient"] and prepared["status"] == "PREPARED quotient only; fractional feasibility undecided", "fractional: quotient preparation completed")
    require(not prepare_claim["complete"] and not prepare_claim["quotient_prepared"], "fractional: initial preparation snapshot")
    quotient = load(stem + ".quotient.json")
    check(geometry, quotient["input_sha256"], "fractional-quotient:geometry")
    require(quotient["row_count"] == 264 and quotient["column_count"] == 272 and quotient["original_row_count"] == 1848 and quotient["matrix_nonzero_entry_count"] == 1879, "fractional: saved quotient dimensions only")
    require(quotient["scope"] == "Nonnegative rational exact cover of the frozen 119-block residual model; no integrality or symmetry assumption on the original fractional problem", "fractional: exact scope")
    preparation = load(stem + ".prepare.execution.json")
    for field, path in (("source_sha256", preparer), ("quotient_sha256", DATA / (stem + ".quotient.json")), ("lp_sha256", DATA / (stem + ".lp")), ("prepare_claim_sha256", DATA / (stem + ".prepare.started.json")), ("prepare_report_sha256", DATA / (stem + ".prepare.json"))):
        check(path, preparation[field], "fractional-preparation-execution:" + field)
    require(preparation["preparation_invocations"] == 1 and not preparation["repeated_execution"] and preparation["exit_code"] == 0 and preparation["complete"] and preparation["lp_solver_invocations"] == 0 and preparation["fractional_feasibility"] is None, "fractional: unique completed preparation")
    require(preparation["cpu_seconds_after_write"] < 1 and preparation["peak_rss_bytes_after_write"] < 100_000_000, "fractional: saved postwrite preparation resources")
    run = load(stem + ".run.json")
    run_claim = load(stem + ".run.started.json")
    worker_claim = load(stem + ".worker.started.json")
    for label, document in (("fractional-run", run), ("fractional-run-claim", run_claim), ("fractional-worker-claim", worker_claim)):
        check(runner, document["source_sha256"], label + ":source")
        for name, expected in document["input_sha256"].items():
            directory = WORK if name.endswith(".py") else DATA
            check(directory / name, expected, label + ":input:" + name)
        require(not document["complete"] and document["fractional_feasibility"] is None and document["requires_independent_original_check"], label + ": no accepted feasibility result")
    check(DATA / (stem + ".run.started.json"), worker_claim["parent_claim_sha256"], "fractional-worker-claim:parent")
    require(worker_claim["primal_solve_calls"] == worker_claim["dual_solve_calls"] == 0 and worker_claim["native_statuses"] == {}, "fractional: initial worker snapshot")
    require(run["status"] == "UNDECIDED: incomplete bounded attempt" and run["worker_exit_code"] == -24 and run["worker_reaped"] and run["external_stop_reason"] is None and run["budget_observation_passed"], "fractional: recorded incomplete bounded stop")
    execution = load(stem + ".run.execution.json")
    check(runner, execution["source_sha256"], "fractional-run-execution:source")
    check(DATA / (stem + ".run.json"), execution["run_sha256"], "fractional-run-execution:run")
    require(execution["artifact_sha256"] == run["artifact_sha256"], "fractional: same saved artifacts")
    require(set(run["artifact_sha256"]) == {stem + suffix for suffix in (".run.started.json", ".worker.started.json", ".solve.log")}, "fractional: only three produced dependent artifacts")
    for label, document in (("fractional-run", run), ("fractional-run-execution", execution)):
        for name, expected in document["artifact_sha256"].items():
            check(DATA / name, expected, label + ":artifact:" + name)
    require(execution["exit_code"] == 2 and execution["invocations"] == 1 and not execution["repeated_execution"] and execution["worker_exit_code"] == -24 and execution["worker_exit_signal"] == "SIGXCPU" and execution["worker_reaped"] and execution["external_stop_reason"] is None, "fractional: unique observed process stop")
    require(execution["observed_primal_solve_started"] and not any(execution[field] for field in ("observed_primal_solve_completed", "dual_solve_started", "candidate_produced", "worker_result_produced", "independent_fraction_review_executed")) and execution["fractional_feasibility"] is None, "fractional: incomplete primal and no conditional follow-up")
    stdout = execution["stdout"]
    require(stdout["status"] == run["status"] and not stdout["complete"] and stdout["final_budget_observation_passed"], "fractional: final budget pass is not mathematical completion")
    require(stdout["combined_cpu_seconds_after_report_write"] <= 5 and stdout["combined_peak_rss_upper_bound_bytes_after_report_write"] <= 300_000_000 and stdout["wall_seconds_after_report_write"] <= 8, "fractional: saved postwrite combined resources")
    log_path = DATA / (stem + ".solve.log")
    require(log_path.resolve() in LISTED, "fractional: saved log must be listed")
    log = [json.loads(line) for line in log_path.read_text().splitlines() if line.strip()]
    require([item["phase"] for item in log] == ["ppl_import_started", "ppl_import_completed", "primal_solve_started"], "fractional: saved phase log has no solver completion")
    check(WORK / "odd_cover_unselected_fractional_review.py", "26198560b1813472f40dd46b1e4a1f21c68738f8fbb016187bc41b7b6947b8fb", "fractional: frozen unexecuted independent checker")
    for suffix in (".candidate.json", ".worker.json", ".review.started.json", ".review.json"):
        path = DATA / (stem + suffix)
        require(path.resolve() not in LISTED and not path.exists(), "fractional: expected absent artifact: " + str(path))
        EXPECTED_ABSENCES.append({"path": str(path), "absent": True, "reason": "The unique bounded primal attempt returned no candidate; no independent Fraction review ran"})
    for directory, name, expected in (
        (WORK, stem + ".md", "5a596474e73cb4b6c9088830a2627565400ae9e479531a3d7d79d694ae95fede"),
        (WORK, "odd_cover_unselected_fractional_prepare.py", "4ee8192037277a11eb2c92fea2157d0bde14a8b554e434c490d153705ae74c48"),
        (WORK, "odd_cover_unselected_fractional_run.py", "4219261eb4e6edbb146b152ad7b47a077c2dd5cd8de5200ddde32afab5de20d3"),
        (WORK, "odd_cover_unselected_fractional_review.py", "26198560b1813472f40dd46b1e4a1f21c68738f8fbb016187bc41b7b6947b8fb"),
        (DATA, stem + ".prepare.started.json", "87f7890d908ed68ef88f2db46cf119e25c971539e19cb7ad6c2e5cb755274dc5"),
        (DATA, stem + ".quotient.json", "aa867b2be054dc8de649949c209a3f33fdf13b714dfd0f6d7cfbd2567da27933"),
        (DATA, stem + ".lp", "934e8b1a055ce70e44a251e82ed308ffd61efdb8694075ede77dff85970b220e"),
        (DATA, stem + ".prepare.json", "e28c689c42006aa77faee35441e3463a22364a5fd0be14d275b00f284408bee1"),
        (DATA, stem + ".prepare.execution.json", "9e951b98c9f374c24ca63e86dcbb63cce2a3e6f3150d6092ca93fa7ffda34679"),
        (DATA, stem + ".run.started.json", "eb175094d8617f9a80888d11d89b95371da82d0e34058c7caa68ad5b462d910d"),
        (DATA, stem + ".worker.started.json", "81907a1eaad33ffdb15bc36cdaf237415c1e46adef328bceb3c3913f3465480f"),
        (DATA, stem + ".solve.log", "00eab30636bc98fbfaf6bdea0317101ee990743ec81ee29016833a0c89e0061b"),
        (DATA, stem + ".run.json", "52c4789d3bcea5460abe7ca49afa7964918fb2eff7a72db40818c5500ebc19ec"),
        (DATA, stem + ".run.execution.json", "5a0e871900155011519528665d4152b20a6278ad9c161076a4952ff433077bc5"),
    ):
        path = directory / name
        require(path.resolve() in LISTED, "Frozen fractional artifact must be in manifest: " + name)
        check(path, expected, "fractional:frozen-author-binding:" + name)


def prose_only(text):
    result, fence, display = [], None, False
    for line in text.splitlines():
        stripped = line.lstrip()
        match = re.match(r"(`{3,}|~{3,})", stripped)
        if match:
            token = match[1]
            if fence is None:
                fence = token[0], len(token)
            elif token[0] == fence[0] and len(token) >= fence[1]:
                fence = None
            continue
        if fence is not None:
            continue
        if stripped in (r"\[", "$$"):
            display = not display if stripped == "$$" else True
            continue
        if stripped == r"\]":
            display = False
            continue
        if not display:
            result.append(line)
    text = re.sub(r"<!--.*?-->", "", "\n".join(result), flags=re.S)
    text = re.sub(r"(`+).*?\1", "", text)
    return re.sub(r"\\\(.*?\\\)", "", text)


def destination(text, start):
    while start < len(text) and text[start].isspace():
        start += 1
    if start < len(text) and text[start] == "<":
        end = text.find(">", start + 1)
        return text[start + 1:end] if end >= 0 else ""
    result, depth, index = [], 0, start
    while index < len(text):
        char = text[index]
        if char == "\\" and index + 1 < len(text):
            index += 1
            result.append(text[index])
        elif char.isspace() or (char == ")" and depth == 0):
            break
        else:
            depth += int(char == "(") - int(char == ")")
            result.append(char)
        index += 1
    return "".join(result)


def markdown_links(path):
    text = prose_only(path.read_text())
    starts = [match.end() for match in re.finditer(r"!?\[[^\]\n]*\]\(", text)]
    starts.extend(match.end() for match in re.finditer(r"^\s{0,3}\[(?!\^)[^\]\n]+\]:\s*", text, re.M))
    result = []
    for start in starts:
        link = destination(text, start)
        parsed = urlsplit(link)
        if parsed.scheme or link.startswith("#") or not parsed.path:
            continue
        target = (path.parent / unquote(parsed.path)).resolve()
        require(target.exists(), f"Missing local link: {path}: {link}")
        result.append({"source": str(path.relative_to(ROOT)), "destination": link, "target": str(target)})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paths", type=Path, required=True)
    parser.add_argument("--expected-count", type=int, required=True)
    args = parser.parse_args()
    if OUTPUT.exists():
        raise FileExistsError("One integration report already exists; no automatic repeat")
    resource.setrlimit(resource.RLIMIT_CPU, (1, 1))
    signal.signal(signal.SIGPROF, lambda *_: (_ for _ in ()).throw(BudgetStop("0.90 CPU-second guard reached")))
    signal.setitimer(signal.ITIMER_PROF, max(0.001, 0.90 - process_time()))
    report = {"status": "INCOMPLETE", "scope": "Static integration of only the frozen focal/lift batch; no mathematical result recomputed",
              "created_utc": datetime.now(timezone.utc).isoformat(), "source_path": str(SELF),
              "batch_paths": [], "python_syntax_paths": [], "json_syntax_paths": [],
              "markdown_paths": [], "local_markdown_links": [], "hash_checks": CHECKS,
              "issues": ISSUES, "check_invocations": 1, "subprocesses_started": 0,
              "project_modules_imported": [], "solver_invocations": 0, "checker_invocations": 0,
              "geometry_or_matrix_computation_performed": False, "proof_reverified": False,
              "global_nonexistence_claimed": False,
              "expected_absent_artifacts": EXPECTED_ABSENCES,
              "type2_run_record_boundary": "The directcheck-run JSON records only the stage after writing the audit. Final process exit and post-all-write stdout are described in the frozen type2 Markdown, not independently recaptured by this integration check",
              "result_scope_boundaries": [
                  "The mature type2 catalog provides necessary completion constraints and saved local witnesses, not a complete seven-dimensional design",
                  "The map-domain formulas determine degree three and the complete two-dimensional translation stabilizer; arbitrary third-column completion remains unresolved",
                  "The trace theory formulates the original C9/X510 full-function membership problem; it is not itself a computed membership certificate",
                  "The independent trivial-component separation establishes a new full-function direction; the resulting 310-direction increment does not assert 310 new cubic-symbol directions",
                  "Extra local lifts and the complete local quadratic model do not establish cross-point compatibility or a complete 383-block odd cover",
                  "The 8192 local-colour branches are a pure reduction and have not been enumerated by this integration",
                  "The expanded-family audit certifies all 21 compatibility graphs and 84 quadrant counts; its later algebra and classification stages did not run to completion",
                  "The sole fractional LP attempt ended undecided after worker CPU termination; a final resource-budget pass does not imply feasibility, infeasibility, or certificate verification",
                  "Any completable linear third column over the fixed canonical 45-section must give a 256-word MRD formula; every non-MRD linear 173-block packing is nonextendible, without requiring symmetry or linearity of later blocks",
                  "Completion of the remaining MRD linear and arbitrary nonlinear third-column branches remains unresolved",
                  "Nonspanning local focal sets have at most 19 points, and at most 18 in the non-beta branch; every six-dimensional section has at least 44 nonfocal points, while the global upper bound of 32 alpha points and lower bound of 95 non-alpha points remain unchanged"],
              "only_new_output": str(OUTPUT), "cpu_budget_seconds": 1, "rss_budget_bytes": 150_000_000,
              "resource_measurement_boundary": "JSON measurements precede report serialization; final stdout independently accepts postwrite CPU/RSS and the process exits nonzero if that boundary exceeds budget; RSS is sampled, not an OS hard limit",
              "markdown_policy": "Only listed Markdown local target existence at this snapshot; no fragment or external-link check; later journal/forum appendices remain allowed",
              "non_file_digest_exclusions": ["Type2 support/edge/variable/offset masks and RREF data are mathematical encodings, not file digests; no matrix or geometry digest is regenerated", "Trivial projected_matrix_sha256/direct_projected_matrix_sha256 and target_evaluation_sha256 are in-memory evaluation digests; only saved string equality is checked"]}
    with OUTPUT.open("x") as output:
        try:
            manifest_bytes = args.paths.read_bytes()
            report.update(source_sha256=digest(SELF), input_path_list=str(args.paths.resolve()),
                          input_path_list_sha256=sha256(manifest_bytes).hexdigest())
            names = [line.strip() for line in manifest_bytes.decode().splitlines() if line.strip()]
            require(len(names) == len(set(names)) == args.expected_count, "Frozen manifest count or uniqueness")
            require(all(name.startswith("research/binary-q-fano-plane/") and ".." not in Path(name).parts for name in names), "Only project-relative paths in manifest")
            report["batch_paths"] = names
            LISTED.update((ROOT / name).resolve() for name in names)
            require(OUTPUT.resolve() not in LISTED, "Report must be added to staging after the input manifest is frozen")
            paths = names + ([] if SELF in LISTED else [str(SELF.relative_to(ROOT))])
            for name in paths:
                path = ROOT / name
                require(path.is_file(), "Missing batch path: " + name)
                try:
                    if path.suffix == ".py":
                        ast.parse(path.read_text(), filename=name)
                        report["python_syntax_paths"].append(name)
                    elif path.suffix == ".json":
                        load(path)
                        report["json_syntax_paths"].append(name)
                    elif path.suffix == ".md":
                        report["markdown_paths"].append(name)
                        report["local_markdown_links"].extend(markdown_links(path))
                except Exception as error:
                    ISSUES.append({"path": name, "error": repr(error)})
                guard()
            for name, action in (("type2-catalog", type2_catalog), ("frozen-pure-notes", frozen_pure_notes),
                                 ("trivial-component", trivial_component), ("expanded-family", expanded_family),
                                 ("fractional-failure", fractional_failure)):
                try:
                    action()
                except Exception as error:
                    ISSUES.append({"group": name, "error": repr(error)})
            require(args.paths.read_bytes() == manifest_bytes, "Manifest changed during the check")
            report["status"] = "PASS: syntax, JSON, listed local links, and frozen evidence bindings" if not ISSUES else "FAIL: integration issues recorded"
        except BudgetStop as error:
            report.update(status="INCOMPLETE: integration budget stop", budget_stop=str(error))
        except Exception as error:
            ISSUES.append({"group": "integration", "error": repr(error)})
            report["status"] = "FAIL: integration issues recorded"
        finally:
            signal.setitimer(signal.ITIMER_PROF, 0)
            report.update(cpu_seconds_before_report_serialization=process_time(), peak_rss_bytes=rss(),
                          unique_files_stream_hashed=len(HASH_CACHE), batch_path_count=len(report["batch_paths"]),
                          checked_utc=datetime.now(timezone.utc).isoformat())
            json.dump(report, output, indent=2)
            output.write("\n")
    final_cpu, final_rss = process_time(), rss()
    within_budget = final_cpu <= 1 and final_rss <= 150_000_000
    complete = report["status"].startswith("PASS:") and within_budget
    print(json.dumps({"status": report["status"] if within_budget else "INCOMPLETE: postwrite resource budget exceeded",
                      "complete": complete, "within_budget": within_budget, "report_status": report["status"],
                      "python": len(report["python_syntax_paths"]),
                      "json": len(report["json_syntax_paths"]), "markdown": len(report["markdown_paths"]),
                      "links": len(report["local_markdown_links"]), "hash_checks": len(CHECKS),
                      "issues": ISSUES, "cpu_seconds": final_cpu, "peak_rss_bytes": final_rss, "report": str(OUTPUT)}, indent=2))
    raise SystemExit(0 if complete else 1)


if __name__ == "__main__":
    main()
