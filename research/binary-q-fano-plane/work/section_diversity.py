"""Enumerate regular 45-block sections invariant under one order-nine group.

The order-nine symmetry is imposed only on the six-dimensional section. Its
possible seven-dimensional extensions are not required to have that symmetry.
Distinct point-graph invariants certify that the eighteen normalizer classes
are also distinct under GL(6,2).
"""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
from time import process_time

import finite_geometry as fg
from independent_probe import mul


def build():
    geometry = fg.build_geometry(6)
    index = {basis: i for i, basis in enumerate(geometry.plane_basis)}
    powers = [1]
    for _ in range(62):
        powers.append(mul(powers[-1], 2))
    assert len(set(powers)) == 63
    multiplier = powers[7]
    permutation = [index[fg.reduced_basis([mul(x, multiplier) for x in basis], 6)]
                   for basis in geometry.plane_basis]
    remaining = set(range(len(permutation)))
    all_orbits, good = [], []
    owner = {}
    while remaining:
        seed = min(remaining)
        orbit, current = [], seed
        while current not in orbit:
            orbit.append(current)
            current = permutation[current]
        assert current == seed
        remaining.difference_update(orbit)
        all_orbits.append(orbit)
        lines = [line for plane in orbit for line in geometry.plane_lines[plane]]
        if len(lines) != len(set(lines)):
            continue
        points = Counter(point for plane in orbit
                         for point in fg.span_vectors(geometry.plane_basis[plane])[1:])
        profile = tuple(points[point] for point in powers[:7])
        for j in range(7):
            assert all(points[powers[j + 7 * k]] == profile[j] for k in range(9))
        for plane in orbit:
            owner[plane] = len(good)
        good.append({'planes': orbit, 'line_set': set(lines), 'profile': profile})
    assert Counter(map(len, all_orbits)) == {9: 155}
    assert len(good) == 99
    adjacency = [sum(1 << j for j in range(len(good))
                     if j != i and not (good[i]['line_set'] & good[j]['line_set']))
                 for i in range(len(good))]
    regular = []

    def visit(selected, available, degree):
        if len(selected) == 5:
            assert degree == (5,) * 7
            regular.append(selected)
            return
        if available.bit_count() < 5 - len(selected):
            return
        while available:
            bit = available & -available
            available ^= bit
            i = bit.bit_length() - 1
            new_degree = tuple(x + y for x, y in zip(degree, good[i]['profile']))
            if max(new_degree) <= 5:
                visit(selected + (i,), available & adjacency[i], new_degree)

    visit((), (1 << len(good)) - 1, (0,) * 7)
    assert len(regular) == 756
    regular_set = set(regular)
    actions = []
    for frobenius in range(6):
        for shift in range(7):
            def transform(x):
                for _ in range(frobenius):
                    x = mul(x, x)
                return mul(x, powers[shift])
            action = [owner[index[fg.reduced_basis(
                [transform(x) for x in geometry.plane_basis[item['planes'][0]]], 6)]]
                for item in good]
            assert len(set(action)) == len(good)
            actions.append(action)
    classes = {}
    for section in regular:
        images = {tuple(sorted(action[i] for i in section)) for action in actions}
        assert images <= regular_set
        key = min(images)
        classes.setdefault(key, []).append(section)
    assert len(classes) == 18 and set(map(len, classes.values())) == {42}
    return geometry, good, adjacency, regular, classes


def graph_profile(neighborhoods):
    counts = Counter()
    for i, j in combinations(range(len(neighborhoods)), 2):
        counts[(int(bool(neighborhoods[i] & (1 << j))),
                (neighborhoods[i] & neighborhoods[j]).bit_count())] += 1
    return [[edge, common, count] for (edge, common), count in sorted(counts.items())]


