"""Generate the explicit 157-packing and its cocycle orbit extension model.

No solver, search, or natural rank-two shear orbit data is used.  The sole
input is the previously constructed 45-plane section in original coordinates.
"""

from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import resource
import signal
import sys
from time import process_time


WORK = Path(__file__).resolve().parent
INPUT = WORK / "data" / "odd-cover-section-construction.json"
CPU_HARD_SECONDS = 2
CPU_ANALYSIS_DEADLINE = 1.40
MEMORY_STOP_BYTES = 135_000_000
MEMORY_CHECK_BYTES = 150_000_000


class ResourceStop(Exception):
    pass


def stop_cpu(signum, frame):
    raise ResourceStop("process CPU analysis deadline reached")


def peak_rss():
    value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(value if sys.platform == "darwin" else value * 1024)


def guard():
    if process_time() >= CPU_ANALYSIS_DEADLINE:
        raise ResourceStop("process CPU analysis deadline reached")
    if peak_rss() >= MEMORY_STOP_BYTES:
        raise ResourceStop("sampled resident memory threshold reached")


def wedge(s, t):
    return sum(((((s >> i) & 1) * ((t >> j) & 1))
                ^ (((s >> j) & 1) * ((t >> i) & 1))) << k
               for k, (i, j) in enumerate(((0, 1), (0, 2), (1, 2))))


def q(t):
    return (((t & 1) * ((t >> 1) & 1))
            | (((t & 1) * ((t >> 2) & 1)) << 1)
            | ((((t >> 1) & 1) * ((t >> 2) & 1)) << 2))


def beta(b, t):
    return (((b & 1) * ((t >> 2) & 1))
            ^ (((b >> 1) & 1) * ((t >> 1) & 1))
            ^ (((b >> 2) & 1) * (t & 1)))


def action(t, vector):
    b, p, epsilon = vector & 7, (vector >> 3) & 7, vector >> 6
    return ((b ^ wedge(t, p) ^ (q(t) if epsilon else 0))
            | ((p ^ (t if epsilon else 0)) << 3) | (epsilon << 6))


def field_mul(x, y):
    result = 0
    while y:
        if y & 1:
            result ^= x
        y >>= 1
        x <<= 1
        if x & 8:
            x ^= 0b1011
    return result


def field_trace(x):
    square = field_mul(x, x)
    return x ^ square ^ field_mul(square, square)


def sixth_power(x):
    square = field_mul(x, x)
    return field_mul(square, field_mul(square, square))


def parameter_to_field(t):
    """psi_F(t) = t2 + t0*a + t1*a^2."""
    return ((t >> 2) & 1) | ((t & 1) << 1) | ((t & 2) << 1)


def field_to_parameter(x):
    return ((x >> 1) & 1) | (((x >> 2) & 1) << 1) | ((x & 1) << 2)


def points(basis):
    values = {0}
    for v in basis:
        values |= {x ^ v for x in values}
    assert len(values) == 1 << len(basis)
    return tuple(sorted(values - {0}))


def lines_of_points(values):
    return tuple(sorted({tuple(sorted((x, y, x ^ y)))
                         for x, y in combinations(values, 2)}))


def block_lines(basis):
    answer = lines_of_points(points(basis))
    assert len(answer) == 7
    return answer


def line_action(t, line):
    return tuple(sorted(action(t, x) for x in line))


def outside_point(z, p):
    return (z ^ q(p)) | (p << 3) | 64


def external_label(line):
    outside = [x for x in line if x & 64]
    assert len(outside) == 2
    labels = sorted((((x & 7) ^ q((x >> 3) & 7)), (x >> 3) & 7)
                    for x in outside)
    (z, p), (w, r) = labels
    if p == r:
        kind = "same_p"
    elif z == w:
        kind = "same_z"
    else:
        kind = "cross"
    return kind, z, w, p ^ r


