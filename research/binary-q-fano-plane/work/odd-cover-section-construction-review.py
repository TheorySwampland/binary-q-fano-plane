"""One bounded independent audit of raw bases and the complete saved CNF model."""

import resource
import signal
import sys
import time


class AuditLimit(RuntimeError):
    pass


def cpu_limit(signum, frame):
    raise AuditLimit("The reserved audit CPU margin was reached")


def memory_limit(signum=None, frame=None):
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if sys.platform != "darwin":
        peak *= 1024
    if peak >= 95_000_000:
        raise AuditLimit("The resident-memory stop margin was reached")


# Install guards before input parsing and the substantive standard-library imports.
resource.setrlimit(resource.RLIMIT_CPU, (1, 1))
signal.signal(signal.SIGPROF, cpu_limit)
signal.setitimer(signal.ITIMER_PROF, max(0.001, 0.46 - time.process_time()))
signal.signal(signal.SIGALRM, memory_limit)
signal.setitimer(signal.ITIMER_REAL, 0.02, 0.02)
memory_limit()

from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path


DATA = Path(__file__).resolve().parent / "data"
OUTPUT = DATA / "odd-cover-section-construction-review.json"
assert not OUTPUT.exists(), "This authorized audit must not be rerun"
STARTED = time.perf_counter()
REPORT = {
    "status": "INCOMPLETE",
    "scope": "Raw six-dimensional 45-block section and saved complete assignment; no global design",
    "solver_invocations": 0,
    "project_modules_imported": [],
    "cpu_budget_seconds": 0.5,
    "cpu_stop_seconds": 0.46,
    "resident_memory_budget_bytes": 100_000_000,
    "resident_memory_stop_bytes": 95_000_000,
    "checks": [],
    "input": {},
}


def read_json(name, expected=None):
    raw = (DATA / name).read_bytes()
    digest = sha256(raw).hexdigest()
    if expected is not None:
        assert digest == expected, (name, "frozen hash mismatch")
    REPORT["input"][name] = {"bytes": len(raw), "sha256": digest}
    memory_limit()
    return json.loads(raw)


def span(basis):
    assert len(basis) == 3 and all(type(v) is int and 0 < v < 64 for v in basis)
    points = [0]
    for vector in basis:
        points += [point ^ vector for point in points]
    assert len(set(points)) == 8, (basis, "dependent basis")
    return tuple(sorted(point for point in points if point))


def lines(points):
    result = {tuple(sorted((a, b, a ^ b))) for a, b in combinations(points, 2)}
    assert len(result) == 7
    return result


def wedge(u, v):
    a, b, c = u & 1, (u >> 1) & 1, (u >> 2) & 1
    d, e, f = v & 1, (v >> 1) & 1, (v >> 2) & 1
    return (a * e ^ b * d) | ((a * f ^ c * d) << 1) | ((b * f ^ c * e) << 2)


