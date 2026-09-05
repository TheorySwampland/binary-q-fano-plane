"""Prepare and run one explicitly bounded CLI experiment of the full model."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import resource
import sys

import affine_cover_cli_probe as cli
import affine_cover_search as runtime
import affine_search as io
from finite_geometry import verify_blocks


DATA = Path(__file__).resolve().parent / "data"
SOURCE = DATA / "global-cover-cut"
PREFLIGHT = DATA / "global-cover-cli-probe"
EXPECTED_SHAPE = (2646, 11178)


def inputs():
    encoding = json.loads(SOURCE.with_suffix(".encoding.json").read_text())
    assert encoding["source_sha256"] == io.file_hash(Path(__file__).with_name("global_cover_cut.py"))
    for suffix, item in encoding["file"].items():
        assert io.file_hash(SOURCE.with_suffix(suffix)) == item["sha256"]
    variables, clauses = runtime.read_cnf(SOURCE.with_suffix(".cnf"))
    xor = json.loads(SOURCE.with_suffix(".xor.json").read_text())
    assert (variables, len(clauses), len(xor["row_variables"])) == (35419, 180347, 2667)
    assert xor["all_right_sides"] is True
    return encoding, variables, clauses, xor


def prepare(prefix, probe):
    if any(DATA.glob(prefix.name + ".*")):
        raise FileExistsError("Choose a fresh prefix")
    encoding, variables, clauses, xor = inputs()
    preflight_hash = None
    if not probe:
        checked(PREFLIGHT)
        preflight = json.loads(PREFLIGHT.with_suffix(".result.json").read_text())
        assert preflight["run_config_sha256"] == io.file_hash(PREFLIGHT.with_suffix(".run-config.json"))
        assert preflight["coverage_matrix_initialized"]
        preflight_hash = io.file_hash(PREFLIGHT.with_suffix(".result.json"))
    assert io.file_hash(cli.BINARY) == cli.BINARY_SHA256
    conversion = cli.write_extended(prefix.with_suffix(".cnf"), variables, clauses, xor["row_variables"])
    config = {"scope": encoding["scope"], "probe_only": probe,
              "native_cpu_seconds": 1 if probe else 45, "outer_seconds": 2 if probe else 50,
              "conflict_budget": 1 if probe else None, "threads": 1,
              "maxmatrixrows": 20000, "maxmatrixcols": 40000, "autodisablegauss": False,
              "source_encoding_sha256": io.file_hash(SOURCE.with_suffix(".encoding.json")),
              "binary_sha256": cli.BINARY_SHA256, "binary_path": str(cli.BINARY),
              "source_sha256": {name: io.file_hash(Path(__file__).with_name(name)) for name in
                  ("global_cover_cli_search.py", "affine_cover_cli_probe.py", "affine_cover_search.py",
                   "affine_search.py", "finite_geometry.py")},
              "extended_dimacs_sha256": io.file_hash(prefix.with_suffix(".cnf")),
              "conversion": conversion, "preflight_result_sha256": preflight_hash,
              "expected_initial_coverage_shape": list(EXPECTED_SHAPE), "proof_enabled": False}
    io.save_json(prefix.with_suffix(".run-config.json"), config)
    print(json.dumps({"event": "prepared_global_cli", "tag": prefix.name, "probe_only": probe,
                      "variables": variables, "ordinary_clauses": len(clauses), "native_xor_rows": 2667}), flush=True)


def checked(prefix):
    config = json.loads(prefix.with_suffix(".run-config.json").read_text())
    inputs()
    assert io.file_hash(SOURCE.with_suffix(".encoding.json")) == config["source_encoding_sha256"]
    assert io.file_hash(prefix.with_suffix(".cnf")) == config["extended_dimacs_sha256"]
    assert io.file_hash(cli.BINARY) == config["binary_sha256"]
    for name, expected in config["source_sha256"].items():
        path = Path(__file__).with_name(name)
        archived = PREFLIGHT.with_suffix(".runner-before-diagnostic-fix.py")
        if prefix == PREFLIGHT and name == Path(__file__).name and archived.exists():
            # The completed preflight retains its exact executed source. Only
            # subsequent diagnostic parsing changed; native inputs did not.
            path = archived
        assert io.file_hash(path) == expected
    if not config["probe_only"]:
        assert io.file_hash(PREFLIGHT.with_suffix(".result.json")) == config["preflight_result_sha256"]
        preflight = json.loads(PREFLIGHT.with_suffix(".result.json").read_text())
        assert preflight["coverage_matrix_initialized"]
        assert preflight["run_config_sha256"] == io.file_hash(PREFLIGHT.with_suffix(".run-config.json"))
        probe_config = checked(PREFLIGHT)
        for key in ("source_encoding_sha256", "extended_dimacs_sha256", "binary_sha256",
                    "maxmatrixrows", "maxmatrixcols", "autodisablegauss", "threads"):
            assert probe_config[key] == config[key], key
    return config


def first_round_diagnostics(log):
    marker = "c [find&init matx] performing matrix init"
    sections = log.split(marker, 2)
    first_round = sections[0] + marker + sections[1] if len(sections) > 1 else ""
    result = cli.matrix_diagnostics(first_round, expected_shape=EXPECTED_SHAPE)
    # Fixed-width CLI printing omits padding when columns have five digits.
    # Retain literal contexts while accepting both 'x 5348' and 'x11178'.
    for record in result["selected_matrices"]:
        shape = re.search(r"\b(\d+)[ \t]+x[ \t]*(\d+)\b", "\n".join(record["literal_shape_context"]))
        if shape:
            record.update(rows=int(shape.group(1)), columns=int(shape.group(2)))
    initialized = set(result["initialized_matrix_ids"])
    good = any((item.get("rows"), item.get("columns")) == EXPECTED_SHAPE
               and item["matrix_id"] in initialized for item in result["selected_matrices"])
    result["expected_matrix_selected_and_initialized"] = good
    return result, good


def validate(prefix):
    # Native output remains intact before any validation; validation is outside the timed child.
    lines = prefix.with_suffix(".cli-result").read_text().splitlines()
    assert lines[0].strip() == "SAT"
    values = list(map(int, " ".join(lines[1:]).split()))
    assert values[-1] == 0
    values = values[:-1]
    assert len(values) == 35419 and {abs(v) for v in values} == set(range(1, 35420))
    positive = {v for v in values if v > 0}
    _, _, clauses, xor = inputs()
    assert all(any((abs(v) in positive) == (v > 0) for v in row) for row in clauses)
    assert all(sum(v in positive for v in row) % 2 == 1 for row in xor["row_variables"])
    chosen = sorted(v for v in positive if v <= 11811)
    assert len(chosen) == 381
    blocks = [xor["plane_bases"][v - 1] for v in chosen]
    io.save_json(prefix.with_suffix(".candidate.json"), {"blocks": blocks})
    result = verify_blocks(blocks, include_sections=True)
    io.save_json(prefix.with_suffix(".validation.json"), result)
    assert result["valid"]
    return result


def run(prefix):
    config = checked(prefix)
    for suffix in (".log", ".heartbeat.json", ".result.json", ".cli-result", ".candidate.json", ".validation.json"):
        if prefix.with_suffix(suffix).exists():
            raise FileExistsError("This prepared input was already run")
    command = [str(cli.BINARY), "--threads", "1", "--verb", "3", "--maxtime", str(config["native_cpu_seconds"]),
               "--maxmatrixrows", "20000", "--maxmatrixcols", "40000", "--autodisablegauss", "0",
               "--dumpresult", str(prefix.with_suffix(".cli-result"))]
    if config["conflict_budget"] is not None:
        command += ["--maxconfl", str(config["conflict_budget"])]
    command.append(str(prefix.with_suffix(".cnf")))
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    result = cli.run_monitored_cli(command, prefix, config["native_cpu_seconds"], config["outer_seconds"])
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    log = prefix.with_suffix(".log").read_text()
    # Matrix IDs may be reused at later initialization rounds. Match shapes
    # and initialized IDs only inside the first round, never across rounds.
    diagnostics, intended = first_round_diagnostics(log)
    result.update(scope=config["scope"], probe_only=config["probe_only"], gaussian_activity=diagnostics,
                  gaussian_activity_scope="First matrix-initialization round only; IDs cannot link to later rounds.",
                  coverage_matrix_initialized=bool(intended), proof_enabled=False, native_state_retained=False,
                  children_cpu_seconds=after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime,
                  run_config_sha256=io.file_hash(prefix.with_suffix(".run-config.json")),
                  status="UNKNOWN; no existence or nonexistence conclusion")
    dump_path = prefix.with_suffix(".cli-result")
    dump = dump_path.read_text() if dump_path.exists() else ""
    if result["return_code"] == 10 or dump.startswith("SAT\n"):
        try:
            result["independent_geometric_validation"] = validate(prefix)
            result["status"] = "SAT; complete design independently verified"
        except (AssertionError, OSError, ValueError, IndexError) as error:
            result.update(status="SAT response without a valid full candidate; no existence conclusion", validation_error=repr(error))
    elif result["return_code"] == 20 or dump.startswith("UNSAT"):
        result["status"] = "UNSAT response without a checked proof; no nonexistence conclusion"
    units = 1 if sys.platform == "darwin" else 1024
    result["separate_peak_sum_upper_bound_bytes"] = (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss + after.ru_maxrss) * units
    result["resource_note"] = "Child CPU includes the solver and ps sampler children; separate peak sum is a conservative bound, not a simultaneous measurement."
    io.save_json(prefix.with_suffix(".result.json"), result)
    print(json.dumps({key: result[key] for key in ("status", "elapsed_seconds", "children_cpu_seconds",
                      "coverage_matrix_initialized", "peak_combined_rss_bytes", "separate_peak_sum_upper_bound_bytes")}), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--probe", action="store_true")
    parser.add_argument("--run-prepared", action="store_true")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-z0-9-]+", args.tag):
        parser.error("Use lowercase letters, digits and hyphens")
    prefix = DATA / args.tag
    run(prefix) if args.run_prepared else prepare(prefix, args.probe)


if __name__ == "__main__":
    main()
