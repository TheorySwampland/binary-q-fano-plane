"""Finite cross-check of the excluded nineteen-focal-point equality case.

The accompanying proof is geometric. These small enumerations independently
record all choices of the seven isotropic extensions of the lines of J.
"""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path

from finite_geometry import enumerate_subspaces, span_vectors
from symplectic_probe import alternating, objects


def verify():
    planes, _ = objects()
    pointsets = [set(span_vectors(b)) - {0} for b in planes]
    j_points = {1, 4, 5, 16, 17, 20, 21}
    outside = set(range(1, 64)) - j_points
    lines = sorted({tuple(sorted(s & j_points)) for s in pointsets
                    if len(s & j_points) == 3})
    options = [[i for i, s in enumerate(pointsets) if s & j_points == set(line)]
               for line in lines]
    assert len(lines) == 7 and all(len(c) == 2 for c in options)
    stars = {}
    for p in sorted(j_points):
        through = [i for i, s in enumerate(pointsets) if p in s]
        stars[p] = [set(chosen) for chosen in combinations(through, 5)
                    if all(len(pointsets[i] & pointsets[j]) == 1
                           for i, j in combinations(chosen, 2))]
        assert len(stars[p]) == 6
    histogram, packs = Counter(), set()
    for bits in product((0, 1), repeat=7):
        chosen = {options[i][bit] for i, bit in enumerate(bits)}
        full, success = set(chosen), []
        for p in sorted(j_points):
            three = {i for i in chosen if p in pointsets[i]}
            assert len(three) == 3
            extensions = [star for star in stars[p] if three <= star]
            assert len(extensions) <= 1
            if extensions:
                full |= extensions[0]
                success.append(p)
        histogram[len(success)] += 1
        if len(success) == 7:
            assert len(full) == 21
            assert all(len(pointsets[i] & pointsets[j]) <= 1
                       for i, j in combinations(full, 2))
            packs.add(tuple(sorted(full)))
    assert histogram == {0: 8, 3: 56, 4: 56, 7: 8}
    assert len(packs) == 8
    records = []
    all_binary_planes = [(b, set(span_vectors(b)) - {0})
                         for b in enumerate_subspaces(6, 3)]
    nonisotropic = []
    for basis, points in all_binary_planes:
        radical = [p for p in points if all(alternating(p, q) == 0 for q in points)]
        if len(radical) == 1:
            nonisotropic.append((basis, points, radical[0]))
    missing_star_cases = Counter()
    for chosen in sorted(packs):
        # Potential full stars are not necessarily actual full stars. Check
        # every possible actual five/six-point subset separately: equality's
        # admissible nonisotropic planes cannot supply the missing J degrees.
        for size in (5, 6):
            for focal in combinations(sorted(j_points), size):
                focal = set(focal)
                actual = [pointsets[i] for i in chosen
                          if len(pointsets[i] & j_points) == 3
                          or bool(pointsets[i] & focal)]
                assert len(actual) == 7 + 2*size
                actual_degrees = Counter(p for s in actual for p in s)
                for basis, points, radical in nonisotropic:
                    if actual_degrees[radical] != 3:
                        continue
                    if any(len(points & old) > 1 for old in actual):
                        continue
                    assert not points & j_points
                assert all(actual_degrees[p] == 3 for p in j_points - focal)
                missing_star_cases[size] += 1
        selected = [pointsets[i] for i in chosen]
        degrees = Counter(p for s in selected for p in s)
        assert all(degrees[p] == 5 for p in j_points)
        assert Counter(degrees[p] for p in outside) == {1: 28, 3: 28}
        candidates = []
        for basis, s, radical in nonisotropic:
            if s & j_points or any(len(s & old) > 1 for old in selected):
                continue
            if degrees[radical] == 3:
                candidates.append((basis, s, radical))
        assert len(candidates) == 56
        profile = Counter((degrees[p], sum(p in s for _, s, r in candidates),
                           sum(p == r for _, s, r in candidates)) for p in outside)
        assert profile == {(1, 12, 0): 28, (3, 2, 2): 28}
        assert all(Counter(degrees[p] for p in s) == {1: 6, 3: 1}
                   for _, s, _ in candidates)
        records.append({
            'isotropic_blocks': [list(planes[i]) for i in chosen],
            'nonisotropic_candidates': [list(b) for b, _, _ in candidates],
            'candidate_radicals': [r for _, _, r in candidates],
            'outside_point_profile': [
                {'isotropic_degree': k[0], 'candidate_degree': k[1],
                 'candidate_radical_degree': k[2], 'points': v}
                for k, v in sorted(profile.items())],
        })
    return {
        'scope': 'finite corroboration of the nineteen-focal equality obstruction',
        'J_points': sorted(j_points), 'binary_line_extension_choices': 128,
        'potential_full_star_point_histogram': dict(sorted(histogram.items())),
        'actual_missing_star_cases_verified': dict(sorted(missing_star_cases.items())),
        'seven_star_packing_count': len(packs), 'packings': records,
        'required_nonisotropic_blocks_in_equality_case': 24,
        'required_nonisotropic_incidences_at_degree_three_points': 56,
        'maximum_such_incidences_per_candidate': 1,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    report = verify()
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'packings'}, indent=2))


if __name__ == '__main__':
    main()
