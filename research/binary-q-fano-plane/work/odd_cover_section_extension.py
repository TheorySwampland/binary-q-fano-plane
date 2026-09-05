"""Prepare the exact seven-dimensional extension of the explicit new section.

This module never calls a solver. The 78 selected ORIGINAL G rows, together
with the exact-cover-implied P rows, span all 1953 original G equations.
Both the CNF plus XOR input and its proof-ready pure CNF expansion are saved.
"""

from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import resource
import shutil
import signal
import sys
from time import monotonic, process_time

import affine_search as encoding
import finite_geometry
import section_parity


WORK = Path(__file__).resolve().parent
DATA = WORK / "data"
SECTION = DATA / "odd-cover-section-construction.json"
PARITY = DATA / "odd-cover-section-parity.json"
DEFAULT_PREFIX = DATA / "odd-cover-section-extension"
OFFSET_START = 24193


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def artifact(prefix, suffix):
    return Path(str(prefix) + suffix)


def save(path, value):
    with path.open("x") as handle:
        json.dump(value, handle, separators=(",", ":"))
        handle.write("\n")


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def peak_rss():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)


def check_memory():
    if peak_rss() >= 145_000_000:
        raise MemoryError("Preparation RSS guard reached")


def load_geometry():
    """Read the new section, rebuild its cells, and match its exact P/G input."""
    section_source = json.loads(SECTION.read_text())
    parity_source = json.loads(PARITY.read_text())
    assert section_source["source_sha256"] == digest(WORK / "odd_cover_section_construction.py")
    assert section_source["geometry_source_sha256"] == digest(Path(finite_geometry.__file__))
    assert parity_source["input_sha256"] == digest(SECTION)
    assert parity_source["source_sha256"] == digest(WORK / "odd_cover_section_parity.py")
    for name, expected in parity_source["dependencies"].items():
        assert digest(WORK / name) == expected, name
    section = section_parity.check_section(section_source)
    assert all(all(0 < x < 64 for x in block) for block in section)
    ambient = section_parity.ambient_geometry()
    p_rows, g_rows, _ = section_parity.section_rows(section, ambient)
    assert p_rows == [int(x, 16) for x in parity_source["ordered_parity_augmented_rows_hex"]]
    assert g_rows == [int(x, 16) for x in parity_source["ordered_geometric_augmented_rows_hex"]]
    assert len(p_rows) == len(g_rows) == 1953
    all_lines, complements = ambient[:2]
    residual_indices = [j for j, line in enumerate(all_lines) if not any(line <= block for block in section)]
    residual = [all_lines[j] for j in residual_indices]
    assert [sorted(line) for line in residual] == section_source["uncovered_lines"]
    residual_records = [{"nonzero_points": sorted(all_lines[j]), "complement_basis": complements[j]}
                        for j in residual_indices]
    assert residual_records == parity_source["residual_directions"]
    assert len(residual) == 336
    cells = [[] for _ in range(2352)]
    pair_index = {pair: 336 + j for j, pair in enumerate(combinations(range(64), 2))}
    by_line, coordinate_labels = [], []
    for j, line in enumerate(residual):
        labels = {}
        for value in range(16):
            representative = 0
            for i in bits(value):
                representative ^= residual_records[j]["complement_basis"][i]
            affine = frozenset(representative ^ d for d in (set(line) | {0}))
            assert affine not in labels
            labels[affine] = value
        cosets = sorted(labels, key=lambda affine: tuple(sorted(affine)))
        assert len(cosets) == 16 and set().union(*cosets) == set(range(64))
        by_line.append(cosets)
        coordinate_labels.append([labels[affine] for affine in cosets])
        for k, affine in enumerate(cosets):
            variable = 16 * j + k + 1
            cells[j].append(variable)
            for pair in combinations(sorted(affine), 2):
                cells[pair_index[pair]].append(variable)
    assert all(len(cell) == 16 and len(set(cell)) == 16 for cell in cells)
    check_memory()
    return section_source, residual_records, residual, cells, by_line, coordinate_labels, p_rows, g_rows


