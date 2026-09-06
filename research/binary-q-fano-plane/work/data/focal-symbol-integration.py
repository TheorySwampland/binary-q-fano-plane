"""One static integration of an explicitly frozen focal/symbol path list.

Read listed syntax, saved metadata, local Markdown targets and file hashes.
No research imports, geometry, matrices, certificates, solvers or Git commands.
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
DATA, WORK = SELF.parent, SELF.parent.parent
ROOT = SELF.parents[4]
OUTPUT = DATA / "focal-symbol-integration.json"
LISTED, HASH_CACHE, JSON_CACHE = set(), {}, {}
CHECKS, EMBEDDED_CHECKS, ISSUES = [], [], []
FROZEN = {
    "alpha-focal-distribution.md": "7aeb176d8fa8f460fd03c03f0c4946203286bff77d0430cae7c0c1b56fccb972",
    "odd-cover-unselected-fourspace-clique.md": "e433825e16ddd3fecf7252d2dc42f264166519996b2ee4afe0348f47c771a35a",
    "nonspanning-nineteen.md": "4df5edb5c26ff5331b21a545c12454dfc0782be3db5833a30bc41d8762e7b86c",
    "focal-fourspace-linear-uniformity.md": "3d6328145c84502e88e0ed09e97ed7c38946b0a03117f0fbce3c1063a9da5694",
    "odd-cover-unselected-expanded-algebra.py": "90a9f6f91e04e5c1f7fd061e60b5ce2e2d11d218f0a48f5974314342bc80d472",
    "odd-cover-unselected-expanded-algebra.md": "c9db2d18cf5d1c56ea67f5be611b1f4f5e8f38727edfed96873d74e73074863b",
    "odd-cover-unselected-expanded-algebra-preparation.md": "4c288469692358f6312b1f2ed3080b9d80850d5d57338e7f48f35a99ef53de55",
    "odd-cover-unselected-expanded-algebra-review.md": "e9c3905b99a29479280e3e7e6184d7ce66830b62072d755a16e50dbb74188333",
    "data/odd-cover-unselected-expanded-algebra.json": "13ce7d147edbcc125d97937fd61d9379152aef454b228f65b55802eb00c70db1",
    "data/odd-cover-unselected-expanded-algebra.started.json": "d6377c4040fa81ad5a053ab7bef5fef35258e61d39a3681e0ab3ae3aa9bf17fd",
    "data/odd-cover-unselected-expanded-algebra.execution.json": "43a2aba742da7dbf32cc4cd5b23357847d22569624f4a6f0097f8c3327718f0d",
    "data/odd-cover-unselected-expanded-algebra-result-review.py": "fba9be5b31192437c16c5231f2c8df828a70c9c009f53dfb65f5df31f316d4d1",
    "data/odd-cover-unselected-expanded-algebra-result-review.json": "40ff6ac026a68734bef70eda7b8e4d4fac58001774ada4460bee2a43a5664194",
    "data/odd-cover-unselected-expanded-algebra-result-review.started.json": "a5894847bcb7344e8c0aebdd256ca7cfd53fe3ac7317c7d2eb5d81b3c32b50ce",
    "data/odd-cover-unselected-expanded-algebra-result-review.execution.json": "112dd54941b6d7c492ef2dca6756f56b171021a6739aaecb708538f4a64c926a",
    "odd-cover-unselected-expanded-algebra-result-review.md": "af3c8d0df06de11c7be110024c33f68c84d1c0e212b7f05986be04d2a2b423fe",
    "fourflat_multiplier_symbol.py": "2c1bf236bae935556cc821d87d35370b99c5adc739d939787b243ef3d1193cb8",
    "fourflat_multiplier_symbol_verify.py": "7db0aa75237feb23c2b5024e81766a6efa059af7a27cab8cba76a3bde56250d8",
    "data/fourflat-multiplier-symbol.json": "25dc3c087ab94ef8579eda081aaffd2422da171868eaaac1c7d78b2b9022dddf",
    "data/fourflat-multiplier-symbol.execution.json": "6e9d2f9d9981f137e963681ceab763b9f047b04c8c469278bfca7cd2e6ee1e48",
    "data/fourflat-multiplier-symbol.verification.json": "0bf95641d420210fae291da3d7ecaf34193ed9da86e38d79403b12ff95840dfb",
    "data/fourflat-multiplier-symbol.verification.execution.json": "9cdc75abd52a94c3ae3a5d126a2753a82e6716a791e9b4a28e402f7067915a53",
    "fourflat-multiplier-symbol.md": "15a41fd7c487a060710db64186bc5bf3494a507872f81a31634c85b0be6dfed2",
    "fourflat-multiplier-symbol-review.md": "dcf9e80e241a48d2846c31101d658f41d3b35aeeee3b1a3cc434c2ec6c612859",
    "data/fourflat-multiplier-symbol.preparation.json": "363fe174d8d02615e13aa5b7f462c4d72d1bbbde544cb92a25ab1f8d8a3e56c8",
}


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


def check(path, expected, label, size=None):
    path = Path(path).resolve()
    actual = digest(path)
    require(actual == expected, label + ": file SHA mismatch at " + str(path))
    if size is not None:
        require(path.stat().st_size == size, label + ": byte-size mismatch")
    CHECKS.append({"label": label, "path": str(path), "sha256": actual, "bytes": path.stat().st_size})


def load(name):
    path = Path(name)
    path = (path if path.is_absolute() else DATA / path).resolve()
    require(path in LISTED, "JSON content must belong to frozen manifest: " + str(path))
    if path not in JSON_CACHE:
        JSON_CACHE[path] = json.loads(path.read_text())
        guard()
    return JSON_CACHE[path]


def absolute_inputs(document, label):
    for name, expected in document["input_sha256"].items():
        require(Path(name).is_absolute(), label + ": absolute input path required")
        check(Path(name), expected, label + ":input:" + name)


def frozen_artifacts():
    canonical = {ROOT / ("research/binary-q-fano-plane/" + name) for name in ("README.md", "output/result.md", "work/journal.md", "work/forum-followup.md")}
    require(LISTED == {(WORK / name).resolve() for name in FROZEN} | canonical | {SELF}, "Manifest must contain exactly the frozen research artifacts, four canonical documents and this source")
    for name, expected in FROZEN.items():
        path = (WORK / name).resolve()
        require(path in LISTED, "Frozen research artifact must be listed: " + name)
        check(path, expected, "author-frozen:" + name)


def expanded_classification():
    stem = "odd-cover-unselected-expanded-algebra"
    review_stem = stem + "-result-review"
    result, claim = load(stem + ".json"), load(stem + ".started.json")
    review, review_claim = load(review_stem + ".json"), load(review_stem + ".started.json")
    for current_stem, source, document, started, expected_inputs in (
        (stem, WORK / (stem + ".py"), result, claim, 7),
        (review_stem, DATA / (review_stem + ".py"), review, review_claim, 11),
    ):
        for label, current in ((current_stem, document), (current_stem + "-claim", started)):
            check(source, current["source_sha256"], label + ":source")
            absolute_inputs(current, label)
            require(current["maximum_attempts"] == 1 and len(current["input_sha256"]) == expected_inputs, label + ": saved scope")
        require(document["input_sha256"] == started["input_sha256"], current_stem + ": claim inputs")
        check(DATA / (current_stem + ".started.json"), document["claim_sha256"], current_stem + ":claim")
    require(all(result[key] for key in ("diagnostic_complete", "input_binding_complete", "input_binding_unchanged_at_end", "saved_parameter_action_complete", "affine_hulls_complete", "normalized_linear_system_complete", "enumeration_gate_passed", "tuple_enumeration_complete", "g_classification_complete", "gl_classification_complete", "old_two_tuple_legal_set_reproduced", "old_exclusion_review_bound")), "expanded: saved complete classification")
    require(result["affine_candidate_count"] == 104 and result["compatible_normalized_tuple_count"] == 6 and result["g_class_count"] == 3 and result["all_compatible_tuple_count"] == 192, "expanded: saved counts")
    require(not result["global_nonexistence_claimed"] and not result["new_extendibility_claimed"], "expanded: no new completion claim")
    require(review["verdict"] == "PASS" and all(review[key] for key in ("audit_complete", "input_binding_complete", "input_binding_unchanged_at_end", "affine_hull_certificate_replay_complete", "all_128_branch_certificates_verified", "all_42_normalizing_witnesses_verified")), "expanded: saved independent acceptance")
    require(review["direct_gray_candidates_verified"] == 104 and review["compatible_normalized_tuple_count"] == 6 and review["family_GL_class_count"] == 3 and review["all_compatible_tuple_count"] == 192, "expanded-review: saved counts")
    require(review["new_class_count"] == 2 and review["previously_excluded_class_count"] == 1 and not review["new_class_extension_evaluated"] and not review["global_nonexistence_claimed"], "expanded-review: new classes unevaluated")
    for label, classes, old_key in (("expanded", result["g_classes"], "identifies_previously_excluded_old_class"), ("expanded-review", review["class_replay"], "previously_excluded_old_class")):
        require(len(classes) == 3 and sum(row[old_key] for row in classes) == 1, label + ": one saved old class")
        require(all(row["extension_status"] == ("Previously excluded old class identified; no exclusion proof rerun" if row[old_key] else "Not evaluated") for row in classes), label + ": completion scope")
    require(set(review["all_bound_artifacts_verified"]) == set(review["input_sha256"]), "expanded-review: artifact binding coverage")
    for name, descriptor in review["all_bound_artifacts_verified"].items():
        require(Path(name).is_absolute(), "expanded-review: absolute artifact key")
        check(Path(name), descriptor["sha256"], "expanded-review:artifact:" + name, descriptor["bytes"])
    for current_stem, source, document, cpu_limit, cpu_key, rss_key, hash_key in (
        (stem, WORK / (stem + ".py"), result, 2, "total_process_cpu_seconds_after_report_write_and_hash", "peak_rss_bytes_after_report_write_and_hash", "result_sha256"),
        (review_stem, DATA / (review_stem + ".py"), review, 1, "postwrite_process_cpu_seconds", "postwrite_peak_rss_bytes", "output_sha256"),
    ):
        execution = load(current_stem + ".execution.json")
        for prefix, path in (("source", source), ("claim", DATA / (current_stem + ".started.json")), ("result", DATA / (current_stem + ".json"))):
            require((ROOT / execution[prefix + "_path"]).resolve() == path.resolve(), current_stem + ": execution path " + prefix)
            check(path, execution[prefix + "_sha256"], current_stem + ":execution:" + prefix)
        stdout = execution["stdout_json"]
        require(execution["invocations"] == 1 and execution["exit_code"] == stdout["exit_code"] == 0 and not execution["source_mutated_after_run"] and stdout["complete"] and stdout["within_budget"], current_stem + ": actual bounded exit")
        check(DATA / (current_stem + ".json"), stdout[hash_key], current_stem + ":stdout-result")
        require(document["total_process_cpu_seconds_before_report_write"] <= stdout[cpu_key] <= cpu_limit and document["peak_rss_bytes_before_report_write"] <= stdout[rss_key] <= 150_000_000, current_stem + ": saved postwrite resources")
        for key, value in stdout.items():
            if key in document:
                require(document[key] == value, current_stem + ": saved stdout agreement: " + key)


def symbol_separation():
    stem = "fourflat-multiplier-symbol"
    producer, verifier = WORK / "fourflat_multiplier_symbol.py", WORK / "fourflat_multiplier_symbol_verify.py"
    result, review = load(stem + ".json"), load(stem + ".verification.json")
    check(producer, result["source_sha256"], "symbol:source")
    check(producer, review["producer_source_sha256"], "symbol-review:producer-source")
    check(DATA / (stem + ".json"), review["producer_record_sha256"], "symbol-review:producer-result")
    check(verifier, review["verification_source_sha256"], "symbol-review:source")
    for label, document, dependency_count in (("symbol", result, 8), ("symbol-review", review, 9)):
        for field, directory, count in (("input_sha256", DATA, 14), ("dependency_sha256", WORK, dependency_count), ("proof_sha256", WORK, 4)):
            require(len(document[field]) == count, label + ": binding count: " + field)
            for name, expected in document[field].items():
                require(Path(name).name == name, label + ": frozen input basename")
                check(directory / name, expected, label + ":" + field + ":" + name)
    require(result["input_sha256"] == review["input_sha256"] and result["proof_sha256"] == review["proof_sha256"], "symbol: common frozen input and proof binding")
    require(result["complete"] and result["status"] == "certified new cubic symbol in the trivial component" and result["scope"] == "Original C9 section, X510, and only the F2 trivial cubic-symbol component.", "symbol: saved completed scope")
    require(result["R1_cubic_symbol_outside_old_space"] and result["new_cubic_symbol_increment_lower_bound"] == 310 and result["cube_count"] == 2048 and result["source_count"] == 1486 and result["old_symbol_evaluation_rank"] == 1481, "symbol: saved nonmember and evaluation metadata")
    require(result["all_1486_sources_eight_vertex_verified"] and result["all_765_target_terms_eight_vertex_verified"] and result["all_old_symbol_dual_values_zero"] and result["target_symbol_dual_value"] == 1, "symbol: saved completed separation values")
    require(review["complete"] and review["status"] == "independent full-vertex cubic separation certificate verified" and review["dual_support_size"] == 778 and review["replayed_saved_cubes"] == 2048 and review["verified_old_projected_sources"] == 1486 and review["verified_target_terms"] == 765, "symbol: saved complete independent replay")
    require(review["all_old_source_dual_values_zero"] and review["target_dual_value"] == 1 and all(review[key] for key in ("old_evaluation_rank_not_recomputed", "no_new_cube_generated", "no_polar_formula_used", "no_producer_import", "no_function_space_elimination", "no_candidate_tensor_check")), "symbol: saved direct replay boundary")
    require(review["conclusion_scope"] == "sigma3(e1 R1) is outside e1 sigma3(O), hence sigma3(R1) is outside sigma3(O). The selected 310-symbol augmentation has filtration (15280,15223,1574,0); no claim that the entire 33327-source family has no lower-degree consequence.", "symbol: selected augmentation filtration only")
    require(result["symbol_matrix_sha256"] == result["direct_symbol_matrix_sha256"] == review["symbol_matrix_sha256"] and result["target_symbol_evaluation_sha256"] == review["target_symbol_evaluation_sha256"], "symbol: saved in-memory digest agreement only")
    for suffix, source, document, cpu_limit in (("", producer, result, 5), (".verification", verifier, review, 2)):
        execution = load(stem + suffix + ".execution.json")
        for prefix, path in (("source", source), ("result", DATA / (stem + suffix + ".json"))):
            require((ROOT / execution[prefix + "_path"]).resolve() == path.resolve(), "symbol-execution: path " + suffix + ":" + prefix)
            check(path, execution[prefix + "_sha256"], "symbol-execution:" + suffix + ":" + prefix)
        stdout = execution["stdout"]
        require(execution["invocations"] == 1 and execution["exit_code"] == 0 and stdout["complete"] and stdout["within_budget"] and stdout["status"] == document["status"], "symbol: saved actual bounded exit " + suffix)
        if "source_mutated_after_run" in execution:
            require(execution["source_mutated_after_run"] is False, "symbol: unchanged source after run")
        require(document["cpu_seconds"] == stdout["cpu_seconds"] <= stdout["cpu_seconds_total"] <= cpu_limit and document["peak_rss_bytes"] == stdout["peak_rss_bytes"] <= stdout["peak_rss_bytes_postwrite"] <= 150_000_000, "symbol: saved postwrite CPU/RSS " + suffix)
        require(document["elapsed_seconds"] == stdout["elapsed_seconds"] <= stdout["elapsed_seconds_total"] and stdout["resource_total_scope"] == "From CPU_STARTED after importing time through JSON close; excludes interpreter startup, time import, and final stdout serialization and printing.", "symbol: precise saved resource scope")
    preparation_path = DATA / (stem + ".preparation.json")
    preparation = load(preparation_path)
    require((ROOT / preparation["source_path"]).resolve() == producer.resolve(), "symbol-preparation: source path")
    check(producer, preparation["source_sha256"], "symbol-preparation:source")
    expected_documents = {
        "research/binary-q-fano-plane/work/fourflat-multiplier-symbol.md": "6ba24ab016bdb2c261dc1efc7ca1d2a3b71ccf7876157cb4be7005a953c3bf38",
        "research/binary-q-fano-plane/work/fourflat-multiplier-symbol-review.md": "1b0e828d8e25dfa2f23008fb2133fec9d7b80ddcbda95c2f6b177af6d54d74c1",
    }
    require(len(preparation["documentation"]) == 2 and {item["path"] for item in preparation["documentation"]} == set(expected_documents), "symbol-preparation: two historical document identities")
    for document in preparation["documentation"]:
        content = document["text"].encode("utf-8")
        actual = sha256(content).hexdigest()
        require(actual == document["sha256"] == expected_documents[document["path"]], "symbol-preparation: embedded historical Markdown SHA")
        EMBEDDED_CHECKS.append({"container": str(preparation_path), "historical_path": document["path"], "sha256": actual, "bytes": len(content), "current_markdown_file_compared": False})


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
        require(target.exists(), "Missing local Markdown target: " + str(path) + ": " + link)
        result.append({"source": str(path.relative_to(ROOT)), "destination": link, "target": str(target)})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paths", type=Path, required=True)
    parser.add_argument("--expected-count", type=int, required=True)
    args = parser.parse_args()
    require(not OUTPUT.exists(), "Preserve the unique integration report; no retry")
    resource.setrlimit(resource.RLIMIT_CPU, (1, 1))
    signal.signal(signal.SIGPROF, lambda *_: (_ for _ in ()).throw(BudgetStop("0.90 total CPU-second guard reached")))
    signal.setitimer(signal.ITIMER_PROF, max(0.001, 0.90 - process_time()))
    report = {"status": "INCOMPLETE", "scope": "Listed syntax, local Markdown links and frozen evidence metadata only; no research result recomputed",
        "created_utc": datetime.now(timezone.utc).isoformat(), "source_path": str(SELF),
        "batch_paths": [], "python_syntax_paths": [], "json_syntax_paths": [], "markdown_paths": [],
        "local_markdown_links": [], "hash_checks": CHECKS, "embedded_markdown_hash_checks": EMBEDDED_CHECKS, "issues": ISSUES,
        "check_invocations": 1, "subprocesses_started": 0, "project_modules_imported": [],
        "solver_invocations": 0, "checker_invocations": 0, "proof_reverified": False,
        "geometry_or_matrix_computation_performed": False, "global_nonexistence_claimed": False,
        "result_scope_boundaries": [
            "The symbol certificate and its saved independent replay establish 310 selected new cubic-symbol directions; the selected augmented filtration is (15280,15223,1574,0), not a classification of every multiplier or a new low-degree consequence",
            "The expanded two-prototype family has three saved independently reviewed GL classes and 192 legal configurations within this family; the two new classes have extension status Not evaluated",
            "The newest nonspanning proof gives uniform local focal bound 18, nonfocal bound 45 and total beta-flat bound 762; global alpha at most 32 and non-alpha at least 95 remain unchanged",
            "The earlier alpha-distribution note retains historical 19/44/804 bounds; its affine-spanning and code restrictions remain valid under the stronger local theorem",
            "For all 144 actual K and both matching types, any fully completable linear third column forces g_q(x)=8 in all seven nonzero quotient directions and at most 294912 necessary type2 skeletons; full MRD extendibility, nonlinear third columns and the remaining type1 covers stay unresolved",
            "The fourspace clique is only a necessary integer constraint for the fixed 119-block residual model; neither remaining intersection branch nor fractional feasibility is decided by it"],
        "preparation_hash_boundary": "Preserved preparation files and embedded historical Markdown text are distinct from revised current Markdown files",
        "symbol_execution_resource_boundary": "Saved symbol timings start after importing time and end at JSON close; they exclude interpreter startup, time import and final stdout serialization/printing. Outer tool wall time is a separate observation",
        "non_file_digest_exclusions": "Symbol matrix, target, cube-axis, vertex-mask and dual encodings are mathematical data; saved matrix/target SHA strings may be compared but are never regenerated",
        "markdown_policy": "Listed local target existence only; no fragment/external check; later journal/forum appendices remain allowed",
        "only_new_output": str(OUTPUT), "cpu_budget_seconds": 1, "rss_budget_bytes": 150_000_000,
        "resource_measurement_boundary": "JSON measurements precede serialization; stdout accepts postwrite CPU/RSS and exit is nonzero on budget failure; RSS is sampled, not an OS hard memory limit"}
    with OUTPUT.open("x") as output:
        try:
            manifest = args.paths.read_bytes()
            report.update(source_sha256=digest(SELF), input_path_list=str(args.paths.resolve()), input_path_list_sha256=sha256(manifest).hexdigest())
            names = [line.strip() for line in manifest.decode().splitlines() if line.strip()]
            require(len(names) == len(set(names)) == args.expected_count, "Frozen manifest count or uniqueness")
            require(all(name.startswith("research/binary-q-fano-plane/") and ".." not in Path(name).parts for name in names), "Project-relative manifest paths required")
            report["batch_paths"] = names
            LISTED.update((ROOT / name).resolve() for name in names)
            require(OUTPUT.resolve() not in LISTED, "Integration report is added after freezing its input manifest")
            paths = names + ([] if SELF in LISTED else [str(SELF.relative_to(ROOT))])
            for name in paths:
                path = ROOT / name
                require(path.is_file(), "Missing batch file: " + name)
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
            for name, action in (("frozen-artifacts", frozen_artifacts), ("expanded-classification", expanded_classification), ("symbol-separation", symbol_separation)):
                try:
                    action()
                except Exception as error:
                    ISSUES.append({"group": name, "error": repr(error)})
            require(args.paths.read_bytes() == manifest, "Manifest changed during integration")
            report["status"] = "PASS: listed syntax, local links and frozen evidence bindings" if not ISSUES else "FAIL: integration issues recorded"
        except BudgetStop as error:
            report.update(status="INCOMPLETE: integration budget stop", budget_stop=str(error))
        except Exception as error:
            ISSUES.append({"group": "integration", "error": repr(error)})
            report["status"] = "FAIL: integration issues recorded"
        finally:
            signal.setitimer(signal.ITIMER_PROF, 0)
            report.update(cpu_seconds_before_report_serialization=process_time(), peak_rss_bytes=rss(),
                unique_files_stream_hashed=len(HASH_CACHE), batch_path_count=len(report["batch_paths"]), checked_utc=datetime.now(timezone.utc).isoformat())
            json.dump(report, output, indent=2)
            output.write("\n")
    final_cpu, final_rss = process_time(), rss()
    within_budget = final_cpu <= 1 and final_rss <= 150_000_000
    complete = report["status"].startswith("PASS:") and within_budget
    print(json.dumps({"status": report["status"] if within_budget else "INCOMPLETE: postwrite resource budget exceeded",
        "report_status": report["status"], "complete": complete, "within_budget": within_budget,
        "python": len(report["python_syntax_paths"]), "json": len(report["json_syntax_paths"]), "markdown": len(report["markdown_paths"]),
        "links": len(report["local_markdown_links"]), "hash_checks": len(CHECKS), "embedded_markdown_hash_checks": len(EMBEDDED_CHECKS),
        "issues": ISSUES, "cpu_seconds": final_cpu, "peak_rss_bytes": final_rss, "report": str(OUTPUT)}, indent=2))
    raise SystemExit(0 if complete else 1)


if __name__ == "__main__":
    main()
