"""Search arbitrary binary planes for small improvements of a saved packing.

The static scan exhausts all exchanges deleting up to three old blocks. An
optional deterministic random walk also takes neutral one-block exchanges;
failure along that walk is not an exhaustive statement about its component.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
import random
import time

import finite_geometry as fg


def independent_subset(candidates, size, line_masks):
    """Return size pairwise line-disjoint candidates, or None exhaustively."""
    if size == 0:
        return []
    for offset, plane in enumerate(candidates):
        if len(candidates) - offset < size:
            break
        rest = [other for other in candidates[offset + 1:]
                if not line_masks[plane] & line_masks[other]]
        if len(rest) < size - 1:
            continue
        tail = independent_subset(rest, size - 1, line_masks)
        if tail is not None:
            return [plane] + tail
    return None


def neighborhood(geometry, chosen):
    owner = {}
    for plane in chosen:
        for line in geometry.plane_lines[plane]:
            assert line not in owner
            owner[line] = plane
    groups = defaultdict(list)
    for plane, lines in enumerate(geometry.plane_lines):
        if plane not in chosen:
            old = frozenset(owner[line] for line in lines if line in owner)
            groups[old].append(plane)
    return groups


def improve(geometry, chosen, line_masks, max_removed):
    groups = neighborhood(geometry, chosen)
    histogram = Counter()
    for old, candidates in groups.items():
        histogram[len(old)] += len(candidates)
    checks = Counter()
    free = groups.get(frozenset(), [])
    if free:
        return set(), [free[0]], histogram, checks, groups
    single = {p: groups.get(frozenset([p]), []) for p in chosen}
    for p in sorted(chosen):
        candidates = single[p]
        checks[1] += 1
        addition = independent_subset(candidates, 2, line_masks)
        if addition:
            return {p}, addition, histogram, checks, groups
    for p, q in combinations(sorted(chosen), 2):
        candidates = single[p] + single[q] + groups.get(frozenset([p, q]), [])
        checks[2] += 1
        if len(candidates) < 3:
            continue
        addition = independent_subset(candidates, 3, line_masks)
        if addition:
            return {p, q}, addition, histogram, checks, groups
    if max_removed >= 3:
        # A gain using only candidates with singleton old neighborhoods would
        # contain a one-to-two gain. Those have already been excluded above.
        # Thus a three-deletion improvement uses a candidate of old degree 2
        # or 3; these sets enumerate every possible deletion set containing it.
        triples = set()
        for old in groups:
            if len(old) == 3:
                triples.add(old)
            elif len(old) == 2:
                triples.update(old | {p} for p in chosen - old)
        for old in sorted(triples, key=lambda group: tuple(sorted(group))):
            points = sorted(old)
            candidates = [plane for size in (1, 2, 3)
                          for subset in combinations(points, size)
                          for plane in groups.get(frozenset(subset), [])]
            checks[3] += 1
            if len(candidates) < 4:
                continue
            addition = independent_subset(candidates, 4, line_masks)
            if addition:
                return set(old), addition, histogram, checks, groups
    return None, None, histogram, checks, groups


def run(source, seconds=0.0, seed=0, max_removed=2):
    started = time.monotonic()
    raw = json.loads(source.read_text())
    blocks = raw['blocks'] if isinstance(raw, dict) else raw
    geometry = fg.build_geometry()
    index = {basis: i for i, basis in enumerate(geometry.plane_basis)}
    chosen = {index[fg.reduced_basis(b)] for b in blocks}
    assert len(chosen) == len(blocks)
    line_masks = [sum(1 << line for line in lines) for lines in geometry.plane_lines]
    original = len(chosen)
    rng = random.Random(seed)
    events = []
    neutral_steps = 0
    initial_scan = None
    visited = {frozenset(chosen)}
    while True:
        removed, added, histogram, checks, groups = improve(
            geometry, chosen, line_masks, max_removed)
        scan = {'old_conflict_count_histogram': dict(sorted(histogram.items())),
                'removal_sets_checked': dict(sorted(checks.items())),
                'exhausted_no_improvement': removed is None}
        if initial_scan is None:
            initial_scan = scan
        if removed is not None:
            chosen.difference_update(removed)
            chosen.update(added)
            events.append({'deleted_plane_indices': sorted(removed),
                           'added_plane_indices': added, 'block_count': len(chosen),
                           'after_neutral_steps': neutral_steps})
            if len(chosen) == 381:
                break
            continue
        if time.monotonic() - started >= seconds:
            break
        moves = [(next(iter(old)), p) for old, new in groups.items()
                 if len(old) == 1 for p in new]
        rng.shuffle(moves)
        for old, new in moves:
            candidate = frozenset((chosen - {old}) | {new})
            if candidate not in visited:
                chosen = set(candidate)
                visited.add(candidate)
                neutral_steps += 1
                break
        else:
            break
    result_blocks = [list(geometry.plane_basis[i]) for i in sorted(chosen)]
    verification = fg.verify_blocks(result_blocks)
    assert not verification['malformed_blocks']
    assert not verification['duplicate_plane_indices']
    assert not verification['multiply_covered_line_count']
    assert verification['uncovered_line_count'] == 2667 - 7 * len(chosen)
    return {'source': source.name, 'seed': seed, 'walk_seconds': seconds,
            'max_deleted_blocks': max_removed,
            'elapsed_wall_seconds': time.monotonic() - started,
            'initial_block_count': original, 'final_block_count': len(chosen),
            'initial_scan': initial_scan, 'final_scan': scan,
            'neutral_steps': neutral_steps, 'improvement_events': events,
            'verification': verification, 'blocks': result_blocks}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--seconds', type=float, default=0.0)
    parser.add_argument('--seed', type=int, default=0)
    parser.add_argument('--max-removed', type=int, choices=(2, 3), default=2)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if not 0 <= args.seconds <= 60:
        parser.error('seconds must lie in [0, 60]')
    result = run(args.source, args.seconds, args.seed, args.max_removed)
    args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'blocks'}, indent=2))


if __name__ == '__main__':
    main()
