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


def check_boundary(spreads):
    """Test every triple with whole lines and then with quotient representatives."""
    planes = {
        frozenset(x for x in POINTS if (x & h).bit_count() % 2 == 0)
        for h in POINTS
    }
    incident = [{x: k for k in s for x in k} for s in spreads]
    other = [{x: min(k - {x}) for x, k in row.items()} for row in incident]
    neighbors = {
        i: {j for j, t in enumerate(spreads) if i < j and s.isdisjoint(t)}
        for i, s in enumerate(spreads)
    }

    # Through a pair of spread lines. A qualifying K is in neither spread.
    through, double_pair = {}, {}
    for i, js in neighbors.items():
        for j in js:
            hits = {
                k: frozenset(x for x in k if rank(k | incident[i][x] | incident[j][x]) == 3)
                for k in LINES
            }
            through[i, j] = hits
            choices = [k for k in LINES - spreads[i] - spreads[j] if len(hits[k]) >= 2]
            if len(choices) > 1:
                raise ArithmeticError("Two qualifying lines for a pair of spreads")
            double_pair[i, j] = frozenset().union(*(hits[k] for k in choices))

    def same(x, y, z):
        return y ^ z in (0, x)

    def double_at(triple, x):
        a, b, c = (other[t][x] for t in triple)
        for u, v in combinations(triple, 2):
            s = other[u][x] ^ other[v][x]
            if any(same(y, x, other[u][y] ^ other[v][y]) for y in (s, s ^ x)):
                return True
        r = a ^ b ^ c
        return any(
            all(not same(y, x, other[u][y] ^ other[v][y]) for u, v in combinations(triple, 2))
            for y in (r, r ^ x)
        )

    counts, normalized = Counter(), Counter()
    first = [frozenset((1, x, 1 ^ x)) for x in (2, 4, 8)]
    if [sum(k in s for s in spreads) for k in first] != [8, 8, 8]:
        raise ArithmeticError("Unexpected spread count on a line")
    for i, j in through:
        for k in neighbors[i] & neighbors[j]:
            triple = (i, j, k)
            pairs = tuple(combinations(triple, 2))
            forbidden = frozenset(
                x for x in POINTS if rank(incident[i][x] | incident[j][x] | incident[k][x]) == 3
            )
            apart = [line.difference(*(through[p][line] for p in pairs)) for line in LINES]
            three = frozenset().union(*(hits for hits in apart if len(hits) >= 2))
            two = frozenset().union(*(double_pair[p] for p in pairs))
            eligible = (two | three) - forbidden
            if {x for x in POINTS if same(x, other[i][x] ^ other[j][x], other[k][x])} != forbidden:
                raise ArithmeticError("Coplanarity tests disagree")
            if {x for x in POINTS - forbidden if double_at(triple, x)} != eligible:
                raise ArithmeticError("Double-point tests disagree")
            if forbidden in planes:
                case = "forbidden plane"
            elif len(forbidden) == 2 and eligible in planes and eligible.isdisjoint(forbidden):
                case = "plane of possible doubles"
            else:
                raise ArithmeticError("No plane as in the boundary lemma")
            counts[case] += 1
            if {incident[t][1] for t in triple} == set(first):
                # The three specified lines give exactly one ordering.
                normalized[case] += 1

    print("All disjoint triples", sorted(counts.items()))
    print("Normalized ordered triples", sorted(normalized.items()))
    if counts != {"forbidden plane": 840, "plane of possible doubles": 3360}:
        raise ArithmeticError("Unexpected triple count")
    if normalized != {"forbidden plane": 16, "plane of possible doubles": 104}:
        raise ArithmeticError("Unexpected normalized count")


if __name__ == "__main__":
    catalog = list(partitions(POINTS))
    check_signatures(catalog)
    check_loci(catalog)
    check_boundary(catalog)