def diagnose(report):
    guard()
    raw = json.loads(INPUT.read_text())
    report["input"] = {"path": str(INPUT.relative_to(WORK)),
                       "sha256": sha256(INPUT.read_bytes()).hexdigest()}
    section = [tuple(b) for b in raw["blocks"]]
    assert len(section) == 45
    assert all(len(b) == 3 and all(0 < x < 64 for x in b) for b in section)
    section_points = [points(b) for b in section]
    assert len(set(section_points)) == 45
    assert Counter(x for ps in section_points for x in ps) == Counter({x: 5 for x in range(1, 64)})

    # The explicit trace-coordinate identification is checked independently of
    # the coloring.  Integer B coordinates already use the field basis 1,a,a^2.
    assert all(field_trace(x) in (0, 1) for x in range(8))
    assert all(field_to_parameter(parameter_to_field(t)) == t for t in range(8))
    assert all(field_trace(field_mul(b, parameter_to_field(t))) == beta(b, t)
               for b in range(8) for t in range(8))
    powers = [sixth_power(x) for x in range(8)]
    assert sorted(powers) == list(range(8))
    for s in range(8):
        for t in range(8):
            assert q(s ^ t) ^ q(s) ^ q(t) == wedge(s, t)
            for x in range(128):
                assert action(s, action(t, x)) == action(s ^ t, x)

    edge_colors = []
    short = []
    short_orbits = []
    for z, w in combinations(range(8), 2):
        t = field_to_parameter(powers[z] ^ powers[w])
        d = z ^ w
        assert t and beta(d, t) == 1
        edge_colors.append({"edge": [z, w], "difference_B": d,
                            "color_F": t, "color_field": parameter_to_field(t)})
        orbit_ids = []
        for p in range(8):
            if p > (p ^ t):
                continue
            basis = (d, (q(t) ^ wedge(p, t)) | (t << 3), outside_point(z, p))
            expected_outside = {outside_point(z, p), outside_point(z, p ^ t),
                                outside_point(w, p), outside_point(w, p ^ t)}
            assert {x for x in points(basis) if x & 64} == expected_outside
            orbit_ids.append(45 + len(short))
            short.append(basis)
        assert len(orbit_ids) == 4
        short_orbits.append({"edge": [z, w], "color_F": t,
                             "packing_block_ids": orbit_ids})
    assert len(short) == 112
    for t in range(1, 8):
        edges = [e for e in edge_colors if e["color_F"] == t]
        assert len(edges) == 4
        assert Counter(z for e in edges for z in e["edge"]) == Counter({z: 1 for z in range(8)})
        assert sorted(e["difference_B"] for e in edges) == [d for d in range(1, 8) if beta(d, t)]

    packing = section + short
    point_keys = [points(b) for b in packing]
    assert len(set(point_keys)) == 157
    point_key_set = set(point_keys)
    for t in range(8):
        assert {tuple(sorted(action(t, x) for x in ps)) for ps in point_keys} == point_key_set
    for item in short_orbits:
        ids = item["packing_block_ids"]
        assert {tuple(sorted(action(t, x) for x in point_keys[ids[0]])) for t in range(8)} == {point_keys[i] for i in ids}

    line_owner = {}
    for i, basis in enumerate(packing):
        for line in block_lines(basis):
            assert line not in line_owner, (i, line_owner.get(line), line)
            line_owner[line] = i
    assert len(line_owner) == 1099
    short_line_classes = Counter(external_label(line)[0] for line, owner in line_owner.items()
                                 if owner >= 45 and any(x & 64 for x in line))
    assert short_line_classes == {"same_p": 224, "same_z": 224, "cross": 224}
    report["packing"] = {"block_count": 157, "section_count": 45, "short_count": 112,
                         "block_bases": packing, "edge_colors": edge_colors,
                         "short_orbits": short_orbits,
                         "covered_line_count": len(line_owner),
                         "short_external_line_classes": dict(short_line_classes),
                         "all_point_degrees": [sum(x in ps for ps in point_keys) for x in range(1, 128)],
                         "group_invariance_verified": True,
                         "line_disjointness_verified": True}
    guard()

    all_lines = lines_of_points(range(1, 128))
    assert len(all_lines) == 2667
    remaining = sorted(set(all_lines) - line_owner.keys())
    assert len(remaining) == 1568
    directions = [line for line in remaining if all(x < 64 for x in line)]
    assert len(directions) == 224
    assert all(len({x >> 3 for x in line}) == 3 and all(x >> 3 for x in line) for line in directions)
    color_lookup = {tuple(e["edge"]): e["color_F"] for e in edge_colors}
    for line in remaining:
        if all(x < 64 for x in line):
            continue
        kind, z, w, t = external_label(line)
        assert kind == "cross" and t != color_lookup[(z, w)]

    row_index = {line: i for i, line in enumerate(remaining)}
    row_orbits = []
    row_to_orbit = {}
    for i, line in enumerate(remaining):
        if i in row_to_orbit:
            continue
        members = sorted({row_index[line_action(t, line)] for t in range(8)})
        assert len(members) == 8 and not any(j in row_to_orbit for j in members)
        oid = len(row_orbits)
        for j in members:
            row_to_orbit[j] = oid
        row_orbits.append({"row_ids": members,
                           "kind": "internal" if all(x < 64 for x in line) else "external",
                           "legal_raw_orbit_options": []})
    assert len(row_to_orbit) == 1568 and len(row_orbits) == 196
    assert Counter(r["kind"] for r in row_orbits) == {"internal": 28, "external": 168}
    report["remaining"] = {"line_count": 1568, "internal_count": 224, "external_count": 1344,
                           "lines": remaining, "row_orbit_count": 196, "row_orbits": row_orbits}

    # Each candidate is identified by an internal direction and a canonical
    # affine coset.  This list covers every possible next external block.
    candidates = []
    candidate_lookup = {}
    candidate_lines = []
    for direction_id, line in enumerate(directions):
        if direction_id % 16 == 0:
            guard()
        span = (0,) + line
        representatives = [x for x in range(64) if x == min(x ^ u for u in span)]
        assert len(representatives) == 16
        for x in representatives:
            cid = len(candidates)
            basis = (line[0], line[1], 64 | x)
            candidates.append({"direction_id": direction_id, "coset_representative": x,
                               "basis": basis})
            candidate_lookup[(line, x)] = cid
            candidate_lines.append(block_lines(basis))
    assert len(candidates) == len(candidate_lookup) == 3584
    report["candidate_directions"] = directions
    report["candidates"] = candidates
    report["candidate_count"] = 3584

    def candidate_action(t, cid):
        item = candidates[cid]
        new_line = line_action(t, directions[item["direction_id"]])
        new_x = action(t, 64 | item["coset_representative"]) ^ 64
        new_x = min(new_x ^ u for u in (0,) + new_line)
        return candidate_lookup[(new_line, new_x)]

    raw_orbits = []
    report["raw_orbits"] = raw_orbits
    seen = set()
    legal_ids = []
    illegal_reasons = Counter()
    for first in range(3584):
        if first in seen:
            continue
        if len(raw_orbits) % 16 == 0:
            guard()
        members = sorted({candidate_action(t, first) for t in range(8)})
        assert len(members) == 8 and first in members and not (set(members) & seen)
        assert all(candidate_action(t, cid) in members for cid in members for t in (1, 2, 4))
        seen.update(members)
        oid = len(raw_orbits)
        item = {"candidate_ids": members}
        raw_orbits.append(item)
        local_owner = {}
        witness = None
        for cid in members:
            for line in candidate_lines[cid]:
                if line in line_owner:
                    if witness is None:
                        witness = {"kind": "selected_packing_conflict", "candidate_id": cid,
                                   "packing_block_id": line_owner[line], "line": line}
                elif line in local_owner:
                    if witness is None:
                        witness = {"kind": "within_orbit_conflict", "candidate_ids": [local_owner[line], cid],
                                   "line": line}
                else:
                    local_owner[line] = cid
        if witness is not None:
            item["legal"] = False
            item["conflict_witness"] = witness
            illegal_reasons[witness["kind"]] += 1
            continue
        assert len(local_owner) == 56 and set(local_owner) <= row_index.keys()
        covered_rows = sorted(row_index[line] for line in local_owner)
        counts = Counter(row_to_orbit[j] for j in covered_rows)
        assert len(counts) == 7 and set(counts.values()) == {8}
        assert Counter(row_orbits[j]["kind"] for j in counts) == {"internal": 1, "external": 6}
        item.update({"legal": True, "covered_row_ids": covered_rows,
                     "row_orbit_ids": sorted(counts)})
        legal_ids.append(oid)
        for j in counts:
            row_orbits[j]["legal_raw_orbit_options"].append(oid)
    assert len(seen) == 3584 and len(raw_orbits) == 448
    assert len(legal_ids) + sum(illegal_reasons.values()) == 448
    zero_rows = [i for i, row in enumerate(row_orbits) if not row["legal_raw_orbit_options"]]
    report.update({"raw_orbit_count": 448, "raw_orbit_length": 8,
                   "legal_raw_orbit_ids": legal_ids, "legal_orbit_count": len(legal_ids),
                   "illegal_reason_counts": dict(illegal_reasons),
                   "zero_row_orbit_ids": zero_rows,
                   "zero_row_witnesses": [{"row_orbit_id": j,
                                            "line": remaining[row_orbits[j]["row_ids"][0]],
                                            "kind": row_orbits[j]["kind"]} for j in zero_rows],
                   "row_option_histogram": dict(sorted(Counter(len(r["legal_raw_orbit_options"]) for r in row_orbits).items())),
                   "required_selected_long_orbit_count": 28,
                   "all_candidates_examined": True,
                   "all_row_orbits_complete": True,
                   "status": ("ZERO_ROW_EXCLUDES_THIS_FIXED_SHORT_LAYER_WITH_THIS_GROUP" if zero_rows
                              else "ORBIT_MODEL_COMPLETE_NOT_SOLVED")})
    guard()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("output exists; choose a fresh path")
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_HARD_SECONDS, CPU_HARD_SECONDS))
    signal.signal(signal.SIGPROF, stop_cpu)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, CPU_ANALYSIS_DEADLINE - process_time()))
    report = {"status": "INCOMPLETE", "solver_called": False,
              "full_design_constructed": False, "all_candidates_examined": False,
              "all_row_orbits_complete": False,
              "source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
              "scope": "fixed rank-three cocycle group, fixed x^6 short layer, original 45-plane section",
              "resource_limit": {"hard_process_cpu_seconds": CPU_HARD_SECONDS,
                                 "analysis_process_cpu_deadline": CPU_ANALYSIS_DEADLINE,
                                 "rss_stop_bytes": MEMORY_STOP_BYTES, "rss_check_bytes": MEMORY_CHECK_BYTES}}
    code = 0
    try:
        diagnose(report)
    except ResourceStop as error:
        report["status"] = "INCOMPLETE_RESOURCE_LIMIT"
        report["interruption"] = str(error)
        code = 2
    except Exception as error:
        report["status"] = "ERROR"
        report["error"] = repr(error)
        code = 1
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        report["analysis_process_cpu_seconds"] = process_time()
        report["peak_rss_before_serialization_bytes"] = peak_rss()
        if report["peak_rss_before_serialization_bytes"] >= MEMORY_CHECK_BYTES:
            report["status"] = "INCOMPLETE_MEMORY_LIMIT"
            code = 2
    with args.output.open("x") as handle:
        json.dump(report, handle, indent=2)
        handle.write("\n")
    print(json.dumps({key: report.get(key) for key in (
        "status", "candidate_count", "raw_orbit_count", "legal_orbit_count",
        "zero_row_orbit_ids", "analysis_process_cpu_seconds",
        "peak_rss_before_serialization_bytes", "source_sha256", "error")}))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
