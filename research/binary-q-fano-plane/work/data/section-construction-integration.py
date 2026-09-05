"""One bounded syntax, local-link, and evidence-binding integration check.

Only the supplied frozen batch list is scanned. No research module, solver,
checker, Git command, mathematical enumeration, or matrix calculation runs.
Markdown observations are snapshots, not future byte-immutability promises.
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
DEFAULT_LIST = Path("/private/tmp/binary-q-fano-section-batch-paths.txt")
OUTPUT = DATA / "section-construction-integration.json"
HASH_CACHE = {}
JSON_CACHE = {}
CHECKS = []
ISSUES = []


class BudgetStop(BaseException):
    pass


def rss():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)


def guard():
    if rss() >= 95_000_000:
        raise BudgetStop("95 MB RSS preparation guard reached")


def absolute(path, relative_to=DATA):
    path = Path(path)
    return path if path.is_absolute() else relative_to / path


def digest(path):
    path = Path(path).resolve()
    if path not in HASH_CACHE:
        value = sha256()
        with path.open("rb") as handle:
            while chunk := handle.read(1024 * 1024):
                value.update(chunk)
                guard()
        HASH_CACHE[path] = value.hexdigest()
    return HASH_CACHE[path]


def load(name):
    path = absolute(name).resolve()
    if path not in JSON_CACHE:
        with path.open() as handle:
            JSON_CACHE[path] = json.load(handle)
        guard()
    return JSON_CACHE[path]


def check(path, expected, label, size=None):
    path = Path(path).resolve()
    actual = digest(path)
    assert actual == expected, (label, str(path), actual, expected)
    if size is not None:
        assert path.stat().st_size == size, (label, "bytes", path.stat().st_size, size)
    CHECKS.append({"label": label, "path": str(path), "sha256": actual,
                   "bytes": path.stat().st_size})


def record_tree(value, label):
    """Check conventional absolute-path artifact descriptors, never row digests."""
    if isinstance(value, dict):
        if isinstance(value.get("path"), str) and isinstance(value.get("sha256"), str):
            path = Path(value["path"])
            assert path.is_absolute(), (label, "Artifact descriptor path must be absolute", str(path))
            check(path, value["sha256"], label, value.get("bytes"))
        for key, item in value.items():
            if isinstance(item, (dict, list)):
                record_tree(item, label + ":" + str(key))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            if isinstance(item, (dict, list)):
                record_tree(item, label + ":" + str(index))


def group(name, action):
    try:
        action()
    except Exception as error:
        ISSUES.append({"group": name, "error": repr(error)})


def new_section():
    section = load("odd-cover-section-construction.json")
    for key, target in (("source_sha256", WORK / "odd_cover_section_construction.py"),
                        ("geometry_source_sha256", WORK / "finite_geometry.py"),
                        ("template_source_sha256", WORK / "odd_cover_template.py"),
                        ("template_input_sha256", DATA / "odd-cover-template.json")):
        check(target, section[key], "new45:" + key)
    validation = load("odd-cover-section-construction.validation.json")
    check(WORK / "odd_cover_section_construction.py", validation["source_sha256"], "new45-validation:source")
    check(DATA / "odd-cover-section-construction.model", validation["model_sha256"], "new45-validation:model")
    for label, document in (("new45-validation", validation),
                            ("new45-independent-review", load("odd-cover-section-construction-review.json"))):
        for name, item in document["input"].items():
            check(DATA / name, item["sha256"], label + ":" + name, item["bytes"])
    review = load("odd-cover-section-construction-review.json")
    check(WORK / "odd-cover-section-construction-review.py", review["audit_source_sha256"], "new45-review:source")
    parity = load("odd-cover-section-parity.json")
    check(ROOT / parity["input_path"], parity["input_sha256"], "new45-parity:section")
    check(WORK / "odd_cover_section_parity.py", parity["source_sha256"], "new45-parity:source")
    for name, expected in parity["dependencies"].items():
        check(WORK / name, expected, "new45-parity:dependency:" + name)
    review = load("odd-cover-section-parity-review.json")
    check(DATA / "odd-cover-section-parity.json", review["input_sha256"], "parity-review:input")
    check(DATA / "odd-cover-section-construction.json", review["section_sha256"], "parity-review:section")
    check(WORK / "odd_cover_section_parity_review.py", review["review_source_sha256"], "parity-review:source")
    for family in ("parity", "geometric", "combined"):
        assert review["systems"][family]["ordered_augmented_rows_sha256"] == parity[family]["ordered_augmented_rows_sha256"]
    assert review["actual_audit_runs"] == 1 and not review["solver_called"]
    execution = load("odd-cover-section-parity-review.execution.json")
    failure = load(review["initialization_failure_record"])
    assert execution["exit_code"] == 0 and execution["actual_audit_runs"] == 1
    assert not failure["research_input_read"] and not failure["geometry_or_linear_algebra_executed"]


def extension():
    stem = "odd-cover-section-extension"
    encoding = load(stem + ".encoding.json")
    for name, expected in encoding["source_bindings"].items():
        check(WORK / name, expected, "extension-encoding:source:" + name)
    for suffix in (".encoding.json", ".review.json", ".run-config.json", ".run-result.json",
                   ".run-review.json", ".actual-review.json", ".termination.json"):
        record_tree(load(stem + suffix), stem + suffix)
    config_path = DATA / (stem + ".run-config.json")
    run = load(stem + ".run-result.json")
    claim = load(stem + ".run-started.json")
    for label, record in (("run", run), ("claim", claim)):
        check(config_path, record["config_sha256"], "extension:" + label + ":config")
    for name, field in ((".basis-certificate.json", "parity_input_sha256"),
                        (".geometry.json", "parity_input_sha256")):
        check(DATA / "odd-cover-section-parity.json", load(stem + name)[field], "extension:" + name + ":parity")
    check(DATA / "odd-cover-section-construction.json", load(stem + ".geometry.json")["section_input_sha256"], "extension:geometry:section")
    stage = load(stem + "-solve.result.json")
    heartbeat = load(stem + "-solve.heartbeat.json")
    assert stage == run["solver"]
    check(DATA / (stem + "-solve.log"), stage["log_sha256"], "extension:stage:log")
    assert run["solver_invocations"] == 1 and run["checker_invocations"] == 0
    assert stage["return_code"] == -2 and stage["stop_reason"] == "proof_size_limit"
    assert heartbeat["stop_reason"] == "supervisor_exception" and "ProofSizeStop" in heartbeat["supervisor_exception"]
    assert stage["solver_process_reaped"] and stage["proof_limit_triggered"]
    assert run["status"].startswith("UNKNOWN")
    assert not any(run[key] for key in ("complete_global_design_verified", "fixedsection_nonextendible",
                                       "global_nonexistence_claimed", "all_distance30_repairs_excluded"))
    assert (DATA / (stem + "-solve.model")).read_bytes() == b"c UNKNOWN\n"
    assert not (DATA / (stem + "-check.result.json")).exists()
    term = load(stem + ".termination.json")
    query = term["post_run_process_query"]
    assert query["tool_chunk_id"] == "b030d4" and query["exit_code"] == 1 and query["output"] == ""
    assert query["supervisor_absent"] and query["solver_absent"] and term["solver_process_reaped"]


def coupling():
    stem = "odd-cover-unselected-coupling"
    review = load(stem + "-result-review.json")
    for name, expected in review["verified_artifact_sha256"].items():
        check(WORK / name, expected, "119-review:artifact:" + name)
    reviewer = DATA / (stem + "-result-review.py")
    claim = DATA / (stem + "-result-review.started.json")
    check(reviewer, review["reviewer_source_sha256"], "119-review:reviewer-source")
    check(claim, review["reviewer_claim_sha256"], "119-review:reviewer-claim")
    check(reviewer, load(claim)["reviewer_source_sha256"], "119-review-claim:source")
    for suffix in (".json", ".started.json"):
        source = load(stem + suffix)
        check(WORK / (stem + ".py"), source["source_sha256"], "119" + suffix + ":source")
        for name, expected in source["input_sha256"].items():
            assert Path(name).is_absolute()
            check(Path(name), expected, "119" + suffix + ":input:" + name)
    check(DATA / (stem + ".started.json"), load(stem + ".json")["claim_sha256"], "119:claim")
    assert review["verdict"] == "PASS"
    assert review["whole_search_process_peak_rss_verified"] is False
    assert review["unselected_variants_or_complete_compatibility_graph_recomputed"] is False
    execution = load(stem + ".execution.json")
    assert execution["outer_exit_code"] == 1 and execution["outer_resource_report_complete"] is False


def kernel():
    source = load("fourflat-multiplier-kernel.json")
    check(WORK / "fourflat_multiplier_kernel.py", source["frozen_source_sha256"], "kernel:source")
    for name, expected in source["dependency_sha256"].items():
        check(WORK / name, expected, "kernel:dependency:" + name)
    for key, name in (("linear_closure_sha256", "affine-obstruction-closure.json"),
                      ("prior_quadratic_certificate_sha256", "fourflat-obstruction.json")):
        check(DATA / name, source[key], "kernel:" + key)
    projected = load("fourflat-multiplier-kernel-project.json")
    check(WORK / "fourflat_multiplier_kernel_project.py", projected["frozen_source_sha256"], "kernel-project:source")
    for name, expected in projected["input_sha256"].items():
        check(DATA / name, expected, "kernel-project:input:" + name)


def shear_and_deletion():
    shear = load("odd-cover-shear.json")
    check(WORK / "odd_cover_shear.py", shear["source_code_sha256"], "shear:source")
    check(DATA / shear["source_path"], shear["source_sha256"], "shear:new45")
    deletion = load("construction-shared-deletion.json")
    check(WORK / "construction-shared-deletion.py", deletion["source_code_sha256"], "shared-deletion:source")
    for item in deletion["sources"]:
        check(DATA / item["path"], item["sha256"], "shared-deletion:donor:" + item["path"])
    for key, name in (("original_pool_record_sha256", "construction-escape-next-singer-three.json"),
                      ("neutral_complete_record_sha256", "construction-hybrid-singer-neutral.json"),
                      ("radius_four_verified_record_sha256", "general-local-trade-r4.json")):
        check(DATA / name, deletion[key], "shared-deletion:" + key)
    alias = deletion["radius_four_old_base_alias"]
    check(DATA / alias, deletion["radius_four_old_base_alias_sha256"], "shared-deletion:old-base-alias")
    radius = load("general-local-trade-r4.json")
    assert radius["source"] == alias
    check(DATA / alias, radius["source_sha256"], "radius-four:source")
    assert radius["max_deleted_blocks"] == 4 and radius["proof_check"]["verified"]
    assert radius["status"] == deletion["radius_four_status"] == "UNSAT_VERIFIED within deletion radius"
    assert load(alias)["blocks"] == load(deletion["sources"][0]["path"])["blocks"]
    neutral = load("construction-hybrid-singer-neutral.json")
    for item in neutral["sources"]:
        check(DATA / item["path"], item["sha256"], "neutral:source:" + item["path"])
    assert [item["sha256"] for item in neutral["sources"]] == [item["sha256"] for item in deletion["sources"]]
    assert neutral["neutral_hybrid"]["all_requested_closures_completed"]
    assert neutral["neutral_hybrid"]["unique_hybrids_checked"] == 11
    assert all(item["complete"] for item in deletion["catalogs"])
    assert all(item["complete"] for item in deletion["split_statistics"].values())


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
    text = "\n".join(result)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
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
    found = []
    for start in starts:
        link = destination(text, start)
        parsed = urlsplit(link)
        if parsed.scheme or link.startswith("#") or not parsed.path:
            continue
        target = (path.parent / unquote(parsed.path)).resolve()
        assert target.exists(), (str(path), link, str(target))
        found.append({"source": str(path.relative_to(ROOT)), "destination": link,
                      "target": str(target)})
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paths", type=Path, default=DEFAULT_LIST)
    args = parser.parse_args()
    if OUTPUT.exists():
        raise FileExistsError("The one integration report already exists; no automatic repeat")
    resource.setrlimit(resource.RLIMIT_CPU, (1, 1))
    signal.signal(signal.SIGPROF, lambda *_: (_ for _ in ()).throw(BudgetStop("0.90 CPU-second guard reached")))
    signal.setitimer(signal.ITIMER_PROF, max(0.001, 0.90 - process_time()))
    report = {"status": "INCOMPLETE", "scope": "Integration of the fixed75-file batch only; no new mathematical or solver result",
              "created_utc": datetime.now(timezone.utc).isoformat(), "source_path": str(SELF),
              "source_sha256": digest(SELF), "input_path_list": str(args.paths),
              "input_path_list_sha256": digest(args.paths), "batch_paths": [],
              "python_syntax_paths": [], "json_syntax_paths": [], "markdown_paths": [],
              "local_markdown_links": [], "hash_checks": CHECKS, "issues": ISSUES,
              "only_new_output": str(OUTPUT), "check_invocations": 1,
              "subprocesses_started": 0, "project_modules_imported": [],
              "solver_invocations": 0, "checker_invocations": 0,
              "geometry_or_matrix_computation_performed": False,
              "markdown_policy": "Check listed Markdown local target existence at this snapshot only; fragments are not checked and future journal/forum integration and commit appendices remain allowed",
              "non_file_digest_exclusions": ["kernel quadratic_evaluation_matrix_sha256", "kernel tensor_matrix_sha256", "parity ordered augmented-row content digests are compared as saved metadata, not regenerated"],
              "cpu_budget_seconds": 1, "rss_budget_bytes": 100_000_000}
    with OUTPUT.open("x") as output:
        try:
            names = [line.strip() for line in args.paths.read_text().splitlines() if line.strip()]
            assert len(names) == len(set(names)) == 75
            assert all(name.startswith("research/binary-q-fano-plane/") for name in names)
            report["batch_paths"] = names
            for name in names + [str(SELF.relative_to(ROOT))]:
                path = ROOT / name
                assert path.is_file(), name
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
            for name, action in (("new45-construction-and-parity", new_section),
                                 ("full-extension-actual-run", extension), ("119-coupling", coupling),
                                 ("old-section-kernel", kernel), ("shear-and-shared-deletion", shear_and_deletion)):
                group(name, action)
            assert [line.strip() for line in args.paths.read_text().splitlines() if line.strip()] == names
            report["status"] = "PASS: syntax, JSON, listed local links, and frozen evidence bindings" if not ISSUES else "FAIL: integration issues recorded"
        except BudgetStop as error:
            report.update(status="INCOMPLETE: integration budget stop", budget_stop=str(error))
        except Exception as error:
            ISSUES.append({"group": "integration", "error": repr(error)})
            report["status"] = "FAIL: integration issues recorded"
        finally:
            signal.setitimer(signal.ITIMER_PROF, 0)
            report.update({"cpu_seconds_before_report_serialization": process_time(), "peak_rss_bytes": rss(),
                           "unique_files_stream_hashed": len(HASH_CACHE),
                           "batch_path_count": len(report["batch_paths"]),
                           "checked_utc": datetime.now(timezone.utc).isoformat()})
            json.dump(report, output, indent=2)
            output.write("\n")
    print(json.dumps({"status": report["status"], "python": len(report["python_syntax_paths"]),
                      "json": len(report["json_syntax_paths"]), "markdown": len(report["markdown_paths"]),
                      "links": len(report["local_markdown_links"]), "hash_checks": len(CHECKS),
                      "issues": ISSUES, "cpu_seconds": process_time(), "peak_rss_bytes": rss(),
                      "report": str(OUTPUT)}, indent=2))


if __name__ == "__main__":
    main()
