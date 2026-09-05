"""Check affine extension parity for the explicit ruling section, without SAT."""

from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import resource
import signal
from time import monotonic, process_time

import affine_relation_symmetry
import finite_geometry
import independent_probe
import section_parity


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError("Choose a fresh output path")
    resource.setrlimit(resource.RLIMIT_CPU, (1, 2))
    signal.alarm(3)
    cpu, wall = process_time(), monotonic()
    raw = args.input.read_bytes()
    source = json.loads(raw)
    blocks = section_parity.check_section(source)
    ambient = section_parity.ambient_geometry()
    parity, geometric, sizes = section_parity.section_rows(blocks, ambient)
    results = {"parity": section_parity.system(parity),
               "geometric": section_parity.system(geometric),
               "combined": section_parity.system(parity + geometric)}
    lines, complements = ambient[:2]
    residual = [j for j, line in enumerate(lines) if not any(line <= block for block in blocks)]
    assert len(residual) == 336
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    assert peak < 100_000_000
    report = {
        "status": "PASS: exact affine necessary-condition analysis completed",
        "scope": "Only the explicit ruling section; consistency does not prove extension.",
        "input_path": str(args.input), "input_sha256": sha256(raw).hexdigest(),
        "source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "dependencies": {Path(module.__file__).name: sha256(Path(module.__file__).read_bytes()).hexdigest()
                         for module in (section_parity, affine_relation_symmetry, finite_geometry, independent_probe)},
        "variables": 1344, "rows_each_family": 1953, **results,
        "combined_free_bits": 1344 - results["combined"]["coefficient_rank"],
        "point_row_direction_count_histogram": sizes,
        "residual_directions": [{"nonzero_points": sorted(lines[j]), "complement_basis": complements[j]}
                                for j in residual],
        "ordered_parity_augmented_rows_hex": [hex(row) for row in parity],
        "ordered_geometric_augmented_rows_hex": [hex(row) for row in geometric],
        "row_encoding": "bit0 RHS; bit(4*j+i+1) quotient coordinate i of residual direction j",
        "complete_design_found": False, "solver_called": False,
        "cpu_seconds": process_time() - cpu, "wall_seconds": monotonic() - wall,
        "peak_rss_bytes": peak,
    }
    with args.output.open("x") as handle:
        json.dump(report, handle, indent=2)
        handle.write("\n")
    signal.alarm(0)
    print(json.dumps({k: report[k] for k in ("status", "parity", "geometric", "combined", "combined_free_bits",
                                           "cpu_seconds", "wall_seconds", "peak_rss_bytes")}))


if __name__ == "__main__":
    main()
