"""Reproduce exhaustive finite-geometry checks using independent enumerations."""

from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

from finite_geometry import (
    build_geometry,
    enumerate_subspaces,
    gaussian_binomial,
    intersection_dimension,
    reduced_basis,
    span_vectors,
    vector_mask,
    verify_blocks,
)


def digest_rows(rows) -> str:
    return sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


def independent_lines() -> set[int]:
    """All unordered pairs of distinct nonzero vectors generate a line."""
    return {
        (1 << left) | (1 << right) | (1 << (left ^ right))
        for left, right in combinations(range(1, 128), 2)
    }


def independent_planes(lines: set[int]) -> set[int]:
    """Extend every line by each vector outside it, without using RREF."""
    planes: set[int] = set()
    for line in lines:
        first_bit = line & -line
        left = first_bit.bit_length() - 1
        rest = line ^ first_bit
        right = (rest & -rest).bit_length() - 1
        for extra in range(1, 128):
            if line & (1 << extra):
                continue
            planes.add(
                line
                | (1 << extra)
                | (1 << (left ^ extra))
                | (1 << (right ^ extra))
                | (1 << (left ^ right ^ extra))
            )
    return planes


def run_checks() -> dict:
    geometry = build_geometry()
    counts = [sum(1 for _ in enumerate_subspaces(7, k)) for k in range(8)]
    assert counts == [1, 127, 2667, 11811, 11811, 2667, 127, 1]
    assert counts == [gaussian_binomial(7, k) for k in range(8)]

    lines_by_pairs = independent_lines()
    planes_by_extension = independent_planes(lines_by_pairs)
    assert set(geometry.line_mask) == lines_by_pairs
    assert set(geometry.plane_mask) == planes_by_extension
    assert len(set(geometry.line_mask)) == len(geometry.line_basis)
    assert len(set(geometry.plane_mask)) == len(geometry.plane_basis)

    line_degrees = Counter(line for lines in geometry.plane_lines for line in lines)
    assert set(map(len, geometry.plane_lines)) == {7}
    assert len(line_degrees) == 2667
    assert set(line_degrees.values()) == {31}
    point_line_degrees: Counter[int] = Counter()
    point_plane_degrees: Counter[int] = Counter()
    for basis in geometry.line_basis:
        assert reduced_basis(basis) == basis
        point_line_degrees.update(span_vectors(basis)[1:])
    for basis in geometry.plane_basis:
        assert reduced_basis(basis) == basis
        vectors = span_vectors(basis)[1:]
        point_plane_degrees.update(vectors)
        # Canonicalization must also agree for a different generating basis.
        a, b, c = basis
        assert reduced_basis((a ^ b, b ^ c, c)) == basis
    assert set(point_line_degrees.values()) == {63}
    assert set(point_plane_degrees.values()) == {651}

    ambient_intersection_profiles = {}
    for dimension in (3, 4, 5, 6):
        section_mask = vector_mask(tuple(1 << i for i in range(dimension)))
        actual = Counter(
            intersection_dimension(mask, section_mask) for mask in geometry.plane_mask
        )
        expected = {
            i: (2 ** ((dimension - i) * (3 - i)))
            * gaussian_binomial(dimension, i)
            * gaussian_binomial(7 - dimension, 3 - i)
            for i in range(4)
            if i <= dimension and 3 - i <= 7 - dimension
        }
        assert dict(actual) == expected
        ambient_intersection_profiles[str(dimension)] = dict(sorted(actual.items()))

    # Verify moment identities of the hypothetical design, without treating
    # these necessary arithmetic identities as an existence certificate.
    necessary_section_profiles = {
        4: [(136, 210, 35, 0), (128, 224, 28, 1)],
        5: [(0, 256, 120, 5)],
        6: [(0, 0, 336, 45)],
    }
    for dimension, profiles in necessary_section_profiles.items():
        for profile in profiles:
            assert sum(profile) == 381
            assert sum(profile[i] * ((1 << i) - 1) for i in range(4)) == 21 * ((1 << dimension) - 1)
            assert sum(profile[i] * gaussian_binomial(i, 2) for i in range(4)) == gaussian_binomial(dimension, 2)
    assert 381 * gaussian_binomial(4, 1) == 5715
    assert gaussian_binomial(7, 4) - 5715 == 6096
    assert 6096 * 15 == 127 * 720
    assert 6096 * 35 == 2667 * 80
    assert 6096 * 15 == (11811 - 381) * 8

    # Exercise rejection paths with known counts, and an equivalent non-RREF basis.
    empty = verify_blocks([])
    assert not empty["valid"] and empty["uncovered_line_count"] == 2667
    one = verify_blocks([[3, 6, 4]])
    assert not one["valid"] and one["line_multiplicity_histogram"] == {0: 2660, 1: 7}
    duplicate = verify_blocks([[1, 2, 4], [3, 6, 4]])
    assert not duplicate["valid"] and duplicate["distinct_block_count"] == 1
    assert duplicate["line_multiplicity_histogram"] == {0: 2660, 2: 7}
    dependent = verify_blocks([[1, 2, 3]])
    assert not dependent["valid"] and len(dependent["malformed_blocks"]) == 1
    invalid = verify_blocks([[1, 2, 128], [1, 2, True]])
    assert not invalid["valid"] and len(invalid["malformed_blocks"]) == 2
    overlap = verify_blocks([[1, 2, 4], [1, 2, 8]])
    assert not overlap["valid"] and overlap["line_multiplicity_histogram"] == {0: 2654, 1: 12, 2: 1}
    all_planes = verify_blocks(list(geometry.plane_basis))
    assert not all_planes["valid"] and all_planes["line_multiplicity_histogram"] == {31: 2667}

    return {
        "status": "all checks passed; no design constructed or excluded",
        "ambient_dimension": 7,
        "subspace_counts_by_dimension": counts,
        "independent_enumeration": {"line_count": len(lines_by_pairs), "plane_count": len(planes_by_extension)},
        "incidence": {"lines_per_plane": 7, "planes_per_line": 31, "lines_per_point": 63, "planes_per_point": 651, "line_plane_incidence_count": 82677},
        "ambient_plane_intersection_profiles": ambient_intersection_profiles,
        "necessary_design_section_profiles": necessary_section_profiles,
        "necessary_empty_four_space_counts": {"total": 6096, "through_point": 720, "through_line": 80, "through_nonblock_plane": 8, "inside_five_space": 16, "inside_hyperplane": 336},
        "sha256": {"line_basis": digest_rows(geometry.line_basis), "plane_basis": digest_rows(geometry.plane_basis), "plane_line_indices": digest_rows(geometry.plane_lines)},
        "verifier_rejection_checks": ["empty", "single", "equivalent_duplicate", "dependent", "out_of_range", "noninteger", "distinct_overlap", "all_planes"],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Also write the reproducible JSON report")
    args = parser.parse_args()
    report = json.dumps(run_checks(), indent=2) + "\n"
    print(report, end="")
    if args.output:
        args.output.write_text(report)


if __name__ == "__main__":
    main()
