"""Optional independent enumeration for the exposition.

Use actual point sets, line sets and containment in planes. No output
of this program is read by Lean.
"""

from collections import Counter, defaultdict
from itertools import combinations, product


points = frozenset(range(1, 16))
lines = sorted({frozenset((a, b, a ^ b)) for a, b in combinations(points, 2)},
               key=sorted)
planes = [frozenset(x for x in points if (x & h).bit_count() % 2 == 0)
          for h in points]
spreads = [frozenset(ls) for ls in combinations(lines, 5)
           if frozenset.union(*ls) == points]
assert len(spreads) == 56
ray = [{p: l for l in s for p in l} for s in spreads]
pairs = [(i, j) for i, j in combinations(range(56), 2) if not spreads[i] & spreads[j]]
assert len(pairs) == 840


def key(i, j=None):
    def component(p):
        a = min(ray[i][p] - {p})
        b = min(ray[j][p] - {p}) if j is not None else 0
        return min(a ^ b, a ^ b ^ p)
    return tuple(map(component, (1, 2, 4, 8)))


classes = defaultdict(list)
for i, s in enumerate(spreads):
    classes[key(i)].append(s)
for i, j in pairs:
    classes[key(i, j)].append(spreads[i] | spreads[j])
comparisons = 0
for values in classes.values():
    for a, b in combinations(values, 2):
        assert a & b
        comparisons += 1
print("points, lines, planes, spreads, pairs", len(points), len(lines), len(planes),
      len(spreads), len(pairs))
print("keys, sizes, comparisons", len(classes),
      sorted(Counter(map(len, classes.values())).items()), comparisons)

# For two spreads and a point, the two incident lines determine a unique plane.
plane = {}
heavy = {}
for i, j in pairs:
    for p in points:
        cover, = [h for h in planes if ray[i][p] <= h and ray[j][p] <= h]
        plane[i, j, p] = cover
    witnesses = []
    for k in lines:
        if k not in spreads[i] | spreads[j]:
            seen = {p for p in k if k <= plane[i, j, p]}
            if len(seen) >= 2:
                witnesses.append(seen)
    assert len(witnesses) <= 1
    heavy[i, j] = set().union(*witnesses)


def classify(i, j, k):
    bad = {p for p in points if ray[k][p] <= plane[i, j, p]}
    eligible = heavy[i, j] | heavy[i, k] | heavy[j, k]
    assert len((heavy[i, j] & heavy[i, k]) - bad) <= 1
    for l in lines:
        apart = {p for p in l if not any(l <= plane[a, b, p]
                                         for a, b in ((i, j), (i, k), (j, k)))}
        if len(apart) >= 2:
            eligible.update(apart)
    eligible -= bad
    if any(h <= bad for h in planes):
        assert len(bad) == 7
        return "forbidden plane"
    assert any(eligible <= h and len(bad - h) >= 2 for h in planes)
    assert len(bad) == 2 and eligible in planes
    return "double directions in a plane"


all_triples = {t: classify(*t) for t in combinations(range(56), 3)
               if all((i, j) in heavy for i, j in combinations(t, 2))}
parts = [[i for i in range(56) if b in ray[i][1]] for b in (2, 4, 8)]
normalized = [all_triples[tuple(sorted(t))] for t in product(*parts)
              if tuple(sorted(t)) in all_triples]
assert len(all_triples) == 4200 and len(normalized) == 120
assert Counter(normalized)["forbidden plane"] == 16
assert Counter(all_triples.values())["forbidden plane"] == 840
print("all unordered disjoint triples", len(all_triples), sorted(Counter(all_triples.values()).items()))
print("normalized families", list(map(len, parts)))
print("normalized ordered triples", len(normalized), sorted(Counter(normalized).items()))
