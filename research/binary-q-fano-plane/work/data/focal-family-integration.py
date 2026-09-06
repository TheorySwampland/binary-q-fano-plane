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
OUTPUT = DATA / "focal-family-integration.json"
HASH_CACHE = {}
JSON_CACHE = {}
CHECKS = []
ISSUES = []
LISTED = set()


class BudgetStop(BaseException):
    pass


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rss():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)


def guard():
    if rss() >= 95_000_000:
        raise BudgetStop("95 MB sampled RSS guard reached")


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


def parity_layer():
    stem = "odd-cover-unselected-parity"
    result = load(stem + ".json")
    claim = load(stem + ".started.json")
    for label, document in (("parity", result), ("parity-claim", claim)):
        check(WORK / "odd_cover_unselected_parity.py", document["source_sha256"], label + ":source")
        require(Path(document["input_path"]).is_absolute(), label + ": absolute geometry input")
        check(Path(document["input_path"]), document["input_sha256"], label + ":geometry")
    check(DATA / (stem + ".started.json"), result["claim_sha256"], "parity:claim")
    require(result["complete"] and result["certificate_directly_verified"] and not result["parity_inconsistent"], "parity: saved consistent result")
    require(result["status"] == "CONSISTENT parity relaxation; integer exact cover remains independently UNSAT", "parity: relaxation scope")
    review = load(stem + ".review.json")
    review_claim = load(stem + ".review.started.json")
    for label, document in (("parity-review", review), ("parity-review-claim", review_claim)):
        check(WORK / "odd_cover_unselected_parity_review.py", document["checker_sha256"], label + ":source")
        for name, expected in document["frozen_inputs"].items():
            require(Path(name).is_absolute(), label + ": absolute frozen input")
            check(Path(name), expected, label + ":input:" + name)
    check(DATA / (stem + ".review.started.json"), review["review_claim_sha256"], "parity-review:claim")
    require(review["complete"] and review["directly_verified_parity_solution"] and review["all_original_rows_odd"], "parity: saved direct readback")
    require(review["selected_variable_count"] == 664 and review["verified_row_count"] == 1848, "parity: saved witness counts")
    require(not review["selected_assignment_is_exact_cover"] and not review["rank_independently_recomputed"], "parity: exact-cover and rank boundaries")
    execution = load(stem + ".review.execution.json")
    for field, path in (("checker_sha256", WORK / "odd_cover_unselected_parity_review.py"),
                        ("review_claim_sha256", DATA / (stem + ".review.started.json")),
                        ("review_report_sha256", DATA / (stem + ".review.json"))):
        check(path, execution[field], "parity-review-execution:" + field)
    require(execution["checker_invocations"] == 1 and not execution["repeated_execution"], "parity: unique recorded checker")
    require(execution["checker_stdout_complete"] and execution["checker_stdout_status"] == review["status"], "parity: completed mathematical stdout")
    require(execution["wrapper_exit_code"] == 1 and execution["checker_exit_code_directly_captured"] is None and not execution["wrapper_statistics_complete"], "parity: preserve failed timing-wrapper boundary")


def linear_extension():
    stem = "focal-fourspace-linear-extension"
    result = load(stem + ".json")
    check(WORK / "focal_fourspace_linear_extension.py", result["source_sha256"], "F16:source")
    require(result["input"]["path"] == "data/focal-fourspace-completion-catalog.json", "F16: canonical input path")
    check(WORK / result["input"]["path"], result["input"]["sha256"], "F16:catalog")
    check(WORK / "focal_fourspace_completion_catalog.py", result["input"]["canonical_source_sha256"], "F16:catalog-source")
    require(result["status"] == "FIXED_173_PACKING_HAS_EXTENSION_OBSTRUCTION", "F16: fixed-packing result")
    require(result["scope"] == "one canonical 45 witness, fixed F16 coordinates, fixed 128 graph blocks", "F16: fixed scope")
    require(result["all_six_plane_models_complete"] and result["all_6144_eligible_proposals_examined"], "F16: saved diagnostic completeness")
    require(not result["solver_called"] and not result["full_design_constructed"] and not result["new_type2_blocks_selected"], "F16: no global or solver claim")
    review = load(stem + "-directcheck.json")
    for field, path in (("certificate_sha256", DATA / (stem + ".json")),
                        ("canonical_input_sha256", DATA / "focal-fourspace-completion-catalog.json"),
                        ("frozen_source_sha256", WORK / "focal_fourspace_linear_extension.py"),
                        ("verifier_sha256", WORK / "focal_fourspace_linear_extension_directcheck.py")):
        check(path, review[field], "F16-review:" + field)
    require(review["status"] == "PASS_SAVED_CERTIFICATE_DIRECT_READBACK" and review["within_budget"], "F16: saved direct readback")
    require(review["packing_blocks"] == 173 and review["distinct_covered_lines"] == 1211 and review["verified_zero_graph_rows"] == 240, "F16: saved packing and obstruction counts")


