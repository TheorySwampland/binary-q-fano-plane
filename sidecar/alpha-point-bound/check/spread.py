"""Independent finite check on lines in PG(3,2). Python 3, standard library.

A vector is a four-bit integer. A line is a frozenset of three such labels.
Unlike the Lean computation this program does not pack records into integers.
The exhaustive check uses a single basis because all spreads are enumerated.
"""

from collections import Counter, defaultdict
from itertools import combinations

POINTS = frozenset(range(1, 16))
BASIS = (1, 2, 4, 8)
LINES = {frozenset((x, y, x ^ y)) for x, y in combinations(POINTS, 2)}


def partitions(unused):
    """Generate a partition once, through its line on the least unused point."""
    if not unused:
        yield frozenset()
        return
    x = min(unused)
    for line in LINES:
        if x in line and line <= unused:
            for rest in partitions(unused - line):
                yield rest | {line}


def signature(spread):
    result = []
    for x in BASIS:
        (line,) = (line for line in spread if x in line)
        # x is a basis vector. Clear that bit in either secondary point.
        y, z = line - {x}
        if (y & ~x) != (z & ~x):
            raise ArithmeticError("Inconsistent quotient representative")
        result.append(y & ~x)
    return tuple(result)


def check_signatures(spreads):
    keys = {s: signature(s) for s in spreads}
    classes = defaultdict(list)
    for s in spreads:
        classes[keys[s]].append(s)
    pairs = 0
    for s, t in combinations(spreads, 2):
        if s.isdisjoint(t):
            pairs += 1
            key = tuple(a ^ b for a, b in zip(keys[s], keys[t]))
            classes[key].append(s | t)

    comparisons = 0
    for key, records in classes.items():
        for s, t in combinations(records, 2):
            comparisons += 1
            if s.isdisjoint(t):
                raise ArithmeticError((key, s, t))

    print(f"{len(LINES)} lines, {len(spreads)} spreads, {pairs} unordered disjoint pairs")
    print(f"{len(classes)} signatures, {comparisons} comparisons, 0 disjoint collisions")
    print("Class size -> frequency", sorted(Counter(map(len, classes.values())).items()))
    if (len(LINES), len(spreads), pairs, len(classes), comparisons) != (35, 56, 840, 728, 174):
        raise ArithmeticError("Unexpected size of the signature table")


def rank(points):
    span = {0}
    for x in points:
        span.update({x ^ y for y in span})
    return len(span).bit_length() - 1


def check_loci(spreads):
    """Use whole lines and their linear span, independently of the record test."""
    neighbors = {
        i: {j for j, other in enumerate(spreads) if i < j and spread.isdisjoint(other)}
        for i, spread in enumerate(spreads)
    }
    incident = [{x: line for line in spread for x in line} for spread in spreads]
    coplanar = {}
    triples = Counter()
    for i, js in neighbors.items():
        for j in js:
            for k in js & neighbors[j]:
                locus = {
                    x for x in POINTS
                    if rank(incident[i][x] | incident[j][x] | incident[k][x]) == 3
                }
                coplanar[i, j, k] = locus
                triples[len(locus), rank(locus)] += 1

    quartets = Counter()
    for i, j, k in coplanar:
        for m in neighbors[i] & neighbors[j] & neighbors[k]:
            locus = POINTS.difference(*(coplanar[t] for t in combinations((i, j, k, m), 3)))
            quartets[len(locus), rank(locus)] += 1

    print("Locus (size, rank) -> frequency")
    print("Triples", sorted(triples.items()))
    print("Quartets", sorted(quartets.items()))
    if triples != {(2, 2): 3360, (7, 3): 840} or quartets != {(2, 2): 6720, (7, 3): 840}:
        raise ArithmeticError("Unexpected locus distribution")


if __name__ == "__main__":
    catalog = list(partitions(POINTS))
    check_signatures(catalog)
    check_loci(catalog)