def audit():
    construction = read_json("odd-cover-section-construction.json")
    geometry = read_json(
        "odd-cover-section.geometry.json",
        "c2056f4a8a499a30653d391c5144bcc5b55f02c0a3715176f49a7f1e1a78c7de",
    )
    assert construction["ambient_dimension"] == geometry["ambient_dimension"] == 6
    blocks = [span(basis) for basis in construction["blocks"]]
    block_set = set(blocks)
    assert len(blocks) == len(block_set) == 45
    point_degrees = Counter(point for block in blocks for point in block)
    assert point_degrees == Counter({point: 5 for point in range(1, 64)})
    line_degrees = Counter(line for block in blocks for line in lines(block))
    assert len(line_degrees) == 315 and set(line_degrees.values()) == {1}
    B = span([1, 2, 4])
    assert B not in block_set

    # Rebuild the prescribed fourteen directly from wedge products, not saved indices.
    quotient_lines = {tuple(sorted((a, b, a ^ b))) for a, b in combinations(range(1, 8), 2)}
    fixed = set()
    for W in quotient_lines:
        u, v = W[:2]
        outside = next(t for t in range(1, 8) if t not in W)
        for t in (0, outside):
            fixed.add(span([wedge(u, v), (u << 3) ^ wedge(t, u), (v << 3) ^ wedge(t, v)]))
    assert len(fixed) == 14 and fixed <= block_set
    assert fixed == {span(basis) for basis in construction["prescribed_fourteen"]}
    assert fixed == {
        span(geometry["plane_bases"][variable - 1])
        for variable in geometry["forced_generator_variables"]
    }
    REPORT["geometry"] = {
        "distinct_blocks": 45,
        "distinct_covered_lines": 315,
        "line_multiplicity_histogram": {"1": 315},
        "point_degree_histogram": {"5": 63},
        "independently_rebuilt_fixed_blocks": 14,
        "B_selected": False,
    }
    REPORT["checks"].append("raw XOR spans, all point pairs, all 63 point degrees, and independent fixed-fourteen formula")

    raw_model = (DATA / "odd-cover-section-construction.model").read_bytes()
    model_hash = sha256(raw_model).hexdigest()
    assert model_hash == "d8bb05803a8a67484adda060be37706d25e3e4d7fe643bbaaaca815f507f0c5d"
    REPORT["input"]["odd-cover-section-construction.model"] = {
        "bytes": len(raw_model), "sha256": model_hash,
    }
    assignment = {}
    true_literals = set()
    status_seen = False
    for row in raw_model.splitlines():
        fields = row.split()
        if not fields or fields[0] == b"c":
            continue
        if fields[0] == b"s":
            assert fields == [b"s", b"SATISFIABLE"] and not status_seen
            status_seen = True
            continue
        assert fields[0] == b"v" and fields[-1] == b"0"
        for token in fields[1:-1]:
            literal = int(token)
            assert literal != 0 and str(literal).encode() == token
            variable = abs(literal)
            assert variable not in assignment
            assignment[variable] = literal > 0
            true_literals.add(token)
    assert status_seen and set(assignment) == set(range(1, 20296))
    assert geometry["primary_variable_convention"] == "1-based index in plane_bases"
    assert len(geometry["plane_bases"]) == 1395
    selected = [variable for variable in range(1, 1396) if assignment[variable]]
    assert len(selected) == 45
    assert {span(geometry["plane_bases"][variable - 1]) for variable in selected} == block_set

    # Membership of canonical literal tokens independently evaluates every clause.
    # The allowed set also checks all literal spellings and variable bounds.
    allowed_literals = {str(sign * variable).encode() for variable in assignment for sign in (-1, 1)}
    cnf_hash = sha256()
    byte_count = 0
    clauses = 0
    header_seen = False
    with (DATA / "odd-cover-section.cnf").open("rb") as source:
        for row in source:
            cnf_hash.update(row)
            byte_count += len(row)
            fields = row.split()
            if not fields or fields[0] == b"c":
                continue
            if fields[0] == b"p":
                assert not header_seen and fields == [b"p", b"cnf", b"20295", b"199851"]
                header_seen = True
                continue
            assert header_seen and fields[-1] == b"0"
            literals = fields[:-1]
            assert allowed_literals.issuperset(literals)
            assert not true_literals.isdisjoint(literals), ("unsatisfied clause", clauses + 1)
            clauses += 1
            if clauses % 4096 == 0:
                memory_limit()
    digest = cnf_hash.hexdigest()
    assert header_seen and clauses == 199851
    assert digest == "b334fe068a43abf7f339e3c5ea6926c71a927fed5f5300abea8c10fbb99f70d9"
    REPORT["input"]["odd-cover-section.cnf"] = {"bytes": byte_count, "sha256": digest}
    REPORT["model"] = {
        "assigned_variables": len(assignment),
        "selected_primary_variables": selected,
        "checked_clauses": clauses,
        "satisfied_clauses": clauses,
        "primary_assignment_matches_raw_45_blocks": True,
    }
    REPORT["checks"].append("complete saved assignment and all 199851 frozen CNF clauses")

    # Small raw-data extensions, after the requested complete model check.
    all_lines = {tuple(sorted((a, b, a ^ b))) for a, b in combinations(range(1, 64), 2)}
    assert len(all_lines) == 651
    leave = all_lines - line_degrees.keys()
    assert len(leave) == 336
    assert leave == {tuple(sorted(line)) for line in construction["uncovered_lines"]}
    reverse_blocks = [span(basis) for basis in construction["local_47_block_odd_cover_section"]]
    assert len(reverse_blocks) == len(set(reverse_blocks)) == 47
    reverse_lines = Counter(line for block in reverse_blocks for line in lines(block))
    assert reverse_lines.keys() == line_degrees.keys()
    assert reverse_lines == line_degrees + Counter({line: 2 for line in lines(B)})
    reverse_points = Counter(point for block in reverse_blocks for point in block)
    assert reverse_points == Counter({point: (7 if point in B else 5) for point in range(1, 64)})
    REPORT["reverse_section"] = {
        "distinct_blocks": 47,
        "line_multiplicity_histogram": {"1": 308, "3": 7},
        "tripled_lines_are_exactly_B_lines": True,
        "same_315_covered_lines": True,
        "same_336_uncovered_lines": True,
        "point_degree_histogram": {"5": 56, "7": 7},
    }
    REPORT["checks"].append("raw 47-block reverse section and identical 336-line leave")
    REPORT["status"] = "PASS: independent raw geometry and complete frozen CNF model audit"


try:
    audit()
except BaseException as error:
    REPORT["status"] = "INCOMPLETE_OR_FAILED"
    REPORT["error"] = repr(error)
finally:
    signal.setitimer(signal.ITIMER_PROF, 0)
    signal.setitimer(signal.ITIMER_REAL, 0)
    REPORT["cpu_seconds_including_interpreter_startup"] = time.process_time()
    REPORT["wall_seconds_after_guard_setup"] = time.perf_counter() - STARTED
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    REPORT["peak_rss_bytes"] = peak if sys.platform == "darwin" else peak * 1024
    REPORT["audit_source_sha256"] = sha256(Path(__file__).read_bytes()).hexdigest()
    OUTPUT.write_text(json.dumps(REPORT, indent=2) + "\n")
    print(json.dumps(REPORT, indent=2))

if not REPORT["status"].startswith("PASS"):
    raise SystemExit(1)