def cubic_residue():
    stem = "fourflat-multiplier-residue"
    result = load(stem + ".json")
    check(WORK / "fourflat_multiplier_residue.py", result["frozen_source_sha256"], "residue:source")
    for field, directory in (("dependency_sha256", WORK), ("input_sha256", DATA), ("inherited_input_sha256", DATA)):
        for name, expected in result[field].items():
            check(directory / name, expected, "residue:" + field + ":" + name)
    require(result["status"] == "degree exactly three for this fixed invariant representative", "residue: saved exact degree")
    require(result["scope"] == "Original C9 SEEDS[0] section and X510; one explicit 85-term representative only.", "residue: old-section representative scope")
    review = load(stem + ".verification.json")
    for field, path in (("verification_source_sha256", WORK / "fourflat_multiplier_residue_verify.py"),
                        ("producer_source_sha256", WORK / "fourflat_multiplier_residue.py"),
                        ("producer_record_sha256", DATA / (stem + ".json"))):
        check(path, review[field], "residue-review:" + field)
    for field, directory in (("dependency_sha256", WORK), ("input_sha256", DATA)):
        for name, expected in review[field].items():
            check(directory / name, expected, "residue-review:" + field + ":" + name)
    require(review["complete"] and review["status"] == "independent single-cube verification passed", "residue: saved direct cube review")
    require(review["conclusion_scope"] == "Fixed R1 has degree exactly three on X510; membership modulo old invariant cubics remains untested.", "residue: untested ideal-membership boundary")


def isomorphism():
    result = load("focal-fourspace-isomorphism-review.json")
    check(WORK / "focal_fourspace_isomorphism_check.py", result["source_sha256"], "isomorphism:source", result["source_bytes"])
    check(DATA / "focal-fourspace-completion-catalog.json", result["input_sha256"], "isomorphism:catalog", result["input_bytes"])
    check(DATA / "focal-fourspace-completion-catalog.json", result["expected_frozen_input_sha256"], "isomorphism:expected-catalog")
    check(WORK / "focal_fourspace_completion_catalog.py", result["catalog_source_sha256_recorded"], "isomorphism:catalog-source")
    require(result["complete"] and result["state_action_check_complete"] and result["status"] == "verified", "isomorphism: saved action completed")
    require(result["state_count"] == 144 and result["orbit_count"] == 5 and sorted(result["orbit_sizes"]) == [12, 12, 24, 48, 48], "isomorphism: saved finite orbit metadata")
    require(result["full_GL_class_count_claimed_by_this_program"] is False, "isomorphism: full GL lift requires separate theory")
    audit = load("focal-fourspace-isomorphism-audit.json")
    check(WORK / "focal_fourspace_isomorphism_audit.py", audit["source_sha256"], "isomorphism-audit:source", audit["source_bytes"])
    record_tree(audit["inputs"], "isomorphism-audit:inputs")
    check(WORK / "focal_fourspace_isomorphism_check.py", audit["recorded_action_producer_source_sha256"], "isomorphism-audit:action-source")
    check(WORK / "focal_fourspace_completion_catalog.py", audit["recorded_catalog_producer_source_sha256"], "isomorphism-audit:catalog-source")
    require(audit["complete"] and audit["status"] == "verified", "isomorphism: saved independent coordinate audit")
    require(audit["matrix_group"]["order"] == 384 and audit["orbit_count"] == 5 and audit["orbit_sizes"] == [12, 12, 24, 48, 48], "isomorphism: saved audited group and orbit counts")
    require(audit["point_star_records_verified"] == 315 and audit["star_span_rank_counts"] == {"5": 75, "6": 240}, "isomorphism: saved representative star audit")


