"""Small, dependency-free binary subspace model and exact-cover verifier.

Vectors are integers whose binary digits are coordinates. A subspace is stored
as its unique reduced basis with pivots increasing from the least significant
bit. A nonzero-vector mask has bit v set exactly when v belongs to the subspace.
This module establishes no existence or nonexistence result for S_2(2,3,7).
"""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from itertools import combinations
import json
from pathlib import Path
from typing import Iterable, Iterator, Sequence


def gaussian_binomial(n: int, k: int, q: int = 2) -> int:
    """Count k-subspaces of F_q^n using exact integer arithmetic."""
    if n < 0 or q < 2:
        raise ValueError("Require n >= 0 and q >= 2")
    if k < 0 or k > n:
        return 0
    k = min(k, n - k)
    numerator = denominator = 1
    for i in range(k):
        numerator *= q ** (n - i) - 1
        denominator *= q ** (k - i) - 1
    quotient, remainder = divmod(numerator, denominator)
    if remainder:
        raise ArithmeticError("Gaussian binomial unexpectedly nonintegral")
    return quotient


def reduced_basis(vectors: Iterable[int], n: int = 7) -> tuple[int, ...]:
    """Return a canonical basis, rejecting vectors outside the ambient space."""
    rows: dict[int, int] = {}
    for vector in vectors:
        if type(vector) is not int or not 0 <= vector < 1 << n:
            raise ValueError(f"Vector must be an integer in [0, {1 << n})")
        value = vector
        for pivot in sorted(rows):
            if value & (1 << pivot):
                value ^= rows[pivot]
        if value:
            pivot = (value & -value).bit_length() - 1
            for old_pivot in rows:
                if rows[old_pivot] & (1 << pivot):
                    rows[old_pivot] ^= value
            rows[pivot] = value
    return tuple(rows[pivot] for pivot in sorted(rows))


def enumerate_subspaces(n: int, k: int) -> Iterator[tuple[int, ...]]:
    """Enumerate each binary k-subspace exactly once by reduced row echelon form."""
    if n < 0 or k < 0 or k > n:
        raise ValueError("Require 0 <= k <= n")
    for pivots in combinations(range(n), k):
        pivot_set = set(pivots)
        free_positions = [
            (row, column)
            for row, pivot in enumerate(pivots)
            for column in range(pivot + 1, n)
            if column not in pivot_set
        ]
        for assignment in range(1 << len(free_positions)):
            rows = [1 << pivot for pivot in pivots]
            for offset, (row, column) in enumerate(free_positions):
                if assignment & (1 << offset):
                    rows[row] |= 1 << column
            yield tuple(rows)


def span_vectors(basis: Sequence[int]) -> tuple[int, ...]:
    """List the span, including zero; callers supply an independent basis."""
    vectors = [0]
    for vector in basis:
        vectors += [old ^ vector for old in vectors]
    return tuple(sorted(vectors))


def vector_mask(basis: Sequence[int]) -> int:
    return sum(1 << vector for vector in span_vectors(basis) if vector)


def contained(inner_mask: int, outer_mask: int) -> bool:
    return inner_mask & outer_mask == inner_mask


def intersection_dimension(left_mask: int, right_mask: int) -> int:
    """A d-dimensional intersection has exactly 2^d - 1 nonzero vectors."""
    size_with_zero = (left_mask & right_mask).bit_count() + 1
    if size_with_zero & (size_with_zero - 1):
        raise ValueError("Input masks do not have a subspace intersection")
    return size_with_zero.bit_length() - 1


@dataclass(frozen=True)
class BinaryGeometry:
    n: int
    line_basis: tuple[tuple[int, ...], ...]
    plane_basis: tuple[tuple[int, ...], ...]
    line_mask: tuple[int, ...]
    plane_mask: tuple[int, ...]
    plane_lines: tuple[tuple[int, ...], ...]


