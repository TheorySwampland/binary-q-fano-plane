"""Small local-identity and geometry probe for fourflat Fourier multipliers.

This entry does not build a global third-difference matrix. Such a run needs
separate coordination after its dimensions and resource bounds are reviewed.
"""

from __future__ import annotations

from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
import resource
import signal
from time import monotonic, process_time

from affine_multiplier import stable_geometry
from affine_moment_cubic import rank_and_kernel
from fourflat_obstruction import fourflat_rows
from independent_probe import dot, mul


DATA = Path(__file__).resolve().parent / "data"


def toggle(polynomial, monomial):
    if monomial in polynomial:
        polynomial.remove(monomial)
    else:
        polynomial.add(monomial)


def rank_polynomials(polynomials):
    monomials = sorted(set().union(*polynomials))
    lookup = {monomial: i for i, monomial in enumerate(monomials)}
    rows = [sum(1 << lookup[monomial] for monomial in polynomial)
            for polynomial in polynomials]
    return rank_and_kernel(rows)[0]


def local_probe(m):
    n, constant = m - 1, (m // 4) & 1
    assert (m, constant) in ((16, 0), (20, 1))
    q = {sum(1 << i for i in pair) for pair in combinations(range(n), 2)}
    q.update(1 << i for i in range(n))
    if constant:
        q.add(0)
    multipliers, leading = [], []
    for i in range(n):
        value = set()
        for monomial in q:
            toggle(value, monomial | (1 << i))
        cubic = {sum(1 << j for j in triple)
                 for triple in combinations(range(n), 3) if i in triple}
        expected = set(cubic)
        if not constant:
            expected.add(1 << i)
        assert value == expected
        multipliers.append(value)
        leading.append(cubic)
    assert rank_polynomials(leading) == n
    assert rank_polynomials([q, *multipliers]) == m
    char_cubics = list(leading)
    char_cubics.extend({monomial << n for monomial in polynomial}
                       for polynomial in leading)
    for polynomial in leading:
        value = set()
        for monomial in polynomial:
            indices = [i for i in range(n) if (monomial >> i) & 1]
            for choices in product((0, 1), repeat=3):
                term = sum(1 << (i + choice * n) for i, choice in zip(indices, choices))
                toggle(value, term)
        char_cubics.append(value)
    rank_three = rank_polynomials(char_cubics)
    assert rank_three == 3 * n
    return {"characters_in_one_row": m, "free_bits_after_local_parity": n,
            "quadratic_constant": constant, "one_character_cubic_rank": n,
            "one_character_full_span_rank": m,
            "three_character_cubic_rank": rank_three,
            "three_character_multiplier_rows": 3 * n}


def geometry_probe():
    data = stable_geometry()
    rows, labels = fourflat_rows(data)
    entries = []
    for index in range(0, len(rows), 3):
        annihilator = labels[index]["annihilator"]
        space = frozenset(x for x in range(1, 64)
                          if all(not dot(a, x) for a in annihilator))
        assert all(labels[j]["annihilator"] == annihilator for j in range(index, index + 3))
        entries.append({"fourflat_index": index // 3, "annihilator": annihilator,
                        "internal_blocks": labels[index]["internal_blocks"],
                        "space": space, "new_multiplier_rows": 3 * (2 * rows[index][2] - 1)})
    lookup = {entry["space"]: entry["fourflat_index"] for entry in entries}
    scalar = 1
    for _ in range(7):
        scalar = mul(scalar, 2)
    permutation = [lookup[frozenset(mul(scalar, x) for x in entry["space"])]
                   for entry in entries]
    unseen, orbits = set(range(651)), []
    while unseen:
        start = min(unseen)
        orbit, index = [], start
        while index not in orbit:
            orbit.append(index)
            index = permutation[index]
        assert index == start
        unseen.difference_update(orbit)
        internal = entries[start]["internal_blocks"]
        assert all(entries[i]["internal_blocks"] == internal for i in orbit)
        orbits.append({"fourflat_indices": orbit, "orbit_length": len(orbit),
                       "internal_blocks": internal,
                       "selected_multiplier_rows": sum(entries[i]["new_multiplier_rows"] for i in orbit)})
    assert sum(entry["new_multiplier_rows"] for entry in entries) == 33327
    return {"free_bits": len(data[3]), "fourflat_rows": len(rows),
            "selected_multiplier_rows": 33327,
            "by_internal_count": dict(Counter(entry["internal_blocks"] for entry in entries)),
            "c9_scalar": scalar, "fourflat_orbits": orbits,
            "orbit_type_histogram": dict(Counter(
                str((orbit["orbit_length"], orbit["internal_blocks"])) for orbit in orbits)),
            "short_orbit_multiplier_rows": sum(orbit["selected_multiplier_rows"] for orbit in orbits
                                              if orbit["orbit_length"] < 9),
            "all_new_plus_prior_symbol_rank_upper_bound": 13339 + 33327,
            "full_matrix_suggested_evaluation_columns": 65536,
            "short_orbit_plus_prior_symbol_rank_upper_bound": 13339 + sum(
                orbit["selected_multiplier_rows"] for orbit in orbits if orbit["orbit_length"] < 9)}


def main():
    started, cpu_started = monotonic(), process_time()

    def stop(*_):
        raise RuntimeError("small-probe CPU or wall limit reached")

    signal.signal(signal.SIGPROF, stop)
    signal.signal(signal.SIGALRM, stop)
    signal.setitimer(signal.ITIMER_PROF, 1.8)
    signal.setitimer(signal.ITIMER_REAL, 3)
    try:
        report = {"scope": "Local symbolic ranks and C9 fourflat geometry only; no global matrix or SAT.",
                  "local_probe": [local_probe(16), local_probe(20)],
                  "geometry": geometry_probe()}
        report.update(cpu_seconds=round(process_time() - cpu_started, 6),
                      elapsed_seconds=round(monotonic() - started, 6),
                      peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                      status="completed small exact probe")
        path = DATA / "fourflat-multiplier-probe.json"
        path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps({key: report[key] for key in
                          ("status", "cpu_seconds", "elapsed_seconds", "peak_rss_bytes")}))
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.setitimer(signal.ITIMER_REAL, 0)


if __name__ == "__main__":
    main()