def family():
    stem = "odd-cover-unselected-family-algebra"
    result = load(stem + ".json")
    claim = load(stem + ".started.json")
    execution = load(stem + ".execution.json")
    for label, document in (("family", result), ("family-claim", claim)):
        check(WORK / (stem + ".py"), document["source_sha256"], label + ":source")
        absolute_inputs(document, label)
    check(DATA / (stem + ".started.json"), result["claim_sha256"], "family:claim")
    for field, path in (("source_sha256", WORK / (stem + ".py")), ("result_sha256", DATA / (stem + ".json")),
                        ("claim_sha256", DATA / (stem + ".started.json"))):
        check(path, execution[field], "family-execution:" + field)
    for field in ("affine_relations_complete", "normalized_linear_system_complete", "tuple_enumeration_complete",
                  "gl_classification_complete", "diagnostic_complete"):
        require(result[field] is True and execution["stdout_json"][field] is True, "family: saved completed phase " + field)
    require(execution["exit_code"] == 0 and execution["stdout_json"]["complete"] and execution["stdout_json"]["within_budget"], "family: saved complete bounded execution")
    require(result["all_compatible_tuple_count"] == 64 and result["compatible_normalized_tuple_count"] == 2 and result["gl_class_count"] == 1, "family: saved classification metadata")
    review_stem = stem + "-result-review"
    review = load(review_stem + ".json")
    review_claim = load(review_stem + ".started.json")
    for label, document in (("family-review", review), ("family-review-claim", review_claim)):
        check(DATA / (review_stem + ".py"), document["source_sha256"], label + ":source")
        absolute_inputs(document, label)
    record_tree(review, "family-review")
    require(review["verdict"] == "PASS" and review["audit_complete"], "family: saved independent review completed")
    require(review["H_orbit_count"] == 1 and review["H_orbit_size"] == review["all_compatible_tuple_count"] == 64 and review["family_GL_class_count"] == 1, "family: saved H-orbit classification")
    require(review["prior_seed_checked_UNSAT_bound"] and review["fixed_family_nonextendible"] and not review["global_nonexistence_claimed"], "family: precise transferred exclusion scope")
    review_execution = load(review_stem + ".execution.json")
    for field, path in (("source_sha256", DATA / (review_stem + ".py")),
                        ("result_sha256", DATA / (review_stem + ".json")),
                        ("claim_sha256", DATA / (review_stem + ".started.json"))):
        check(path, review_execution[field], "family-review-execution:" + field)
    stdout = review_execution["stdout_json"]
    check(Path(stdout["output"]), stdout["output_sha256"], "family-review-execution:stdout-output")
    require(review_execution["exit_code"] == 0 and stdout["exit_code"] == 0 and stdout["complete"] and stdout["within_budget"] and stdout["audit_complete"] and stdout["verdict"] == "PASS", "family: saved complete bounded review execution")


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
    report = {"status": "INCOMPLETE", "scope": "Static integration of only the frozen focal/family batch; no mathematical result recomputed",
              "created_utc": datetime.now(timezone.utc).isoformat(), "source_path": str(SELF),
              "batch_paths": [], "python_syntax_paths": [], "json_syntax_paths": [],
              "markdown_paths": [], "local_markdown_links": [], "hash_checks": CHECKS,
              "issues": ISSUES, "check_invocations": 1, "subprocesses_started": 0,
              "project_modules_imported": [], "solver_invocations": 0, "checker_invocations": 0,
              "geometry_or_matrix_computation_performed": False, "proof_reverified": False,
              "global_nonexistence_claimed": False,
              "result_scope_boundaries": [
                  "The frozen 119-seed parity relaxation has an odd cover of weight 664; this is not an integer exact cover",
                  "Only the fixed canonical 45-section plus 128 specified F16 graph blocks gives the nonextendible 173-packing",
                  "Degree three is certified only for the stated 85-term representative on original C9 SEEDS[0]/X510",
                  "Five GL(6,2) classes within the sections having a focal four-space use the separate reviewed stabilizer and uniqueness proofs",
                  "Only the fixed seven complete 32-variant families have 64 legal 119-seeds, one H orbit, and the transferred checked nonextension conclusion"],
              "only_new_output": str(OUTPUT), "cpu_budget_seconds": 1, "rss_budget_bytes": 100_000_000,
              "resource_measurement_boundary": "JSON measurements precede report serialization; final stdout independently accepts postwrite CPU/RSS and the process exits nonzero if that boundary exceeds budget; RSS is sampled, not an OS hard limit",
              "markdown_policy": "Only listed Markdown local target existence at this snapshot; no fragment or external-link check; later journal/forum appendices remain allowed",
              "non_file_digest_exclusions": ["Parity solution and obstruction hex fields are coefficient masks, not file digests", "Residue coefficient and cube hexadecimal fields are saved algebraic values, not file digests"]}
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
            for name, action in (("parity-layer", parity_layer), ("fixed-F16-extension", linear_extension),
                                 ("cubic-residue", cubic_residue), ("focal-isomorphism", isomorphism),
                                 ("fixed-119-family", family)):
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
    within_budget = final_cpu <= 1 and final_rss <= 100_000_000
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