def original_g_basis(p_rows, g_rows):
    """Select short original G rows, with full augmented-row provenance."""
    pivots, independent_p, selected_g = {}, [], []

    def reduce(row):
        source = 0
        while row:
            lead = row.bit_length() - 1
            if lead not in pivots:
                break
            old, old_source = pivots[lead]
            row ^= old
            source ^= old_source
        return row, source

    for index, original in enumerate(p_rows):
        row, source = reduce(original)
        if row:
            assert row.bit_length() > 1, "Inconsistent P equations"
            pivots[row.bit_length() - 1] = row, source ^ (1 << index)
            independent_p.append(index)
    assert len(independent_p) == 733
    order = sorted(range(len(g_rows)), key=lambda index: (g_rows[index].bit_count(), index))
    for index in order:
        row, source = reduce(g_rows[index])
        if row:
            assert row.bit_length() > 1, "Inconsistent combined equations"
            position = len(selected_g)
            selected_g.append(index)
            pivots[row.bit_length() - 1] = row, source ^ (1 << (1953 + position))
    assert len(selected_g) == 78 and len(pivots) == 811
    source_rows = p_rows + [g_rows[index] for index in selected_g]
    expansions = []
    for original in g_rows:
        remainder, source = reduce(original)
        assert remainder == 0
        actual = 0
        for index in bits(source):
            actual ^= source_rows[index]
        assert actual == original
        expansions.append({"p_mask_hex": hex(source & ((1 << 1953) - 1)),
                           "selected_g_mask_hex": hex(source >> 1953)})
    check_memory()
    return {
        "parity_input_sha256": digest(PARITY),
        "original_p_row_count": 1953, "original_g_row_count": 1953,
        "p_rank": 733, "combined_rank": 811, "remaining_offset_bits": 533,
        "independent_original_p_indices": independent_p,
        "selected_original_g_indices": selected_g,
        "selected_original_g_augmented_rows_hex": [hex(g_rows[index]) for index in selected_g],
        "selection_order": "Increasing original G coefficient weight, then original zero-based row index",
        "combination_encoding": "p_mask bit i selects original P[i]; selected_g_mask bit j selects G[selected_original_g_indices[j]]; XOR includes RHS bit0",
        "all_original_g_expansions": expansions,
        "all_1953_augmented_identities_checked": True,
        "selected_original_g_independent_modulo_p": True,
    }


def xor_gate(cnf, a, b, result):
    cnf.add((a, b, -result))
    cnf.add((a, -b, result))
    cnf.add((-a, b, result))
    cnf.add((-a, -b, -result))


def add_xor(cnf, variables, rhs):
    assert len(variables) >= 2
    accumulator, chain = variables[0], []
    for variable in variables[1:-1]:
        output = cnf.new()
        xor_gate(cnf, accumulator, variable, output)
        chain.append(output)
        accumulator = output
    final = variables[-1]
    if rhs:
        cnf.add((accumulator, final))
        cnf.add((-accumulator, -final))
    else:
        cnf.add((-accumulator, final))
        cnf.add((accumulator, -final))
    return chain


