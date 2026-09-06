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
OUTPUT = DATA / "focal-completion-integration.json"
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


def cocycle_and_focal():
    cocycle = load("odd-cover-cocycle.json")
    check(WORK / "odd_cover_cocycle.py", cocycle["source_sha256"], "cocycle:source")
    require(cocycle["input"]["path"] == "data/odd-cover-section-construction.json", "cocycle: new45 input path")
    check(WORK / cocycle["input"]["path"], cocycle["input"]["sha256"], "cocycle:new45-input")
    focal = load("focal-fourspace-completion-catalog.json")
    check(WORK / "focal_fourspace_completion_catalog.py", focal["source_sha256"], "focal:source")
    require(focal["complete"] and focal["status"] == "complete_nonzero", "focal: saved completeness status")
    review_path = DATA / "focal-fourspace-completion-catalog-review.json"
    if review_path.resolve() in LISTED:
        review = load(review_path)
        check(WORK / "focal_fourspace_completion_catalog_check.py", review["checker_source_sha256"], "focal-review:source")
        check(DATA / "focal-fourspace-completion-catalog.json", review["input_sha256"], "focal-review:input", review["input_bytes"])
        check(WORK / "focal_fourspace_completion_catalog.py", review["catalog_source_sha256_recorded"], "focal-review:catalog-source")
        require(review["complete"] and review["status"] == "verified" and review["witness_verified"], "focal: saved independent catalog review")


def membership():
    member = load("fourflat-multiplier-membership.json")
    check(WORK / "fourflat_multiplier_membership.py", member["frozen_source_sha256"], "membership:source")
    for name, expected in member["dependency_sha256"].items():
        check(WORK / name, expected, "membership:dependency:" + name)
    for name, expected in member["input_sha256"].items():
        check(DATA / name, expected, "membership:input:" + name)
    verify = load("fourflat-multiplier-membership.verification.json")
    check(DATA / "fourflat-multiplier-membership.json", verify["member_record_sha256"], "membership-review:input")
    check(WORK / "fourflat_multiplier_membership_verify.py", verify["verification_source_sha256"], "membership-review:source")
    require(verify["old_matrix_sha256"] == member["old_derivative_matrix_sha256"], "membership: saved matrix digest agreement")


def residual():
    stem = "odd-cover-unselected-residual"
    source_path = WORK / (stem + ".py")
    result = load(stem + ".json")
    claim = load(stem + ".started.json")
    for label, document in (("residual", result), ("residual-claim", claim)):
        check(source_path, document["source_sha256"], label + ":source")
        absolute_inputs(document, label)
    check(DATA / (stem + ".started.json"), result["claim_sha256"], "residual:claim")
    review_stem = stem + "-result-review"
    review = load(review_stem + ".json")
    review_claim = load(review_stem + ".started.json")
    for label, document in (("residual-review", review), ("residual-review-claim", review_claim)):
        check(DATA / (review_stem + ".py"), document["source_sha256"], label + ":source")
        absolute_inputs(document, label)
    check(DATA / (review_stem + ".started.json"), review["claim_sha256"], "residual-review:claim")
    check(DATA / (stem + ".started.json"), review["producer_claim_sha256"], "residual-review:producer-claim")
    require(review["certificate_verified"] and review["solver_invocations"] == 0, "residual: saved independent review")