def build_geometry(n: int = 7) -> BinaryGeometry:
    """Build all line-plane incidences; indices follow deterministic RREF order."""
    if n < 3:
        raise ValueError("Require n >= 3")
    lines = tuple(enumerate_subspaces(n, 2))
    planes = tuple(enumerate_subspaces(n, 3))
    line_masks = tuple(vector_mask(basis) for basis in lines)
    line_index = {mask: index for index, mask in enumerate(line_masks)}
    plane_masks: list[int] = []
    plane_lines: list[tuple[int, ...]] = []
    for basis in planes:
        vectors = span_vectors(basis)[1:]
        plane_masks.append(sum(1 << vector for vector in vectors))
        incident_lines = {
            line_index[(1 << left) | (1 << right) | (1 << (left ^ right))]
            for left, right in combinations(vectors, 2)
        }
        plane_lines.append(tuple(sorted(incident_lines)))
    return BinaryGeometry(
        n, lines, planes, line_masks, tuple(plane_masks), tuple(plane_lines)
    )


def section_profile(block_masks: Sequence[int], n: int, dimension: int) -> dict:
    """Count block intersection profiles for every subspace of one dimension."""
    profiles: Counter[tuple[int, int, int, int]] = Counter()
    for basis in enumerate_subspaces(n, dimension):
        section_mask = vector_mask(basis)
        counts = [0, 0, 0, 0]
        for block_mask in block_masks:
            counts[intersection_dimension(block_mask, section_mask)] += 1
        profiles[tuple(counts)] += 1
    return {
        ",".join(map(str, profile)): count
        for profile, count in sorted(profiles.items())
    }


def verify_blocks(blocks: object, *, include_sections: bool = False) -> dict:
    """Validate a candidate as a list of 381 bases, with three vectors per basis.

    Every line is checked independently. All malformed blocks, repeated blocks,
    uncovered lines and multiply covered lines make ``valid`` false.
    """
    geometry = build_geometry()
    plane_index = {
        basis: index for index, basis in enumerate(geometry.plane_basis)
    }
    if not isinstance(blocks, list):
        return {"valid": False, "error": "blocks must be a JSON list"}
    errors: list[dict] = []
    chosen: list[int] = []
    for index, block in enumerate(blocks):
        if not isinstance(block, (list, tuple)) or len(block) != 3:
            errors.append({"block_index": index, "error": "Expected three basis vectors"})
            continue
        try:
            basis = reduced_basis(block)
            if len(basis) != 3:
                raise ValueError("Block basis must have rank three")
        except ValueError as error:
            errors.append({"block_index": index, "error": str(error)})
            continue
        chosen.append(plane_index[basis])
    block_multiplicity = Counter(chosen)
    line_multiplicity = [0] * len(geometry.line_basis)
    for index in chosen:
        for line in geometry.plane_lines[index]:
            line_multiplicity[line] += 1
    uncovered = [i for i, count in enumerate(line_multiplicity) if count == 0]
    repeated = [i for i, count in enumerate(line_multiplicity) if count > 1]
    valid = (
        len(blocks) == 381
        and not errors
        and len(block_multiplicity) == len(blocks)
        and not uncovered
        and not repeated
    )
    report = {
        "valid": valid,
        "input_block_count": len(blocks),
        "valid_basis_count": len(chosen),
        "distinct_block_count": len(block_multiplicity),
        "malformed_blocks": errors,
        "duplicate_plane_indices": [i for i, count in block_multiplicity.items() if count > 1],
        "line_multiplicity_histogram": dict(sorted(Counter(line_multiplicity).items())),
        "uncovered_line_count": len(uncovered),
        "multiply_covered_line_count": len(repeated),
        "first_uncovered_line_bases": [geometry.line_basis[i] for i in uncovered[:10]],
        "first_multiply_covered_line_bases": [geometry.line_basis[i] for i in repeated[:10]],
    }
    if include_sections and valid:
        masks = [geometry.plane_mask[i] for i in chosen]
        report["section_profiles"] = {
            str(dimension): section_profile(masks, 7, dimension)
            for dimension in (4, 5, 6)
        }
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path, help="JSON list, or object with a blocks list")
    parser.add_argument("--sections", action="store_true", help="Check all 4-, 5-, 6-sections if valid")
    args = parser.parse_args()
    candidate = json.loads(args.candidate.read_text())
    if isinstance(candidate, dict):
        candidate = candidate.get("blocks")
    report = verify_blocks(candidate, include_sections=args.sections)
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report["valid"] else 1)


if __name__ == "__main__":
    main()