def prepare(prefix):
    cpu, wall = process_time(), monotonic()
    if list(prefix.parent.glob(prefix.name + ".*")):
        raise FileExistsError("Choose a fresh prefix; previous artifacts are never overwritten")
    section, records, residual, cells, by_line, labels, p_rows, g_rows = load_geometry()
    certificate = original_g_basis(p_rows, g_rows)
    cnf = encoding.CNF(artifact(prefix, ".base.cnf"), 5376)
    for cell in cells:
        encoding.exactly_one(cnf, cell, "product")
    assert cnf.variables == 24192 and cnf.clauses == 105840
    gauge = encoding.translation_gauge(cnf, residual, cells, by_line, "full")
    assert gauge["clauses"] == 13
    gauge["checked_initial_coset_pairs"] = gauge.pop("checked_translation_orbits")
    gauge["translation_group_size"] = 64
    gauge["ordered_pair_translation_orbit_count"] = 4
    offsets = [[cnf.new() for _ in range(4)] for _ in residual]
    assert offsets[0][0] == OFFSET_START and cnf.variables == 25536
    link_start = cnf.clauses
    for j in range(336):
        for variable, value in zip(cells[j], labels[j]):
            match = [bit if value & (1 << i) else -bit for i, bit in enumerate(offsets[j])]
            for literal in match:
                cnf.add((-variable, literal))
            cnf.add((variable, *(-literal for literal in match)))
    assert cnf.clauses - link_start == 26880 and cnf.clauses == 132733
    base_summary = cnf.finish()
    check_memory()
    xor_rows = []
    for index in certificate["selected_original_g_indices"]:
        row = g_rows[index]
        # bits(row >> 1) are zero-based offset coordinates.
        variables = [OFFSET_START + bit for bit in bits(row >> 1)]
        assert all(OFFSET_START <= variable <= 25536 for variable in variables)
        assert row & 1 == 0 and len(variables) >= 2
        xor_rows.append({"original_g_index": index, "variables": variables, "rhs": bool(row & 1)})
    full = encoding.CNF(artifact(prefix, ".cnf"), 25536)
    with artifact(prefix, ".base.cnf").open() as source:
        assert source.readline().strip() == "p cnf 25536 132733"
        shutil.copyfileobj(source, full.body)
    full.clauses = 132733
    chain_start = full.variables, full.clauses
    chains = [add_xor(full, row["variables"], row["rhs"]) for row in xor_rows]
    full_summary = full.finish()
    assert full.variables - chain_start[0] == sum(len(row["variables"]) - 2 for row in xor_rows)
    assert full.clauses - chain_start[1] == sum(4 * len(row["variables"]) - 6 for row in xor_rows)
    save(artifact(prefix, ".geometry.json"), {
        "section_input_sha256": digest(SECTION), "parity_input_sha256": digest(PARITY),
        "section_bases": section["blocks"], "residual_directions": records,
        "cosets": [[sorted(affine) for affine in cosets] for cosets in by_line],
        "coset_coordinate_labels": labels, "offset_variables": offsets, "exact_cover_cells": cells,
        "primary_variable_rule": "Variable 16*j+k+1 selects cosets[j][k]",
        "cell_order": "Residual directions0..335, then lexicographic pairs of points0..63",
    })
    save(artifact(prefix, ".basis-certificate.json"), certificate)
    save(artifact(prefix, ".xor.json"), {"variables": 25536, "rows": xor_rows})
    save(artifact(prefix, ".xor-chain.json"), {"initial_variables": 25536,
        "gate_definition": "Each chain entry equals preceding accumulator XOR next original variable; final accumulator XOR last variable equals rhs",
        "auxiliary_variables_by_selected_g": chains,
        "variables_added": full.variables - chain_start[0], "clauses_added": full.clauses - chain_start[1]})
    dependency_paths = [Path(__file__), Path(encoding.__file__), Path(finite_geometry.__file__),
                        WORK / "odd_cover_section_construction.py", WORK / "odd_cover_section_parity.py"]
    parity_record = json.loads(PARITY.read_text())
    dependency_paths.extend(WORK / name for name in parity_record["dependencies"])
    manifest = {
        "status": "PREPARED: no solver invoked",
        "scope": "Exact extension of the single explicit new 45-plane section into F2^7, modulo the lossless full translation gauge",
        "section_input": {"path": str(SECTION), "sha256": digest(SECTION)},
        "parity_input": {"path": str(PARITY), "sha256": digest(PARITY)},
        "source_bindings": {path.name: digest(path) for path in dependency_paths},
        "primary_variables": 5376, "original_exact_cover_cells": 2352,
        "product_exact_one_clauses": 105840, "translation_gauge": gauge,
        "offset_variables": 1344, "offset_link_clauses": 26880,
        "base_cnf": base_summary, "pure_cnf": full_summary,
        "selected_original_g_rows": 78,
        "selected_g_weight_histogram": dict(sorted(Counter(len(row["variables"]) for row in xor_rows).items())),
        "p_rank": 733, "combined_rank": 811, "combined_affine_free_bits_before_gauge": 533,
        "original_p_implied_by_exact_cover": True,
        "artifacts": {}, "solver_called": False,
        "sat_validation_requirement": "All original2352 exact-cover cells and independent finite_geometry.verify_blocks on the381 reconstructed original7D planes",
        "unsat_scope": "Only the extension of this fixed new45-plane section, and only after an independently verified proof",
        "preparation_cpu_limit_seconds": 2, "preparation_rss_budget_bytes": 150_000_000,
        "preparation_rss_stop_bytes": 145_000_000,
        "memory_guard_scope": "RSS high-water checked at preparation phase boundaries; no OS resident-memory cap claimed",
    }
    for suffix in (".base.cnf", ".cnf", ".geometry.json", ".basis-certificate.json", ".xor.json", ".xor-chain.json"):
        path = artifact(prefix, suffix)
        manifest["artifacts"][suffix] = {"path": str(path), "sha256": digest(path), "bytes": path.stat().st_size}
    check_memory()
    manifest.update({"preparation_cpu_seconds": process_time() - cpu,
                     "preparation_wall_seconds": monotonic() - wall, "preparation_peak_rss_bytes": peak_rss()})
    assert manifest["preparation_cpu_seconds"] < 2 and manifest["preparation_peak_rss_bytes"] < 150_000_000
    save(artifact(prefix, ".encoding.json"), manifest)
    return manifest


