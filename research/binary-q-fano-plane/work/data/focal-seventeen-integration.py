"""One static integration of an exact externally frozen focal/seventeen batch.

PREPARED for Root's unique final-manifest invocation; not yet executed.
Read syntax, local links and saved file bindings only. No research
imports, geometry, matrix, CNF, proof, solver, external process or Git operation.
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
DATA, WORK, ROOT = SELF.parent, SELF.parent.parent, SELF.parents[4]
UNIT = WORK.parent
OUTPUT = DATA / "focal-seventeen-integration.json"
PREPARATION_COMPLETE = True
CPU_BUDGET, CPU_GUARD = 1.0, 0.65
RSS_BUDGET, RSS_GUARD = 150_000_000, 130_000_000
CANONICAL = {UNIT / name for name in ("README.md", "output/result.md", "work/journal.md", "work/forum-followup.md")}
FROZEN = {
    "odd-cover-unselected-expanded-residual.py": "1d269e3a53cc0371c4532eca632bfac6ada5bf535bed25cd8e6c7942cdc66b95",
    "data/odd-cover-unselected-expanded-residual.started.json": "0ccc688f7a3096a0ca2b40c2b42dbb18ef30cb6db63a1c5bfd56cc32ba2b15da",
    "data/odd-cover-unselected-expanded-residual.json": "1c9dcfed2c9f93746bbc3c25067460eec745fca888cf7e5c60950e62ed6f11b3",
    "data/odd-cover-unselected-expanded-residual.execution.json": "bd73668c8fe26ce0e169e8f357b5e49dbb1703308dd814f0278b74cd9330c6e8",
    "data/odd-cover-unselected-expanded-residual.class1.geometry.json": "4ae9016b40805e9d5d5d1cb28d233c47ef4eb9bc654662bca6ec50a3da34dcf7",
    "data/odd-cover-unselected-expanded-residual.class2.geometry.json": "5fb85eb79b66d472a14203229505214b048b0068f67d7006fa800b3a8acd30de",
    "data/odd-cover-unselected-expanded-residual-result-review.py": "3b9c7749eb18cbbbaa7272b8bebacc3d8eba8b1e99f1b9606ec9e481559eec4e",
    "data/odd-cover-unselected-expanded-residual-result-review.started.json": "e7dc82e2bfca6b1fb483b52ea250389413ad7f3b67efd256e84ceec47f474e5a",
    "data/odd-cover-unselected-expanded-residual-result-review.json": "f3831068123d75ca9d92cc853dd943c30f992698ca2fd5e64bb373ca3eb9b2e7",
    "data/odd-cover-unselected-expanded-residual-result-review.execution.json": "3da8a59218d6b4a8adab6f4e764926954d170bdf427d6b7e4a98ddc4998057ad",
    "expanded-class1-completion.py": "33ebbd2e77d47fb1ca324386d54352fa8d1bd72adcff7d42847b4f5e93255241",
    "data/expanded-class1-completion.started.json": "4798a2531a371a30d44d133fc9f9b1c02249ce0e286c3fa2410246d15f6fa15e",
    "data/expanded-class1-completion.cnf": "a3178ad828ace2507833145725885f63b6fa27bf3098eeeb23855552d77d3f24",
    "data/expanded-class1-completion.json": "1d04778482c9a0c08d5ea2ee3740d8da93b3fb34664cc9756ed2b7c2c67ea47c",
    "data/expanded-class1-completion.execution.json": "55f6488f21f09e5e4a5e56ff43801a418b4d0fdd63a7c99efe0ee4d99081e3e1",
    "alpha-seventeen-bound.md": "0a7f60dcade9f6ded4ffd7df94ba604a88265ca4c4d7112bc0be24bd5384ce74",
    "expanded-class1-completion-preparation.md": "c7974cdc8c9cb93384978d7f00f752a0be6d379d8d5b3444a0357cf20a2a7525",
    "expanded-class1-completion.md": "3b6068df21e966656a4113daf72378589b48bb9818be63c43cf38f61404e5abb",
    "focal-fourspace-linear-antiperiod.md": "ee4b8a9d07fbe2781f08ef5e895e38e71a9141d2725094bb247c07ef7d806551",
    "nonspanning-eighteen-residue.md": "c194cf9cbd6b0519d6986e91fc6ac72b6c03c2d21e88fb3d2cf32d2fc258c332",
    "nonspanning-eighteen.md": "5422422c3fe9f357bfa6443b6b21741bb9fbc3c181b5c0c96d03da5dade68000",
    "odd-cover-unselected-expanded-class2-obstruction.md": "e91875ee1bb449d7a5a56e4f7e288eb7b6285ba923f180b18fa00da361ce2151",
    "odd-cover-unselected-expanded-residual-preparation.md": "10e95310c9bdd241f99f7aea713954ff4cfb1c9852fdc1ea56733af9e71e7d51",
    "odd-cover-unselected-expanded-residual.md": "4b226675a6afb432abb409b31bf2da49961da1aff497b0679e2850cbd95d9dfa",
    "spanning-eighteen.md": "e2dc37b57acb325308e852d66ab6fbd5d0dc1e2dea07d0baa7be9e90549059bb",
}
# All 25 research artifacts now have final author pins. The four canonical
# documents are listed for syntax/links; their later appendices remain allowed.
FINAL_SCOPE = [
    "The frozen focal theorems give at most 17 focal and at least 46 nonfocal points in every six-dimensional section of a full design. The new global bounds are alpha at most 29, non-alpha at least 98, beta five-flats at most 719 and non-beta five-flats at least 1948. The sharp 29-point example satisfies only the hyperplane point-set condition; it is not a design or focal configuration",
    "For translation matching and each fixed actual K,L,M, full completion requires F(E) contained in R and permits at most two centre assignments and 8192 necessary type2 skeletons. This does not exclude all remaining MRD pairs or solve the type1 covers or nonlinear problem; the antiperiod reduction does not apply to four-cycle matching",
    "The saved independent original-geometry replay accepts both complete 7680-candidate catalogs, with 1821 and 1828 legal variables and 1848 original residual rows each, without imposing symmetry on completions",
    "The saved class-2 certificate proves nonnegative infeasibility of its complete 1828-variable original residual system using three fixed original rows. This is a fixed representative's exclusion, not a global nonexistence result",
    "Class 1 has a saved accepted full encoding with 1821 original variables, 1848 ALO clauses and 41139 pairwise AMO clauses, totaling 42987 clauses. Encoding and literal readback do not decide satisfiability; every expanded-class1-completion-run artifact belongs to a separate batch",
]
LISTED, HASH_CACHE, JSON_CACHE = set(), {}, {}
HASH_CHECKS, EMBEDDED_CHECKS, ISSUES, OPAQUE_FIELDS = [], [], [], []
SHA_MAP_FIELDS = {"input_sha256", "dependency_sha256", "proof_sha256"}
ARTIFACT_MAP_FIELDS = {"all_bound_artifacts_verified"}
NON_FILE_SHA_FIELDS = set()
GEOMETRY_PAYLOAD_FIELDS = {"ambient_disjoint_lines", "candidates", "variables", "rows"}


class BudgetStop(BaseException):
    pass


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rss():
    return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024))


def guard():
    if process_time() >= CPU_GUARD:
        raise BudgetStop("0.65 absolute process CPU-second guard reached")
    if rss() >= RSS_GUARD:
        raise BudgetStop("130 MB sampled RSS guard reached")


def raw_digest(path):
    value = sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            value.update(chunk)
            guard()
    return value.hexdigest()


def digest(path):
    path = Path(path).resolve()
    if path not in HASH_CACHE:
        require(path.is_file(), "File hash target missing: " + str(path))
        HASH_CACHE[path] = raw_digest(path)
    return HASH_CACHE[path]


def valid_sha(value):
    return type(value) is str and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def check_file(path, expected, label, size=None):
    require(valid_sha(expected), "Expected actual SHA-256: " + label)
    path = Path(path).resolve()
    actual = digest(path)
    require(actual == expected, "File SHA mismatch: " + label + ": " + str(path))
    actual_size = path.stat().st_size
    if size is not None:
        require(type(size) is int and size == actual_size, "File byte-size mismatch: " + label)
    HASH_CHECKS.append({"label": label, "path": str(path), "sha256": actual, "bytes": actual_size})


def resolve_reference(value, owner):
    require(type(value) is str and value, "Explicit file path required")
    parsed = urlsplit(value)
    require(not parsed.scheme and not parsed.netloc and not parsed.query and not parsed.fragment,
            "File metadata must use a filesystem path: " + value)
    path = Path(value)
    if path.is_absolute():
        return path.resolve()
    if value.startswith("research/binary-q-fano-plane/"):
        return (ROOT / path).resolve()
    if value.startswith("data/"):
        return (WORK / path).resolve()
    candidates = {(owner.parent / path).resolve(), (WORK / path).resolve(), (ROOT / path).resolve()}
    existing = [candidate for candidate in candidates if candidate.is_file()]
    require(len(existing) == 1, "Relative file reference missing or ambiguous: " + str(owner) + ": " + value)
    return existing[0]


def reject_constant(value):
    raise ValueError("Nonstandard JSON numeric constant: " + value)


def strict_float(token):
    value = float(token)
    require(value not in (float("inf"), -float("inf")), "Nonfinite JSON numeric value")
    return value


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "Duplicate JSON object key: " + key)
        result[key] = value
    return result


def load(path):
    path = Path(path).resolve()
    require(path in LISTED, "JSON content must be in the final manifest: " + str(path))
    if path in JSON_CACHE:
        return JSON_CACHE[path]
    require(path.stat().st_size < 10_000_000, "JSON size guard")
    document = json.loads(path.read_text(encoding="utf-8"), parse_constant=reject_constant,
                          parse_float=strict_float, object_pairs_hook=unique_object)
    require(type(document) is dict, "Listed evidence JSON must be an object: " + path.name)
    guard()
    # Do not retain both large geometry trees; small saved metadata is cached.
    if path.stat().st_size < 200_000:
        JSON_CACHE[path] = document
    return document


def implicit_paths(owner):
    name = owner.name
    producer = "odd-cover-unselected-expanded-residual"
    review = producer + "-result-review"
    encoder = "expanded-class1-completion"
    if name in (producer + ".json", producer + ".started.json", producer + ".class1.geometry.json", producer + ".class2.geometry.json"):
        return {"source": WORK / (producer + ".py"), "claim": DATA / (producer + ".started.json"),
                "preparation_claim": DATA / (producer + ".started.json")}
    if name in (review + ".json", review + ".started.json"):
        return {"source": DATA / (review + ".py"), "producer_source": WORK / (producer + ".py"),
                "claim": DATA / (review + ".started.json")}
    if name in (encoder + ".json", encoder + ".started.json"):
        return {"source": WORK / (encoder + ".py"), "claim": DATA / (encoder + ".started.json"),
                "cnf": DATA / (encoder + ".cnf")}
    return {}


def metadata_hashes(document, owner, label, inherited=None):
    if type(document) is list:
        for index, item in enumerate(document):
            if type(item) in (dict, list):
                metadata_hashes(item, owner, label + "/" + str(index), inherited)
        return
    if type(document) is not dict:
        return
    paths = dict(inherited or {})
    if owner.name == "odd-cover-unselected-expanded-residual-result-review.json" and "geometry_sha256" in document:
        class_index = document.get("class_index")
        require(type(class_index) is int and class_index in (1, 2), "Saved review geometry class identity")
        paths["geometry"] = DATA / ("odd-cover-unselected-expanded-residual.class" + str(class_index) + ".geometry.json")
    embedded = all(key in document for key in ("path", "text", "sha256"))
    if embedded:
        require(type(document["path"]) is str and type(document["text"]) is str
                and valid_sha(document["sha256"]), "Embedded text/path/SHA triple: " + label)
        actual = sha256(document["text"].encode("utf-8")).hexdigest()
        require(actual == document["sha256"], "Historical embedded text SHA mismatch: " + label)
        EMBEDDED_CHECKS.append({"owner": str(owner), "label": label, "path_label": document["path"], "sha256": actual})
    for key, value in document.items():
        if key.endswith("_path") and type(value) is str:
            paths[key[:-5]] = value
        elif key == "path" and type(value) is str and not embedded:
            paths[""] = value
    for key, value in document.items():
        here = label + "/" + key
        if key in SHA_MAP_FIELDS:
            require(type(value) is dict, "File SHA map: " + here)
            for name, expected in value.items():
                check_file(resolve_reference(name, owner), expected, here + "/" + name)
        elif key in ARTIFACT_MAP_FIELDS:
            require(type(value) is dict, "Artifact descriptor map: " + here)
            for name, descriptor in value.items():
                require(type(descriptor) is dict and "sha256" in descriptor, "Artifact SHA descriptor")
                check_file(resolve_reference(name, owner), descriptor["sha256"], here + "/" + name, descriptor.get("bytes"))
        elif (key == "sha256" or key.endswith("_sha256")) and value is not None:
            if embedded and key == "sha256":
                continue
            if key in NON_FILE_SHA_FIELDS:
                require(valid_sha(value), "Saved non-file digest format: " + here)
                OPAQUE_FIELDS.append({"owner": str(owner), "field": here, "reason": "Saved mathematical encoding; digest not regenerated"})
                continue
            prefix = "" if key == "sha256" else key[:-7]
            require(prefix in paths, "Unbound SHA field requires an explicit file path: " + here)
            size_key = "bytes" if not prefix else prefix + "_bytes"
            bound = paths[prefix]
            path = bound if isinstance(bound, Path) else resolve_reference(bound, owner)
            check_file(path, value, here, document.get(size_key))
        elif key not in {"text", "path"} and type(value) in (dict, list):
            if owner.name.endswith(".geometry.json") and key in GEOMETRY_PAYLOAD_FIELDS:
                OPAQUE_FIELDS.append({"owner": str(owner), "field": here, "reason": "Geometry payload parsed as strict JSON only; no geometry or incidence recomputed"})
            else:
                metadata_hashes(value, owner, here, paths)
    guard()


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
    text = prose_only(path.read_text(encoding="utf-8"))
    starts = [match.end() for match in re.finditer(r"!?\[[^\]\n]*\]\(", text)]
    starts.extend(match.end() for match in re.finditer(r"^\s{0,3}\[(?!\^)[^\]\n]+\]:\s*", text, re.M))
    result = []
    for start in starts:
        link = destination(text, start)
        parsed = urlsplit(link)
        if parsed.scheme or parsed.netloc or link.startswith("#") or not parsed.path:
            continue
        target = (path.parent / unquote(parsed.path)).resolve()
        require(target.exists(), "Missing local Markdown target: " + str(path) + ": " + link)
        result.append({"source": str(path.relative_to(ROOT)), "destination": link, "target": str(target)})
    return result


def existing_saved_status():
    producer = load(DATA / "odd-cover-unselected-expanded-residual.json")
    review = load(DATA / "odd-cover-unselected-expanded-residual-result-review.json")
    encoder = load(DATA / "expanded-class1-completion.json")
    for name, document in (("residual", producer), ("geometry-review", review), ("encoder", encoder)):
        require(all(document[key] is True for key in ("complete", "input_binding_complete", "input_binding_unchanged_at_end")),
                "Saved completed input binding: " + name)
    require(review["verdict"] == "PASS" and review["audit_complete"] is True
            and review["execution_chain_verified"] is True, "Saved independent original-geometry PASS")
    require([item["class_index"] for item in review["classes"]] == [1, 2]
            and all(item["geometry_audit_complete"] is True for item in review["classes"]), "Both saved geometry audits complete")
    first, second = review["classes"]
    require(first["verified_allowed_variable_count"] == 1821 and first["verified_residual_row_count"] == 1848
            and first["extendibility"] is None and first["fixed_seed_infeasibility_certified"] is False,
            "Geometry review alone leaves class-1 completion unknown")
    require(second["fixed_original_row_farkas_verified"] is True and second["fractional_infeasibility_certified"] is True
            and second["extendibility"] is False and second["farkas_certificate"]["rhs_dot_product"] == -1
            and second["farkas_certificate"]["verified_original_column_count"] == 1828,
            "Saved class-2 original-row Farkas acceptance; certificate not recomputed")
    require(encoder["variable_count"] == 1821 and encoder["residual_row_count"] == encoder["alo_clause_count"] == 1848
            and encoder["pairwise_amo_clause_count"] == 41139
            and encoder["total_clause_count"] == encoder["readback_clause_count"] == 42987
            and encoder["cnf_readback_complete"] is True and encoder["geometry_review_accepted"] is True
            and encoder["auxiliary_variables"] == 0 and encoder["additional_assumptions"] == []
            and encoder["symmetry_restriction_applied"] is False and encoder["extendibility"] is None,
            "Saved complete original-row CNF encoding, without a satisfiability conclusion")
    for stem in ("odd-cover-unselected-expanded-residual", "odd-cover-unselected-expanded-residual-result-review", "expanded-class1-completion"):
        execution = load(DATA / (stem + ".execution.json"))
        footer = execution["stdout_json"]
        require(type(execution["exit_code"]) is int and execution["exit_code"] == 0
                and execution["invocations"] == 1 and execution["source_mutated_after_run"] is False,
                "Saved unique successful actual execution: " + stem)
        require(footer["complete"] is True and footer["within_budget"] is True and footer["exit_code"] == 0,
                "Saved successful postwrite footer: " + stem)
        for key, limit in (("total_process_cpu_seconds_after_report_write_and_hash", CPU_BUDGET),
                           ("peak_rss_bytes_after_report_write_and_hash", RSS_BUDGET)):
            value = footer[key]
            require(type(value) in (int, float) and 0 <= value < limit, "Saved postwrite budget: " + stem + ": " + key)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paths", type=Path, required=True)
    parser.add_argument("--expected-count", type=int, required=True)
    args = parser.parse_args()
    require(PREPARATION_COMPLETE and type(FINAL_SCOPE) is list and FINAL_SCOPE,
            "PREPARATION_INCOMPLETE: final manifest and documentation pins are required")
    require(args.paths.is_absolute(), "External manifest path must be absolute")
    require(not OUTPUT.exists(), "Preserve the unique integration report; no retry")
    resource.setrlimit(resource.RLIMIT_CPU, (1, 1))
    signal.signal(signal.SIGPROF, lambda *_: (_ for _ in ()).throw(BudgetStop("0.65 absolute process CPU signal guard reached")))
    signal.setitimer(signal.ITIMER_PROF, max(0.001, CPU_GUARD - process_time()))
    report = {
        "status": "INCOMPLETE", "created_utc": datetime.now(timezone.utc).isoformat(), "source_path": str(SELF),
        "scope": "Listed syntax, local Markdown targets, strict JSON and frozen file metadata only; no research result recomputed",
        "result_scope_boundaries": FINAL_SCOPE, "batch_paths": [], "python_syntax_paths": [], "json_syntax_paths": [],
        "markdown_paths": [], "other_artifact_paths": [], "local_markdown_links": [],
        "hash_checks": HASH_CHECKS, "embedded_text_hash_checks": EMBEDDED_CHECKS, "opaque_metadata_fields": OPAQUE_FIELDS,
        "issues": ISSUES, "check_invocations": 1, "subprocesses_started": 0, "project_modules_imported": [],
        "solver_invocations": 0, "checker_invocations": 0, "geometry_or_matrix_computation_performed": False,
        "cnf_or_proof_replayed": False, "global_nonexistence_claimed": False,
        "json_policy": "UTF-8 object with no duplicate keys, nonstandard numeric constants or nonfinite numeric values",
        "file_reference_policy": "Explicit absolute or unambiguous relative paths; dependencies outside the manifest are stream-hashed only, never parsed or imported",
        "preparation_hash_boundary": "Embedded path/text/SHA triples hash their historical UTF-8 text, not a revised file named by the historical path",
        "markdown_policy": "Local target existence only; no fragment or external checks; canonical journal/forum may receive later appendices",
        "only_new_output": str(OUTPUT), "cpu_budget_seconds": CPU_BUDGET, "rss_budget_bytes": RSS_BUDGET,
        "early_total_process_cpu_stop_seconds": CPU_GUARD, "early_rss_stop_bytes": RSS_GUARD,
        "resource_measurement_boundary": "Absolute process CPU includes startup/imports and report write; JSON values precede serialization, stdout samples after JSON close and excludes its own serialization/printing; RSS is sampled",
    }
    with OUTPUT.open("x", encoding="utf-8") as output:
        try:
            manifest = args.paths.read_bytes()
            names = [line.strip() for line in manifest.decode("utf-8").splitlines() if line.strip()]
            require(len(names) == len(set(names)) == args.expected_count and args.expected_count > 0,
                    "Final manifest count and unique names")
            require(all(name.startswith("research/binary-q-fano-plane/") and ".." not in Path(name).parts for name in names),
                    "Project-relative manifest entries required")
            require(not any(Path(name).name.startswith("expanded-class1-completion-run") for name in names),
                    "Solver runner and its outputs belong to a separate batch")
            LISTED.update((ROOT / name).resolve() for name in names)
            require(len(LISTED) == len(names), "Manifest must not contain path aliases")
            require(LISTED == {(WORK / name).resolve() for name in FROZEN} | CANONICAL | {SELF},
                    "Manifest must exactly match final frozen artifacts, four canonical documents and this source")
            require(OUTPUT.resolve() not in LISTED, "Integration output is added only after manifest freeze")
            report.update(source_sha256=digest(SELF), input_path_list=str(args.paths.resolve()),
                          input_path_list_sha256=sha256(manifest).hexdigest(), batch_paths=names)
            for name, expected in FROZEN.items():
                check_file(WORK / name, expected, "author-frozen:" + name)
            for name in names:
                path = (ROOT / name).resolve()
                require(path.is_file(), "Missing listed file: " + name)
                try:
                    if path.suffix == ".py":
                        ast.parse(path.read_text(encoding="utf-8"), filename=name)
                        report["python_syntax_paths"].append(name)
                    elif path.suffix == ".json":
                        document = load(path)
                        metadata_hashes(document, path, path.name, implicit_paths(path))
                        del document
                        report["json_syntax_paths"].append(name)
                    elif path.suffix == ".md":
                        report["local_markdown_links"].extend(markdown_links(path))
                        report["markdown_paths"].append(name)
                    else:
                        report["other_artifact_paths"].append(name)
                    guard()
                except Exception as error:
                    ISSUES.append({"path": name, "error": repr(error)})
            for label, action in (("saved-original-geometry-and-encoding", existing_saved_status),):
                try:
                    action()
                except Exception as error:
                    ISSUES.append({"group": label, "error": repr(error)})
            require(args.paths.read_bytes() == manifest, "Frozen manifest changed during integration")
            for path, expected in HASH_CACHE.items():
                require(raw_digest(path) == expected, "Hashed file changed during integration: " + str(path))
            report["status"] = "PASS: listed syntax, local links and frozen evidence metadata" if not ISSUES else "FAIL: integration issues recorded"
        except BudgetStop as error:
            report.update(status="INCOMPLETE: integration budget stop", budget_stop=str(error))
        except Exception as error:
            ISSUES.append({"group": "integration", "error": repr(error)})
            report["status"] = "FAIL: integration issues recorded"
        finally:
            signal.setitimer(signal.ITIMER_PROF, 0)
            report.update(cpu_seconds_before_report_serialization=process_time(), peak_rss_bytes=rss(),
                          unique_files_stream_hashed=len(HASH_CACHE), batch_path_count=len(report["batch_paths"]))
            json.dump(report, output, indent=2, allow_nan=False)
            output.write("\n")
    final_cpu, final_rss = process_time(), rss()
    within_budget = final_cpu < CPU_BUDGET and final_rss < RSS_BUDGET
    complete = report["status"].startswith("PASS:") and within_budget
    print(json.dumps({"status": report["status"] if within_budget else "INCOMPLETE: postwrite resource budget exceeded",
                      "complete": complete, "within_budget": within_budget, "issues": ISSUES,
                      "python": len(report["python_syntax_paths"]), "json": len(report["json_syntax_paths"]),
                      "markdown": len(report["markdown_paths"]), "other_artifacts": len(report["other_artifact_paths"]),
                      "links": len(report["local_markdown_links"]), "file_hash_checks": len(HASH_CHECKS),
                      "embedded_text_hash_checks": len(EMBEDDED_CHECKS), "cpu_seconds": final_cpu,
                      "peak_rss_bytes": final_rss, "report": str(OUTPUT)}, allow_nan=False), flush=True)
    raise SystemExit(0 if complete else 1)


if __name__ == "__main__":
    main()