def completion():
    stem = "odd-cover-unselected-completion"
    encoding = load(stem + ".encoding.json")
    generator = WORK / "odd_cover_unselected_completion.py"
    check(generator, encoding["source_sha256"], "completion:source")
    review = load(stem + ".review.json")
    reviewer = DATA / (stem + ".review.py")
    claim = load(stem + ".review.started.json")
    check(reviewer, claim["reviewer_source_sha256"], "completion-review-claim:source")
    check(reviewer, review["reviewer_source_sha256"], "completion-review:source")
    check(DATA / (stem + ".review.started.json"), review["claim_sha256"], "completion-review:claim")
    for target, field in ((generator, "generator_source_sha256"),
                          (DATA / (stem + ".cnf"), "cnf_sha256"),
                          (DATA / (stem + ".geometry.json"), "geometry_sha256"),
                          (DATA / (stem + ".encoding.json"), "encoding_sha256")):
        check(target, review[field], "completion-review:" + field)
    require(review["verdict"] == "PASS" and review["audit_complete"], "completion: saved CNF review")
    for suffix in (".encoding.json", ".review.json", ".run-config.json", ".run-started.json", ".run-result.json"):
        record_tree(load(stem + suffix), "completion" + suffix)
    run = load(stem + ".run-result.json")
    require(run["solver_invocations"] == run["solver_stage_attempts"] == 1, "completion: unique solver")
    require(run["checker_invocations"] == run["checker_stage_attempts"] == 1, "completion: unique checker")
    require(run["fixed_seed_nonextendible"], "completion: saved fixed-seed UNSAT result")
    require(not any(run[key] for key in ("complete_381_block_design_claimed", "odd_cover_383_verified", "packing_369_verified")), "completion: no global or positive claim")
    for name, code in (("solver", 20), ("checker", 0)):
        suffix = "-solve" if name == "solver" else "-check"
        stage = load(stem + suffix + ".result.json")
        require(stage == run[name], "completion: stage and aggregate record agree: " + name)
        require(stage["return_code"] == code and stage["stop_reason"] is None and stage["solver_process_reaped"], "completion: normal reaped stage: " + name)
        check(DATA / (stem + suffix + ".log"), stage["log_sha256"], "completion:" + name + ":log")
    log = (DATA / (stem + "-check.log")).read_text()
    require(any(line.strip() == "s VERIFIED" for line in log.splitlines()), "completion: saved exact VERIFIED marker")
    require((DATA / (stem + "-solve.model")).read_bytes() == b"s UNSATISFIABLE\n", "completion: raw UNSAT model")
    proof = run["proof_before_check"]
    require(proof["bytes"] == run["solver"]["final_proof_bytes"] < 50_000_000, "completion: saved proof size")
    for suffix in ("-run-review.json", ".termination.json"):
        path = DATA / (stem + suffix)
        if path.resolve() in LISTED:
            record_tree(load(path), "completion" + suffix)
    actual_review_path = DATA / (stem + "-run-review.json")
    if actual_review_path.resolve() in LISTED:
        actual = load(actual_review_path)
        check(DATA / (stem + "-run-review.py"), actual["reviewer_source_sha256"], "completion-actual-review:source")
        require(actual["verdict"] == "PASS" and actual["audit_complete"], "completion: actual review completed")
        require(actual["native_invocations"] == {"solver": 1, "checker": 1} and actual["native_return_codes"] == {"solver": 20, "checker": 0}, "completion: actual review native metadata")
        require(actual["fixed_seed_nonextendible"] and not actual["global_nonexistence_claimed"], "completion: actual review scope")
    termination_path = DATA / (stem + ".termination.json")
    if termination_path.resolve() in LISTED:
        term = load(termination_path)
        require(term["exit_code"] == 1 and term["output"] == "" and term["matching_process_count"] == 0, "completion: saved post-run process absence")
        require(term["queried_pid"] == {"supervisor": run["solver"]["supervisor_pid"], "solver": run["solver"]["solver_pid"], "checker": run["checker"]["solver_pid"]}, "completion: termination query names the actual process IDs")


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
    report = {"status": "INCOMPLETE", "scope": "Static integration of only the frozen focal/completion batch; no mathematical result recomputed",
              "created_utc": datetime.now(timezone.utc).isoformat(), "source_path": str(SELF),
              "batch_paths": [], "python_syntax_paths": [], "json_syntax_paths": [],
              "markdown_paths": [], "local_markdown_links": [], "hash_checks": CHECKS,
              "issues": ISSUES, "check_invocations": 1, "subprocesses_started": 0,
              "project_modules_imported": [], "solver_invocations": 0, "checker_invocations": 0,
              "geometry_or_matrix_computation_performed": False, "proof_reverified": False,
              "only_new_output": str(OUTPUT), "cpu_budget_seconds": 1, "rss_budget_bytes": 150_000_000,
              "markdown_policy": "Only listed Markdown local target existence at this snapshot; no fragment or external-link check; later journal/forum appendices remain allowed",
              "non_file_digest_exclusions": ["membership old_derivative_matrix_sha256 and verification old_matrix_sha256: saved metadata equality only", "membership natural_target_sha256: in-memory tensor digest, no file mapping or recalculation"]}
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
            for name, action in (("cocycle-and-focal", cocycle_and_focal), ("membership", membership),
                                 ("119-residual", residual), ("119-completion", completion)):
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
    print(json.dumps({"status": report["status"], "python": len(report["python_syntax_paths"]),
                      "json": len(report["json_syntax_paths"]), "markdown": len(report["markdown_paths"]),
                      "links": len(report["local_markdown_links"]), "hash_checks": len(CHECKS),
                      "issues": ISSUES, "cpu_seconds": process_time(), "peak_rss_bytes": rss(), "report": str(OUTPUT)}, indent=2))


if __name__ == "__main__":
    main()