def checked_inputs(prefix):
    manifest = json.loads(artifact(prefix, ".encoding.json").read_text())
    for key in ("section_input", "parity_input"):
        item = manifest[key]
        assert digest(Path(item["path"])) == item["sha256"]
    for name, expected in manifest["source_bindings"].items():
        assert digest(WORK / name) == expected, name
    for item in manifest["artifacts"].values():
        path = Path(item["path"])
        assert path.stat().st_size == item["bytes"] and digest(path) == item["sha256"]
    return manifest


def validate_witness(prefix, witness_path, output_prefix):
    """Check saved SAT assignments against original cells and all ambient lines."""
    manifest = checked_inputs(prefix)
    witness = witness_path.read_text()
    lines = witness.splitlines()
    assert any(line.strip() in ("SAT", "s SATISFIABLE") for line in lines)
    values = {}
    raw_mode = any(line.strip() == "SAT" for line in lines)
    for line in lines:
        fields = line.split()
        if not fields or fields[0] in ("c", "s", "SAT"):
            continue
        if fields[0] == "v":
            fields = fields[1:]
        elif not raw_mode:
            continue
        for literal in map(int, fields):
            if literal:
                assert abs(literal) <= manifest["pure_cnf"]["variables"]
                assert abs(literal) not in values or values[abs(literal)] == (literal > 0)
                values[abs(literal)] = literal > 0
    geometry = json.loads(artifact(prefix, ".geometry.json").read_text())
    chosen = {variable for variable, value in values.items() if value and variable <= 5376}
    assert len(chosen) == 336
    assert all(sum(variable in chosen for variable in cell) == 1 for cell in geometry["exact_cover_cells"])
    blocks = [list(basis) for basis in geometry["section_bases"]]
    for variable in sorted(chosen):
        j, k = divmod(variable - 1, 16)
        points = geometry["residual_directions"][j]["nonzero_points"] + [64 | x for x in geometry["cosets"][j][k]]
        blocks.append(list(finite_geometry.reduced_basis(points)))
    assert len(blocks) == 381
    report = finite_geometry.verify_blocks(blocks)
    assert report["valid"]
    report.update({"original_exact_cover_cells_checked": 2352,
                   "input_encoding_sha256": digest(artifact(prefix, ".encoding.json")),
                   "witness_sha256": digest(witness_path), "solver_called_by_verifier": False})
    save(artifact(output_prefix, ".candidate.json"), {"blocks": blocks})
    save(artifact(output_prefix, ".validation.json"), report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prefix", type=Path, default=DEFAULT_PREFIX)
    parser.add_argument("--validate-witness", type=Path)
    parser.add_argument("--validation-prefix", type=Path)
    args = parser.parse_args()
    if args.validate_witness:
        if args.validation_prefix is None:
            parser.error("--validation-prefix is required for SAT validation")
        print(json.dumps(validate_witness(args.prefix, args.validate_witness, args.validation_prefix)))
        return
    def stop(*_):
        raise TimeoutError("Preparation CPU guard reached")
    resource.setrlimit(resource.RLIMIT_CPU, (2, 2))
    signal.signal(signal.SIGPROF, stop)
    signal.setitimer(signal.ITIMER_PROF, max(0.01, 1.8 - process_time()))
    try:
        report = prepare(args.prefix)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    print(json.dumps({key: report[key] for key in ("status", "base_cnf", "pure_cnf", "selected_g_weight_histogram",
                                                  "preparation_cpu_seconds", "preparation_wall_seconds", "preparation_peak_rss_bytes")}))


if __name__ == "__main__":
    main()
