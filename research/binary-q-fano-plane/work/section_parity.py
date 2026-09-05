"""Compare two affine parity systems on the 18 C9 section representatives.

Only finite geometry and exact binary linear algebra are used. Consistent
systems include an explicit assignment checked against every original row.
"""

from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import resource
import signal
import sys
from time import process_time

from affine_relation_symmetry import Basis
from finite_geometry import span_vectors
from independent_probe import all_lines, dot


def ambient_geometry():
    lines = sorted(all_lines(), key=lambda line: tuple(sorted(line)))
    complement = []
    for line in lines:
        span, extra = set(line) | {0}, []
        for j in range(6):
            unit = 1 << j
            if unit not in span:
                extra.append(unit)
                span |= {x ^ unit for x in tuple(span)}
        assert len(extra) == 4
        complement.append(extra)
    characters = [[sum(dot(a, unit) << k for k, unit in enumerate(basis))
                   for basis in complement] for a in range(64)]
    hyperplanes = {a: frozenset(x for x in range(1, 64) if not dot(a, x))
                  for a in range(1, 64)}
    parity_pattern = [(a, d, [j for j, line in enumerate(lines)
                              if d in line and line <= flat])
                      for a, flat in hyperplanes.items() for d in sorted(flat)]
    assert len(parity_pattern) == 1953
    assert all(len(incident) == 15 for _, _, incident in parity_pattern)
    fourspaces, geometric_pattern = [], []
    for annihilator in lines:
        flat = frozenset(x for x in range(1, 64)
                         if all(not dot(a, x) for a in annihilator))
        assert len(flat) == 15
        inside = [j for j, line in enumerate(lines) if line <= flat]
        assert len(inside) == 35
        fourspaces.append((flat, inside))
        for a in sorted(annihilator):
            geometric_pattern.append((a, inside))
    return lines, complement, characters, hyperplanes, parity_pattern, fourspaces, geometric_pattern


def system(rows):
    basis = Basis(rows)
    remainder, certificate = basis.reduce(1)
    consistent = bool(remainder)
    result = {"coefficient_rank": len(basis) - int(not consistent),
              "augmented_rank": len(basis), "consistent": consistent}
    if consistent:
        assignment = 1
        for lead, (row, _) in sorted(basis.pivots.items()):
            assert lead > 0
            if dot(row, assignment):
                assignment ^= 1 << lead
        assert all(not dot(row, assignment) for row in rows)
        result["particular_original_assignment_hex"] = hex(assignment >> 1)
    else:
        value = 0
        for i in range(len(rows)):
            if (certificate >> i) & 1:
                value ^= rows[i]
        assert value == 1
        result["contradiction_source_mask_hex"] = hex(certificate)
    digest = sha256()
    for row in rows:
        digest.update(row.to_bytes(326, "little"))
    result["ordered_augmented_rows_sha256"] = digest.hexdigest()
    return result


def section_rows(blocks, ambient, full=False):
    lines, _, characters, hyperplanes, parity_pattern, fourspaces, geometric_pattern = ambient
    covered = {j for j, line in enumerate(lines) if any(line <= block for block in blocks)}
    assert len(covered) == 315
    residual = list(range(651)) if full else [j for j in range(651) if j not in covered]
    assert len(residual) == (651 if full else 336)
    shifts = {j: 4 * i + 1 for i, j in enumerate(residual)}
    degrees = {}
    for a, flat in hyperplanes.items():
        internal = [block for block in blocks if block <= flat]
        assert len(internal) == 5
        degrees[a] = Counter(point for block in internal for point in block)
    parity, sizes = [], Counter()
    for a, d, incident in parity_pattern:
        allowed = [j for j in incident if j in shifts]
        target = 5 - degrees[a][d]
        if not full:
            assert len(allowed) == 2 * target
        sizes[len(allowed)] += 1
        row = sum(characters[a][j] << shifts[j] for j in allowed)
        parity.append(row | (target & 1))
    geometric = [sum(characters[a][j] << shifts[j] for j in inside if j in shifts)
                 for a, inside in geometric_pattern]
    if not full:
        for flat, inside in fourspaces:
            internal = sum(block <= flat for block in blocks)
            assert internal in (0, 1)
            assert sum(j in shifts for j in inside) == 20 - 4 * internal
    return parity, geometric, dict(sorted(sizes.items()))


