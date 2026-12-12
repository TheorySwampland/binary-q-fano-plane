"""Read the small tables in the hand proof and audit their entries as sets.

Run next to spread.py, with tex/ one directory above this file's directory.
This checker neither invokes Lean nor needs a TeX installation.
"""

from itertools import combinations
from pathlib import Path
import re

from spread import POINTS, partitions, rank

TABLE = (Path(__file__).resolve().parents[1] / "tex/hand-table.tex").read_text()
HEX = r"\\pglab\{([0-9a-f]+)\}"


def points(labels):
    return frozenset(int(label, 16) for label in labels)


def require(test, message):
    if not test:
        raise ValueError(message)


def lines(row):
    return frozenset(points(x) for x in row)


catalog = frozenset(partitions(POINTS))
spreads = {}
for row in TABLE.splitlines():
    if row.strip() and row.strip()[0] in "STUR" and " & " in row:
        label = row.strip()[0]
        spreads[label] = lines(re.findall(HEX, row))
        require(spreads[label] in catalog, row)
require(set(spreads) == set("STUR"), "Missing spread")


def incident(s, x):
    (line,) = (k for k in spreads[s] if x in k)
    return line


def coplanar(k, pair, x):
    s, t = pair
    return rank(k | incident(s, x) | incident(t, x)) == 3


def triple(name, expected):
    for s, t in combinations(name, 2):
        require(spreads[s].isdisjoint(spreads[t]), (s, t))
    locus = {x for x in POINTS if coplanar(incident(name[0], x), name[1:], x)}
    require(locus == points(expected), (name, locus))


triple("STU", "3569acf")
triple("STR", "9a")
require(rank(points("3569acf")) == 3, "First plane")
for s, k in zip("STU", ["5af", "69f", "3cf"]):
    require(points(k) in spreads[s] and points(k) <= points("3569acf"), k)

plane = points("3478bcf")
require(rank(plane) == 3, "Second plane")
for pair, indices in zip(["ST", "SR", "TR"], ["3cf", "347", "38b"]):
    k = points(indices)
    require(k <= plane and k not in spreads[pair[0]] | spreads[pair[1]], pair)
    require(all(coplanar(k, pair, x) for x in k), (pair, indices))

# Reconstruct every completion after the forced line and the line through 1.
used = spreads["S"] | spreads["T"] | spreads["R"]
fixed = points("39a")
on_one = {
    k for s in catalog if fixed in s for k in s if 1 in k and k not in used
}
choices = set()
for row in TABLE.splitlines():
    if row.strip().startswith(r"$\pglab") and r"\quad" in row:
        first, a, b = re.findall(r"\\pglab\{([^{}]+)\}", row)
        k = points(first)
        on_one.remove(k)
        listed = {lines(re.split(r"\\quad\s*", part)) | {k, fixed} for part in (a, b)}
        require(listed == {s for s in catalog if fixed in s and k in s}, first)
        choices.update(s for s in listed if s.isdisjoint(used))
require(not on_one and len(choices) == 1, "Fourth spread")
(spreads["D"],) = choices
triple("STD", "56")
triple("SRD", "de")
triple("TRD", "12")

# At each remaining point the sum of the three directions fixes the test line.
apart = TABLE.split(r"\newcommand{\aparttable}", 1)[1]
header = re.findall(HEX, apart.split(r"\midrule", 1)[0])
require(points(header) == POINTS - plane - points("9a"), "Omitted starting point")
cases = re.findall(r"\(" + HEX + r",([STR]{2})\)", apart)
require(len(cases) == 2 * len(header) == 12, "Number of witnesses")
for i, v in enumerate(header):
    x = int(v, 16)
    candidates = cases[i::len(header)]
    u = 0
    for s in "STR":
        u ^= min(incident(s, x) - {x})
    require({int(y, 16) for y, _ in candidates} == {u, u ^ x}, v)
    for y, pair in candidates:
        require(pair in ("ST", "SR", "TR"), pair)
        require(coplanar({x, u, u ^ x}, pair, int(y, 16)), (v, y, pair))

print("Hand proof: two triples, six completions, one fourth spread, twelve point tests checked.")