def section_report(geometry, good, representative, orbit_size):
    planes = sorted(plane for i in representative for plane in good[i]['planes'])
    masks = [geometry.plane_mask[plane] for plane in planes]
    point_degree = Counter(point for plane in planes
                           for point in fg.span_vectors(geometry.plane_basis[plane])[1:])
    line_degree = Counter(line for plane in planes for line in geometry.plane_lines[plane])
    assert len(planes) == 45 and set(point_degree.values()) == {5}
    assert len(point_degree) == 63 and len(line_degree) == 315
    assert set(line_degree.values()) == {1}
    focal = set()
    fiveflat_profiles = Counter()
    for basis in fg.enumerate_subspaces(6, 5):
        flat = fg.vector_mask(basis)
        internal = [mask for mask in masks if mask & flat == mask]
        assert len(internal) == 5
        common = (1 << 64) - 1
        degrees = Counter()
        for mask in internal:
            common &= mask
            for point in range(1, 64):
                degrees[point] += bool(mask & (1 << point))
        if common:
            assert common.bit_count() == 1
            focal.add(common.bit_length() - 1)
        profile = Counter(degrees[point] for point in range(1, 64) if flat & (1 << point))
        fiveflat_profiles[tuple(profile[j] for j in range(6))] += 1
    point_graph = [0] * 63
    for mask in masks:
        points = [point for point in range(1, 64) if mask & (1 << point)]
        for point in points:
            point_graph[point - 1] |= sum(1 << (q - 1) for q in points if q != point)
    block_graph = [sum(1 << j for j in range(45) if i != j and masks[i] & masks[j])
                   for i in range(45)]
    assert set(map(int.bit_count, point_graph)) == {30}
    assert set(map(int.bit_count, block_graph)) == {28}
    return {
        'orbit_representative': list(representative), 'normalizer_orbit_size': orbit_size,
        'block_count': 45, 'covered_lines': 315, 'residual_directions': 336,
        'point_degree': 5, 'focal_points': sorted(focal),
        'selected_orbits_that_are_point_spreads': sum(good[i]['profile'] == (1,) * 7
                                                      for i in representative),
        'fiveflat_internal_degree_profile_histogram': [[list(k), v] for k, v in sorted(fiveflat_profiles.items())],
        'point_coblock_graph_common_neighbor_histogram': graph_profile(point_graph),
        'block_intersection_graph_common_neighbor_histogram': graph_profile(block_graph),
        'blocks': [list(geometry.plane_basis[plane]) for plane in planes],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    started = process_time()
    geometry, good, adjacency, regular, classes = build()
    reports = [section_report(geometry, good, representative, len(orbit))
               for representative, orbit in sorted(classes.items())]
    invariant_groups = {}
    for i, report in enumerate(reports):
        key = json.dumps([report['fiveflat_internal_degree_profile_histogram'],
                          report['point_coblock_graph_common_neighbor_histogram'],
                          report['block_intersection_graph_common_neighbor_histogram']])
        invariant_groups.setdefault(key, []).append(i)
    result = {
        'scope': 'all regular 45-block sections invariant under multiplication by g^7 in GF(64)',
        'plane_group_orbits': 155, 'internally_line_disjoint_orbits': 99,
        'orbit_point_profile_histogram': [[list(profile), count] for profile, count in
                                         sorted(Counter(item['profile'] for item in good).items())],
        'compatibility_degree_histogram': dict(sorted(Counter(mask.bit_count() for mask in adjacency).items())),
        'compatible_regular_five_orbit_sets': [list(section) for section in regular],
        'normalizer_classes': len(reports),
        'invariant_partition_of_normalizer_classes': list(invariant_groups.values()),
        'full_linear_equivalence_classification_complete': len(invariant_groups) == len(reports),
        'orbit_catalog': [{'planes': [list(geometry.plane_basis[p]) for p in item['planes']],
                           'point_profile': list(item['profile'])} for item in good],
        'representatives': reports,
        'cpu_seconds': process_time() - started,
        'complete_design_found': False,
    }
    args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k not in
                      ('orbit_catalog', 'representatives', 'compatible_regular_five_orbit_sets',
                       'orbit_point_profile_histogram')}, indent=2))


if __name__ == '__main__':
    main()