def check_section(report):
    blocks = [frozenset(span_vectors(basis)) - {0} for basis in report["blocks"]]
    assert len(blocks) == len(set(blocks)) == 45
    assert all(len(block) == 7 for block in blocks)
    assert all(len(left & right) <= 1 for i, left in enumerate(blocks)
               for right in blocks[i + 1:])
    degree = Counter(point for block in blocks for point in block)
    assert len(degree) == 63 and set(degree.values()) == {5}
    return blocks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path(__file__).with_name(
        "data") / "section-diversity.json")
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name(
        "data") / "section-parity.json")
    args = parser.parse_args()
    started = process_time()

    def stop(*_):
        raise TimeoutError("The nine-second CPU preparation limit was reached")

    signal.signal(signal.SIGXCPU, stop)
    resource.setrlimit(resource.RLIMIT_CPU, (9, 10))
    content = args.input.read_bytes()
    source = json.loads(content)
    assert len(source["representatives"]) == 18
    ambient = ambient_geometry()
    results = []
    for index, representative in enumerate(source["representatives"]):
        blocks = check_section(representative)
        parity, geometric, sizes = section_rows(blocks, ambient)
        first = system(parity)
        geometry_result = system(geometric)
        combined = system(parity + geometric)
        results.append({"representative_index": index,
                        "orbit_representative": representative["orbit_representative"],
                        "variables": 1344, "rows_each_family": 1953,
                        "parity": first, "geometric": geometry_result,
                        "combined": combined,
                        "geometric_rank_added_to_parity": combined["coefficient_rank"] - first["coefficient_rank"],
                        "combined_free_bits": 1344 - combined["coefficient_rank"],
                        "point_row_length_histogram": sizes,
                        "section_packing_and_degree_independently_checked": True})
    # The full-direction operator is common to all sections. Only its RHS
    # depends on the first section; this comparison does not assume that every
    # deleted-column operator has the same rank.
    parity, geometric, _ = section_rows(check_section(source["representatives"][0]), ambient, True)
    full = {"variables": 2604, "parity": system(parity),
            "geometric": system(geometric), "combined": system(parity + geometric)}
    histogram = Counter((r["parity"]["coefficient_rank"],
                         r["geometric"]["coefficient_rank"],
                         r["combined"]["coefficient_rank"],
                         r["combined"]["consistent"]) for r in results)
    report = {"scope": "Exact E1 and four-space affine parity on 18 saved C9 section representatives; no SAT",
              "input_path": str(args.input), "input_sha256": sha256(content).hexdigest(),
              "input_claimed_scope": source["scope"],
              "representative_count": len(results),
              "rank_consistency_histogram": [list(key) + [count] for key, count in sorted(histogram.items())],
              "full_direction_operator": full, "representatives": results,
              "row_encoding": "bit0 RHS; bit(4*j+i+1) quotient coordinate i of residual direction j",
              "all_consistent_assignments_checked_on_every_original_row": True,
              "complete_design_found": False,
              "cpu_seconds": process_time() - started,
              "maximum_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (
                  1 if sys.platform == "darwin" else 1024)}
    assert report["maximum_rss_bytes"] < 1_000_000_000
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: report[k] for k in (
        "scope", "representative_count", "rank_consistency_histogram", "cpu_seconds",
        "maximum_rss_bytes")}, indent=2))
    print(json.dumps({"full_direction_ranks": {
        name: [full[name]["coefficient_rank"], full[name]["consistent"]]
        for name in ("parity", "geometric", "combined")}}, indent=2))


if __name__ == "__main__":
    main()
